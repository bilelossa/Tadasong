"""Tests de pipeline/lien_paroles.py (espace paroles, côté routine). Données 100 % fictives, secret factice, aucun réseau.

Lancer :  python3 -m unittest discover -s pipeline/emails/tests -v
HOME pointe vers un dossier temporaire : le vrai ~/.tadasong n'est jamais lu ni modifié.
Le format (jeton, valeur du métachamp, brief_ia) vient de paroles-ia/outils/espace_paroles.py : ces tests vérifient
aussi que l'intégration suit ce format (statuts du Worker, règles pour l'IA, rien de personnel vers l'IA).
"""
import base64
import hashlib
import hmac
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

ICI = Path(__file__).resolve().parent
PIPELINE = ICI.parent.parent
RACINE = PIPELINE.parent
SCRIPT = PIPELINE / "lien_paroles.py"
CAS = PIPELINE / "tests_controle" / "cas" / "03_theo_demo"     # paroles fictives qui passent le contrôle (code 0)
OUTIL = RACINE / "paroles-ia" / "outils" / "espace_paroles.py"
sys.path.insert(0, str(PIPELINE))
import email_resend as er  # noqa: E402
MAINTENANT = "2026-10-12T09:05:00+02:00"
GID = "gid://shopify/Order/9100000001101"
C = "TS-MG8K2L1Q-A1B2C3D4"


def lu(paroles=None, tags=None, digest="d1", journal="", gid=GID, name="#1101"):
    o = {"id": gid, "name": name, "cancelledAt": None, "closed": False, "tags": tags or ["paroles-envoyees"],
         "paroles": {"jsonValue": paroles, "compareDigest": digest} if paroles is not None else None,
         "journal": {"value": journal, "compareDigest": "j1"} if journal else None}
    return {"data": {"order": o}}


@unittest.skipUnless(OUTIL.exists(), "paroles-ia/outils/espace_paroles.py absent")
class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="tds-lien-"))
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.d = self.tmp / "commandes" / "1101"
        self.d.mkdir(parents=True)
        for f in ("paroles.txt", "style.txt"):
            shutil.copy(CAS / f, self.d / f)
        self.ecrire_brief()
        self.paroles = (self.d / "paroles.txt").read_text(encoding="utf-8")
        self.env = {"PATH": os.environ.get("PATH", ""), "HOME": str(self.home), "TADASONG_MAINTENANT": MAINTENANT,
                    "LANG": "fr_FR.UTF-8"}
        conf = json.loads((PIPELINE / "emails" / "config.json").read_text(encoding="utf-8"))
        conf["espace_paroles"] = True
        self.config = self.tmp / "config.json"
        self.config.write_text(json.dumps(conf, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ecrire_brief(self, **maj):
        b = json.loads((CAS / "brief.json").read_text(encoding="utf-8"))
        b.update({"_note": "COMMANDE FICTIVE (tests)", "commande": "#1101", "commande_gid": GID, "commande_id_quiz": C,
                  "commande_cree_le": "2026-10-12T06:20:11Z",
                  "client": {"nom": "Claire Fictive", "prenom": "Claire", "email": "claire.test@example.com"},
                  "de_la_part_de": "Mamie Jo",
                  "cadeau": {"destinataire": "Théo", "email": "parents.test@example.com", "signature": "De la part de : Mamie Jo",
                             "message": "Bon anniversaire mon grand"}})
        b.update(maj)
        (self.d / "brief.json").write_text(json.dumps(b, ensure_ascii=False, indent=2), encoding="utf-8")

    def lancer(self, *args, env=None):
        r = subprocess.run([sys.executable, str(SCRIPT), "--config", str(self.config), *map(str, args)],
                           env=dict(self.env, **(env or {})), capture_output=True, text=True, timeout=120)
        s = self.secret_lu()
        if s:
            for f in (r.stdout, r.stderr):
                self.assertNotIn(s, f, "le secret apparaît dans la sortie !")
        return r

    def secret_lu(self):
        f = self.home / ".tadasong" / "paroles.env"
        if not f.exists():
            return ""
        return next((l.split("=", 1)[1] for l in f.read_text().splitlines() if l.startswith("PAROLES_HMAC_SECRET=")), "")

    def secret(self):
        r = self.lancer("creer-secret")
        self.assertEqual(r.returncode, 0, r.stderr)
        return self.secret_lu()

    def brief_lu(self):
        return json.loads((self.d / "brief.json").read_text(encoding="utf-8"))

    def ecrire_lu(self, donnees, nom="lu.json"):
        f = self.d / nom
        f.write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
        return f

    def apercu(self, modele="paroles", version=1, limite="2026-10-12T21:15:00+02:00"):
        p = self.d / "emails" / "apercu"
        p.mkdir(parents=True, exist_ok=True)
        (p / f"{modele}-v{version}.requete.json").write_text(json.dumps({"_tadasong": {"limite_reponse": limite}}), encoding="utf-8")

    def variables(self):
        return json.loads((self.d / "espace_paroles" / "variables.json").read_text(encoding="utf-8"))

    def valeur(self):
        return json.loads(self.variables()["EnregistrerParoles"]["metafields"][0]["value"])


class TestSecretEtLien(Base):
    def test_creer_secret_600_jamais_affiche_et_pas_ecrase(self):
        r = self.lancer("creer-secret")
        self.assertEqual(r.returncode, 0, r.stderr)
        f = self.home / ".tadasong" / "paroles.env"
        self.assertEqual(oct(f.stat().st_mode & 0o777), "0o600")
        s = self.secret_lu()
        self.assertGreaterEqual(len(s), 43)
        self.assertIn("wrangler secret put PAROLES_HMAC_SECRET", r.stdout)
        self.assertEqual(self.lancer("creer-secret").returncode, 7)
        self.assertEqual(self.secret_lu(), s)
        self.assertEqual(self.lancer("creer-secret", "--remplacer").returncode, 0)
        self.assertNotEqual(self.secret_lu(), s)

    def test_secret_trop_ouvert_refuse(self):
        self.secret()
        os.chmod(self.home / ".tadasong" / "paroles.env", 0o644)
        r = self.lancer("lien", self.d)
        self.assertEqual(r.returncode, 2)
        self.assertIn("chmod 600", r.stderr)

    def test_lien_format_signature_et_expiration(self):
        s = self.secret()
        r = self.lancer("lien", self.d)
        self.assertEqual(r.returncode, 0, r.stderr)
        lien = self.brief_lu()["espace_paroles"]["lien"]
        self.assertTrue(lien.startswith("https://tadasong.com/pages/mes-paroles#c="))
        self.assertNotIn(lien.split("#c=")[1], r.stdout)              # tronqué à l'écran (sauf --afficher)
        p, sig = lien.split("#c=")[1].split(".")
        charge = json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4)))
        self.assertEqual(set(charge), {"v", "o", "c", "e"})
        self.assertEqual((charge["v"], charge["o"], charge["c"]), (1, "9100000001101", C))
        self.assertEqual(charge["e"], int((datetime.fromisoformat(MAINTENANT) + timedelta(days=30)).timestamp()))
        mac = base64.urlsafe_b64encode(hmac.new(s.encode(), p.encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
        self.assertEqual(sig, mac)
        self.lancer("lien", self.d)                                     # même lien au 2e appel (E2b)
        self.assertEqual(self.brief_lu()["espace_paroles"]["lien"], lien)
        self.lancer("lien", self.d, "--nouveau", env={"TADASONG_MAINTENANT": "2026-10-12T10:05:00+02:00"})
        self.assertNotEqual(self.brief_lu()["espace_paroles"]["lien"], lien)

    def test_verifier_lien(self):
        self.secret()
        self.lancer("lien", self.d)
        lien = self.brief_lu()["espace_paroles"]["lien"]
        r = self.lancer("verifier-lien", lien)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("VALIDE", r.stdout)
        j = lien.split("#c=")[1]
        r = self.lancer("verifier-lien", j[:-3] + ("AAA" if not j.endswith("AAA") else "BBB"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("signature FAUSSE", r.stdout)
        r = self.lancer("verifier-lien", lien, env={"TADASONG_MAINTENANT": "2026-11-20T09:00:00+01:00"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("EXPIRÉ", r.stdout)

    def test_lien_toujours_en_fragment_jamais_en_parametre(self):
        """La page ne lit le jeton qu'après # : les deux outils ne fabriquent que …/pages/mes-paroles#c=…"""
        self.secret()
        self.assertEqual(self.lancer("lien", self.d).returncode, 0)
        lien = self.brief_lu()["espace_paroles"]["lien"]
        self.assertRegex(lien, r"^https://tadasong\.com/pages/mes-paroles#c=[A-Za-z0-9_-]+\.[A-Za-z0-9_-]{43}$")
        self.assertNotIn("?", lien)
        r = subprocess.run([sys.executable, str(OUTIL), "lien", str(self.d)], env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout.strip(), r"^https://tadasong\.com/pages/mes-paroles#c=[A-Za-z0-9_-]+\.[A-Za-z0-9_-]{43}$")
        # un modèle de lien en ?c= est refusé (rien n'est fabriqué)
        conf = json.loads(self.config.read_text(encoding="utf-8"))
        conf["espace_paroles_lien"] = "https://tadasong.com/pages/mes-paroles?c={jeton}"
        self.config.write_text(json.dumps(conf, ensure_ascii=False), encoding="utf-8")
        r = self.lancer("lien", self.d, "--nouveau")
        self.assertEqual(r.returncode, 1)
        self.assertIn("#c={jeton}", r.stderr)
        self.assertEqual(self.brief_lu()["espace_paroles"]["lien"], lien)
        # verifier-lien d'un ancien lien « ?c= » : jeton lisible, mais la page le refuse → code 1 et explication
        r = self.lancer("verifier-lien", lien.replace("#c=", "?c="))
        self.assertEqual(r.returncode, 1)
        self.assertIn("?c=", r.stdout)
        self.assertIn("la page la refuse", r.stdout)

    def test_sans_commande_gid_ou_identifiant_refuse(self):
        self.secret()
        for maj in ({"commande_gid": ""}, {"commande_id_quiz": "pas bon !"}):
            self.ecrire_brief(**maj)
            self.assertEqual(self.lancer("lien", self.d).returncode, 1, maj)

    @unittest.skipUnless(shutil.which("node") and (RACINE / "paroles-ia" / "src" / "jeton.js").exists(), "Node ou Worker absent")
    def test_le_vrai_worker_accepte_le_jeton(self):
        """paroles-ia/src/jeton.js (le code du Worker) vérifie le lien fabriqué ici."""
        s = self.secret()
        self.lancer("lien", self.d)
        j = self.brief_lu()["espace_paroles"]["lien"].split("#c=")[1]
        js = ("import { verifierJeton } from '" + (RACINE / "paroles-ia" / "src" / "jeton.js").as_uri() + "';\n"
              "const [s, j, t] = process.argv.slice(1);\n"
              "console.log(JSON.stringify(await verifierJeton(s, j, Number(t))));")
        t = str(int(datetime.fromisoformat(MAINTENANT).timestamp()))
        r = subprocess.run(["node", "--input-type=module", "-e", js, s, j, t], capture_output=True, text=True, timeout=30)
        rep = json.loads(r.stdout)
        self.assertTrue(rep["ok"], r.stdout + r.stderr)
        self.assertEqual((rep["commande"], rep["chanson"]), ("9100000001101", C))
        r = subprocess.run(["node", "--input-type=module", "-e", js, s + "x", j, t], capture_output=True, text=True, timeout=30)
        self.assertFalse(json.loads(r.stdout)["ok"])


class TestPublier(Base):
    def setUp(self):
        super().setUp()
        self.secret()

    def test_sans_apercu_donne_la_commande_a_lancer(self):
        r = self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu()))
        self.assertEqual(r.returncode, 1)
        self.assertIn("email_resend.py send", r.stderr)
        self.assertIn("--dry-run", r.stderr)

    def test_version_1_au_format_du_worker_et_minimale(self):
        self.apercu()
        r = self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu()))
        self.assertEqual(r.returncode, 0, r.stderr)
        v = self.variables()
        mf = v["EnregistrerParoles"]["metafields"]
        self.assertEqual([m["key"] for m in mf], ["paroles", "paroles_journal"])
        self.assertTrue(all(m["compareDigest"] is None for m in mf))       # 1re écriture : « ne doit pas exister »
        val = self.valeur()
        ch = val["chansons"][C]
        self.assertEqual(val["v"], 1)
        self.assertEqual((ch["statut"], ch["version_courante"], ch["retouches_max"], ch["retouches_ia"]), ("en_attente", 1, 3, 0))
        self.assertEqual(ch["versions"][0]["par"], "tadasong")
        self.assertEqual(ch["versions"][0]["le"], "2026-10-12T09:05:00+02:00")
        self.assertEqual(ch["versions"][0]["paroles"], self.paroles)
        self.assertEqual(ch["versions"][0]["prenom_chante"], "Té-o")
        self.assertEqual(ch["fin_fenetre"], "2026-10-12T21:15:00+02:00")
        self.assertEqual(ch["livraison_max"], "2026-10-14T08:20:11+02:00")
        self.assertFalse(ch["express"])
        self.assertIn("« Té-o »", ch["questions"][0])
        self.assertIn("regles", ch["brief_ia"])                           # règles calculées par controle_paroles.py
        b = json.dumps(ch["brief_ia"], ensure_ascii=False)
        for interdit in ("@", "Claire", "Fictive", "#1101", "gid://", "Bon anniversaire mon grand", "parents."):
            self.assertNotIn(interdit, b, interdit)
        self.assertTrue(mf[1]["value"].startswith("Historique de l’espace paroles. Les textes entre « »"))  # en-tête du Worker
        self.assertIn("Version 1 écrite par Tadasong, publiée sur la page avant l’email E2", mf[1]["value"])
        self.assertEqual(self.brief_lu()["espace_paroles"]["empreinte"],
                         er.empreinte_paroles(self.d, self.brief_lu()))         # vérifiée par l'envoi réel de l'email
        self.assertIsNone(v["RetirerEtiquettes"])
        self.assertEqual(self.brief_lu()["espace_paroles"]["version_publiee"], 1)

    def test_controle_obligatoire_au_code_0(self):
        self.apercu()
        (self.d / "paroles.txt").write_text(self.paroles.replace("Té-o", "Theo (le roi)"), encoding="utf-8")
        r = self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu()))
        self.assertEqual(r.returncode, 1)
        self.assertIn("code 0", r.stderr)

    def test_cadeau_anonyme_pas_de_nom_pour_l_ia(self):
        self.ecrire_brief(cadeau={"destinataire": "Théo", "email": "p@example.com", "signature": "Anonyme"})
        self.apercu()
        self.assertEqual(self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu())).returncode, 0)
        bi = self.valeur()["chansons"][C]["brief_ia"]
        self.assertTrue(bi["cadeau_anonyme"])
        self.assertEqual(bi["de_la_part_de"], "")

    def test_express_sans_fenetre_ni_retouche_ia(self):
        self.ecrire_brief(express=True, options=["Option express 24 h"])
        r = self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu()))
        self.assertEqual(r.returncode, 0, r.stderr)
        ch = self.valeur()["chansons"][C]
        self.assertEqual((ch["express"], ch["fin_fenetre"], ch["retouches_max"]), (True, None, 0))

    def test_e2b_version_suivante_a_la_main(self):
        self.apercu()
        self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu()))
        p = self.valeur()
        p["chansons"][C].update(statut="a_revoir", a_revoir_raison="limite",
                                demandes=[{"id": "x", "le": "2026-10-12T11:00:00+02:00", "texte": "Ajoute Pompon", "issue": "limite"}])
        f = self.ecrire_lu(lu(p, tags=["paroles-envoyees", "paroles-a-revoir", "alerte-paroles"], journal="ligne 1"))
        (self.d / "paroles.txt").write_text(self.paroles.replace("[Chorus]", "Et Pompon le chat ronronne tout contre toi\n\n[Chorus]", 1),
                                            encoding="utf-8")
        r = self.lancer("publier", self.d, "--lu", f)
        self.assertEqual(r.returncode, 1)
        self.assertIn("paroles-modifiees --version 2", r.stderr)
        self.apercu("paroles-modifiees", 2, "2026-10-12T23:00:00+02:00")
        r = self.lancer("publier", self.d, "--lu", f)
        self.assertEqual(r.returncode, 1)
        self.assertIn("--resume", r.stderr)
        r = self.lancer("publier", self.d, "--lu", f, "--resume", "Pompon ajouté au 1er couplet.")
        self.assertEqual(r.returncode, 0, r.stderr)
        v = self.variables()
        self.assertEqual([m["compareDigest"] for m in v["EnregistrerParoles"]["metafields"]], ["d1", "j1"])
        ch = self.valeur()["chansons"][C]
        self.assertEqual((ch["statut"], ch["version_courante"], ch["versions"][-1]["par"]), ("en_attente", 2, "humain"))
        self.assertEqual(ch["versions"][-1]["resume"], "Pompon ajouté au 1er couplet.")
        self.assertNotIn("a_revoir_raison", ch)
        self.assertEqual(len(ch["demandes"]), 1)                          # l'historique reste
        self.assertEqual(ch["fin_fenetre"], "2026-10-12T23:00:00+02:00")
        self.assertEqual(ch["livraison_max"], "2026-10-14T23:00:00+02:00")
        self.assertEqual(v["RetirerEtiquettes"]["retirer"], ["alerte-paroles", "paroles-a-revoir"])

    def test_validee_ou_lancee_pas_de_nouvelle_version(self):
        self.apercu()
        self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu()))
        p = self.valeur()
        (self.d / "paroles.txt").write_text(self.paroles + "\n", encoding="utf-8")
        self.assertEqual(self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu(p))).returncode, 3)   # rien de nouveau
        (self.d / "paroles.txt").write_text(self.paroles.replace("Té-o", "Té-o", 1).replace("dinos", "dinosaures", 1), encoding="utf-8")
        p["chansons"][C].update(statut="validees", valide_version=1)
        self.assertEqual(self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu(p))).returncode, 1)
        p["chansons"][C].update(statut="en_attente")
        self.assertEqual(self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu(p, tags=["en-production"]))).returncode, 1)

    def test_lu_d_une_autre_commande_refuse(self):
        self.apercu()
        r = self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu(gid="gid://shopify/Order/1", name="#999")))
        self.assertEqual(r.returncode, 1)
        self.assertIn("#999", r.stderr)


class TestRoutine(Base):
    """etat, recuperer, production : ce que la routine fait à chaque passage (statuts du Worker)."""

    def setUp(self):
        super().setUp()
        self.secret()
        self.apercu()
        self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu()))
        self.p = self.valeur()

    def avec(self, tags=(), **maj):
        self.p["chansons"][C].update(maj)
        return self.ecrire_lu(lu(self.p, tags=["paroles-envoyees", *tags]))

    def version_ia(self, texte, n=2, le="2026-10-12T10:00:00+02:00"):
        ch = self.p["chansons"][C]
        ch["versions"].append({"n": n, "par": "ia", "le": le, "titre": "Le roi des dinos", "prenom_chante": "Té-o",
                               "paroles": texte, "remplacements": {"Té-o": "Théo"}, "resume": "Plage ajoutée"})
        ch["version_courante"] = n
        ch["retouches_ia"] = n - 1
        ch.setdefault("demandes", []).append({"id": "d", "le": le, "texte": "Ajoute la plage", "issue": "version", "version": n})

    def etat(self, f, quand=None):
        r = self.lancer("etat", "--lu", f, "--json", env={"TADASONG_MAINTENANT": quand} if quand else None)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)[0]

    def test_etat_classe_les_chansons(self):
        self.assertEqual(self.etat(self.avec(statut="validees", valide_version=1))["a_faire"], "production")
        self.assertIsNone(self.etat(self.avec(statut="en_attente"))["a_faire"])
        self.assertEqual(self.etat(self.avec(statut="en_attente"), "2026-10-13T09:00:00+02:00")["a_faire"], "production_tacite")
        f = self.avec(statut="a_revoir", a_revoir_raison="limite",
                      demandes=[{"id": "x", "le": "2026-10-12T11:00:00+02:00", "texte": "Ajoute Pompon le chat", "issue": "limite"}])
        r = self.lancer("etat", "--lu", f)
        self.assertIn("À REPRENDRE À LA MAIN", r.stdout)
        self.assertIn("Ajoute Pompon le chat", r.stdout)
        self.assertIn("3 retouches IA", r.stdout)
        # verrou de l'IA expiré = en attente ; statut inconnu = à revoir (comme le Worker)
        self.assertEqual(self.etat(self.avec(statut="modif_en_cours", verrou={"id": "x", "jusqu_a": "2026-10-12T09:00:00+02:00"}))["statut"], "en_attente")
        self.assertEqual(self.etat(self.avec(statut="bizarre"))["statut"], "a_revoir")
        # commande déjà en production (étiquette) : rien à faire
        self.assertIsNone(self.etat(self.avec(tags=["en-production"], statut="en_attente"), "2026-10-13T09:00:00+02:00")["a_faire"])

    def test_nouvelle_version_ia_repousse_la_fenetre(self):
        self.version_ia(self.paroles + "\n", le="2026-10-12T20:00:00+02:00")
        f = self.avec(statut="en_attente")
        i = self.etat(f, "2026-10-12T21:30:00+02:00")                      # fenêtre de l'email finie à 21 h 15…
        self.assertEqual((i["a_faire"], i["fin_fenetre"]), (None, "2026-10-13T08:00:00+02:00"))   # …mais v2 à 20 h → 8 h

    @unittest.skipUnless(shutil.which("node") and (RACINE / "paroles-ia" / "src" / "etat.js").exists(), "Node ou Worker absent")
    def test_le_worker_montre_a_la_page_la_meme_heure_limite_que_la_routine(self):
        """paroles-ia/src/etat.js (vueClient → fin_effective, livraison_effective) suit fin_effective() d'ici."""
        js = ("import { vueClient } from '" + (RACINE / "paroles-ia" / "src" / "etat.js").as_uri() + "';\n"
              "const ch = JSON.parse(process.argv[1]);\n"
              "const e = vueClient({ name: '#1101', tags: ['paroles-envoyees'], annulee: false, fermee: false }, ch, 'x');\n"
              "console.log(JSON.stringify({ fin: e.fin_effective, livraison: e.livraison_effective, email: e.fin_fenetre }));")
        cas = [("2026-10-12T20:00:07+02:00", "client"), ("2026-10-12T09:05:00+02:00", "ia"), ("2026-10-12T19:31:00+02:00", "ia"),
               (None, None)]
        for le, par in cas:
            with self.subTest(le=le, par=par):
                self.p = self.valeur()
                if le:
                    self.version_ia(self.paroles + "\n", le=le)
                    self.p["chansons"][C]["versions"][-1]["par"] = par
                ch = self.p["chansons"][C]
                i = self.etat(self.avec(statut="en_attente"), "2026-10-12T09:30:00+02:00")
                r = subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(ch)], capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 0, r.stderr)
                w = json.loads(r.stdout)
                self.assertEqual(datetime.fromisoformat(w["fin"]), datetime.fromisoformat(i["fin_fenetre"]))
                self.assertEqual(w["email"], ch["fin_fenetre"])
                attendu = datetime.fromisoformat(ch["livraison_max"])
                fin = datetime.fromisoformat(i["fin_fenetre"])
                if fin > datetime.fromisoformat(ch["fin_fenetre"]):
                    attendu = max(attendu, fin + timedelta(hours=48))
                self.assertEqual(datetime.fromisoformat(w["livraison"]), attendu)

    def test_recuperer_la_version_validee_de_l_ia(self):
        nouveau = self.paroles.replace("[Bridge]", "[Bridge]\nSur la plage il construit des châteaux", 1)
        self.version_ia(nouveau)
        self.p["chansons"][C]["derogations"] = [{"code": "x", "forme": "Papi", "texte": "« Papi » au lieu de « Papy »"}]
        f = self.avec(statut="validees", valide_version=2, valide_le="2026-10-12T10:05:00+02:00")
        r = self.lancer("recuperer", self.d, "--lu", f)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.d / "paroles.txt").read_text(encoding="utf-8"), nouveau)
        b = self.brief_lu()
        self.assertEqual((b["validation"], b["espace_paroles"]["version_retenue"], b["prenom_suno"]), ("client", 2, "Té-o"))
        self.assertEqual(b["demandes_client"][0]["resume"], "Ajoute la plage")
        self.assertIn("proprietes.json", r.stdout)                         # écart au questionnaire signalé
        self.assertTrue((self.d / "espace_paroles" / "versions" / "v2-ia.txt").exists())
        self.assertTrue(list((self.d / "espace_paroles").glob("paroles-avant-recuperation-*.txt")))

    def test_recuperer_refuse_avant_la_fin_de_fenetre_et_a_revoir(self):
        self.assertEqual(self.lancer("recuperer", self.d, "--lu", self.avec(statut="en_attente")).returncode, 1)
        self.assertEqual(self.lancer("recuperer", self.d, "--lu", self.avec(statut="a_revoir")).returncode, 1)
        self.assertEqual(self.lancer("recuperer", self.d, "--lu", self.avec(statut="a_revoir"), "--version", "1").returncode, 0)

    def test_production_tacite_seulement_apres_la_fenetre(self):
        f = self.avec(statut="en_attente")
        self.assertEqual(self.lancer("production", self.d, "--lu", f, "--validation", "tacite").returncode, 1)
        r = self.lancer("production", self.d, "--lu", f, "--validation", "tacite", env={"TADASONG_MAINTENANT": "2026-10-13T09:00:00+02:00"})
        self.assertEqual(r.returncode, 0, r.stderr)
        ch = self.valeur()["chansons"][C]
        self.assertEqual((ch["statut"], ch["validation"], ch["valide_version"]), ("validees", "tacite", 1))   # statuts du Worker
        self.assertTrue(ch["production_le"])
        self.assertIn("création tacite", self.variables()["EnregistrerParoles"]["metafields"][1]["value"])

    def test_production_client_retire_les_etiquettes(self):
        f = self.avec(tags=["paroles-validees", "alerte-paroles"], statut="validees", valide_version=1,
                      valide_le="2026-10-12T10:05:00+02:00")
        r = self.lancer("production", self.d, "--lu", f, "--validation", "client")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.variables()["RetirerEtiquettes"]["retirer"], ["alerte-paroles", "paroles-validees"])
        self.assertEqual(self.valeur()["chansons"][C]["valide_le"], "2026-10-12T10:05:00+02:00")    # heure du clic gardée
        self.assertEqual(self.lancer("production", self.d, "--lu", f, "--validation", "tacite").returncode, 1)

    def test_production_refuse_des_paroles_differentes_sans_correction(self):
        f = self.avec(statut="validees", valide_version=1, valide_le="2026-10-12T10:05:00+02:00")
        (self.d / "paroles.txt").write_text(self.paroles.replace("dinos", "dinosaures", 1), encoding="utf-8")
        r = self.lancer("production", self.d, "--lu", f, "--validation", "client")
        self.assertEqual(r.returncode, 1)
        self.assertIn("recuperer", r.stderr)
        r = self.lancer("production", self.d, "--lu", f, "--validation", "client", "--correction", "« dinosaures » (rime)")
        self.assertEqual(r.returncode, 0, r.stderr)
        ch = self.valeur()["chansons"][C]
        self.assertEqual((ch["versions"][-1]["par"], ch["versions"][-1]["correction"], ch["version_courante"], ch["valide_version"]),
                         ("humain", True, 2, 2))

    def test_a_revoir_jamais_produite_sans_decision(self):
        f = self.avec(tags=["paroles-a-revoir"], statut="a_revoir", a_revoir_raison="hors_sujet")
        self.assertEqual(self.lancer("production", self.d, "--lu", f, "--validation", "tacite").returncode, 1)
        r = self.lancer("production", self.d, "--lu", f, "--validation", "email", "--forcer")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.variables()["RetirerEtiquettes"]["retirer"], ["paroles-a-revoir"])
        self.assertNotIn("a_revoir_raison", self.valeur()["chansons"][C])


class TestCorrectionsVerification(Base):
    """Défauts trouvés par la vérification du 01/10/2026 (soir) : chaque test reproduit le cas, puis la correction."""

    def setUp(self):
        super().setUp()
        self.secret()
        self.apercu()

    def publier(self, *extra, lu_=None, code=0):
        r = self.lancer("publier", self.d, "--lu", lu_ or self.ecrire_lu(lu()), *extra)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r

    def ajouter_ia(self, p, texte, le="2026-10-12T14:00:00+02:00", par="ia", source=None):
        ch = p["chansons"][C]
        n = max(v["n"] for v in ch["versions"]) + 1
        v = {"n": n, "par": par, "le": le, "titre": ch["versions"][0]["titre"], "prenom_chante": "Té-o", "paroles": texte,
             "remplacements": {"Té-o": "Théo"}}
        if par == "ia":
            v["resume"] = "Casquette rouge ajoutée"
            ch["retouches_ia"] = ch.get("retouches_ia", 0) + 1
            ch.setdefault("demandes", []).append({"id": f"d{n}", "le": le, "texte": "Sa casquette est rouge", "issue": "version",
                                                  "version": n})
        else:
            v["source"] = source
        ch["versions"].append(v)
        ch["version_courante"] = n
        return n

    # ---------------------------------------------------------------- H1 : espace coupé
    def test_h1_espace_coupe_lien_et_publier_code_3_sans_variables(self):
        conf = json.loads(self.config.read_text(encoding="utf-8"))
        conf["espace_paroles"] = False
        self.config.write_text(json.dumps(conf, ensure_ascii=False), encoding="utf-8")
        r = self.lancer("lien", self.d)
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertIn("DÉSACTIVÉ", r.stderr)
        self.publier(code=3)
        self.assertFalse((self.d / "espace_paroles" / "variables.json").exists())
        f = self.ecrire_lu(lu())
        for args in (("production", self.d, "--lu", f, "--validation", "tacite"), ("recuperer", self.d, "--lu", f)):
            r = self.lancer(*args, env={"TADASONG_MAINTENANT": "2026-10-13T09:00:00+02:00"})
            self.assertEqual(r.returncode, 3, r.stderr)                 # pas « publier d’abord » : rien à écrire
            self.assertIn("pas dans l’espace paroles", r.stderr)
        r = self.lancer("etat", "--lu", f)
        self.assertEqual(r.returncode, 3)
        self.assertIn("DÉSACTIVÉ", r.stdout)

    # ---------------------------------------------------------------- M1 : --lu d'avant la publication
    def test_m1_express_production_avec_un_lu_perime_dit_de_relire(self):
        self.ecrire_brief(express=True, options=["Option express 24 h"])
        f = self.ecrire_lu(lu())
        self.publier(lu_=f)
        r = self.lancer("production", self.d, "--lu", f, "--validation", "express")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Relisez la commande", r.stderr)
        self.assertNotIn("publier d’abord", r.stderr)
        r = self.lancer("production", self.d, "--lu", self.ecrire_lu(lu(self.valeur(), digest="d2")), "--validation", "express")
        self.assertEqual(r.returncode, 0, r.stderr)

    # ---------------------------------------------------------------- H2 : demande par email après une retouche IA
    def test_h2_demande_par_email_apres_une_version_ia_ne_l_efface_pas(self):
        self.publier()
        p = self.valeur()
        v2 = self.paroles.replace("[Bridge]", "[Bridge]\nAvec sa casquette rouge il part à l’aventure", 1)
        self.ajouter_ia(p, v2)
        f = self.ecrire_lu(lu(p, digest="d2", journal="x"))
        # Claude corrige la v1 (paroles.txt) d'après l'email : la casquette rouge serait perdue
        (self.d / "paroles.txt").write_text(self.paroles.replace("dinos", "dinosaures", 1), encoding="utf-8")
        self.apercu("paroles-modifiees", 3, "2026-10-13T07:30:00+02:00")
        r = self.lancer("publier", self.d, "--lu", f, "--resume", "« dinosaures »")
        self.assertEqual(r.returncode, 1)
        self.assertIn("PLUS RÉCENTE", r.stderr)
        self.assertIn("--courante", r.stderr)
        self.assertEqual(self.valeur()["chansons"][C]["version_courante"], 1)   # rien de nouveau n'a été écrit
        # la bonne façon : repartir de la version courante (v2), refaire la correction
        r = self.lancer("recuperer", self.d, "--lu", f, "--courante")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.d / "paroles.txt").read_text(encoding="utf-8").strip(), v2.strip())
        (self.d / "paroles.txt").write_text(v2.replace("dinos", "dinosaures", 1), encoding="utf-8")
        r = self.lancer("publier", self.d, "--lu", f, "--resume", "« dinosaures »")
        self.assertEqual(r.returncode, 0, r.stderr)
        ch = self.valeur()["chansons"][C]
        self.assertEqual((ch["version_courante"], ch["versions"][-1]["par"]), (3, "humain"))
        self.assertIn("casquette rouge", ch["versions"][-1]["paroles"])
        self.assertIn("dinosaures", ch["versions"][-1]["paroles"])

    def test_h2_ecraser_et_retour_du_client_a_la_meme_version(self):
        self.publier()
        p = self.valeur()
        self.ajouter_ia(p, self.paroles.replace("[Bridge]", "[Bridge]\nAvec sa casquette rouge", 1))
        self.ajouter_ia(p, self.paroles, le="2026-10-12T14:05:00+02:00", par="client", source=1)   # « revenir » à la v1
        f = self.ecrire_lu(lu(p, digest="d2"))
        (self.d / "paroles.txt").write_text(self.paroles.replace("dinos", "dinosaures", 1), encoding="utf-8")
        self.apercu("paroles-modifiees", 4, "2026-10-13T07:30:00+02:00")
        r = self.lancer("publier", self.d, "--lu", f, "--resume", "« dinosaures »")
        self.assertEqual(r.returncode, 0, r.stderr)                      # v3 = copie de la v1 : rien n'est perdu
        p["chansons"][C]["versions"].pop()
        p["chansons"][C]["version_courante"] = 2
        f = self.ecrire_lu(lu(p, digest="d3"))
        self.ecrire_brief(espace_paroles=dict(self.brief_lu().get("espace_paroles") or {}, base={"n": 1, "vu": 1}))
        self.apercu("paroles-modifiees", 3, "2026-10-13T07:30:00+02:00")
        self.assertEqual(self.lancer("publier", self.d, "--lu", f, "--resume", "x").returncode, 1)
        self.assertEqual(self.lancer("publier", self.d, "--lu", f, "--resume", "x", "--ecraser").returncode, 0)

    # ---------------------------------------------------------------- M2 : correction après le lancement
    def test_m2_correction_apres_le_lancement(self):
        self.ecrire_brief(express=True, options=["Option express 24 h"])
        self.publier()
        p = self.valeur()
        f = self.ecrire_lu(lu(p, digest="d2"))
        self.assertEqual(self.lancer("production", self.d, "--lu", f, "--validation", "express").returncode, 0)
        p = self.valeur()
        lance_le = p["chansons"][C]["production_le"]
        f = self.ecrire_lu(lu(p, digest="d3", tags=["en-production", "express"]))
        (self.d / "paroles.txt").write_text(self.paroles.replace("dinos", "dinosaures", 1), encoding="utf-8")
        r = self.lancer("publier", self.d, "--lu", f, "--resume", "x")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--correction", r.stderr)                          # plus d'impasse : la commande à lancer
        r = self.lancer("production", self.d, "--lu", f, "--validation", "express", "--correction", "« dinosaures » (réponse du client)")
        self.assertEqual(r.returncode, 0, r.stderr)
        ch = self.valeur()["chansons"][C]
        self.assertEqual((ch["version_courante"], ch["valide_version"], ch["versions"][-1]["par"]), (2, 2, "humain"))
        self.assertEqual(ch["production_le"], lance_le)                  # la création reste lancée
        self.assertIn("correction après le lancement", self.variables()["EnregistrerParoles"]["metafields"][1]["value"])
        # relancé sans changement : rien à faire, et l'ancien variables.json est mis de côté
        r = self.lancer("production", self.d, "--lu", self.ecrire_lu(lu(self.valeur(), digest="d4", tags=["en-production"])),
                        "--validation", "express")
        self.assertEqual(r.returncode, 3)
        self.assertFalse((self.d / "espace_paroles" / "variables.json").exists())
        self.assertTrue((self.d / "espace_paroles" / "variables.precedent.json").exists())

    # ---------------------------------------------------------------- M3 : validée sur la page, puis email
    def test_m3_changement_par_email_apres_validation_sur_la_page(self):
        self.publier()
        p = self.valeur()
        p["chansons"][C].update(statut="validees", valide_version=1, valide_le="2026-10-12T14:00:00+02:00", validation="client")
        f = self.ecrire_lu(lu(p, digest="d2", tags=["paroles-envoyees", "paroles-validees", "alerte-paroles"]))
        (self.d / "paroles.txt").write_text(self.paroles.replace("dinos", "dinosaures", 1), encoding="utf-8")
        self.apercu("paroles-modifiees", 2, "2026-10-13T07:30:00+02:00")
        r = self.lancer("publier", self.d, "--lu", f, "--resume", "« dinosaures »")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--annuler-validation", r.stderr)
        r = self.lancer("publier", self.d, "--lu", f, "--resume", "« dinosaures »", "--annuler-validation")
        self.assertEqual(r.returncode, 0, r.stderr)
        ch = self.valeur()["chansons"][C]
        self.assertEqual((ch["statut"], ch["valide_version"], ch["valide_le"], ch["version_courante"]), ("en_attente", None, None, 2))
        self.assertNotIn("validation", ch)
        v = self.variables()
        self.assertIn("Validation de la version 1 annulée", v["EnregistrerParoles"]["metafields"][1]["value"])
        self.assertEqual(v["RetirerEtiquettes"]["retirer"], ["alerte-paroles", "paroles-validees"])

    # ---------------------------------------------------------------- BAS 1 : « OK » par email, version IA plus récente
    def test_bas1_ok_par_email_avec_une_version_ia_plus_recente(self):
        self.publier()
        p = self.valeur()
        self.ajouter_ia(p, self.paroles.replace("[Bridge]", "[Bridge]\nAvec sa casquette bleue", 1))
        f = self.ecrire_lu(lu(p, digest="d2"))
        r = self.lancer("production", self.d, "--lu", f, "--validation", "email")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--courante", r.stderr)
        r = self.lancer("recuperer", self.d, "--lu", f)
        self.assertEqual(r.returncode, 1)
        self.assertIn("--courante", r.stderr)
        self.assertIn("PLUS RÉCENTE que l’email", r.stderr)
        self.assertEqual(self.lancer("recuperer", self.d, "--lu", f, "--courante").returncode, 0)
        r = self.lancer("production", self.d, "--lu", f, "--validation", "email")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.valeur()["chansons"][C]["valide_version"], 2)

    # ---------------------------------------------------------------- BAS 2 : --rouvrir --fin
    def test_bas2_rouvrir_fin_format_et_report(self):
        self.publier()
        p = self.valeur()
        p["chansons"][C].update(statut="a_revoir", a_revoir_raison="hors_sujet")
        f = self.ecrire_lu(lu(p, digest="d2", tags=["paroles-envoyees", "paroles-a-revoir"]))
        r = self.lancer("publier", self.d, "--lu", f, "--rouvrir", "--fin", "mercredi 14 octobre 2026 à 21 h 15")
        self.assertEqual(r.returncode, 1)
        self.assertIn("2026-10-14 21:15", r.stderr)                      # le format attendu est donné
        r = self.lancer("publier", self.d, "--lu", f, "--rouvrir", "--fin", "2026-10-12 23:00")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Pas d’email", r.stdout)
        mf = {m["key"]: m for m in self.variables()["EnregistrerParoles"]["metafields"]}
        self.assertEqual(mf["fin_fenetre"]["value"], "lundi 12 octobre 2026 à 23 h (heure de Paris)")
        self.assertNotIn("compareDigest", mf["fin_fenetre"])
        self.assertEqual(self.brief_lu()["fin_fenetre"], "2026-10-12T23:00:00+02:00")
        self.assertEqual(json.loads(mf["paroles"]["value"])["chansons"][C]["fin_fenetre"], "2026-10-12T23:00:00+02:00")

    # ---------------------------------------------------------------- BAS 3 : réglage des retouches IA
    def test_bas3_reglage_retouches_ia_lu(self):
        conf = json.loads(self.config.read_text(encoding="utf-8"))
        conf["espace_paroles_retouches_ia"] = 0
        self.config.write_text(json.dumps(conf, ensure_ascii=False), encoding="utf-8")
        self.publier()
        self.assertEqual(self.valeur()["chansons"][C]["retouches_max"], 0)
        conf["espace_paroles_retouches_ia"] = 5
        self.config.write_text(json.dumps(conf, ensure_ascii=False), encoding="utf-8")
        shutil.rmtree(self.d / "espace_paroles")
        self.publier(code=1)

    # ---------------------------------------------------------------- BAS 5 : journal
    def test_bas5_journal_entete_du_worker_et_sans_doubles_parentheses(self):
        js = (RACINE / "paroles-ia" / "src" / "etat.js").read_text(encoding="utf-8")
        import re
        m = re.search(r'export const JOURNAL_ENTETE = "([^"]+)";', js)
        if m:
            self.assertEqual(m.group(1), lp_entete())                    # mot pour mot l'en-tête du Worker
        self.publier()
        p = self.valeur()
        journal_worker = lp_entete() + "\n12/10 10:00 · 1101 (Théo) · Version 2 écrite par l’IA."
        f = self.ecrire_lu(lu(p, digest="d2", journal=journal_worker))
        r = self.lancer("production", self.d, "--lu", f, "--validation", "tacite", env={"TADASONG_MAINTENANT": "2026-10-13T09:00:00+02:00"})
        self.assertEqual(r.returncode, 0, r.stderr)
        j = self.variables()["EnregistrerParoles"]["metafields"][1]["value"]
        self.assertEqual(j.count("Historique de l’espace paroles"), 1)
        self.assertTrue(j.startswith(lp_entete() + "\n12/10 10:00"))
        self.assertIn("(création tacite : pas de réponse dans les 12 h)", j)
        self.assertNotRegex(j, r"\([^()]*\(")

    # ---------------------------------------------------------------- BAS 8 : révocation d'un lien
    def test_bas8_revoquer_un_lien(self):
        self.publier()
        ancien = self.brief_lu()["espace_paroles"]["lien"]
        f = self.ecrire_lu(lu(self.valeur(), digest="d2"))
        self.assertEqual(self.lancer("lien", self.d, "--revoquer").returncode, 1)          # --lu obligatoire
        r = self.lancer("lien", self.d, "--revoquer", "--lu", f, env={"TADASONG_MAINTENANT": "2026-10-12T11:00:00+02:00"})
        self.assertEqual(r.returncode, 0, r.stderr)
        nouveau = self.brief_lu()["espace_paroles"]["lien"]
        self.assertNotEqual(nouveau, ancien)
        e_nouveau = json.loads(base64.urlsafe_b64decode(nouveau.split("#c=")[1].split(".")[0] + "=="))["e"]
        e_ancien = json.loads(base64.urlsafe_b64decode(ancien.split("#c=")[1].split(".")[0] + "=="))["e"]
        v = self.variables()
        ch = json.loads(v["EnregistrerParoles"]["metafields"][0]["value"])["chansons"][C]
        self.assertEqual(ch["lien_min_e"], e_nouveau)
        self.assertLess(e_ancien, ch["lien_min_e"])                      # le Worker refuse e < lien_min_e
        self.assertIsNone(v["RetirerEtiquettes"])
        self.assertIn("les liens envoyés avant ne marchent plus", v["EnregistrerParoles"]["metafields"][1]["value"])

    # ---------------------------------------------------------------- v1 corrigée avant l'envoi de l'E2
    def test_v1_corrigee_avant_l_envoi_de_l_e2_remplacee_sur_place(self):
        self.publier()
        p = self.valeur()
        (self.d / "paroles.txt").write_text(self.paroles.replace("dinos", "dinosaures", 1), encoding="utf-8")
        r = self.publier(lu_=self.ecrire_lu(lu(p, digest="d2", journal="x")))   # pas de --resume : c'est toujours la v1
        ch = self.valeur()["chansons"][C]
        self.assertEqual((len(ch["versions"]), ch["version_courante"], ch["versions"][0]["par"]), (1, 1, "tadasong"))
        self.assertIn("dinosaures", ch["versions"][0]["paroles"])
        self.assertIn("corrigée avant l’envoi", self.variables()["EnregistrerParoles"]["metafields"][1]["value"])
        # une fois l'E2 parti, une correction est une nouvelle version (E2b)
        self.ecrire_brief(paroles_envoyees_le="2026-10-12T09:10:00+02:00",
                          espace_paroles=self.brief_lu()["espace_paroles"])
        (self.d / "paroles.txt").write_text(self.paroles.replace("dinos", "dinosaures géants", 1), encoding="utf-8")
        r = self.lancer("publier", self.d, "--lu", self.ecrire_lu(lu(self.valeur(), digest="d3")))
        self.assertEqual(r.returncode, 1)
        self.assertIn("paroles-modifiees --version 2", r.stderr)

    # ---------------------------------------------------------------- BAS 9 : verifier-lien d'un lien falsifié
    def test_bas9_lien_falsifie_contenu_pas_affiche(self):
        self.lancer("lien", self.d)
        j = self.brief_lu()["espace_paroles"]["lien"].split("#c=")[1]
        r = self.lancer("verifier-lien", j[:-3] + ("AAA" if not j.endswith("AAA") else "BBB"))
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("gid://shopify/Order/", r.stdout)
        self.assertNotIn(C, r.stdout)


def lp_entete():
    sys.path.insert(0, str(PIPELINE))
    import lien_paroles
    return lien_paroles.JOURNAL_ENTETE


if __name__ == "__main__":
    unittest.main()
