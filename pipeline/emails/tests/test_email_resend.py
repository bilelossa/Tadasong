"""Tests de pipeline/email_resend.py contre un faux serveur Resend local. Données 100 % fictives, clés factices.

Lancer :  python3 -m unittest discover -s pipeline/emails/tests -v
Rien ne sort de la machine : l'API visée est http://127.0.0.1 (faux serveur), HOME pointe vers un dossier temporaire.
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
PIPELINE = ICI.parent.parent
SCRIPT = PIPELINE / "email_resend.py"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(PIPELINE))
from faux_resend import FauxResend  # noqa: E402
import email_resend as er  # noqa: E402

CLE = "re_FAUSSE_cle_de_test_0123456789"          # factice : jamais une vraie clé
CLE_ENVOI_SEUL = "re_envoi_seulement_FAUSSE_42"    # le faux serveur la traite comme « Sending access »
CLE_GESTION = "re_FAUSSE_gestion_9876543210"
MAINTENANT = "2026-10-24T20:05:00+02:00"           # veille du passage à l'heure d'hiver (25/10/2026, 3 h -> 2 h)

PAROLES = """[Verse 1]
Zo-é-Lou regarde le ciel, elle compte les étoiles
Avec Ma-ël son petit frère, ils hissent la grande voile
Six ans aujourd'hui, quelle belle aventure !
Mamie & Papi applaudissent, c'est sûr !

[Chorus]
Zo-é-Lou, Zo-é-Lou, la reine des étoiles
Zo-é-Lou, Zo-é-Lou, tu brilles sur la toile

[Verse 2]
Elle dessine des fusées <b>et</b> des dragons

[Chorus]
Zo-é-Lou, Zo-é-Lou, la reine des étoiles
Zo-é-Lou, Zo-é-Lou, tu brilles sur la toile

[Outro]
Joyeux anniversaire, Zo-é-Lou !
"""


def brief_fictif(**maj):
    b = {
        "_note": "COMMANDE FICTIVE (tests)",
        "commande": "#9001", "date": "2026-10-24T19:10:00+02:00", "pack": "clip",
        "options": ["Option paroles illustrées"], "express": False,
        "client": {"nom": "Anaïs d’Arc", "email": "anais.test@example.com"},
        "prenom": "Zoé-Lou", "prenom_suno": "Zo-é-Lou", "remplacements_pdf": {"Ma-ël": "Maël"},
        "titre": "Zoé-Lou & les étoiles <script>",
        "cadeau": {"destinataire": "Zoé-Lou", "email": "parents.zoe@example.com",
                   "message": "Joyeux anniversaire ma puce !\nOn t'aime <script>alert('x')</script> & pour toujours.",
                   "signature": "De la part de : « Mamie & Papi »",
                   "envoi_le": "Samedi 31 octobre 2026 à 09:00 (Europe/Paris) – 2026-10-31T09:00:00+01:00",
                   "envoi_iso": "2026-10-31T09:00:00+01:00", "remerciement_email": "Oui"},
        "page_cadeau": {"url": "https://eak722-v2.myshopify.com/pages/cadeau-ab12cd34ef56"},
    }
    b.update(maj)
    return b


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="tds-email-"))
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.dossier = self.tmp / "commandes" / "9001"
        self.dossier.mkdir(parents=True)
        (self.dossier / "brief.json").write_text(json.dumps(brief_fictif(), ensure_ascii=False, indent=2), encoding="utf-8")
        (self.dossier / "paroles.txt").write_text(PAROLES, encoding="utf-8")
        # Réglages de test : copie de pipeline/emails/config.json avec l'espace paroles COUPÉ, pour que les tests
        # ne dépendent pas de la valeur choisie dans les vrais réglages (les tests de l'espace passent leur propre --config).
        conf_defaut = json.loads((er.DOSSIER_MODELES / "config.json").read_text(encoding="utf-8"))
        conf_defaut["espace_paroles"] = False
        self.config_defaut = self.tmp / "config-defaut.json"
        self.config_defaut.write_text(json.dumps(conf_defaut, ensure_ascii=False), encoding="utf-8")
        self.srv = FauxResend().demarrer()
        self.env = {"PATH": os.environ.get("PATH", ""), "HOME": str(self.home), "RESEND_API_URL": self.srv.url,
                    "TADASONG_MAINTENANT": MAINTENANT, "TADASONG_ATTENTE_MAX": "0", "LANG": "fr_FR.UTF-8"}

    def tearDown(self):
        self.srv.arreter()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def cle_fichier(self, contenu=None, droits=0o600):
        d = self.home / ".tadasong"
        d.mkdir(exist_ok=True, mode=0o700)
        f = d / "resend.env"
        f.write_text(contenu if contenu is not None else f"RESEND_API_KEY={CLE}\n", encoding="utf-8")
        os.chmod(f, droits)
        return f

    def lancer(self, *args, env=None):
        e = dict(self.env, **(env or {}))
        if "--config" not in args:
            args = ("--config", str(self.config_defaut), *args)
        r = subprocess.run([sys.executable, str(SCRIPT), *args], env=e, capture_output=True, text=True, timeout=60)
        for s in (CLE, CLE_ENVOI_SEUL, CLE_GESTION):
            self.assertNotIn(s, r.stdout + r.stderr, "une clé apparaît dans la sortie !")
        return r

    def journal(self):
        return json.loads((self.dossier / "emails" / "journal.json").read_text(encoding="utf-8"))["emails"]

    def changer_paroles(self, vers):
        p = self.dossier / "paroles.txt"
        p.write_text(p.read_text(encoding="utf-8") + f"\n[Bridge]\n{vers}\n", encoding="utf-8")

    def changer_brief(self, **maj):
        p = self.dossier / "brief.json"
        b = json.loads(p.read_text(encoding="utf-8"))
        b.update(maj)
        p.write_text(json.dumps(b, ensure_ascii=False, indent=2), encoding="utf-8")

    def posts(self):
        return [q for q in self.srv.requetes if q["methode"] == "POST" and q["chemin"] == "/emails"]

    def aucune_cle_dans_les_fichiers(self):
        for p in self.tmp.rglob("*"):
            if p.is_file() and p.name != "resend.env":
                t = p.read_bytes()
                for s in (CLE, CLE_ENVOI_SEUL, CLE_GESTION):
                    self.assertNotIn(s.encode(), t, f"clé trouvée dans {p}")


class TestEnvois(Base):
    def test_dry_run_sans_cle_ni_reseau(self):
        r = self.lancer("send", str(self.dossier), "paroles", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.srv.requetes, [])
        req = json.loads((self.dossier / "emails/apercu/paroles-v1.requete.json").read_text(encoding="utf-8"))
        self.assertEqual(req["methode"], "POST")
        self.assertTrue(req["url"].endswith("/emails"))
        self.assertNotIn("re_", req["en_tetes"]["Authorization"])
        self.assertEqual(req["en_tetes"]["Idempotency-Key"], "tadasong/9001/paroles/v1")
        c = req["corps"]
        self.assertEqual(set(c), {"from", "to", "subject", "html", "text", "reply_to", "tags"})
        self.assertEqual(c["to"], ["anais.test@example.com"])
        self.assertEqual(c["reply_to"], "bonjour@tadasong.com")
        self.assertEqual(c["subject"], "À valider : les paroles de la chanson de Zoé-Lou")
        # décision du 01/10/2026 (soir) : on encourage la réponse ; la création sans réponse = mention discrète
        self.assertIn("Validez vos paroles (ou répondez OK à cet email) pour lancer la création tout de suite, ou "
                      "dites-nous quoi changer.", c["text"])
        self.assertIn("Répondez simplement « OK » à cet email : la création démarre dans les heures qui suivent.", c["text"])
        # échéance : 20 h 05 (heure d'été) + 12 h = 7 h 05 (heure d'hiver !), arrondi au quart d'heure -> 7 h 15
        self.assertIn("Sans nouvelles de vous avant dimanche 25 octobre à 7 h 15 (heure de Paris), nous lançons la "
                      "création pour tenir le délai de 48 h.", c["text"])
        self.assertNotIn("rien à faire", c["text"] + c["html"])          # plus d'incitation à ne pas répondre
        self.assertNotIn("Lire et valider", c["text"] + c["html"])       # espace paroles coupé par défaut : pas de bouton
        self.assertIn("lundi 26 octobre à 18 h 10", c["text"])   # 19 h 10 CEST + 48 h = 18 h 10 CET
        self.assertNotIn("brief", r.stdout.lower().replace("brief.json", ""))

    def test_envoi_requete_exacte_et_journal(self):
        self.lancer("send", str(self.dossier), "paroles", "--dry-run")
        attendu = json.loads((self.dossier / "emails/apercu/paroles-v1.requete.json").read_text(encoding="utf-8"))["corps"]
        self.cle_fichier()
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self.srv.requetes), 1)
        q = self.srv.requetes[0]
        self.assertEqual((q["methode"], q["chemin"]), ("POST", "/emails"))
        self.assertEqual(q["en_tetes"]["authorization"], f"Bearer {CLE}")
        self.assertEqual(q["en_tetes"]["content-type"], "application/json")
        self.assertEqual(q["en_tetes"]["idempotency-key"], "tadasong/9001/paroles/v1")
        self.assertTrue(q["en_tetes"]["user-agent"].startswith("tadasong-pipeline/"))
        self.assertEqual(q["json"], attendu, "la requête envoyée doit être exactement celle de l'essai à blanc")
        j = self.journal()
        self.assertEqual(len(j), 1)
        self.assertEqual(j[0]["statut"], "envoye")
        self.assertTrue(j[0]["id"])
        self.assertEqual(j[0]["limite_reponse"], "2026-10-25T07:15:00+01:00")
        b = json.loads((self.dossier / "brief.json").read_text(encoding="utf-8"))
        self.assertEqual(b["paroles_limite"], "2026-10-25T07:15:00+01:00")
        self.assertTrue((self.dossier / "emails/paroles-v1.html").exists())
        self.aucune_cle_dans_les_fichiers()

    def test_deja_envoye_rien_ne_repart(self):
        self.cle_fichier()
        self.assertEqual(self.lancer("send", str(self.dossier), "paroles").returncode, 0)
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_DEJA)
        self.assertIn("déjà envoyé", r.stderr)
        self.assertEqual(len(self.posts()), 1)

    def test_paroles_modifiees_version_suivante(self):
        self.cle_fichier()
        self.lancer("send", str(self.dossier), "paroles")
        self.changer_paroles("Mamie & Papi chantent aussi")
        r = self.lancer("send", str(self.dossier), "paroles-modifiees", "--changements", "« Mamie & Papi » au lieu de « Papy Jo »")
        self.assertEqual(r.returncode, 0, r.stderr)
        q = self.posts()[-1]
        self.assertEqual(q["en_tetes"]["idempotency-key"], "tadasong/9001/paroles-modifiees/v2")
        self.assertEqual(q["json"]["subject"], "Paroles modifiées : la chanson de Zoé-Lou (version 2)")
        self.assertIn("Ce que nous avons changé", q["json"]["text"])
        self.assertIn("«\u00a0Mamie &amp; Papi\u00a0»", q["json"]["html"])
        self.assertNotIn("\u202f", q["json"]["html"] + q["json"]["text"])

    def test_variable_env_et_cle_jamais_affichee(self):
        r = self.lancer("send", str(self.dossier), "tada", env={"RESEND_API_KEY": CLE})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.srv.requetes[0]["en_tetes"]["authorization"], f"Bearer {CLE}")
        self.aucune_cle_dans_les_fichiers()

    def test_envoi_test_a_soi_meme(self):
        self.cle_fichier()
        r = self.lancer("send", str(self.dossier), "paroles", "--a", "moi@example.org")
        self.assertEqual(r.returncode, 0, r.stderr)
        q = self.posts()[0]
        self.assertEqual(q["json"]["to"], ["moi@example.org"])
        self.assertTrue(q["json"]["subject"].startswith("[TEST] "))
        self.assertIn("/test-", q["en_tetes"]["idempotency-key"])
        self.assertTrue(self.journal()[0]["test"])
        self.assertNotIn("paroles_limite", json.loads((self.dossier / "brief.json").read_text(encoding="utf-8")))


class TestCle(Base):
    def test_cle_absente(self):
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_CLE)
        self.assertIn("aucune clé Resend", r.stderr)
        self.assertEqual(self.srv.requetes, [])

    def test_fichier_cle_trop_ouvert(self):
        self.cle_fichier(droits=0o644)
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_CLE)
        self.assertIn("chmod 600", r.stderr)
        self.assertEqual(self.srv.requetes, [])

    def test_cle_mal_copiee(self):
        self.cle_fichier("RESEND_API_KEY=pas-une-cle\n")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_CLE)
        self.assertNotIn("pas-une-cle", r.stdout + r.stderr)

    def test_verifier(self):
        self.cle_fichier(f'export RESEND_API_KEY="{CLE}"\n# commentaire\n')
        r = self.lancer("verifier")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Clé d’envoi : trouvée", r.stdout)
        self.assertIn("droits 600", r.stdout)

    def test_api_en_http_non_local_refusee(self):
        r = self.lancer("send", str(self.dossier), "paroles", "--dry-run", env={"RESEND_API_URL": "http://api.example.com"})
        self.assertEqual(r.returncode, er.E_USAGE)


class TestErreurs(Base):
    def setUp(self):
        super().setUp()
        self.cle_fichier()

    def test_429_trop_de_requetes_puis_ok(self):
        self.srv.forcer(429, "rate_limit_exceeded", "Too many requests.", {"retry-after": "1"})
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, 0, r.stderr)
        p = self.posts()
        self.assertEqual(len(p), 2)
        self.assertEqual(p[0]["en_tetes"]["idempotency-key"], p[1]["en_tetes"]["idempotency-key"])
        self.assertEqual(p[0]["brut"], p[1]["brut"])

    def test_429_quota_du_jour_sans_reessai(self):
        self.srv.forcer(429, "daily_quota_exceeded", "You have exceeded your daily email sending quota.")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_QUOTA)
        self.assertIn("quota du jour", r.stderr)
        self.assertEqual(len(self.posts()), 1)
        self.assertEqual(self.journal()[0]["statut"], "echec")

    def test_500_puis_ok(self):
        self.srv.forcer(500, "application_error", "An unexpected error occurred.")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self.posts()), 2)

    def test_503_persistant_puis_reprise_identique(self):
        for _ in range(3):
            self.srv.forcer(503, "service_unavailable", "API is temporarily unavailable")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_SERVEUR)
        self.assertEqual(self.journal()[0]["statut"], "en_cours")
        premier = self.posts()[0]["brut"]
        # le lendemain matin (heure différente) : on renvoie EXACTEMENT la même requête, pas une échéance recalculée
        r = self.lancer("send", str(self.dossier), "paroles", env={"TADASONG_MAINTENANT": "2026-10-25T08:00:00+01:00"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Reprise", r.stderr)
        self.assertEqual(self.posts()[-1]["brut"], premier)
        self.assertEqual(self.journal()[0]["statut"], "envoye")

    def test_validation_400(self):
        self.srv.forcer(400, "validation_error", "Invalid `to` field.")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_REFUS)
        self.assertIn("validation_error", r.stderr)
        self.assertEqual(self.journal()[0]["statut"], "echec")
        r = self.lancer("send", str(self.dossier), "paroles")        # nouvel essai autorisé (rien n'était parti)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_403_domaine_non_verifie(self):
        self.srv.forcer(403, "validation_error", "The tadasong.com domain is not verified. Please, add and verify your domain.")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_REFUS)
        self.assertIn("domaine d’envoi", r.stderr)

    def test_409_cle_anti_doublon_contenu_different(self):
        self.srv.forcer(409, "invalid_idempotent_request", "body was modified")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_REFUS)
        self.assertIn("--version", r.stderr)

    def test_401_cle_refusee(self):
        self.srv.forcer(401, "missing_api_key", "Missing API key in the authorization header.")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_CLE)

    def test_reseau_coupe(self):
        r = self.lancer("send", str(self.dossier), "paroles", env={"RESEND_API_URL": "http://127.0.0.1:9"})
        self.assertEqual(r.returncode, er.E_SERVEUR)
        self.assertIn("injoignable", r.stderr)


class TestProgrammation(Base):
    def setUp(self):
        super().setUp()
        self.cle_fichier(f"RESEND_API_KEY={CLE}\nRESEND_API_KEY_GESTION={CLE_GESTION}\n")

    def test_cadeau_auto_dst_et_lien(self):
        # Objet rassurant (02/10/2026) : qui offre + « chanson » + Tadasong, jamais « une surprise » seule.
        b = brief_fictif()
        self.changer_brief(cadeau=dict(b["cadeau"], signature="Anonyme", destinataire=""))
        self.assertEqual(self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto", "--dry-run").returncode, 0)
        anonyme = json.loads((self.dossier / "emails/apercu/cadeau-v1.requete.json").read_text(encoding="utf-8"))["corps"]
        self.assertEqual(anonyme["subject"], "Une chanson a été écrite pour toi · Tadasong")
        self.assertIn("Ta chanson personnalisée t’attend sur sa page privée tadasong.com", anonyme["html"])
        # Sans signature : pas deux fois « Une chanson a été … pour toi » d'affilée (titre puis 1re phrase).
        for corps in (anonyme["html"], anonyme["text"]):
            self.assertIn("Elle a été créée rien que pour toi et t’attend derrière le rideau", corps)
            self.assertNotIn("Une chanson a été créée rien que pour toi", corps)
        self.changer_brief(cadeau=b["cadeau"])
        r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto")
        self.assertEqual(r.returncode, 0, r.stderr)
        c = self.posts()[0]["json"]
        self.assertEqual(c["scheduled_at"], "2026-10-31T08:00:00.000Z")       # 9 h heure d'hiver = 8 h UTC
        self.assertEqual(c["to"], ["parents.zoe@example.com"])
        self.assertEqual(c["subject"], "Mamie & Papi t’ont offert une chanson · Tadasong")
        self.assertIn("Zoé-Lou, ta chanson personnalisée t’attend sur sa page privée tadasong.com", c["html"])
        self.assertIn("Mamie & Papi t’ont offert une chanson\n", c["text"])
        self.assertIn("Une chanson a été créée rien que pour toi. Elle t’attend derrière le rideau", c["text"])
        self.assertNotIn("surprise", c["subject"] + c["text"])
        self.assertIn('href="https://tadasong.com/pages/cadeau-ab12cd34ef56"', c["html"])   # myshopify -> domaine
        self.assertNotIn("myshopify", c["html"] + c["text"])
        self.assertIn("&lt;script&gt;", c["html"])
        self.assertNotIn("<script", c["html"])
        self.assertIn("<script>alert('x')</script>", c["text"])                # texte brut : tel quel, inoffensif
        self.assertNotIn("<img", c["html"])                                     # pas de logo configuré -> aucune image
        self.assertEqual(self.journal()[0]["statut"], "programme")

    def test_paroles_programmees_echeance_depuis_le_depart(self):
        r = self.lancer("schedule", str(self.dossier), "paroles", "--le", "2026-10-25T09:00", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        c = json.loads((self.dossier / "emails/apercu/paroles-v1.requete.json").read_text(encoding="utf-8"))["corps"]
        self.assertEqual(c["scheduled_at"], "2026-10-25T08:00:00.000Z")
        self.assertIn("avant dimanche 25\u00a0octobre à 21\u00a0h (heure de Paris)", c["text"])

    def test_refus_passe_et_plus_de_30_jours(self):
        for date, motif in (("2026-10-24T19:00", "passé"), ("2026-10-24T20:06", "passé"),
                            ("2026-11-24T21:00", "30 jours"), ("2027-01-01T09:00", "30 jours")):
            r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", date, "--dry-run")
            self.assertEqual(r.returncode, er.E_DATE, date)
            self.assertIn(motif, r.stderr)
        r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", "2026-11-22T09:00", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)      # 29 jours : accepté
        self.assertEqual(self.srv.requetes, [])

    def test_heures_ambigue_et_inexistante(self):
        r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", "2026-10-25T02:30", "--dry-run")
        self.assertEqual(r.returncode, er.E_DATE)
        self.assertIn("deux fois", r.stderr)
        r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", "2026-10-25T02:30+01:00", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        req = json.loads((self.dossier / "emails/apercu/cadeau-v1.requete.json").read_text(encoding="utf-8"))
        self.assertEqual(req["corps"]["scheduled_at"], "2026-10-25T01:30:00.000Z")
        r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", "2027-03-28T02:30", "--dry-run",
                        env={"TADASONG_MAINTENANT": "2027-03-20T10:00:00+01:00"})
        self.assertEqual(r.returncode, er.E_DATE)
        self.assertIn("n’existe pas", r.stderr)

    def test_reprogrammer_et_annuler_avec_email_lie(self):
        self.assertEqual(self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto").returncode, 0)
        self.assertEqual(self.lancer("schedule", str(self.dossier), "cadeau-parti", "--le", "auto").returncode, 0)
        ids = {e["modele"]: e["id"] for e in self.journal()}
        r = self.lancer("reschedule", str(self.dossier), "cadeau", "--le", "2026-11-02T10:00")
        self.assertEqual(r.returncode, 0, r.stderr)
        patchs = [q for q in self.srv.requetes if q["methode"] == "PATCH"]
        self.assertEqual({q["chemin"] for q in patchs}, {f"/emails/{ids['cadeau']}", f"/emails/{ids['cadeau-parti']}"})
        self.assertTrue(all(q["json"] == {"scheduled_at": "2026-11-02T09:00:00.000Z"} for q in patchs))
        self.assertTrue(all(q["en_tetes"]["authorization"] == f"Bearer {CLE_GESTION}" for q in patchs))
        r = self.lancer("cancel", str(self.dossier), "cadeau")
        self.assertEqual(r.returncode, er.E_USAGE)                  # --oui obligatoire
        self.assertIn("--oui", r.stderr)
        r = self.lancer("cancel", str(self.dossier), "cadeau", "--oui")
        self.assertEqual(r.returncode, 0, r.stderr)
        annul = [q["chemin"] for q in self.srv.requetes if q["chemin"].endswith("/cancel")]
        self.assertEqual(set(annul), {f"/emails/{ids['cadeau']}/cancel", f"/emails/{ids['cadeau-parti']}/cancel"})
        self.assertTrue(all(e["statut"] == "annule" for e in self.journal()))
        r = self.lancer("reschedule", str(self.dossier), "cadeau", "--le", "2026-11-03T10:00")
        self.assertEqual(r.returncode, er.E_DEJA)
        r = self.lancer("status", str(self.dossier))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("annulé", r.stdout)

    def test_cle_envoi_seulement_ne_peut_pas_annuler(self):
        self.cle_fichier(f"RESEND_API_KEY={CLE_ENVOI_SEUL}\n")
        self.assertEqual(self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto").returncode, 0)
        r = self.lancer("status", str(self.dossier))
        self.assertEqual(r.returncode, er.E_CLE)
        self.assertIn("Full access", r.stderr)
        r = self.lancer("reschedule", str(self.dossier), "cadeau", "--le", "2026-11-02T10:00", "--deja-fait")
        self.assertEqual(r.returncode, 0, r.stderr)                 # fait dans le tableau de bord : journal seulement
        self.assertEqual(self.journal()[0]["programme_pour"], "2026-11-02T10:00:00+01:00")
        self.assertEqual([q for q in self.srv.requetes if q["methode"] == "PATCH"], [])

    def test_status(self):
        self.lancer("send", str(self.dossier), "tada")
        r = self.lancer("status", str(self.dossier))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("remis", r.stdout)
        self.assertEqual(self.journal()[0]["etat_resend"], "delivered")


class TestRendu(unittest.TestCase):
    def test_moteur_echappe_et_ne_relit_pas_les_valeurs(self):
        t = er.rendre("<p>{{ a }}</p>{{{ b }}}{% if c %}oui{% else %}non{% endif %}",
                      {"a": "<script>&\"'", "b": "<br>", "c": "{{ a }}"}, True)
        self.assertEqual(t, "<p>&lt;script&gt;&amp;&quot;&#x27;</p><br>oui")
        t = er.rendre("{{ a }}", {"a": "{{ b }}", "b": "x"}, True)
        self.assertEqual(t, "{{ b }}")

    def test_variable_inconnue_arrete_tout(self):
        with self.assertRaises(er.Arret):
            er.rendre("Bonjour {{ prenomm }}", {"prenom": "x"}, True)

    def test_dates_francaises(self):
        ref = er.lire_date("2026-10-01T10:00:00+02:00")
        self.assertEqual(er.date_fr(er.lire_date("2026-11-01T09:30"), ref=ref), "dimanche 1er novembre à 9 h 30")
        self.assertEqual(er.date_fr(er.lire_date("2027-01-02T08:00"), ref=ref), "samedi 2 janvier 2027 à 8 h")

    def test_elision_et_pluriel(self):
        self.assertEqual(er.de("Anaïs"), "d’Anaïs")
        self.assertEqual(er.de("Zoé-Lou"), "de Zoé-Lou")
        self.assertEqual(er.de("Élise"), "d’Élise")
        self.assertTrue(er.signature_plurielle("Mamie & Papi", {}))
        self.assertTrue(er.signature_plurielle("Papa et Maman", {}))
        self.assertFalse(er.signature_plurielle("Tata Jo", {}))
        self.assertEqual(er.signature_cadeau({"signature": "De la part de : « Mamie & Papi »"}), "Mamie & Papi")
        self.assertEqual(er.signature_cadeau({"signature": "Anonyme"}), "")

    def test_tous_les_modeles_ont_html_et_texte(self):
        # modèles rangés par langue depuis le 04/10/2026 : pipeline/emails/fr|en|es/
        for langue in ("fr", "en", "es"):
            for m in er.MODELES:
                for ext in ("html", "txt"):
                    self.assertTrue((er.DOSSIER_MODELES / langue / f"{m}.{ext}").exists(), f"{langue}/{m}.{ext}")


class TestCorrectionsEnvoi(Base):
    """Corrections après vérification (01/10/2026) : doublons E2b, 409 en cours, redirection, réponse illisible…"""

    def setUp(self):
        super().setUp()
        self.cle_fichier()

    def cles(self):
        return [q["en_tetes"]["idempotency-key"] for q in self.posts()]

    def test_e2b_double_lancement_ne_renvoie_rien(self):
        d = str(self.dossier)
        self.assertEqual(self.lancer("send", d, "paroles").returncode, 0)
        r = self.lancer("send", d, "paroles-modifiees", "--changements", "Mamie Jo")
        self.assertEqual(r.returncode, er.E_DEJA)                    # paroles.txt pas encore modifié
        self.assertIn("n’ont pas changé", r.stderr)
        self.changer_paroles("Mamie Jo chante aussi")
        self.assertEqual(self.lancer("send", d, "paroles-modifiees", "--changements", "Mamie Jo").returncode, 0)
        r = self.lancer("send", d, "paroles-modifiees", "--changements", "Mamie Jo")   # relancé par erreur
        self.assertEqual(r.returncode, er.E_DEJA)
        self.assertEqual(self.cles(), ["tadasong/9001/paroles/v1", "tadasong/9001/paroles-modifiees/v2"])
        self.changer_paroles("Et Papi aussi")
        self.assertEqual(self.lancer("send", d, "paroles-modifiees", "--changements", "Papi").returncode, 0)
        self.assertEqual(self.cles()[-1], "tadasong/9001/paroles-modifiees/v3")
        self.assertEqual(self.lancer("send", d, "paroles-modifiees", "--version", "4").returncode, 0)   # forcé : permis

    def test_e2b_reprise_apres_503_meme_version(self):
        d = str(self.dossier)
        self.lancer("send", d, "paroles")
        self.changer_paroles("Mamie Jo chante aussi")
        for _ in range(3):
            self.srv.forcer(503, "service_unavailable", "API is temporarily unavailable")
        self.assertEqual(self.lancer("send", d, "paroles-modifiees", "--changements", "Mamie Jo").returncode, er.E_SERVEUR)
        premier = self.posts()[1]["brut"]
        r = self.lancer("send", d, "paroles-modifiees", "--changements", "Mamie Jo",
                        env={"TADASONG_MAINTENANT": "2026-10-25T08:00:00+01:00"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Reprise", r.stderr)
        self.assertEqual(self.posts()[-1]["brut"], premier)
        self.assertEqual(set(self.cles()[1:]), {"tadasong/9001/paroles-modifiees/v2"})
        self.assertEqual([(e["modele"], e["version"], e["statut"]) for e in self.journal()],
                         [("paroles", 1, "envoye"), ("paroles-modifiees", 2, "envoye")])

    def test_e2b_apres_refus_reprend_la_meme_version(self):
        d = str(self.dossier)
        self.lancer("send", d, "paroles")
        self.changer_paroles("Mamie Jo chante aussi")
        self.srv.forcer(400, "validation_error", "Invalid `to` field.")
        self.assertEqual(self.lancer("send", d, "paroles-modifiees").returncode, er.E_REFUS)
        self.assertEqual(self.lancer("send", d, "paroles-modifiees").returncode, 0)
        self.assertEqual(self.cles()[1:], ["tadasong/9001/paroles-modifiees/v2"] * 2)

    def test_409_requete_identique_en_cours_reprise_sans_doublon(self):
        d = str(self.dossier)
        for _ in range(3):
            self.srv.forcer(409, "concurrent_idempotent_requests", "There is another request in progress.")
        r = self.lancer("send", d, "paroles")
        self.assertEqual(r.returncode, er.E_SERVEUR)
        self.assertNotIn("--version suivante", r.stderr)
        self.assertEqual(self.journal()[0]["statut"], "en_cours")
        r = self.lancer("send", d, "paroles", env={"TADASONG_MAINTENANT": "2026-10-25T08:00:00+01:00"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Reprise", r.stderr)
        self.assertEqual(self.posts()[-1]["brut"], self.posts()[0]["brut"])
        b = json.loads((self.dossier / "brief.json").read_text(encoding="utf-8"))
        self.assertEqual(b["paroles_limite"], "2026-10-25T07:15:00+01:00")

    def test_redirection_jamais_suivie(self):
        port = self.srv.serveur.server_address[1]
        self.srv.forcer(307, "", "", {"Location": f"http://localhost:{port}/vole"})
        r = self.lancer("send", str(self.dossier), "tada")
        self.assertEqual(r.returncode, er.E_SERVEUR)
        self.assertIn("redirection", r.stderr)
        self.assertEqual([q["chemin"] for q in self.srv.requetes], ["/emails"])     # rien vers /vole
        self.assertEqual(self.journal()[0]["statut"], "en_cours")
        r = self.lancer("send", str(self.dossier), "tada")                           # reprise identique
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.posts()[0]["brut"], self.posts()[1]["brut"])

    def test_api_autre_hote_refusee(self):
        for url in ("https://evil.example.com", "https://api.resend.com.evil.example.com", "http://api.resend.com"):
            r = self.lancer("send", str(self.dossier), "paroles", "--dry-run", env={"RESEND_API_URL": url})
            self.assertEqual(r.returncode, er.E_USAGE, url)
            self.assertIn("api.resend.com", r.stderr)

    def test_reponse_illisible_sans_trace_python(self):
        self.srv.forcer_brut(200, b"<html>Bad gateway</html>")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_SERVEUR)
        self.assertIn("illisible", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.journal()[0]["statut"], "en_cours")
        self.assertEqual(self.lancer("send", str(self.dossier), "paroles").returncode, 0)

    def test_erreur_inattendue_code_8_sans_cle(self):
        (self.dossier / "emails").mkdir()
        (self.dossier / "emails" / "journal.json").write_text('{"autre": 1}', encoding="utf-8")
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_BUG)
        self.assertIn("Erreur inattendue", r.stderr)

    def test_apercu_puis_envoi_dans_le_quart_d_heure_meme_heure_limite(self):
        self.lancer("send", str(self.dossier), "paroles", "--dry-run")                # 20 h 05 -> 7 h 15
        apercu = json.loads((self.dossier / "emails/apercu/paroles-v1.requete.json").read_text(encoding="utf-8"))
        self.assertEqual(apercu["_tadasong"]["limite_reponse"], "2026-10-25T07:15:00+01:00")
        r = self.lancer("send", str(self.dossier), "paroles", env={"TADASONG_MAINTENANT": "2026-10-24T20:25:00+02:00"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.posts()[0]["json"], apercu["corps"])                   # exactement ce qui a été validé
        self.assertIn("identique à l’aperçu", r.stdout)

    def test_apercu_trop_ancien_heure_limite_recalculee_et_signalee(self):
        self.lancer("send", str(self.dossier), "paroles", "--dry-run")
        r = self.lancer("send", str(self.dossier), "paroles", env={"TADASONG_MAINTENANT": "2026-10-24T20:40:00+02:00"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("RECALCULÉE", r.stderr)
        self.assertEqual(self.journal()[0]["limite_reponse"], "2026-10-25T07:45:00+01:00")

    def test_livraison_affichee_meme_avec_une_date_sans_heure(self):
        self.changer_brief(date="2026-10-24")
        self.lancer("send", str(self.dossier), "paroles", "--dry-run")
        t = (self.dossier / "emails/apercu/paroles-v1.txt").read_text(encoding="utf-8")
        self.assertIn("arrivera au plus tard le lundi 26 octobre.", t)
        self.changer_brief(date="2026-10-24", commande_cree_le="2026-10-24T17:10:00Z")
        self.lancer("send", str(self.dossier), "paroles", "--dry-run")
        t = (self.dossier / "emails/apercu/paroles-v1.txt").read_text(encoding="utf-8")
        self.assertIn("lundi 26 octobre à 18 h 10 (heure de Paris).", t)

    def test_adresses_avec_accents(self):
        b = brief_fictif()
        b["cadeau"]["email"] = "zoe@café.fr"
        self.changer_brief(cadeau=b["cadeau"])
        r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        req = json.loads((self.dossier / "emails/apercu/cadeau-v1.requete.json").read_text(encoding="utf-8"))
        self.assertEqual(req["corps"]["to"], ["zoe@xn--caf-dma.fr"])
        self.changer_brief(client={"nom": "Anaïs", "email": "anaïs@exemple.fr"})
        r = self.lancer("send", str(self.dossier), "paroles", "--dry-run")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.assertIn("avant le @", r.stderr)


class TestCorrectionsCadeau(Base):
    def setUp(self):
        super().setUp()
        self.cle_fichier(f"RESEND_API_KEY={CLE}\nRESEND_API_KEY_GESTION={CLE_GESTION}\n")

    def programmer_les_deux(self):
        self.assertEqual(self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto").returncode, 0)
        self.assertEqual(self.lancer("schedule", str(self.dossier), "cadeau-parti", "--le", "auto").returncode, 0)
        return {e["modele"]: e["id"] for e in self.journal()}

    def test_annulation_interrompue_se_termine_a_la_relance(self):
        ids = self.programmer_les_deux()
        for _ in range(3):
            self.srv.forcer(503, "service_unavailable", "API is temporarily unavailable", si=f"{ids['cadeau-parti']}/cancel")
        r = self.lancer("cancel", str(self.dossier), "cadeau", "--oui")
        self.assertEqual(r.returncode, er.E_SERVEUR)
        self.assertEqual({e["modele"]: e["statut"] for e in self.journal()}, {"cadeau": "annule", "cadeau-parti": "programme"})
        r = self.lancer("cancel", str(self.dossier), "cadeau", "--oui")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.srv.emails[ids["cadeau-parti"]]["etat"], "canceled")
        self.assertTrue(all(e["statut"] == "annule" for e in self.journal()))
        self.assertEqual(self.lancer("cancel", str(self.dossier), "cadeau", "--oui").returncode, er.E_DEJA)

    def test_cle_envoi_seulement_consignes_et_deja_fait_email_par_email(self):
        self.cle_fichier(f"RESEND_API_KEY={CLE_ENVOI_SEUL}\n")
        ids = self.programmer_les_deux()
        r = self.lancer("reschedule", str(self.dossier), "cadeau", "--le", "2026-11-02T10:00")
        self.assertEqual(r.returncode, er.E_CLE)
        for i in ids.values():
            self.assertIn(i, r.stderr)
        self.assertIn("cadeau-parti --id", r.stderr)
        r = self.lancer("reschedule", str(self.dossier), "cadeau", "--le", "2026-11-02T10:00", "--deja-fait")
        self.assertEqual(r.returncode, 0, r.stderr)
        j = {e["modele"]: e["programme_pour"] for e in self.journal()}
        self.assertEqual(j, {"cadeau": "2026-11-02T10:00:00+01:00", "cadeau-parti": "2026-10-31T09:00:00+01:00"})
        self.assertIn("toujours programmé", r.stderr)
        r = self.lancer("reschedule", str(self.dossier), "cadeau-parti", "--id", ids["cadeau-parti"],
                        "--le", "2026-11-02T10:00", "--seul", "--deja-fait")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.journal()[1]["programme_pour"], "2026-11-02T10:00:00+01:00")
        # un seul PATCH : la 1re tentative, refusée (401) ; --deja-fait n'appelle jamais Resend
        self.assertEqual(len([q for q in self.srv.requetes if q["methode"] == "PATCH"]), 1)

    def test_e5_jamais_sans_e4_et_a_la_meme_heure(self):
        d = str(self.dossier)
        self.srv.forcer(403, "validation_error", "The mail.tadasong.com domain is not verified.")
        self.assertEqual(self.lancer("schedule", d, "cadeau", "--le", "auto").returncode, er.E_REFUS)
        r = self.lancer("schedule", d, "cadeau-parti", "--le", "auto")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.assertEqual(len(self.posts()), 1)
        self.assertEqual(self.lancer("schedule", d, "cadeau", "--le", "auto").returncode, 0)
        self.assertEqual(self.lancer("schedule", d, "cadeau-parti", "--le", "2026-11-01T09:00").returncode, er.E_DATE)
        self.assertEqual(self.lancer("send", d, "cadeau-parti").returncode, er.E_USAGE)
        self.assertEqual(self.lancer("reschedule", d, "cadeau", "--le", "2026-11-02T10:00", "--seul").returncode, 0)
        self.assertEqual(self.lancer("schedule", d, "cadeau-parti", "--le", "auto").returncode, 0)
        self.assertEqual(self.posts()[-1]["json"]["scheduled_at"], "2026-11-02T09:00:00.000Z")   # date réelle d'E4

    def test_tada_date_du_cadeau_passee_ou_changee(self):
        b = brief_fictif()
        b["cadeau"]["envoi_iso"] = "2026-10-24T19:00:00+02:00"
        self.changer_brief(cadeau=b["cadeau"])
        r = self.lancer("send", str(self.dossier), "tada", "--dry-run")
        t = (self.dossier / "emails/apercu/tada-v1.txt").read_text(encoding="utf-8")
        self.assertIn("Zoé-Lou vient de la recevoir par email", t)
        self.assertNotIn("recevra", t)
        self.assertIn("send", r.stderr)
        self.changer_brief(cadeau=brief_fictif()["cadeau"])
        self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto")
        self.lancer("reschedule", str(self.dossier), "cadeau", "--le", "2026-11-02T10:00")
        self.lancer("send", str(self.dossier), "tada", "--dry-run")
        t = (self.dossier / "emails/apercu/tada-v1.txt").read_text(encoding="utf-8")
        self.assertIn("la recevra le lundi 2 novembre à 10 h", t)

    def test_un_seul_canal_pour_le_cadeau(self):
        d = str(self.dossier)
        r = self.lancer("schedule", d, "cadeau", "--le", "auto", "--etiquettes", "livre, cadeau, cadeau-envoye")
        self.assertEqual(r.returncode, er.E_DEJA)
        r = self.lancer("schedule", d, "cadeau", "--le", "auto", "--etiquettes", "livre,cadeau-annule")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.changer_brief(etiquettes=["livre", "cadeau-test-envoye"])
        self.assertEqual(self.lancer("schedule", d, "cadeau", "--le", "auto").returncode, er.E_DEJA)
        self.changer_brief(etiquettes=[])
        c = json.loads((er.DOSSIER_MODELES / "config.json").read_text(encoding="utf-8"))
        c["espace_paroles"] = False
        c["canal_cadeau"] = "mechanic"
        cfg = self.tmp / "config-mechanic.json"
        cfg.write_text(json.dumps(c), encoding="utf-8")
        r = self.lancer("--config", str(cfg), "schedule", d, "cadeau", "--le", "auto")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.assertIn("Mechanic", r.stderr)
        self.assertEqual(self.lancer("--config", str(cfg), "send", d, "tada").returncode, 0)    # E3 non concerné
        self.assertEqual([q["json"]["subject"].startswith("Ta-da") for q in self.posts()], [True])


class TestCorrectionsTextes(Base):
    def test_elision_h_et_y(self):
        attendu = {"Hugo": "d’Hugo", "Hélène": "d’Hélène", "Héloïse": "d’Héloïse", "Yves": "d’Yves", "Yanis": "de Yanis",
                   "Harry": "de Harry", "Anaïs": "d’Anaïs", "Zoé-Lou": "de Zoé-Lou", "Théo": "de Théo"}
        self.assertEqual({k: er.de(k) for k in attendu}, attendu)

    def apercu_cadeau(self, signature):
        b = brief_fictif()
        b["cadeau"]["signature"] = signature
        self.changer_brief(cadeau=b["cadeau"])
        r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads((self.dossier / "emails/apercu/cadeau-v1.requete.json").read_text(encoding="utf-8"))["corps"]

    def test_signature_nous(self):
        c = self.apercu_cadeau("De la part de : Nous deux")
        self.assertEqual(c["subject"], "Nous deux t’avons offert une chanson · Tadasong")
        self.assertIn("Nous deux avons choisi de t’en offrir une.", c["text"])
        self.assertNotIn("t’ont", c["text"])
        self.assertNotIn("nous avons donné", c["text"].lower())
        self.assertIn("Cette adresse email nous a été donnée par la personne qui offre ce cadeau.", c["text"])

    def test_cadeau_ni_tu_ni_vous_melanges(self):
        c = self.apercu_cadeau("De la part de : « Mamie & Papi »")
        corps = c["text"].split("\n--\n")[0].lower()
        for mot in (" vous ", " votre ", " vos "):
            self.assertNotIn(mot, " " + corps.replace("\n", " ") + " ", mot)
        self.assertIn("Mamie & Papi nous ont donné cette adresse email pour ce cadeau.", c["text"])

    def test_cadeau_parti_dit_vient_de_partir(self):
        self.lancer("send", str(self.dossier), "cadeau-parti", "--dry-run")
        c = json.loads((self.dossier / "emails/apercu/cadeau-parti-v1.requete.json").read_text(encoding="utf-8"))["corps"]
        self.assertIn("vient de partir vers parents.zoe@example.com", c["text"])
        self.assertNotIn("vient de recevoir", c["text"] + c["html"])
        self.assertIn("word-break:break-all", c["html"])


class TestEspaceParoles(Base):
    """Bouton « Lire et valider mes paroles » (espace paroles, boutique/ESPACE-PAROLES.md), décision du 01/10/2026 (soir)."""

    SECRET = "secret-de-test-UNIQUEMENT-0123456789abcdefABCDEF"   # factice

    def setUp(self):
        super().setUp()
        conf = json.loads((er.DOSSIER_MODELES / "config.json").read_text(encoding="utf-8"))
        conf["espace_paroles"] = True
        self.config = self.tmp / "config.json"
        self.config.write_text(json.dumps(conf, ensure_ascii=False), encoding="utf-8")

    def jeton(self, jours=30, maintenant=MAINTENANT):
        from datetime import datetime, timedelta
        e = datetime.fromisoformat(maintenant) + timedelta(days=jours)
        import base64, hashlib, hmac
        p = base64.urlsafe_b64encode(json.dumps({"v": 1, "o": "6543210987654", "c": "TS-MG8K2L1Q-A1B2C3D4", "e": int(e.timestamp())},
                                                separators=(",", ":")).encode()).rstrip(b"=").decode()
        s = base64.urlsafe_b64encode(hmac.new(self.SECRET.encode(), p.encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
        return f"{p}.{s}"

    def avec_lien(self, lien=None, **maj):
        lien = lien or "https://tadasong.com/pages/mes-paroles#c=" + self.jeton()
        self.changer_brief(espace_paroles={"lien": lien}, **maj)
        return lien

    def apercu(self, modele="paroles", *extra, config=True):
        args = (["--config", str(self.config)] if config else []) + ["send", str(self.dossier), modele, *extra, "--dry-run"]
        r = self.lancer(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        v = next((x for x in extra if x.startswith("--version=")), None)
        nom = f"{modele}-v{v.split('=')[1] if v else (1 if modele == 'paroles' else 2)}"
        return json.loads((self.dossier / f"emails/apercu/{nom}.requete.json").read_text(encoding="utf-8"))["corps"], r

    def test_bouton_vers_le_lien_avec_jeton_intact(self):
        lien = self.avec_lien()
        c, r = self.apercu()
        self.assertIn(f'href="{lien}"', c["html"])                       # #c=… gardé tel quel (pas de query ni coupure)
        self.assertEqual(c["html"].count(f'href="{lien}"'), 3)           # bouton principal, bouton du bas, lien à copier
        self.assertIn(">Lire et valider mes paroles</a>", c["html"])
        self.assertIn(">Valider mes paroles</a>", c["html"])
        self.assertIn(">> Lire et valider mes paroles : " + lien, c["text"])
        self.assertIn("« C’est parfait »", c["text"])
        self.assertIn("Validez vos paroles (ou répondez OK à cet email)", c["text"])
        self.assertIn("nous lançons la création pour tenir le délai de 48 h.", c["text"])
        self.assertNotIn("Deux allers-retours", c["text"])
        self.assertNotIn("rien à faire", c["text"] + c["html"])
        self.assertIn("Bouton « Lire et valider mes paroles » : oui", r.stdout)
        # le bouton principal vient AVANT les paroles, la mention « sans nouvelles » est discrète (15 px, gris)
        self.assertLess(c["html"].index("Lire et valider mes paroles"), c["html"].index("Les paroles complètes"))
        self.assertRegex(c["html"], r'font-size:15px;line-height:1\.55;color:#6B5A78;">Sans nouvelles de vous avant')

    def test_domaine_myshopify_reecrit_jeton_garde(self):
        j = self.jeton()
        self.avec_lien("https://eak722-v2.myshopify.com/pages/mes-paroles#c=" + j)
        c, _ = self.apercu()
        self.assertIn('href="https://tadasong.com/pages/mes-paroles#c=' + j + '"', c["html"])

    def test_lien_refuse_autre_domaine_expire_ou_sans_jeton(self):
        for lien in ("https://exemple-pirate.com/pages/mes-paroles#c=" + self.jeton(),
                     "https://tadasong.com/pages/mes-paroles#c=" + self.jeton(jours=1),
                     "http://tadasong.com/pages/mes-paroles#c=" + self.jeton(),
                     "https://tadasong.com/pages/mes-paroles?c=" + self.jeton(),     # ancienne forme : la page la refuse
                     "https://tadasong.com/pages/mes-paroles"):
            self.avec_lien(lien)
            r = self.lancer("--config", str(self.config), "send", str(self.dossier), "paroles", "--dry-run")
            self.assertEqual(r.returncode, er.E_USAGE, lien)
        self.assertEqual(self.srv.requetes, [])

    def test_espace_active_sans_lien_envoi_reel_refuse(self):
        self.cle_fichier()
        c, r = self.apercu()                                             # l'aperçu passe, avec un avertissement
        self.assertIn("pas de lien", r.stderr)
        self.assertNotIn("Lire et valider", c["html"])
        r = self.lancer("--config", str(self.config), "send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.assertIn("lien_paroles.py lien", r.stderr)
        self.assertEqual(self.posts(), [])

    def test_espace_coupe_pas_de_bouton_meme_avec_lien(self):
        self.avec_lien()
        c, r = self.apercu(config=False)                                 # config.json du projet : espace_paroles = false
        self.assertNotIn("mes-paroles", c["html"] + c["text"])
        self.assertIn("Répondez simplement « OK » à cet email", c["text"])
        self.assertIn("Deux allers-retours sont inclus.", c["text"])

    def publier(self, version=1):
        """Ce que fait pipeline/lien_paroles.py « publier » dans brief.json (version publiée + empreinte des paroles)."""
        b = json.loads((self.dossier / "brief.json").read_text(encoding="utf-8"))
        ep = dict(b.get("espace_paroles") or {}, version_publiee=version, empreinte=er.empreinte_paroles(self.dossier, b))
        self.changer_brief(espace_paroles=ep)

    def test_envoi_reel_avec_bouton(self):
        lien = self.avec_lien()
        self.publier()
        self.cle_fichier()
        r = self.lancer("--config", str(self.config), "send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f'href="{lien}"', self.posts()[0]["json"]["html"])

    def test_envoi_reel_refuse_si_la_page_n_a_pas_ces_paroles(self):
        """Le bouton doit mener aux paroles de CET email : « publier » + EnregistrerParoles avant l'envoi réel."""
        self.avec_lien()
        self.cle_fichier()
        c, r = self.apercu()                                             # l'aperçu passe et le dit
        self.assertIn("Page « Mes paroles » : À PUBLIER", r.stdout)
        r = self.lancer("--config", str(self.config), "send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.assertIn("lien_paroles.py publier", r.stderr)
        self.publier()
        self.changer_paroles("Une ligne ajoutée après la publication")   # paroles.txt changé après « publier »
        r = self.lancer("--config", str(self.config), "send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.assertIn("a changé depuis la publication", r.stderr)
        self.publier()
        r = self.lancer("--config", str(self.config), "send", str(self.dossier), "paroles-modifiees", "--version", "2",
                        "--changements", "Une ligne ajoutée.")
        self.assertEqual(r.returncode, er.E_USAGE)                       # la page montre la v1, l'email serait la v2
        self.assertIn("la page montre la version 1, cet email est la version 2", r.stderr)
        self.assertEqual(self.posts(), [])
        self.publier(2)
        _, r = self.apercu("paroles-modifiees", "--version=2", "--changements", "Une ligne ajoutée.")
        self.assertIn("Page « Mes paroles » : à jour (version 2)", r.stdout)
        r = self.lancer("--config", str(self.config), "send", str(self.dossier), "paroles-modifiees", "--version", "2",
                        "--changements", "Une ligne ajoutée.")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_express_jamais_de_bouton(self):
        self.avec_lien(express=True)
        c, r = self.apercu()
        self.assertEqual(c["subject"], "Les paroles de la chanson de Zoé-Lou sont prêtes")
        self.assertIn("la création de la chanson est déjà lancée", c["text"])
        self.assertIn("Répondez à cet email au plus vite", c["text"])
        self.assertNotIn("mes-paroles", c["html"] + c["text"])           # création lancée : pas de page à valider
        self.assertNotIn("Sans nouvelles", c["text"] + c["html"])
        self.assertNotIn("Validez vos paroles", c["text"])
        self.cle_fichier()
        self.changer_brief(espace_paroles={})                             # express sans lien : l'envoi réel passe
        r = self.lancer("--config", str(self.config), "send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_e2b_avec_lien_et_version_imposee(self):
        lien = self.avec_lien()
        self.changer_paroles("Mamie Jo chante aussi")
        c, r = self.apercu("paroles-modifiees", "--version=4", "--changements", "Mamie Jo ajoutée au pont.")
        self.assertEqual(c["subject"], "Paroles modifiées : la chanson de Zoé-Lou (version 4)")
        self.assertIn(f'href="{lien}"', c["html"])
        self.assertIn("Validez cette version (ou répondez OK à cet email)", c["text"])
        self.assertIn("nous lançons la création avec cette version pour tenir le délai.", c["text"])
        self.assertIn("Le délai de livraison repart de cette nouvelle version", c["text"])
        self.assertNotIn("sans réponse de votre part, votre chanson", c["text"].lower())

    def test_e2b_sans_lien(self):
        self.changer_paroles("Mamie Jo chante aussi")
        c, _ = self.apercu("paroles-modifiees", "--changements", "Mamie Jo", config=False)
        self.assertNotIn("Lire et valider", c["html"])
        self.assertIn("Répondez simplement « OK » à cet email", c["text"])
        self.assertIn("Sans nouvelles de vous avant", c["text"])


if __name__ == "__main__":
    unittest.main()
