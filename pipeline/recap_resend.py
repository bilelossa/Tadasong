#!/usr/bin/env python3
"""Email récapitulatif de la routine cloud, envoyé à la personne à CHAQUE passage (boutique/ROUTINE-CLOUD.md §4.7).

Python 3 standard. Réutilise pipeline/email_resend.py (clé, mode proxy, envoi, codes, gabarit) : aucune clé ici.
  python3 pipeline/recap_resend.py envoyer commandes/_passage/recap.json --dry-run   (aperçu, rien n'est envoyé)
  python3 pipeline/recap_resend.py envoyer commandes/_passage/recap.json             (envoi par Resend)
Options : --config F (réglages, défaut pipeline/emails/config.json) · --a adresse (test : autre destinataire).

Envoyé de config.json → expediteur à config.json → recap_a (défaut bonjour@tadasong.com, la boîte de l'iPhone).
Clé anti-doublon : tadasong/recap/<identifiant du passage> (relancer la même commande ne renvoie rien de plus).
Contenu : l'adresse de l'Atelier SANS la clé (config.json → atelier_url ; tout ce qui suit # ou ? est retiré) et le lien
de la session claude.ai. Pas de pixel, pas de lien de suivi.

recap.json (v1, figé) :
  {"v": 1, "passage": "2026-10-11T09:05:00+02:00", "session_url": "https://claude.ai/code/session_…",
   "titre": "2 choses à faire", "a_faire": ["…"], "fait": ["…"], "attente": ["…"], "alertes": ["…"], "chiffres": ["…"]}
Objet : « Tadasong · passage de 9 h : 2 choses à faire » ; « … : rien à faire » ; « ⚠️ Tadasong · passage de 19 h :
problème » dès qu'il y a une alerte.

Aperçu (--dry-run, ou avant chaque envoi) : <dossier de recap.json>/recap_apercu/ (recap.html, recap.txt, requete.json).
Après l'envoi : <dossier de recap.json>/recap_envoye.json (identifiant Resend, clé anti-doublon, heure).

Codes de sortie (ceux d'email_resend.py) : 0 fait · 1 recap.json ou réglages incorrects · 2 clé absente ou refusée ·
4 refus de Resend · 5 quota · 6 Resend ou réseau indisponible (relancer la même commande) · 7 déjà envoyé · 8 bug
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import traceback
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import email_resend as er  # noqa: E402

FORMAT = 1
LISTES = ("alertes", "a_faire", "fait", "attente", "chiffres")
MAX_LIGNES = 60
MAX_LIGNE = 300
RECAP_DEFAUT = "bonjour@tadasong.com"
Arret = er.Arret
OK, E_USAGE, E_DEJA, E_BUG, E_SERVEUR = er.OK, er.E_USAGE, er.E_DEJA, er.E_BUG, er.E_SERVEUR


# ----------------------------------------------------------------------------------------------------------
# Lecture et contrôle de recap.json
# ----------------------------------------------------------------------------------------------------------
def lire_recap(chemin):
    p = Path(chemin)
    try:
        r = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Arret(E_USAGE, f"recap.json introuvable : {p}")
    except (ValueError, UnicodeDecodeError) as e:
        raise Arret(E_USAGE, f"recap.json illisible ({p}) : {e}")
    if not isinstance(r, dict) or r.get("v") != FORMAT:
        raise Arret(E_USAGE, f"recap.json : version {r.get('v') if isinstance(r, dict) else '?'!r} inconnue (v = 1 attendu) : "
                             f"rien n’est envoyé")
    quand = er.lire_date(str(r.get("passage") or ""), "recap.json → passage") if r.get("passage") else None
    if quand is None:
        raise Arret(E_USAGE, "recap.json → passage (heure du passage, ex. 2026-10-11T09:05:00+02:00) manquant")
    propre = {"passage": quand}
    for cle in LISTES:
        v = r.get(cle) or []
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            raise Arret(E_USAGE, f"recap.json → {cle} : liste de lignes de texte attendue")
        lignes = [er.une_ligne(x, MAX_LIGNE) for x in v if er.une_ligne(x, MAX_LIGNE)]
        if len(lignes) > MAX_LIGNES:
            lignes = lignes[:MAX_LIGNES] + [f"… et {len(lignes) - MAX_LIGNES} ligne(s) de plus (voir la session)"]
        propre[cle] = lignes
    propre["titre"] = er.une_ligne(r.get("titre") or "", 80)
    s = str(r.get("session_url") or "").strip()
    propre["session_url"] = s if (s.startswith("https://claude.ai/") and len(s) < 300 and not re.search(r"\s", s)) else ""
    if s and not propre["session_url"]:
        er.dire("recap.json → session_url ignoré (seule une adresse https://claude.ai/… est acceptée)")
    return propre


# ----------------------------------------------------------------------------------------------------------
# Construction de l'email
# ----------------------------------------------------------------------------------------------------------
TITRES = {"alertes": "⚠️ Problèmes", "a_faire": "À faire pour vous", "fait": "Fait pendant ce passage",
          "attente": "En attente", "chiffres": "Chiffres"}
COULEURS = {"alertes": ("#FDECEC", "#B42318"), "a_faire": ("#F4EEFB", "#45185A")}


def adresse_atelier(config):
    """config.json → atelier_url, SANS jamais la clé : tout ce qui suit # ou ? est retiré. Vide = pas de bouton."""
    brut = str(config.get("atelier_url") or "").strip()
    if not brut:
        return ""
    u = urlsplit(brut)
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        raise Arret(E_USAGE, "config.json → atelier_url : adresse https:// attendue (ou vide)")
    if u.query or u.fragment:
        er.dire("config.json → atelier_url contenait « ? » ou « # » : retirés (la clé de l’Atelier ne part jamais par email)")
    return urlunsplit((u.scheme, u.netloc, u.path, "", ""))


def bloc_html(cle, lignes):
    if not lignes:
        return ""
    fond, couleur = COULEURS.get(cle, ("#FFFCF7", "#45185A"))
    items = "".join(f'<li style="margin:0 0 6px;">{er.esc(l)}</li>' for l in lignes)
    return (f'        <tr>\n          <td class="tds-pad" style="padding:8px 32px 10px;">\n'
            f'            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="background:{fond};border-radius:12px;">\n              <tr><td style="padding:14px 18px;'
            f'font-family:Figtree,Arial,Helvetica,sans-serif;font-size:16px;line-height:1.5;color:#241330;">\n'
            f'                <p style="margin:0 0 8px;font-weight:700;color:{couleur};">{er.esc(TITRES[cle])}</p>\n'
            f'                <ul style="margin:0;padding:0 0 0 20px;">{items}</ul>\n'
            f'              </td></tr>\n            </table>\n          </td>\n        </tr>')


def bloc_texte(lignes):
    return "\n".join(f"- {l}" for l in lignes)


def heure_passage(d):
    return f"{d.astimezone(er.PARIS).hour} h"


def objet_et_titre(r):
    n = len(r["a_faire"])
    compte = "rien à faire" if n == 0 else ("1 chose à faire" if n == 1 else f"{n} choses à faire")
    titre = r["titre"] or compte
    h = heure_passage(r["passage"])
    if r["alertes"]:
        return f"⚠️ Tadasong · passage de {h} : problème", titre
    return f"Tadasong · passage de {h} : {titre}", titre


def ident_passage(r):
    """Identifiant stable du passage (clé anti-doublon) : son heure, à la seconde, en heure de Paris."""
    return r["passage"].astimezone(er.PARIS).strftime("%Y%m%dT%H%M%S")


def construire(r, config, a_qui, now):
    objet, titre = objet_et_titre(r)
    v = er.variables_communes(config, {}, now)
    v.update(pour_acheteur=False, commande="", titre=titre, objet=objet,
             passage_date=er.date_fr(r["passage"], ref=now), atelier_url=adresse_atelier(config),
             session_url=r["session_url"])
    for cle in LISTES:
        v["html_" + cle] = bloc_html(cle, r[cle])
        v["texte_" + cle] = bloc_texte(r[cle])
    premiere = (r["alertes"] or r["a_faire"] or ["Rien à faire pour vous."])[0]
    v["apercu"] = er.une_ligne(premiere, 160)
    contenu_html = er.rendre(er.lire_modele("recap.html"), v, True, "recap.html")
    contenu_txt = er.rendre(er.lire_modele("recap.txt"), v, False, "recap.txt")
    base = dict(v, html_contenu=contenu_html, contenu=contenu_txt.strip())
    # gabarit commun des emails, version française (pipeline/emails/fr/) : le récap est pour la personne, en français
    page = er.rendre(er.lire_modele("_base.html", "fr"), base, True, "_base.html")
    texte = er.rendre(er.lire_modele("_base.txt", "fr"), base, False, "_base.txt")
    texte = re.sub(r"\n{3,}", "\n\n", texte).strip() + "\n"
    corps = {"from": config.get("expediteur") or "", "to": [a_qui], "subject": objet, "html": page, "text": texte,
             "reply_to": config.get("repondre_a") or "", "tags": [{"name": "modele", "value": "recap"}]}
    return corps


# ----------------------------------------------------------------------------------------------------------
# Envoi
# ----------------------------------------------------------------------------------------------------------
def cmd_envoyer(a, config):
    now = er.maintenant()
    chemin = Path(a.recap).resolve()
    r = lire_recap(chemin)
    if a.a:
        a_qui = er.adresse_email(a.a, "--a")
    else:
        a_qui = er.adresse_email(config.get("recap_a") or RECAP_DEFAUT, "config.json → recap_a")
    corps = construire(r, config, a_qui, now)
    if a.a:
        corps["subject"] = "[TEST] " + corps["subject"]
    idem = f"tadasong/recap/{ident_passage(r)}" + (f"/test-{er.slug(a_qui)[:20]}" if a.a else "")
    url = config["api"].rstrip("/") + "/emails"
    apercu = chemin.parent / "recap_apercu"
    er.ecrire(apercu / "recap.html", corps["html"])
    er.ecrire(apercu / "recap.txt", corps["text"])
    er.ecrire(apercu / "requete.json", json.dumps(er.requete_lisible("POST", url, corps, idem), ensure_ascii=False, indent=2))
    envoye = chemin.parent / "recap_envoye.json"
    if a.dry_run:
        er.sortie(f"Aperçu (rien n’est envoyé) → {apercu}/ : objet « {corps['subject']} », à {a_qui}")
        return OK
    er.controler_config_envoi(config)
    try:
        deja = json.loads(envoye.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        deja = None
    if isinstance(deja, dict) and deja.get("idempotence") == idem and deja.get("id"):
        er.sortie(f"– récap de ce passage déjà envoyé ({deja.get('le')}, id {deja.get('id')}) : rien n’est renvoyé")
        return E_DEJA
    cle, _ = er.charger_cle("envoi")
    rep = er.appeler(config, "POST", "/emails", cle, corps, idem)
    ident = str(rep.get("id") or "")
    if not ident:
        raise Arret(E_SERVEUR, "Resend a répondu sans identifiant d’email : regardez resend.com → Emails. Relancer la même "
                               "commande ne crée pas de doublon (clé anti-doublon).")
    er.ecrire(envoye, json.dumps({"v": FORMAT, "id": ident, "idempotence": idem, "a": a_qui, "objet": corps["subject"],
                                  "le": er.iso_paris(now)}, ensure_ascii=False, indent=2))
    er.sortie(f"Récap envoyé à {a_qui} ✓ (objet « {corps['subject']} », id {ident})")
    return OK


class Analyseur(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"Commande incorrecte : {message}", file=sys.stderr)
        sys.exit(E_USAGE)


def analyseur():
    p = Analyseur(prog="recap_resend.py", description="Email récapitulatif de la routine cloud (ROUTINE-CLOUD.md §4.7).")
    p.add_argument("--config", help="réglages (défaut : pipeline/emails/config.json)")
    sp = p.add_subparsers(dest="commande", metavar="commande", parser_class=Analyseur)
    sp.required = True
    s = sp.add_parser("envoyer", help="envoie le récap d’un passage (toujours --dry-run d’abord)")
    s.add_argument("recap", help="commandes/_passage/recap.json")
    s.add_argument("--dry-run", action="store_true", help="aperçu seulement, rien n’est envoyé (ni clé ni réseau)")
    s.add_argument("--a", help="test : envoyer à cette adresse au lieu de recap_a")
    return p


def main(argv=None):
    a = analyseur().parse_args(argv)
    try:
        config = er.lire_config(a.config)
        return cmd_envoyer(a, config)
    except Arret as e:
        er.dire(f"✗ {e.message}")
        return e.code
    except KeyboardInterrupt:
        er.dire("Interrompu. Relancez la même commande : la clé anti-doublon évite un double envoi.")
        return E_SERVEUR
    except Exception:
        er.dire("✗ Erreur inattendue (détail ci-dessous, clé masquée).")
        er.dire(traceback.format_exc())
        return E_BUG


if __name__ == "__main__":
    sys.exit(main())
