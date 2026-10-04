#!/usr/bin/env python3
"""Espace paroles Tadasong : outils côté Mac (lien privé, valeur du métachamp, retour des paroles validées).

Usage (depuis ~/Documents/Tadasong) :
  python3 paroles-ia/outils/espace_paroles.py secret
        crée ~/.tadasong/paroles.env (secret des liens, droits 600). Rien n’est affiché.
  python3 paroles-ia/outils/espace_paroles.py secret --vers-wrangler | (cd paroles-ia && npx wrangler secret put PAROLES_HMAC_SECRET)
        envoie le MÊME secret au Worker, par un tube (la valeur n’apparaît pas à l’écran). À taper par la
        personne dans SON terminal : ce mode refuse de fonctionner si l’entrée n’est pas un vrai terminal.
  python3 paroles-ia/outils/espace_paroles.py lien commandes/1001 [--jours 30]
        affiche le lien privé à mettre dans l’email E2 (https://tadasong.com/pages/mes-paroles#c=…).
  python3 paroles-ia/outils/espace_paroles.py metachamp commandes/1001 [commandes/1001-2] [--actuel valeur.json] [--rouvrir]
        affiche la valeur JSON du métachamp tadasong.paroles (toutes les chansons de la commande). Avec --actuel
        (valeur lue sur la commande), ajoute une nouvelle version « humain » (E2b) sans perdre l’historique ;
        --rouvrir remet une chanson « à revoir » en attente quand ses paroles n’ont pas changé.
  python3 paroles-ia/outils/espace_paroles.py brief-ia commandes/1001
        affiche seulement ce qui part vers l’IA pour cette chanson (contrôle de la minimisation).
  python3 paroles-ia/outils/espace_paroles.py appliquer commandes/1001 valeur.json
        recopie la version validée par le client : paroles.txt, titre, prenom_suno, remplacements_pdf (copie de
        sécurité *.avant-espace), et liste les écarts au questionnaire à reporter dans proprietes.json.

Le brief envoyé à l’IA est réduit au strict utile : jamais d’email, d’adresse, de numéro de commande, de nom de
l’acheteur ni de destinataire du cadeau.

Langues (questionnaire v2, anglais / espagnol) : brief_ia.langue et regles.langue = langue des PAROLES, chanson.langue_client
(et regles.langue_client) = langue des messages au client, brief_ia.pays = pays probable de l’enfant (déduit de _racine,
sinon du fuseau du navigateur ; sert seulement aux variantes régionales des paroles). Écrits seulement pour une ligne v2
ou une chanson non française : une commande d’avant garde EXACTEMENT la même valeur (le Worker prend « fr » par défaut). Les « règles » (proches à citer, termes « À éviter », noms exemptés) sont
calculées ici par pipeline/controle_paroles.py : le Worker les applique telles quelles.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import secrets
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "pipeline"))
import controle_paroles as cp  # noqa: E402

FICHIER_SECRET = Path.home() / ".tadasong" / "paroles.env"
PAGE = "https://tadasong.com/pages/mes-paroles"
RETOUCHES_MAX = 3
PARIS = ZoneInfo("Europe/Paris")


class Erreur(Exception):
    pass


# Pays probable de l’enfant (variantes régionales des paroles : Mom / Mum, coche / carro), d’après le fuseau IANA du
# navigateur de l’acheteur. Inconnu → None (paroles en version neutre).
PAYS_FUSEAU = {
    "Europe/London": "GB", "Europe/Belfast": "GB", "Europe/Dublin": "IE", "Pacific/Auckland": "NZ",
    "America/New_York": "US", "America/Chicago": "US", "America/Denver": "US", "America/Los_Angeles": "US",
    "America/Phoenix": "US", "America/Anchorage": "US", "Pacific/Honolulu": "US", "America/Detroit": "US",
    "America/Boise": "US", "America/Puerto_Rico": "PR",
    "America/Toronto": "CA", "America/Vancouver": "CA", "America/Edmonton": "CA", "America/Winnipeg": "CA",
    "America/Halifax": "CA", "America/St_Johns": "CA", "America/Regina": "CA", "America/Montreal": "CA",
    "Europe/Madrid": "ES", "Atlantic/Canary": "ES", "Africa/Ceuta": "ES",
    "America/Mexico_City": "MX", "America/Monterrey": "MX", "America/Cancun": "MX", "America/Tijuana": "MX",
    "America/Merida": "MX", "America/Bogota": "CO", "America/Lima": "PE", "America/Santiago": "CL",
    "America/Buenos_Aires": "AR", "America/Caracas": "VE", "America/Montevideo": "UY", "America/Guayaquil": "EC",
    "America/La_Paz": "BO", "America/Asuncion": "PY", "America/Panama": "PA", "America/Costa_Rica": "CR",
    "America/Guatemala": "GT", "America/El_Salvador": "SV", "America/Tegucigalpa": "HN", "America/Managua": "NI",
    "America/Santo_Domingo": "DO", "America/Havana": "CU",
    "Europe/Paris": "FR", "Europe/Brussels": "BE", "Europe/Zurich": "CH", "Europe/Luxembourg": "LU",
    "Europe/Monaco": "MC",
}
PREFIXES_FUSEAU = (("Australia/", "AU"), ("America/Argentina/", "AR"), ("America/Indiana/", "US"),
                   ("America/Kentucky/", "US"), ("America/North_Dakota/", "US"))


def pays_probable(racine, fuseau):
    """« /en-gb » → GB ; sinon le fuseau (« America/New_York » → US) ; sinon None."""
    m = cp.re.match(r"^/[a-z]{2}-([a-z]{2})(?:/|$)", str(racine or "").strip().lower())
    if m:
        return m.group(1).upper()
    z = str(fuseau or "").strip()
    if z in PAYS_FUSEAU:
        return PAYS_FUSEAU[z]
    return next((p for pre, p in PREFIXES_FUSEAU if z.startswith(pre)), None)


def langues_de(ctrl):
    """(langue des paroles, langue du client, pays) pour une ligne v2 ou une chanson non française ; None sinon
    (commande d’avant, en français : la valeur du métachamp ne change pas)."""
    b = ctrl.b
    v2 = any(cp.texte_champ(b.get(k)).strip() for k in ("langue", "langue_chant"))
    lp, lc = getattr(ctrl, "langue", "fr") or "fr", getattr(ctrl, "lc", None) or getattr(ctrl, "langue", "fr") or "fr"
    if not v2 and (lp, lc) == ("fr", "fr"):
        return None
    return lp, lc, pays_probable(cp.texte_champ(b.get("racine")), cp.texte_champ(b.get("fuseau")))


def maintenant_paris():
    return datetime.now(PARIS).replace(microsecond=0).isoformat()


# ---------------------------------------------------------------------------------------------------- secret
def lire_secret():
    if not FICHIER_SECRET.exists():
        raise Erreur(f"secret absent : lancer d’abord « espace_paroles.py secret » ({FICHIER_SECRET})")
    for ligne in FICHIER_SECRET.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("PAROLES_HMAC_SECRET="):
            v = ligne.split("=", 1)[1].strip()
            if len(v) >= 32:
                return v
    raise Erreur(f"{FICHIER_SECRET} ne contient pas PAROLES_HMAC_SECRET")


def creer_secret(remplacer=False):
    if FICHIER_SECRET.exists() and not remplacer:
        raise Erreur(f"{FICHIER_SECRET} existe déjà (--remplacer pour en créer un nouveau : les anciens liens "
                     f"ne marcheront plus)")
    FICHIER_SECRET.parent.mkdir(mode=0o700, exist_ok=True)
    v = secrets.token_urlsafe(48)
    fd = os.open(FICHIER_SECRET, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(f"# Secret des liens de l’espace paroles (même valeur que le secret PAROLES_HMAC_SECRET du Worker)\n"
                f"PAROLES_HMAC_SECRET={v}\n")
    os.chmod(FICHIER_SECRET, 0o600)


# ---------------------------------------------------------------------------------------------------- jeton
def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def fabriquer_jeton(secret: str, commande: str, chanson: str, jours: int = 30, maintenant: int | None = None) -> str:
    """Format v1 : base64url(JSON {"v":1,"o":"<id commande>","c":"<_commande_id>","e":<expiration>}) "."
    base64url(HMAC-SHA256(secret, partie 1)). Le Worker vérifie la signature à temps constant."""
    if not str(commande).isdigit():
        raise Erreur(f"identifiant de commande invalide : {commande!r} (chiffres seulement)")
    if not chanson or len(chanson) > 64 or not all(c.isalnum() or c in "-_" for c in chanson):
        raise Erreur(f"_commande_id invalide : {chanson!r}")
    e = int(maintenant if maintenant is not None else time.time()) + jours * 86400
    charge = b64u(json.dumps({"v": 1, "o": str(commande), "c": chanson, "e": e}, separators=(",", ":")).encode())
    sig = b64u(hmac.new(secret.encode(), charge.encode(), hashlib.sha256).digest())
    return f"{charge}.{sig}"


# ---------------------------------------------------------------------------------------------------- brief IA
def charger_dossier(dossier: Path):
    """Même lecture que controle_paroles.py main() : brief.json + proprietes.json (ou proprietes_brutes)."""
    brief = cp.lire_json(dossier / "brief.json") if (dossier / "brief.json").exists() else None
    commande_id = cp.texte_champ((brief or {}).get("commande_id_quiz")).strip() or None
    props = None
    if (dossier / "proprietes.json").exists():
        props = cp.proprietes_en_dict(cp.lire_json(dossier / "proprietes.json"), commande_id)
    elif brief and brief.get("proprietes_brutes"):
        try:
            props = cp.proprietes_en_dict(brief["proprietes_brutes"], commande_id)
        except cp.EntreeInvalide:
            props = None
    if brief is None and not props:
        raise Erreur(f"{dossier} : ni brief.json ni proprietes.json")
    paroles = cp.lire_texte(dossier / "paroles.txt") if (dossier / "paroles.txt").exists() else ""
    style = cp.lire_texte(dossier / "style.txt") if (dossier / "style.txt").exists() else None
    return brief, props, paroles, style


def construire_brief_ia(brief, props, paroles, version_courte=False):
    """→ (brief_ia, ctrl). brief_ia = ce que le Worker garde pour l’IA et pour ses contrôles."""
    ctrl = cp.Controle(brief, props, paroles, None, version_courte).lancer()
    b = ctrl.b
    t = cp.texte_champ
    cadeau = (brief or {}).get("cadeau") or {}
    anonyme = cp.fold(t(cadeau.get("signature"))).strip() == "anonyme"
    noms, incertains = [], []
    ent = t(b.get("entourage"))
    if ent.strip() and not ctrl.mode_b:
        for mc in ctrl.analyser_entourage(ent):
            for n in mc["noms"]:
                cible = incertains if n in mc["incertains"] else noms
                if n not in cible:
                    cible.append(n)
    # orthographe des appellations écrites par le client (Papi / Papy), comme c_appellations
    client_txt = " \n ".join(t(b.get(c)) for c in ("entourage", "de_la_part_de", "anecdotes", "message_fin"))
    client_txt += " \n " + t(b.get("paroles_client"))
    norm = cp.re.sub(r"(?i)\bgrand(s?)\s+(p[èe]re|m[èe]re|parents|papa|maman)\b", r"grand\1-\2", cp.canon(client_txt))
    appels = {}
    for w in cp.WORD_RE.findall(norm):
        g = cp.groupe_appel(w)
        if g:
            appels.setdefault(g, set()).add(w.casefold())
    S = ctrl.S or ctrl.P
    remplacements = {str(k): t(v) for k, v in ((brief or {}).get("remplacements_pdf") or {}).items()} \
        if isinstance((brief or {}).get("remplacements_pdf"), dict) else {}
    if S and S != ctrl.P:
        remplacements.setdefault(S, ctrl.P)
    ignorer = [x for x in ((brief or {}).get("controle_ignorer") or []) if x in cp.IGNORABLES]
    brief_ia = {
        "prenom": ctrl.P,
        "prenom_chante": S,
        "prononciation": t(b.get("prononciation")),
        "age": t(b.get("age")),
        "pour": t(b.get("pour")),
        "lien": t(b.get("lien")),
        "occasion": t(b.get("occasion")),
        "de_la_part_de": "" if anonyme else t(b.get("de_la_part_de")),
        "cadeau_anonyme": anonyme,
        "passions": [t(x) for x in (b.get("passions") or [])],
        "qualites": [t(x) for x in (b.get("qualites") or [])],
        "entourage": ent,
        "anecdotes": t(b.get("anecdotes")),
        "message_fin": t(b.get("message_fin")),
        "a_eviter": t(b.get("a_eviter")),
        "pack": ctrl.pack or "",
        "mode": t(b.get("mode")),
        "chanter": t(b.get("chanter")),
        "style": t(b.get("style_client")),
        "ton": t(b.get("ton")),
        "regles": {
            "controle_version": cp.VERSION,
            "prenom": ctrl.P,
            "prenom_chante": S,
            "prenom_chante_initial": S,
            "prononciation": t(b.get("prononciation")),
            "entourage_noms": noms,
            "entourage_noms_incertains": incertains,
            "appellations_client": {g: sorted(v) for g, v in sorted(appels.items())},
            "a_eviter_termes": ctrl.termes_a_eviter(),
            "exempts_forts": sorted(ctrl.exempts_forts),
            "exempts_faibles": sorted(ctrl.exempts_faibles),
            "mots_paroles_client": sorted({cp.fold(w) for w in cp.mots(ctrl.texte_client_paroles)}) if ctrl.mode_b else [],
            "genre": ctrl.genre or "",
            "adulte": bool(ctrl.adulte),
            "pack": ctrl.pack or "",
            "mode_b": bool(ctrl.mode_b),
            "tel_quel": bool(ctrl.tel_quel),
            "version_courte": bool(ctrl.version_courte),
            "express": bool(ctrl.express),
            "age": t(b.get("age")),
            "occasion": t(b.get("occasion")),
            "message_fin": t(b.get("message_fin")),
            "controle_ignorer": ignorer,
            "remplacements": remplacements,
        },
    }
    lg = langues_de(ctrl)
    if lg:
        lp, lc, pays = lg
        brief_ia["langue"] = lp
        if pays:
            brief_ia["pays"] = pays
        brief_ia["regles"]["langue"] = lp
        brief_ia["regles"]["langue_client"] = lc
    return brief_ia, ctrl


def chanson_initiale(dossier: Path, brief, brief_ia, paroles):
    ch = {
        "dossier": dossier.name,
        "prenom": brief_ia["prenom"],
        "statut": "en_attente",
        "version_courante": 1,
        "versions": [{
            "n": 1, "par": "tadasong", "le": maintenant_paris(),
            "titre": cp.texte_champ((brief or {}).get("titre")),
            "prenom_chante": brief_ia["prenom_chante"],
            "paroles": paroles,
            "remplacements": brief_ia["regles"]["remplacements"],
        }],
        "retouches_ia": 0,
        "retouches_max": RETOUCHES_MAX,
        "appels_ia": 0,
        "demandes": [],
        "derogations": [],
        "valide_le": None,
        "valide_version": None,
        "brief_ia": brief_ia,
    }
    lc = (brief_ia.get("regles") or {}).get("langue_client")
    if lc:   # commande v2 ou non française : langue des messages de l’espace paroles (src/i18n.js)
        ch["langue_client"] = lc
    return ch


def valeur_metachamp(dossiers, actuel=None, rouvrir=False):
    valeur = actuel if isinstance(actuel, dict) else {"v": 1, "chansons": {}}
    valeur.setdefault("v", 1)
    valeur.setdefault("chansons", {})
    for d in dossiers:
        d = Path(d)
        brief, props, paroles, style = charger_dossier(d)
        cid = cp.texte_champ((brief or {}).get("commande_id_quiz")).strip()
        if not cid:
            raise Erreur(f"{d} : brief.json → commande_id_quiz manquant (le _commande_id de la ligne)")
        if not paroles.strip():
            raise Erreur(f"{d} : paroles.txt vide")
        vc = bool((brief or {}).get("version_courte"))
        res = cp.Controle(brief, props, paroles, style, vc).lancer().resultat(d.name)
        if res["code_sortie"] != 0:
            raise Erreur(f"{d} : controle_paroles.py n’est pas au code 0 : corriger avant de publier les paroles")
        brief_ia, _ = construire_brief_ia(brief, props, paroles, vc)
        ch = valeur["chansons"].get(cid)
        if ch is None:
            valeur["chansons"][cid] = chanson_initiale(d, brief, brief_ia, paroles)
            continue
        # nouvelle version écrite par l’humain (E2b) : l’historique, les compteurs et les dérogations restent
        cour = next((v for v in ch["versions"] if v["n"] == ch["version_courante"]), ch["versions"][-1])
        titre = cp.texte_champ((brief or {}).get("titre"))
        ch["brief_ia"] = brief_ia
        if (brief_ia.get("regles") or {}).get("langue_client"):
            ch["langue_client"] = brief_ia["regles"]["langue_client"]
        if cour.get("paroles") == paroles and cour.get("titre") == titre:
            if rouvrir and ch.get("statut") == "a_revoir":  # demande traitée sans changer les paroles (ex. musique)
                ch["statut"] = "en_attente"
                ch.pop("a_revoir_raison", None)
            continue
        n = max(v["n"] for v in ch["versions"]) + 1
        ch["versions"].append({"n": n, "par": "humain", "le": maintenant_paris(), "titre": titre,
                               "prenom_chante": brief_ia["prenom_chante"], "paroles": paroles,
                               "remplacements": brief_ia["regles"]["remplacements"]})
        ch["version_courante"] = n
        ch["statut"] = "en_attente"
        ch["valide_le"] = ch["valide_version"] = None
        ch.pop("verrou", None)
        ch.pop("a_revoir_raison", None)
    texte = json.dumps(valeur, ensure_ascii=False, separators=(",", ":"))
    if len(texte.encode()) > 120_000:
        raise Erreur(f"valeur trop grande ({len(texte.encode())} octets, 128 Ko maximum pour un métachamp json)")
    return valeur


# ---------------------------------------------------------------------------------------------------- appliquer
def appliquer(dossier: Path, valeur):
    brief_p = dossier / "brief.json"
    brief = cp.lire_json(brief_p)
    cid = cp.texte_champ(brief.get("commande_id_quiz")).strip()
    ch = (valeur.get("chansons") or {}).get(cid)
    if not ch:
        raise Erreur(f"chanson {cid} absente de la valeur du métachamp")
    if ch.get("statut") != "validees":
        raise Erreur(f"chanson {cid} : statut « {ch.get('statut')} » (pas validée par le client)")
    v = next((x for x in ch["versions"] if x["n"] == ch.get("valide_version")), None)
    if not v:
        raise Erreur(f"chanson {cid} : version validée introuvable")
    for nom in ("paroles.txt", "brief.json"):
        src = dossier / nom
        if src.exists():
            (dossier / (nom + ".avant-espace")).write_bytes(src.read_bytes())
    (dossier / "paroles.txt").write_text(v["paroles"].rstrip("\n") + "\n", encoding="utf-8")
    brief["titre"] = v.get("titre") or brief.get("titre")
    if v.get("prenom_chante"):
        brief["prenom_suno"] = v["prenom_chante"]
    rp = dict(brief.get("remplacements_pdf") or {})
    for k, x in (v.get("remplacements") or {}).items():
        if k != brief.get("prenom_suno") and k != x:
            rp.setdefault(k, x)
    brief["remplacements_pdf"] = rp
    brief["validation"] = "client"
    brief["valide_le"] = ch.get("valide_le")
    brief_p.write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{dossier.name} : version {v['n']} ({v['par']}) recopiée dans paroles.txt ; brief.json mis à jour.")
    if ch.get("derogations"):
        print("Écarts au questionnaire acceptés dans l’espace paroles (à reporter dans proprietes.json, SKILL §7.3 "
              "étape 2, avant controle_paroles.py) :")
        for d in ch["derogations"]:
            print(f"  - {d.get('texte') or d.get('forme')}")


# ---------------------------------------------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description="Espace paroles Tadasong (outils côté Mac)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("secret")
    s.add_argument("--remplacer", action="store_true")
    s.add_argument("--vers-wrangler", action="store_true")
    s = sub.add_parser("lien")
    s.add_argument("dossier")
    s.add_argument("--jours", type=int, default=30)
    s.add_argument("--page", default=PAGE)
    s = sub.add_parser("metachamp")
    s.add_argument("dossiers", nargs="+")
    s.add_argument("--actuel", help="valeur actuelle du métachamp (JSON) lue sur la commande")
    s.add_argument("--rouvrir", action="store_true", help="remet « à revoir » en attente même si les paroles n’ont pas changé")
    s = sub.add_parser("brief-ia")
    s.add_argument("dossier")
    s = sub.add_parser("appliquer")
    s.add_argument("dossier")
    s.add_argument("valeur", help="valeur du métachamp tadasong.paroles (fichier JSON)")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "secret":
            if a.vers_wrangler:
                if not sys.stdin.isatty() or sys.stdout.isatty():
                    raise Erreur("--vers-wrangler s’utilise seulement dans votre terminal, avec un tube : "
                                 "… secret --vers-wrangler | npx wrangler secret put PAROLES_HMAC_SECRET")
                sys.stdout.write(lire_secret())
                return 0
            creer_secret(a.remplacer)
            print(f"Secret créé dans {FICHIER_SECRET} (droits 600). Il n’est pas affiché.")
            return 0
        if a.cmd == "lien":
            brief = cp.lire_json(Path(a.dossier) / "brief.json")
            gid = cp.texte_champ(brief.get("commande_gid"))
            cid = cp.texte_champ(brief.get("commande_id_quiz")).strip()
            if not gid.startswith("gid://shopify/Order/"):
                raise Erreur("brief.json → commande_gid manquant (gid://shopify/Order/…)")
            if not 1 <= a.jours <= 45:
                raise Erreur("--jours entre 1 et 45")
            print(f"{a.page}#c={fabriquer_jeton(lire_secret(), gid.rsplit('/', 1)[1], cid, a.jours)}")
            return 0
        if a.cmd == "metachamp":
            actuel = json.loads(Path(a.actuel).read_text(encoding="utf-8")) if a.actuel else None
            print(json.dumps(valeur_metachamp(a.dossiers, actuel, a.rouvrir), ensure_ascii=False, separators=(",", ":")))
            return 0
        if a.cmd == "brief-ia":
            brief, props, paroles, _ = charger_dossier(Path(a.dossier))
            bi, _ = construire_brief_ia(brief, props, paroles, bool((brief or {}).get("version_courte")))
            print(json.dumps(bi, ensure_ascii=False, indent=2))
            return 0
        if a.cmd == "appliquer":
            appliquer(Path(a.dossier), json.loads(Path(a.valeur).read_text(encoding="utf-8")))
            return 0
    except (Erreur, cp.EntreeInvalide) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
