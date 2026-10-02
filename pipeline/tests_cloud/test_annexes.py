"""Récap, Resend en mode proxy, secret des liens par variable, police, aperçu PDF, processus du rendu
(boutique/ROUTINE-CLOUD.md §4.7, §7.1). Lancer :  python3 -m unittest discover -s pipeline/tests_cloud -v
"""
import json
import os
import shutil
import subprocess
import sys
import unittest

from outils import BaseCloud, PIPELINE, RACINE, SECRET
from faux_resend import FauxResend
from faux_serveurs import FauxProxyResend
from test_email_resend import brief_fictif, PAROLES

RECAP = {"v": 1, "passage": "2026-10-11T19:05:00+02:00", "session_url": "https://claude.ai/code/session_FICTIVE",
         "titre": "2 choses à faire",
         "a_faire": ["#9042 Inès · Clip : créer la chanson dans Suno puis déposer le MP3",
                     "#9043 Adam · Premium : accord pour ≈ 72 crédits <script>alert(1)</script>"],
         "fait": ["#9041 Théo · Chanson : paroles envoyées (réponse attendue avant 21 h 15)"],
         "attente": ["#9039 Malo : fenêtre jusqu’à dimanche 7 h 15"], "alertes": [],
         "chiffres": ["Higgsfield : 3,75 crédits ce passage (solde 140)"]}


class TestRecap(BaseCloud):
    def ecrire_recap(self, **maj):
        p = self.commandes / "_passage" / "recap.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(dict(RECAP, **maj), ensure_ascii=False), encoding="utf-8")
        return p

    def test_dry_run_sans_cle_ni_reseau(self):
        p = self.ecrire_recap()
        env = {"RESEND_API_URL": "http://127.0.0.1:9", "RESEND_API_KEY": ""}     # port fermé : aucun appel attendu
        r = self.lancer("recap_resend.py", "envoyer", p, "--dry-run", env=env, attendu=0)
        self.assertIn("rien n’est envoyé", r.stdout)
        a = p.parent / "recap_apercu"
        req = json.loads((a / "requete.json").read_text(encoding="utf-8"))
        self.assertEqual(req["corps"]["to"], ["bonjour@tadasong.com"])
        self.assertEqual(req["corps"]["subject"], "Tadasong · passage de 19 h : 2 choses à faire")
        self.assertEqual(req["en_tetes"]["Idempotency-Key"], "tadasong/recap/20261011T190500")
        h = (a / "recap.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>alert", h)                                    # ligne échappée
        self.assertIn("&lt;script&gt;", h)
        self.assertIn("https://tadasong-atelier.serveur-traduction.workers.dev/atelier", h)
        self.assertNotIn("#k=", h)
        self.assertNotIn("<img", h)                                              # aucun pixel
        t = (a / "recap.txt").read_text(encoding="utf-8")
        self.assertIn("À FAIRE\n- #9042 Inès", t)
        self.assertIn("https://claude.ai/code/session_FICTIVE", t)

    def test_objets_rien_et_probleme(self):
        p = self.ecrire_recap(titre="", a_faire=[], fait=[], attente=[], passage="2026-10-11T09:04:00+02:00")
        self.lancer("recap_resend.py", "envoyer", p, "--dry-run", attendu=0)
        req = json.loads((p.parent / "recap_apercu" / "requete.json").read_text(encoding="utf-8"))
        self.assertEqual(req["corps"]["subject"], "Tadasong · passage de 9 h : rien à faire")
        p = self.ecrire_recap(alertes=["#9042 : le clip attend ton Mac (raison : rendu)"])
        self.lancer("recap_resend.py", "envoyer", p, "--dry-run", attendu=0)
        req = json.loads((p.parent / "recap_apercu" / "requete.json").read_text(encoding="utf-8"))
        self.assertEqual(req["corps"]["subject"], "⚠️ Tadasong · passage de 19 h : problème")

    def test_cle_atelier_retiree_et_version_inconnue(self):
        conf = json.loads((PIPELINE / "emails" / "config.json").read_text(encoding="utf-8"))
        conf["atelier_url"] = "https://atelier.example.test/atelier#k=atl1_SECRETE"
        (self.tmp / "config.json").write_text(json.dumps(conf), encoding="utf-8")
        p = self.ecrire_recap()
        r = self.lancer("recap_resend.py", "--config", self.tmp / "config.json", "envoyer", p, "--dry-run", attendu=0)
        self.assertIn("retirés", r.stderr)
        for f in (p.parent / "recap_apercu").iterdir():
            self.assertNotIn("atl1_SECRETE", f.read_text(encoding="utf-8"))
        self.lancer("recap_resend.py", "envoyer", self.ecrire_recap(v=2), "--dry-run", attendu=1)

    def test_envoi_reel_par_le_proxy_sans_en_tete(self):
        resend = FauxResend().demarrer()
        proxy = FauxProxyResend(resend)
        try:
            p = self.ecrire_recap()
            env = {"RESEND_API_URL": proxy.url, "RESEND_API_KEY": "proxy"}
            r = self.lancer("recap_resend.py", "envoyer", p, env=env, attendu=0)
            self.assertIn("Récap envoyé", r.stdout)
            self.assertEqual(proxy.refus, [])
            q = [x for x in resend.requetes if x["chemin"] == "/emails"]
            self.assertEqual(len(q), 1)
            self.assertEqual(q[0]["en_tetes"]["idempotency-key"], "tadasong/recap/20261011T190500")
            self.assertEqual(q[0]["json"]["to"], ["bonjour@tadasong.com"])
            self.lancer("recap_resend.py", "envoyer", p, env=env, attendu=7)    # déjà envoyé : rien ne repart
            self.assertEqual(len([x for x in resend.requetes if x["chemin"] == "/emails"]), 1)
        finally:
            proxy.arreter()
            resend.arreter()


class TestResendProxy(BaseCloud):
    def setUp(self):
        super().setUp()
        self.resend = FauxResend().demarrer()
        self.proxy = FauxProxyResend(self.resend)
        self.d = self.commandes / "9001"
        self.d.mkdir()
        (self.d / "brief.json").write_text(json.dumps(brief_fictif(), ensure_ascii=False), encoding="utf-8")
        (self.d / "paroles.txt").write_text(PAROLES, encoding="utf-8")
        self.env.update({"RESEND_API_URL": self.proxy.url, "RESEND_API_KEY": "proxy",
                         "TADASONG_MAINTENANT": "2026-10-24T20:05:00+02:00"})

    def tearDown(self):
        self.proxy.arreter()
        self.resend.arreter()
        super().tearDown()

    def test_envoi_e3_sans_en_tete_authorization(self):
        lien = "https://tadasong.com/pages/cadeau-fictif-9001"
        self.lancer("email_resend.py", "send", self.d, "tada", "--lien", lien, "--dry-run", attendu=0)
        r = self.lancer("email_resend.py", "send", self.d, "tada", "--lien", lien, attendu=0)
        self.assertEqual(self.proxy.refus, [], "le script a envoyé un en-tête Authorization en mode proxy")
        q = [x for x in self.resend.requetes if x["chemin"] == "/emails"]
        self.assertEqual(len(q), 1)
        self.assertEqual(q[0]["en_tetes"]["authorization"], f"Bearer {FauxProxyResend.CLE_PROXY}")   # ajoutée par le proxy
        j = json.loads((self.d / "emails" / "journal.json").read_text(encoding="utf-8"))["emails"]
        self.assertEqual(j[0]["statut"], "envoye")
        self.assertEqual(r.returncode, 0)

    def test_verifier_reseau_cle_envoi_seulement(self):
        r = self.lancer("email_resend.py", "verifier", "--reseau", attendu=0)
        self.assertIn("ajoutée par le proxy", r.stdout)
        self.assertIn("envoi seulement", r.stdout)
        self.assertEqual(self.proxy.refus, [])

    def test_verifier_reseau_proxy_sans_cle(self):
        self.proxy.ajoute_cle = False
        r = self.lancer("email_resend.py", "verifier", "--reseau", attendu=2)
        self.assertIn("le proxy n’a rien ajouté", r.stdout)


class TestSecretParVariable(BaseCloud):
    def test_variable_lue_en_premier_jamais_affichee(self):
        r = self.lancer("lien_paroles.py", "verifier", env={"PAROLES_HMAC_SECRET": SECRET}, attendu=0)
        self.assertIn("variable PAROLES_HMAC_SECRET", r.stdout)
        self.assertIn(f"{len(SECRET)} caractères", r.stdout)
        self.assertFalse((self.home / ".tadasong").exists())                  # aucun fichier lu ni créé

    def test_variable_trop_courte_refusee(self):
        r = self.lancer("lien_paroles.py", "verifier", env={"PAROLES_HMAC_SECRET": "court"})
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("32 caractères", r.stdout)
        self.assertNotIn("court ", r.stdout.replace("trop court", ""))

    def test_sans_variable_le_fichier_du_mac(self):
        r = self.lancer("lien_paroles.py", "verifier", attendu=2)               # ni variable ni fichier
        self.assertIn("secret introuvable", r.stdout)
        f = self.home / ".tadasong" / "paroles.env"
        f.parent.mkdir(mode=0o700)
        f.write_text(f"PAROLES_HMAC_SECRET={SECRET}\n", encoding="utf-8")
        os.chmod(f, 0o600)
        r = self.lancer("lien_paroles.py", "verifier", attendu=0)
        self.assertIn(str(f), r.stdout)

    def test_lien_signe_avec_le_secret_de_la_variable(self):
        d = self.preparer()
        conf = json.loads((PIPELINE / "emails" / "config.json").read_text(encoding="utf-8"))
        conf["espace_paroles"] = True
        (self.tmp / "config.json").write_text(json.dumps(conf), encoding="utf-8")
        env = {"PAROLES_HMAC_SECRET": SECRET}
        self.lancer("lien_paroles.py", "--config", self.tmp / "config.json", "lien", d, env=env, attendu=0)
        lien = json.loads((d / "brief.json").read_text(encoding="utf-8"))["espace_paroles"]["lien"]
        r = self.lancer("lien_paroles.py", "--config", self.tmp / "config.json", "verifier-lien", lien, env=env, attendu=0)
        self.assertIn("valide", r.stdout.lower())
        autre = {"PAROLES_HMAC_SECRET": "AUTRE_secret_des_liens_pour_les_tests_9876543210"}
        r = self.lancer("lien_paroles.py", "--config", self.tmp / "config.json", "verifier-lien", lien, env=autre)
        self.assertNotEqual(r.returncode, 0)


def faux_pil(tmp):
    """Pillow factice (le choix de la police n’a pas besoin du vrai) : les tests ne dépendent pas de Pillow."""
    d = tmp / "faux_pil" / "PIL"
    if not d.exists():
        d.mkdir(parents=True)
        for m in ("__init__", "Image", "ImageDraw", "ImageFont", "ImageFilter"):
            (d / f"{m}.py").write_text("", encoding="utf-8")
    return str(d.parent)


def lancer_python(code, env, cwd=None):
    return subprocess.run([sys.executable, "-c", code], env=env, cwd=cwd, capture_output=True, text=True, timeout=60)


class TestPolice(BaseCloud):
    def test_variable_tadasong_police(self):
        f = self.tmp / "MaPolice.ttf"
        f.write_bytes(b"\x00\x01\x00\x00fictive")
        env = dict(self.env, PYTHONPATH=f"{PIPELINE}{os.pathsep}{faux_pil(self.tmp)}", TADASONG_POLICE=str(f))
        for module in ("build_clip", "make_cover"):
            r = lancer_python(f"import {module}; print({module}.FONT)", env)
            self.assertEqual(r.stdout.strip(), str(f), r.stderr)
        r = lancer_python("import build_clip", dict(env, TADASONG_POLICE=str(self.tmp / "absente.ttf")))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("TADASONG_POLICE : fichier introuvable", r.stderr)

    def test_ordre_mac_puis_polices_libres(self):
        copie = self.tmp.resolve() / "pipeline"
        (copie / "polices").mkdir(parents=True)
        for f in ("build_clip.py", "make_cover.py"):
            shutil.copy(PIPELINE / f, copie / f)
        f = self.tmp / "import.ttf"
        f.write_bytes(b"x")
        env = dict(self.env, PYTHONPATH=f"{copie}{os.pathsep}{faux_pil(self.tmp)}", TADASONG_POLICE=str(f))     # pour l’import seulement
        code = ("import os, {m}; os.environ.pop('TADASONG_POLICE'); {m}.POLICE_MAC = '/nulle/part.ttf'\n"
                "try:\n    print({m}.choisir_police())\nexcept SystemExit as e:\n    print('ARRET', e)")
        for module in ("build_clip", "make_cover"):
            r = lancer_python(code.format(m=module), env)
            self.assertIn("ARRET Aucune police", r.stdout, r.stderr)              # rien : arrêt clair
            (copie / "polices" / "VarelaRound-Regular.ttf").write_bytes(b"x")
            r = lancer_python(code.format(m=module), env)
            self.assertEqual(r.stdout.strip(), str(copie / "polices" / "VarelaRound-Regular.ttf"), r.stderr)
            (copie / "polices" / "Nunito-Black.ttf").write_bytes(b"x")              # Nunito Black passe avant
            r = lancer_python(code.format(m=module), env)
            self.assertEqual(r.stdout.strip(), str(copie / "polices" / "Nunito-Black.ttf"), r.stderr)
            for p in (copie / "polices").iterdir():
                p.unlink()


class TestApercuPdf(BaseCloud):
    def faux_outil(self, nom, script):
        b = self.tmp / "bin"
        b.mkdir(exist_ok=True)
        p = b / nom
        p.write_text(f"#!{sys.executable}\n" + script, encoding="utf-8")
        p.chmod(0o755)
        return b

    def test_pdftoppm_si_qlmanage_absent(self):
        b = self.faux_outil("pdftoppm", "import sys, json\nopen(sys.argv[-1] + '.png', 'wb').write(json.dumps(sys.argv[1:]).encode())\n")
        pdf = self.tmp / "paroles.pdf"
        pdf.write_bytes(b"%PDF-1.4 fictif")
        png = self.tmp / "paroles_p1.png"
        env = dict(self.env, PATH=str(b), PYTHONPATH=str(PIPELINE))
        r = lancer_python(f"import paroles_pdf; paroles_pdf.apercu_png({str(pdf)!r}, {str(png)!r})", env)
        self.assertEqual(r.returncode, 0, r.stderr)
        args = json.loads(png.read_text())
        self.assertEqual(args[:9], ["-png", "-f", "1", "-l", "1", "-scale-to", "1400", "-singlefile", str(pdf)])

    def test_ni_qlmanage_ni_pdftoppm(self):
        vide = self.tmp / "vide"
        vide.mkdir()
        env = dict(self.env, PATH=str(vide), PYTHONPATH=str(PIPELINE))
        r = lancer_python("import paroles_pdf; paroles_pdf.apercu_png('a.pdf', 'a.png')", env)
        self.assertIn("ni qlmanage (Mac) ni pdftoppm", r.stderr)

    def test_exiger_polices_aucun_pdf_avec_des_polices_de_secours(self):
        faux = self.tmp / "faux_pw" / "playwright"
        faux.mkdir(parents=True)
        (faux / "__init__.py").write_text("", encoding="utf-8")
        (faux / "sync_api.py").write_text(
            "import os\nclass TimeoutError(Exception):\n    pass\n"
            "class _Page:\n    def __getattr__(self, n):\n        return lambda *a, **k: None\n"
            "    def evaluate(self, js):\n        return False if 'fonts.load' in js else {'pages': 1, 'cols': 1, 'fs': 14}\n"
            "    def pdf(self, path, **k):\n        open(path, 'wb').write(b'%PDF')\n"
            "class _Nav:\n    def new_page(self, **k):\n        return _Page()\n    def close(self):\n        pass\n"
            "class _P:\n    chromium = type('C', (), {'launch': staticmethod(lambda: _Nav())})\n"
            "class sync_playwright:\n    def __enter__(self):\n        return _P()\n    def __exit__(self, *a):\n        return False\n",
            encoding="utf-8")
        env = dict(self.env, PYTHONPATH=f"{faux.parent}{os.pathsep}{PIPELINE}")
        sortie = self.tmp / "paroles.pdf"
        r = lancer_python(f"import paroles_pdf; paroles_pdf.rendre_pdf('<p>x</p>', {str(sortie)!r}, exiger_polices=True)", env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("aucun PDF écrit", r.stderr)
        self.assertFalse(sortie.exists())
        r = lancer_python(f"import paroles_pdf; paroles_pdf.rendre_pdf('<p>x</p>', {str(sortie)!r})", env)   # Mac : secours
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(sortie.exists())


class TestProcessus(BaseCloud):
    def test_variable_tadasong_processus(self):
        f = self.tmp / "p.ttf"
        f.write_bytes(b"x")
        env = dict(self.env, PYTHONPATH=f"{PIPELINE}{os.pathsep}{faux_pil(self.tmp)}", TADASONG_POLICE=str(f))
        code = "import build_clip_v2; print(build_clip_v2.processus())"
        self.assertEqual(lancer_python(code, env).stdout.strip(), "10")                     # Mac : inchangé
        self.assertEqual(lancer_python(code, dict(env, TADASONG_PROCESSUS="4")).stdout.strip(), "4")
        r = lancer_python(code, dict(env, TADASONG_PROCESSUS="beaucoup"))
        self.assertIn("TADASONG_PROCESSUS", r.stderr)
