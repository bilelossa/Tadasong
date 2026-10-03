"""Paroles du Premium : structure NORMALE d'une chanson complète (décision du 02/10/2026). Données FICTIVES (Adam).

Le Worker (paroles-ia/src/controle.js) est aligné depuis le 03/10/2026 : le même cas est aussi dans
pipeline/tests_controle/cas/40_premium_structure_complete/, relu par le test de parité du Worker
(paroles-ia/tests/parite.test.js).
Lancer :  python3 -m unittest discover -s pipeline/tests_anime -v
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PIPELINE = Path(__file__).resolve().parent.parent
ADAM = PIPELINE / "tests_controle" / "cas" / "02_adam_complet"
PRE = "[Pre-Chorus]\nAttache ta ceinture, le compte à rebours commence\nLe ciel entier t'attend pour la plus grande des danses\n\n"


class TestPremiumStructureNormale(unittest.TestCase):
    def controle(self, paroles, style):
        d = Path(tempfile.mkdtemp(prefix="premium_"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        shutil.copy(ADAM / "brief.json", d / "brief.json")
        (d / "paroles.txt").write_text(paroles, encoding="utf-8")
        (d / "style.txt").write_text(style, encoding="utf-8")
        r = subprocess.run([sys.executable, str(PIPELINE / "controle_paroles.py"), str(d)], capture_output=True, text=True)
        res = json.loads((d / "controle_paroles.json").read_text(encoding="utf-8"))
        return r.returncode, res

    def codes(self, res, niveau):
        return {c["controle"] for c in res.get("constats", []) if c.get("niveau") == niveau}

    def test_structure_complete_sans_no_intro(self):
        par = (ADAM / "paroles.txt").read_text(encoding="utf-8")
        i = par.index("[Chorus]")
        par = par[:i] + PRE + par[i:]                       # pré-refrain AVANT le 1er refrain : structure normale
        style = (ADAM / "style.txt").read_text(encoding="utf-8").replace(", no intro, vocals start immediately", "")
        self.assertNotIn("no intro", style)
        code, res = self.controle(par, style)
        self.assertEqual(code, 0, res)
        tout = self.codes(res, "a_corriger") | self.codes(res, "a_verifier")
        self.assertFalse({"structure.premium", "style.premium"} & tout, tout)

    def test_ancienne_structure_toujours_acceptee(self):
        code, res = self.controle((ADAM / "paroles.txt").read_text(encoding="utf-8"),
                                  (ADAM / "style.txt").read_text(encoding="utf-8"))
        self.assertEqual(code, 0, res)


if __name__ == "__main__":
    unittest.main()
