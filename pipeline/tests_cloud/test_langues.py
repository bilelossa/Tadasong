"""Vente en anglais et en espagnol : questionnaire v2 (propriétés cachées), lecteur unique, langues.py, routine cloud.
Données 100 % fictives. Lancer :  python3 -m unittest discover -s pipeline/tests_cloud -v
"""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from outils import BaseCloud, CHANSON, NUMERO, PIPELINE  # noqa: F401

import controle_paroles as cp
import email_resend as er
import langues
import lire_commande as lc
import paroles_pdf
import transcribe

CAS_V2 = PIPELINE / "tests_controle" / "cas_v2"
NOUVEAUX = {"langue", "langue_chant", "racine", "fuseau", "cadeau_fuseau"}


def v2(**cachees):
    """Ligne v2 française complète (toutes les propriétés cachées posées, vides comprises), modifiée par cachees."""
    p = {k: "" for k in ("_prononciation", "_occasion_autre", "_de_la_part", "_passions", "_qualites", "_entourage",
                         "_anecdotes", "_message_fin", "_a_eviter", "_p_couplet1", "_p_refrain", "_p_couplet2",
                         "_p_pont", "_chanter", "_auteur", "_photo", "_v2_souhait", "_cadeau_prenom", "_cadeau_email",
                         "_cadeau_message", "_cadeau_quand", "_cadeau_fuseau", "_cadeau_signe", "_cadeau_de")}
    p.update({"_v": "2", "_langue": "fr", "_langue_chant": "fr", "_racine": "/", "_fuseau": "Europe/Paris",
              "_commande_id": "TS-TEST-0001", "_pack": "clip", "_prenom": "Zoé", "_age": "4", "_genre": "elle",
              "_lien": "mon-enfant", "_occasion": "anniversaire", "_mode": "a", "_style": "pop", "_voix": "feminine",
              "_ton": "rigolo", "_cadeau": "non", "_cadeau_merci": "non"})
    p.update(cachees)
    return p


class TestBriefIdentiqueEnFrancais(unittest.TestCase):
    """Une commande française v2 donne EXACTEMENT le brief de la même commande v1 (+ les champs de langue)."""

    def comparer(self, ligne_v1, ligne_v2):
        b1, b2 = cp.brief_depuis_proprietes(ligne_v1), cp.brief_depuis_proprietes(ligne_v2)
        self.assertEqual({k: v for k, v in b2.items() if k not in NOUVEAUX}, b1)
        self.assertEqual((b2["langue"], b2["langue_chant"], b2["racine"]), ("fr", "fr", "/"))
        l1, l2 = lc.lire_proprietes_v2(ligne_v1), lc.lire_proprietes_v2(ligne_v2)
        self.assertEqual({k: v for k, v in l2.items() if k not in NOUVEAUX}, l1)
        return l2

    def test_mode_a_avec_cadeau_date_et_signature(self):
        v1 = {"Prénom": "Zoé", "Âge": "4 ans", "Pour": "Elle", "Lien": "Un·e adulte (amour, parent, ami·e…)",
              "Occasion": "Autre : la fête de Mamie", "De la part de": "Papa et Maman", "Mode": "On écrit pour vous",
              "Passions": "Les licornes, L’espace, Les poneys roses", "Qualités": "Courageuse, Pleine d’énergie",
              "Entourage": "Sa sœur Lou", "Message de fin": "On t’aime", "À éviter": "les araignées", "Style": "Pop",
              "Voix": "Féminine", "Ton": "Rigolo",
              "Cadeau – destinataire": "Zoé", "Cadeau – email": "zoe.test@example.com", "Cadeau – message": "Bisous",
              "Cadeau – envoi le": "samedi 31 octobre 2026 à 09:00 (Europe/Paris) – 2026-10-31T09:00:00+01:00",
              "Cadeau – signature": "De la part de : Papa et Maman", "Cadeau – remerciement par email": "Oui",
              "_commande_id": "TS-TEST-0001", "_pack": "clip"}
        l2 = self.comparer(v1, v2(_lien="un-e-adulte", _occasion="autre", _occasion_autre="la fête de Mamie",
                                  _de_la_part="Papa et Maman", _passions="les-licornes|l-espace|Les poneys roses",
                                  _qualites="courageux|energique", _entourage="Sa sœur Lou",
                                  _message_fin="On t’aime", _a_eviter="les araignées", _cadeau="oui",
                                  _cadeau_prenom="Zoé", _cadeau_email="zoe.test@example.com",
                                  _cadeau_message="Bisous", _cadeau_quand="2026-10-31T08:00:00Z",
                                  _cadeau_fuseau="Europe/Paris", _cadeau_signe="nom", _cadeau_de="Papa et Maman",
                                  _cadeau_merci="oui"))
        self.assertEqual(l2["cadeau"]["envoi_iso"], "2026-10-31T09:00:00+01:00")
        self.assertEqual(l2["cadeau_fuseau"], "Europe/Paris")

    def test_mode_b_premium_et_neutre(self):
        v1 = {"Prénom": "Sacha", "Âge": "7 ans", "Pour": "Neutre", "Lien": "Mon filleul / ma filleule",
              "Occasion": "Noël", "Mode": "J’écris mes paroles", "Paroles – Couplet 1": "Il neige\nsur la ville",
              "Paroles – Refrain": "Sacha, Sacha", "Chanter": "Adapter pour la rime",
              "Auteur des paroles": "Oui (déclaré par le client)", "Style": "Électro joyeuse", "Voix": "Masculine",
              "Ton": "Épique", "Photo": "Facultative, à envoyer en réponse à l’email des paroles",
              "2e version – souhait": "en berceuse", "Cadeau – remerciement par email": "Non",
              "_commande_id": "TS-TEST-0001", "_pack": "premium"}
        self.comparer(v1, v2(_prenom="Sacha", _age="7", _genre="neutre", _lien="mon-filleul-ma-filleule",
                             _occasion="noel", _mode="b", _p_couplet1="Il neige\nsur la ville", _p_refrain="Sacha, Sacha",
                             _chanter="rime", _auteur="oui", _style="electro-joyeuse", _voix="masculine", _ton="epique",
                             _pack="premium", _v2_souhait="en berceuse",
                             _passions="les-dinosaures", _entourage="ignoré en mode B"))

    def test_qualites_selon_le_genre(self):
        for genre, attendu in (("il", ["Courageux", "Malin"]), ("elle", ["Courageuse", "Maligne"]),
                               ("neutre", ["Courageux·se", "Malin·e"]), ("", ["Courageux·se", "Malin·e"])):
            b = cp.brief_depuis_proprietes(v2(_genre=genre, _qualites="courageux|malin-e"))
            self.assertEqual(b["qualites"], attendu, genre)


class TestLecteurV2(unittest.TestCase):
    def test_codes_inconnus_signales_et_racine_refusee(self):
        avert = []
        b = cp.brief_depuis_proprietes(v2(_lien="licorne-magique", _racine="//pirate.example/x", _fuseau="Mars/Base",
                                          _langue="EN-us"), avert)
        codes = {c for c, _ in avert}
        self.assertEqual(codes, {"entrees.code_inconnu", "entrees.racine", "entrees.fuseau"})
        self.assertEqual((b["lien"], b["racine"], b["langue"]), ("licorne-magique", "/en", "en"))
        self.assertNotIn("fuseau", b)

    def test_langue_chant_par_defaut_et_langue_inconnue(self):
        b = cp.brief_depuis_proprietes(v2(_langue="es", _langue_chant="", _racine=""))
        self.assertEqual((b["langue"], b["langue_chant"], b["racine"]), ("es", "es", "/es"))
        ctrl = cp.Controle(None, v2(_langue="de", _langue_chant="de"), "[Verse 1]\nZoé\n", "x")
        self.assertIn("langue.inconnue", {c["controle"] for c in ctrl.constats if c["niveau"] == cp.CORRIGER})

    def test_v1_sans_v_reste_v1(self):
        props = {"Prénom": "Léa", "_commande_id": "TS-A", "_pack": "chanson"}
        self.assertEqual(lc.version(props), 0)
        self.assertEqual(lc.champs_langue(props), {})
        self.assertNotIn("langue", cp.brief_depuis_proprietes(props))

    def test_ligne_v2_sans_prenom_visible_reconnue_dans_une_commande(self):
        noeud = {"lineItems": {"nodes": [
            {"customAttributes": [{"key": "Name", "value": "Emma"}] + [{"key": k, "value": v} for k, v in
                                                                         v2(_prenom="Emma", _langue="en").items()]},
            {"customAttributes": [{"key": "_pour", "value": "TS-TEST-0001"}, {"key": "_option", "value": "express"}]}]}}
        props = cp.proprietes_en_dict(noeud)
        self.assertEqual(props["_prenom"], "Emma")

    def test_options_lues_par_le_code_et_non_par_le_titre_traduit(self):
        """Produits traduits (Translate & Adapt) : « Opción exprés » + _option=express reste un Express 24 h."""
        def option(titre, code):
            return {"title": titre, "customAttributes": [{"key": "_pour", "value": "TS-TEST-0001"},
                                                          {"key": "_option", "value": code}]}
        noeud = {"name": "#1050", "lineItems": {"nodes": [
            {"title": "Pack Canción", "customAttributes": [{"key": k, "value": v} for k, v in
                                                           v2(_prenom="Lucía", _langue="es").items()]},
            option("Opción exprés", "express"), option("2.ª versión", "version2"),
            option("Letra ilustrada", "paroles")]}}
        b = lc.fiches(noeud)[0]["brief"]
        self.assertEqual(b["options"], ["Option Express 24 h", "Option 2e version", "Option Paroles illustrées"])
        self.assertTrue(b["express"] and er.express(b))
        import dossier_shopify
        self.assertTrue(dossier_shopify.deux_versions(b))
        # v1 (sans _option) : le titre réel du produit, comme avant
        v1 = {"name": "#1001", "lineItems": {"nodes": [
            {"customAttributes": [{"key": "Prénom", "value": "Léa"}, {"key": "_commande_id", "value": "TS-A"}]},
            {"title": "Option Express 24 h", "customAttributes": [{"key": "_pour", "value": "TS-A"}]}]}}
        self.assertEqual(lc.fiches(v1)[0]["brief"]["options"], ["Option Express 24 h"])


class TestLanguesFrancaisInchange(unittest.TestCase):
    """langues.py en français = les fonctions françaises d’avant (emails, PDF), au caractère près."""

    def test_dates_typo_insecables_de(self):
        ref = datetime(2026, 10, 4, 10, tzinfo=timezone.utc)
        d = datetime(2026, 10, 1, 5, 7, tzinfo=timezone.utc)
        for i in range(0, 900, 7):
            x = d + timedelta(hours=i * 13, minutes=i)
            for z in ("Europe/Paris", "America/Toronto"):
                self.assertEqual(langues.date_texte(x, z, "fr", ref=ref), er.date_fr(x, langues.zone(z), ref=ref))
                self.assertEqual(langues.mention_fuseau(z, "fr"), er.precision_zone(langues.zone(z)))
        for t in ("Joyeux anniversaire ! « Té-o » ; dis : oui ?", "C'est l'heure...", "(bis) Hop!"):
            self.assertEqual(langues.typo(t, {"Té-o": "Théo"}), paroles_pdf.typo(t, {"Té-o": "Théo"}))
            self.assertEqual(langues.insecables(langues.typo(t)), er.insecables(paroles_pdf.typo(t, {})))
        for nom in ("Anaïs", "Hugo", "Harry", "Yves", "Yanis", "Théo", "Élise"):
            self.assertEqual(langues.possessif(nom, "fr"), er.de(nom))
        self.assertTrue(all(langues.nombre_en_lettres(n, "fr") == cp.en_lettres(n) for n in range(0, 2000)))

    def test_signature_fr(self):
        for sig, aux in (("Mamie & Papi", "ont"), ("Tata Jo", "a"), ("Nous, tes parents", "avons"), ("", "a")):
            self.assertEqual(langues.auxiliaire_signature(sig, "fr"), er.accord(sig, {}) if sig else "a")
            self.assertEqual(langues.auxiliaire_signature(sig, "fr"), aux)


class TestLanguesAnglaisEspagnol(unittest.TestCase):
    def test_dates_dans_le_fuseau_du_client(self):
        ref = "2026-10-04T10:00:00+02:00"
        x = "2026-12-24T13:00:00Z"
        self.assertEqual(langues.date_et_fuseau(x, "America/New_York", "en", ref=ref),
                         "Thursday, December 24 at 8:00\xa0AM (New York time)")
        self.assertEqual(langues.date_et_fuseau(x, "America/Mexico_City", "es", ref=ref),
                         "jueves 24 de diciembre a las 7:00 (hora de Ciudad de México)")
        self.assertEqual(langues.date_texte("2027-01-01T07:30:00Z", "Europe/Madrid", "es", ref=ref),
                         "viernes 1 de enero de 2027 a las 8:30")
        self.assertEqual(langues.date_texte("2026-11-01T00:15:00-04:00", "America/New_York", "en", ref=ref),
                         "Sunday, November 1 at 12:15\xa0AM")

    def test_typo_nombres_signature_textes(self):
        self.assertEqual(langues.typo("Happy birthday ! « Emma »", None, "en"), "Happy birthday! “Emma”")
        self.assertEqual(langues.typo("¡ Hola ! ¿ Listo ?", None, "es"), "¡Hola! ¿Listo?")
        self.assertEqual((langues.nombre_en_lettres(21, "en"), langues.nombre_en_lettres(21, "es", apocope=True)),
                         ("twenty-one", "veintiún"))
        self.assertEqual(langues.age_en_lettres(1, "es"), "un año")
        self.assertTrue(langues.age_present(6, " happy sixth birthday ", "en"))
        self.assertTrue(langues.age_present(5, " hoy cumples cinco ", "es"))
        self.assertEqual([langues.auxiliaire_signature(s, l) for s, l in
                          (("Mom and Dad", "en"), ("Grandma", "en"), ("Papá y Mamá", "es"), ("Abuela", "es"))],
                         ["have", "has", "han", "ha"])
        self.assertEqual((langues.possessif("James", "en"), langues.possessif("Emma", "en")), ("James’", "Emma’s"))
        for lg in ("en", "es"):
            for code, t in langues.TEXTES_CLIENT.items():
                if lg in t:
                    self.assertNotRegex(t[lg], r"«|»|\b(vous|nous|prénom|paroles)\b", f"{code} / {lg}")
        self.assertEqual(langues.normaliser_langue("es-MX"), "es")
        self.assertIsNone(langues.langue_ou_none("de"))

    def test_export_listes_memes_cles(self):
        cles = {lg: set(langues.export_listes(lg)) for lg in langues.LANGUES}
        self.assertEqual(cles["en"], cles["fr"])
        self.assertEqual(cles["es"], cles["fr"])
        self.assertEqual(set(langues.SYNONYMES_EVITER["en"]), set(cp.SYNONYMES_EVITER))

    def test_transcription_langue_du_brief(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "clip").mkdir()
            self.assertEqual(transcribe.langue_du_brief(Path(t) / "clip"), "fr")
            (Path(t) / "brief.json").write_text(json.dumps({"langue": "fr", "langue_chant": "es"}), encoding="utf-8")
            self.assertEqual(transcribe.langue_du_brief(Path(t) / "clip"), "es")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(transcribe.main([str(Path(t) / "clip"), "x", "de"]), 2)


class TestLireCommandeCLI(unittest.TestCase):
    def test_commande_mixte_v1_v2(self):
        r = subprocess.run([sys.executable, str(PIPELINE / "lire_commande.py"),
                            str(CAS_V2 / "47a_mixte_ligne_v2_anglais" / "proprietes.json"), "--sans-brutes"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        f = {x["commande_id_quiz"]: x for x in json.loads(r.stdout)}
        self.assertEqual(set(f), {"test", "TS-EN43-EMMA"})
        theo, emma = f["test"], f["TS-EN43-EMMA"]
        self.assertEqual((theo["version"], emma["version"]), (0, 2))
        self.assertNotIn("langue", theo["brief"])
        self.assertEqual((theo["brief"]["options"], theo["brief"]["express"]), ([], False))
        self.assertEqual((emma["brief"]["options"], emma["brief"]["express"]), (["Option Express 24 h"], True))
        self.assertEqual((emma["brief"]["langue"], emma["brief"]["racine"], emma["brief"]["pour"]), ("en", "/en", "Elle"))

    def test_cadeau_anonyme_espagnol(self):
        r = subprocess.run([sys.executable, str(PIPELINE / "lire_commande.py"),
                            str(CAS_V2 / "45_v2_es_cadeau_anonyme" / "proprietes.json")], capture_output=True, text=True)
        b = json.loads(r.stdout)[0]["brief"]
        self.assertEqual(b["cadeau"], {
            "destinataire": "Lucía", "email": "familia.prueba@example.com", "message": "Feliz Navidad, mi niña",
            "signature": "Anonyme", "remerciement_email": "Non",
            "envoi_le": "jeudi 24 décembre 2026 à 20:00 (America/Mexico_City) – 2026-12-24T20:00:00-06:00",
            "envoi_iso": "2026-12-24T20:00:00-06:00"})
        self.assertEqual((b["langue"], b["langue_chant"], b["cadeau_fuseau"]), ("es", "es", "America/Mexico_City"))
        self.assertTrue(any(x["key"] == "_cadeau_signe" for x in b["proprietes_brutes"]))
        self.assertEqual(er.zone_du_libelle(b["cadeau"]["envoi_le"]).key, "America/Mexico_City")
        self.assertEqual(er.signature_cadeau(b["cadeau"]), "")          # anonyme : aucune signature affichée


class TestRoutineCloudLangues(BaseCloud):
    """Commande mixte dans le faux Shopify : 1re chanson v1 (française), 2e chanson v2 (anglaise)."""
    CHANSON_EN = "TS-MG8K2L1Q-E5F6G7H8"

    def setUp(self):
        super().setUp()
        self.gid = self.pont.ajouter_commande(NUMERO, [(CHANSON, "clip"), (self.CHANSON_EN, "chanson")])
        lignes = self.pont.commandes[self.gid]["lignes"]
        lignes[0]["customAttributes"] += [{"key": "Prénom", "value": "Théo"}]
        lignes[1]["customAttributes"] += [{"key": "Name", "value": "Emma"}] + [
            {"key": k, "value": v} for k, v in v2(_commande_id=self.CHANSON_EN, _pack="chanson", _prenom="Emma",
                                                  _langue="en", _langue_chant="en", _racine="/en").items()
            if k not in ("_commande_id", "_pack")]

    def test_ouvrir_note_la_langue_seulement_pour_la_ligne_v2(self):
        r = self.lire_ouvrir()
        self.assertIn("nouvelle chanson", r.stdout)
        self.assertIn(f"{self.CHANSON_EN} (chanson, paroles en en, acheteur en en)", r.stdout)
        self.assertRegex(r.stdout, rf"nouvelle chanson {CHANSON} \(clip\) : dossier vide créé")
        com = json.loads((self.dossier() / "_commande" / "commande.json").read_text(encoding="utf-8"))
        par_id = {c["id"]: c for c in com["chansons"]}
        self.assertEqual(set(par_id[CHANSON]), {"id", "pack", "dossier"})              # v1 : inchangé
        self.assertEqual((par_id[self.CHANSON_EN]["v"], par_id[self.CHANSON_EN]["langue"],
                          par_id[self.CHANSON_EN]["langue_client"]), (2, "en", "en"))

    def test_vitrine_langue_pour_une_chanson_anglaise_seulement(self):
        self.lire_ouvrir()
        self.preparer(etape="en-production", titre="Le roi des dinos")
        self.preparer(f"{NUMERO}-2", self.CHANSON_EN, etape="en-production", titre="Emma’s Birthday",
                      langue="en", langue_chant="en", racine="/en")
        for d in (self.dossier(), self.dossier(f"{NUMERO}-2")):
            self.ds("suivi", d, "--a-faire", "suno", attendu=0)
        self.ds("vitrine", NUMERO, "--ecrire", attendu=0)
        v = self.pont.valeur(self.gid, "routine")
        ch = {c["id"]: c for c in v["chansons"]}
        self.assertNotIn("langue", ch[CHANSON])
        self.assertNotIn("langue_client", ch[CHANSON])
        self.assertEqual((ch[self.CHANSON_EN]["langue"], ch[self.CHANSON_EN]["langue_client"]), ("en", "en"))

    def test_controle_dune_chanson_anglaise_dans_le_dossier(self):
        d = self.dossier(f"{NUMERO}-2")
        d.mkdir(parents=True)
        src = CAS_V2 / "43_v2_en_complet"
        for f in ("brief.json", "paroles.txt", "style.txt", "proprietes.json"):
            (d / f).write_bytes((src / f).read_bytes())
        r = self.lancer("controle_paroles.py", d, "--json", attendu=0)
        res = json.loads(r.stdout)
        self.assertEqual((res["langue"], res["langue_client"]), ("en", "en"))
        self.assertTrue(res["email_e2"]["ligne_prononciation"].startswith("The name will be sung"))
        r = self.lancer("controle_paroles.py", d, "--json", "--langue-client", "fr", attendu=0)
        self.assertTrue(json.loads(r.stdout)["email_e2"]["ligne_prononciation"].startswith("Le prénom sera chanté"))
