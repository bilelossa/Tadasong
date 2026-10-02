#!/usr/bin/env python3
"""Prépare la comparaison Python / JavaScript du contrôle des paroles (test tests/parite.test.js).

Pour chaque cas FICTIF de pipeline/tests_controle/cas/ : construit le brief_ia (comme pour le vrai métachamp) et
lance le contrôle Python complet. Écrit un seul JSON sur la sortie standard. Rien n’est écrit sur le disque.
"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "pipeline"))
sys.path.insert(0, str(ICI.parent / "outils"))
import controle_paroles as cp  # noqa: E402
import espace_paroles as ep  # noqa: E402

CAS = RACINE / "pipeline" / "tests_controle" / "cas"


def main():
    sortie = []
    for d in sorted(p for p in CAS.iterdir() if p.is_dir()):
        att = json.loads((d / "attendu.json").read_text(encoding="utf-8")) if (d / "attendu.json").exists() else {}
        dossier = RACINE / att["dossier"] if att.get("dossier") else d
        vc = "--version-courte" in (att.get("options") or [])
        try:
            brief, props, paroles, style = ep.charger_dossier(dossier)
            ctrl = cp.Controle(brief, props, paroles, style, vc or bool((brief or {}).get("version_courte"))).lancer()
            res = ctrl.resultat(d.name)
            brief_ia, _ = ep.construire_brief_ia(brief, props, paroles, vc or bool((brief or {}).get("version_courte")))
        except Exception as e:  # cas d’entrée illisible : hors comparaison
            sortie.append({"cas": d.name, "erreur": str(e)})
            continue
        sortie.append({
            "cas": d.name,
            "paroles": paroles,
            "titre": cp.texte_champ((brief or {}).get("titre")),
            "prenom_chante": brief_ia["prenom_chante"],
            "brief_ia": brief_ia,
            "constats": [{"niveau": c["niveau"], "controle": c["controle"]} for c in res["constats"]],
        })
    json.dump(sortie, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
