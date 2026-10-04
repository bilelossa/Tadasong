#!/usr/bin/env python3
"""Lance les cas de test FICTIFS du contrôle des paroles (pipeline/controle_paroles.py).

Usage :
  python3 pipeline/tests_controle/lancer_tests.py            tous les cas
  python3 pipeline/tests_controle/lancer_tests.py 05 11      seulement les cas dont le nom commence par 05 ou 11
  python3 pipeline/tests_controle/lancer_tests.py -v         affiche aussi le rapport de chaque cas

Chaque dossier de cas/ (questionnaire v1, français) et de cas_v2/ (questionnaire v2 : propriétés cachées, anglais,
espagnol, commandes mixtes) contient les entrées d’une commande inventée (brief.json et/ou proprietes.json,
paroles.txt, style.txt) et attendu.json :
  "description"              ce que le cas vérifie (le piège)
  "dossier"                  facultatif : autre dossier à contrôler, relatif à la racine du projet
                             (le cas 01 contrôle directement commandes/_exemple, sans rien y écrire)
  "options"                  options passées au script (ex. ["--version-courte"])
  "code"                     code de sortie attendu (0 = rien à corriger, 1 = à corriger)
  "doit_contenir"            {niveau: [contrôles]} qui doivent apparaître (préfixe : "prenom" couvre "prenom.accent")
  "ne_doit_pas_contenir"     {niveau: [contrôles]} interdits ("" = aucun constat de ce niveau)
  "ligne_prononciation", "questions_contiennent", "informations_contiennent", "messages_contiennent",
  "suggestions_contiennent"  bouts de texte attendus dans le JSON
  "meme_resultat_que"        dossier d’un autre cas (relatif à tests_controle/) : JSON identique (hors « dossier »)
  "json"                     {clé: valeur} attendues au premier niveau du JSON (ex. {"langue": "en"})
  "json_absent"              clés qui ne doivent pas exister (ex. ["langue"] pour une commande 100 % française)
  "email_e2_sans_francais"   true : aucune phrase française dans email_e2 (client anglais ou espagnol)

Aucune donnée réelle : tous les prénoms et familles sont inventés. Rien n’est écrit dans les dossiers.
Code de sortie : 0 si tous les cas passent, 1 sinon.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
SCRIPT = ICI.parent / "controle_paroles.py"
# Mots qui trahissent une phrase française dans l’email d’un client anglais ou espagnol
FRANCAIS_RE = re.compile(r"«|»|\b(vous|nous|votre|vos|prénom|chanté|ça|c’est|c'est|paroles|façon|été|est-ce|"
                         r"personnages|chanson|souhaitez|faut-il)\b", re.I)
NIVEAUX = {"a_corriger": "à corriger", "a_verifier": "à vérifier", "question": "question",
           "a_dire_au_client": "à dire au client", "ok": "OK", "ignore": "ignoré"}


def correspond(code, motif):
    return motif == "" or code == motif or code.startswith(motif + ".")


def verifier(attendu, res, code):
    erreurs = []
    if "code" in attendu and code != attendu["code"]:
        erreurs.append(f"code de sortie {code}, attendu {attendu['code']}")
    constats = res.get("constats", [])
    for niveau, motifs in (attendu.get("doit_contenir") or {}).items():
        for m in motifs:
            if not any(c["niveau"] == niveau and correspond(c["controle"], m) for c in constats):
                erreurs.append(f"manque « {m} » ({NIVEAUX.get(niveau, niveau)})")
    for niveau, motifs in (attendu.get("ne_doit_pas_contenir") or {}).items():
        for m in motifs:
            trop = [c for c in constats if c["niveau"] == niveau and correspond(c["controle"], m)]
            for c in trop:
                erreurs.append(f"en trop ({NIVEAUX.get(niveau, niveau)}) : [{c['controle']}] {c['message']}")
    e2 = res.get("email_e2", {})
    if attendu.get("ligne_prononciation") and attendu["ligne_prononciation"] not in (e2.get("ligne_prononciation") or ""):
        erreurs.append(f"ligne de prononciation sans « {attendu['ligne_prononciation']} »")
    for k, v in (attendu.get("json") or {}).items():
        if res.get(k) != v:
            erreurs.append(f"JSON → {k} = {res.get(k)!r}, attendu {v!r}")
    for k in attendu.get("json_absent") or []:
        if k in res:
            erreurs.append(f"JSON → « {k} » ne devrait pas exister (commande française : sortie inchangée)")
    if attendu.get("email_e2_sans_francais"):
        texte_e2 = " | ".join([e2.get("ligne_prononciation") or ""] + e2.get("questions", []) + e2.get("informations", []))
        m = FRANCAIS_RE.search(texte_e2)
        if m:
            erreurs.append(f"email_e2 contient du français (« {m.group(0)} ») : {texte_e2[:200]}")
    for cle_att, texte in (("questions_contiennent", " | ".join(e2.get("questions", []))),
                           ("informations_contiennent", " | ".join(e2.get("informations", []))),
                           ("messages_contiennent", " | ".join(c["message"] for c in constats)),
                           ("suggestions_contiennent", " | ".join(str(c.get("suggestion", "")) for c in constats))):
        for bout in attendu.get(cle_att) or []:
            if bout not in texte:
                erreurs.append(f"{cle_att.replace('_', ' ')} : « {bout} » introuvable")
    return erreurs


def lancer(d, attendu):
    dossier = RACINE / attendu["dossier"] if attendu.get("dossier") else d
    cmd = [sys.executable, str(SCRIPT), str(dossier), "--json"] + list(attendu.get("options") or [])
    p = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(p.stdout), p, dossier
    except json.JSONDecodeError:
        return {}, p, dossier


def meme_resultat(attendu, res):
    ref_dir = ICI / attendu["meme_resultat_que"]
    ref, _, _ = lancer(ref_dir, json.loads((ref_dir / "attendu.json").read_text(encoding="utf-8")))
    a, b = dict(res), dict(ref)
    a.pop("dossier", None)
    b.pop("dossier", None)
    if not ref:
        return [f"cas de référence {attendu['meme_resultat_que']} illisible"]
    if a == b:
        return []
    diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
    return [f"résultat différent de {attendu['meme_resultat_que']} (clés : {', '.join(sorted(diff))})"]


def main(argv):
    bavard = "-v" in argv
    filtres = [a for a in argv if not a.startswith("-")]
    cas = [p for rep in ("cas", "cas_v2") if (ICI / rep).is_dir()
           for p in sorted((ICI / rep).iterdir()) if p.is_dir() and (p / "attendu.json").exists()]
    if filtres:
        cas = [p for p in cas if any(p.name.startswith(f) for f in filtres)]
    echecs = 0
    for d in cas:
        attendu = json.loads((d / "attendu.json").read_text(encoding="utf-8"))
        res, p, dossier = lancer(d, attendu)
        erreurs = verifier(attendu, res, p.returncode) if res else [f"sortie illisible : {p.stderr.strip()[-300:]}"]
        if res and attendu.get("meme_resultat_que"):
            erreurs += meme_resultat(attendu, res)
        r = res.get("resume", {})
        bilan = (f"{r.get('a_corriger', '?')} à corriger · {r.get('a_verifier', '?')} à vérifier · "
                 f"{r.get('questions', '?')} question(s)")
        print(f"{'OK    ' if not erreurs else 'ÉCHEC '} {d.name:42} code {p.returncode} · {bilan}")
        if erreurs or bavard:
            print(f"       {attendu.get('description', '')}")
            for e in erreurs:
                print(f"       ✗ {e}")
        if bavard:
            rap = subprocess.run([sys.executable, str(SCRIPT), str(dossier), "--pas-de-fichier"]
                                 + list(attendu.get("options") or []), capture_output=True, text=True)
            print("\n".join("       | " + x for x in rap.stdout.splitlines()))
            print()
        echecs += bool(erreurs)
    print(f"\n{len(cas) - echecs}/{len(cas)} cas réussis.")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
