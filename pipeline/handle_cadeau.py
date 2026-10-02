"""Adresse (handle) impossible à deviner pour une page cadeau Shopify, et noms de fichiers anonymes.

Par défaut, AUCUN prénom dans l'adresse : « cadeau- » + 12 caractères tirés au hasard (a-z, 0-9),
avec le module `secrets` (tirage cryptographique). 36^12 ≈ 4,7 milliards de milliards de possibilités.
Pourquoi sans prénom : l'adresse apparaît dans les aperçus WhatsApp, l'historique et les journaux ;
règle du projet : rien de personnel dans les URL (voir boutique/PAGE-CADEAU.md §1).

Usage :
  python3 pipeline/handle_cadeau.py                      -> cadeau-k7m2q9x4w8ra
  python3 pipeline/handle_cadeau.py --json               -> {"code": …, "handle": …, "fichiers": {…}}
  python3 pipeline/handle_cadeau.py --avec-prenom Maël   -> cadeau-mael-k7m2q9x4w8ra (déconseillé)

En module : from handle_cadeau import nouveau_code, handle_depuis_code, noms_fichiers, slug
"""
import argparse
import json
import re
import secrets
import string
import unicodedata

ALPHABET = string.ascii_lowercase + string.digits  # 36 caractères, sûrs dans une URL
LONGUEUR_CODE = 12
PREFIXE = "cadeau-"
MOTIF_CODE = re.compile(r"^[a-z0-9]{%d,32}$" % LONGUEUR_CODE)
MOTIF_HANDLE = re.compile(r"^cadeau-(?:[a-z0-9]+(?:-[a-z0-9]+)*-)?[a-z0-9]{%d,32}$" % LONGUEUR_CODE)


def nouveau_code(longueur=LONGUEUR_CODE):
    """Code aléatoire [a-z0-9] (tirage cryptographique). Au moins une lettre et un chiffre,
    pour qu'il ne ressemble jamais à un mot ni à un numéro de commande."""
    if longueur < LONGUEUR_CODE:
        raise ValueError(f"code trop court (minimum {LONGUEUR_CODE} caractères)")
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(longueur))
        if any(c.isdigit() for c in code) and any(c.isalpha() for c in code):
            return code


def slug(texte, maxi=20):
    """« Maël-Anaïs » -> « mael-anais » (sans accents, minuscules, tirets)."""
    t = unicodedata.normalize("NFKD", texte or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.replace("ß", "ss").replace("æ", "ae").replace("œ", "oe").replace("Æ", "ae").replace("Œ", "oe")
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    return t[:maxi].strip("-")


def handle_depuis_code(code, prenom=None):
    if not MOTIF_CODE.match(code or ""):
        raise ValueError(f"code invalide : {code!r}")
    s = slug(prenom) if prenom else ""
    return f"{PREFIXE}{s + '-' if s else ''}{code}"


def handle_valide(handle):
    return bool(MOTIF_HANDLE.match(handle or ""))


def noms_fichiers(code):
    """Noms donnés aux fichiers dans Shopify (Contenu > Fichiers) : jamais de prénom, jamais de n° de commande.
    Le nom visible au téléchargement est fixé par la page (attribut download)."""
    if not MOTIF_CODE.match(code or ""):
        raise ValueError(f"code invalide : {code!r}")
    base = f"tadasong-{code}"
    return {
        "video": f"{base}-clip.mp4",
        "audio": f"{base}-chanson.mp3",
        "pdf_paroles": f"{base}-paroles.pdf",
        "poster": f"{base}-pochette",  # + extension de l'image (.png / .jpg)
    }


def main():
    ap = argparse.ArgumentParser(description="Adresse secrète d'une page cadeau Tadasong")
    ap.add_argument("--avec-prenom", metavar="PRENOM",
                    help="ajoute le prénom dans l'adresse (déconseillé : données d'enfant dans l'URL)")
    ap.add_argument("--json", action="store_true", help="sortie JSON (code, handle, noms de fichiers)")
    a = ap.parse_args()
    code = nouveau_code()
    handle = handle_depuis_code(code, a.avec_prenom)
    if a.json:
        print(json.dumps({"code": code, "handle": handle, "fichiers": noms_fichiers(code)}, ensure_ascii=False, indent=2))
    else:
        print(handle)


if __name__ == "__main__":
    main()
