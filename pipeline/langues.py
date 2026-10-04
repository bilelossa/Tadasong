#!/usr/bin/env python3
"""Langues de Tadasong : français (langue principale), anglais et espagnol. Données et petites fonctions partagées.

Aucune dépendance : bibliothèque standard de Python 3.9+ (zoneinfo). Ce module ne lit ni n’écrit aucun fichier.
Une commande française garde EXACTEMENT son comportement : chaque fonction appelée avec langue="fr" rend le même
texte que le code français d’avant (email_resend.date_fr, paroles_pdf.typo, email_resend.insecables, phrases du
contrôle des paroles). Les listes françaises du contrôle restent dans controle_paroles.py (inchangées) ; ce module
ajoute seulement les listes anglaises et espagnoles (liste(nom, "fr") les relit dans controle_paroles.py).

Codes de langue : "fr", "en", "es" (2 premières lettres de request.locale.iso_code côté Shopify).
Textes au client : UNE version anglaise neutre (orthographe américaine, mots valables US/UK/CA/AU/IE) et UNE version
espagnole neutre (tutoiement « tú », jamais « vosotros » ni « ustedes »). Les messages pour la personne (rapports,
À CORRIGER, À VÉRIFIER) restent en français.

Fonctions publiques (pour la zone « emails », la page cadeau, le PDF, le contrôle) :
  normaliser_langue(x, defaut="fr")        « en-US », « EN », « es_MX » → "en", "es" ; inconnue ou vide → defaut
  langue_ou_none(x)                         idem, mais None si la langue n’est pas prise en charge
  NOMS_LANGUES[l] / NOMS_LANGUES_NATIFS[l]  « anglais » (pour la personne) / « English »
  zone(nom)                                 ZoneInfo du fuseau IANA (Europe/Paris si absent ou inconnu)
  fuseau_valide(nom)                        True si le fuseau IANA existe
  heure_texte(d, langue)                    fr « 8 h » / « 8 h 15 » · en « 8:00 AM » · es « 8:00 »
  date_texte(instant, fuseau, langue, heure=True, ref=None)
                                            fr « mardi 24 décembre à 8 h » (= email_resend.date_fr)
                                            en « Tuesday, December 24 at 8:00 AM »
                                            es « martes 24 de diciembre a las 8:00 » ; année ajoutée si ≠ année de ref
  ville_fuseau(fuseau, langue)              « New York », « Ciudad de México »…
  mention_fuseau(fuseau, langue)            fr « heure de Paris » / « heure locale, America/Toronto » (inchangé)
                                            en « New York time » · es « hora de Ciudad de México »
  date_et_fuseau(instant, fuseau, langue, ref=None)     date_texte + « (mention_fuseau) »
  typo(t, remplacements=None, langue="fr")  fr = paroles_pdf.typo (espaces fines avant ! ? ; et dans « ») ;
                                            en/es : guillemets “ ”, aucune espace avant la ponctuation
  insecables(t, langue="fr")                fr = email_resend.insecables ; en/es : espaces fines → espaces normales
  citer(x, langue)                          « x » (fr) · “x” (en, es)
  SECTIONS_PDF[langue], nom_section(type, langue, numero=None)   Couplet / Verse / Estrofa…
  nombre_en_lettres(n, langue, apocope=False)    0 à 999 (fr jusqu’à 999 999) ; es apocope : « un », « veintiún »
  ordinal(n, langue, feminin=False, apocope=False)
  age_en_lettres(n, langue)                 « six ans » · « six years old » · « seis años »
  age_present(n, texte_plie, langue)        âge chanté en lettres ? (texte_plie : « mot mot mot », plié)
  liste(nom, langue)                        listes du contrôle par langue : "stop", "occasions", "synonymes_eviter",
                                            "figees_eviter", "marques", "artistes", "passion_mots", "qualite_mots",
                                            "familles", "mots_non_noms"… (voir NOMS_LISTES)
  racine(m, langue), formes_proches(k, langue)   morphologie simple (pluriels, féminins, diminutifs, -ing…)
  PRONONCIATION_STYLE[langue]               mentions exigées dans style.txt (fr : native French pronunciation ;
                                            en : native English pronunciation + clear vocals ; es : native Spanish
                                            pronunciation)
  signature_plurielle(sig, langue), premiere_personne(sig, langue)
  auxiliaire_signature(sig, langue, pluriel=None)   a / ont / avons · has / have / have · ha / han / hemos
  possessif(prenom, langue)                 « de Théo » / « d’Anaïs » · « Emma’s » / « James’ » · « de Ana »
  texte_client(code, langue, **valeurs)     phrases du contrôle des paroles destinées au client (email E2)
"""
from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover (Python < 3.9)
    ZoneInfo = None

LANGUES = ("fr", "en", "es")
DEFAUT = "fr"
NOMS_LANGUES = {"fr": "français", "en": "anglais", "es": "espagnol"}
NOMS_LANGUES_NATIFS = {"fr": "Français", "en": "English", "es": "Español"}
# Préfixes d’adresse de la boutique par langue (les liens envoyés gardent de préférence _racine, posée par le thème).
PREFIXES = {"fr": "", "en": "/en", "es": "/es"}


def langue_ou_none(x):
    """« fr », « FR », « fr-CA », « en_US », « es-419 » → code à 2 lettres s’il est pris en charge, sinon None."""
    t = str(x or "").strip().lower()
    t = re.split(r"[-_\s]", t, maxsplit=1)[0][:2] if t else ""
    return t if t in LANGUES else None


def normaliser_langue(x, defaut=DEFAUT):
    return langue_ou_none(x) or defaut


# --------------------------------------------------------------------------
# Petits outils de pliage (copie de controle_paroles.fold / cle, pour rester sans dépendance circulaire)
# --------------------------------------------------------------------------
_APOS = {ord(c): "'" for c in "’‘ʼʹ`´′＇"}
_APOS.update({ord(c): "-" for c in "‐‑‒–—―−﹘﹣－"})


def fold(s):
    """Minuscules, sans accents, apostrophes et tirets normalisés (« Mamá » → « mama »)."""
    s = unicodedata.normalize("NFC", str(s or "")).translate(_APOS).lower()
    s = s.replace("œ", "oe").replace("æ", "ae").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def cle(s):
    return re.sub(r"[^a-z0-9]", "", fold(s))


def citer(x, langue=DEFAUT):
    """Citation dans une phrase au client : « x » en français, “x” en anglais et en espagnol."""
    return f"« {x} »" if normaliser_langue(langue) == "fr" else f"“{x}”"


# --------------------------------------------------------------------------
# Dates et heures
# --------------------------------------------------------------------------
UTC = timezone.utc
JOURS = {"fr": ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"],
         "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
         "es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]}
MOIS = {"fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
               "novembre", "décembre"],
        "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"],
        "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
               "noviembre", "diciembre"]}
# Fuseaux annoncés « heure de Paris » en français (même liste qu’email_resend.FUSEAUX_COMME_PARIS).
FUSEAUX_COMME_PARIS = {"Europe/Paris", "Europe/Brussels", "Europe/Luxembourg", "Europe/Monaco", "Europe/Zurich",
                       "Europe/Vaduz", "Europe/Berlin", "Europe/Amsterdam", "Europe/Madrid", "Europe/Rome"}


def fuseau_valide(nom):
    if not nom or ZoneInfo is None or not re.fullmatch(r"[A-Za-z]+(?:/[A-Za-z0-9_+-]+)+|UTC|Etc/[A-Za-z0-9_+-]+",
                                                       str(nom)):
        return False
    try:
        ZoneInfo(str(nom))
        return True
    except Exception:
        return False


def zone(nom):
    """ZoneInfo du fuseau IANA donné (objet ZoneInfo accepté) ; Europe/Paris s’il est absent ou inconnu."""
    if ZoneInfo is not None and isinstance(nom, ZoneInfo):
        return nom
    return ZoneInfo(str(nom)) if fuseau_valide(nom) else ZoneInfo("Europe/Paris")


def _instant(x):
    if isinstance(x, datetime):
        return x if x.tzinfo else x.replace(tzinfo=zone("Europe/Paris"))
    d = datetime.fromisoformat(str(x).strip().replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=zone("Europe/Paris"))


def heure_texte(d, langue=DEFAUT):
    """fr « 8 h » / « 8 h 15 » (= email_resend.heure_fr, espaces insécables) · en « 8:00 AM » (insécable avant
    AM / PM) · es « 8:00 » (24 h)."""
    langue = normaliser_langue(langue)
    if langue == "fr":
        return f"{d.hour}\xa0h" if d.minute == 0 else f"{d.hour}\xa0h\xa0{d.minute:02d}"
    if langue == "en":
        h12 = d.hour % 12 or 12
        return f"{h12}:{d.minute:02d}\xa0{'AM' if d.hour < 12 else 'PM'}"
    return f"{d.hour}:{d.minute:02d}"


def date_texte(instant, fuseau="Europe/Paris", langue=DEFAUT, heure=True, ref=None):
    """Date naturelle dans le fuseau donné ; l’année est ajoutée si ce n’est pas celle de ref (défaut : maintenant).
    fr « mardi 24 décembre à 8 h » (« 1er » le premier du mois, identique à email_resend.date_fr)
    en « Tuesday, December 24 at 8:00 AM » (« Tuesday, December 24, 2027 at 8:00 AM »)
    es « martes 24 de diciembre a las 8:00 » (« … de 2027 a las 8:00 », « a la 1:00 »)"""
    langue = normaliser_langue(langue)
    z = zone(fuseau)
    d = _instant(instant).astimezone(z)
    ref = (_instant(ref) if ref is not None else datetime.now(UTC)).astimezone(z)
    autre_annee = d.year != ref.year
    if langue == "fr":
        jour = "1er" if d.day == 1 else str(d.day)
        t = f"{JOURS['fr'][d.weekday()]} {jour}\xa0{MOIS['fr'][d.month - 1]}"
        if autre_annee:
            t += f" {d.year}"
        return t + (f" à {heure_texte(d, 'fr')}" if heure else "")
    if langue == "en":
        t = f"{JOURS['en'][d.weekday()]}, {MOIS['en'][d.month - 1]} {d.day}"
        if autre_annee:
            t += f", {d.year}"
        return t + (f" at {heure_texte(d, 'en')}" if heure else "")
    t = f"{JOURS['es'][d.weekday()]} {d.day} de {MOIS['es'][d.month - 1]}"
    if autre_annee:
        t += f" de {d.year}"
    return t + ((" a la " if d.hour == 1 else " a las ") + heure_texte(d, "es") if heure else "")


# Noms de villes des fuseaux les plus probables (dernier morceau du nom IANA, « _ » → espace, sinon).
VILLES = {
    "en": {"Mexico_City": "Mexico City", "Sao_Paulo": "São Paulo", "Bogota": "Bogotá", "Cancun": "Cancún",
           "Mazatlan": "Mazatlán", "Asuncion": "Asunción", "Merida": "Mérida"},
    "es": {"Paris": "París", "London": "Londres", "Brussels": "Bruselas", "Zurich": "Zúrich", "Geneva": "Ginebra",
           "New_York": "Nueva York", "Los_Angeles": "Los Ángeles", "Mexico_City": "Ciudad de México",
           "Sao_Paulo": "São Paulo", "Bogota": "Bogotá", "Havana": "La Habana", "Cancun": "Cancún",
           "Mazatlan": "Mazatlán", "Asuncion": "Asunción", "Panama": "Panamá", "Dublin": "Dublín",
           "Berlin": "Berlín", "Rome": "Roma", "Lisbon": "Lisboa", "Amsterdam": "Ámsterdam", "Sydney": "Sídney",
           "Canary": "Canarias", "Merida": "Mérida", "Montreal": "Montreal", "Toronto": "Toronto",
           "Philadelphia": "Filadelfia", "Puerto_Rico": "Puerto Rico", "Costa_Rica": "Costa Rica",
           "El_Salvador": "El Salvador", "Santo_Domingo": "Santo Domingo", "La_Paz": "La Paz"},
}


def ville_fuseau(fuseau, langue=DEFAUT):
    """« America/New_York » → « New York » (es « Nueva York ») ; UTC → « UTC »."""
    nom = getattr(zone(fuseau), "key", "Europe/Paris")
    if nom == "UTC" or nom.startswith("Etc/"):
        return "UTC"
    dernier = nom.rsplit("/", 1)[-1]
    return VILLES.get(normaliser_langue(langue), {}).get(dernier, dernier.replace("_", " "))


def mention_fuseau(fuseau="Europe/Paris", langue=DEFAUT):
    """fr : « heure de Paris » (fuseaux de FUSEAUX_COMME_PARIS) sinon « heure locale, America/Toronto »
    (identique à email_resend.precision_zone) · en « New York time » · es « hora de Ciudad de México »."""
    langue = normaliser_langue(langue)
    nom = getattr(zone(fuseau), "key", "Europe/Paris")
    if langue == "fr":
        return "heure de Paris" if nom in FUSEAUX_COMME_PARIS else f"heure locale, {nom}"
    ville = ville_fuseau(nom, langue)
    if langue == "en":
        return "UTC" if ville == "UTC" else f"{ville} time"
    return "hora UTC" if ville == "UTC" else f"hora de {ville}"


def date_et_fuseau(instant, fuseau="Europe/Paris", langue=DEFAUT, ref=None, heure=True):
    """« mardi 24 décembre à 8 h (heure de Paris) » · « Tuesday, December 24 at 8:00 AM (New York time) »."""
    return f"{date_texte(instant, fuseau, langue, heure=heure, ref=ref)} ({mention_fuseau(fuseau, langue)})"


# --------------------------------------------------------------------------
# Typographie
# --------------------------------------------------------------------------
def typo(t, remplacements=None, langue=DEFAUT):
    """Remet les prénoms d’aplomb (remplacements {"Té-o": "Théo"}), retire les parenthèses, apostrophes typographiques.
    fr : identique à paroles_pdf.typo (espace fine insécable U+202F dans « » et avant ! ? ; :).
    en, es : guillemets “ ”, aucune espace avant ! ? ; : (« ¡ » et « ¿ » collés au mot qui suit)."""
    langue = normaliser_langue(langue)
    for a, b in sorted((remplacements or {}).items(), key=lambda kv: -len(kv[0])):
        t = re.sub(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", b, t)
    t = t.replace("(", "").replace(")", "")  # jamais de parenthèses (au cas où)
    t = t.replace("...", "…").replace("'", "’")
    if langue == "fr":
        t = re.sub(r"«\s*", "« ", t)
        t = re.sub(r"\s*»", " »", t)
        t = re.sub(r"\s+([!?;:])", " \\1", t)
        t = re.sub(r"(?<=\w)([!?;])", " \\1", t)
        return re.sub(r"\s{2,}", " ", t).strip()
    t = re.sub(r"«\s*", "“", t)
    t = re.sub(r"\s*»", "”", t)
    t = re.sub(r"\s+([!?;:])", "\\1", t)
    if langue == "es":
        t = re.sub(r"([¡¿])\s+", "\\1", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def insecables(t, langue=DEFAUT):
    """fr : identique à email_resend.insecables (insécables avant ! ? ; : » et après «) ;
    en, es : les espaces fines insécables deviennent des espaces normales (rien d’autre)."""
    if normaliser_langue(langue) == "fr":
        t = t.replace(" ", "\xa0")
        t = re.sub(r" ([!?;:»])", "\xa0\\1", t)
        return re.sub(r"« ", "«\xa0", t)
    return t.replace(" ", " ").replace("\xa0", " ")


# --------------------------------------------------------------------------
# Sections de la chanson (balises Suno toujours en anglais dans paroles.txt)
# --------------------------------------------------------------------------
# (motif de la balise, libellé imprimé, est un refrain) : mêmes motifs que paroles_pdf.SECTIONS (fr identique).
_MOTIFS = [r"(pre[- ]?chorus|pr[ée][- ]?refrain)", r"(post[- ]?chorus|post[- ]?refrain)",
           r"(final|last|dernier) (chorus|refrain)", r"(chorus|refrain|hook)", r"(verse|couplet)", r"(bridge|pont)",
           r"(outro|final|fin|ending)", r"intro"]
_REFRAINS = [False, True, True, True, False, False, False, False]
LIBELLES_SECTIONS = {
    "fr": ["Pré-refrain", "Refrain", "Dernier refrain", "Refrain", "Couplet", "Pont", "Final", "Intro"],
    "en": ["Pre-Chorus", "Chorus", "Final Chorus", "Chorus", "Verse", "Bridge", "Outro", "Intro"],
    "es": ["Pre-estribillo", "Estribillo", "Estribillo final", "Estribillo", "Estrofa", "Puente", "Final", "Intro"],
}
SECTIONS_PDF = {l: [(m, lib, r) for m, lib, r in zip(_MOTIFS, libs, _REFRAINS)] for l, libs in LIBELLES_SECTIONS.items()}
_TYPES = {"prechorus": 0, "postchorus": 1, "finalchorus": 2, "chorus": 3, "verse": 4, "bridge": 5, "outro": 6,
          "intro": 7}


def nom_section(type_, langue=DEFAUT, numero=None):
    """Type de section du contrôle (verse, chorus, prechorus, finalchorus, postchorus, bridge, outro, intro) → libellé
    imprimé (« Couplet 2 », « Verse 2 », « Estrofa 2 »)."""
    libs = LIBELLES_SECTIONS[normaliser_langue(langue)]
    t = libs[_TYPES.get(type_, 4)]
    return f"{t} {numero}" if numero else t


# --------------------------------------------------------------------------
# Nombres en lettres (0 à 999 ; le français va jusqu’à 999 999 comme controle_paroles.en_lettres)
# --------------------------------------------------------------------------
_FR_U = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze",
         "treize", "quatorze", "quinze", "seize"]
_FR_D = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante"}


def _fr_100(n):
    if n < 17:
        return _FR_U[n]
    if n < 20:
        return "dix-" + _FR_U[n - 10]
    d, u = divmod(n, 10)
    if d == 7:
        return "soixante et onze" if n == 71 else "soixante-" + _fr_100(n - 60)
    if d == 8:
        return "quatre-vingts" if u == 0 else "quatre-vingt-" + _FR_U[u]
    if d == 9:
        return "quatre-vingt-" + _fr_100(n - 80)
    if u == 0:
        return _FR_D[d]
    return _FR_D[d] + (" et un" if u == 1 else "-" + _FR_U[u])


def _fr_1000(n):
    c, r = divmod(n, 100)
    if c == 0:
        return _fr_100(r)
    tete = "cent" if c == 1 else _FR_U[c] + " cent"
    return tete + ("s" if c > 1 else "") if r == 0 else tete + " " + _fr_100(r)


def _fr(n):
    if n < 1000:
        return _fr_1000(n)
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        tete = "mille" if m == 1 else re.sub(r"(cent|vingt)s$", r"\1", _fr_1000(m)) + " mille"
        return tete + (" " + _fr_1000(r) if r else "")
    return None


_EN_U = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen").split()
_EN_D = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty", 6: "sixty", 7: "seventy", 8: "eighty", 9: "ninety"}


def _en(n):
    if n < 20:
        return _EN_U[n]
    if n < 100:
        d, u = divmod(n, 10)
        return _EN_D[d] + ("-" + _EN_U[u] if u else "")
    c, r = divmod(n, 100)
    return _EN_U[c] + " hundred" + (" " + _en(r) if r else "")   # orthographe américaine, sans « and »


_ES_U = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
         "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno",
         "veintidós", "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho",
         "veintinueve"]
_ES_D = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
_ES_C = {1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos", 6: "seiscientos",
         7: "setecientos", 8: "ochocientos", 9: "novecientos"}


def _es(n):
    if n < 30:
        return _ES_U[n]
    if n < 100:
        d, u = divmod(n, 10)
        return _ES_D[d] + (" y " + _ES_U[u] if u else "")
    if n == 100:
        return "cien"
    c, r = divmod(n, 100)
    return _ES_C[c] + (" " + _es(r) if r else "")


def nombre_en_lettres(n, langue=DEFAUT, apocope=False):
    """6 → « six » / « six » / « seis » ; None hors limites. es, apocope=True (devant un nom masculin) :
    1 → « un », 21 → « veintiún », 31 → « treinta y un »."""
    langue = normaliser_langue(langue)
    n = int(n)
    if n < 0:
        return None
    if langue == "fr":
        return _fr(n)
    if n > 999:
        return None
    if langue == "en":
        return _en(n)
    t = _es(n)
    if apocope:
        t = re.sub(r"veintiuno$", "veintiún", t)
        t = re.sub(r"(^|\s)uno$", r"\1un", t)
    return t


_EN_ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
           "twelve": "twelfth"}
_ES_ORD_U = ["", "primero", "segundo", "tercero", "cuarto", "quinto", "sexto", "séptimo", "octavo", "noveno"]
_ES_ORD_D = {1: "décimo", 2: "vigésimo", 3: "trigésimo", 4: "cuadragésimo", 5: "quincuagésimo", 6: "sexagésimo",
             7: "septuagésimo", 8: "octogésimo", 9: "nonagésimo"}
_ES_ORD_10 = {11: "undécimo", 12: "duodécimo", 13: "decimotercero", 14: "decimocuarto", 15: "decimoquinto",
              16: "decimosexto", 17: "decimoséptimo", 18: "decimoctavo", 19: "decimonoveno"}


def ordinal(n, langue=DEFAUT, feminin=False, apocope=False):
    """fr « sixième » / « premier » (« première ») · en « sixth », « twenty-first » · es « sexto », « vigésimo
    primero » (apocope : « primer », « tercer » devant un nom masculin ; feminin : « primera », « sexta »)."""
    langue = normaliser_langue(langue)
    n = int(n)
    if n < 1:
        return None
    if langue == "fr":
        if n == 1:
            return "première" if feminin else "premier"
        w = _fr(n)
        if not w:
            return None
        if w.endswith("cinq"):
            return w + "uième"
        if w.endswith("neuf"):
            return w[:-1] + "vième"
        if w.endswith("e") or w.endswith(("cents", "vingts")):
            w = w[:-1]
        return w + "ième"
    if n > 999:
        return None
    if langue == "en":
        w = _en(n)
        if "-" in w.rsplit(" ", 1)[-1]:
            tete, sep, der = w.rpartition("-")
        elif " " in w:
            tete, sep, der = w.rpartition(" ")
        else:
            tete, sep, der = "", "", w
        if der in _EN_ORD:
            der = _EN_ORD[der]
        elif der.endswith("y"):
            der = der[:-1] + "ieth"
        else:
            der += "th"
        return tete + sep + der
    if n >= 100:
        c, r = divmod(n, 100)
        tete = {1: "centésimo", 2: "ducentésimo", 3: "tricentésimo", 4: "cuadringentésimo", 5: "quingentésimo",
                6: "sexcentésimo", 7: "septingentésimo", 8: "octingentésimo", 9: "noningentésimo"}[c]
        reste = ordinal(r, "es", feminin, apocope) if r else ""
        mots_ = (tete + " " + reste).strip()
    elif 10 < n < 20:
        mots_ = _ES_ORD_10[n]
    else:
        d, u = divmod(n, 10)
        mots_ = " ".join(x for x in (_ES_ORD_D.get(d, ""), _ES_ORD_U[u]) if x)
    if feminin:
        mots_ = re.sub(r"o\b", "a", mots_)
    elif apocope:
        mots_ = re.sub(r"(primero|tercero)$", lambda m: m.group(1)[:-1], mots_)
    return mots_


# --------------------------------------------------------------------------
# Âge
# --------------------------------------------------------------------------
# Mots qui suivent l’âge en lettres (pliés). Le français reste contrôlé par controle_paroles (même liste).
UNITES_AGE = {"fr": ("an", "ans", "bougie", "bougies", "printemps", "hivers", "etes"),
              "en": ("year", "years", "candle", "candles", "birthday", "birthdays", "today"),
              "es": ("ano", "anos", "anito", "anitos", "vela", "velas", "velitas", "primaveras", "abriles")}
# Mots qui précèdent l’âge (« turning six », « cumples seis »).
AVANT_AGE = {"fr": (), "en": ("turning", "turn", "turns", "turned", "age", "aged"),
             "es": ("cumples", "cumple", "cumpliste", "cumplira", "cumpliras", "cumplir", "celebras", "festejas")}


def age_en_lettres(n, langue=DEFAUT):
    """Suggestion pour les paroles : « six ans » (« un an ») · « six years old » · « seis años » (« un año »)."""
    langue = normaliser_langue(langue)
    n = int(n)
    if langue == "fr":
        return f"{_fr(n)} an{'s' if n > 1 else ''}"
    if langue == "en":
        return f"{_en(n)} year{'s' if n != 1 else ''} old" if n < 1000 else None
    return f"{nombre_en_lettres(n, 'es', apocope=True)} año{'s' if n != 1 else ''}" if n < 1000 else None


def _plie_lettres(x):
    return fold(x).replace("-", " ")


def age_present(n, texte_plie, langue=DEFAUT):
    """L’âge n est-il chanté en lettres ? texte_plie = vers pliés, ponctuation → espaces, entourés d’espaces
    (format de controle_paroles.ligne_pliee). en : « six years », « turning six », « sixth birthday » ;
    es : « seis años », « cumples seis », « sexto cumpleaños »."""
    langue = normaliser_langue(langue)
    n = int(n)
    if n <= 0:
        return False
    tp = texte_plie
    if langue == "fr":
        mot, ordi = _plie_lettres(_fr(n) or ""), _plie_lettres(ordinal(n, "fr") or "")
        return any(f" {mot} {u} " in tp for u in UNITES_AGE["fr"]) or bool(ordi and f" {ordi} " in tp)
    if langue == "en":
        mots_ = {_plie_lettres(_en(n))} if n < 1000 else set()
        ordis = {_plie_lettres(ordinal(n, "en") or "")} - {""}
        apres = ("birthday", "year", "birthdays")
    else:
        mots_ = {_plie_lettres(nombre_en_lettres(n, "es")), _plie_lettres(nombre_en_lettres(n, "es", True))} \
            if n < 1000 else set()
        ordis = {_plie_lettres(ordinal(n, "es") or ""), _plie_lettres(ordinal(n, "es", apocope=True) or ""),
                 _plie_lettres(ordinal(n, "es", feminin=True) or "")} - {""}
        apres = ("cumpleanos", "cumple", "ano", "aniversario")
    for m in mots_:
        if any(f" {m} {u} " in tp for u in UNITES_AGE[langue]) or any(f" {v} {m} " in tp for v in AVANT_AGE[langue]):
            return True
    return any(f" {o} {a} " in tp for o in ordis for a in apres)


# --------------------------------------------------------------------------
# Nombres écrits en chiffres dans les paroles : suggestions en lettres
# --------------------------------------------------------------------------
NOMBRE_RE = {
    "en": re.compile(r"\d+(?:[.,:]\d+)*(?:\s?(?:st|nd|rd|th|am|pm|a\.m\.|p\.m\.)\b)?", re.I),
    "es": re.compile(r"\d+(?:[.,:]\d+)*(?:\s?(?:\.?[ºª]|er|ro|ra|do|da|to|ta|vo|va|no|na|mo|ma)\b)?"),
}


def suggestion_nombre(txt, langue=DEFAUT):
    """« 6 » → « six » / « seis » ; « 1st » → « first » ; « 3.º » → « tercero » ; « 8:30 » → « eight thirty » /
    « las ocho y treinta ». None si rien de simple à proposer. (Le français garde controle_paroles.suggestion_nombre.)"""
    langue = normaliser_langue(langue)
    t = txt.strip()
    if langue == "en":
        m = re.fullmatch(r"(\d+)\s?(st|nd|rd|th)", t, re.I)
        if m:
            return ordinal(int(m.group(1)), "en")
        m = re.fullmatch(r"(\d{1,2}):(\d{2})(?:\s?(am|pm|a\.m\.|p\.m\.))?", t, re.I)
        if m:
            h, mi = int(m.group(1)), int(m.group(2))
            s = _en(h % 24) + (" o’clock" if mi == 0 else " " + ("oh " + _en(mi) if mi < 10 else _en(mi)))
            return s
    if langue == "es":
        m = re.fullmatch(r"(\d+)\s?(?:\.?[ºª]|er|ro|ra|do|da|to|ta|vo|va|no|na|mo|ma)", t)
        if m:
            return ordinal(int(m.group(1)), "es", feminin=t.endswith(("ª", "ra", "da", "ta", "va", "na", "ma")),
                           apocope=t.endswith("er"))
        m = re.fullmatch(r"(\d{1,2}):(\d{2})", t)
        if m:
            h, mi = int(m.group(1)), int(m.group(2))
            h12 = h % 12 or 12
            s = "la una" if h12 == 1 else "las " + _es(h12)
            return s + (" y " + _es(mi) if mi else "")
    if t.isdigit():
        return nombre_en_lettres(int(t), langue)
    return None


# Abréviations à écrire en entier (le français garde sa liste dans controle_paroles.c_nombres).
ABREVIATIONS_RE = {
    "en": re.compile(r"(?<![\w-])(Mr|Mrs|Ms|Mx|Dr|St|Jr|Sr|Prof|Capt|Sgt|Mt|Ave|Rd|vs|etc|e\.g|i\.e|approx|ft|lb|lbs|"
                     r"oz|km|kg|cm|mm|min|sec|hr|hrs)\."),
    "es": re.compile(r"(?<![\w-])(Sr|Sra|Srta|Sres|Dr|Dra|Dña|Dn|Ud|Uds|Lic|Prof|Av|Avda|Pza|etc|pág|aprox|núm|"
                     r"km|kg|cm|mm|min|seg|hr|hrs)\."),
}


# --------------------------------------------------------------------------
# Balises Suno : toujours en anglais. Balises écrites dans une autre langue = à corriger (Suno les chanterait).
# --------------------------------------------------------------------------
# (motif sur le contenu plié, type de section, suggestion) : même format que controle_paroles.BALISES_FR.
BALISES_TRADUITES = {
    "es": [(r"(estrofa|verso)(\s*\d+)?", "verse", "[Verse {n}]"), (r"pre-?\s?(coro|estribillo)", "prechorus", "[Pre-Chorus]"),
           (r"((coro|estribillo) final|ultimo (coro|estribillo))", "finalchorus", "[Final Chorus]"),
           (r"(coro|estribillo)(\s*\d+)?", "chorus", "[Chorus]"), (r"puente", "bridge", "[Bridge]"),
           (r"(cierre|despedida|final de la cancion)", "outro", "[Outro]"), (r"(introduccion|entrada)", "intro", "[Intro]"),
           (r"(susurr\w*|hablad[oa]|en voz baja)", "modif", "[Whispered]")],
}
# Titre de section écrit sans crochets (le français garde controle_paroles.ENTETE_SANS_CROCHETS).
ENTETE_SANS_CROCHETS = {
    "es": re.compile(r"(estrofa|verso|estribillo|coro|puente|pre-?\s?coro|pre-?\s?estribillo|estribillo final|"
                     r"verse|chorus|bridge|outro|intro|pre-?\s?chorus|final chorus)\s*\d*"),
    "en": re.compile(r"(verse|chorus|bridge|outro|intro|pre-?\s?chorus|final chorus|hook|refrain)\s*\d*"),
}
# Mots qui, entre parenthèses dans le texte d’un client (mode « J’écris mes paroles »), sont une indication de chant.
INDICATIONS_RE = {
    "en": re.compile(r"\b(chorus|choir|all|everyone|together|whisper\w*|spoken|softly|loud|slow\w*|fast|echo|solo|"
                     r"music|instrumental|pause|silence|clap\w*|laugh\w*|repeat|again|x2|end)\b"),
    "es": re.compile(r"\b(coro|todos|juntos|susurr\w*|hablado|suave\w*|fuerte|lento|despacio|rapido|eco|solo|musica|"
                     r"instrumental|pausa|silencio|aplaus\w*|risas?|repetir|otra vez|bis|fin)\b"),
}

# --------------------------------------------------------------------------
# Style Suno (style.txt) : mentions exigées selon la langue des paroles
# --------------------------------------------------------------------------
PRONONCIATION_STYLE = {"fr": ("native French pronunciation",),
                       "en": ("native English pronunciation", "clear vocals"),
                       "es": ("native Spanish pronunciation",)}
MOT_LANGUE_STYLE = {"fr": "french", "en": "english", "es": "spanish"}

# --------------------------------------------------------------------------
# Signature d’un cadeau (« De la part de ») : accord du verbe
# --------------------------------------------------------------------------
_PLURIEL_RE = {
    "fr": re.compile(r"\s(et|&|\+)\s|,|^\s(tes|vos|les|toute? la bande)\s"),
    "en": re.compile(r"\s(and|&|\+)\s|,|^\s(your|the|all)\s"),
    "es": re.compile(r"\s(y|e|&|\+)\s|,|^\s(tus|los|las|toda la familia|todos)\s"),
}
_PREMIERE_RE = {"fr": re.compile(r"^nous\b"), "en": re.compile(r"^we\b"),
                "es": re.compile(r"^(nosotros|nosotras)\b")}
AUXILIAIRES = {"fr": ("a", "ont", "avons"), "en": ("has", "have", "have"), "es": ("ha", "han", "hemos")}


def signature_plurielle(signature, langue=DEFAUT):
    """« Mamie & Papi », « Papa et Maman » → True (fr = email_resend.signature_plurielle sans le réglage manuel) ;
    en « Mom and Dad », « Your cousins » ; es « Papá y Mamá », « Tus primos »."""
    s = " " + str(signature or "").lower() + " "
    return bool(_PLURIEL_RE[normaliser_langue(langue)].search(s))


def premiere_personne(signature, langue=DEFAUT):
    """« Nous… » / « We… » / « Nosotros… » : 1re personne du pluriel."""
    return bool(_PREMIERE_RE[normaliser_langue(langue)].match(str(signature or "").strip().lower()))


def auxiliaire_signature(signature, langue=DEFAUT, pluriel=None):
    """Auxiliaire après la signature : fr a / ont / avons · en has / have / have (« We have ») · es ha / han / hemos.
    Signature vide → singulier. pluriel=True/False force l’accord (réglage cadeau.signature_pluriel)."""
    langue = normaliser_langue(langue)
    sing, plur, nous = AUXILIAIRES[langue]
    if not str(signature or "").strip():
        return sing
    if premiere_personne(signature, langue):
        return nous
    p = pluriel if isinstance(pluriel, bool) else signature_plurielle(signature, langue)
    return plur if p else sing


_VOYELLES = "AEIOUÀÂÄÉÈÊËÎÏÔÖŒÙÛÜaeiouàâäéèêëîïôöœùûü"
_H_ASPIRE = {"harry", "hailey", "haley", "hayley", "hayden", "harley", "holly", "hans", "heidi", "hope", "harper",
             "hunter", "huxley"}


def possessif(prenom, langue=DEFAUT):
    """« la chanson de … » : fr « de Théo » / « d’Anaïs » / « d’Hugo » / « d’Yves » / « de Yanis » (même règle
    qu’email_resend.de) · en « Emma’s » / « James’ » · es « de Ana »."""
    p = str(prenom or "").strip()
    langue = normaliser_langue(langue)
    if langue == "fr":
        premier = re.split(r"[\s-]", p.lower())[0] if p else ""
        elision = bool(re.match(f"[{_VOYELLES}]", p)) \
            or (bool(re.match(f"[Hh][{_VOYELLES}y]", p)) and premier not in _H_ASPIRE) \
            or bool(re.match(f"[Yy][^{_VOYELLES}y]", p))
        return ("d’" if elision else "de ") + p
    if langue == "en":
        return p + ("’" if p.lower().endswith("s") else "’s")
    return "de " + p


# --------------------------------------------------------------------------
# Phrases du contrôle des paroles destinées au client (en tête de l’email E2 / page « Mes paroles »)
# Le français est EXACTEMENT celui d’avant (controle_paroles.py). Codes sans "en"/"es" : contrôles faits en français
# seulement (contrôle allégé en anglais et en espagnol).
# --------------------------------------------------------------------------
TEXTES_CLIENT = {
    "ligne_prononciation": {
        "fr": "Le prénom sera chanté : « {S} ». C’est bien ça ?",
        "en": "The name will be sung like this: “{S}”. Is that right?",
        "es": "El nombre se cantará así: “{S}”. ¿Está bien?",
    },
    "prenom.accent_saisi": {
        "fr": "Vous avez écrit « {P} » sans accent : faut-il l’écrire {prop} ? Pour l’instant, nous l’écrivons "
              "exactement comme vous : « {P} ».",
    },
    "prenom.rare.debut": {"fr": "{P} est un prénom que nous voulons chanter parfaitement : "},
    "prenom.rare.final": {"fr": "le « {fin} » final se prononce-t-il ? Et si « {S} » "},
    "prenom.rare.si": {"fr": "si « {S} » "},
    "prenom.rare.fin": {"fr": "ne se dit pas ainsi, écrivez-nous comment il se prononce (par exemple « ma-èl » pour "
                              "Maël)."},
    "entourage.lien": {
        "fr": "Nous avons présenté {nom} comme « {phrase} » : est-ce bien ça ?",
        "en": "In the song, we introduced {nom} as “{phrase}”. Is that right?",
        "es": "En la canción presentamos a {nom} como “{phrase}”. ¿Es correcto?",
    },
    "appellation.surnom": {"fr": "Nous avons écrit « {appel} » : est-ce bien ainsi que {nom} l’appelle ?"},
    "marques.client_b": {
        "fr": "Dans vos paroles, « {v} » est-il le prénom d’un proche ? S’il s’agit du personnage, nous l’évoquerons à "
              "notre façon : nous ne citons ni personnages ni marques.",
        "en": "In your lyrics, is “{v}” the name of someone close to you? If it’s the character, we’ll evoke it in our "
              "own way: we never name characters or brands.",
        "es": "En tu letra, ¿“{v}” es el nombre de alguien cercano? Si se trata del personaje, lo evocaremos a nuestra "
              "manera: nunca nombramos personajes ni marcas.",
    },
    "accords.client.neutre": {
        "fr": "Vous avez écrit « {w} », qui est au masculin ou au féminin, alors que vous avez choisi « Neutre » : "
              "souhaitez-vous le garder, ou préférez-vous un mot qui convient à tous (par exemple magique, drôle, "
              "formidable) ? Comme demandé, nous chantons votre texte tel quel.",
    },
    "accords.client.genre": {
        "fr": "Vous avez écrit « {w} » alors que vous avez choisi « {g} » : faut-il chanter « {autre} » ? Comme "
              "demandé, nous chantons votre texte tel quel.",
    },
    "mode_b.parentheses": {
        "fr": "Dans vos paroles, « {g} » était entre parenthèses : faut-il le chanter ? Pour l’instant, nous ne le "
              "chantons pas.",
        "en": "In your lyrics, “{g}” was in parentheses: should it be sung? For now, we’re leaving it out.",
        "es": "En tu letra, “{g}” estaba entre paréntesis: ¿hay que cantarlo? Por ahora, no lo cantamos.",
    },
    "marques.client": {
        "fr": "Nous ne citons ni personnages ni marques : « {nom} » est évoqué à notre façon dans la chanson.",
        "en": "We never name characters or brands: “{nom}” is evoked in our own way in the song.",
        "es": "Nunca nombramos personajes ni marcas: “{nom}” aparece evocado a nuestra manera en la canción.",
    },
    "mode_b.marque": {
        "fr": "Nous ne citons ni personnages ni marques : « {noms} » a été remplacé par « {seg_b} ».",
        "en": "We never name characters or brands: “{noms}” was replaced with “{seg_b}”.",
        "es": "Nunca nombramos personajes ni marcas: cambiamos “{noms}” por “{seg_b}”.",
    },
    "mode_b.adaptation": {
        "fr": "Comme demandé, nous avons adapté vos paroles pour la rime et le rythme, en gardant votre idée et vos "
              "phrases clés : relisez-les tranquillement.",
        "en": "As requested, we adapted your lyrics for rhyme and rhythm, keeping your idea and your key lines. Take "
              "your time to read them over.",
        "es": "Como pediste, adaptamos tu letra a la rima y al ritmo, conservando tu idea y tus frases clave. Léela "
              "con calma.",
    },
}


def texte_client(code, langue=DEFAUT, **valeurs):
    """Phrase au client pour ce code, dans la langue demandée (français si la phrase n’existe pas dans cette langue :
    ne pas l’envoyer à un client anglais ou espagnol sans relecture ; le contrôle n’émet ces codes qu’en français)."""
    t = TEXTES_CLIENT[code]
    return t.get(normaliser_langue(langue), t["fr"]).format(**valeurs)


# ==========================================================================
# Listes du contrôle des paroles en anglais et en espagnol (le français reste dans controle_paroles.py)
# Mots écrits pliés (minuscules, sans accents) sauf mention contraire ; les mots composés gardent leur tiret.
# ==========================================================================
STOP = {
    "en": set("""a an the and or but nor of to in on at for with by from into onto over under up down out off about as if so
than then that this these those there here is are was were be been being am i m s t ll re ve d you your yours he him
his she her hers it its we us our ours they them their theirs me my mine who whom whose what which when where why how
all any some each every no not yes do does did done have has had will would shall should can could may might must just
very too also only even still ever never always oh ooh yeah la let lets""".split()),
    "es": set("""el la los las lo un una unos unas y e o u ni de del al a en con por para sin sobre entre hasta desde que
quien quienes cual cuales como cuando donde mi mis tu tus su sus nuestro nuestra nuestros nuestras yo ella ellos ellas
nosotros nosotras me te se nos le les es son era eran fue ser estar esta estan estoy estas este esto eso ese esa esos
esas aqui ahi alli hay muy mas pero si no ya tambien todo toda todos todas tan tanto otro otra cada porque pues asi
oh la""".split()),
}
MOTS_NON_NOMS = {
    "en": STOP["en"] | set("""i you he she it we they me him her us them myself today tomorrow yesterday now then
always sometimes often every each nothing everyone everybody someone christmas easter halloween thanksgiving hanukkah
new year january february march april june july august september october november december monday tuesday
wednesday thursday friday saturday sunday loves love likes like plays play lives live adores adore has have
dear little big best""".split()),
    "es": STOP["es"] | set("""yo tu el ella nosotros nosotras ellos ellas hoy manana ayer ahora siempre nunca cada nada
alguien todos navidad pascua halloween reyes nochebuena enero febrero marzo abril mayo junio julio agosto septiembre
octubre noviembre diciembre lunes martes miercoles jueves viernes sabado domingo ama aman adora adoran gusta juega
juegan vive viven tiene tienen querido querida feliz""".split()),
}
TITRES_CIVILITE = {"en": set("mr mrs ms miss mx dr sir madam mister".split()),
                   "es": set("sr sra srta senor senora senorita don dona dr dra".split())}

# Entourage : découpage, relations (même clés que controle_paroles.FAMILLES), mots autour d’un nom
SEPARATEURS_ENTOURAGE = {
    "en": re.compile(r"[,;/+]|\s+(?i:and)\s+|\s+&\s+|\s+(?i:with)\s+|\.\s+"),
    "es": re.compile(r"[,;/+]|\s+(?i:y|e)\s+|\s+&\s+|\s+(?i:con)\s+|\.\s+"),
}
FAMILLES = {
    "en": {
        "frere": ["brother", "bro", "half-brother", "stepbrother"], "soeur": ["sister", "sis", "half-sister", "stepsister"],
        "cousin": ["cousin"], "ami": ["friend", "buddy", "pal", "bestie", "classmate"],
        "pere": ["dad", "daddy", "father", "papa", "pops"],
        "mere": ["mom", "mommy", "mum", "mummy", "mother", "mama", "momma", "mam"], "parents": ["parents"],
        "grandpere": ["grandpa", "grandfather", "granddad", "grandad", "gramps", "grampa", "granpa", "poppy", "pop-pop",
                      "papaw", "pawpaw"],
        "grandmere": ["grandma", "grandmother", "granny", "gran", "nana", "nan", "nanna", "grammy", "gram", "gramma",
                      "granma", "grandmom", "mamaw", "meemaw"],
        "grandsparents": ["grandparents"], "oncle": ["uncle"], "tante": ["aunt", "auntie", "aunty"],
        "parrain": ["godfather"], "marraine": ["godmother"], "filleul": ["godson", "goddaughter", "godchild"],
        "neveu": ["nephew", "niece"], "nounou": ["nanny", "babysitter", "sitter"], "maitre": ["teacher"],
        "voisin": ["neighbor", "neighbour"], "jumeau": ["twin", "twins"], "bebe": ["baby"],
        "chien": ["dog", "puppy", "pup", "doggy", "doggie"], "chat": ["cat", "kitty", "kitten"],
        "lapin": ["rabbit", "bunny"], "hamster": ["hamster"], "cochondinde": ["guinea pig"],
        "poisson": ["fish", "goldfish"], "tortue": ["turtle", "tortoise"], "cheval": ["horse", "pony"],
        "oiseau": ["bird", "parrot", "budgie", "canary"], "souris": ["mouse"], "furet": ["ferret"],
        "doudou": ["teddy", "plushie", "stuffie", "blankie"],
    },
    "es": {
        "frere": ["hermano", "hermanito"], "soeur": ["hermana", "hermanita"], "cousin": ["primo", "prima"],
        "ami": ["amigo", "amiga", "amiguito", "amiguita", "companero", "companera"],
        "pere": ["papa", "padre", "papi", "papito"], "mere": ["mama", "madre", "mami", "mamita"],
        "parents": ["padres", "papas"], "grandpere": ["abuelo", "abuelito", "yayo", "lito"],
        "grandmere": ["abuela", "abuelita", "yaya", "lita"], "grandsparents": ["abuelos", "abuelitos", "abu", "abue"],
        "oncle": ["tio", "tito"], "tante": ["tia", "tita"], "parrain": ["padrino"], "marraine": ["madrina"],
        "filleul": ["ahijado", "ahijada"], "neveu": ["sobrino", "sobrina"], "nounou": ["ninera"],
        "maitre": ["maestro", "maestra", "profe", "profesor", "profesora"], "voisin": ["vecino", "vecina"],
        "jumeau": ["gemelo", "gemela", "mellizo", "melliza"], "bebe": ["bebe"],
        "chien": ["perro", "perra", "perrito", "perrita", "cachorro"], "chat": ["gato", "gata", "gatito", "gatita", "michi"],
        "lapin": ["conejo", "coneja", "conejito"], "hamster": ["hamster"], "cochondinde": ["cobaya", "cobayo", "cuy"],
        "poisson": ["pez", "pececito"], "tortue": ["tortuga"], "cheval": ["caballo", "yegua", "poni", "pony"],
        "oiseau": ["pajaro", "pajarito", "loro", "periquito", "canario"], "souris": ["raton", "ratoncito"],
        "furet": ["huron"], "doudou": ["peluche", "muneco", "muneca"],
    },
}
GENRE_REL = {
    "en": {"nephew": "m", "niece": "f", "godson": "m", "goddaughter": "f"},
    "es": {"primo": "m", "prima": "f", "amigo": "m", "amiga": "f", "amiguito": "m", "amiguita": "f", "companero": "m",
           "companera": "f", "perro": "m", "perra": "f", "perrito": "m", "perrita": "f", "gato": "m", "gata": "f",
           "gatito": "m", "gatita": "f", "vecino": "m", "vecina": "f", "gemelo": "m", "gemela": "f", "mellizo": "m",
           "melliza": "f", "ahijado": "m", "ahijada": "f", "sobrino": "m", "sobrina": "f", "maestro": "m",
           "maestra": "f", "profesor": "m", "profesora": "f", "conejo": "m", "coneja": "f"},
}
DETERMINANTS = {
    "en": set("his her my your our their the a an and with also who is are has have its two three four five".split()),
    "es": set("su sus mi mis tu tus nuestro nuestra nuestros nuestras el la los las un una unos unas y e con tambien "
              "que es son tiene tienen dos tres cuatro cinco".split()),
}
DET_SIMPLES = {"en": set("the a an his her my your our their its".split()),
               "es": set("el la los las un una unos unas su sus mi mis tu tus nuestro nuestra nuestros nuestras".split())}
ADJ_RELATION = {
    "en": set("little big best older younger oldest youngest baby dear old new sweet beloved half step".split()),
    "es": set("pequeno pequena pequenos pequenas peque gran grande grandes mayor menor mejor querido querida queridos "
              "queridas viejo vieja nuevo nueva".split()),
}
PARENTS_MOTS = {"en": ["dad", "mom", "mum", "father", "mother", "daddy", "mommy", "mummy"],
                "es": ["papa", "mama", "padre", "madre", "papi", "mami"]}

# Occasions : mêmes clés que controle_paroles.OCCASIONS (libellés français canoniques du questionnaire)
OCCASIONS = {
    "en": {
        "anniversaire": ["birthday", "candle", "cake", "party", "happy birthday", "blow out", "make a wish"],
        "noel": ["Christmas", "Santa", "sleigh", "reindeer", "snowflake", "snow", "Christmas tree", "December", "elf",
                 "jingle", "mistletoe", "stocking", "holiday"],
        "naissance": ["born", "birth", "welcome", "newborn", "cradle", "arrived", "arrival", "new baby", "baby",
                      "first cry", "came into the world"],
        "histoire du soir": ["night", "sleep", "dream", "star", "moon", "goodnight", "good night", "pillow", "bed",
                             "lullaby", "close your eyes", "sleepy", "tuck"],
        "juste pour dire je t'aime": ["love", "heart", "I love you", "hug", "adore"],
    },
    "es": {
        "anniversaire": ["cumpleaños", "vela", "pastel", "tarta", "torta", "fiesta", "feliz cumpleaños", "soplar",
                         "sopla", "pide un deseo"],
        "noel": ["Navidad", "Papá Noel", "Santa", "trineo", "reno", "copo", "nieve", "árbol de Navidad", "diciembre",
                 "Nochebuena", "Reyes", "villancico", "duende"],
        "naissance": ["nacimiento", "nació", "naciste", "nacer", "bienvenido", "bienvenida", "cuna", "recién nacido",
                      "recién nacida", "llegada", "llegaste", "bebé", "viniste al mundo"],
        "histoire du soir": ["noche", "dormir", "duerme", "duérmete", "sueño", "sueña", "estrella", "luna",
                             "buenas noches", "almohada", "cama", "arrullo", "nana", "cierra los ojos"],
        "juste pour dire je t'aime": ["amor", "quiero", "corazón", "te quiero", "te amo", "cariño", "abrazo"],
    },
}

# « À éviter » : familles de mots, mêmes clés (concepts) que controle_paroles.SYNONYMES_EVITER. Le premier mot de
# chaque liste est le mot de base de la langue. Un mot de la famille chanté = sujet chanté = à corriger.
SYNONYMES_EVITER = {
    "en": {
        "dinosaure": ["dinosaur", "dino", "t-rex", "trex", "tyrannosaurus", "triceratops", "diplodocus", "raptor",
                      "velociraptor", "brachiosaurus", "stegosaurus", "pterodactyl", "pteranodon", "jurassic"],
        "mort": ["death", "die", "dies", "died", "dying", "dead", "deceased", "funeral", "grave"],
        "araignee": ["spider", "tarantula", "arachnid"],
        "serpent": ["snake", "serpent", "viper", "cobra", "boa", "python", "rattlesnake", "adder"],
        "loup": ["wolf", "wolves", "werewolf"], "fantome": ["ghost", "phantom", "spook", "spooky", "haunted"],
        "sorciere": ["witch", "warlock", "witchcraft"], "monstre": ["monster", "monstrous"],
        "maladie": ["illness", "ill", "sick", "sickness", "disease", "hospital"], "hopital": ["hospital", "sick", "ill"],
        "divorce": ["divorce", "divorced", "separated", "separation"], "requin": ["shark"],
        "noir": ["dark", "darkness"],
    },
    "es": {
        "dinosaure": ["dinosaurio", "dino", "tiranosaurio", "t-rex", "trex", "triceratops", "diplodocus", "raptor",
                      "velociraptor", "braquiosaurio", "estegosaurio", "pterodáctilo", "pteranodon", "jurásico"],
        "mort": ["muerte", "morir", "muere", "mueren", "murió", "muerto", "muerta", "fallecer", "falleció",
                 "fallecido", "fallecida", "difunto", "difunta", "entierro", "funeral"],
        "araignee": ["araña", "tarántula", "arácnido"],
        "serpent": ["serpiente", "víbora", "cobra", "boa", "pitón", "culebra"],
        "loup": ["lobo", "loba", "lobito", "lobezno"], "fantome": ["fantasma", "espectro", "aparecido"],
        "sorciere": ["bruja", "brujo", "brujita", "brujería", "hechicera", "hechicero"],
        "monstre": ["monstruo", "monstruoso", "monstruosa"], "maladie": ["enfermedad", "enfermo", "enferma", "hospital"],
        "hopital": ["hospital", "enfermo", "enferma"],
        "divorce": ["divorcio", "divorciado", "divorciada", "divorciados", "separación", "separados"],
        "requin": ["tiburón"], "noir": ["oscuridad", "oscuro", "oscura"],
    },
}
# Expressions figées : « Father Christmas » n’est pas « father », « Papá Noel » n’est pas « papá ».
FIGEES_EVITER = {"en": {("father", "christmas"), ("mother", "nature"), ("mother", "earth"), ("mother", "goose")},
                 "es": {("papa", "noel"), ("madre", "naturaleza"), ("madre", "tierra"), ("padre", "nuestro")}}
# Début des consignes « À éviter » à retirer (« no spiders », « nada de arañas »), sur le texte plié.
PREFIXES_EVITER = {
    "en": re.compile(r"^(?:(?:do not|don't|dont|never|please don't|please do not|no need to) (?:say|mention|talk about|"
                     r"use|include|name|bring up)|nothing about|no mention of|avoid mentioning|avoid|no|not|without|never|"
                     r"the word|the words|the topic|the subject|please|thanks|thank you|anything about|any|about|the|a|"
                     r"an|his|her|their|our|my|your|word|topic|subject)(?:\s+|$)"),
    "es": re.compile(r"^(?:(?:no|nunca|por favor no) (?:decir|digas|mencionar|menciones|hablar de|hables de|usar|uses|"
                     r"nombrar|nombres|incluir|incluyas)|nada de|nada sobre|sin|no|evitar|evita|ninguna|ninguno|ningun|"
                     r"nunca|la palabra|las palabras|el tema|los temas|por favor|gracias|el|la|los|las|un|una|su|sus|"
                     r"mi|mis|tu|tus|de|del|palabra|tema)(?:\s+|$)"),
}
SEPARATEURS_EVITER = {"en": r"\s+and\s+|\s+or\s+|\s+nor\s+", "es": r"\s+y\s+|\s+e\s+|\s+o\s+|\s+u\s+|\s+ni\s+"}

# Passions (clés de controle_paroles.PASSION_MOTS) et qualités (clés de controle_paroles.QUALITE_MOTS)
PASSION_MOTS = {
    "en": {
        "dinosaure": ["dino", "dinosaur", "t-rex", "trex", "tyrannosaurus", "triceratops", "raptor", "fossil",
                      "jurassic", "roar"],
        "licorne": ["unicorn", "rainbow", "mane", "sparkle", "glitter"],
        "espace": ["space", "star", "planet", "rocket", "moon", "comet", "galaxy", "astronaut", "milky way", "cosmos",
                   "liftoff", "orbit", "spaceship", "universe"],
        "astronaute": ["astronaut", "rocket", "helmet", "liftoff", "space", "spacesuit", "zero gravity"],
        "foot": ["soccer", "football", "ball", "goal", "match", "jersey", "cleats", "goalie", "stadium", "dribble",
                 "penalty", "champion", "kick"],
        "danse": ["dance", "dancing", "dancer", "ballerina", "ballet", "twirl", "pirouette", "tutu", "spin"],
        "animaux": ["animal", "animals", "dog", "cat", "bunny", "rabbit", "lion", "elephant", "giraffe", "bird", "zoo",
                    "farm", "pony", "horse", "monkey"],
        "dessin": ["draw", "drawing", "pencil", "crayon", "marker", "color", "colour", "paint", "painting", "brush"],
        "musique": ["music", "sing", "song", "guitar", "piano", "drum", "note", "melody", "microphone", "violin"],
        "voiture": ["car", "engine", "race", "racing", "vroom", "driver", "track", "wheel", "truck", "honk"],
        "mer": ["sea", "wave", "ocean", "beach", "sand", "fish", "boat", "seashell", "shell", "dolphin", "whale",
                "sailor"],
        "cheval": ["horse", "pony", "gallop", "mane", "rider", "hoof", "stable", "trot", "saddle"],
        "superheros": ["hero", "super", "cape", "power", "superpower", "mask", "save", "fly", "flying"],
    },
    "es": {
        "dinosaure": ["dino", "dinosaurio", "tiranosaurio", "t-rex", "trex", "triceratops", "fósil", "jurásico",
                      "rugido"],
        "licorne": ["unicornio", "arcoíris", "crin", "brillo", "purpurina", "brillantina"],
        "espace": ["espacio", "estrella", "planeta", "cohete", "luna", "cometa", "galaxia", "astronauta",
                   "vía láctea", "cosmos", "despegue", "órbita", "nave", "universo"],
        "astronaute": ["astronauta", "cohete", "casco", "despegue", "espacio", "traje espacial", "gravedad"],
        "foot": ["fútbol", "futbol", "balón", "pelota", "gol", "partido", "camiseta", "botines", "portero", "arquero",
                 "estadio", "regate", "penal", "campeón"],
        "danse": ["baile", "bailar", "baila", "bailarín", "bailarina", "ballet", "piruetas", "pirueta", "tutú", "gira"],
        "animaux": ["animal", "animales", "perro", "gato", "conejo", "león", "elefante", "jirafa", "pájaro", "zoo",
                    "zoológico", "granja", "poni", "caballo", "mono"],
        "dessin": ["dibujo", "dibujar", "dibuja", "lápiz", "crayón", "crayola", "rotulador", "color", "colores",
                   "pintura", "pintar", "pincel"],
        "musique": ["música", "canta", "cantar", "canción", "guitarra", "piano", "tambor", "nota", "melodía",
                    "micrófono", "violín"],
        "voiture": ["coche", "carro", "auto", "motor", "carrera", "piloto", "pista", "rueda", "camión", "bocina"],
        "mer": ["mar", "ola", "océano", "playa", "arena", "pez", "peces", "barco", "concha", "caracola", "delfín",
                "ballena", "marinero"],
        "cheval": ["caballo", "poni", "galope", "galopa", "crin", "jinete", "herradura", "establo", "trote",
                   "montura"],
        "superheros": ["héroe", "heroína", "súper", "capa", "poder", "superpoder", "máscara", "salva", "volar", "vuela"],
    },
}
QUALITE_MOTS = {
    "en": {"drole": ["funny", "laugh", "giggle", "joke", "silly", "goofy", "smile"],
           "courag": ["brave", "courage", "fearless", "bold", "daring"],
           "curieu": ["curious", "question", "why", "discover", "explore", "wonder"],
           "genereu": ["generous", "share", "sharing", "give", "giving", "kind"],
           "calin": ["cuddle", "cuddly", "hug", "kiss", "snuggle"],
           "reveu": ["dream", "dreamer", "dreamy", "imagine", "cloud"],
           "malin": ["clever", "smart", "bright", "idea", "sharp"],
           "gentil": ["kind", "sweet", "nice", "gentle", "big heart"],
           "plein": ["energy", "bounce", "jump", "zoom", "run", "whirlwind"],
           "creati": ["creative", "invent", "imagine", "build", "make", "create"],
           "dou": ["gentle", "soft", "sweet", "tender", "calm"],
           "bavard": ["chatty", "talk", "chatter", "story", "stories"]},
    "es": {"drole": ["gracioso", "graciosa", "divertido", "divertida", "risa", "ríe", "chiste", "broma"],
           "courag": ["valiente", "valor", "coraje", "atrevido", "atrevida", "sin miedo"],
           "curieu": ["curioso", "curiosa", "pregunta", "por qué", "descubre", "explora"],
           "genereu": ["generoso", "generosa", "comparte", "compartir", "regala", "da"],
           "calin": ["cariñoso", "cariñosa", "abrazo", "beso", "mimos", "mimoso", "mimosa"],
           "reveu": ["soñador", "soñadora", "sueña", "sueño", "imagina", "nube"],
           "malin": ["listo", "lista", "pillo", "pilla", "astuto", "astuta", "idea", "ingenio"],
           "gentil": ["bueno", "buena", "amable", "dulce", "gran corazón"],
           "plein": ["energía", "salta", "corre", "brinca", "torbellino"],
           "creati": ["creativo", "creativa", "inventa", "imagina", "construye", "crea"],
           "dou": ["dulce", "suave", "tierno", "tierna", "calma"],
           "bavard": ["parlanchín", "parlanchina", "habla", "charla", "cuenta"]},
}

# Personnages, marques, clubs, célébrités de plus pour les chansons en anglais ou en espagnol (titres traduits,
# personnages US / Espagne / Amérique latine). Même format que controle_paroles.MARQUES :
# (forme affichée, variantes, peut être un prénom). Appliqués en plus de la liste française, en anglais ET en espagnol
# (une commande peut mêler les langues : acheteur francophone, chanson en espagnol).
MARQUES_INTERNATIONALES = [
    ("Patrulla Canina", ["Paw Patrol"], False), ("Bob Esponja", [], False), ("Pocoyó", ["Pocoyo"], False),
    ("El Rey León", ["Lion King"], False), ("La Sirenita", ["Little Mermaid"], False),
    ("La Bella y la Bestia", ["Beauty and the Beast"], False), ("Blancanieves", ["Snow White"], False),
    ("Cenicienta", ["Cinderella"], False), ("Campanita", ["Tinker Bell", "Tinkerbell"], False),
    ("Winnie the Pooh", ["Winnie Pooh"], False), ("Mickey Mouse", [], False), ("Minnie Mouse", [], False),
    ("Lightning McQueen", ["Rayo McQueen"], False), ("Cocomelon", [], False), ("Blippi", [], False),
    ("Baby Shark", [], False), ("Daniel Tiger", [], False), ("Sesame Street", ["Plaza Sésamo", "Barrio Sésamo"], False),
    ("Elmo", [], True), ("Barney", [], True), ("Teletubbies", [], False), ("Thomas the Tank Engine", [], False),
    ("Spidey", [], False), ("Super Wings", [], False), ("Gabby’s Dollhouse", ["La casa de muñecas de Gabby"], False),
    ("Rudolph", [], True), ("Grinch", [], False), ("Frosty", [], False), ("Olaf", [], True),
    ("La Granja de Zenón", [], False), ("Cantajuego", ["CantaJuego"], False), ("Plim Plim", [], False),
    ("El Chavo del 8", ["Chavo del Ocho"], False), ("Luli Pampín", [], False),
    ("Bad Bunny", [], False), ("Shakira", [], False), ("Karol G", [], False), ("J Balvin", [], False),
    ("Rosalía", ["Rosalia"], False), ("Maluma", [], False), ("Selena Gomez", [], False), ("Olivia Rodrigo", [], False),
    ("Ariana Grande", [], False), ("Justin Bieber", [], False), ("Harry Styles", [], False),
    ("Boca Juniors", [], False), ("River Plate", [], False), ("Club América", [], False), ("Chivas", [], False),
    ("Atlético de Madrid", ["Atletico de Madrid"], False), ("FC Barcelona", [], False),
    ("Manchester United", [], False), ("Manchester City", [], False), ("Lakers", [], False), ("Yankees", [], False),
    ("Dodgers", [], False), ("Super Bowl", [], False), ("Encanto", [], False), ("Coco", [], True),
]
# Noms faits de mots courants : en minuscules, seulement « à vérifier » (« a little mermaid », « el rey león »).
MOTS_COURANTS_INTERNATIONAUX = {"El Rey León", "La Sirenita", "La Bella y la Bestia", "Campanita", "Baby Shark",
                                "Grinch", "Frosty", "Reine des neiges", "Iron Man", "Wonder Woman", "Captain America",
                                "Hot Wheels", "Toy Story", "Coco"}
# Toujours « à vérifier », jamais « à corriger » (mots courants en anglais ou en espagnol, même avec majuscule) :
# « Pluto » (la planète), « marvel » (s’émerveiller), « kinder » (plus gentil), « among us », « stitch », « sonic »,
# « encanto » (le charme), « Ladybug » / « Frozen » (variantes de la liste française).
AMBIGUS_INTERNATIONAUX = {"Pluto", "Marvel", "Kinder", "Among Us", "Stitch", "Sonic", "Encanto", "Miraculous",
                          "Reine des neiges", "Coco"}
ARTISTES_INTERNATIONAUX = {"Bad Bunny", "Shakira", "Karol G", "J Balvin", "Rosalía", "Maluma", "Selena Gomez",
                           "Olivia Rodrigo", "Ariana Grande", "Justin Bieber", "Harry Styles"}

# --------------------------------------------------------------------------
# Morphologie très simple (racines et formes proches), sur des mots pliés
# --------------------------------------------------------------------------
SUFFIXES = {
    "en": ("ingly", "edly", "ness", "ings", "ing", "ies", "ied", "ers", "est", "ful", "er", "ly", "ed", "es", "s"),
    "es": ("amientos", "imientos", "amiento", "imiento", "aciones", "iciones", "acion", "icion", "mente", "adores",
           "adoras", "ador", "adora", "ando", "iendo", "ados", "adas", "idos", "idas", "ado", "ada", "ido", "ida",
           "itos", "itas", "ito", "ita", "illos", "illas", "illo", "illa", "osos", "osas", "oso", "osa", "es", "os",
           "as", "s", "o", "a", "e"),
}


def racine(m, langue):
    """Racine grossière d’un mot (pour comparer « dreams » et « dreaming », « sueños » et « soñar » non). Le français
    garde controle_paroles.racine."""
    m = fold(m).replace("-", "").replace("'", "")
    for suf in SUFFIXES[normaliser_langue(langue, "en")] if normaliser_langue(langue) != "fr" else ():
        if m.endswith(suf) and len(m) - len(suf) >= 3:
            return m[: -len(suf)]
    return m


def _formes_en(k):
    bases = {k}
    if len(k) > 4 and k.endswith("ies"):
        bases.add(k[:-3] + "y")
    if len(k) > 4 and k.endswith("ves"):
        bases |= {k[:-3] + "f", k[:-3] + "fe"}
    if len(k) > 4 and k.endswith("es"):
        bases.add(k[:-2])
    if len(k) > 3 and k.endswith("s"):
        bases.add(k[:-1])
    out = set(bases)
    for b in bases:
        out |= {b + "s", b + "es", b + "ing", b + "ed"}
        if b.endswith("y"):
            out |= {b[:-1] + "ies", b[:-1] + "ied"}
        if b.endswith("f"):
            out.add(b[:-1] + "ves")
        if b.endswith("fe"):
            out.add(b[:-2] + "ves")
        if b.endswith("e"):
            out |= {b[:-1] + "ing", b + "d"}
        if len(b) >= 3 and b[-1] not in "aeiouyw":
            out |= {b + "y", b + "ie", b + "ies", b + b[-1] + "y", b + b[-1] + "ie", b + b[-1] + "ies",
                    b + b[-1] + "ing", b + b[-1] + "ed"}
    return out


def _formes_es(k):
    bases = {k}
    if len(k) > 4 and k.endswith("ces"):
        bases.add(k[:-3] + "z")
    if len(k) > 4 and k.endswith("es"):
        bases.add(k[:-2])
    if len(k) > 3 and k.endswith("s"):
        bases.add(k[:-1])
    out = set(bases)
    for b in bases:
        out |= {b + "s", b + "es"}
        if b.endswith("z"):
            out.add(b[:-1] + "ces")
        if b[-1:] in ("o", "a"):
            s = b[:-1]
            out |= {s + x for x in ("o", "a", "os", "as", "ito", "ita", "itos", "itas", "illo", "illa", "illos",
                                    "illas", "ote", "ota")}
        elif b[-1:] == "e":
            out |= {b + x for x in ("cito", "cita", "citos", "citas")}
        elif b[-1:] and b[-1] not in "aeiou":
            out |= {b + x for x in ("a", "as", "es", "cito", "cita", "citos", "citas")}
    return out


def formes_proches(k, langue):
    """Formes d’un mot plié : pluriel, féminin, diminutifs, -ing / -ed (en), -ito / -illo (es). Le français garde
    controle_paroles.formes_proches."""
    k = fold(k).strip("-'")
    out = _formes_en(k) if normaliser_langue(langue) == "en" else _formes_es(k)
    return {x.replace("-", "") for x in out if len(x) >= 2}


# --------------------------------------------------------------------------
# Accès uniforme aux listes, et export pour le Worker (paroles-ia/outils/exporter_listes.py)
# --------------------------------------------------------------------------
NOMS_LISTES = ("stop", "mots_non_noms", "titres_civilite", "familles", "genre_rel", "determinants", "det_simples",
               "adj_relation", "parents_mots", "occasions", "synonymes_eviter", "figees_eviter", "passion_mots",
               "qualite_mots", "marques", "marques_mots_courants", "marques_ambigus", "artistes", "unites_age",
               "suffixes")


def liste(nom, langue=DEFAUT):
    """Liste du contrôle des paroles pour une langue. fr : relue dans controle_paroles.py (inchangée) ; en, es : listes
    de ce module (« marques » et « artistes » = liste française + liste internationale)."""
    langue = normaliser_langue(langue)
    if nom not in NOMS_LISTES:
        raise KeyError(f"liste inconnue : {nom} (voir NOMS_LISTES)")
    if langue == "fr":
        import controle_paroles as cp
        return {"stop": cp.STOP, "mots_non_noms": cp.MOTS_NON_NOMS, "titres_civilite": cp.TITRES_CIVILITE,
                "familles": cp.FAMILLES, "genre_rel": cp.GENRE_REL, "determinants": cp.DETERMINANTS,
                "det_simples": cp.DET_SIMPLES, "adj_relation": cp.ADJ_RELATION,
                "parents_mots": ["papa", "maman", "pere", "mere"], "occasions": cp.OCCASIONS,
                "synonymes_eviter": cp.SYNONYMES_EVITER, "figees_eviter": cp.FIGEES_EVITER,
                "passion_mots": cp.PASSION_MOTS, "qualite_mots": cp.QUALITE_MOTS, "marques": cp.MARQUES,
                "marques_mots_courants": cp.MARQUES_MOTS_COURANTS, "marques_ambigus": set(), "artistes": cp.ARTISTES,
                "unites_age": UNITES_AGE["fr"], "suffixes": cp.SUFFIXES}[nom]
    if nom in ("marques", "artistes", "marques_mots_courants"):
        import controle_paroles as cp
        return {"marques": list(cp.MARQUES) + MARQUES_INTERNATIONALES,
                "artistes": set(cp.ARTISTES) | ARTISTES_INTERNATIONAUX,
                "marques_mots_courants": set(cp.MARQUES_MOTS_COURANTS) | MOTS_COURANTS_INTERNATIONAUX}[nom]
    if nom == "marques_ambigus":
        return AMBIGUS_INTERNATIONAUX
    return {"stop": STOP, "mots_non_noms": MOTS_NON_NOMS, "titres_civilite": TITRES_CIVILITE, "familles": FAMILLES,
            "genre_rel": GENRE_REL, "determinants": DETERMINANTS, "det_simples": DET_SIMPLES,
            "adj_relation": ADJ_RELATION, "parents_mots": PARENTS_MOTS, "occasions": OCCASIONS,
            "synonymes_eviter": SYNONYMES_EVITER, "figees_eviter": FIGEES_EVITER, "passion_mots": PASSION_MOTS,
            "qualite_mots": QUALITE_MOTS, "unites_age": UNITES_AGE, "suffixes": SUFFIXES}[nom][langue]


def _json(v):
    if isinstance(v, (set, frozenset)):
        return sorted(_json(x) for x in v)
    if isinstance(v, (list, tuple)):
        return [_json(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _json(x) for k, x in v.items()}
    if isinstance(v, re.Pattern):
        return v.pattern
    return v


def export_listes(langue):
    """Toutes les listes d’une langue, prêtes pour JSON (sous-clé « langues » de paroles-ia/src/listes.json).
    Mêmes clés pour fr, en et es ; en/es : « marques » = liste internationale seulement (à ajouter à la liste
    française de base, clé racine « marques » de listes.json)."""
    langue = normaliser_langue(langue)
    import controle_paroles as cp
    d = {n: _json(liste(n, langue)) for n in NOMS_LISTES}
    if langue != "fr":
        d["marques"] = _json(MARQUES_INTERNATIONALES)
        d["artistes"] = _json(ARTISTES_INTERNATIONAUX)
        d["marques_mots_courants"] = _json(MOTS_COURANTS_INTERNATIONAUX)
    d["figees_eviter"] = sorted(list(p) for p in liste("figees_eviter", langue))
    d.update({
        "sep_entourage": cp.SEP_ENTOURAGE.pattern if langue == "fr" else SEPARATEURS_ENTOURAGE[langue].pattern,
        "prefixes_eviter": cp.PREFIXES_EVITER.pattern if langue == "fr" else PREFIXES_EVITER[langue].pattern,
        "separateurs_eviter": cp.SEP_EVITER if langue == "fr" else SEPARATEURS_EVITER[langue],
        "balises": [] if langue in ("fr", "en") else [list(x) for x in BALISES_TRADUITES[langue]],
        "entete_sans_crochets": (cp.ENTETE_SANS_CROCHETS if langue == "fr" else ENTETE_SANS_CROCHETS[langue]).pattern,
        "indications": cp.INDICATION_RE.pattern if langue == "fr" else INDICATIONS_RE[langue].pattern,
        "abreviations": cp.ABREVIATIONS_FR.pattern if langue == "fr" else ABREVIATIONS_RE[langue].pattern,
        "prononciation_style": list(PRONONCIATION_STYLE[langue]),
        "mot_langue_style": MOT_LANGUE_STYLE[langue],
        "avant_age": list(AVANT_AGE[langue]),
        "nombres": [nombre_en_lettres(n, langue) for n in range(0, 121)],
        "nombres_apocope": [nombre_en_lettres(n, langue, apocope=True) for n in range(0, 121)],
        "ordinaux": [""] + [ordinal(n, langue) for n in range(1, 121)],
        "ordinaux_apocope": [""] + [ordinal(n, langue, apocope=True) for n in range(1, 121)],
    })
    return d
