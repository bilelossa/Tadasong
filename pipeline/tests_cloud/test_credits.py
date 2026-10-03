"""Alertes de crédits Higgsfield (pipeline/credits_higgsfield.py) : solde, renouvellement, autre projet, recharge.

Lancer :  python3 -m unittest discover -s pipeline/tests_cloud -v      (données fictives, aucun appel réseau)
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import credits_higgsfield as ch  # noqa: E402

ABONNEMENT = {"display_name": "Subscription Credits", "credits": 270, "action": "grant", "created_at": "2026-09-29T08:00:00Z"}
KLING = {"display_name": "Kling v3.0", "credits": -7.5, "action": "spend", "created_at": "2026-10-02T12:40:16Z"}


class TestCredits(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="credits_"))
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def fichier(self, **k):
        c = {"solde_debut": 140.0, "solde_fin": 136.25, "depense_passage": 3.75, "transactions": [KLING, ABONNEMENT],
             "precedent": {"solde": 140.0, "le": "2026-10-02T09:30:00+02:00"}, "besoins": [],
             "maintenant": "2026-10-02T19:40:00+02:00"}
        c.update(k)
        p = self.d / "credits.json"
        p.write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
        return ch.charger(p)

    def test_bilan_simple(self):
        b = ch.bilan(self.fichier())
        self.assertEqual(b["renouvellement"], "2026-10-29")              # dernier « Subscription » + 1 mois
        self.assertTrue(b["renouvellement_sur"])
        self.assertEqual(b["alertes"], [])
        self.assertEqual(b["chiffres"][0], "Higgsfield : 3,75 crédits ce passage (solde 136,25) · renouvellement ≈ 29/10 (+≈ 1200)")
        self.assertEqual(b["hors_routine"], 0.0)

    def test_autre_projet_repere(self):
        b = ch.bilan(self.fichier(solde_debut=125.0, solde_fin=121.25))
        self.assertEqual(b["hors_routine"], 15.0)
        self.assertTrue(any("hors de la routine cloud" in a and "autre projet" in a for a in b["alertes"]))

    def test_recharge_entre_deux_passages_non_comptee(self):
        recharge = {"display_name": "Top-up", "credits": 500, "action": "grant", "created_at": "2026-10-02T12:00:00Z"}
        b = ch.bilan(self.fichier(solde_debut=640.0, solde_fin=636.25, transactions=[recharge, KLING, ABONNEMENT]))
        self.assertEqual(b["hors_routine"], 0.0)
        self.assertEqual(b["alertes"], [])

    def test_renouvellement_suppose_sans_historique(self):
        b = ch.bilan(self.fichier(transactions=[], precedent=None))
        self.assertEqual(b["renouvellement"], "2026-10-29")
        self.assertFalse(b["renouvellement_sur"])
        self.assertIn("date à confirmer", b["chiffres"][0])
        self.assertIn("inconnu", b["chiffres"][1])
        b = ch.bilan(self.fichier(transactions=[], maintenant="2026-10-30T09:05:00+01:00"))
        self.assertEqual(b["renouvellement"], "2026-11-29")

    def test_premium_et_recharge(self):
        c = self.fichier(solde_fin=87.75, besoins=[{"commande": "1043", "prenom": "Adam", "pack": "premium", "credits": 298}])
        b = ch.bilan(c)
        self.assertEqual(b["manque"], 241)                               # 298 − (87,75 − 30)
        self.assertTrue(any("insuffisants" in a and "500 crédits ≈ 26 €" in a and "n’achète jamais" in a for a in b["alertes"]))
        texte, code = ch.demande_premium(c, 298, "Adam", "1043", eco=225)
        self.assertEqual(code, 4)
        self.assertLessEqual(len(texte), 300)
        self.assertTrue(texte.startswith("Dessin animé 3D d’Adam (#1043), toute la chanson : ≈ 298 crédits (≈ 14,90 €)"))
        self.assertIn("Recharge d’abord", texte)
        self.assertIn("renouvellement ≈ 29/10", texte)
        self.assertIn("autre projet", texte)

    def test_premium_solde_suffisant(self):
        c = self.fichier(solde_fin=640.0)
        texte, code = ch.demande_premium(c, 298, "Lou", "1050")
        self.assertEqual(code, 0)
        self.assertIn("Dessin animé 3D de Lou", texte)
        self.assertIn("Oui = je lance.", texte)
        self.assertNotIn("Recharge", texte)

    def test_solde_bas_et_renouvellement_proche(self):
        b = ch.bilan(self.fichier(solde_fin=20.0, solde_debut=23.75, precedent=None))
        self.assertTrue(any("sous 30" in a for a in b["alertes"]))
        b = ch.bilan(self.fichier(maintenant="2026-10-27T19:40:00+01:00", precedent=None))
        self.assertTrue(any("Renouvellement dans 2 jour(s)" in x for x in b["chiffres"]))

    def test_solde_bas_sans_premium_une_seule_alerte(self):
        b = ch.bilan(self.fichier(solde_fin=20.0, solde_debut=23.75, precedent=None))
        self.assertEqual(b["manque"], 0)
        self.assertEqual(len(b["alertes"]), 1)                           # « sous 30 », pas de « il manque … pour . »
        self.assertFalse(any("insuffisants" in a for a in b["alertes"]))

    def test_hors_routine_mac_ou_autre_projet(self):
        b = ch.bilan(self.fichier(solde_debut=125.0, solde_fin=121.25))
        a = [x for x in b["alertes"] if "hors de la routine cloud" in x]
        self.assertEqual(len(a), 1)
        self.assertIn("Mac, autre projet ou passage interrompu", a[0])

    def test_option_refrains_jamais_perdue(self):
        c = self.fichier(solde_fin=87.75)
        for prenom in ("Adam", "Zoé-Lou, Maël et Anaïs", "Marie-Charlotte, Jean-Baptiste et Anne-Sophie"):
            texte, code = ch.demande_premium(c, 307, prenom, "9043", eco=242)
            self.assertEqual(code, 4)
            self.assertLessEqual(len(texte), 300, texte)
            for attendu in ("≈ 307 crédits", "Recharge d’abord", "manque ≈ 250", "500 ≈ 26 €", "achat par toi",
                            "autre projet", "≈ 242", "refrains réutilisés", "renouvellement ≈ 29/10"):
                self.assertIn(attendu, texte, prenom)
        texte, _ = ch.demande_premium(c, 298, "Adam", "1043", eco=225)  # prénom court : présentation entière gardée
        self.assertTrue(texte.startswith("Dessin animé 3D d’Adam (#1043), toute la chanson : ≈ 298 crédits (≈ 14,90 €)"))

    def test_ligne_de_commande(self):
        self.fichier(solde_fin=87.75)
        with mock.patch("sys.stdout"):
            self.assertEqual(ch.main(["bilan", str(self.d / "credits.json")]), 0)
            self.assertEqual(ch.main(["demande-premium", str(self.d / "credits.json"), "--cout", "298",
                                      "--prenom", "Adam", "--commande", "#1043"]), 4)
        (self.d / "vide.json").write_text("{}", encoding="utf-8")
        with mock.patch("sys.stderr"):
            self.assertEqual(ch.main(["bilan", str(self.d / "vide.json")]), 1)


if __name__ == "__main__":
    unittest.main()
