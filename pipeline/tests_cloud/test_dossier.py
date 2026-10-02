"""dossier_shopify.py : ouvrir / ranger le dossier d'une chanson (boutique/ROUTINE-CLOUD.md §2.4, §2.7, §2.9).
Lancer :  python3 -m unittest discover -s pipeline/tests_cloud -v
"""
import hashlib
import json
import os
import secrets
import shutil
import unittest

from outils import BaseCloud, CHANSON, EMAIL, NUMERO, PRENOM, CLE_PONT  # noqa: F401

import dossier_shopify as ds

LISTE_BLANCHE = set(ds.FICHIERS)


def octets_de(dossier):
    return {r: (dossier / r).read_bytes() for r in ds.FICHIERS if (dossier / r).is_file()}


class TestAllerRetour(BaseCloud):
    def remplir(self, d):
        (d / "suivi.json").write_text(json.dumps({"v": 1, "a_faire": "suno", "texte": None, "mp3": None, "credits": [],
                                                  "credits_total": 0, "accord": None, "mac": None, "erreurs": []}),
                                      encoding="utf-8")
        (d / "emails").mkdir()
        (d / "emails" / "journal.json").write_text('{"emails": []}\n', encoding="utf-8")
        (d / "clip").mkdir()
        mots = [{"w": f"mot{i}", "s": i * 0.31, "e": i * 0.31 + 0.2} for i in range(900)]
        (d / "clip" / "transcript.json").write_text(json.dumps(mots), encoding="utf-8")       # > 8 Ko : compressé
        (d / "clip" / "lyrics.txt").write_text("Té-o, Té-o, le roi des dinos\nÉmoji ✨ et accents àéîõü\n", encoding="utf-8")
        (d / "controle_paroles.json").write_bytes(b'{"code": 0}')                              # sans retour à la ligne

    def test_aller_retour_ouvrir_ranger_sans_perte(self):
        self.lire_ouvrir()                                      # 1er passage : nouvelle chanson, dossier vide créé
        d = self.preparer()
        self.remplir(d)
        avant = octets_de(d)
        self.assertGreaterEqual(len(avant), 7)
        r = self.ds("ranger", d, attendu=0)
        self.assertIn("tadasong.dossier", r.stdout)
        v = self.valeur_dossier()
        self.assertEqual((v["v"], v["dossier"], v["chanson"], v["commande"], v["ecrit_par"]), (1, NUMERO, CHANSON, f"#{NUMERO}", "mac"))
        self.assertIn("z", v["fichiers"]["clip/transcript.json"])                       # > 8 192 octets → gzip + base64
        self.assertNotIn("t", v["fichiers"]["clip/transcript.json"])
        self.assertEqual(v["fichiers"]["paroles.txt"]["t"], avant["paroles.txt"].decode("utf-8"))
        for rel, e in v["fichiers"].items():
            self.assertEqual(e["h"], hashlib.sha256(avant[rel]).hexdigest()[:16], rel)
        # passage suivant dans le cloud : clone VIDE (aucun dossier local)
        shutil.rmtree(self.commandes)
        self.commandes.mkdir()
        self.lire_ouvrir(env={"TADASONG_CLOUD": "1", "TADASONG_SESSION": "passage-B"})
        self.assertEqual(octets_de(self.dossier()), avant)                               # octet pour octet
        self.ds("ranger", self.dossier(), attendu=3)                                     # rien n’a changé → code 3
        self.assertEqual(len(self.pont.ecritures()), 1)

    def test_ranger_en_cloud_note_la_session(self):
        self.lire_ouvrir()
        self.preparer()
        self.ds("ranger", self.dossier(), attendu=0,
                env={"TADASONG_CLOUD": "1", "TADASONG_SESSION_URL": "https://claude.ai/code/session_FICTIVE"})
        v = self.valeur_dossier()
        self.assertEqual((v["ecrit_par"], v["session"]), ("cloud", "https://claude.ai/code/session_FICTIVE"))

    def test_deux_chansons_dossier_2(self):
        self.pont.commandes[self.gid]["lignes"].append(json.loads(json.dumps(self.pont.commandes[self.gid]["lignes"][0])))
        self.pont.commandes[self.gid]["lignes"][1]["customAttributes"][0]["value"] = "TS-MG8K2L1Q-E5F6G7H8"
        self.lire_ouvrir()
        self.assertTrue(self.dossier(f"{NUMERO}-2").is_dir())
        self.preparer(f"{NUMERO}-2", chanson="TS-MG8K2L1Q-E5F6G7H8")
        self.ds("ranger", self.dossier(f"{NUMERO}-2"), attendu=0)
        self.assertEqual(self.valeur_dossier("dossier_2")["dossier"], f"{NUMERO}-2")
        self.assertIsNone(self.valeur_dossier("dossier"))


class TestTaille(BaseCloud):
    def test_gros_fichiers_compresses_et_juste_sous_la_limite(self):
        self.lire_ouvrir()
        d = self.preparer()
        (d / "clip").mkdir()
        (d / "clip" / "transcript.json").write_text(json.dumps({"x": secrets.token_hex(75_000)}), encoding="utf-8")
        (d / "higgsfield.json").write_text(json.dumps({"jobs": ["a" * 60] * 300}), encoding="utf-8")
        self.ds("ranger", d, attendu=0)
        brut = self.pont.ecritures()[-1]["json"]["metafields"][0]["value"]
        self.assertLessEqual(len(brut.encode("utf-8")), ds.TAILLE_DOSSIER)
        self.assertGreater(len(brut.encode("utf-8")), 90_000)
        self.assertTrue(all("z" in e for r, e in self.valeur_dossier()["fichiers"].items() if r != "paroles.txt" and
                            r != "style.txt" and r != "brief.json"))

    def test_trop_grand_refuse_code_4_rien_ecrit(self):
        self.lire_ouvrir()
        d = self.preparer()
        (d / "clip").mkdir()
        (d / "clip" / "transcript.json").write_text(json.dumps({"x": secrets.token_hex(150_000)}), encoding="utf-8")
        r = self.ds("ranger", d, attendu=4)
        self.assertIn("clip/transcript.json", r.stderr)                    # la liste des plus gros fichiers
        self.assertEqual(self.pont.ecritures(), [])
        self.assertIsNone(self.valeur_dossier())
        self.assertFalse((d / ".dossier_shopify.json").exists())


class TestDonneesIncorrectes(BaseCloud):
    def ranger_une_fois(self):
        self.lire_ouvrir()
        self.preparer()
        self.ds("ranger", self.dossier(), attendu=0)
        shutil.rmtree(self.commandes)
        self.commandes.mkdir()

    def test_empreinte_fausse_code_1_rien_ecrit(self):
        self.ranger_une_fois()
        v = self.valeur_dossier()
        v["fichiers"]["paroles.txt"]["t"] += "vers ajouté en douce\n"                  # contenu changé, empreinte gardée
        self.pont.ecrire_direct(self.gid, "dossier", v)
        r = self.lire_ouvrir(attendu=1)
        self.assertIn("empreinte FAUSSE", r.stderr)
        self.assertFalse(self.dossier().exists())                                      # rien n’est écrit pour la commande

    def test_version_inconnue_code_1(self):
        self.ranger_une_fois()
        v = self.valeur_dossier()
        v["v"] = 2
        self.pont.ecrire_direct(self.gid, "dossier", v)
        r = self.lire_ouvrir(attendu=1)
        self.assertIn("version 2 inconnue", r.stderr)
        self.assertFalse(self.dossier().exists())

    def test_fichier_hors_liste_blanche_refuse(self):
        self.ranger_une_fois()
        v = self.valeur_dossier()
        v["fichiers"]["../../.ssh/config"] = {"h": hashlib.sha256(b"x").hexdigest()[:16], "t": "x"}
        self.pont.ecrire_direct(self.gid, "dossier", v)
        r = self.lire_ouvrir(attendu=1)
        self.assertIn("liste blanche", r.stderr)
        self.assertFalse((self.tmp / ".ssh").exists())


class TestConflits(BaseCloud):
    def setUp(self):
        super().setUp()
        self.lire_ouvrir()
        self.d = self.preparer()
        self.ds("ranger", self.d, attendu=0)

    def shopify_change(self, texte):
        """Un autre passage (ou le Mac) range une autre version de paroles.txt dans Shopify."""
        v = self.valeur_dossier()
        b = texte.encode("utf-8")
        v["fichiers"]["paroles.txt"] = {"h": hashlib.sha256(b).hexdigest()[:16], "t": texte}
        self.pont.ecrire_direct(self.gid, "dossier", v)

    def test_stale_compare_digest_code_5_rien_ecrase(self):
        self.shopify_change("[Verse 1]\nVersion rangée par un autre passage\n")
        avant = self.pont.commandes[self.gid]["mf"]["dossier"]["value"]
        (self.d / "style.txt").write_text("pop, modifié ici\n", encoding="utf-8")
        r = self.ds("ranger", self.d, attendu=5)
        self.assertIn("STALE_OBJECT", r.stderr)
        self.assertEqual(self.pont.commandes[self.gid]["mf"]["dossier"]["value"], avant)    # rien n’est écrasé
        self.assertIn("ranger\tcode=5", self.journal_passage())

    def test_local_inchange_shopify_change_on_prend_shopify(self):
        self.shopify_change("Nouvelle version Shopify\n")
        self.lire_ouvrir()
        self.assertEqual((self.d / "paroles.txt").read_text(encoding="utf-8"), "Nouvelle version Shopify\n")

    def test_local_modifie_shopify_inchange_on_garde_et_signale(self):
        (self.d / "paroles.txt").write_text("Modifié sur le Mac\n", encoding="utf-8")
        r = self.lire_ouvrir()
        self.assertIn("à ranger : paroles.txt", r.stdout)
        self.assertEqual((self.d / "paroles.txt").read_text(encoding="utf-8"), "Modifié sur le Mac\n")

    def test_conflit_a_trois_empreintes_code_5_puis_forcer(self):
        self.shopify_change("Version du cloud\n")
        (self.d / "paroles.txt").write_text("Version du Mac\n", encoding="utf-8")
        r = self.lire_ouvrir(attendu=5)
        self.assertIn("CONFLIT sur paroles.txt", r.stderr)
        self.assertEqual((self.d / "paroles.txt").read_text(encoding="utf-8"), "Version du Mac\n")   # rien n’est écrit
        self.ds("lire", "--requete", "tout", "--lecture", self.tmp / "lu.json", attendu=0)
        self.ds("ouvrir", "--lu", self.tmp / "lu.json", "--commande", NUMERO, "--forcer", attendu=0)
        self.assertEqual((self.d / "paroles.txt").read_text(encoding="utf-8"), "Version du cloud\n")
        copies = list((self.d / "_conflit").rglob("paroles.txt"))
        self.assertEqual([c.read_text(encoding="utf-8") for c in copies], ["Version du Mac\n"])

    def test_reponse_perdue_apres_ecriture_reconnue(self):
        (self.d / "style.txt").write_text("pop, nouvelle version\n", encoding="utf-8")
        self.pont.perdre_reponse = True                    # Shopify écrit, la réponse se perd, le script réessaie
        r = self.ds("ranger", self.d, attendu=0)
        self.assertIn("déjà exactement cette version", r.stderr)
        self.ds("ranger", self.d, attendu=3)


class TestRienHorsDuPaquet(BaseCloud):
    def test_seuls_les_fichiers_de_la_liste_blanche_partent(self):
        self.lire_ouvrir()
        d = self.preparer()
        hors = {"song.mp3": b"ID3fictif", "clip.mp4": b"\x00\x00\x00\x18ftyp", "cover.png": b"\x89PNG",
                "paroles.pdf": b"%PDF-1.4", "photo.jpg": b"\xff\xd8\xff", "livraison/clip.mp4": b"x",
                "emails/paroles-v1.html": b"<p>apercu</p>", "emails/paroles-v1.txt": b"apercu",
                "emails/apercu/paroles-v1.requete.json": b"{}", "emails/.verrou": b"",
                "emails/tada-v1.requete.json": b'{"corps": "deja envoye"}',
                "espace_paroles/variables.json": b"{}", "espace_paroles_lu.json": b"{}",
                "page_cadeau_cibles.json": b'{"url": "https://signee.example/expire"}',
                "_commande/atelier.json": b"{}", "notes-perso.txt": b"ne doit jamais partir"}
        for rel, b in hors.items():
            (d / rel).parent.mkdir(parents=True, exist_ok=True)
            (d / rel).write_bytes(b)
        journal = {"emails": [{"modele": "paroles", "statut": "en_cours", "requete": "emails/paroles-v2.requete.json"},
                              {"modele": "tada", "statut": "envoye", "requete": "emails/tada-v1.requete.json"}]}
        (d / "emails" / "journal.json").write_text(json.dumps(journal), encoding="utf-8")
        (d / "emails" / "paroles-v2.requete.json").write_text('{"corps": "en cours"}', encoding="utf-8")
        self.ds("ranger", d, attendu=0)
        envoye = self.pont.ecritures()[-1]["json"]
        self.assertEqual(len(envoye["metafields"]), 1)
        m = envoye["metafields"][0]
        self.assertEqual(set(m), {"ownerId", "namespace", "key", "type", "value", "compareDigest"})
        self.assertEqual((m["namespace"], m["key"], m["type"], m["ownerId"]), ("tadasong", "dossier", "json", self.gid))
        fichiers = set(json.loads(m["value"])["fichiers"])
        self.assertTrue(fichiers <= LISTE_BLANCHE | {"emails/paroles-v2.requete.json"}, fichiers - LISTE_BLANCHE)
        self.assertIn("emails/paroles-v2.requete.json", fichiers)          # envoi « en_cours » : requête gardée
        self.assertNotIn("emails/tada-v1.requete.json", fichiers)          # envoi fini : jamais
        for rel in hors:
            self.assertNotIn(rel, fichiers)
        self.assertNotIn("ne doit jamais partir", m["value"])
        self.assertNotIn("signee.example", m["value"])

    def test_journal_sans_donnee_de_client(self):
        self.lire_ouvrir()
        self.preparer()
        self.ds("ranger", self.dossier(), attendu=0)
        self.ds("suivi", self.dossier(), "--a-faire", "suno", attendu=0)
        j = self.journal_passage()
        self.assertIn("ranger\tcode=0", j)
        paroles = (self.dossier() / "paroles.txt").read_text(encoding="utf-8").splitlines()[1]
        for interdit in (PRENOM, EMAIL, "Claire", paroles, CLE_PONT):
            self.assertNotIn(interdit, j, interdit)

    def test_cle_du_pont_jamais_affichee_ni_ecrite(self):
        self.pont.cle = CLE_PONT
        self.lire_ouvrir(env={"ROUTINE_CLE": CLE_PONT})
        self.preparer()
        self.ds("ranger", self.dossier(), attendu=0, env={"ROUTINE_CLE": CLE_PONT})
        self.assertEqual(self.pont.ecritures()[-1]["en_tetes"]["authorization"], f"Bearer {CLE_PONT}")
        for p in self.tmp.rglob("*"):
            if p.is_file():
                self.assertNotIn(CLE_PONT.encode(), p.read_bytes(), p)
        (self.dossier() / "style.txt").write_text("pop, modifié\n", encoding="utf-8")
        self.ds("ranger", self.dossier(), attendu=2, env={"ROUTINE_CLE": "rtn1_trop_courte"})      # clé mal copiée
        self.ds("ranger", self.dossier(), attendu=2, env={"ROUTINE_CLE": ""})                      # ni variable ni fichier

    def test_mode_proxy_aucun_en_tete_authorization(self):
        self.lire_ouvrir()
        self.preparer()
        self.ds("ranger", self.dossier(), attendu=0)
        self.assertTrue(self.pont.requetes)
        self.assertTrue(all("authorization" not in q["en_tetes"] for q in self.pont.requetes))


class TestModeConnecteur(BaseCloud):
    def test_variables_puis_ouvrir_lu_note_la_synchro(self):
        self.lire_ouvrir()
        d = self.preparer()
        variables = self.tmp / "variables.json"
        self.ds("ranger", d, "--variables", variables, attendu=0)
        self.assertEqual(self.pont.ecritures(), [])                        # rien par le pont
        mfs = json.loads(variables.read_text(encoding="utf-8"))["RoutineEcrire"]["metafields"]
        self.assertIsNone(mfs[0]["compareDigest"])
        # Claude passe ces variables au connecteur (simulé), relit la commande, puis « ouvrir --lu »
        self.pont.ecrire_direct(self.gid, "dossier", mfs[0]["value"])
        self.ds("lire", "--requete", "tout", "--lecture", self.tmp / "lu.json", attendu=0)
        self.ds("ouvrir", "--lu", self.tmp / "lu.json", attendu=0)
        self.ds("ranger", d, attendu=3)                                    # synchro notée : rien à ranger
