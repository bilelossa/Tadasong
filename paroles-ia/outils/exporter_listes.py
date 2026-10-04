#!/usr/bin/env python3
"""Exporte les listes de pipeline/controle_paroles.py (et pipeline/langues.py) vers paroles-ia/src/listes.json.

Une seule source : les marques, personnages, mots « À éviter », familles, occasions et balises Suno sont écrits
dans le contrôle Python (juge final avant Suno). Le Worker relit les mêmes listes pour ses contrôles rapides.

Usage (depuis ~/Documents/Tadasong) :
  python3 paroles-ia/outils/exporter_listes.py            écrit paroles-ia/src/listes.json
  python3 paroles-ia/outils/exporter_listes.py --verifier code 1 si listes.json n’est plus à jour (rien n’est écrit)

À relancer après chaque modification des listes de controle_paroles.py ou de langues.py, puis redéployer le Worker
(npx wrangler deploy). Aucune donnée de commande n’est lue ni écrite.

Structure : les clés de premier niveau sont celles d’avant (listes FRANÇAISES, inchangées : le Worker actuel les lit
telles quelles). Nouvelle clé « langues » : {"fr": {…}, "en": {…}, "es": {…}}, mêmes sous-clés dans les 3 langues
(langues.export_listes : stop, mots_non_noms, familles, occasions, synonymes_eviter, figees_eviter, prefixes_eviter,
passion_mots, qualite_mots, marques, artistes, balises, entete_sans_crochets, prononciation_style, unites_age,
avant_age, nombres 0-120, ordinaux…). En anglais / espagnol, « marques » = liste internationale À AJOUTER à la liste
française de premier niveau ; les familles « À éviter » ont les mêmes clés (concepts) dans les 3 langues.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "pipeline"))
import controle_paroles as cp  # noqa: E402
import langues  # noqa: E402

SORTIE = ICI.parent / "src" / "listes.json"


def construire():
    source = (RACINE / "pipeline" / "controle_paroles.py").read_bytes() + \
        (RACINE / "pipeline" / "langues.py").read_bytes()
    return {
        "_note": "FICHIER GÉNÉRÉ par paroles-ia/outils/exporter_listes.py depuis pipeline/controle_paroles.py. "
                 "Ne pas modifier à la main : modifier le script Python, puis relancer l’export.",
        "controle_version": cp.VERSION,
        "controle_empreinte": hashlib.sha256(source).hexdigest()[:16],
        "apostrophes": cp.APOSTROPHES,
        "tirets": cp.TIRETS,
        "espaces": cp.ESPACES,
        "parentheses_exotiques": list(cp.PAR_EXOTIQUES),
        "crochets_exotiques": list(cp.CROCHETS_EXOTIQUES),
        "stop": sorted(cp.STOP),
        "suffixes": list(cp.SUFFIXES),
        "marques": [[nom, list(variantes), bool(pp)] for nom, variantes, pp in cp.MARQUES],
        "marques_mots_courants": sorted(cp.MARQUES_MOTS_COURANTS),
        "marques_forme_exacte": sorted(cp.MARQUES_FORME_EXACTE),
        "artistes": sorted(cp.ARTISTES),
        "passion_mots": cp.PASSION_MOTS,
        "synonymes_eviter": cp.SYNONYMES_EVITER,
        "figees_eviter": sorted([list(p) for p in cp.FIGEES_EVITER]),
        "familles": cp.FAMILLES,
        "appellations": cp.APPELLATIONS,
        "parente_appel": {k: sorted(v) for k, v in cp.PARENTE_APPEL.items()},
        "occasions": cp.OCCASIONS,
        "balises_en": [m for m, _ in cp.BALISES_EN],
        "balises_en_types": [t for _, t in cp.BALISES_EN],
        "modifs_en": cp.MODIFS_EN,
        "balises_fr": [[m, t, s] for m, t, s in cp.BALISES_FR],
        "entete_sans_crochets": cp.ENTETE_SANS_CROCHETS.pattern,
        "lignes_section": {k: list(v) for k, v in cp.LIGNES_SECTION.items()},
        "ignorables": sorted(cp.IGNORABLES),
        "lexique": {k: list(v) for k, v in sorted(cp.LEXIQUE.items())},
        "adverbes": sorted(cp.ADVERBES),
        "roles_lx": sorted(cp.ROLES_LX),
        "determinants": sorted(cp.DETERMINANTS),
        "det_simples": sorted(cp.DET_SIMPLES),
        "adj_relation": sorted(cp.ADJ_RELATION),
        "mots_non_noms": sorted(cp.MOTS_NON_NOMS),
        "impersonnel": cp.IMPERSONNEL_RE.pattern,
        "langues": {lg: langues.export_listes(lg) for lg in langues.LANGUES},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--verifier", action="store_true", help="vérifie seulement que listes.json est à jour")
    a = ap.parse_args()
    texte = json.dumps(construire(), ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    if a.verifier:
        actuel = SORTIE.read_text(encoding="utf-8") if SORTIE.exists() else ""
        if actuel != texte:
            print("listes.json n’est PAS à jour : relancer python3 paroles-ia/outils/exporter_listes.py")
            return 1
        print("listes.json à jour.")
        return 0
    SORTIE.write_text(texte, encoding="utf-8")
    print(f"Écrit : {SORTIE} ({len(texte)} octets)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
