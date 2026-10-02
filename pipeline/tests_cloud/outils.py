"""Outils communs des tests de la routine cloud. Données 100 % fictives (commande #1101 de « Théo », cas de démo
pipeline/tests_controle/cas/03_theo_demo), clés factices, aucun réseau : tout passe par 127.0.0.1.
HOME et le dossier des commandes pointent vers un dossier temporaire : ni ~/.tadasong ni commandes/ réels ne sont lus.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ICI = Path(__file__).resolve().parent
PIPELINE = ICI.parent
RACINE = PIPELINE.parent
CAS = PIPELINE / "tests_controle" / "cas" / "03_theo_demo"
DONNEES = ICI / "donnees"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(PIPELINE))
sys.path.insert(0, str(PIPELINE / "emails" / "tests"))
from faux_serveurs import BOUTIQUE, FauxPont  # noqa: E402,F401

MAINTENANT = "2026-10-12T09:05:00+02:00"
NUMERO = "1101"
CHANSON = "TS-MG8K2L1Q-A1B2C3D4"
CHANSON_2 = "TS-MG8K2L1Q-E5F6G7H8"
CLE_PONT = "rtn1_FAUSSE_cle_de_pont_pour_les_tests_0123456789"      # factice
SECRET = "FAUX_secret_des_liens_pour_les_tests_0123456789_abcdef"   # factice (≥ 32 caractères)
PRENOM, EMAIL = "Théo", "claire.test@example.com"


def mp3(secondes, debit=128):
    """MP3 fictif (trames MPEG-1 Layer III vides, 44,1 kHz) de la durée voulue, avec une étiquette ID3 vide."""
    idx = {128: 9, 64: 5}[debit]
    longueur = 144 * debit * 1000 // 44100
    trame = bytes([0xFF, 0xFB, idx << 4, 0x00]) + b"\x00" * (longueur - 4)
    n = int(round(secondes * 44100 / 1152))
    return b"ID3\x04\x00\x00\x00\x00\x00\x00" + trame * n


class BaseCloud(unittest.TestCase):
    cle_pont = None          # None = mode proxy (ROUTINE_CLE=proxy) ; sinon la clé factice

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="tds-cloud-"))
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.commandes = self.tmp / "commandes"
        self.commandes.mkdir()
        self.pont = FauxPont(cle=self.cle_pont)
        self.gid = self.pont.ajouter_commande(NUMERO, [(CHANSON, "clip")])
        self.env = {"PATH": os.environ.get("PATH", ""), "HOME": str(self.home), "LANG": "fr_FR.UTF-8",
                    "TADASONG_COMMANDES": str(self.commandes), "TADASONG_PONT": self.pont.url,
                    "ROUTINE_CLE": self.cle_pont or "proxy", "TADASONG_MAINTENANT": MAINTENANT,
                    "TADASONG_ATTENTE_MAX": "0", "TADASONG_SESSION": "passage-A",
                    "TADASONG_FFPROBE": str(self.tmp / "pas-de-ffprobe")}

    def tearDown(self):
        self.pont.arreter()
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---- lancer les scripts -----------------------------------------------------------------------------
    def lancer(self, script, *args, env=None, attendu=None):
        e = dict(self.env, **(env or {}))
        r = subprocess.run([sys.executable, str(PIPELINE / script), *map(str, args)], env=e, capture_output=True,
                           text=True, timeout=120)
        for s in (CLE_PONT, SECRET):
            self.assertNotIn(s, r.stdout + r.stderr, f"une clé apparaît dans la sortie de {script} !")
        if attendu is not None:
            self.assertEqual(r.returncode, attendu, f"{script} {args}\nSORTIE : {r.stdout}\nERREURS : {r.stderr}")
        return r

    def ds(self, *args, **kw):
        return self.lancer("dossier_shopify.py", *args, **kw)

    # ---- données fictives -------------------------------------------------------------------------------
    def dossier(self, nom=NUMERO):
        return self.commandes / nom

    def brief(self, chanson=CHANSON, numero=NUMERO, gid=None, **maj):
        b = json.loads((CAS / "brief.json").read_text(encoding="utf-8"))
        b.update({"_note": "COMMANDE FICTIVE (tests)", "commande": f"#{numero}", "commande_gid": gid or self.gid,
                  "commande_id_quiz": chanson, "commande_cree_le": "2026-10-12T06:20:11Z", "pack": "clip",
                  "client": {"nom": "Claire Fictive", "prenom": "Claire", "email": EMAIL}})
        b.update(maj)
        return b

    def preparer(self, nom=NUMERO, chanson=CHANSON, **maj):
        d = self.dossier(nom)
        d.mkdir(parents=True, exist_ok=True)
        (d / "brief.json").write_text(json.dumps(self.brief(chanson, **maj), ensure_ascii=False, indent=2), encoding="utf-8")
        for f in ("paroles.txt", "style.txt"):
            shutil.copy(CAS / f, d / f)
        return d

    def lire_ouvrir(self, attendu=0, **kw):
        return self.ds("lire", "--requete", "financial_status:paid -status:cancelled -tag:livre", "--ouvrir",
                       attendu=attendu, **kw)

    def journal_passage(self):
        p = self.commandes / "_passage" / "journal.txt"
        return p.read_text(encoding="utf-8") if p.exists() else ""

    def valeur_dossier(self, cle="dossier"):
        return self.pont.valeur(self.gid, cle)
