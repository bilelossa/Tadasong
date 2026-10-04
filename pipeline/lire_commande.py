#!/usr/bin/env python3
"""Lecteur UNIQUE des réponses du questionnaire posées sur une ligne de commande Shopify (propriétés de ligne).

Deux versions de questionnaire coexistent (une même commande peut mêler les deux) :
  v1 (sans « _v ») : clés françaises VISIBLES (« Prénom », « Âge », « Pour », « Cadeau – email »…). Chemin d’avant,
                     inchangé : controle_paroles.brief_depuis_proprietes les lit telles quelles.
  v2 (« _v » = "2") : propriétés CACHÉES, jamais traduites (contrat commun, recherche/international-reperage) :
                     _commande_id, _pack, _v, _langue, _langue_chant, _racine, _fuseau, _prenom, _prononciation, _age,
                     _genre (il|elle|neutre), _lien, _occasion, _occasion_autre, _de_la_part, _mode (a|b), _passions,
                     _qualites, _entourage, _anecdotes, _message_fin, _a_eviter, _p_couplet1, _p_refrain, _p_couplet2,
                     _p_pont, _chanter (tel|rime), _auteur (oui), _style, _voix, _ton, _photo, _v2_souhait, _cadeau,
                     _cadeau_prenom, _cadeau_email, _cadeau_message, _cadeau_quand (ISO 8601 ou « pret »),
                     _cadeau_fuseau, _cadeau_signe (nom|anonyme), _cadeau_de, _cadeau_merci (oui|non).
                     Les propriétés VISIBLES (petit résumé traduit) ne sont JAMAIS lues ici.
Codes de choix : slug du libellé FRANÇAIS du questionnaire (« Un·e adulte (amour, parent, ami·e…) » →
un-e-adulte-amour-parent-ami-e ; un préfixe sans ambiguïté est accepté : « un-e-adulte »). Le libellé français
canonique est rendu, pour que le brief d’une commande française v2 soit IDENTIQUE à celui de la même commande v1.

Méthode : une ligne v2 est d’abord traduite en propriétés v1 ÉQUIVALENTES (exactement ce que l’ancien quiz.js aurait
posé : « 6 ans », « Il », « J’écris mes paroles », « De la part de : Mamie Jo »…), puis lue par le même code que la
v1. Les champs nouveaux s’ajoutent ensuite : langue, langue_chant, racine, fuseau, cadeau_fuseau.

En module :
  version(props) → 0 (v1) ou 2…
  est_ligne_chanson(props)            ligne de la chanson : _commande_id sans _pour
  proprietes_v1_equivalentes(props)   v2 → {clé française: valeur} (v1 rendu tel quel)
  champs_langue(props)                {langue, langue_chant, racine, fuseau, cadeau_fuseau} (v2 ; {} en v1)
  lire_proprietes_v2(props)           lecture complète (v1 ou v2) → champs de brief.json, cadeau compris
  cadeau_depuis(props)                bloc « cadeau » du brief (destinataire, email, message, signature,
                                      remerciement_email, envoi_le, envoi_iso), v1 ou v2
Usage :
  python3 pipeline/lire_commande.py <commande.json> [--commande-id ID] [--sans-brutes]
      <commande.json> : réponse CommandesParEtape, commandes/_passage/lecture.json, get-order, un nœud de commande
      ou les propriétés d’une ligne. Affiche en JSON, pour chaque chanson : version, champs de brief.json
      (SKILL commandes §3 : prenom, age, pour, lien…, cadeau, options, express, renonciation, langue…) et avertissements.
Code de sortie : 0 · 1 si un code de choix est inconnu (à regarder) · 2 entrée illisible.
Bibliothèque standard seulement. Aucun réseau, aucun fichier écrit.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import langues  # noqa: E402

# Libellés français du questionnaire (theme/sections/order-quiz.liquid), dans l’ordre d’affichage.
LIENS = ["Mon enfant", "Mon petit-enfant", "Mon neveu / ma nièce", "Mon filleul / ma filleule",
         "L’enfant d’un·e proche", "Un·e adulte (amour, parent, ami·e…)", "Autre"]
OCCASIONS = ["Anniversaire", "Noël", "Naissance", "Histoire du soir", "Juste pour dire je t’aime", "Autre"]
PASSIONS = ["Les dinosaures", "Les licornes", "L’espace", "Le foot", "La danse", "Les animaux", "Le dessin",
            "La musique", "Les voitures", "La mer", "Les chevaux", "Les super-héros"]
# (valeur du champ, masculin, féminin, neutre) : le libellé dépend de « Pour » comme dans quiz.js (chipLabel)
QUALITES = [("drole", "Drôle", "Drôle", "Drôle"), ("courageux", "Courageux", "Courageuse", "Courageux·se"),
            ("curieux", "Curieux", "Curieuse", "Curieux·se"), ("genereux", "Généreux", "Généreuse", "Généreux·se"),
            ("calin", "Câlin", "Câline", "Câlin·e"), ("reveur", "Rêveur", "Rêveuse", "Rêveur·se"),
            ("malin", "Malin", "Maligne", "Malin·e"), ("gentil", "Gentil", "Gentille", "Gentil·le"),
            ("energique", "Plein d’énergie", "Pleine d’énergie", "Plein·e d’énergie"),
            ("creatif", "Créatif", "Créative", "Créatif·ve"), ("doux", "Doux", "Douce", "Doux·ce"),
            ("bavard", "Bavard", "Bavarde", "Bavard·e")]
STYLES = ["Berceuse", "Comptine", "Pop", "Pop-rock", "Rap enfant", "Variété française", "Reggae doux",
          "Électro joyeuse"]
VOIX = ["Féminine", "Masculine"]
TONS = ["Tendre", "Rigolo", "Épique"]
GENRES = {"il": "Il", "elle": "Elle", "neutre": "Neutre"}
MODES = {"a": "On écrit pour vous", "b": "J’écris mes paroles"}
CHANTER = {"tel": "Tel quel", "rime": "Adapter pour la rime"}
AUTEUR = "Oui (déclaré par le client)"
PHOTO = "Facultative, à envoyer en réponse à l’email des paroles"
DES_QUE_PRET = "Dès que c’est prêt"
OPTIONS = {"express": "Option Express 24 h", "version2": "Option 2e version", "paroles": "Option Paroles illustrées"}
VARIANTES_OPTIONS = {"67609403687303": "express", "67609403720071": "version2", "67609403752839": "paroles"}
OUI = ("oui", "yes", "si", "sí", "true", "1", "on")
# _racine : seulement « / » ou un préfixe de langue de la boutique (« /en », « /en-us ») : jamais un autre domaine.
RACINE_RE = re.compile(r"^/(?:[a-z]{2}(?:-[a-z]{2,3})?/?)?$")
CLES_CADEAU = [("Cadeau – destinataire", "destinataire"), ("Cadeau – email", "email"),
               ("Cadeau – message", "message"), ("Cadeau – signature", "signature"),
               ("Cadeau – remerciement par email", "remerciement_email"), ("Cadeau – envoi le", "envoi_le")]
ISO_RE = re.compile(r"\d{4}-\d{2}-\d{2}T[\d:]+[+-]\d{2}:\d{2}")


def slug(s):
    """Code ASCII stable d’un libellé : minuscules, sans accents, tout le reste → « - », sans tiret au bord."""
    s = unicodedata.normalize("NFKD", str(s or "").lower().replace("œ", "oe").replace("æ", "ae"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"-{2,}", "-", re.sub(r"[^a-z0-9]", "-", s)).strip("-")


def code_vers_libelle(code, libelles):
    """Code → libellé français ; un préfixe sans ambiguïté (« un-e-adulte ») est accepté. None si inconnu."""
    c = slug(code)
    if not c:
        return None
    exacts = [l for l in libelles if slug(l) == c]
    if exacts:
        return exacts[0]
    prefixes = [l for l in libelles if slug(l).startswith(c + "-")]
    return prefixes[0] if len(prefixes) == 1 else None


def _cle(k):
    return re.sub(r"\s+", " ", str(k or "")).strip().lower()


def _v(props, cle):
    """Valeur d’une propriété cachée (clé exacte, sinon en minuscules), texte nettoyé des espaces au bord."""
    if cle in props:
        return str(props.get(cle) if props.get(cle) is not None else "").strip()
    for k, val in props.items():
        if _cle(k) == cle:
            return str(val if val is not None else "").strip()
    return ""


def version(props):
    try:
        return int(float(_v(props, "_v") or 0))
    except ValueError:
        return 2 if _v(props, "_v") else 0


def est_ligne_chanson(props):
    """Ligne de la chanson (contrat) : _commande_id présent et pas de _pour (les options portent _pour)."""
    return bool(_v(props, "_commande_id")) and not _v(props, "_pour")


def _avertir(avertissements, code, message):
    if avertissements is not None and (code, message) not in avertissements:
        avertissements.append((code, message))


def _libelle(props, cle, libelles, quoi, avertissements):
    code = _v(props, cle)
    if not code:
        return ""
    lib = code_vers_libelle(code, libelles)
    if lib is None:
        _avertir(avertissements, "entrees.code_inconnu", f"{quoi} : code « {code[:40]} » inconnu du pipeline "
                 f"(propriété {cle}) : gardé tel quel, à vérifier.")
        return code
    return lib


def _qualite(code, cle_genre):
    c = slug(code)
    for valeur, m, f, n in QUALITES:
        if c in {valeur, slug(m), slug(f), slug(n)}:
            return {"m": m, "f": f}.get(cle_genre, n)
    return None


def _liste(props, cle):
    return [x.strip() for x in _v(props, cle).split("|") if x.strip()]


def _date_lisible(iso, fuseau):
    """Comme quiz.js giftWhenLabel(true) : « samedi 31 octobre 2026 à 09:00 (Europe/Paris) – 2026-10-31T09:00:00+01:00 »."""
    d = datetime.fromisoformat(iso.strip().replace("Z", "+00:00"))
    if d.tzinfo is None:
        d = d.replace(tzinfo=langues.zone(fuseau or "Europe/Paris"))
    if langues.fuseau_valide(fuseau):
        d = d.astimezone(langues.zone(fuseau))
    tm = f"{d.hour:02d}:{d.minute:02d}"
    humain = f"{langues.JOURS['fr'][d.weekday()]} {d.day} {langues.MOIS['fr'][d.month - 1]} {d.year} à {tm}"
    off = d.utcoffset().total_seconds() // 60
    signe, off = ("+" if off >= 0 else "-"), abs(int(off))
    iso_v1 = f"{d.date().isoformat()}T{tm}:00{signe}{off // 60:02d}:{off % 60:02d}"
    return humain + (f" ({fuseau})" if fuseau else "") + " – " + iso_v1


def proprietes_v1_equivalentes(props, avertissements=None):
    """Ligne v2 → propriétés de ligne v1 (clés et valeurs françaises que l’ancien quiz.js aurait posées). Une valeur
    vide n’est pas posée (comme add() de quiz.js) ; mode A / mode B et pack Premium filtrés comme en v1."""
    out = {}

    def add(k, val):
        val = "" if val is None else str(val).strip()
        if val:
            out[k] = val

    genre = _v(props, "_genre").lower()
    if genre and genre not in GENRES:
        _avertir(avertissements, "entrees.code_inconnu", f"Pour : code « {genre[:20]} » inconnu (_genre) : ignoré.")
    cle_genre = {"il": "m", "elle": "f"}.get(genre, "n")
    pack = _v(props, "_pack")
    add("Prénom", _v(props, "_prenom"))
    add("Prononciation", _v(props, "_prononciation"))
    add("Âge", _v(props, "_age") + " ans" if _v(props, "_age") else "")
    add("Pour", GENRES.get(genre))
    add("Lien", _libelle(props, "_lien", LIENS, "Lien", avertissements))
    occ = _libelle(props, "_occasion", OCCASIONS, "Occasion", avertissements)
    add("Occasion", f"Autre : {_v(props, '_occasion_autre')}" if occ == "Autre" and _v(props, "_occasion_autre")
        else occ)
    add("De la part de", _v(props, "_de_la_part"))
    mode = _v(props, "_mode").lower()
    if mode == "b":
        add("Mode", MODES["b"])
        add("Paroles – Couplet 1", _v(props, "_p_couplet1"))
        add("Paroles – Refrain", _v(props, "_p_refrain"))
        add("Paroles – Couplet 2", _v(props, "_p_couplet2"))
        add("Paroles – Pont", _v(props, "_p_pont"))
        chanter = _v(props, "_chanter").lower()
        if chanter and chanter not in CHANTER:
            _avertir(avertissements, "entrees.code_inconnu", f"Chanter : code « {chanter[:20]} » inconnu (_chanter).")
        add("Chanter", CHANTER.get(chanter))
        if _v(props, "_auteur").lower() in OUI:
            add("Auteur des paroles", AUTEUR)
    else:
        if mode not in ("", "a"):
            _avertir(avertissements, "entrees.code_inconnu", f"Mode : code « {mode[:20]} » inconnu (_mode) : "
                     f"« On écrit pour vous » retenu.")
        add("Mode", MODES["a"])
        passions = [code_vers_libelle(x, PASSIONS) or x for x in _liste(props, "_passions")]
        add("Passions", ", ".join(passions))
        add("Qualités", ", ".join(_qualite(x, cle_genre) or x for x in _liste(props, "_qualites")))
        add("Entourage", _v(props, "_entourage"))
        add("Anecdotes", _v(props, "_anecdotes"))
        add("Message de fin", _v(props, "_message_fin"))
        add("À éviter", _v(props, "_a_eviter"))
    add("Style", _libelle(props, "_style", STYLES, "Style", avertissements))
    add("Voix", _libelle(props, "_voix", VOIX, "Voix", avertissements))
    add("Ton", _libelle(props, "_ton", TONS, "Ton", avertissements))
    if pack == "premium" or (not pack and _v(props, "_photo")):
        add("Photo", PHOTO)
    add("2e version – souhait", _v(props, "_v2_souhait"))
    if _v(props, "_cadeau").lower() in OUI:
        anonyme = _v(props, "_cadeau_signe").lower() == "anonyme"
        add("Cadeau – destinataire", _v(props, "_cadeau_prenom"))
        add("Cadeau – email", _v(props, "_cadeau_email"))
        add("Cadeau – message", _v(props, "_cadeau_message"))
        quand = _v(props, "_cadeau_quand")
        if not quand or slug(quand) in ("pret", "ready", "listo"):
            add("Cadeau – envoi le", DES_QUE_PRET)
        else:
            try:
                add("Cadeau – envoi le", _date_lisible(quand, _v(props, "_cadeau_fuseau") or _v(props, "_fuseau")))
            except ValueError:
                _avertir(avertissements, "entrees.cadeau_date", f"Cadeau : date d’envoi illisible « {quand[:40]} » "
                         f"(_cadeau_quand) : à demander à l’acheteur avant de programmer l’email cadeau.")
                add("Cadeau – envoi le", quand)
        add("Cadeau – signature", "Anonyme" if anonyme else "De la part de : " + _v(props, "_cadeau_de"))
        add("Cadeau – remerciement par email",
            "Oui" if (not anonyme and _v(props, "_cadeau_merci").lower() in OUI) else "Non")
    else:
        add("Cadeau – remerciement par email", "Oui" if _v(props, "_cadeau_merci").lower() in OUI else "Non")
    for k in ("_commande_id", "_pack"):
        add(k, _v(props, k))
    return out


def champs_langue(props, avertissements=None):
    """Champs de langue du brief (v2 seulement ; {} pour une ligne v1 = français par défaut partout) :
    langue (emails à l’acheteur, espace paroles), langue_chant (paroles, page et email cadeau ; défaut = langue),
    racine (préfixe des liens à l’acheteur, « / » ou « /en »…), fuseau et cadeau_fuseau (IANA, si valides)."""
    if version(props) < 2:
        return {}
    brute = _v(props, "_langue")
    langue = langues.langue_ou_none(brute) or (slug(brute)[:2] if brute else "fr")
    if brute and not langues.langue_ou_none(brute):
        _avertir(avertissements, "entrees.langue", f"Langue « {brute[:20]} » non prise en charge (_langue).")
    brute_c = _v(props, "_langue_chant")
    langue_chant = langues.langue_ou_none(brute_c) or (slug(brute_c)[:2] if brute_c else langue)
    if brute_c and not langues.langue_ou_none(brute_c):
        _avertir(avertissements, "entrees.langue", f"Langue de la chanson « {brute_c[:20]} » non prise en charge "
                 f"(_langue_chant).")
    racine = _v(props, "_racine")
    if not RACINE_RE.match(racine):
        if racine:
            _avertir(avertissements, "entrees.racine", f"_racine « {racine[:40]} » refusée (attendu « / » ou un "
                     f"préfixe de langue comme « /en ») : préfixe par défaut de la langue.")
        racine = (langues.PREFIXES.get(langue) or "") or "/"
    out = {"langue": langue, "langue_chant": langue_chant, "racine": racine}
    for cle, champ in (("_fuseau", "fuseau"), ("_cadeau_fuseau", "cadeau_fuseau")):
        z = _v(props, cle)
        if langues.fuseau_valide(z):
            out[champ] = z
        elif z:
            _avertir(avertissements, "entrees.fuseau", f"Fuseau « {z[:40]} » inconnu ({cle}) : heure de Paris.")
    return out


def _cle_fr(k):
    return re.sub(r"\s+", " ", langues.fold(k)).strip()


def cadeau_depuis(props):
    """Bloc « cadeau » du brief (SKILL commandes §3) depuis les clés « Cadeau – … » de la ligne (v1, ou v1 équivalente
    d’une ligne v2) : destinataire, email, message, signature, remerciement_email, envoi_le (+ envoi_iso extrait).
    {} si la ligne n’en a aucune."""
    par_cle = {_cle_fr(k): v for k, v in props.items()}
    out = {}
    for cle_fr, champ in CLES_CADEAU:
        v = par_cle.get(_cle_fr(cle_fr))
        if v not in (None, ""):
            out[champ] = str(v).strip()
    if "envoi_le" in out:
        iso = ISO_RE.search(out["envoi_le"])
        out["envoi_iso"] = iso.group(0) if iso else ""
    return out


def lire_proprietes_v2(props, avertissements=None):
    """LE lecteur des réponses d’une ligne de chanson (v1 ou v2) → champs de brief.json : mêmes champs et mêmes
    valeurs françaises qu’en v1 (controle_paroles.brief_depuis_proprietes), plus « cadeau » et, en v2, langue,
    langue_chant, racine, fuseau, cadeau_fuseau. avertissements : liste de (code, message) complétée si un code de
    choix, une langue, une racine ou un fuseau est inconnu."""
    import controle_paroles as cp
    v1 = proprietes_v1_equivalentes(props, avertissements) if version(props) >= 2 else dict(props)
    b = cp.brief_depuis_proprietes(v1)
    b["cadeau"] = cadeau_depuis(v1)
    b.update(champs_langue(props, avertissements))
    return b


# --------------------------------------------------------------------------
# Commande entière (réponse Shopify) → une fiche par chanson
# --------------------------------------------------------------------------
def _attributs(liste_):
    if isinstance(liste_, dict):
        return {str(k): "" if v is None else str(v) for k, v in liste_.items()}
    return {str(a.get("key", a.get("name"))): "" if a.get("value") is None else str(a.get("value"))
            for a in (liste_ or []) if isinstance(a, dict)}


def commandes_dans(data):
    """Tous les nœuds de commande (dict avec « lineItems ») d’une réponse JSON, dans l’ordre."""
    res = []
    if isinstance(data, dict):
        if isinstance(data.get("lineItems"), (dict, list)):
            return [data]
        for v in data.values():
            res += commandes_dans(v)
    elif isinstance(data, list):
        for v in data:
            res += commandes_dans(v)
    return res


def _lignes(noeud):
    li = noeud.get("lineItems")
    noeuds = (li.get("nodes") or li.get("edges") or []) if isinstance(li, dict) else (li or [])
    return [n.get("node", n) for n in noeuds if isinstance(n, dict)]


def _est_chanson_v1_ou_v2(props):
    return est_ligne_chanson(props) or any(_cle_fr(k) == "prenom" for k in props)


def fiches(noeud, commande_id=None):
    """Une fiche par chanson de la commande : {commande, commande_gid, commande_id_quiz, version, brief,
    avertissements}. brief = lire_proprietes_v2 + options, express, renonciation, proprietes_brutes."""
    attrs = _attributs(noeud.get("customAttributes"))
    renonciation = next((v for k, v in attrs.items() if _cle_fr(k) == "renonciation retractation"), "")
    lignes = [(li, _attributs(li.get("customAttributes") or li.get("properties"))) for li in _lignes(noeud)]
    res = []
    for li, props in lignes:
        if not _est_chanson_v1_ou_v2(props) or _v(props, "_pour"):
            continue
        cid = _v(props, "_commande_id")
        if commande_id and cid != commande_id:
            continue
        avert = []
        b = lire_proprietes_v2(props, avert)
        if not b.get("pack"):
            pack = {"67609403163015": "chanson", "67609403621767": "clip", "67609403654535": "premium"}.get(
                str((li.get("variant") or {}).get("id") or "").rsplit("/", 1)[-1])
            if pack:
                b["pack"] = pack
        options = []
        for li2, p2 in lignes:
            if cid and _v(p2, "_pour") == cid:
                code = _v(p2, "_option").lower()
                if code in OPTIONS:
                    # v2 : le code stable « _option » prime sur le titre de la ligne, qui peut être traduit
                    # (« Opción exprés », « 2nd version ») : le libellé français canonique est rendu.
                    options.append(OPTIONS[code])
                    continue
                # v1 (sans « _option ») : titre réel du produit, comme avant ; code de la variante en secours
                code = code or VARIANTES_OPTIONS.get(
                    str((li2.get("variant") or {}).get("id") or "").rsplit("/", 1)[-1], "")
                options.append(str(li2.get("title") or OPTIONS.get(code) or code).strip())
        b["options"] = options
        b["express"] = any("express" in o.lower() for o in options)
        b["renonciation"] = renonciation
        b["proprietes_brutes"] = [{"key": k, "value": v} for k, v in props.items()]
        res.append({"commande": noeud.get("name"), "commande_gid": noeud.get("id"), "commande_id_quiz": cid,
                    "version": version(props), "brief": b,
                    "avertissements": [{"code": c, "message": m} for c, m in avert]})
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description="Réponses du questionnaire (v1 ou v2) → champs de brief.json")
    ap.add_argument("fichier", help="JSON : réponse Shopify, lecture.json, nœud de commande ou propriétés d’une ligne")
    ap.add_argument("--commande-id", help="seulement cette chanson (_commande_id)")
    ap.add_argument("--sans-brutes", action="store_true", help="ne pas recopier proprietes_brutes")
    a = ap.parse_args(argv)
    try:
        data = json.loads(Path(a.fichier).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        print(f"Erreur : {a.fichier} illisible ({e})", file=sys.stderr)
        return 2
    noeuds = commandes_dans(data)
    if not noeuds:
        props = _attributs(data if isinstance(data, (dict, list)) else {})
        if not props:
            print("Erreur : aucune commande ni propriété reconnue", file=sys.stderr)
            return 2
        noeuds = [{"name": None, "id": None, "lineItems": [{"customAttributes": [{"key": k, "value": v}
                                                                                for k, v in props.items()]}]}]
    sortie = [f for n in noeuds for f in fiches(n, a.commande_id)]
    if a.sans_brutes:
        for f in sortie:
            f["brief"].pop("proprietes_brutes", None)
    print(json.dumps(sortie, ensure_ascii=False, indent=2))
    return 1 if any(f["avertissements"] for f in sortie) else 0


if __name__ == "__main__":
    sys.exit(main())
