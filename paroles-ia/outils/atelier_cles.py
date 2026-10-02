#!/usr/bin/env python3
"""Clés du Worker « tadasong-atelier » (boutique/ROUTINE-CLOUD.md §3.1, §6.1 étape 4 ; paroles-ia/ATELIER.md).

Deux clés, fabriquées ici avec 32 octets aléatoires (43 caractères après le préfixe) :
  ATELIER_CLE  « atl1_… »  votre clé : elle est dans votre lien secret …/atelier#k=atl1_…  (rangé dans Mots de passe)
  ROUTINE_CLE  « rtn1_… »  la clé du pont : rangée dans ~/.tadasong/routine.env (600) et dans l’environnement cloud
                           (API credential « Pont Atelier »)

Les valeurs ne s’affichent jamais, sauf UNE fois, dans VOTRE terminal, au moment où vous devez les ranger.
Ces commandes refusent de marcher si elles ne sont pas tapées par vous dans le Terminal (Claude ne peut donc pas les
voir en lançant l’outil à votre place).

Usage (depuis ~/Documents/Tadasong/paroles-ia) :
  python3 outils/atelier_cles.py atelier --vers-wrangler | npx wrangler secret put ATELIER_CLE -c wrangler.atelier.toml
        fabrique une NOUVELLE clé de l’Atelier, l’envoie au Worker par le tube et affiche UNE fois le lien secret
        à ranger dans l’appli Mots de passe. Relancer = nouvelle clé : tous les appareils sont déconnectés.
  python3 outils/atelier_cles.py routine
        crée ~/.tadasong/routine.env (600) et affiche UNE fois la clé du pont, à coller dans l’API credential
        « Pont Atelier » de l’environnement cloud. Refuse si le fichier existe (--remplacer pour en refaire une).
  python3 outils/atelier_cles.py routine --vers-wrangler | npx wrangler secret put ROUTINE_CLE -c wrangler.atelier.toml
        envoie la clé du fichier au Worker, par le tube (rien à l’écran).
  python3 outils/atelier_cles.py verifier
        dit si ~/.tadasong/routine.env existe, ses droits et le format de la clé (jamais la valeur).

Codes de sortie : 0 fait · 1 fichier absent ou incorrect (verifier) · 2 refus (pas un vrai terminal, fichier déjà là…).
"""
from __future__ import annotations

import argparse
import os
import re
import secrets
import stat
import sys
from pathlib import Path

ADRESSE = "https://tadasong-atelier.serveur-traduction.workers.dev/atelier"
MOTIF = {"atl1_": re.compile(r"^atl1_[A-Za-z0-9_-]{36,200}$"), "rtn1_": re.compile(r"^rtn1_[A-Za-z0-9_-]{36,200}$")}


DIFFERENTS_MIN = 12  # même règle que le Worker (src/atelier/session.js, cleSolide)


def solide(cle: str, prefixe: str) -> bool:
    """Bon format ET au moins 12 caractères différents après le préfixe (le Worker refuse sinon)."""
    return bool(MOTIF[prefixe].match(cle)) and len(set(cle[len(prefixe):])) >= DIFFERENTS_MIN


class Erreur(Exception):
    pass


def fichier_routine() -> Path:
    return Path.home() / ".tadasong" / "routine.env"


def fabriquer(prefixe: str) -> str:
    """Nouvelle clé : préfixe + 32 octets aléatoires en base64url (43 caractères)."""
    if prefixe not in MOTIF:
        raise Erreur(f"préfixe inconnu : {prefixe}")
    while True:
        cle = prefixe + secrets.token_urlsafe(32)
        if solide(cle, prefixe):
            return cle


def lire_routine() -> str:
    f = fichier_routine()
    if not f.exists():
        raise Erreur(f"{f} absent : lancer d’abord « atelier_cles.py routine »")
    for ligne in f.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("ROUTINE_CLE="):
            v = ligne.split("=", 1)[1].strip()
            if solide(v, "rtn1_"):
                return v
    raise Erreur(f"{f} ne contient pas de ROUTINE_CLE valable")


def creer_routine(remplacer: bool = False) -> str:
    f = fichier_routine()
    if f.exists() and not remplacer:
        raise Erreur(f"{f} existe déjà (--remplacer pour une nouvelle clé : il faudra alors la changer aussi dans le "
                     f"Worker et dans l’environnement cloud)")
    f.parent.mkdir(mode=0o700, exist_ok=True)
    v = fabriquer("rtn1_")
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as sortie:
        sortie.write("# Clé du pont de la routine (même valeur que le secret ROUTINE_CLE du Worker tadasong-atelier\n"
                     "# et que l’API credential « Pont Atelier » de l’environnement cloud). Ne jamais la copier ailleurs.\n"
                     f"ROUTINE_CLE={v}\n")
    os.chmod(f, 0o600)
    return v


def verifier() -> tuple[int, str]:
    f = fichier_routine()
    if not f.exists():
        return 1, f"{f} : absent"
    droits = stat.S_IMODE(f.stat().st_mode)
    try:
        lire_routine()
        forme = "clé au bon format (rtn1_…)"
    except Erreur:
        return 1, f"{f} : pas de ROUTINE_CLE valable"
    if droits != 0o600:
        return 1, f"{f} : droits {oct(droits)} (attendu 0o600 : chmod 600 {f})"
    return 0, f"{f} : présent, droits 600, {forme}"


def terminal_personne(tube: bool) -> None:
    """Refuse si la commande n’est pas tapée par la personne dans un vrai terminal.
    tube=True : la sortie doit aller dans un tube (vers wrangler), jamais à l’écran."""
    if not sys.stdin.isatty():
        raise Erreur("à taper vous-même dans le Terminal (refusé quand l’entrée n’est pas un vrai terminal)")
    if tube and sys.stdout.isatty():
        raise Erreur("--vers-wrangler s’utilise avec un tube : … --vers-wrangler | npx wrangler secret put … -c wrangler.atelier.toml")
    if not tube and not sys.stdout.isatty():
        raise Erreur("la clé ne s’affiche que dans un vrai terminal (pas de redirection vers un fichier)")


def ecrire_ecran(texte: str) -> None:
    """Écrit sur le terminal lui-même (/dev/tty), pas dans le tube."""
    with open("/dev/tty", "w", encoding="utf-8") as tty:
        tty.write(texte)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Clés du Worker tadasong-atelier")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("atelier")
    s.add_argument("--vers-wrangler", action="store_true", required=True)
    s.add_argument("--adresse", default=ADRESSE, help="adresse de la page (défaut : %(default)s)")
    s = sub.add_parser("routine")
    s.add_argument("--vers-wrangler", action="store_true")
    s.add_argument("--remplacer", action="store_true")
    sub.add_parser("verifier")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "verifier":
            code, texte = verifier()
            print(texte)
            return code
        if a.cmd == "atelier":
            terminal_personne(tube=True)
            if not re.match(r"^https://[a-z0-9.-]+/atelier$", a.adresse):
                raise Erreur("--adresse doit finir par /atelier (https)")
            try:
                open("/dev/tty", "w").close()
            except OSError:
                raise Erreur("terminal introuvable : impossible d’afficher le lien")
            cle = fabriquer("atl1_")
            sys.stdout.write(cle)
            sys.stdout.flush()
            ecrire_ecran(
                "\n  Votre lien secret de l’Atelier (affiché UNE seule fois) :\n\n"
                f"    {a.adresse}#k={cle}\n\n"
                "  1. Copiez-le dans l’appli Mots de passe (nouveau mot de passe : site tadasong-atelier…workers.dev,\n"
                "     identifiant « atelier », mot de passe = la partie après #k=, et le lien complet en note).\n"
                "  2. Ouvrez-le sur l’iPhone. 3. Fermez ce Terminal (effacez l’écran : Cmd+K).\n"
                "  Si wrangler affiche une erreur juste en dessous, la clé n’est PAS enregistrée : relancez la commande.\n\n")
            return 0
        if a.cmd == "routine":
            if a.vers_wrangler:
                terminal_personne(tube=True)
                sys.stdout.write(lire_routine())
                return 0
            terminal_personne(tube=False)
            v = creer_routine(a.remplacer)
            print(f"Clé du pont créée dans {fichier_routine()} (droits 600).\n"
                  "À coller UNE fois dans claude.ai/code → environnement « Tadasong » → Edit → API credentials →\n"
                  "« Pont Atelier » (en-tête Authorization, type Bearer). Elle ne sera plus affichée :\n\n"
                  f"    {v}\n\n"
                  "Puis envoyez-la au Worker :\n"
                  "    python3 outils/atelier_cles.py routine --vers-wrangler | npx wrangler secret put ROUTINE_CLE -c wrangler.atelier.toml\n"
                  "Et effacez l’écran du Terminal (Cmd+K).")
            return 0
    except Erreur as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
