#!/usr/bin/env python3
"""Emails Tadasong envoyés par Resend (paroles, paroles modifiées, « Ta-da ! », cadeau, cadeau parti).

Python 3 standard, aucune dépendance. Le texte des emails est dans pipeline/emails/ (modèles HTML + texte brut).
Mise en place (compte, domaine, DNS chez OVH, clé) : boutique/RESEND.md.

Commandes (le dossier est celui de la chanson : commandes/1001, commandes/1001-2…) :
  verifier [--reseau]                       clé présente et protégée (droits 600), réglages remplis ; sans réseau
                                            (--reseau : une requête GET /domains dit si Resend accepte la clé)
  send       <dossier> <modèle>             envoi immédiat
  schedule   <dossier> <modèle> --le DATE   envoi programmé (au plus 30 jours à l'avance ; --le auto = date du cadeau)
  reschedule <dossier> <modèle> --le DATE   nouvelle date pour un email programmé (+ l'email lié : cadeau -> cadeau-parti)
  cancel     <dossier> <modèle> --oui       annule un email programmé (définitif : il ne pourra plus être reprogrammé)
  status     <dossier> [<modèle>]           état chez Resend, noté dans le journal

Modèles : paroles (E2) · paroles-modifiees (E2b) · tada (E3) · cadeau (E4, au destinataire) · cadeau-parti (E5)
(numérotation de la mission « emails » ; correspondance avec recherche/process-apres-achat.md §2.4 : RESEND.md §0)

Langues (04/10/2026) : modèles dans pipeline/emails/fr/, en/, es/ (mêmes fichiers, mêmes variables). E2, E2b, E3, E5 dans
la langue de l'acheteur (brief.json → langue), E4 dans celle de la chanson (brief.json → langue_chant) ; commande sans ces
champs : français, exactement comme avant. Langue inconnue, absente de config.json → langues_actives, ou modèle manquant :
refus (code 1), jamais de repli vers le français. Heures montrées dans le fuseau du client (brief.json → fuseau, cadeau :
cadeau_fuseau) ; liens vers le site avec brief.json → racine (« /en »…), page cadeau avec le préfixe de la langue de la
chanson (config.json → prefixes). Les textes pour la personne (sorties, journal, récap) restent en français, heure de Paris.

Toujours commencer par --dry-run : rien n'est envoyé, la requête exacte (sans la clé) et les aperçus HTML / texte
sont écrits dans <dossier>/emails/apercu/. L'envoi réel qui suit reprend l'heure limite de l'aperçu (si l'envoi a
lieu dans le quart d'heure) ; sinon il la recalcule et le dit.
Cloud (« noter avant d'envoyer », boutique/ROUTINE-CLOUD.md §4.8) : --dry-run, puis --preparer (note « en_cours » et la
requête exacte dans le journal, sans rien envoyer), puis « dossier_shopify.py ranger », puis la même commande sans option
(elle envoie exactement la requête préparée), puis « ranger ». Avec TADASONG_CLOUD=1, un envoi réel est REFUSÉ (code 1,
rien ne part) tant que l'envoi « en_cours » n'est pas exactement celui rangé dans Shopify. Sur le Mac, rien ne change.

Email cadeau : un seul canal (config.json → canal_cadeau, « resend » par défaut, décision TADASONG.md §13). Si la
tâche Mechanic (plan B) est active, mettez « mechanic » : le script refuse alors cadeau / cadeau-parti. Passez les
étiquettes Shopify de la commande avec --etiquettes (ou brief.json → etiquettes) : cadeau-envoye / cadeau-annule bloquent.

Clé : variable RESEND_API_KEY, sinon fichier ~/.tadasong/resend.env (droits 600 obligatoires). La clé n'est jamais
affichée ni écrite ailleurs. Une 2e clé facultative, RESEND_API_KEY_GESTION (« Full access »), sert à status /
reschedule / cancel : une clé « Sending access » ne peut qu'envoyer.
Cloud (boutique/ROUTINE-CLOUD.md §8.1) : RESEND_API_KEY=proxy = la clé est ajoutée par le proxy d'Anthropic ; le script
n'envoie alors aucun en-tête Authorization. « verifier --reseau » contrôle la clé auprès de Resend (GET /domains).

Journal : <dossier>/emails/journal.json (id Resend, modèle, version, dates) + copie de chaque email envoyé.

Espace paroles (boutique/ESPACE-PAROLES.md) : si config.json → espace_paroles = true, E2 / E2b portent le bouton
« Lire et valider mes paroles » vers brief.json → espace_paroles.lien (fait par pipeline/lien_paroles.py) ; l'envoi réel
est refusé sans ce lien. false = pas de bouton : le client valide en répondant OK.

Codes de sortie : 0 fait · 1 commande ou données incorrectes · 2 clé absente, mal protégée ou refusée ·
3 date refusée (passé, plus de 30 jours, heure ambiguë) · 4 refus de Resend (4xx) · 5 quota ou limite atteints (429) ·
6 Resend ou réseau indisponible (5xx, coupure, redirection, réponse illisible) : l'email est peut-être parti, relancer
la même commande renvoie exactement la même requête · 7 déjà fait (rien n'a été renvoyé) · 8 erreur inattendue (bug)

Exemples :
  python3 pipeline/email_resend.py send commandes/1001 paroles --dry-run
  python3 pipeline/email_resend.py send commandes/1001 paroles --question "Papy Jo : c'est bien ainsi que Théo l'appelle ?"
  python3 pipeline/email_resend.py send commandes/1001 paroles-modifiees --changements "Mamie Jo au lieu de Mamie Josette"
  python3 pipeline/email_resend.py send commandes/1001 tada
  python3 pipeline/email_resend.py schedule commandes/1001 cadeau --le auto
  python3 pipeline/email_resend.py schedule commandes/1001 cadeau-parti --le auto
  python3 pipeline/email_resend.py reschedule commandes/1001 cadeau --le 2026-12-25T09:00
  python3 pipeline/email_resend.py send commandes/1001 paroles --a moi@exemple.fr       (test envoyé à soi-même)
"""
from __future__ import annotations

import argparse
import base64
import fcntl
import hashlib
import html
import json
import os
import re
import sys
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from zoneinfo import ZoneInfo

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from paroles_pdf import lire_sections, marquer_reprises, suspects, typo  # noqa: E402
import langues  # noqa: E402
import langues_emails as le  # noqa: E402

# Modèles par langue : emails/fr/, emails/en/, emails/es/ (mêmes noms de fichiers, mêmes variables). La langue vient de
# brief.json : « langue » pour les emails à l'acheteur, « langue_chant » pour l'email cadeau (E4) ; sans ces champs
# (questionnaire v1), « fr ». Un modèle absent ARRÊTE tout : jamais de repli silencieux vers le français.
# Le récapitulatif de la routine (recap.html / recap.txt, à la racine) reste en français.
DOSSIER_MODELES = ICI / "emails"
USER_AGENT = "tadasong-pipeline/1.0"          # obligatoire chez Resend (sinon 403)
API_DEFAUT = "https://api.resend.com"
HOTE_API = "api.resend.com"                     # seul hôte accepté (en https), à part un faux serveur local
HOTES_LOCAUX = ("127.0.0.1", "localhost", "::1")
UTC = timezone.utc
PARIS = ZoneInfo("Europe/Paris")
FUSEAUX_COMME_PARIS = {"Europe/Paris", "Europe/Brussels", "Europe/Luxembourg", "Europe/Monaco", "Europe/Zurich",
                       "Europe/Vaduz", "Europe/Berlin", "Europe/Amsterdam", "Europe/Madrid", "Europe/Rome"}
MAX_AVANCE = timedelta(days=30) - timedelta(hours=1)   # Resend : 30 jours max ; 1 h de marge (horloges)
MIN_AVANCE = timedelta(minutes=2)
FENETRE_DEFAUT_H = 12
TOLERANCE_APERCU = timedelta(minutes=15)   # heure limite de l'aperçu reprise si l'envoi suit dans le quart d'heure
ATTENTE_MAX_S = 10.0

OK, E_USAGE, E_CLE, E_DATE, E_REFUS, E_QUOTA, E_SERVEUR, E_DEJA, E_BUG = 0, 1, 2, 3, 4, 5, 6, 7, 8

MODELES = {
    # nom : (numéro de la mission « emails », destinataire, modèle lié à suivre en cas de reprogrammation / annulation)
    # (≠ process-apres-achat.md §2.4, où E3 = rappel « plus que 6 h », E4 = Ta-da, E5 = cadeau, E6 = parti)
    "paroles": ("E2", "acheteur", None),
    "paroles-modifiees": ("E2b", "acheteur", None),
    "tada": ("E3", "acheteur", None),
    "cadeau": ("E4", "destinataire", "cadeau-parti"),
    "cadeau-parti": ("E5", "acheteur", None),
}
# Fichiers que chaque dossier de langue (emails/fr, emails/en, emails/es) doit avoir
FICHIERS_MODELES = ["modeles.json", "_base.html", "_base.txt"] + [f"{m}.{x}" for m in MODELES for x in ("html", "txt")]
ALIAS = {"e2": "paroles", "e2b": "paroles-modifiees", "e3": "tada", "e4": "cadeau", "e5": "cadeau-parti",
         "paroles-modifiées": "paroles-modifiees", "ta-da": "tada"}

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
        "novembre", "décembre"]
# adresse en ASCII (le domaine avec accents est d'abord converti en « xn-- » par adresse_email)
EMAIL_RE = re.compile(r"^[A-Za-z0-9!#$%&'*+/=?^_`{|}~.-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.(?:[A-Za-z]{2,}|xn--[A-Za-z0-9-]+)$")
CLE_RE = re.compile(r"^re_[A-Za-z0-9_-]{8,200}$")
PROXY = "proxy"      # RESEND_API_KEY=proxy : la clé est ajoutée par le proxy d'Anthropic (routine cloud), pas par le script
ETIQUETTES_DEJA = ("cadeau-envoye", "cadeau-test-envoye")   # posées par Mechanic quand IL a envoyé le cadeau
ETATS_FR = {
    "scheduled": "programmé", "queued": "en file d’attente", "sent": "envoyé", "delivered": "remis",
    "delivery_delayed": "remise retardée (Resend réessaie)", "bounced": "rejeté (adresse invalide ?)",
    "complained": "signalé comme indésirable", "failed": "échec d’envoi", "suppressed": "bloqué (liste de suppression)",
    "canceled": "annulé", "opened": "ouvert", "clicked": "lien cliqué",
}
ERREURS_FR = {
    "validation_error": "un champ de la requête est refusé",
    "missing_required_field": "un champ obligatoire manque",
    "invalid_idempotency_key": "clé anti-doublon invalide",
    "invalid_idempotent_request": "cette clé anti-doublon a déjà servi dans les dernières 24 h avec un contenu différent",
    "concurrent_idempotent_requests": "une autre requête avec la même clé anti-doublon est en cours",
    "missing_api_key": "clé API absente",
    "restricted_api_key": "cette clé ne permet que l’envoi, ou elle n’est plus active",
    "invalid_api_key": "clé API invalide",
    "suspended_api_key": "clé API suspendue",
    "not_found": "introuvable",
    "rate_limit_exceeded": "trop de requêtes par seconde",
    "daily_quota_exceeded": "quota du jour atteint (100 emails/jour en offre gratuite ; remise à zéro à minuit UTC, soit 1 h du matin à Paris en hiver, 2 h en été)",
    "monthly_quota_exceeded": "quota du mois atteint (3 000 emails/mois en offre gratuite)",
    "application_error": "erreur interne chez Resend",
    "service_unavailable": "Resend est momentanément indisponible",
    "resource_locked": "l’email est en cours de modification par une autre requête",
}
SECRETS: list = []   # clés chargées : masquées dans tout ce qui est affiché ou écrit


# ----------------------------------------------------------------------------------------------------------
# Messages, erreurs
# ----------------------------------------------------------------------------------------------------------
class Arret(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


def masquer(texte):
    t = str(texte)
    for s in SECRETS:
        if s:
            t = t.replace(s, "re_***")
    return t


def dire(*morceaux):
    print(masquer(" ".join(str(m) for m in morceaux)), file=sys.stderr)


def sortie(*morceaux):
    print(masquer(" ".join(str(m) for m in morceaux)))


# ----------------------------------------------------------------------------------------------------------
# Dates
# ----------------------------------------------------------------------------------------------------------
def maintenant():
    """Heure actuelle (UTC). TADASONG_MAINTENANT=2026-10-24T20:00:00+02:00 la fixe pour les tests."""
    force = os.environ.get("TADASONG_MAINTENANT")
    if force:
        d = datetime.fromisoformat(force.replace("Z", "+00:00"))
        if d.tzinfo is None:
            raise Arret(E_USAGE, "TADASONG_MAINTENANT doit préciser le décalage horaire (ex. +02:00)")
        return d.astimezone(UTC)
    return datetime.now(UTC)


def localiser(naif, zone=PARIS):
    """Heure « murale » sans décalage -> instant précis. Refuse les heures inexistantes ou ambiguës (changement d'heure)."""
    a = naif.replace(tzinfo=zone, fold=0)
    b = naif.replace(tzinfo=zone, fold=1)
    if a.astimezone(UTC).astimezone(zone).replace(tzinfo=None) != naif:
        raise Arret(E_DATE, f"{naif:%d/%m/%Y %H:%M} n’existe pas (passage à l’heure d’été, les horloges sautent "
                            f"de 2 h à 3 h) : choisissez une autre heure.")
    if a.utcoffset() != b.utcoffset():
        raise Arret(E_DATE, f"{naif:%d/%m/%Y %H:%M} existe deux fois cette nuit-là (passage à l’heure d’hiver) : "
                            f"précisez le décalage, par exemple {naif:%Y-%m-%dT%H:%M}+02:00 (1re fois) ou +01:00 (2e fois).")
    return a


def lire_date(texte, quoi="date"):
    t = (texte or "").strip()
    if not t:
        raise Arret(E_USAGE, f"{quoi} vide")
    t = t.replace(" ", "T", 1) if re.match(r"^\d{4}-\d{2}-\d{2} \d", t) else t
    try:
        d = datetime.fromisoformat(t.replace("Z", "+00:00"))
    except ValueError:
        raise Arret(E_USAGE, f"{quoi} illisible : « {t} ». Format attendu : 2026-12-24T08:00 (heure de Paris) "
                             f"ou 2026-12-24T08:00:00+01:00.")
    if d.tzinfo is None:
        d = localiser(d)
    return d.astimezone(UTC)


def heure_fr(d):
    return f"{d.hour} h" if d.minute == 0 else f"{d.hour} h {d.minute:02d}"


def date_fr(instant, zone=PARIS, heure=True, ref=None):
    """mardi 24 décembre à 8 h (année ajoutée si ce n'est pas l'année en cours)."""
    d = instant.astimezone(zone)
    ref = (ref or maintenant()).astimezone(zone)
    jour = "1er" if d.day == 1 else str(d.day)
    t = f"{JOURS[d.weekday()]} {jour} {MOIS[d.month - 1]}"
    if d.year != ref.year:
        t += f" {d.year}"
    if heure:
        t += f" à {heure_fr(d)}"
    return t


def plafond_quart(d):
    secondes = int(d.timestamp())
    q = 15 * 60
    return datetime.fromtimestamp(-(-secondes // q) * q, UTC)


def iso_resend(d):
    return d.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def iso_paris(d):
    return d.astimezone(PARIS).isoformat(timespec="seconds")


def controler_programmation(quand, now):
    if quand < now + MIN_AVANCE:
        raise Arret(E_DATE, f"date dans le passé (ou dans moins de 2 minutes) : {date_fr(quand, ref=now)} (heure de Paris). "
                            f"Pour envoyer tout de suite, utilisez « send ».")
    if quand > now + MAX_AVANCE:
        des = quand - MAX_AVANCE
        raise Arret(E_DATE, f"date à plus de 30 jours ({date_fr(quand, ref=now)}, heure de Paris) : Resend ne programme "
                            f"pas si loin. À programmer lors d’un passage à partir du {date_fr(des, ref=now)}.")


def zone_du_libelle(libelle):
    m = re.search(r"\(([A-Za-z]+(?:/[A-Za-z0-9_+-]+)+)\)", libelle or "")
    if m:
        try:
            return ZoneInfo(m.group(1))
        except Exception:
            pass
    return PARIS


def precision_zone(zone):
    nom = getattr(zone, "key", "Europe/Paris")
    return "heure de Paris" if nom in FUSEAUX_COMME_PARIS else f"heure locale, {nom}"


# ----------------------------------------------------------------------------------------------------------
# Réglages, clé
# ----------------------------------------------------------------------------------------------------------
def lire_config(chemin):
    p = Path(chemin) if chemin else DOSSIER_MODELES / "config.json"
    try:
        c = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Arret(E_USAGE, f"réglages introuvables : {p}")
    except json.JSONDecodeError as e:
        raise Arret(E_USAGE, f"réglages illisibles ({p}) : {e}")
    c = {k: v for k, v in c.items() if not k.startswith("_")}
    c.setdefault("api", API_DEFAUT)
    c.setdefault("fuseau", "Europe/Paris")
    c.setdefault("fenetre_relecture_heures", FENETRE_DEFAUT_H)
    c.setdefault("delai_livraison_heures", 48)
    c.setdefault("delai_express_heures", 24)
    c.setdefault("canal_cadeau", "resend")
    c.setdefault("espace_paroles", False)          # bouton « Lire et valider mes paroles » (boutique/ESPACE-PAROLES.md)
    c["api"] = os.environ.get("RESEND_API_URL") or c["api"]
    u = urlsplit(c["api"])
    # la clé ne part que vers Resend (ou un faux serveur local pour les tests) : jamais vers un autre hôte
    if not ((u.scheme == "https" and u.hostname == HOTE_API) or (u.scheme in ("http", "https") and u.hostname in HOTES_LOCAUX)):
        raise Arret(E_USAGE, f"adresse de l’API refusée : seule https://{HOTE_API} est acceptée (http://127.0.0.1 pour un "
                             f"faux serveur local de test)")
    if c["canal_cadeau"] not in ("resend", "mechanic"):
        raise Arret(E_USAGE, "config.json → canal_cadeau : « resend » ou « mechanic »")
    if c.get("logo_url") and not str(c["logo_url"]).startswith("https://"):
        raise Arret(E_USAGE, "logo_url doit commencer par https:// (ou rester vide : logo en texte)")
    try:                                            # langues_actives, prefixes, espace_paroles_langues (facultatifs)
        le.langues_actives(c), le.prefixes(c), le.espace_paroles_langues(c)
    except ValueError as e:
        raise Arret(E_USAGE, str(e))
    return c


def controler_config_envoi(c):
    pb = []
    exp = c.get("expediteur", "")
    m = re.match(r"^(?:[^<>]+<([^<>]+)>|([^<>\s]+))$", exp.strip())
    adresse = (m.group(1) or m.group(2)) if m else ""
    if not EMAIL_RE.match(adresse or "") or "A_REMPLIR" in exp:
        pb.append("« expediteur » (ex. Tadasong <bonjour@mail.tadasong.com>)")
    if not EMAIL_RE.match(c.get("repondre_a", "") or ""):
        pb.append("« repondre_a » (l’adresse qui reçoit les réponses des clients)")
    if not str(c.get("site", "")).startswith("https://"):
        pb.append("« site » (https://tadasong.com)")
    if pb:
        raise Arret(E_USAGE, "réglages à compléter dans pipeline/emails/config.json : " + ", ".join(pb))


def fichier_cle():
    return Path(os.path.expanduser("~")) / ".tadasong" / "resend.env"


def lire_fichier_cle(p):
    try:
        st = os.lstat(p)
    except FileNotFoundError:
        return {}
    if os.path.islink(p):
        raise Arret(E_CLE, f"{p} est un lien : remplacez-le par un vrai fichier (voir boutique/RESEND.md).")
    if st.st_uid != os.getuid():
        raise Arret(E_CLE, f"{p} n’appartient pas à votre utilisateur : refusé.")
    if st.st_mode & 0o077:
        raise Arret(E_CLE, f"{p} est lisible par d’autres comptes (droits {oct(st.st_mode & 0o777)[2:]}) : "
                           f"tapez « chmod 600 {p} » puis relancez.")
    dossier = p.parent
    if os.stat(dossier).st_mode & 0o022:
        dire(f"Attention : le dossier {dossier} est modifiable par d’autres comptes. Conseil : chmod 700 {dossier}")
    valeurs = {}
    for ligne in p.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        if ligne.startswith("export "):
            ligne = ligne[7:].strip()
        if "=" not in ligne:
            continue
        k, v = ligne.split("=", 1)
        valeurs[k.strip()] = v.strip().strip("'\"")
    return valeurs


def charger_cle(usage):
    """usage = 'envoi' (send, schedule) ou 'gestion' (status, reschedule, cancel). Ne renvoie jamais la clé à l'écran."""
    env = {k: os.environ.get(k, "") for k in ("RESEND_API_KEY", "RESEND_API_KEY_GESTION")}
    voulue = "RESEND_API_KEY_GESTION" if usage == "gestion" else "RESEND_API_KEY"
    if not env[voulue]:          # le fichier n'est lu (et contrôlé) que si la variable voulue manque
        fic = lire_fichier_cle(fichier_cle())
        for k in env:
            env[k] = env[k] or fic.get(k, "")
    for v in env.values():
        if v and v != PROXY:
            SECRETS.append(v)
    if usage == "gestion":
        cle = env["RESEND_API_KEY_GESTION"] or env["RESEND_API_KEY"]
    else:
        cle = env["RESEND_API_KEY"] or env["RESEND_API_KEY_GESTION"]
    if not cle:
        raise Arret(E_CLE, f"aucune clé Resend : ni variable RESEND_API_KEY, ni fichier {fichier_cle()} "
                           f"(mise en place : boutique/RESEND.md §5). Pour tester sans clé : --dry-run.")
    if cle == PROXY:            # cloud : aucune clé ici, le proxy d'Anthropic l'ajoute à la requête
        return cle, bool(env["RESEND_API_KEY_GESTION"]) and env["RESEND_API_KEY_GESTION"] != PROXY
    if not CLE_RE.match(cle):
        raise Arret(E_CLE, "la clé trouvée ne ressemble pas à une clé Resend (elle doit commencer par re_) : "
                           "recopiez-la (boutique/RESEND.md §5).")
    return cle, bool(env["RESEND_API_KEY_GESTION"])


# ----------------------------------------------------------------------------------------------------------
# Appels à Resend
# ----------------------------------------------------------------------------------------------------------
def attendre(s):
    plafond = float(os.environ.get("TADASONG_ATTENTE_MAX", ATTENTE_MAX_S))
    time.sleep(max(0.0, min(s, plafond)))


class _SansRedirection(urllib.request.HTTPRedirectHandler):
    """Une redirection (3xx) n'est jamais suivie : urllib recopierait l'en-tête Authorization (la clé) vers l'autre
    adresse, et transformerait le POST en GET."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, f"redirection refusée ({msg})", headers, fp)


OUVREUR = urllib.request.build_opener(_SansRedirection)


def lire_reponse(brut):
    try:
        rep = json.loads(brut.decode("utf-8")) if brut else {}
    except (ValueError, UnicodeDecodeError):
        rep = None
    if not isinstance(rep, dict):
        raise Arret(E_SERVEUR, "Resend a répondu, mais la réponse est illisible (pas du JSON : proxy, Wi-Fi public ?). "
                               "L’email est peut-être parti : regardez dans resend.com → Emails. Relancer la même "
                               "commande renvoie exactement la même requête (pas de double envoi pendant 24 h).")
    return rep


def appeler(config, methode, chemin, cle, corps=None, idem=None, essais=3):
    url = config["api"].rstrip("/") + chemin
    donnees = json.dumps(corps, ensure_ascii=False).encode("utf-8") if corps is not None else None
    entetes = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if cle != PROXY:            # en mode proxy, c'est le proxy d'Anthropic qui ajoute « Authorization »
        entetes["Authorization"] = f"Bearer {cle}"
    if donnees is not None:
        entetes["Content-Type"] = "application/json"
    if idem:
        entetes["Idempotency-Key"] = idem
    derniere = None
    for essai in range(1, essais + 1):
        req = urllib.request.Request(url, data=donnees, method=methode, headers=entetes)
        try:
            with OUVREUR.open(req, timeout=30) as r:
                brut = r.read()
            return lire_reponse(brut)
        except urllib.error.HTTPError as e:
            brut = e.read()
            try:
                rep = json.loads(brut.decode("utf-8")) if brut else {}
            except (ValueError, UnicodeDecodeError):
                rep = {"message": brut[:200].decode("utf-8", "replace")}
            if isinstance(rep.get("error"), dict):     # au cas où l'enveloppe change
                rep = rep["error"]
            nom = str(rep.get("name") or rep.get("code") or "")
            message = str(rep.get("message") or "")
            derniere = (e.code, nom, message)
            if essai < essais:
                if e.code == 429 and nom not in ("daily_quota_exceeded", "monthly_quota_exceeded"):
                    try:
                        pause = float(e.headers.get("retry-after") or 1)
                    except ValueError:
                        pause = 1.0
                    dire(f"Resend : trop de requêtes, nouvel essai dans {min(pause, ATTENTE_MAX_S):.0f} s…")
                    attendre(pause)
                    continue
                if e.code >= 500 or (e.code == 409 and nom in ("concurrent_idempotent_requests", "resource_locked")):
                    dire(f"Resend : erreur {e.code}, nouvel essai ({essai + 1}/{essais})…")
                    attendre(2 ** essai)
                    continue
            raise erreur_api(e.code, nom, message, chemin)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            derniere = (0, "reseau", str(getattr(e, "reason", e)))
            if essai < essais:
                dire(f"Réseau : {derniere[2]} — nouvel essai ({essai + 1}/{essais})…")
                attendre(2 ** essai)
                continue
            raise Arret(E_SERVEUR, f"Resend injoignable ({derniere[2]}). Rien n’a été perdu : relancez la même "
                                   f"commande plus tard (la clé anti-doublon évite un double envoi).")
    code, nom, message = derniere
    raise erreur_api(code, nom, message, chemin)


def erreur_api(code, nom, message, chemin):
    fr = ERREURS_FR.get(nom, "")
    if 300 <= code < 400:
        return Arret(E_SERVEUR, f"Resend a répondu par une redirection ({code}) : refusée, la clé n’est jamais envoyée "
                                f"ailleurs. Vérifiez la connexion (Wi-Fi public, proxy, VPN) puis relancez la même commande "
                                f"(même requête, pas de double envoi).")
    detail = f"Resend a répondu {code} {nom}" + (f" ({fr})" if fr else "") + (f" : {message}" if message else "")
    if code == 409 and nom in ("concurrent_idempotent_requests", "resource_locked"):
        # une requête identique est EN COURS chez Resend : l'email part peut-être -> reprise à l'identique, jamais
        # une « version suivante »
        return Arret(E_SERVEUR, detail + ".\n→ Une requête identique est en cours de traitement chez Resend (l’email "
                                         "part peut-être). Relancez la même commande dans quelques minutes : elle "
                                         "renverra exactement la même requête, sans double envoi.")
    if code == 403 and nom == "restricted_api_key":
        return Arret(E_CLE, detail + ".\n→ Cette clé n’est plus active : créez-en une nouvelle (boutique/RESEND.md §5). "
                                     "Attention : les emails programmés avec une clé supprimée ne partent pas.")
    if code == 401 and nom == "restricted_api_key":
        return Arret(E_CLE, detail + ".\n→ Une clé « Sending access » ne peut qu’envoyer. L’état des emails se lit "
                                     "dans resend.com → Emails ; ou ajoutez RESEND_API_KEY_GESTION (clé « Full "
                                     "access ») dans ~/.tadasong/resend.env (boutique/RESEND.md §5).")
    if (code in (401, 403) and nom in ("missing_api_key", "invalid_api_key", "suspended_api_key", "")) or \
            (code in (400, 401, 403) and "api key" in message.lower()):
        return Arret(E_CLE, detail + ".\n→ Vérifiez la clé (boutique/RESEND.md §5).")
    if code == 403 and "verify" in message.lower():
        return Arret(E_REFUS, detail + ".\n→ Le domaine d’envoi n’est pas encore vérifié chez Resend, ou "
                                       "« expediteur » n’utilise pas ce domaine (boutique/RESEND.md §3–4).")
    if code == 409 and nom == "invalid_idempotent_request":
        return Arret(E_REFUS, detail + ".\n→ Cet email a déjà été envoyé avec un autre contenu. Pour envoyer une "
                                       "nouvelle version : --version suivante.")
    if code == 404:
        return Arret(E_REFUS, detail + ".\n→ Email inconnu de Resend (mauvais identifiant, ou plus de 30 jours : "
                                       "Resend ne garde rien au-delà).")
    if code == 429:
        return Arret(E_QUOTA, detail + ".")
    if code >= 500:
        return Arret(E_SERVEUR, detail + ". Relancez plus tard (rien ne partira en double).")
    return Arret(E_REFUS, detail + ".")


# ----------------------------------------------------------------------------------------------------------
# Modèles
# ----------------------------------------------------------------------------------------------------------
_SI = re.compile(r"\{%\s*if\s+(not\s+)?([a-z_][a-z0-9_]*)\s*%\}((?:(?!\{%\s*if\b).)*?)"
                 r"(?:\{%\s*else\s*%\}((?:(?!\{%\s*if\b).)*?))?\{%\s*endif\s*%\}", re.S)
_VAR = re.compile(r"\{\{\{\s*([a-z_][a-z0-9_]*)\s*\}\}\}|\{\{\s*([a-z_][a-z0-9_]*)\s*\}\}")
_COMMENTAIRE = re.compile(r"\{#.*?#\}", re.S)


def vrai(v):
    return v not in (None, "", False, [], {}, 0)


def rendre(modele, variables, en_html, nom="?"):
    """{{ x }} = valeur échappée en HTML · {{{ x }}} = bloc HTML déjà construit (échappé à l'intérieur) ·
    {% if x %}…{% else %}…{% endif %} · {# commentaire #}. Une variable inconnue arrête tout (jamais de « {{ prenom }} » envoyé)."""
    t = _COMMENTAIRE.sub("", modele)

    def si(m):
        nie, cle, alors, sinon = m.group(1), m.group(2), m.group(3), m.group(4) or ""
        if cle not in variables:
            raise Arret(E_USAGE, f"modèle {nom} : condition sur une variable inconnue « {cle} »")
        ok = vrai(variables[cle])
        return alors if ok != bool(nie) else sinon

    while True:
        nouveau = _SI.sub(si, t)
        if nouveau == t:
            break
        t = nouveau
    if "{%" in t:
        raise Arret(E_USAGE, f"modèle {nom} : balise {{% … %}} mal fermée")

    def var(m):
        brut, cle = (m.group(1), None) if m.group(1) else (None, m.group(2))
        k = brut or cle
        if k not in variables:
            raise Arret(E_USAGE, f"modèle {nom} : variable inconnue « {k} »")
        v = variables[k]
        v = "" if v is None else str(v)
        if brut or not en_html:
            return v
        return html.escape(v, quote=True)

    return _VAR.sub(var, t)  # un seul passage : une valeur insérée n'est jamais relue comme du modèle


def lire_modele(nom, langue=None):
    """Modèle de pipeline/emails/<langue>/ (langue None : racine de pipeline/emails/, pour le récap en français).
    Introuvable : arrêt (code 1), JAMAIS de repli vers le français : l'email n'est pas envoyé."""
    if langue is not None and langue not in langues.LANGUES:
        raise Arret(E_USAGE, f"langue « {langue} » sans modèles d’email : rien n’est envoyé")
    p = (DOSSIER_MODELES / langue / nom) if langue else (DOSSIER_MODELES / nom)
    if not p.exists():
        raise Arret(E_USAGE, f"modèle introuvable : {p}" + (f" (langue « {langue} » : rien n’est envoyé, jamais de "
                                                              f"repli vers le français)" if langue else ""))
    return p.read_text(encoding="utf-8")


def esc(v):
    return html.escape("" if v is None else str(v), quote=True)


def nl2br(v):
    return "<br>".join(esc(l) for l in str(v or "").replace("\r\n", "\n").replace("\r", "\n").split("\n"))


def insecables(t):
    """Espaces insécables avant ! ? ; : » et après « (pas de ponctuation orpheline en début de ligne sur téléphone).
    L'espace fine insécable (U+202F, mise par paroles_pdf.typo) devient une insécable normale : certaines polices
    d'Outlook / Windows ne l'ont pas."""
    t = t.replace(" ", " ")
    t = re.sub(r" ([!?;:»])", " \\1", t)
    return re.sub(r"« ", "« ", t)


def insecables_l(t, langue="fr"):
    """insecables() en français (inchangé) ; en anglais et en espagnol, rien avant la ponctuation (langues.insecables)."""
    return insecables(t) if langue == "fr" else langues.insecables(t, langue)


def typo_l(t, remplacements, langue="fr"):
    """paroles_pdf.typo en français (inchangé) ; guillemets “ ” et ponctuation collée en anglais et en espagnol."""
    return typo(t, remplacements) if langue == "fr" else langues.typo(t, remplacements, langue)


def propre(v, limite=None):
    t = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", str(v or "")).strip()
    return t[:limite] if limite else t


def une_ligne(v, limite=200):
    return re.sub(r"\s+", " ", propre(v)).strip()[:limite]


# ----------------------------------------------------------------------------------------------------------
# Blocs construits ici (paroles, questions, téléchargements)
# ----------------------------------------------------------------------------------------------------------
SANS = "Figtree,Arial,Helvetica,sans-serif"
SERIF = "'Bodoni Moda',Georgia,'Times New Roman',Times,serif"
LIVRET = "Georgia,'Times New Roman',Times,serif"
ENCRE, PRUNE, DOUX, LILAS, CREME, OR = "#241330", "#45185A", "#6B5A78", "#EFEAFB", "#FBF5EC", "#EDB445"


def sections_paroles(dossier, brief, langue="fr", langue_chant="fr"):
    """Strophes de paroles.txt pour l'email : titres de strophes dans la langue de l'email (langue), typographie dans
    la langue des paroles (langue_chant). Français : comme avant."""
    p = dossier / "paroles.txt"
    if not p.exists():
        raise Arret(E_USAGE, f"paroles introuvables : {p}")
    remplacements = dict(brief.get("remplacements_pdf") or {})
    prenom = brief.get("prenom") or ""
    if brief.get("prenom_suno") and brief["prenom_suno"] != prenom:
        remplacements.setdefault(brief["prenom_suno"], prenom)
    sections = lire_sections(p.read_text(encoding="utf-8"), langue)
    if not sections:
        raise Arret(E_USAGE, f"aucune parole lue dans {p}")
    textes = [v[0] for s in sections for v in s["vers"] if v]
    restes = suspects(textes, remplacements)
    for mot in restes:
        dire(f"  ! « {mot} » ressemble à un prénom écrit avec tiret pour Suno : ajoutez-le à remplacements_pdf "
             f"dans brief.json (sinon le client le lira tel quel).")
    for s in sections:
        s["vers"] = [None if v is None else (insecables_l(typo_l(v[0], remplacements, langue_chant), langue_chant), v[1])
                     for v in s["vers"]]
    if not brief.get("email_paroles_complet"):
        marquer_reprises(sections)
    return sections, remplacements


def bloc_paroles(titre, sections, langue="fr"):
    og, fg = ("« ", " »") if langue == "fr" else ("“", "”")
    reprise = le.texte("paroles_reprise", langue)
    h = [f'<tr><td class="tds-pad" style="padding:24px 32px 4px;">',
         f'<h2 style="margin:0 0 6px;font-family:{SERIF};font-size:24px;line-height:1.3;font-weight:700;color:{PRUNE};">'
         f'{og}{esc(titre)}{fg}</h2>',
         f'<p style="margin:0 0 20px;font-family:{SANS};font-size:15px;line-height:1.6;color:{DOUX};">'
         f'{le.texte("paroles_intro", langue)}</p>']
    t = [f"{og}{titre}{fg}", ""]
    for s in sections:
        label = s["label"] or le.texte("paroles_etiquette", langue)
        etiquette = (f'<p style="margin:0 0 6px;font-family:{SANS};font-size:15px;line-height:1.4;font-weight:700;'
                     f'letter-spacing:1px;text-transform:uppercase;color:{PRUNE};">{esc(label)}</p>')
        if s.get("reprise"):
            premier = next(v[0] for v in s["vers"] if v)
            corps = (f'<p style="margin:0 0 20px;font-family:{LIVRET};font-size:17px;line-height:1.65;color:{DOUX};">'
                     f'<em>{esc(premier)}&nbsp;…</em><br><span style="font-family:{SANS};font-size:15px;">'
                     f'{reprise}</span></p>')
            t += [label.upper(), f"{premier} … {reprise}", ""]
        else:
            strophes, cur = [], []
            for v in s["vers"]:
                if v is None:
                    if cur:
                        strophes.append(cur)
                    cur = []
                else:
                    cur.append(v)
            if cur:
                strophes.append(cur)
            corps = ""
            for i, st in enumerate(strophes):
                # un vers par bloc, retrait « suspendu » : sur téléphone, la suite d'un vers coupé est décalée,
                # on voit d'un coup d'œil où commence chaque vers chanté
                lignes = "".join(f'<div style="padding-left:18px;text-indent:-18px;">'
                                 f'{"<em>" + esc(x) + "</em>" if ital else esc(x)}</div>' for x, ital in st)
                marge = "20px" if i == len(strophes) - 1 else "12px"
                corps += (f'<div style="margin:0 0 {marge};font-family:{LIVRET};font-size:17px;line-height:1.65;'
                          f'color:{ENCRE};">{lignes}</div>')
            t.append(label.upper())
            for i, st in enumerate(strophes):
                t += [x for x, _ in st]
                if i < len(strophes) - 1:
                    t.append("")
            t.append("")
        if s["refrain"] and not s.get("reprise"):
            h.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
                     f'style="margin:0 0 20px;background:{LILAS};border-radius:12px;"><tr>'
                     f'<td style="padding:16px 18px 0;">{etiquette}{corps}</td></tr></table>')
        else:
            h.append(etiquette + corps)
    h.append("</td></tr>")
    return "".join(h), "\n".join(t).rstrip()


def bloc_encadre(titre, lignes_html, fond=CREME, bord=OR):
    contenu = "".join(f'<p style="margin:0 0 8px;font-family:{SANS};font-size:16px;line-height:1.6;color:{ENCRE};">'
                      f'<span style="color:{PRUNE};font-weight:700;">•</span>&nbsp; {l}</p>' for l in lignes_html)
    return (f'<tr><td class="tds-pad" style="padding:8px 32px 8px;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="background:{fond};border:2px solid {bord};border-radius:14px;"><tr>'
            f'<td style="padding:16px 20px 10px;">'
            f'<p style="margin:0 0 10px;font-family:{SANS};font-size:16px;line-height:1.5;font-weight:700;color:{PRUNE};">'
            f'{esc(titre)}</p>{contenu}</td></tr></table></td></tr>')


def questions(dossier, brief, a, remplacements, langue="fr"):
    """Questions en tête de l'email des paroles : (texte, html). La prononciation d'abord (seul contrôle possible
    avant Suno), puis questions.txt du dossier, brief.json → questions_client, et --question. langue = celle de l'email
    (questions.txt et questions_client sont déjà écrits dans cette langue par le contrôle des paroles et Claude)."""
    og, fg, ogh, fgh = ("« ", " »", "«&nbsp;", "&nbsp;»") if langue == "fr" else ("“", "”", "“", "”")
    q = []
    if not a.sans_prononciation:
        chantes = []
        if brief.get("prenom_suno"):
            chantes.append(propre(brief["prenom_suno"], 60))
        chantes += [propre(k, 60) for k in (brief.get("remplacements_pdf") or {}) if k not in chantes]
        if chantes:
            n = "1" if len(chantes) == 1 else "n"
            debut, fin = le.texte("prononciation_debut_" + n, langue), le.texte("prononciation_fin_" + n, langue)
            texte = debut + ", ".join(f"{og}{c}{fg}" for c in chantes) + fin
            code = (esc(debut) + ", ".join(f'<span style="white-space:nowrap;">{ogh}{esc(c)}{fgh}</span>' for c in chantes)
                    + esc(insecables_l(fin, langue)))
            q.append((insecables_l(texte, langue), code))
    autres = []
    f = dossier / "questions.txt"
    if f.exists():
        autres += [l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]
    autres += [str(x) for x in (brief.get("questions_client") or [])]
    autres += list(a.question or [])
    for x in autres:
        x = insecables_l(propre(x, 400).replace("'", "’"), langue)
        if x:
            q.append((x, esc(x)))
    if not q:
        return "", ""
    titre = le.texte("questions_titre_1" if len(q) == 1 else "questions_titre_n", langue)
    deux_points = " :\n" if langue == "fr" else ":\n"
    return bloc_encadre(titre, [h for _, h in q]), titre + deux_points + "\n".join(f"- {t}" for t, _ in q)


def telechargements(dossier, brief, langue="fr"):
    roles = set()
    pc = dossier / "page_cadeau.json"
    if pc.exists():
        try:
            etat = json.loads(pc.read_text(encoding="utf-8"))
            roles = {f.get("role") for f in (etat.get("fichiers") or []) if isinstance(f, dict)}
        except (ValueError, AttributeError):
            roles = set()
    pack = (brief.get("pack") or "").lower()
    options = " ".join(str(o) for o in (brief.get("options") or [])).lower()
    if not roles:
        roles = {"audio", "pdf_paroles"} | ({"video"} if pack in ("clip", "premium") else set())
    l = []
    if "audio" in roles:
        l.append(le.texte("dl_audio", langue)
                 + (le.texte("dl_audio_v2", langue) if "2e version" in options or "version2" in options else ""))
    if "video" in roles:
        l.append(le.texte("dl_video_premium" if pack == "premium" else "dl_video", langue))
    if "pdf_paroles" in roles:
        l.append(le.texte("dl_pdf_illustre" if "illustr" in options else "dl_pdf", langue))
    return l


# ----------------------------------------------------------------------------------------------------------
# Lecture de la commande
# ----------------------------------------------------------------------------------------------------------
def lire_brief(dossier):
    p = dossier / "brief.json"
    if not p.exists():
        raise Arret(E_USAGE, f"brief.json introuvable dans {dossier}")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise Arret(E_USAGE, f"brief.json illisible : {e}")


def nom_modele(n):
    n = (n or "").strip().lower()
    n = ALIAS.get(n, n)
    if n not in MODELES:
        raise Arret(E_USAGE, f"modèle inconnu « {n} ». Modèles : " + ", ".join(MODELES))
    return n


def prenom_client(brief):
    c = brief.get("client") or {}
    p = propre(c.get("prenom") or "")
    if not p:
        nom = propre(c.get("nom") or "")
        if nom and "@" not in nom:
            p = nom.split()[0]
    return p[:40]


def signature_cadeau(cadeau, langue="fr"):
    s = propre(cadeau.get("signature") or "", 120)
    if not s or s.lower().startswith("anonyme") or (langue != "fr" and le.ANONYME_RE.match(s)):
        return ""
    m = re.match(r"^de la part de\s*:\s*(.+)$", s, re.I) if langue == "fr" else le.SIGNATURE_RE.match(s)
    s = (m.group(1) if m else s).strip()
    s = re.sub(r'^[«"“‘\'\s]+|[»"”’\'\s]+$', "", s)   # « Mamie & Papi » -> Mamie & Papi
    return s.strip()


def signature_plurielle(signature, cadeau):
    """« Mamie & Papi », « Papa et Maman », « Tes cousins » -> « t’ont préparé ». Réglable : cadeau.signature_pluriel."""
    if isinstance(cadeau.get("signature_pluriel"), bool):
        return cadeau["signature_pluriel"]
    s = " " + signature.lower() + " "
    return bool(re.search(r"\s(et|&|\+)\s|,|^\s(tes|vos|les|toute? la bande)\s", s))


def premiere_personne(signature, langue="fr"):
    """« Nous », « Nous deux », « Nous, tes parents » : 1re personne du pluriel (« Nous t’avons préparé »).
    Anglais « We… », espagnol « Nosotros… » (langues.premiere_personne)."""
    if langue != "fr":
        return langues.premiere_personne(signature, langue)
    return bool(re.match(r"^nous\b", signature.strip().lower()))


def accord(signature, cadeau, langue="fr"):
    """Auxiliaire après la signature : a (Tata Jo) · ont (Mamie & Papi) · avons (Nous).
    Anglais has / have / have ; espagnol ha / han / hemos (langues.auxiliaire_signature, réglage signature_pluriel gardé)."""
    if langue != "fr":
        p = cadeau.get("signature_pluriel")
        return langues.auxiliaire_signature(signature, langue, pluriel=p if isinstance(p, bool) else None)
    if not signature:
        return "a"
    if premiere_personne(signature):
        return "avons"
    return "ont" if signature_plurielle(signature, cadeau) else "a"


def express(brief):
    if brief.get("express") is True:
        return True
    return any("express" in str(o).lower() for o in (brief.get("options") or []))


VOYELLES = "AEIOUÀÂÄÉÈÊËÎÏÔÖŒÙÛÜaeiouàâäéèêëîïôöœùûü"
H_ASPIRE = {"harry", "hailey", "haley", "hayley", "hayden", "harley", "holly", "hans", "heidi", "hope", "harper",
            "hunter", "huxley"}   # prénoms dont le h se prononce : « de Harry » (sinon « d’Hugo », « d’Hélène »)


def de(nom, langue="fr"):
    """« de Zoé-Lou », « d’Anaïs », « d’Hugo », « d’Yves », mais « de Yanis », « de Harry » (élision devant un son voyelle).
    Anglais « Emma’s » / « James’ », espagnol « de Ana » (langues.possessif)."""
    if langue != "fr":
        return langues.possessif(nom, langue)
    nom = (nom or "").strip()
    bas = nom.lower()
    premier = re.split(r"[\s-]", bas)[0] if bas else ""
    elision = bool(re.match(f"[{VOYELLES}]", nom)) \
        or (bool(re.match(f"[Hh][{VOYELLES}y]", nom)) and premier not in H_ASPIRE) \
        or bool(re.match(f"[Yy][^{VOYELLES}y]", nom))      # Yves, Ylan, Yvonne ; pas Yanis, Yasmine, Yoann
    return ("d’" if elision else "de ") + nom


def adresse_email(brute, quoi="adresse"):
    """Adresse prête pour Resend : domaine avec accents converti (café.fr -> xn--caf-dma.fr) ; accents avant le @ refusés
    (la plupart des messageries ne les acceptent pas). Le questionnaire est plus tolérant : on explique au lieu de planter."""
    a = propre(brute, 254).strip()
    if a.count("@") != 1:
        raise Arret(E_USAGE, f"{quoi} absente ou invalide : « {a} »")
    local, domaine = a.split("@")
    if any(ord(c) > 127 for c in local):
        raise Arret(E_USAGE, f"{quoi} « {a} » : accent ou caractère spécial avant le @, que la plupart des messageries "
                             f"refusent. Rien n’est envoyé : vérifiez l’adresse avec le client.")
    try:
        domaine_ascii = domaine.encode("idna").decode("ascii") if any(ord(c) > 127 for c in domaine) else domaine
    except UnicodeError:
        raise Arret(E_USAGE, f"{quoi} « {a} » : nom de domaine invalide. Rien n’est envoyé : vérifiez avec le client.")
    resultat = f"{local}@{domaine_ascii}"
    if not EMAIL_RE.match(resultat) or ".." in resultat:
        raise Arret(E_USAGE, f"{quoi} invalide : « {a} ». Rien n’est envoyé : vérifiez l’adresse avec le client.")
    if resultat != a:
        dire(f"Adresse convertie pour l’envoi : {a} → {resultat} (même boîte).")
    return resultat


def slug(t):
    t = re.sub(r"[^A-Za-z0-9_-]+", "-", str(t)).strip("-")
    return t[:60] or "x"


def lien_page(brief, a, config, dossier, langue_chant="fr"):
    """Lien de la page cadeau. Chanson en anglais ou en espagnol : préfixe de sa langue (config.json → prefixes, /en ou
    /es) pour que la page s'affiche dans la langue de la chanson (contrat : même lien pour l'acheteur et le destinataire)."""
    lien = a.lien or ((brief.get("page_cadeau") or {}).get("url") if isinstance(brief.get("page_cadeau"), dict) else "")
    if not lien:
        pc = dossier / "page_cadeau.json"
        if pc.exists():
            try:
                lien = json.loads(pc.read_text(encoding="utf-8")).get("url") or ""
            except ValueError:
                lien = ""
    if not lien:
        raise Arret(E_USAGE, "lien de la page introuvable (brief.json → page_cadeau.url) : créez la page (page_cadeau.py) "
                             "ou passez --lien https://…")
    u = urlsplit(lien.strip())
    if u.scheme != "https" or not u.hostname:
        raise Arret(E_USAGE, f"lien refusé (https obligatoire) : {lien}")
    site = urlsplit(config["site"])
    if u.hostname.endswith(".myshopify.com") and site.hostname and not site.hostname.endswith(".myshopify.com"):
        dire(f"Lien réécrit sur le domaine de la boutique : {u.hostname} → {site.hostname} (même page).")
        u = u._replace(netloc=site.hostname)
    elif site.hostname and u.hostname not in (site.hostname, "www." + site.hostname):
        dire(f"Attention : le lien n’est pas sur le domaine de la boutique ({u.hostname} au lieu de {site.hostname}). "
             f"Un lien sur un autre domaine fait plus « spam ».")
    propre_ = urlunsplit(u._replace(query="", fragment=""))
    if langue_chant != "fr":
        propre_ = le.localiser(propre_, le.prefixe(langue_chant, config))
    return propre_


JETON_PAROLES_RE = re.compile(r"(?:^|&)c=([A-Za-z0-9_-]{20,400})\.([A-Za-z0-9_-]{43})$")


def lien_espace_paroles(brief, config, now, langue="fr"):
    """Lien privé de la page « Mes paroles » (brief.json → espace_paroles.lien, fabriqué par pipeline/lien_paroles.py).
    Vide si l'espace paroles est coupé (config.json → espace_paroles = false) ou pas encore fait : l'email propose alors
    seulement de répondre OK. Le jeton (#c=…) est gardé tel quel ; seule son expiration est lue (pas besoin du secret).
    langue = celle de l'acheteur : l'espace doit aussi être prévu pour elle (config.json → espace_paroles_langues)."""
    if not le.espace_paroles_actif(config, langue) or express(brief):
        return ""                                  # express : création lancée tout de suite, pas de page à valider
    ep = brief.get("espace_paroles") if isinstance(brief.get("espace_paroles"), dict) else {}
    lien = str(ep.get("lien") or "").strip()
    if not lien:
        return ""
    u = urlsplit(lien)
    site = urlsplit(config["site"])
    if u.scheme != "https" or not u.hostname or u.username or u.password or u.port:
        raise Arret(E_USAGE, f"lien de l’espace paroles refusé (https obligatoire) : {u.scheme}://{u.hostname}{u.path}")
    if u.hostname.endswith(".myshopify.com") and site.hostname and not site.hostname.endswith(".myshopify.com"):
        u = u._replace(netloc=site.hostname)
    elif site.hostname and u.hostname not in (site.hostname, "www." + site.hostname):
        raise Arret(E_USAGE, f"lien de l’espace paroles sur un autre domaine que la boutique ({u.hostname}) : refusé")
    m = JETON_PAROLES_RE.search(u.fragment)        # la page ne lit le jeton qu'après # : un lien « ?c=… » y est refusé
    if not m:
        raise Arret(E_USAGE, "lien de l’espace paroles sans jeton après # (#c=…, seule forme lue par la page) : relancez "
                             "python3 pipeline/lien_paroles.py lien <dossier>")
    try:
        charge = json.loads(base64.urlsafe_b64decode(m.group(1) + "=" * (-len(m.group(1)) % 4)).decode("utf-8"))
        expire = datetime.fromtimestamp(int(charge["e"]), UTC)
    except (ValueError, KeyError, TypeError, UnicodeDecodeError):
        raise Arret(E_USAGE, "lien de l’espace paroles illisible : relancez python3 pipeline/lien_paroles.py lien <dossier> --nouveau")
    if expire < now + timedelta(days=2):
        raise Arret(E_USAGE, f"le lien de l’espace paroles expire le {date_fr(expire, ref=now)} : trop tôt. Relancez "
                             f"python3 pipeline/lien_paroles.py lien <dossier> --nouveau")
    return urlunsplit(u)


def empreinte_paroles(dossier, brief):
    """Empreinte de paroles.txt + titre. pipeline/lien_paroles.py « publier » la note dans brief.json →
    espace_paroles.empreinte : l'envoi réel d'E2 / E2b vérifie ainsi que la page « Mes paroles » montre ces paroles-là."""
    p = Path(dossier) / "paroles.txt"
    t = p.read_text(encoding="utf-8") if p.exists() else ""
    t = "\n".join(l.rstrip() for l in t.replace("\r\n", "\n").strip().split("\n"))
    return hashlib.sha256((t + "\n#titre:" + str(brief.get("titre") or "").strip()).encode("utf-8")).hexdigest()[:16]


def publication_espace(dossier, brief, version):
    """'' si la page « Mes paroles » montre bien cette version de l'email (publiée par lien_paroles.py), sinon le souci."""
    ep = brief.get("espace_paroles") if isinstance(brief.get("espace_paroles"), dict) else {}
    vp = ep.get("version_publiee")
    if not vp:
        return "les paroles ne sont pas encore publiées sur la page « Mes paroles »"
    if int(vp) != int(version):
        return f"la page montre la version {vp}, cet email est la version {version}"
    if ep.get("empreinte") and ep["empreinte"] != empreinte_paroles(dossier, brief):
        return "paroles.txt (ou le titre) a changé depuis la publication sur la page"
    return ""


# ----------------------------------------------------------------------------------------------------------
# Construction d'un email
# ----------------------------------------------------------------------------------------------------------
def variables_communes(config, brief, now, langue="fr", prefixe="", langue_chant=None):
    """Variables de tous les modèles. langue = langue de l'email ; prefixe = préfixe de langue des liens vers le site
    (« » en français : liens d'avant ; « /en »… sinon) ; langue_chant = langue du titre (typographie), défaut langue."""
    site = config["site"].rstrip("/")
    confidentialite = config.get("confidentialite_url") or site + "/policies/privacy-policy"
    if prefixe and urlsplit(confidentialite).hostname == urlsplit(site).hostname:
        confidentialite = le.localiser(confidentialite, prefixe)
    lc = langue_chant or langue
    return {
        "site": le.localiser(site, prefixe) if prefixe else site,
        "site_affiche": urlsplit(site).hostname or site,
        "confidentialite_url": confidentialite,
        "logo_url": config.get("logo_url") or "",
        "commande": propre(brief.get("commande") or "", 30),
        "prenom": propre(brief.get("prenom") or "", 60),
        "de_prenom": de(propre(brief.get("prenom") or "", 60), langue),
        "titre": insecables_l(typo_l(propre(brief.get("titre") or "", 120), {}, lc), lc),
        "client_prenom": prenom_client(brief),
        "annee": str(now.astimezone(PARIS).year),
        "pour_acheteur": True,
    }


def date_client(instant, langue="fr", fuseau=None, now=None):
    """Date et heure montrées au client, dans SON fuseau (brief.fuseau ; absent = heure de Paris).
    fr : comme avant, « dimanche 25 octobre à 7 h 15 » (le modèle ajoute « (heure de Paris) ») ; fuseau loin de Paris
    (ex. Québec) : « dimanche 25 octobre à 2 h 15 (heure locale, America/Toronto), soit dimanche 25 octobre à 7 h 15 »,
    suivi du « (heure de Paris) » du modèle, inchangé.
    en / es : « Sunday, October 25 at 2:15 AM (New York time) », mention comprise (les modèles n'en ajoutent pas)."""
    if langue == "fr":
        if not fuseau or fuseau in FUSEAUX_COMME_PARIS or not le.fuseau_valide(fuseau):
            return date_fr(instant, ref=now)
        z = ZoneInfo(fuseau)
        return f"{date_fr(instant, z, ref=now)} ({precision_zone(z)}), soit {date_fr(instant, ref=now)}"
    return langues.date_et_fuseau(instant, fuseau or "Europe/Paris", langue, ref=now)


def date_et_mention(instant, langue="fr", fuseau=None, now=None):
    """date_client avec la mention du fuseau toujours comprise (« … (heure de Paris) » en français)."""
    return date_client(instant, langue, fuseau, now) + (" (heure de Paris)" if langue == "fr" else "")


def date_livraison(brief, config, now, langue="fr", fuseau=None):
    """« lundi 26 octobre à 18 h 10 (heure de Paris) » si l'heure de commande est connue (commande_cree_le = createdAt
    de Shopify, ou date avec heure) ; « lundi 26 octobre » si brief.json → date n'a que le jour (borne sûre : jour + 2).
    En anglais / espagnol, dans le fuseau du client : « Monday, October 26 at 12:10 PM (New York time) »."""
    delai = timedelta(hours=float(config["delai_livraison_heures"]))
    for champ in ("commande_cree_le", "cree_le", "date"):
        brut = str(brief.get(champ) or "").strip()
        if not brut:
            continue
        if re.match(r"^\d{4}-\d{2}-\d{2}$", brut):
            try:
                jour = datetime.fromisoformat(brut).date()
            except ValueError:
                continue
            fin = jour + timedelta(days=int(-(-delai.total_seconds() // 86400)))   # 48 h -> jour + 2 (fin de journée)
            midi = localiser(datetime(fin.year, fin.month, fin.day, 12))
            if langue != "fr":
                return langues.date_texte(midi, "Europe/Paris", langue, heure=False, ref=now)
            return date_fr(midi, heure=False, ref=now)
        try:
            return date_et_mention(lire_date(brut, champ) + delai, langue, fuseau, now)
        except Arret:
            continue
    return ""


def limite_de_l_apercu(dossier, nom_fichier):
    p = dossier / "emails" / "apercu" / f"{nom_fichier}.requete.json"
    try:
        meta = json.loads(p.read_text(encoding="utf-8")).get("_tadasong") or {}
        return lire_date(meta["limite_reponse"]) if meta.get("limite_reponse") else None
    except (OSError, ValueError, KeyError, Arret):
        return None


def langues_de_l_email(brief, modele, config):
    """(langue de l'email, langue des paroles). Email à l'acheteur : brief.langue ; email cadeau (E4) : brief.langue_chant.
    Une langue non prise en charge ou absente de config.json → langues_actives ARRÊTE tout (jamais de repli vers le
    français)."""
    lc = le.langue_chanson(brief)
    if lc is None:
        raise Arret(E_USAGE, f"brief.json → langue_chant « {le.valeur_brute(brief, 'langue_chant')[:20]} » non prise en "
                             f"charge (fr, en, es) : rien n’est envoyé (jamais de repli vers le français).")
    langue = lc if MODELES[modele][1] == "destinataire" else le.langue_acheteur(brief)
    if langue is None:
        raise Arret(E_USAGE, f"brief.json → langue « {le.valeur_brute(brief, 'langue')[:20]} » non prise en charge "
                             f"(fr, en, es) : rien n’est envoyé (jamais de repli vers le français).")
    actives = le.langues_actives(config)
    if langue not in actives:
        raise Arret(E_USAGE, f"langue « {langue} » pas active (config.json → langues_actives : {', '.join(actives)}) : "
                             f"rien n’est envoyé.")
    return langue, lc


def construire(dossier, modele, a, config, now, depart=None, limite_apercu=None, journal=None):
    """depart = heure d'envoi programmée (sinon maintenant) : l'échéance de réponse se compte à partir de là.
    limite_apercu = heure limite montrée par le dernier --dry-run : reprise si elle laisse encore la fenêtre presque
    entière (à TOLERANCE_APERCU près), pour que l'email parte tel qu'il a été validé."""
    brief = lire_brief(dossier)
    depart = depart or now
    langue, lc = langues_de_l_email(brief, modele, config)
    au_destinataire = MODELES[modele][1] == "destinataire"
    # liens vers le site : préfixe de la langue de la chanson pour le destinataire, _racine de la commande pour l'acheteur
    v = variables_communes(config, brief, now, langue,
                           le.prefixe(lc, config) if au_destinataire else le.racine_acheteur(brief, config), lc)
    fz = None if au_destinataire else le.fuseau_acheteur(brief)       # heures dans le fuseau de l'acheteur
    if not v["prenom"]:
        raise Arret(E_USAGE, "brief.json : « prenom » manquant")
    info = {"limite": None, "langue": langue}
    x = express(brief)
    v["express"] = x
    cadeau = brief.get("cadeau") if isinstance(brief.get("cadeau"), dict) else {}
    fenetre = timedelta(hours=float(config["fenetre_relecture_heures"]))

    if modele in ("paroles", "paroles-modifiees"):
        if not v["titre"]:
            raise Arret(E_USAGE, "brief.json : « titre » manquant")
        sections, remplacements = sections_paroles(dossier, brief, langue, lc)
        v["html_paroles"], v["paroles_texte"] = bloc_paroles(v["titre"], sections, langue)
        v["html_questions"], v["questions_texte"] = questions(dossier, brief, a, remplacements, langue)
        v["lien_paroles"] = info["lien_paroles"] = lien_espace_paroles(brief, config, now, langue)
        v["lien_paroles_affiche"] = re.sub(r"^https://", "", v["lien_paroles"])
        v["limite"] = v["limite_courte"] = v["livraison"] = ""
        if not x:
            info["limite_apercu"] = limite_apercu
            if a.limite:
                limite = lire_date(a.limite, "--limite")
                if limite < depart + timedelta(minutes=30) or limite > depart + timedelta(days=7):
                    raise Arret(E_DATE, "--limite doit tomber entre 30 minutes et 7 jours après l’envoi")
            else:
                limite = plafond_quart(depart + fenetre)     # calcul en UTC : juste au changement d'heure
                if limite_apercu and limite_apercu != limite and \
                        depart + fenetre - TOLERANCE_APERCU <= limite_apercu <= depart + fenetre + TOLERANCE_APERCU:
                    limite = limite_apercu                   # l'heure validée sur l'aperçu (envoi dans le quart d'heure)
            info["limite"] = limite
            v["limite"] = date_client(limite, langue, fz, now)
            v["limite_courte"] = date_client(limite, langue, fz, now)
            if modele == "paroles-modifiees":
                livraison = limite + timedelta(hours=float(config["delai_livraison_heures"]))
                v["livraison"] = date_et_mention(livraison, langue, fz, now)
            elif a.livraison:
                v["livraison"] = date_et_mention(lire_date(a.livraison, "--livraison"), langue, fz, now)
            else:
                v["livraison"] = date_livraison(brief, config, now, langue, fz)
        v["version"] = str(a.version)
        v["changements"] = insecables_l(propre(a.changements or "", 1500), langue) if modele == "paroles-modifiees" else ""
        v["html_changements"] = nl2br(v["changements"])

    if modele in ("tada", "cadeau", "cadeau-parti"):
        v["lien"] = lien_page(brief, a, config, dossier, lc)
        u = urlsplit(v["lien"])
        v["lien_affiche"] = u.hostname + u.path

    if modele == "tada":
        l = telechargements(dossier, brief, langue)
        v["html_telechargements"] = bloc_encadre(le.texte("dl_titre", langue), [esc(x) for x in l]) if l else ""
        v["telechargements_texte"] = "\n".join(f"- {x}" for x in l)
        v["destinataire"] = propre(cadeau.get("destinataire") or "", 60)
        v["cadeau_programme"] = bool(cadeau.get("email") and cadeau.get("envoi_iso"))
        v["cadeau_immediat"] = bool(cadeau.get("email") and not cadeau.get("envoi_iso"))
        v["cadeau_date"] = ""
        v["avec_message"] = bool(propre(cadeau.get("message") or ""))
        e4 = [e for e in (journal.derniers("cadeau") if journal else []) if e.get("statut") in ("programme", "envoye", "annule")]
        if e4 and e4[-1]["statut"] == "annule":
            v["cadeau_programme"] = v["cadeau_immediat"] = False          # cadeau annulé : on n'annonce rien
            dire("E3 : l’email cadeau est noté « annulé » dans le journal, l’email n’en parle donc pas.")
        elif e4 and e4[-1]["statut"] == "envoye":
            v["cadeau_programme"], v["cadeau_immediat"] = False, True
        if v["cadeau_programme"]:
            z = zone_du_libelle(cadeau.get("envoi_le"))
            if langue != "fr" and not re.search(r"\([A-Za-z]+/", cadeau.get("envoi_le") or "") and le.fuseau_cadeau(brief):
                z = ZoneInfo(le.fuseau_cadeau(brief))     # libellé sans fuseau : celui choisi pour le cadeau (cadeau_fuseau)
            # date réelle d'E4 si déjà programmé (elle a pu être changée), sinon celle du questionnaire
            quand = lire_date(e4[-1]["programme_pour"]) if e4 and e4[-1].get("programme_pour") \
                else lire_date(cadeau["envoi_iso"], "date du cadeau")
            if quand < now + MIN_AVANCE:
                # date déjà passée (le questionnaire accepte « dans 5 min ») : le cadeau partira tout de suite
                v["cadeau_programme"], v["cadeau_immediat"] = False, True
                dire(f"Attention : la date du cadeau ({date_fr(quand, z, ref=now)}, {precision_zone(z)}) est déjà passée. "
                     f"L’email dit donc « vient de la recevoir » : envoyez le cadeau MAINTENANT avec "
                     f"« send {a.dossier} cadeau » (pas schedule).")
            else:
                v["cadeau_date"] = (f"{date_fr(quand, z, ref=now)} ({precision_zone(z)})" if langue == "fr"
                                    else langues.date_et_fuseau(quand, z, langue, ref=now))
        if (v["cadeau_programme"] or v["cadeau_immediat"]) and not v["destinataire"]:
            v["destinataire"] = le.texte("destinataire_tada", langue)

    if modele in ("cadeau", "cadeau-parti"):
        if not cadeau.get("email"):
            raise Arret(E_USAGE, "pas d’envoi cadeau dans brief.json (cadeau.email vide)")
        v["destinataire"] = propre(cadeau.get("destinataire") or "", 60)
        v["destinataire_email"] = propre(cadeau.get("email"), 254)
        v["signature"] = signature_cadeau(cadeau, langue)
        v["a_ont"] = accord(v["signature"], cadeau, langue)
        v["signature_tiers"] = bool(v["signature"]) and not premiere_personne(v["signature"], langue)
        v["message"] = propre(cadeau.get("message") or "", 1000)
        v["html_message"] = nl2br(v["message"])
        v["avec_message"] = bool(v["message"])
        v["pour_acheteur"] = modele != "cadeau"
        v["de_destinataire"] = de(v["destinataire"], langue)
        if modele == "cadeau-parti" and not v["destinataire"]:
            v["destinataire"], v["de_destinataire"] = le.texte("destinataire_e5", langue), le.texte("de_destinataire_e5", langue)

    meta = json.loads(lire_modele("modeles.json", langue))
    m = meta.get(modele)
    if not isinstance(m, dict) or "objet" not in m or "apercu" not in m:
        raise Arret(E_USAGE, f"modèle {modele} absent de pipeline/emails/{langue}/modeles.json : rien n’est envoyé "
                             f"(jamais de repli vers le français)")
    objet = une_ligne(rendre(m["objet"], v, False, modele + " (objet)"), 180)
    apercu = une_ligne(rendre(m["apercu"], v, False, modele + " (aperçu)"), 160)
    v["objet"], v["apercu"] = objet, apercu
    contenu_html = rendre(lire_modele(modele + ".html", langue), v, True, modele + ".html")
    contenu_txt = rendre(lire_modele(modele + ".txt", langue), v, False, modele + ".txt")
    base = dict(v, html_contenu=contenu_html, contenu=contenu_txt.strip())
    page = rendre(lire_modele("_base.html", langue), base, True, "_base.html")
    texte = rendre(lire_modele("_base.txt", langue), base, False, "_base.txt")
    texte = re.sub(r"\n{3,}", "\n\n", texte).strip() + "\n"

    if a.a:
        a_qui = adresse_email(a.a, "--a")
        objet = "[TEST] " + objet
    elif MODELES[modele][1] == "destinataire":
        a_qui = adresse_email(v["destinataire_email"], "adresse du destinataire du cadeau (brief.json → cadeau.email)")
    else:
        a_qui = adresse_email((brief.get("client") or {}).get("email") or "", "adresse de l’acheteur (brief.json → client.email)")
    info.update(brief=brief, a=a_qui, objet=objet, html=page, texte=texte, cadeau=cadeau)
    return info


def cle_idempotence(dossier, modele, version, test_a=None, now=None):
    base = f"tadasong/{slug(dossier.name)}/{modele}/v{version}"
    if test_a:
        h = hashlib.sha256(f"{test_a}|{now.isoformat()}".encode()).hexdigest()[:10]
        base += f"/test-{h}"
    return base[:256]


def corps_requete(config, info, modele, dossier, programme=None):
    corps = {
        "from": config.get("expediteur") or "Tadasong <A_REMPLIR@mail.tadasong.com>",
        "to": [info["a"]],
        "subject": info["objet"],
        "html": info["html"],
        "text": info["texte"],
        "reply_to": config.get("repondre_a") or "A_REMPLIR@tadasong.com",
        "tags": [{"name": "modele", "value": slug(modele)}, {"name": "commande", "value": slug(dossier.name)}],
    }
    if programme:
        corps["scheduled_at"] = iso_resend(programme)
    return corps


# ----------------------------------------------------------------------------------------------------------
# Journal (dans le dossier de la commande)
# ----------------------------------------------------------------------------------------------------------
class Journal:
    def __init__(self, dossier):
        self.dossier = dossier
        self.rep = dossier / "emails"
        self.chemin = self.rep / "journal.json"
        self._verrou = None

    def ouvrir(self):
        self.rep.mkdir(mode=0o700, exist_ok=True)
        self._verrou = open(self.rep / ".verrou", "w")
        try:
            fcntl.flock(self._verrou, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Arret(E_USAGE, "une autre commande email tourne déjà sur ce dossier : attendez qu’elle finisse")
        try:
            self.donnees = (json.loads(self.chemin.read_text(encoding="utf-8")) if self.chemin.exists()
                            else {"_note": "Journal des emails Resend de cette chanson (pipeline/email_resend.py). "
                                           "Ne pas modifier à la main.", "emails": []})
        except json.JSONDecodeError as e:
            self.fermer()
            raise Arret(E_USAGE, f"journal illisible ({self.chemin}) : {e}. Rien n’a été envoyé.")
        return self

    def fermer(self):
        if self._verrou:
            fcntl.flock(self._verrou, fcntl.LOCK_UN)
            self._verrou.close()
            self._verrou = None

    def enregistrer(self):
        tmp = self.chemin.with_suffix(".tmp")
        tmp.write_text(masquer(json.dumps(self.donnees, ensure_ascii=False, indent=2)) + "\n", encoding="utf-8")
        os.replace(tmp, self.chemin)

    @property
    def emails(self):
        return self.donnees["emails"]

    def par_cle(self, cle):
        return next((e for e in self.emails if e.get("cle") == cle), None)

    def derniers(self, modele):
        return [e for e in self.emails if e.get("modele") == modele and not e.get("test")]

    def historique(self, e, action, now, detail=""):
        e.setdefault("historique", []).append({"le": iso_paris(now), "action": action, **({"detail": detail} if detail else {})})
        e["maj_le"] = iso_paris(now)


def ecrire_brief_limite(dossier, limite, now):
    p = dossier / "brief.json"
    b = json.loads(p.read_text(encoding="utf-8"))
    b["paroles_limite"] = iso_paris(limite)
    b["paroles_envoyees_le"] = iso_paris(now)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def requete_lisible(methode, url, corps, idem, meta=None):
    """« corps » = le JSON exact envoyé ; « _tadasong » (aperçus seulement) = notes pour l'envoi réel, jamais envoyées."""
    entetes = {"Authorization": "Bearer <clé RESEND_API_KEY : jamais écrite ici>", "User-Agent": USER_AGENT,
               "Accept": "application/json"}
    if corps is not None:
        entetes["Content-Type"] = "application/json"
    if idem:
        entetes["Idempotency-Key"] = idem
    r = {"methode": methode, "url": url, "en_tetes": entetes, "corps": corps}
    if meta:
        r["_tadasong"] = meta
    return r


def ecrire(p, texte):
    p.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    p.write_text(masquer(texte), encoding="utf-8")


# ----------------------------------------------------------------------------------------------------------
# Commandes
# ----------------------------------------------------------------------------------------------------------
def empreinte_paroles(dossier, brief):
    """Empreinte du texte chanté (paroles.txt + titre) : deux versions identiques = rien de nouveau à envoyer."""
    h = hashlib.sha256()
    p = dossier / "paroles.txt"
    h.update(p.read_bytes() if p.exists() else b"")
    h.update(b"\0" + str(brief.get("titre") or "").encode("utf-8"))
    return h.hexdigest()[:16]


def version_par_defaut(journal, modele, empreinte=None):
    """paroles-modifiees : reprend la version d'un envoi interrompu (en_cours) ou refusé (echec) ; sinon la suivante,
    mais refuse (code 7) si les paroles n'ont pas changé depuis la dernière version envoyée (double lancement)."""
    if modele != "paroles-modifiees":
        return 1
    e2b = journal.derniers("paroles-modifiees")
    if e2b and e2b[-1].get("statut") in ("en_cours", "echec"):
        v = int(e2b[-1].get("version", 2))
        etat = "interrompu (peut-être parti)" if e2b[-1]["statut"] == "en_cours" else "refusé par Resend"
        dire(f"paroles-modifiees v{v} : envoi {etat} au dernier passage : on reprend la version {v}.")
        return v
    vus = [e for e in journal.emails if e.get("modele") in ("paroles", "paroles-modifiees") and not e.get("test")
           and e.get("statut") in ("envoye", "programme", "en_cours", "annule")]
    if not vus:
        return 2
    derniere = max(vus, key=lambda e: int(e.get("version", 1)))
    n = int(derniere.get("version", 1))
    if empreinte and derniere.get("empreinte") == empreinte and derniere.get("statut") in ("envoye", "programme"):
        raise Arret(E_DEJA, f"paroles.txt et le titre n’ont pas changé depuis la version {n} ({derniere['modele']}, "
                            f"{'envoyée' if derniere['statut'] == 'envoye' else 'programmée'} le {derniere.get('maj_le')}) : "
                            f"rien n’a été renvoyé. Enregistrez d’abord les paroles corrigées dans paroles.txt ; pour "
                            f"renvoyer quand même la même version : --version {n + 1}.")
    return n + 1


def etiquettes(brief, a):
    t = []
    for source in (brief.get("etiquettes"), getattr(a, "etiquettes", None)):
        if isinstance(source, str):
            t += source.split(",")
        elif isinstance(source, list):
            t += [str(x) for x in source]
    return {x.strip().lower() for x in t if x.strip()}


def controler_canal_cadeau(config, brief, a, modele):
    """Un seul canal pour l'email cadeau (sinon le destinataire le reçoit deux fois : Resend + Mechanic)."""
    if modele not in ("cadeau", "cadeau-parti") or a.a:
        return
    if config.get("canal_cadeau") == "mechanic":
        raise Arret(E_USAGE, "config.json → canal_cadeau = « mechanic » : c’est Mechanic qui envoie l’email cadeau. "
                             "Rien n’est envoyé par Resend (sinon le destinataire le recevrait deux fois).")
    e = etiquettes(brief, a)
    if "cadeau-annule" in e:
        raise Arret(E_USAGE, "étiquette « cadeau-annule » sur la commande : le cadeau est annulé, rien n’est envoyé.")
    deja = sorted(e & set(ETIQUETTES_DEJA))
    if deja or brief.get("cadeau_envoi"):
        raise Arret(E_DEJA, f"Mechanic a déjà envoyé ce cadeau ({', '.join(deja) or 'tadasong.cadeau_envoi'}) : rien n’a "
                            f"été envoyé par Resend. Un seul canal pour l’email cadeau : voir boutique/RESEND.md, en tête.")


def regle_e5(j, a, programme_demande, now):
    """E5 « cadeau-parti » suit E4 : jamais sans E4 programmé ou parti, et à la même heure. Renvoie la date d'E4."""
    e4 = [e for e in j.derniers("cadeau") if e.get("statut") in ("programme", "envoye")]
    if not e4:
        msg = (f"E5 « cadeau-parti » annonce que l’email cadeau (E4) est parti, or aucun E4 programmé ou envoyé n’est "
               f"noté dans le journal (refusé, annulé ou pas encore fait). Faites d’abord : "
               f"schedule {a.dossier} cadeau --le auto")
        if a.dry_run or a.a:
            dire("Attention (aperçu ou test seulement) : " + msg)
            return None
        raise Arret(E_USAGE, msg)
    e4 = e4[-1]
    if e4["statut"] == "envoye":
        if programme_demande:
            raise Arret(E_USAGE, f"E4 est déjà parti (le {e4.get('maj_le')}) : rien à programmer. E5 n’est utile que pour "
                                 f"un cadeau programmé (« send » pour prévenir l’acheteur tout de suite).")
        return None
    quand = lire_date(e4["programme_pour"]) if e4.get("programme_pour") else None
    if not programme_demande:
        raise Arret(E_USAGE, f"E4 n’est pas encore parti (programmé pour le {date_fr(quand, ref=now) if quand else '?'}) : "
                             f"programmez E5 à la même heure avec « schedule {a.dossier} cadeau-parti --le auto ».")
    return quand


def cloud():
    return os.environ.get("TADASONG_CLOUD", "").strip() == "1"


def journal_range(dossier, j):
    """Cloud : le journal, tel qu'il est maintenant, est-il exactement celui rangé dans Shopify (dernière synchronisation
    de pipeline/dossier_shopify.py, fichier .dossier_shopify.json : empreinte = 16 premiers caractères du SHA-256) ?"""
    try:
        s = json.loads((dossier / ".dossier_shopify.json").read_text(encoding="utf-8"))
        b = j.chemin.read_bytes()
    except (OSError, ValueError):
        return False
    return isinstance(s, dict) and (s.get("empreintes") or {}).get("emails/journal.json") == hashlib.sha256(b).hexdigest()[:16]


def cmd_envoyer(a, config, programme_demande):
    dossier = Path(a.dossier).resolve()
    modele = nom_modele(a.modele)
    now = maintenant()
    if getattr(a, "preparer", False) and a.dry_run:
        raise Arret(E_USAGE, "--preparer et --dry-run ensemble : choisissez (--dry-run d’abord, puis --preparer)")
    if not a.dry_run:
        controler_config_envoi(config)
        cle, _ = charger_cle("envoi")
    j = Journal(dossier).ouvrir()
    try:
        brief = lire_brief(dossier)
        controler_canal_cadeau(config, brief, a, modele)
        empreinte = empreinte_paroles(dossier, brief) if modele in ("paroles", "paroles-modifiees") else None
        if a.version is None:
            a.version = version_par_defaut(j, modele, empreinte)
        if a.version < 1:
            raise Arret(E_USAGE, "--version doit être ≥ 1")
        date_e4 = regle_e5(j, a, programme_demande, now) if modele == "cadeau-parti" else None
        programme = None
        if programme_demande:
            if a.le == "auto" and date_e4:
                programme = date_e4                       # E5 : la date réelle d'E4 (même si elle a été changée)
            elif a.le == "auto":
                iso = (brief.get("cadeau") or {}).get("envoi_iso")
                if not iso:
                    raise Arret(E_USAGE, "--le auto : pas de date d’envoi dans brief.json (cadeau « dès que c’est prêt ») : "
                                         "utilisez « send » pour un envoi immédiat.")
                programme = lire_date(iso, "date du cadeau")
            else:
                programme = lire_date(a.le, "--le")
            if date_e4 and programme != date_e4:
                raise Arret(E_DATE, f"E5 doit partir à la même heure qu’E4 ({date_fr(date_e4, ref=now)}, heure de Paris) : "
                                    f"utilisez --le auto.")
            controler_programmation(programme, now)
        nom_fichier = f"{modele}-v{a.version}" + ("-test" if a.a else "")
        limite_apercu = None if a.dry_run else limite_de_l_apercu(dossier, nom_fichier)
        info = construire(dossier, modele, a, config, now, depart=programme, limite_apercu=limite_apercu, journal=j)
        if modele in ("paroles", "paroles-modifiees") and le.espace_paroles_actif(config, info["langue"]) \
                and not info.get("lien_paroles") and not express(info["brief"]):
            msg = (f"espace paroles activé mais pas de lien pour {dossier.name} : lancez d’abord « python3 pipeline/"
                   f"lien_paroles.py lien {a.dossier} » (puis publier, boutique/ESPACE-PAROLES.md §6).")
            if a.dry_run or a.a:
                dire("Attention : " + msg + " L’aperçu est fait sans le bouton.")
            else:
                raise Arret(E_USAGE, msg + " Ou coupez l’espace dans pipeline/emails/config.json (espace_paroles: false).")
        publication = ""
        if modele in ("paroles", "paroles-modifiees") and info.get("lien_paroles"):
            # le bouton doit mener aux paroles de CET email : « publier » + EnregistrerParoles avant l'envoi réel
            publication = publication_espace(dossier, info["brief"], a.version)
            if publication and not (a.dry_run or a.a):
                cmd = f"python3 pipeline/lien_paroles.py publier {a.dossier} --lu …" + \
                      ("" if modele == "paroles" else " --resume \"<le texte de --changements>\"")
                raise Arret(E_USAGE, f"{publication} : le bouton mènerait à d’autres paroles que celles de l’email. "
                                     f"Faites d’abord « {cmd} » puis la mutation EnregistrerParoles (SKILL commandes §7.1 et "
                                     f"§7.3), puis relancez l’envoi. Rien n’a été envoyé.")
        idem = cle_idempotence(dossier, modele, a.version, a.a, now)
        corps = corps_requete(config, info, modele, dossier, programme)

        def resume():
            lignes = [f"Email {MODELES[modele][0]} « {modele} » v{a.version} pour {dossier.name}",
                      f"  À : {info['a']}", f"  Objet : {info['objet']}",
                      *([f"  Langue : {langues.NOMS_LANGUES[info['langue']]} (modèles pipeline/emails/{info['langue']}/)"]
                        if info["langue"] != "fr" else []),
                      f"  Réponses vers : {config.get('repondre_a') or '(à régler)'}"]
            if programme:
                lignes.append(f"  Programmé pour : {date_fr(programme, ref=now)} (heure de Paris) = {iso_resend(programme)}")
            if info["limite"]:
                note = ""
                if info.get("limite_apercu"):
                    note = " (identique à l’aperçu)" if info["limite_apercu"] == info["limite"] else \
                        f" (RECALCULÉE : l’aperçu disait {date_fr(info['limite_apercu'], ref=now)})"
                lignes.append(f"  Heure limite de réponse : {date_fr(info['limite'], ref=now)} (heure de Paris){note}")
            if modele in ("paroles", "paroles-modifiees"):
                lignes.append("  Bouton « Lire et valider mes paroles » : " + ("oui (espace paroles)" if info.get("lien_paroles")
                              else "non (le client valide en répondant OK)"))
                if info.get("lien_paroles"):
                    lignes.append("  Page « Mes paroles » : " + (f"à jour (version {a.version})" if not publication else
                                  f"À PUBLIER avant l’envoi réel ({publication}) : lien_paroles.py publier, puis EnregistrerParoles"))
            if modele in ("cadeau", "cadeau-parti") and not a.a:
                lignes.append("  Canal cadeau : Resend (la tâche Mechanic ne doit pas envoyer ce cadeau)")
            lignes.append(f"  Clé anti-doublon : {idem}")
            return "\n".join(lignes)

        if a.dry_run:
            ap = dossier / "emails" / "apercu"
            meta = {"apercu_le": iso_paris(now), "limite_reponse": iso_paris(info["limite"]) if info["limite"] else None,
                    "note": "Aperçu : rien n’a été envoyé. L’envoi réel reprend cette heure limite s’il a lieu dans le "
                            "quart d’heure ; sinon il la recalcule et le dit."}
            req = requete_lisible("POST", config["api"].rstrip("/") + "/emails", corps, idem, meta)
            ecrire(ap / f"{nom_fichier}.requete.json", json.dumps(req, ensure_ascii=False, indent=2) + "\n")
            ecrire(ap / f"{nom_fichier}.html", info["html"])
            ecrire(ap / f"{nom_fichier}.txt", info["texte"])
            sortie(resume())
            sortie(f"Essai à blanc : rien n’a été envoyé. Requête exacte (sans la clé) : {ap / (nom_fichier + '.requete.json')}")
            sortie(f"Aperçus : {ap / (nom_fichier + '.html')} et {ap / (nom_fichier + '.txt')}")
            return OK

        deja = j.par_cle(idem)
        if deja and deja.get("statut") in ("envoye", "programme", "annule"):
            etat = {"envoye": "déjà envoyé", "programme": "déjà programmé", "annule": "annulé"}[deja["statut"]]
            raise Arret(E_DEJA, f"{modele} v{a.version} : {etat} le {deja.get('maj_le')} (id {deja.get('id')}). "
                                f"Rien n’a été renvoyé. Nouvelle version : --version {a.version + 1}.")
        if deja and deja.get("statut") == "en_cours":
            vieux = now - datetime.fromisoformat(deja.get("maj_le") or deja.get("cree_le"))
            if vieux > timedelta(hours=23):
                raise Arret(E_DEJA, f"{modele} v{a.version} : un envoi a été interrompu il y a plus de 23 h (la clé "
                                    f"anti-doublon de Resend ne dure que 24 h). Regardez dans resend.com → Emails s’il est "
                                    f"parti ; sinon relancez avec --version {a.version + 1}.")
        if cloud() and not getattr(a, "preparer", False):
            pret = deja and deja.get("statut") == "en_cours" and deja.get("requete") and (dossier / deja["requete"]).exists()
            if not pret or not journal_range(dossier, j):
                raise Arret(E_USAGE, f"{modele} v{a.version} (cloud) : l’envoi doit d’abord être préparé (--preparer) puis "
                                     f"rangé dans Shopify (dossier_shopify.py ranger {a.dossier}) : sinon une coupure après "
                                     f"l’envoi ferait partir un 2e email au passage suivant. Rien n’a été envoyé.")
        if deja and deja.get("statut") == "en_cours" and deja.get("requete") and (dossier / deja["requete"]).exists():
            # Coupure, 5xx, 409 « requête identique en cours », redirection ou réponse illisible : l'email est peut-être
            # parti. On renvoie EXACTEMENT la même requête (même clé, même contenu) : Resend renvoie alors l'id d'origine
            # sans envoyer une 2e fois.
            ancienne = json.loads((dossier / deja["requete"]).read_text(encoding="utf-8"))["corps"]
            corps = ancienne
            programme = lire_date(ancienne["scheduled_at"]) if ancienne.get("scheduled_at") else None
            if programme and programme < now + MIN_AVANCE:
                raise Arret(E_DATE, f"{modele} v{a.version} : l’envoi interrompu était programmé pour "
                                    f"{date_fr(programme, ref=now)}, déjà passé. Regardez dans resend.com → Emails s’il est "
                                    f"parti ; sinon relancez avec --version {a.version + 1}.")
            info["objet"], info["a"] = ancienne.get("subject", info["objet"]), (ancienne.get("to") or [info["a"]])[0]
            info["limite"] = lire_date(deja["limite_reponse"]) if deja.get("limite_reponse") else None
            info["limite_apercu"] = None
            if getattr(a, "preparer", False):
                sortie(resume())
                sortie(f"Déjà préparé (« en_cours » dans {j.chemin}) : rien n’est parti. Rangez le dossier, puis relancez "
                       f"la même commande sans --preparer : elle enverra exactement cette requête.")
                return OK
            dire("Reprise d’un envoi interrompu : même contenu, même clé anti-doublon (pas de double envoi possible).")
            entree = deja
            j.historique(entree, "reprise", now)
        else:
            # Nouvel envoi, ou nouvel essai après un refus (rien n'est parti) : contenu recalculé.
            if info.get("limite_apercu") and info["limite_apercu"] != info["limite"]:
                dire(f"Attention : heure limite RECALCULÉE, {date_fr(info['limite'], ref=now)} au lieu de "
                     f"{date_fr(info['limite_apercu'], ref=now)} sur l’aperçu (envoi plus d’un quart d’heure après "
                     f"l’aperçu ; la fenêtre de {config['fenetre_relecture_heures']} h est gardée).")
            entree = deja or {}
            entree.update({"modele": modele, "code": MODELES[modele][0], "version": a.version, "cle": idem,
                           "test": bool(a.a), "a": info["a"], "objet": info["objet"], "statut": "en_cours",
                           "programme_pour": iso_paris(programme) if programme else None,
                           "limite_reponse": iso_paris(info["limite"]) if info["limite"] else None})
            if empreinte:
                entree["empreinte"] = empreinte
            if info["langue"] != "fr":
                entree["langue"] = info["langue"]
            entree.setdefault("cree_le", iso_paris(now))
            if MODELES[modele][2]:
                entree["lie"] = MODELES[modele][2]
            if modele == "cadeau-parti":
                entree["lie_a"] = "cadeau"
            rep = dossier / "emails"
            ecrire(rep / f"{nom_fichier}.html", info["html"])
            ecrire(rep / f"{nom_fichier}.txt", info["texte"])
            req = requete_lisible("POST", config["api"].rstrip("/") + "/emails", corps, idem)
            ecrire(rep / f"{nom_fichier}.requete.json", json.dumps(req, ensure_ascii=False, indent=2) + "\n")
            entree["requete"] = f"emails/{nom_fichier}.requete.json"
            entree["fichiers"] = {"html": f"emails/{nom_fichier}.html", "texte": f"emails/{nom_fichier}.txt"}
            if not deja:
                j.emails.append(entree)
            j.historique(entree, "preparation" if not deja else "nouvel essai", now)
            j.enregistrer()
            if getattr(a, "preparer", False):
                # Cloud (boutique/ROUTINE-CLOUD.md §4.8) : l'état « en_cours » et la requête exacte sont notés AVANT
                # l'envoi. Une fois rangés dans Shopify, une coupure après l'envoi ne peut plus provoquer un 2e email :
                # le passage suivant rejoue la même requête (même clé anti-doublon), ou s'arrête après 23 h.
                sortie(resume())
                sortie(f"Préparé ✓ : RIEN n’est parti. « en_cours » et la requête exacte notés dans {j.chemin}. Rangez "
                       f"maintenant (dossier_shopify.py ranger {a.dossier}), puis relancez la même commande sans --preparer.")
                return OK
        try:
            rep = appeler(config, "POST", "/emails", cle, corps, idem)
        except Arret as e:
            # 5xx, réseau, 409 « en cours », 3xx, réponse illisible : peut-être parti -> reste « en_cours » (reprise à
            # l'identique). Sinon refusé (rien n'est parti) : « echec ».
            entree["statut"] = "en_cours" if e.code == E_SERVEUR else "echec"
            entree["erreur"] = masquer(e.message.splitlines()[0])
            j.historique(entree, "erreur", now, entree["erreur"])
            j.enregistrer()
            raise
        ident = str(rep.get("id") or "")
        if not ident:
            raise Arret(E_SERVEUR, "Resend n’a pas renvoyé d’identifiant : vérifiez dans resend.com → Emails avant de relancer.")
        entree.update(id=ident, statut="programme" if programme else "envoye", erreur=None)
        j.historique(entree, "programmation" if programme else "envoi", now, ident)
        j.enregistrer()
        if info["limite"] and not a.a:
            ecrire_brief_limite(dossier, info["limite"], now)
        sortie(resume())
        sortie(("Programmé" if programme else "Envoyé") + f" ✓ id Resend : {ident} (noté dans {j.chemin})")
        return OK
    finally:
        j.fermer()


def cible(j, modele, ident=None):
    if ident:
        e = next((x for x in j.emails if x.get("id") == ident), None)
        if not e:
            raise Arret(E_USAGE, f"id {ident} absent du journal de ce dossier")
        return e
    cands = [e for e in j.derniers(modele) if e.get("id")]
    if not cands:
        raise Arret(E_USAGE, f"aucun email « {modele} » envoyé ou programmé dans le journal de ce dossier")
    return cands[-1]


def consignes_a_la_main(a, action, emails, quand, now):
    """Clé « envoi seulement » : ce qu'il faut faire dans resend.com, email par email, puis comment le noter."""
    faire = "Reschedule (nouvelle date)" if action == "reschedule" else "Cancel"
    l = [f"→ Avec une clé « envoi seulement », faites-le à la main dans resend.com → Emails (cherchez chaque "
         f"identifiant, bouton {faire}) :"]
    for e in emails:
        prog = e.get("programme_pour")
        l.append(f"   - {e.get('code')} {e['modele']} v{e.get('version')} · id {e['id']} · programmé pour le "
                 f"{date_fr(datetime.fromisoformat(prog), ref=now) if prog else '?'}"
                 + (f" → nouvelle date : {date_fr(quand, ref=now)} (heure de Paris)" if quand else " → à annuler"))
    l.append("  Puis notez CHAQUE email réellement changé, un par un (le journal ne doit dire que ce qui est vrai) :")
    for e in emails:
        fin = f"--le {iso_paris(quand)}" if action == "reschedule" else "--oui"
        l.append(f"   python3 pipeline/email_resend.py {action} {a.dossier} {e['modele']} --id {e['id']} {fin} --seul --deja-fait")
    l.append("  Ou ajoutez la clé de gestion RESEND_API_KEY_GESTION (« Full access ») : boutique/RESEND.md §5.")
    return "\n".join(l)


def cmd_modifier(a, config, action):
    dossier = Path(a.dossier).resolve()
    modele = nom_modele(a.modele)
    now = maintenant()
    if action == "cancel" and not (a.oui or a.dry_run):
        raise Arret(E_USAGE, "annulation DÉFINITIVE (un email annulé ne peut plus être reprogrammé) : "
                             "ajoutez --oui pour confirmer, ou utilisez « reschedule » pour changer la date.")
    j = Journal(dossier).ouvrir()
    try:
        principal = cible(j, modele, a.id)
        # --deja-fait : seul l'email nommé est noté ; un email lié se note à part, après l'avoir vraiment changé
        seul = a.seul or a.deja_fait
        lies = [e for e in j.emails if e.get("lie_a") == principal.get("modele") and e.get("id")
                and not e.get("test") and e.get("statut") == "programme"]
        a_traiter = []
        for e in [principal] + ([] if seul else lies):
            st = e.get("statut")
            if st == "programme":
                a_traiter.append(e)
            elif action == "cancel" and st == "annule":
                # annulation déjà faite (ex. au passage précédent, avant une panne) : on passe à la suite
                dire(f"{e['modele']} v{e.get('version')} : déjà annulé, rien à refaire.")
            else:
                etat = {"envoye": "déjà parti", "annule": "annulé (définitif)", "echec": "refusé par Resend (jamais parti)",
                        "en_cours": "envoi interrompu (état inconnu : regardez dans resend.com)"}.get(st, st)
                raise Arret(E_DEJA, f"{e['modele']} v{e.get('version')} : {etat} — rien à "
                                    f"{'reprogrammer' if action == 'reschedule' else 'annuler'}.")
        if not a_traiter:
            raise Arret(E_DEJA, "tout est déjà annulé : rien n’a été renvoyé à Resend.")
        quand = None
        if action == "reschedule":
            if not a.le:
                raise Arret(E_USAGE, "--le DATE obligatoire")
            if a.le == "auto":
                iso = (lire_brief(dossier).get("cadeau") or {}).get("envoi_iso")
                if not iso:
                    raise Arret(E_USAGE, "--le auto : pas de date dans brief.json → cadeau.envoi_iso")
                quand = lire_date(iso, "date du cadeau")
            else:
                quand = lire_date(a.le, "--le")
            controler_programmation(quand, now)
        cle = None
        if not (a.dry_run or a.deja_fait):
            cle, _ = charger_cle("gestion")
        for i, e in enumerate(a_traiter):
            if action == "reschedule":
                chemin, corps, methode = f"/emails/{e['id']}", {"scheduled_at": iso_resend(quand)}, "PATCH"
            else:
                chemin, corps, methode = f"/emails/{e['id']}/cancel", None, "POST"
            if a.dry_run:
                ap = dossier / "emails" / "apercu"
                req = requete_lisible(methode, config["api"].rstrip("/") + chemin, corps, None)
                f = ap / f"{e['modele']}-v{e.get('version')}.{action}.requete.json"
                ecrire(f, json.dumps(req, ensure_ascii=False, indent=2) + "\n")
                sortie(f"Essai à blanc : {methode} {chemin}" + (f" → {date_fr(quand, ref=now)} (heure de Paris)" if quand else "")
                       + f". Requête : {f}")
                continue
            if not a.deja_fait:
                try:
                    appeler(config, methode, chemin, cle, corps)
                except Arret as err:
                    if err.code == E_CLE and "restricted_api_key" in err.message:
                        raise Arret(E_CLE, err.message.splitlines()[0] + "\n"
                                    + consignes_a_la_main(a, action, a_traiter[i:], quand, now))
                    raise
            if action == "reschedule":
                ancien = e.get("programme_pour")
                e["programme_pour"] = iso_paris(quand)
                j.historique(e, "reprogrammation" + (" (faite dans le tableau de bord)" if a.deja_fait else ""), now,
                             f"{ancien} → {e['programme_pour']}")
                sortie(f"{e['modele']} v{e.get('version')} reprogrammé ✓ : {date_fr(quand, ref=now)} (heure de Paris)"
                       + (" — noté dans le journal (fait dans resend.com)" if a.deja_fait else ""))
            else:
                e["statut"] = "annule"
                j.historique(e, "annulation" + (" (faite dans le tableau de bord)" if a.deja_fait else ""), now)
                sortie(f"{e['modele']} v{e.get('version')} annulé ✓ (définitif)"
                       + (" — noté dans le journal (fait dans resend.com)" if a.deja_fait else ""))
            j.enregistrer()
        restants = [e for e in lies if e.get("statut") == "programme"] if seul else []
        for e in restants:
            prog = e.get("programme_pour")
            dire(f"Attention : {e.get('code')} {e['modele']} v{e.get('version')} (id {e['id']}) est toujours programmé pour le "
                 f"{date_fr(datetime.fromisoformat(prog), ref=now) if prog else '?'}"
                 + (" : il annoncera un cadeau parti ! " if action == "cancel" else ". ")
                 + ("S’il a aussi été changé dans resend.com, notez-le : python3 pipeline/email_resend.py "
                    f"{action} {a.dossier} {e['modele']} --id {e['id']} "
                    + (f"--le {iso_paris(quand)}" if action == "reschedule" else "--oui") + " --seul --deja-fait"
                    if a.deja_fait else f"Pour le traiter aussi : relancez sans --seul."))
        return OK
    finally:
        j.fermer()


def cmd_status(a, config):
    dossier = Path(a.dossier).resolve()
    now = maintenant()
    j = Journal(dossier).ouvrir()
    try:
        modele = nom_modele(a.modele) if a.modele else None
        liste = [e for e in j.emails if e.get("id") and (modele is None or e.get("modele") == modele)]
        if not liste:
            sortie("Aucun email avec identifiant Resend dans le journal de ce dossier.")
            return OK
        cle, _ = charger_cle("gestion")
        alerte = False
        for e in liste:
            rep = appeler(config, "GET", f"/emails/{e['id']}", cle)
            ev = str(rep.get("last_event") or "")
            e["etat_resend"] = ev
            e["etat_verifie_le"] = iso_paris(now)
            if ev == "canceled":
                e["statut"] = "annule"
            elif ev in ("sent", "delivered", "delivery_delayed", "bounced", "complained", "failed", "suppressed") \
                    and e.get("statut") == "programme":
                e["statut"] = "envoye"
            prog = e.get("programme_pour")
            ligne = (f"{e.get('code')} {e['modele']} v{e.get('version')}{' (test)' if e.get('test') else ''} → "
                     f"{ETATS_FR.get(ev, ev or '?')}")
            if ev == "scheduled" and prog:
                ligne += f", départ {date_fr(datetime.fromisoformat(prog), ref=now)} (heure de Paris)"
            sortie(ligne + f"  [id {e['id']}]")
            if ev in ("bounced", "failed", "suppressed", "complained"):
                alerte = True
        j.enregistrer()
        if alerte:
            sortie("⚠ Au moins un email n’est pas arrivé : vérifiez l’adresse avec le client (détail dans resend.com → Emails).")
        return OK
    finally:
        j.fermer()


def cmd_verifier(a, config):
    sortie(f"Réglages : {a.config or DOSSIER_MODELES / 'config.json'}")
    sortie(f"  expéditeur : {config.get('expediteur') or '(vide)'}")
    sortie(f"  réponses vers : {config.get('repondre_a') or '(vide)'}")
    sortie(f"  site : {config.get('site')} · logo : {config.get('logo_url') or '(texte, pas d’image)'}")
    sortie(f"  email cadeau envoyé par : {config.get('canal_cadeau')}"
           + (" (la tâche Mechanic ne doit pas l’envoyer aussi)" if config.get("canal_cadeau") == "resend"
              else " (le script refuse cadeau / cadeau-parti)"))
    code = OK
    actives = le.langues_actives(config)
    sortie(f"  langues des emails : {', '.join(actives)} · espace paroles : "
           f"{', '.join(le.espace_paroles_langues(config)) or '(aucune)'} · préfixes des liens : "
           + ", ".join(f"{l} « {le.prefixe(l, config) or '/'} »" for l in actives))
    manquants = [f"{l}/{f}" for l in actives for f in FICHIERS_MODELES if not (DOSSIER_MODELES / l / f).exists()]
    if manquants:
        sortie("  ✗ modèles d’email manquants (ces emails seraient refusés) : " + ", ".join(manquants))
        code = E_USAGE
    try:
        controler_config_envoi(config)
        sortie("  ✓ réglages complets")
    except Arret as e:
        sortie("  ✗ " + e.message)
        code = E_USAGE
    try:
        cle, gestion = charger_cle("envoi")
        if cle == PROXY:
            sortie("Clé d’envoi : ajoutée par le proxy d’Anthropic (RESEND_API_KEY=proxy) : le script n’envoie aucun en-tête "
                   "Authorization ✓")
        else:
            source = "variable RESEND_API_KEY" if os.environ.get("RESEND_API_KEY") else f"fichier {fichier_cle()} (droits 600)"
            sortie(f"Clé d’envoi : trouvée ({source}, {len(cle)} caractères, jamais affichée) ✓")
        sortie("Clé de gestion (status / reschedule / cancel) : " + ("trouvée ✓" if gestion else
               "absente — ces 3 actions se feront dans resend.com → Emails (puis --deja-fait), voir RESEND.md §7"))
        if getattr(a, "reseau", False):
            code = max(code, verifier_reseau(config, cle))
    except Arret as e:
        sortie("Clé : ✗ " + e.message)
        code = e.code
    return code


def verifier_reseau(config, cle):
    """Une requête GET /domains (rien n'est envoyé) : 401 restricted_api_key = clé « envoi seulement » présente."""
    entetes = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if cle != PROXY:
        entetes["Authorization"] = f"Bearer {cle}"
    req = urllib.request.Request(config["api"].rstrip("/") + "/domains", method="GET", headers=entetes)
    try:
        with OUVREUR.open(req, timeout=30) as r:
            r.read()
        sortie("Resend : clé complète (« Full access ») acceptée ✓ (le cloud n’a besoin que d’une clé « Sending access »)")
        return OK
    except urllib.error.HTTPError as e:
        brut = e.read() or b""
        try:
            rep = json.loads(brut.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            rep = {}
        nom = str(rep.get("name") or "") if isinstance(rep, dict) else ""
        if e.code == 401 and nom == "restricted_api_key":
            sortie("Resend : clé « envoi seulement » présente ✓ (401 restricted_api_key, normal pour cette clé)")
            return OK
        if e.code == 401 and nom == "missing_api_key":
            sortie("Resend : ✗ clé absente : " + ("le proxy n’a rien ajouté (API credential « Resend envoi » à vérifier, "
                                                   "boutique/ROUTINE-CLOUD.md §8.1)" if cle == PROXY else "requête sans clé"))
            return E_CLE
        if e.code in (401, 403) and ("api_key" in nom or "host_not_allowed" not in brut.decode("utf-8", "replace")):
            sortie(f"Resend : ✗ clé refusée ({e.code} {nom or '?'})")
            return E_CLE
        sortie(f"Resend : ✗ réponse inattendue ({e.code} {nom or brut[:80].decode('utf-8', 'replace')})")
        return E_SERVEUR
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
        sortie(f"Resend : ✗ injoignable ({getattr(e, 'reason', e)})")
        return E_SERVEUR


# ----------------------------------------------------------------------------------------------------------
# Ligne de commande (messages en français)
# ----------------------------------------------------------------------------------------------------------
TRADUCTIONS = {
    "usage: ": "usage : ",
    "show this help message and exit": "affiche cette aide",
    "positional arguments": "arguments",
    "optional arguments": "options",
    "options": "options",
    "the following arguments are required: %s": "il manque : %s",
    "invalid choice: %(value)r (choose from %(choices)s)": "choix invalide : %(value)r (possibles : %(choices)s)",
    "expected one argument": "attend une valeur",
    "unrecognized arguments: %s": "option inconnue : %s",
    "invalid %(type)s value: %(value)r": "valeur invalide : %(value)r",
    "argument %(argument_name)s: %(message)s": "%(argument_name)s : %(message)s",
}
argparse._ = lambda texte: TRADUCTIONS.get(texte, texte)   # messages d'argparse en français


class Analyseur(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"Commande incorrecte : {message}", file=sys.stderr)
        sys.exit(E_USAGE)


def analyseur():
    p = Analyseur(prog="email_resend.py", description="Emails Tadasong par Resend (voir boutique/RESEND.md).",
                  formatter_class=argparse.RawDescriptionHelpFormatter,
                  epilog="Modèles : paroles (E2), paroles-modifiees (E2b), tada (E3), cadeau (E4), cadeau-parti (E5).\n"
                         "Codes de sortie : 0 fait, 1 commande/données, 2 clé, 3 date, 4 refus Resend, 5 quota, "
                         "6 Resend/réseau indisponible (relancer : même requête), 7 déjà fait, 8 erreur inattendue.")
    p.add_argument("--config", help="réglages (défaut : pipeline/emails/config.json)")
    sp = p.add_subparsers(dest="commande", metavar="commande", parser_class=Analyseur)
    sp.required = True

    def envoi(nom, aide, avec_date):
        s = sp.add_parser(nom, help=aide, description=aide)
        s.add_argument("dossier", help="dossier de la chanson (commandes/1001)")
        s.add_argument("modele", help="paroles | paroles-modifiees | tada | cadeau | cadeau-parti")
        if avec_date:
            s.add_argument("--le", required=True, help="date d’envoi : 2026-12-24T08:00 (heure de Paris), ISO avec décalage, ou auto")
        s.add_argument("--dry-run", action="store_true", help="n’envoie rien : écrit la requête exacte et les aperçus")
        s.add_argument("--preparer", action="store_true",
                       help="cloud : note l’envoi « en_cours » et sa requête exacte dans le journal SANS rien envoyer ; "
                            "ranger (dossier_shopify.py), puis relancer la même commande sans --preparer")
        s.add_argument("--version", type=int, help="version de l’email (défaut 1 ; paroles-modifiees : la suivante)")
        s.add_argument("--a", metavar="EMAIL", help="test : envoie à cette adresse (objet préfixé [TEST])")
        s.add_argument("--question", action="append", help="question au client, en tête de l’email des paroles (répétable)")
        s.add_argument("--sans-prononciation", action="store_true", help="ne pas demander « Le prénom sera chanté … »")
        s.add_argument("--limite", help="heure limite de réponse (défaut : maintenant + 12 h, au quart d’heure supérieur)")
        s.add_argument("--livraison", help="date de livraison au plus tard à afficher (paroles)")
        s.add_argument("--changements", help="paroles-modifiees : ce qui a changé")
        s.add_argument("--lien", help="lien de la page (défaut : brief.json → page_cadeau.url)")
        s.add_argument("--etiquettes", help="étiquettes Shopify de la commande, séparées par des virgules (cadeau : "
                                            "cadeau-envoye / cadeau-annule bloquent l’envoi)")

    envoi("send", "envoyer maintenant", False)
    envoi("schedule", "programmer un envoi (30 jours maximum)", True)
    for nom, aide in (("reschedule", "changer la date d’un email programmé"), ("cancel", "annuler un email programmé (définitif)")):
        s = sp.add_parser(nom, help=aide, description=aide)
        s.add_argument("dossier")
        s.add_argument("modele")
        if nom == "reschedule":
            s.add_argument("--le", required=True, help="nouvelle date (ou auto = brief.json → cadeau.envoi_iso)")
        else:
            s.add_argument("--oui", action="store_true", help="confirme l’annulation définitive")
        s.add_argument("--id", help="identifiant Resend précis (défaut : le dernier de ce modèle)")
        s.add_argument("--seul", action="store_true", help="ne pas toucher à l’email lié (cadeau → cadeau-parti)")
        s.add_argument("--deja-fait", action="store_true", help="déjà fait dans resend.com : noter seulement CET email "
                                                                    "dans le journal (l’email lié se note à part)")
        s.add_argument("--dry-run", action="store_true")
    s = sp.add_parser("status", help="état des emails chez Resend", description="état des emails chez Resend")
    s.add_argument("dossier")
    s.add_argument("modele", nargs="?")
    s = sp.add_parser("verifier", help="contrôle la clé et les réglages, sans réseau (sauf --reseau)")
    s.add_argument("--reseau", action="store_true", help="demande à Resend si la clé est acceptée (GET /domains, rien n’est envoyé)")
    return p


def main(argv=None):
    a = analyseur().parse_args(argv)
    try:
        config = lire_config(a.config)
        if a.commande == "verifier":
            return cmd_verifier(a, config)
        if a.commande in ("send", "schedule"):
            if a.a:
                a.a = adresse_email(a.a, "--a")
            return cmd_envoyer(a, config, a.commande == "schedule")
        if a.commande in ("reschedule", "cancel"):
            return cmd_modifier(a, config, a.commande)
        if a.commande == "status":
            return cmd_status(a, config)
    except Arret as e:
        dire(f"✗ {e.message}")
        return e.code
    except KeyboardInterrupt:
        dire("Interrompu. Relancez la même commande : la clé anti-doublon évite un double envoi.")
        return E_SERVEUR
    except Exception:
        dire("✗ Erreur inattendue (détail ci-dessous, clé masquée). Le journal garde l’état : un email en cours sera "
             "repris à l’identique en relançant la même commande. Montrez ce message à Claude.")
        dire(traceback.format_exc())
        return E_BUG
    return E_USAGE


if __name__ == "__main__":
    sys.exit(main())
