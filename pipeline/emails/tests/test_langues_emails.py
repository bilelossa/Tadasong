"""Emails, page cadeau, PDF et pochette en ANGLAIS et en ESPAGNOL (décision du 04/10/2026). Données 100 % fictives.

Lancer :  python3 -m unittest discover -s pipeline/emails/tests -v
Rien ne sort de la machine (faux serveur Resend local, HOME temporaire, aucune clé ni secret réels).
Vérifie : modèles fr/en/es de même structure, construction d'E2, E2b, E3, E4, E5 en anglais et en espagnol, dates dans
un fuseau américain, liens préfixés (/en, /es, _racine), refus si un modèle ou une langue manque (jamais de repli
silencieux vers le français), et que le français ne bouge pas.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

ICI = Path(__file__).resolve().parent
PIPELINE = ICI.parent.parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(PIPELINE))
from test_email_resend import Base, MAINTENANT, brief_fictif, PAROLES  # noqa: E402
import email_resend as er  # noqa: E402
import langues_emails as le  # noqa: E402

NB = "\xa0"
# Mots qui trahiraient du français oublié dans un email anglais ou espagnol (contenu du client exclu des fixtures)
FRANCAIS_RE = re.compile(r"(?i)(?<![\w-])(vous|votre|vos|nous|chanson|paroles|cadeau|bonjour|heure|merci|très|prénoms?|"
                         r"équipe|télécharg\w*|répondez|validez|création|réponse|lancer|reçoit|à)(?![\w-])")

PAROLES_EN = """[Verse 1]
Em-ma looks up at the sky, she's counting every star
With Leo, her little brother, they're sailing very far
Six years old today, what a big adventure !
Grandma & Grandpa cheer for her!

[Chorus]
Em-ma, Em-ma, the queen of all the stars
Em-ma, Em-ma, you shine on near and far

[Verse 2]
She draws rockets and dragons

[Chorus]
Em-ma, Em-ma, the queen of all the stars
Em-ma, Em-ma, you shine on near and far

[Outro]
Happy birthday, Em-ma!
"""
PAROLES_ES = """[Verse 1]
Lu-cí-a mira el cielo, cuenta cada estrella
Con su hermano Mateo, la noche es tan bella
¡ Seis años hoy, qué gran aventura !
¿Quién canta contigo ? ¡Papá y Mamá!

[Chorus]
Lu-cí-a, Lu-cí-a, la reina del cielo
Lu-cí-a, Lu-cí-a, brillas en el suelo

[Chorus]
Lu-cí-a, Lu-cí-a, la reina del cielo
Lu-cí-a, Lu-cí-a, brillas en el suelo
"""


def brief_en(**maj):
    b = {"_note": "COMMANDE FICTIVE (tests)", "commande": "#9101", "commande_cree_le": "2026-10-24T17:10:00Z",
         "pack": "clip", "options": ["Option paroles illustrées"], "express": False,
         "client": {"nom": "Jessica Test", "prenom": "Jessica", "email": "jessica.test@example.com"},
         "prenom": "Emma", "prenom_suno": "Em-ma", "titre": "Emma and the stars",
         "langue": "en", "langue_chant": "en", "racine": "/en", "fuseau": "America/New_York",
         "cadeau_fuseau": "America/New_York",
         "cadeau": {"destinataire": "Emma", "email": "parents.emma@example.com",
                    "message": "Happy birthday sweetie!\nWe love you.", "signature": "De la part de : Grandma & Grandpa",
                    "envoi_le": "samedi 31 octobre 2026 à 09:00 (America/New_York) – 2026-10-31T09:00:00-04:00",
                    "envoi_iso": "2026-10-31T09:00:00-04:00", "remerciement_email": "Oui"},
         "page_cadeau": {"url": "https://eak722-v2.myshopify.com/pages/cadeau-ab12cd34ef56"}}
    b.update(maj)
    return b


def brief_es(**maj):
    b = {"_note": "COMMANDE FICTIVE (tests)", "commande": "#9102", "commande_cree_le": "2026-10-24T17:10:00Z",
         "pack": "premium", "options": ["Option 2e version"], "express": False,
         "client": {"nom": "Ana Prueba", "email": "ana.prueba@example.com"},
         "prenom": "Lucía", "prenom_suno": "Lu-cí-a", "titre": "¡Lucía y las estrellas !",
         "langue": "es", "langue_chant": "es", "racine": "/es", "fuseau": "America/Los_Angeles",
         "cadeau": {"destinataire": "", "email": "familia.lucia@example.com", "message": "", "signature": "Anonyme",
                    "envoi_le": "Dès que c’est prêt", "envoi_iso": "", "remerciement_email": "Non"},
         "page_cadeau": {"url": "https://tadasong.com/pages/cadeau-zz12cd34ef56"}}
    b.update(maj)
    return b


class BaseLangue(Base):
    BRIEF, PAROLES_TXT = staticmethod(brief_en), PAROLES_EN

    def setUp(self):
        super().setUp()
        (self.dossier / "brief.json").write_text(json.dumps(self.BRIEF(), ensure_ascii=False, indent=2), encoding="utf-8")
        (self.dossier / "paroles.txt").write_text(self.PAROLES_TXT, encoding="utf-8")

    def config(self, **maj):
        c = json.loads((er.DOSSIER_MODELES / "config.json").read_text(encoding="utf-8"))
        c["espace_paroles"] = False
        c.update(maj)
        f = self.tmp / f"config-{len(list(self.tmp.glob('config-*')))}.json"
        f.write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
        return f

    def apercu(self, modele, *extra, version=None, config=None, commande="send"):
        args = (["--config", str(config)] if config else []) + [commande, str(self.dossier), modele, *extra, "--dry-run"]
        r = self.lancer(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        v = version or (2 if modele == "paroles-modifiees" else 1)
        return json.loads((self.dossier / f"emails/apercu/{modele}-v{v}.requete.json").read_text(encoding="utf-8"))["corps"], r

    def sans_francais(self, corps, *permis):
        t = corps["subject"] + "\n" + corps["text"] + "\n" + re.sub(r"<[^>]+>", " ", corps["html"])
        for p in permis:
            t = t.replace(p, "")
        trouve = sorted(set(m.group(0) for m in FRANCAIS_RE.finditer(t)))
        self.assertEqual(trouve, [], f"français oublié : {trouve}")
        self.assertNotIn("«", t)
        self.assertNotIn("heure de Paris", t)


# --------------------------------------------------------------------------------------------------------------
# Modèles : mêmes fichiers, mêmes variables, mêmes conditions, même HTML dans les 3 langues
# --------------------------------------------------------------------------------------------------------------
VAR_RE = re.compile(r"\{\{\{?\s*([a-z_][a-z0-9_]*)\s*\}?\}\}")
SI_RE = re.compile(r"\{%\s*if\s+(not\s+)?([a-z_][a-z0-9_]*)\s*%\}")


def sans_commentaires(t):
    return re.sub(r"\{#.*?#\}", "", t, flags=re.S)


class TestModelesParLangue(unittest.TestCase):
    def fichiers(self, langue):
        return sorted(p.name for p in (er.DOSSIER_MODELES / langue).iterdir() if p.is_file())

    def lire(self, langue, nom):
        t = sans_commentaires((er.DOSSIER_MODELES / langue / nom).read_text(encoding="utf-8"))
        if nom == "modeles.json":                  # objets et aperçus seulement (la note « _note » est pour la personne)
            t = "\n".join(v for k, d in json.loads(t).items() if not k.startswith("_") for v in d.values())
        return t

    def test_memes_fichiers_dans_les_trois_langues(self):
        fr = self.fichiers("fr")
        self.assertEqual(sorted(er.FICHIERS_MODELES), fr)
        for langue in ("en", "es"):
            self.assertEqual(self.fichiers(langue), fr, langue)
        self.assertFalse((er.DOSSIER_MODELES / "paroles.html").exists(), "ancien modèle resté à la racine")
        self.assertTrue((er.DOSSIER_MODELES / "recap.html").exists())          # le récap (français) reste à la racine

    def test_memes_variables_et_conditions(self):
        for nom in self.fichiers("fr"):
            fr = self.lire("fr", nom)
            for langue in ("en", "es"):
                t = self.lire(langue, nom)
                self.assertLessEqual(set(VAR_RE.findall(t)), set(VAR_RE.findall(fr)), f"{langue}/{nom}")
                self.assertEqual(set(SI_RE.findall(t)), set(SI_RE.findall(fr)), f"{langue}/{nom}")
                for balise in ("{% if", "{% else %}", "{% endif %}"):
                    self.assertEqual(t.count(balise), fr.count(balise), f"{langue}/{nom} : {balise}")

    def test_meme_html(self):
        for nom in [n for n in self.fichiers("fr") if n.endswith(".html")]:
            fr = re.findall(r"<[^>]+>", self.lire("fr", nom).replace('lang="fr"', 'lang="xx"'))
            for langue in ("en", "es"):
                t = re.findall(r"<[^>]+>", self.lire(langue, nom).replace(f'lang="{langue}"', 'lang="xx"'))
                self.assertEqual(t, fr, f"{langue}/{nom}")
        for langue in ("fr", "en", "es"):
            self.assertIn(f'<html lang="{langue}"', self.lire(langue, "_base.html"))

    def test_modeles_json_complets(self):
        fr = json.loads((er.DOSSIER_MODELES / "fr" / "modeles.json").read_text(encoding="utf-8"))
        for langue in ("en", "es"):
            m = json.loads((er.DOSSIER_MODELES / langue / "modeles.json").read_text(encoding="utf-8"))
            self.assertEqual(set(m), set(fr), langue)
            for modele in er.MODELES:
                self.assertEqual(set(m[modele]), {"objet", "apercu"}, f"{langue} {modele}")

    def test_aucun_francais_dans_les_modeles_en_es(self):
        for langue in ("en", "es"):
            for nom in self.fichiers(langue):
                t = self.lire(langue, nom)
                t = re.sub(r"<[^>]+>|\{%.*?%\}|\{\{.*?\}\}", " ", t)
                trouve = sorted(set(m.group(0) for m in FRANCAIS_RE.finditer(t)))
                self.assertEqual(trouve, [], f"{langue}/{nom} : {trouve}")
                self.assertNotIn("«", t, f"{langue}/{nom}")
                self.assertNotIn("&nbsp;?", t, f"{langue}/{nom}")

    def test_config_trois_langues(self):
        c = json.loads((er.DOSSIER_MODELES / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(c["langues_actives"], ["fr", "en", "es"])
        self.assertEqual(c["prefixes"], {"fr": "", "en": "/en", "es": "/es"})
        self.assertEqual(c["espace_paroles_langues"], ["fr", "en", "es"])
        self.assertEqual(le.langues_actives({}), ["fr"])                       # réglage absent : français seulement
        self.assertEqual(le.espace_paroles_langues({}), ["fr"])
        with self.assertRaises(ValueError):
            le.langues_actives({"langues_actives": ["fr", "de"]})
        with self.assertRaises(ValueError):
            le.prefixes({"prefixes": {"en": "https://pirate.example"}})


def jeton(jours=30):
    """Jeton factice au format de l'espace paroles (seule l'expiration est lue par email_resend.py)."""
    import base64
    from datetime import datetime, timedelta
    e = int((datetime.fromisoformat(MAINTENANT) + timedelta(days=jours)).timestamp())
    p = base64.urlsafe_b64encode(json.dumps({"v": 1, "o": "1", "c": "TS-X", "e": e}).encode()).rstrip(b"=").decode()
    return p + "." + "A" * 43


# --------------------------------------------------------------------------------------------------------------
# Anglais (États-Unis : America/New_York, heure d'été jusqu'au 1er novembre 2026)
# --------------------------------------------------------------------------------------------------------------
class TestEmailsAnglais(BaseLangue):
    def test_e2_paroles(self):
        c, r = self.apercu("paroles")
        self.assertEqual(c["subject"], "Please approve: the lyrics for Emma’s song")
        self.assertIn('<html lang="en"', c["html"])
        self.assertIn("Langue : anglais (modèles pipeline/emails/en/)", r.stdout)
        t = c["text"]
        self.assertIn("Hello Jessica,", t)
        self.assertIn("Here are the lyrics for “Emma and the stars”.", t)
        # 20 h 05 à Paris + 12 h = 6 h 15 UTC (au quart d'heure) = 2 h 15 du matin à New York
        self.assertIn(f"If we haven’t heard from you by Sunday, October 25 at 2:15{NB}AM (New York time), we’ll start "
                      f"creating your song", t)
        self.assertIn(f"no later than Monday, October 26 at 1:10{NB}PM (New York time).", t)    # 17 h 10 UTC + 48 h
        self.assertIn("One quick check before we start:\n- The name will be sung “Em-ma”. Is that right?", t)
        self.assertIn("VERSE 1\nEmma looks up at the sky, she’s counting every star", t)
        self.assertIn("Six years old today, what a big adventure!", t)                 # pas d'espace avant « ! »
        self.assertIn("CHORUS\nEmma, Emma, the queen of all the stars … (same as above)", t)
        self.assertIn("Just reply “OK” to this email", t)
        self.assertIn("Privacy: https://tadasong.com/en/policies/privacy-policy", t)
        self.assertIn('href="https://tadasong.com/en"', c["html"])
        self.assertEqual(c["to"], ["jessica.test@example.com"])
        self.sans_francais(c)

    def test_e2_express_sans_heure_limite(self):
        self.changer_brief(express=True)
        c, _ = self.apercu("paroles")
        self.assertEqual(c["subject"], "The lyrics for Emma’s song are ready")
        self.assertIn("we’ve already started creating your song", c["text"])
        self.assertNotIn("If we haven’t heard", c["text"])
        self.sans_francais(c)

    def test_e2_bouton_espace_paroles_avec_racine(self):
        lien = "https://tadasong.com/en/pages/mes-paroles#c=" + jeton()
        self.changer_brief(espace_paroles={"lien": lien})
        c, _ = self.apercu("paroles", config=self.config(espace_paroles=True))
        self.assertEqual(c["html"].count(f'href="{lien}"'), 3)
        self.assertIn(">Read and approve my lyrics</a>", c["html"])
        self.assertIn("On the page: “It’s perfect” or “I’d like to change something”.", c["text"] + c["html"])
        # espace paroles prévu pour le français seulement : pas de bouton, le client répond OK
        c, _ = self.apercu("paroles", config=self.config(espace_paroles=True, espace_paroles_langues=["fr"]))
        self.assertNotIn("mes-paroles", c["html"] + c["text"])
        self.assertIn("Two rounds of changes are included.", c["text"])

    def test_e2b_paroles_modifiees(self):
        c, _ = self.apercu("paroles-modifiees", "--changements", "Leo is now her big brother.")
        self.assertEqual(c["subject"], "Updated lyrics: Emma’s song (version 2)")
        self.assertIn("What we changed:\nLeo is now her big brother.", c["text"])
        self.assertIn("The delivery timeframe starts over from this new version: your song will arrive no later than "
                      f"Tuesday, October 27 at 2:15{NB}AM (New York time).", c["text"])
        self.sans_francais(c)

    def test_e3_lien_prefixe_et_date_du_cadeau_a_new_york(self):
        c, _ = self.apercu("tada")
        self.assertEqual(c["subject"], "Ta-da! Emma’s song is ready")
        self.assertIn("https://tadasong.com/en/pages/cadeau-ab12cd34ef56", c["text"])   # myshopify réécrit + /en
        self.assertIn(f"Emma will get it on Saturday, October 31 at 9:00{NB}AM (New York time), by email, with your "
                      "message.", c["text"])
        self.assertIn("To download from the page:\n- the song as an MP3\n- the music video as an MP4\n"
                      "- the illustrated lyrics to print (PDF)", c["text"])
        self.sans_francais(c)

    def test_e4_au_destinataire(self):
        c, _ = self.apercu("cadeau", "--le", "auto", commande="schedule")
        self.assertEqual(c["to"], ["parents.emma@example.com"])
        self.assertEqual(c["subject"], "Grandma & Grandpa have sent you a song · Tadasong")
        self.assertIn("Grandma & Grandpa have given us this email address for this gift.", c["text"])
        self.assertIn("Grandma & Grandpa have chosen to give you one.", c["text"])
        self.assertIn('href="https://tadasong.com/en/pages/cadeau-ab12cd34ef56"', c["html"])
        self.assertNotIn("your order", c["text"])                                   # pas de mention de commande
        self.sans_francais(c)

    def test_e5_cadeau_parti(self):
        c, _ = self.apercu("cadeau-parti")
        self.assertEqual(c["subject"], "That’s it: the gift for Emma is on its way")
        self.assertIn("The gift email for Emma was just sent to parents.emma@example.com, with your message and the "
                      "“Open my gift” button.", c["text"])
        self.sans_francais(c)

    def test_acheteur_francais_chanson_anglaise(self):
        """Emails à l'acheteur en français (sa langue), email cadeau et page en anglais (langue de la chanson)."""
        self.changer_brief(langue="fr", racine="/", fuseau="Europe/Paris")
        c, _ = self.apercu("tada")
        self.assertEqual(c["subject"], "Ta-da ! La chanson d’Emma est prête")
        self.assertIn("https://tadasong.com/en/pages/cadeau-ab12cd34ef56", c["text"])   # page dans la langue de la chanson
        self.assertIn("Confidentialité : https://tadasong.com/policies/privacy-policy", c["text"])
        c, _ = self.apercu("cadeau", "--le", "auto", commande="schedule")
        self.assertEqual(c["subject"], "Grandma & Grandpa have sent you a song · Tadasong")

    def test_envoi_reel_note_la_langue(self):
        self.cle_fichier()
        r = self.lancer("send", str(self.dossier), "paroles")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.posts()[0]["json"]["subject"], "Please approve: the lyrics for Emma’s song")
        self.assertEqual(self.journal()[0]["langue"], "en")
        self.assertEqual(self.journal()[0]["limite_reponse"], "2026-10-25T07:15:00+01:00")   # interne : heure de Paris


# --------------------------------------------------------------------------------------------------------------
# Espagnol (tutoiement « tú » ; client à Los Angeles : America/Los_Angeles)
# --------------------------------------------------------------------------------------------------------------
class TestEmailsEspagnol(BaseLangue):
    BRIEF, PAROLES_TXT = staticmethod(brief_es), PAROLES_ES

    def test_e2_paroles(self):
        c, _ = self.apercu("paroles")
        self.assertEqual(c["subject"], "Para validar: la letra de la canción de Lucía")
        self.assertIn('<html lang="es"', c["html"])
        t = c["text"]
        self.assertIn("Hola Ana,", t)
        self.assertIn("Aquí tienes la letra de “¡Lucía y las estrellas!”.", t)
        # 6 h 15 UTC le 25/10 = 23 h 15 la veille à Los Angeles
        self.assertIn("Si no sabemos nada de ti antes del sábado 24 de octubre a las 23:15 (hora de Los Ángeles), "
                      "empezamos la creación", t)
        self.assertIn("Tu canción llegará a más tardar el lunes 26 de octubre a las 10:10 (hora de Los Ángeles).", t)
        self.assertIn("Una pequeña comprobación antes de empezar:\n- El nombre se cantará “Lu-cí-a”. ¿Está bien?", t)
        self.assertIn("ESTROFA 1\nLucía mira el cielo", t)
        self.assertIn("¡Seis años hoy, qué gran aventura!\n¿Quién canta contigo? ¡Papá y Mamá!", t)   # ¡ ¿ collés
        self.assertIn("ESTRIBILLO\nLucía, Lucía, la reina del cielo … (igual que arriba)", t)
        self.assertIn("Privacidad: https://tadasong.com/es/policies/privacy-policy", t)
        for mot in ("vosotros", "ustedes", "coger", "ordenar"):
            self.assertNotIn(mot, (t + c["html"]).lower())
        self.sans_francais(c)

    def test_e2b(self):
        c, _ = self.apercu("paroles-modifiees", "--changements", "Mateo ahora es su hermano mayor.")
        self.assertEqual(c["subject"], "Letra modificada: la canción de Lucía (versión 2)")
        self.assertIn("Lo que cambiamos:\nMateo ahora es su hermano mayor.", c["text"])
        self.assertIn("El plazo de entrega vuelve a empezar desde esta nueva versión: tu canción llegará a más tardar el "
                      "lunes 26 de octubre a las 23:15 (hora de Los Ángeles).", c["text"])
        self.sans_francais(c)

    def test_e3_cadeau_immediat_sans_prenom(self):
        c, _ = self.apercu("tada")
        self.assertEqual(c["subject"], "¡Ta-da! La canción de Lucía está lista")
        self.assertIn("https://tadasong.com/es/pages/cadeau-zz12cd34ef56", c["text"])
        self.assertIn("La persona destinataria acaba de recibirla por email.", c["text"])
        self.assertIn("- la canción en MP3 (y su segunda versión)\n- la animación 3D de toda la canción en MP4",
                      c["text"])
        self.sans_francais(c)

    def test_e4_anonyme(self):
        c, _ = self.apercu("cadeau")
        self.assertEqual(c["subject"], "Una canción escrita solo para ti · Tadasong")
        self.assertIn("Esta dirección de email nos la dio la persona que hace este regalo.", c["text"])
        self.assertIn("Alguien que te quiere eligió regalarte una.", c["text"])
        self.assertIn("\nHola,\n", c["text"])
        self.sans_francais(c)

    def test_e4_signature_au_pluriel(self):
        cadeau = dict(brief_es()["cadeau"], destinataire="Lucía", signature="De la part de : Papá y Mamá",
                      message="¡Te queremos!")
        self.changer_brief(cadeau=cadeau)
        c, _ = self.apercu("cadeau")
        self.assertEqual(c["subject"], "Papá y Mamá te han regalado una canción · Tadasong")
        self.assertIn("Papá y Mamá nos han dado esta dirección de email para este regalo.", c["text"])
        self.assertIn("“¡Te queremos!”\n— Papá y Mamá", c["text"])
        self.sans_francais(c)

    def test_e5_sans_prenom_du_destinataire(self):
        c, _ = self.apercu("cadeau-parti")
        self.assertEqual(c["subject"], "¡Listo! El regalo de la persona destinataria acaba de salir")
        self.assertIn("El email de regalo para la persona destinataria acaba de salir hacia familia.lucia@example.com, "
                      "con el botón “Abrir mi regalo”.", c["text"])
        self.sans_francais(c)


# --------------------------------------------------------------------------------------------------------------
# Refus : modèle ou langue manquants -> rien n'est envoyé, jamais de repli vers le français
# --------------------------------------------------------------------------------------------------------------
class TestRefus(BaseLangue):
    def construire_avec(self, modeles, modele="tada", config=None):
        """email_resend.construire() avec un autre dossier de modèles (copie modifiée) : en mémoire, sans réseau."""
        import contextlib
        import io
        avant = er.DOSSIER_MODELES
        er.DOSSIER_MODELES = modeles
        try:
            a = er.analyseur().parse_args(["send", str(self.dossier), modele, "--dry-run"])
            a.version = 1
            with contextlib.redirect_stderr(io.StringIO()):
                return er.construire(self.dossier, modele, a, config or er.lire_config(str(self.config_defaut)),
                                     er.lire_date(MAINTENANT))
        finally:
            er.DOSSIER_MODELES = avant

    def copie_modeles(self):
        d = self.tmp / "modeles"
        shutil.copytree(er.DOSSIER_MODELES, d, ignore=shutil.ignore_patterns("tests"))
        return d

    def test_modele_manquant_refuse(self):
        d = self.copie_modeles()
        self.assertEqual(self.construire_avec(d)["langue"], "en")                  # complet : passe
        (d / "en" / "tada.html").unlink()
        with self.assertRaises(er.Arret) as e:
            self.construire_avec(d)
        self.assertEqual(e.exception.code, er.E_USAGE)
        self.assertIn("jamais de repli vers le français", e.exception.message)
        shutil.rmtree(d / "en")
        with self.assertRaises(er.Arret):
            self.construire_avec(d, "paroles")

    def test_objet_manquant_refuse(self):
        d = self.copie_modeles()
        m = json.loads((d / "es" / "modeles.json").read_text(encoding="utf-8"))
        del m["cadeau"]
        (d / "es" / "modeles.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
        self.changer_brief(**brief_es())
        with self.assertRaises(er.Arret) as e:
            self.construire_avec(d, "cadeau")
        self.assertIn("modeles.json", e.exception.message)

    def test_langue_non_prise_en_charge_ou_inactive(self):
        self.changer_brief(langue="de")
        r = self.lancer("send", str(self.dossier), "paroles", "--dry-run")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.assertIn("« de » non prise en charge", r.stderr)
        self.changer_brief(langue="en", langue_chant="it")
        r = self.lancer("schedule", str(self.dossier), "cadeau", "--le", "auto", "--dry-run")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.changer_brief(langue_chant="en")
        r = self.lancer("--config", str(self.config(langues_actives=["fr"])), "send", str(self.dossier), "tada", "--dry-run")
        self.assertEqual(r.returncode, er.E_USAGE)
        self.assertIn("pas active", r.stderr)
        self.assertFalse((self.dossier / "emails" / "apercu" / "tada-v1.requete.json").exists())
        self.assertEqual(self.srv.requetes, [])


# --------------------------------------------------------------------------------------------------------------
# Français : rien ne change (commande v1 = commande v2 française), heure locale seulement loin de Paris
# --------------------------------------------------------------------------------------------------------------
class TestFrancaisInchange(Base):
    V2 = {"langue": "fr", "langue_chant": "fr", "racine": "/", "fuseau": "Europe/Paris", "cadeau_fuseau": "Europe/Paris"}

    def corps(self, modele, *extra, commande="send"):
        r = self.lancer(commande, str(self.dossier), modele, *extra, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads((self.dossier / f"emails/apercu/{modele}-v1.requete.json").read_text(encoding="utf-8"))["corps"], r

    def test_commande_v2_francaise_identique_a_v1(self):
        for modele, extra, commande in (("paroles", (), "send"), ("tada", (), "send"),
                                        ("cadeau", ("--le", "auto"), "schedule"), ("cadeau-parti", (), "send")):
            self.changer_brief(**{k: None for k in self.V2})
            v1, r1 = self.corps(modele, *extra, commande=commande)
            self.changer_brief(**self.V2)
            v2, r2 = self.corps(modele, *extra, commande=commande)
            self.assertEqual(v1, v2, modele)
            self.assertEqual(r1.stdout, r2.stdout, modele)
            self.assertNotIn("Langue :", r2.stdout)
        self.assertNotIn("langue", json.dumps(self.journal_ou_vide()))

    def journal_ou_vide(self):
        p = self.dossier / "emails" / "journal.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    def test_client_francais_loin_de_paris(self):
        self.changer_brief(langue="fr", racine="/", fuseau="America/Toronto")
        c, _ = self.corps("paroles")
        t = c["text"].replace(NB, " ")
        self.assertIn("Sans nouvelles de vous avant dimanche 25 octobre à 2 h 15 (heure locale, America/Toronto), soit "
                      "dimanche 25 octobre à 7 h 15 (heure de Paris), nous lançons la création", t)
        self.assertIn("arrivera au plus tard le lundi 26 octobre à 13 h 10 (heure locale, America/Toronto), soit lundi "
                      "26 octobre à 18 h 10 (heure de Paris).", t)
        self.assertEqual(c["subject"], "À valider : les paroles de la chanson de Zoé-Lou")

    def test_fonctions_francaises_inchangees(self):
        self.assertEqual(er.de("Anaïs"), "d’Anaïs")
        self.assertEqual(er.accord("Mamie & Papi", {}), "ont")
        self.assertEqual(er.signature_cadeau({"signature": "De la part de : « Mamie & Papi »"}), "Mamie & Papi")
        self.assertEqual(er.lire_modele("modeles.json", "fr"), (er.DOSSIER_MODELES / "fr" / "modeles.json").read_text(encoding="utf-8"))
        with self.assertRaises(er.Arret):
            er.lire_modele("paroles.html", "de")
        for cle, d in le.TEXTES.items():
            self.assertEqual(set(d), {"fr", "en", "es"}, cle)


class TestLiensEtDates(unittest.TestCase):
    def test_localiser_et_racine(self):
        c = {"prefixes": {"fr": "", "en": "/en", "es": "/es"}}
        self.assertEqual(le.localiser("https://tadasong.com/pages/x", "/en"), "https://tadasong.com/en/pages/x")
        self.assertEqual(le.localiser("https://tadasong.com/es/pages/x", "/en"), "https://tadasong.com/en/pages/x")
        self.assertEqual(le.localiser("https://tadasong.com/pages/x", ""), "https://tadasong.com/pages/x")
        self.assertEqual(le.localiser("https://tadasong.com", "/es"), "https://tadasong.com/es")
        self.assertEqual(le.racine_acheteur({}, c), "")                                        # commande v1
        self.assertEqual(le.racine_acheteur({"langue": "fr", "racine": "/"}, c), "")
        self.assertEqual(le.racine_acheteur({"langue": "en", "racine": "/en-us"}, c), "/en-us")
        self.assertEqual(le.racine_acheteur({"langue": "en", "racine": "//pirate.example"}, c), "/en")   # refusée
        self.assertEqual(le.langue_acheteur({}), "fr")
        self.assertIsNone(le.langue_acheteur({"langue": "de"}))
        self.assertEqual(le.langue_chanson({"langue": "en"}), "en")
        self.assertEqual(le.langue_chanson({"langue": "fr", "langue_chant": "es"}), "es")

    def test_dates_fuseau_americain(self):
        d = er.lire_date("2026-12-24T14:00:00+01:00")
        ref = er.lire_date(MAINTENANT)
        self.assertEqual(er.date_client(d, "en", "America/New_York", ref), f"Thursday, December 24 at 8:00{NB}AM (New York time)")
        self.assertEqual(er.date_client(d, "es", "America/Chicago", ref), "jueves 24 de diciembre a las 7:00 (hora de Chicago)")
        self.assertEqual(er.date_client(d, "fr", None, ref), f"jeudi 24{NB}décembre à 14{NB}h")
        self.assertEqual(er.date_et_mention(d, "fr", "Europe/Brussels", ref), f"jeudi 24{NB}décembre à 14{NB}h (heure de Paris)")
        self.assertEqual(er.date_client(d, "en", None, ref), f"Thursday, December 24 at 2:00{NB}PM (Paris time)")


# --------------------------------------------------------------------------------------------------------------
# Espace paroles (lien_paroles.py) : lien avec la racine de l'acheteur, questions dans sa langue
# --------------------------------------------------------------------------------------------------------------
class TestLienParoles(BaseLangue):
    SECRET = "secret-de-test-UNIQUEMENT-0123456789abcdefABCDEF"   # factice

    def lien(self, config):
        self.changer_brief(commande_gid="gid://shopify/Order/9100000001101", commande_id_quiz="TS-MG8K2L1Q-A1B2C3D4")
        return subprocess.run([sys.executable, str(PIPELINE / "lien_paroles.py"), "--config", str(config), "lien",
                               str(self.dossier)], env=dict(self.env, PAROLES_HMAC_SECRET=self.SECRET),
                              capture_output=True, text=True, timeout=60)

    def test_lien_avec_racine_et_langue_non_prevue(self):
        r = self.lien(self.config(espace_paroles=True))
        self.assertEqual(r.returncode, 0, r.stderr)
        lien = json.loads((self.dossier / "brief.json").read_text(encoding="utf-8"))["espace_paroles"]["lien"]
        self.assertTrue(lien.startswith("https://tadasong.com/en/pages/mes-paroles#c="), lien)
        c, _ = self.apercu("paroles", config=self.config(espace_paroles=True))         # l'email accepte ce lien
        self.assertIn(f'href="{lien}"', c["html"])
        self.changer_brief(espace_paroles={})
        r = self.lien(self.config(espace_paroles=True, espace_paroles_langues=["fr"]))
        self.assertEqual(r.returncode, 3, r.stderr)                                    # rien à faire : pas de bouton
        self.assertIn("espace_paroles_langues", r.stderr)

    def test_questions_et_modele_dans_la_langue(self):
        import lien_paroles as lp
        b = json.loads((self.dossier / "brief.json").read_text(encoding="utf-8"))
        self.assertEqual(lp.questions(self.dossier, b), ["The name will be sung “Em-ma”. Is that right?"])
        b_es = brief_es()
        self.assertEqual(lp.questions(self.dossier, b_es), ["El nombre se cantará “Lu-cí-a”. ¿Está bien?"])
        self.assertEqual(lp.questions(self.dossier, brief_fictif())[0],
                         "Les prénoms seront chantés « Zo-é-Lou », « Ma-ël ». C’est bien ainsi qu’on les prononce ?")
        conf = {"site": "https://tadasong.com", "espace_paroles": True, "espace_paroles_lien":
                "https://tadasong.com/pages/mes-paroles#c={jeton}"}
        self.assertEqual(lp.modele_lien(conf, b), "https://tadasong.com/en/pages/mes-paroles#c={jeton}")
        self.assertEqual(lp.modele_lien(conf, brief_fictif()), "https://tadasong.com/pages/mes-paroles#c={jeton}")
        self.assertEqual(lp.modele_lien(conf, dict(b, racine="/en-us")), "https://tadasong.com/en-us/pages/mes-paroles#c={jeton}")
        self.assertTrue(lp.espace_actif(conf, brief_fictif()))
        self.assertFalse(lp.espace_actif(conf, b))                      # espace_paroles_langues absent : français seul
        self.assertTrue(lp.espace_actif(dict(conf, espace_paroles_langues=["fr", "en", "es"]), b))


# --------------------------------------------------------------------------------------------------------------
# Page cadeau (page_cadeau.py) : adresse préfixée, titre d'onglet traduit, métachamp tadasong.langue
# --------------------------------------------------------------------------------------------------------------
class TestPageCadeau(BaseLangue):
    def pc(self, *args):
        return subprocess.run([sys.executable, str(PIPELINE / "page_cadeau.py"), *map(str, args)], env=self.env,
                              capture_output=True, text=True, timeout=60)

    def preparer(self, **maj):
        self.changer_brief(commande_gid="gid://shopify/Order/9100000001101", commande_id_quiz="TS-A", **maj)
        liv = self.dossier / "livraison"
        liv.mkdir(exist_ok=True)
        (liv / "clip.mp4").write_bytes(b"0" * 1000)
        (self.dossier / "paroles.pdf").write_bytes(b"%PDF-1.4 fictif")
        (self.dossier / "page_cadeau.json").write_text(json.dumps({"code": "ab12cd34ef56gh"}), encoding="utf-8")
        return self.pc("preparer", self.dossier, "--sans-audio")

    def etat(self):
        return json.loads((self.dossier / "page_cadeau.json").read_text(encoding="utf-8"))

    def parcours(self):
        """preparer -> completer -> lier -> verifier, avec des réponses Shopify fictives."""
        r = self.preparer()
        self.assertEqual(r.returncode, 0, r.stderr)
        noeuds = [{"id": "gid://shopify/Video/1", "fileStatus": "READY", "duration": 1000,
                   "sources": [{"format": "mp4", "mimeType": "video/mp4", "url": "https://x/y.mp4", "height": 1280}]},
                  {"id": "gid://shopify/GenericFile/2", "fileStatus": "READY", "mimeType": "application/pdf",
                   "originalFileSize": "15"}]
        e = self.etat()
        e["envoyes"] = [{"gid": n["id"], "role": r_, "statut": "READY"} for n, r_ in zip(noeuds, ("video", "pdf_paroles"))]
        (self.dossier / "page_cadeau.json").write_text(json.dumps(e, ensure_ascii=False), encoding="utf-8")
        (self.dossier / "f.json").write_text(json.dumps({"data": {"nodes": noeuds}}), encoding="utf-8")
        r = self.pc("completer", self.dossier, "--etat-fichiers", self.dossier / "f.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        handle = self.etat()["handle"]
        (self.dossier / "c.json").write_text(json.dumps({"data": {"pageCreate": {"page": {
            "id": "gid://shopify/Page/77", "handle": handle, "templateSuffix": "cadeau", "isPublished": True},
            "userErrors": []}}}), encoding="utf-8")
        r = self.pc("lier", self.dossier, "--page", self.dossier / "c.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        return self.etat()

    def verifier(self, etat, titre):
        mf = etat["variables"]["CreerPageCadeau"]["page"]["metafields"]
        lus = [{"key": m["key"], "value": m["value"], **({"reference": {"fileStatus": "READY", "duration": 1000, "sources": [
            {"format": "mp4", "url": "u", "height": 1}]}} if m["type"] == "file_reference" else {})}
            for m in mf if m["namespace"] == "tadasong"]
        (self.dossier / "v.json").write_text(json.dumps({"data": {"page": {
            "id": "gid://shopify/Page/77", "handle": etat["handle"], "templateSuffix": "cadeau", "isPublished": True,
            "seoHidden": {"value": "1"}, "titreSeo": {"value": titre}, "metafields": {"nodes": lus}}}},
            ensure_ascii=False), encoding="utf-8")
        return self.pc("verifier", self.dossier, "--verif", self.dossier / "v.json")

    def test_page_en_anglais(self):
        e = self.parcours()
        self.assertEqual(e["langue"], "en")
        self.assertEqual(e["url"], "https://tadasong.com/en/pages/cadeau-ab12cd34ef56gh")
        self.assertEqual(json.loads((self.dossier / "brief.json").read_text(encoding="utf-8"))["page_cadeau"]["url"],
                         "https://tadasong.com/en/pages/cadeau-ab12cd34ef56gh")
        mf = {(m["namespace"], m["key"]): m["value"] for m in e["variables"]["CreerPageCadeau"]["page"]["metafields"]}
        self.assertEqual(mf[("global", "title_tag")], "A gift is waiting for you")
        self.assertEqual(mf[("global", "description_tag")], "A song created just for you. Open your gift!")
        self.assertEqual(mf[("tadasong", "langue")], "en")
        self.assertTrue(mf[("tadasong", "paroles")].startswith("Verse 1\nEmma looks up at the sky, she’s counting"))
        self.assertIn("\n\nChorus\nEmma, Emma, the queen of all the stars", mf[("tadasong", "paroles")])
        self.assertEqual({f["alt"] for f in e["fichiers"]}, {"The song’s music video", "The lyrics"})
        self.assertEqual(self.verifier(e, "Un cadeau t’attend").returncode, 1)           # titre français : refusé
        r = self.verifier(e, "A gift is waiting for you")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_page_en_espagnol_et_langue_inconnue(self):
        self.changer_brief(**brief_es())
        (self.dossier / "paroles.txt").write_text(PAROLES_ES, encoding="utf-8")
        e = self.parcours()
        self.assertEqual(e["url"], "https://tadasong.com/es/pages/cadeau-ab12cd34ef56gh")
        mf = {(m["namespace"], m["key"]): m["value"] for m in e["variables"]["CreerPageCadeau"]["page"]["metafields"]}
        self.assertEqual(mf[("global", "title_tag")], "Un regalo te espera")
        self.assertEqual(mf[("tadasong", "titre")], "¡Lucía y las estrellas!")
        self.assertTrue(mf[("tadasong", "paroles")].startswith("Estrofa 1\nLucía mira el cielo"))
        self.assertNotIn(("tadasong", "de_la_part"), mf)                                 # cadeau anonyme
        r = self.preparer(langue_chant="de")
        self.assertEqual(r.returncode, 1)
        self.assertIn("non prise en charge", r.stderr)

    def test_page_francaise_sans_metachamp_langue(self):
        self.changer_brief(**brief_fictif(), langue=None, langue_chant=None, racine=None)
        (self.dossier / "paroles.txt").write_text(PAROLES, encoding="utf-8")
        e = self.parcours()
        self.assertNotIn("langue", e)
        self.assertEqual(e["url"], "https://tadasong.com/pages/cadeau-ab12cd34ef56gh")
        cles = [m["key"] for m in e["variables"]["CreerPageCadeau"]["page"]["metafields"]]
        self.assertNotIn("langue", cles)
        self.assertEqual(self.verifier(e, "Un cadeau t’attend").returncode, 0)

    def test_corriger_envoi_dans_un_fuseau(self):
        self.changer_brief(commande_gid="gid://shopify/Order/9100000001101")
        r = self.pc("corriger-envoi", self.dossier, "--date", "2026-11-20 08:30", "--fuseau", "America/Chicago")
        self.assertEqual(r.returncode, 0, r.stderr)
        cadeau = json.loads((self.dossier / "brief.json").read_text(encoding="utf-8"))["cadeau"]
        self.assertEqual(cadeau["envoi_iso"], "2026-11-20T08:30:00-06:00")
        self.assertIn("(America/Chicago)", cadeau["envoi_le"])
        c, _ = self.apercu("tada")
        self.assertIn(f"Emma will get it on Friday, November 20 at 8:30{NB}AM (Chicago time)", c["text"])
        self.assertEqual(self.pc("corriger-envoi", self.dossier, "--date", "2026-11-20 08:30", "--fuseau", "Mars/Base").returncode, 1)


# --------------------------------------------------------------------------------------------------------------
# PDF des paroles et pochette
# --------------------------------------------------------------------------------------------------------------
class TestPdfEtPochette(unittest.TestCase):
    def test_pdf_html_par_langue(self):
        import paroles_pdf as pp
        s = pp.lire_sections(PAROLES_ES, "es")
        self.assertEqual([x["label"] for x in s], ["Estrofa 1", "Estribillo", "Estribillo"])
        self.assertEqual([x["label"] for x in pp.lire_sections(PAROLES_EN, "en")],
                         ["Verse 1", "Chorus", "Verse 2", "Chorus", "Outro"])
        self.assertEqual([x["label"] for x in pp.lire_sections(PAROLES)],
                         ["Couplet 1", "Refrain", "Couplet 2", "Refrain", "Final"])          # français inchangé
        h = pp.construire_html("¡Lucía y las estrellas!", "Lucía", s, "", None, "es")
        self.assertIn('<html lang="es">', h)
        self.assertIn('<p class="surtitre">Una canción Tadasong</p>', h)
        self.assertIn('Una canción personalizada para <strong>Lucía</strong>', h)
        h = pp.construire_html("Emma and the stars", "Emma", pp.lire_sections(PAROLES_EN, "en"), "", None, "en")
        self.assertIn('A personalized song for <strong>Emma</strong>', h)
        self.assertIn('>A Tadasong song</p>', h)
        h = pp.construire_html("Le roi", "Théo", pp.lire_sections(PAROLES))
        self.assertIn('<html lang="fr">', h)
        self.assertIn('<p class="surtitre">Une chanson Tadasong</p>', h)
        self.assertIn('Chanson personnalisée pour <strong>Théo</strong>', h)

    def test_sous_titre_de_la_pochette(self):
        self.assertEqual(le.texte("pochette_sous_titre", "fr", prenom="Théo"), "Chanson personnalisée pour Théo")
        self.assertEqual(le.texte("pochette_sous_titre", "en", prenom="Emma"), "A personalized song for Emma")
        self.assertEqual(le.texte("pochette_sous_titre", "es", prenom="Lucía"), "Una canción personalizada para Lucía")
        with self.assertRaises(KeyError):
            le.texte("pochette_sous_titre", "de", prenom="X")

    def test_pochette_depuis_le_dossier(self):
        try:
            from PIL import Image
            import make_cover  # noqa: F401  (police trouvée : Mac, TADASONG_POLICE ou pipeline/polices/)
        except (ImportError, SystemExit):
            self.skipTest("Pillow ou police absents")
        tmp = Path(tempfile.mkdtemp(prefix="tds-pochette-"))
        try:
            Image.new("RGB", (400, 400), (90, 60, 160)).save(tmp / "cover.png")
            (tmp / "brief.json").write_text(json.dumps(brief_es()), encoding="utf-8")
            r = subprocess.run([sys.executable, str(PIPELINE / "make_cover.py"), "--dossier", str(tmp)],
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((tmp / "cover_titled.png").exists())
            r = subprocess.run([sys.executable, str(PIPELINE / "make_cover.py"), "--dossier", str(tmp), "--langue", "de",
                                "--sortie", str(tmp / "x.png")], capture_output=True, text=True, timeout=120)
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse((tmp / "x.png").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
