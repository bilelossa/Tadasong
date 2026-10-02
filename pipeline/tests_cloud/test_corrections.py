"""Corrections après la vérification adversariale de la zone « état » (02/10/2026). Données 100 % fictives.
  - « noter avant d'envoyer » : email_resend.py send --preparer, puis ranger, puis send : jamais de 2e email après une
    coupure entre l'envoi et le rangement ; alerte « ÉTAT NON RANGÉ » si ranger échoue après une action irréversible ;
  - notes lues et demandes écrites aussitôt dans tadasong.routine, gardées en attente si le pont est en panne, fusionnées
    après un STALE ou une relecture ;
  - --exiger-polices : vraies polices chargées (document.fonts.load), test avec le vrai Chromium si présent ;
  - redirection cdn.shopify.com → machine locale refusée ; crédits d'un même job comptés une fois.
Lancer :  python3 -m unittest discover -s pipeline/tests_cloud -v
"""
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
import urllib.error
import urllib.request

from outils import BaseCloud, CHANSON, NUMERO, PIPELINE
from faux_resend import FauxResend
from faux_serveurs import FauxProxyResend

import dossier_shopify as ds

LIEN = "https://tadasong.com/pages/cadeau-fictif-1101"
NOTE_5 = {"v": 1, "notes": [{"n": 5, "le": "2026-10-12T08:02:00+02:00", "chanson": None, "type": "client",
                             "texte": "Réponse fictive : c’est Papi Jo avec un i"}],
          "accords": [], "mp3": {}, "aucune_reponse": None, "passage_demande": None}
COUPE = {"TADASONG_PONT": "http://127.0.0.1:9"}          # port fermé : pont injoignable


def routine_du_mac(**maj):
    v = {"v": 1, "maj_le": None, "session": None, "passage": None, "etape": "a-ecrire", "chansons": [], "demandes": [],
         "notes_lues_jusqua": 3, "infos": ["écrit par le Mac"]}
    v.update(maj)
    return v


# ----------------------------------------------------------------------------------------------------------------
# HAUT : email envoyé mais pas rangé → plus jamais de 2e email
# ----------------------------------------------------------------------------------------------------------------
class TestNoterAvantEnvoyer(BaseCloud):
    def setUp(self):
        super().setUp()
        self.resend = FauxResend().demarrer()
        self.proxy = FauxProxyResend(self.resend)
        self.env.update({"RESEND_API_URL": self.proxy.url, "RESEND_API_KEY": "proxy"})
        self.lire_ouvrir()
        self.d = self.preparer(page_cadeau={"url": LIEN})
        self.ds("ranger", self.d, attendu=0)

    def tearDown(self):
        self.proxy.arreter()
        self.resend.arreter()
        super().tearDown()

    def email(self, *extra, quand=None, attendu=0):
        env = {"TADASONG_MAINTENANT": quand} if quand else None
        return self.lancer("email_resend.py", "send", self.d, "tada", "--lien", LIEN, *extra, env=env, attendu=attendu)

    def posts(self):
        return [q for q in self.resend.requetes if q["chemin"] == "/emails" and q["methode"] == "POST"]

    def journal(self):
        return json.loads((self.d / "emails" / "journal.json").read_text(encoding="utf-8"))["emails"]

    def clone_vide(self):
        shutil.rmtree(self.commandes)
        self.commandes.mkdir()
        self.lire_ouvrir(attendu=None)

    def test_preparer_ranger_envoyer_coupure_aucun_double_envoi(self):
        self.email("--dry-run")
        r = self.email("--preparer")
        self.assertIn("RIEN n’est parti", r.stdout)
        self.assertEqual(self.posts(), [])                                       # préparer n’envoie rien
        self.assertEqual(self.journal()[0]["statut"], "en_cours")
        self.ds("ranger", self.d, attendu=0)                                     # « en_cours » + requête dans Shopify
        rangé = self.valeur_dossier()["fichiers"]
        self.assertIn("emails/journal.json", rangé)
        self.assertIn("emails/tada-v1.requete.json", rangé)
        self.email()                                                             # l’envoi réel
        self.assertEqual(len(self.posts()), 1)
        ident = self.journal()[0]["id"]
        r = self.ds("ranger", self.d, env=COUPE, attendu=6)                      # pont coupé juste après l’envoi
        self.assertIn("ÉTAT NON RANGÉ", r.stderr)
        self.assertIn("emails/journal.json", r.stderr)
        self.assertNotIn("rien d’irréversible", r.stderr)
        self.clone_vide()                                                        # fin de session : clone jeté
        self.assertEqual(self.journal()[0]["statut"], "en_cours")                # Shopify sait qu’un envoi a commencé
        r = self.email(quand="2026-10-12T19:05:00+02:00")                        # passage suivant (10 h plus tard)
        self.assertIn("Reprise d’un envoi interrompu", r.stderr)
        self.assertEqual(self.journal()[0]["id"], ident)                         # même id Resend : pas de 2e email
        self.assertEqual(len(self.resend.idem), 1)
        self.clone_vide()                                                        # toujours pas rangé, 25 h plus tard
        n = len(self.posts())
        r = self.email(quand="2026-10-13T10:30:00+02:00", attendu=7)
        self.assertIn("plus de 23 h", r.stderr)
        self.assertEqual(len(self.posts()), n)                                   # rien n’est reparti

    def test_cloud_refuse_tout_envoi_pas_prepare_ou_pas_range(self):
        self.env["TADASONG_CLOUD"] = "1"
        r = self.email(attendu=1)                                                # oubli de --preparer : refus
        self.assertIn("doit d’abord être préparé", r.stderr)
        self.email("--preparer")
        r = self.email(attendu=1)                                                # préparé mais pas rangé : refus
        self.assertIn("Rien n’a été envoyé", r.stderr)
        self.assertEqual(self.posts(), [])
        self.ds("ranger", self.d, attendu=0)
        self.email()                                                             # préparé ET rangé : envoyé
        self.assertEqual(len(self.posts()), 1)
        self.ds("ranger", self.d, env=COUPE, attendu=6)
        self.clone_vide()                                                        # passage suivant (étape 3.7)
        self.email(quand="2026-10-12T19:05:00+02:00")                            # rejeu exact accepté
        self.assertEqual(len(self.resend.idem), 1)                               # toujours un seul email

    def test_coupure_avant_ranger_rien_n_est_parti(self):
        self.email("--preparer")
        self.ds("ranger", self.d, env=COUPE, attendu=6)                          # le rangement échoue : on s’arrête là
        self.clone_vide()
        self.assertFalse((self.d / "emails" / "journal.json").exists())
        self.assertEqual(self.posts(), [])                                       # aucun email : on peut tout refaire

    def test_preparer_deux_fois_et_avec_dry_run(self):
        self.email("--preparer")
        r = self.email("--preparer")
        self.assertIn("Déjà préparé", r.stdout)
        self.assertEqual(self.posts(), [])
        self.email("--preparer", "--dry-run", attendu=1)

    def test_sans_preparer_l_alerte_reste_visible(self):
        self.email()
        r = self.ds("ranger", self.d, env=COUPE, attendu=6)
        self.assertIn("ÉTAT NON RANGÉ", r.stderr)
        self.assertIn("ranger --variables", r.stderr)
        self.assertIn("ranger", self.journal_passage())
        self.assertIn("non_range=1", self.journal_passage())


# ----------------------------------------------------------------------------------------------------------------
# MOYEN : notes lues et demandes écrites aussitôt, jamais perdues
# ----------------------------------------------------------------------------------------------------------------
class TestNotesEtDemandes(BaseCloud):
    def setUp(self):
        super().setUp()
        self.lire_ouvrir()
        self.d = self.preparer(etape="en-production")
        self.ds("ranger", self.d, attendu=0)
        self.pont.ecrire_direct(self.gid, "atelier", NOTE_5)
        self.lire_ouvrir()
        self.attente = self.dossier() / "_commande" / "en_attente.json"

    def routine(self):
        return self.pont.valeur(self.gid, "routine")

    def demande(self, attendu=0, **env):
        return self.ds("demande", NUMERO, "ajouter", "--type", "credits_premium", "--chanson", CHANSON,
                       "--texte", "Dessin animé 3D fictif : environ 72 crédits", "--cout", "72", "--choix", "oui,non",
                       env=env or None, attendu=attendu)

    def clone_vide(self):
        shutil.rmtree(self.commandes)
        self.commandes.mkdir()
        self.lire_ouvrir(attendu=None)

    def test_note_lue_ecrite_aussitot_jamais_retraitee(self):
        self.ds("notes", NUMERO, "--marquer-lues", "5", attendu=0)
        self.assertEqual(self.routine()["notes_lues_jusqua"], 5)                 # dans Shopify tout de suite
        self.assertFalse(self.attente.exists())
        self.ds("vitrine", NUMERO, "--ecrire", env=COUPE, attendu=6)            # même si la vitrine échoue ensuite…
        self.clone_vide()
        self.ds("notes", NUMERO, attendu=3)                                      # … la note 5 n’est plus « à lire »

    def test_pont_coupe_note_gardee_en_attente_puis_envoyee(self):
        r = self.ds("notes", NUMERO, "--marquer-lues", "5", env=COUPE, attendu=6)
        self.assertIn("en attente", r.stderr)
        self.assertTrue(self.attente.exists())
        self.assertNotIn("notes_lues_jusqua", json.dumps(self.routine() or {}))
        r = self.lire_ouvrir()                                                   # relecture : rien n’est perdu
        self.assertIn("pas encore écrits", r.stdout)
        self.ds("notes", NUMERO, attendu=3)
        self.ds("vitrine", NUMERO, "--ecrire", attendu=0)
        self.assertEqual(self.routine()["notes_lues_jusqua"], 5)
        self.assertFalse(self.attente.exists())

    def test_demande_ecrite_aussitot(self):
        r = self.demande()
        ident = r.stdout.strip().splitlines()[0]
        self.assertRegex(ident, r"^d_1101_[a-z0-9]{4}$")
        self.assertEqual([d["id"] for d in self.routine()["demandes"]], [ident])   # l’Atelier peut afficher le bouton
        self.ds("demande", NUMERO, "retirer", "--id", ident, attendu=0)
        self.assertEqual(self.routine()["demandes"], [])

    def test_demande_jamais_perdue_relecture_puis_stale(self):
        r = self.demande(attendu=6, **COUPE)                                     # pont en panne : gardée en local
        ident = r.stdout.strip().splitlines()[0]
        self.pont.ecrire_direct(self.gid, "routine", routine_du_mac())           # le Mac écrit entre-temps
        self.lire_ouvrir()                                                       # « relis la commande »
        locale = json.loads((self.dossier() / "_commande" / "routine.json").read_text(encoding="utf-8"))
        self.assertEqual([d["id"] for d in locale["demandes"]], [ident])          # pas écrasée par la relecture
        self.pont.ecrire_direct(self.gid, "routine", routine_du_mac(notes_lues_jusqua=4))   # et encore une fois
        self.ds("vitrine", NUMERO, "--ecrire", "--info", "Passage fictif", attendu=0)      # STALE → relit → fusionne
        v = self.routine()
        self.assertEqual([d["id"] for d in v["demandes"]], [ident])
        self.assertEqual(v["notes_lues_jusqua"], 4)                              # celle du Mac (la plus grande)
        self.assertEqual(v["infos"], ["écrit par le Mac", "Passage fictif"])
        self.assertEqual(v["chansons"][0]["dossier"], NUMERO)
        self.assertFalse(self.attente.exists())

    def test_demande_retiree_reste_retiree_apres_stale(self):
        ident = self.demande().stdout.strip().splitlines()[0]
        self.ds("demande", NUMERO, "retirer", "--id", ident, env=COUPE, attendu=6)
        mac = routine_du_mac(demandes=self.routine()["demandes"])                 # le Mac garde la demande
        self.pont.ecrire_direct(self.gid, "routine", mac)
        self.ds("vitrine", NUMERO, "--ecrire", attendu=0)
        self.assertEqual(self.routine()["demandes"], [])                        # notre retrait l’emporte

    def test_reservee_par_un_autre_passage(self):
        self.pont.ecrire_direct(self.gid, "routine", routine_du_mac(
            passage={"session": "passage-B", "depuis": "2026-10-12T08:55:00+02:00"}))
        self.lire_ouvrir()
        r = self.ds("notes", NUMERO, "--marquer-lues", "5", attendu=5)
        self.assertIn("réservée par un autre passage", r.stderr)
        self.assertEqual(self.routine()["notes_lues_jusqua"], 3)                 # rien d’écrit
        self.assertTrue(self.attente.exists())                                   # gardé pour plus tard
        self.ds("vitrine", NUMERO, "--ecrire", attendu=5)

    def test_appliquer_attente_sans_effet_si_deja_fait(self):
        att = {"v": 1, "notes_lues_jusqua": 5, "ajoutees": [{"id": "d_1101_abcd", "type": "doute"}],
               "retirees": ["d_1101_zzzz"]}
        base = routine_du_mac(demandes=[{"id": "d_1101_zzzz", "type": "doute"}, {"id": "d_1101_mac1", "type": "mac"}])
        une = ds.appliquer_attente(base, att)
        self.assertEqual([d["id"] for d in une["demandes"]], ["d_1101_mac1", "d_1101_abcd"])
        self.assertEqual(une["notes_lues_jusqua"], 5)
        self.assertEqual(ds.appliquer_attente(une, att), une)
        self.assertEqual(base["notes_lues_jusqua"], 3)                           # l’original n’est pas modifié


# ----------------------------------------------------------------------------------------------------------------
# MOYEN : --exiger-polices avec le vrai Chromium (sauté si Playwright ou Chromium manquent)
# ----------------------------------------------------------------------------------------------------------------
def chromium_present():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            return os.path.exists(p.chromium.executable_path)
    except Exception:
        return False


def une_police_locale():
    """Un TTF quelconque déjà sur la machine (sert à déclarer de FAUSSES « Bodoni Moda » et « Figtree » chargées)."""
    for rep in ("/System/Library/Fonts/Supplemental", "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts"):
        if os.path.isdir(rep):
            for racine, _, fichiers in os.walk(rep):
                for f in sorted(fichiers):
                    if f.lower().endswith(".ttf"):
                        return os.path.join(racine, f)
    return None


@unittest.skipUnless(chromium_present(), "Playwright ou son Chromium absent")
class TestPolicesVraiChromium(BaseCloud):
    def rendre(self, page_html, exiger=True):
        sortie = self.tmp / "paroles.pdf"
        code = (f"import paroles_pdf, sys; sys.argv = ['x']\n"
                f"paroles_pdf.rendre_pdf(open({str(self.tmp / 'page.html')!r}, encoding='utf-8').read(), "
                f"{str(sortie)!r}, exiger_polices={exiger})")
        (self.tmp / "page.html").write_text(page_html, encoding="utf-8")
        env = dict(os.environ, PYTHONPATH=str(PIPELINE), HOME=os.environ.get("HOME", ""))
        r = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
        return r, sortie

    def page_modele(self, polices):
        """La vraie page de paroles_pdf.py, avec la feuille Google Fonts remplacée par « polices »."""
        import re
        import paroles_pdf
        sections = paroles_pdf.lire_sections("[Verse 1]\nTé-o chante fort\n\n[Chorus]\nLa la la, Té-o !\n")
        page = paroles_pdf.construire_html("Le roi des dinos", "Théo", sections)
        page, n = re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]*">', lambda m: polices, page)
        self.assertEqual(n, 1, "feuille Google Fonts introuvable dans le modèle")
        return page

    def test_feuille_google_bloquee_aucun_pdf(self):
        r, sortie = self.rendre(self.page_modele(
            '<link rel="stylesheet" href="http://127.0.0.1:9/css2?family=Bodoni+Moda&family=Figtree">'))
        self.assertNotEqual(r.returncode, 0, r.stderr)
        self.assertIn("aucun PDF écrit", r.stderr)
        self.assertFalse(sortie.exists())

    def test_polices_vraiment_chargees_pdf_ecrit(self):
        ttf = une_police_locale()
        if not ttf:
            self.skipTest("aucun fichier .ttf sur cette machine")
        import base64
        with open(ttf, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        r, sortie = self.rendre(self.page_modele(
            f"<style>@font-face{{font-family:'Bodoni Moda';src:url(data:font/ttf;base64,{b64})}}"
            f"@font-face{{font-family:Figtree;src:url(data:font/ttf;base64,{b64})}}</style>"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(sortie.read_bytes().startswith(b"%PDF"))


# ----------------------------------------------------------------------------------------------------------------
# BAS : redirection du CDN vers la machine locale, crédits comptés deux fois
# ----------------------------------------------------------------------------------------------------------------
class TestRedirectionCdn(unittest.TestCase):
    def rediriger(self, depart, vers):
        req = urllib.request.Request(depart)
        return ds._RedirectionCDN().redirect_request(req, io.BytesIO(b""), 302, "Found", {}, vers)

    def test_cdn_vers_local_refuse(self):
        for vers in ("http://127.0.0.1:8080/chanson.mp3", "http://localhost/chanson.mp3", "https://exemple.test/x.mp3"):
            with self.assertRaises(urllib.error.HTTPError):
                self.rediriger("https://cdn.shopify.com/s/files/1/chanson.mp3", vers)

    def test_cdn_vers_cdn_et_faux_cdn_local_acceptes(self):
        self.assertIsNotNone(self.rediriger("https://cdn.shopify.com/a.mp3", "https://cdn.shopify.com/b.mp3"))
        self.assertIsNotNone(self.rediriger("http://127.0.0.1:5000/cdn/a.mp3", "http://127.0.0.1:5000/cdn/b.mp3"))


class TestCreditsUneFois(BaseCloud):
    def setUp(self):
        super().setUp()
        self.d = self.preparer()

    def suivi(self):
        return json.loads((self.d / "suivi.json").read_text(encoding="utf-8"))

    def test_meme_job_compte_une_fois(self):
        args = ("suivi", self.d, "--credits", "3.5", "--quoi", "clip", "--jobs", "job_fictif_1,job_fictif_2")
        self.ds(*args, attendu=0)
        r = self.ds(*args, attendu=3)                                            # relance après une coupure
        self.assertIn("non recomptés", r.stdout)
        self.assertEqual(self.suivi()["credits_total"], 3.5)
        self.ds("suivi", self.d, "--credits", "1", "--quoi", "clip", "--jobs", "job_fictif_2,job_fictif_3", attendu=1)
        self.ds(*args, "--a-faire", "production", attendu=0)                     # le reste est quand même noté
        self.assertEqual((self.suivi()["a_faire"], self.suivi()["credits_total"]), ("production", 3.5))
        self.ds("suivi", self.d, "--credits", "0.25", "--quoi", "pochette", "--jobs", "job_fictif_4", attendu=0)
        self.assertEqual(self.suivi()["credits_total"], 3.75)


if __name__ == "__main__":
    unittest.main(verbosity=2)
