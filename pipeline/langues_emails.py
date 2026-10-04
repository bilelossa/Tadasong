#!/usr/bin/env python3
"""Langues des emails Resend, de la page cadeau, du PDF des paroles et de la pochette (zone « emails et production »).

Complète pipeline/langues.py (dates, typographie, noms de sections, possessif, accord de la signature), qui reste la
source commune et n’est pas modifié ici. Bibliothèque standard seulement ; ce module ne lit ni n’écrit aucun fichier.
Le FRANÇAIS rend exactement les textes d’avant (email_resend.py, page_cadeau.py, paroles_pdf.py, make_cover.py) :
les appelants gardent leur ancien code pour « fr » et ne passent ici que pour « en » et « es ».

Quelle langue pour quoi (contrat commun, recherche/international-reperage-2026-10-04.json) :
  brief.langue       (_langue, langue du site au moment de la commande) : emails à l’ACHETEUR (E2, E2b, E3, E5) et
                     espace paroles ;
  brief.langue_chant (_langue_chant, défaut = langue) : paroles, page cadeau, PDF, pochette et email CADEAU (E4) ;
  commande sans ces champs (questionnaire v1) : « fr » partout, comme avant.
Une langue présente mais non prise en charge (ex. « de ») n’est JAMAIS remplacée en silence par le français :
langue_acheteur / langue_chanson renvoient None et l’appelant refuse (rien n’est envoyé ni créé).

Liens (contrat) : espace paroles et liens à l’acheteur = _racine (sans « / » final) + « /pages/… » ;
page cadeau = préfixe de la langue de la chanson (config.json → prefixes) + « /pages/<handle> ».

Fonctions publiques :
  langues_actives(config) · prefixes(config) · prefixe(langue, config) · espace_paroles_langues(config)
  espace_paroles_actif(config, langue)        bouton « Lire et valider » pour cette langue ?
  langue_acheteur(brief) / langue_chanson(brief) / valeur_brute(brief, champ)
  racine_acheteur(brief, config)              « » (français, « / ») ou « /en », « /en-us »…
  localiser(url, prefixe)                     https://tadasong.com/pages/x → https://tadasong.com/en/pages/x
  fuseau_valide(nom) · fuseau_acheteur(brief) · fuseau_cadeau(brief)
  texte(cle, langue, **valeurs)               petits textes construits en Python (TEXTES ci-dessous)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import langues  # noqa: E402

LANGUES = langues.LANGUES                         # ("fr", "en", "es")
PREFIXES_DEFAUT = dict(langues.PREFIXES)          # {"fr": "", "en": "/en", "es": "/es"}
# _racine : « / » ou un préfixe de langue de la boutique (« /en », « /en-us ») : jamais un autre domaine (= lire_commande)
RACINE_RE = re.compile(r"^/(?:[a-z]{2}(?:-[a-z]{2,3})?/?)?$")
PREFIXE_RE = re.compile(r"^(?:/[a-z]{2}(?:-[a-z]{2,3})?)?$")


# --------------------------------------------------------------------------
# Réglages (pipeline/emails/config.json)
# --------------------------------------------------------------------------
def langues_actives(config):
    """config.json → langues_actives ; absent : ["fr"] seulement (prudence : jamais d’anglais ou d’espagnol non voulu)."""
    v = config.get("langues_actives")
    if v is None:
        return ["fr"]
    if not isinstance(v, list) or not v or any(x not in LANGUES for x in v):
        raise ValueError(f"config.json → langues_actives : une liste parmi {list(LANGUES)} (reçu {v!r})")
    return list(v)


def prefixes(config):
    """config.json → prefixes ({"fr": "", "en": "/en", "es": "/es"}) ; absent : préfixes de langues.py."""
    v = config.get("prefixes")
    if v is None:
        return dict(PREFIXES_DEFAUT)
    if not isinstance(v, dict) or any(not isinstance(p, str) or not PREFIXE_RE.match(p) for p in v.values()):
        raise ValueError("config.json → prefixes : {\"fr\": \"\", \"en\": \"/en\", \"es\": \"/es\"} (« » ou « /xx »)")
    return dict(PREFIXES_DEFAUT, **v)


def prefixe(langue, config):
    return prefixes(config).get(langue, "")


def espace_paroles_langues(config):
    """config.json → espace_paroles_langues : langues où l’email E2 porte le bouton de l’espace paroles ; absent : ["fr"]."""
    v = config.get("espace_paroles_langues")
    if v is None:
        return ["fr"]
    if not isinstance(v, list) or any(x not in LANGUES for x in v):
        raise ValueError(f"config.json → espace_paroles_langues : une liste parmi {list(LANGUES)} (reçu {v!r})")
    return list(v)


def espace_paroles_actif(config, langue="fr"):
    """Espace paroles allumé (config.json → espace_paroles) ET prévu pour cette langue (espace_paroles_langues)."""
    return bool(config.get("espace_paroles")) and langue in espace_paroles_langues(config)


# --------------------------------------------------------------------------
# Langues d’une commande (brief.json)
# --------------------------------------------------------------------------
def valeur_brute(brief, champ):
    return str((brief or {}).get(champ) or "").strip()


def langue_acheteur(brief):
    """Langue des emails à l’acheteur : brief.langue ; absente → "fr" (commande v1) ; non prise en charge → None."""
    brute = valeur_brute(brief, "langue")
    return langues.langue_ou_none(brute) if brute else "fr"


def langue_chanson(brief):
    """Langue des paroles, de la page cadeau, du PDF et de l’email cadeau : brief.langue_chant, sinon langue_acheteur."""
    brute = valeur_brute(brief, "langue_chant")
    return langues.langue_ou_none(brute) if brute else langue_acheteur(brief)


def racine_acheteur(brief, config):
    """Préfixe des liens envoyés à l’acheteur : _racine de la commande (« / » → « »), sinon le préfixe de sa langue."""
    r = valeur_brute(brief, "racine")
    if r and RACINE_RE.match(r):
        return r.rstrip("/")
    return prefixe(langue_acheteur(brief) or "fr", config)


def localiser(url, pref):
    """Ajoute le préfixe de langue au début du chemin d’une adresse https (« /en » : …/pages/x → …/en/pages/x).
    Un préfixe de langue déjà présent (/en, /es, /en-us…) est remplacé ; pref « » laisse l’adresse telle quelle."""
    if not pref:
        return url
    u = urlsplit(url)
    chemin = re.sub(r"^/[a-z]{2}(?:-[a-z]{2,3})?(?=/|$)", "", u.path or "")
    return urlunsplit(u._replace(path=pref + (chemin or "")))


def fuseau_valide(nom):
    return langues.fuseau_valide(nom)


def fuseau_acheteur(brief):
    """Fuseau IANA du navigateur de l’acheteur (brief.fuseau) s’il est valide, sinon None (= heure de Paris)."""
    z = valeur_brute(brief, "fuseau")
    return z if z and fuseau_valide(z) else None


def fuseau_cadeau(brief):
    """Fuseau choisi pour l’envoi du cadeau : brief.cadeau_fuseau, sinon brief.fuseau, sinon None."""
    z = valeur_brute(brief, "cadeau_fuseau")
    return z if z and fuseau_valide(z) else fuseau_acheteur(brief)


# --------------------------------------------------------------------------
# Petits textes construits en Python (le reste est dans pipeline/emails/<langue>/)
# « fr » = le texte d’avant, au caractère près (les appelants gardent d’ailleurs leur code français).
# --------------------------------------------------------------------------
TEXTES = {
    # Email des paroles (E2, E2b) : bloc des paroles
    "paroles_intro": {"fr": "Les paroles complètes, telles qu’elles seront chantées.",
                      "en": "The full lyrics, exactly as they will be sung.",
                      "es": "La letra completa, tal como se cantará."},
    "paroles_reprise": {"fr": "(même texte que plus haut)", "en": "(same as above)", "es": "(igual que arriba)"},
    "paroles_etiquette": {"fr": "Paroles", "en": "Lyrics", "es": "Letra"},
    # Questions en tête de l’email des paroles (et sur la page « Mes paroles ») : prononciation du prénom
    "prononciation_debut_1": {"fr": "Le prénom sera chanté ", "en": "The name will be sung ", "es": "El nombre se cantará "},
    "prononciation_debut_n": {"fr": "Les prénoms seront chantés ", "en": "The names will be sung ",
                              "es": "Los nombres se cantarán "},
    "prononciation_fin_1": {"fr": ". C’est bien ça ?", "en": ". Is that right?", "es": ". ¿Está bien?"},
    "prononciation_fin_n": {"fr": ". C’est bien ainsi qu’on les prononce ?", "en": ". Is that how they’re pronounced?",
                            "es": ". ¿Es así como se pronuncian?"},
    "questions_titre_1": {"fr": "Une petite vérification avant de commencer", "en": "One quick check before we start",
                          "es": "Una pequeña comprobación antes de empezar"},
    "questions_titre_n": {"fr": "Quelques vérifications avant de commencer", "en": "A few quick checks before we start",
                          "es": "Algunas comprobaciones antes de empezar"},
    # Email « Ta-da ! » (E3) : fichiers à télécharger, destinataire sans prénom
    "dl_titre": {"fr": "À télécharger sur la page", "en": "To download from the page", "es": "Para descargar en la página"},
    "dl_audio": {"fr": "la chanson en MP3", "en": "the song as an MP3", "es": "la canción en MP3"},
    "dl_audio_v2": {"fr": " (et sa 2e version)", "en": " (plus its 2nd version)", "es": " (y su segunda versión)"},
    "dl_video_premium": {"fr": "le dessin animé de toute la chanson en MP4",
                         "en": "the 3D cartoon of the whole song as an MP4",
                         "es": "la animación 3D de toda la canción en MP4"},
    "dl_video": {"fr": "le clip en MP4", "en": "the music video as an MP4", "es": "el videoclip en MP4"},
    "dl_pdf_illustre": {"fr": "les paroles illustrées à imprimer (PDF)", "en": "the illustrated lyrics to print (PDF)",
                        "es": "la letra ilustrada para imprimir (PDF)"},
    "dl_pdf": {"fr": "les paroles en PDF", "en": "the lyrics as a PDF", "es": "la letra en PDF"},
    "destinataire_tada": {"fr": "la personne qui la reçoit", "en": "Your recipient", "es": "La persona destinataria"},
    # Email « le cadeau est parti » (E5) sans prénom du destinataire
    "destinataire_e5": {"fr": "votre destinataire", "en": "your recipient", "es": "la persona destinataria"},
    "de_destinataire_e5": {"fr": "de votre destinataire", "en": "your recipient’s", "es": "de la persona destinataria"},
    # Page cadeau (onglet, aperçu WhatsApp : jamais de prénom) et textes alternatifs des fichiers
    "seo_titre": {"fr": "Un cadeau t’attend", "en": "A gift is waiting for you", "es": "Un regalo te espera"},
    "seo_description": {"fr": "Une chanson créée rien que pour toi. Ouvre ton cadeau !",
                        "en": "A song created just for you. Open your gift!",
                        "es": "Una canción creada solo para ti. ¡Abre tu regalo!"},
    "alt_video": {"fr": "Le clip de la chanson", "en": "The song’s music video", "es": "El videoclip de la canción"},
    "alt_audio": {"fr": "La chanson", "en": "The song", "es": "La canción"},
    "alt_pdf": {"fr": "Les paroles", "en": "The lyrics", "es": "La letra"},
    "alt_poster": {"fr": "Pochette de la chanson", "en": "The song’s cover art", "es": "La portada de la canción"},
    # PDF des paroles et pochette
    "pdf_surtitre": {"fr": "Une chanson Tadasong", "en": "A Tadasong song", "es": "Una canción Tadasong"},
    "pdf_sous_titre": {"fr": "Chanson personnalisée pour", "en": "A personalized song for",
                       "es": "Una canción personalizada para"},
    "pochette_sous_titre": {"fr": "Chanson personnalisée pour {prenom}", "en": "A personalized song for {prenom}",
                            "es": "Una canción personalizada para {prenom}"},
}


def texte(cle, langue="fr", **valeurs):
    """Texte de TEXTES dans la langue demandée. Une langue sans texte lève KeyError (jamais de repli vers le français)."""
    t = TEXTES[cle][langue]
    return t.format(**valeurs) if valeurs else t


ANONYME_RE = re.compile(r"^(anonyme|anonymous|an[oó]nim[oa])\b", re.I)
# « De la part de : Mamie », « From: Grandma », « De parte de: la abuela » (le questionnaire v2 écrit toujours la forme
# française, lire_commande.py ; les deux autres servent si Claude recopie une signature à la main)
SIGNATURE_RE = re.compile(r"^(?:de la part de|from|de parte de)\s*:\s*(.+)$", re.I)
