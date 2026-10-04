#!/usr/bin/env python3
"""Contrôle des paroles d’une commande Tadasong, avant l’email E2 (paroles au client) et avant Suno.

Usage :
  python3 pipeline/controle_paroles.py commandes/1001            rapport lisible + commandes/1001/controle_paroles.json
  python3 pipeline/controle_paroles.py commandes/1001 --json     JSON seul sur la sortie standard (aucun fichier écrit)
  python3 pipeline/controle_paroles.py commandes/1001 --version-courte   (paroles courtes voulues, ex. démo ; jamais pour un Premium : toute la chanson est animée)
  python3 pipeline/controle_paroles.py --brief b.json --paroles p.txt [--style s.txt] [--proprietes props.json]
  … [--langue fr|en|es] [--langue-client fr|en|es]   (défaut : brief.json → langue_chant / langue, sinon « fr »)

Langues (pipeline/langues.py) : une commande française (sans langue, ou fr / fr) est contrôlée EXACTEMENT comme avant.
Paroles en anglais ou en espagnol : contrôle allégé. Gardé tel quel : Unicode, balises, parenthèses, chiffres, symboles,
prénom présent et bien écrit, fréquence, refrain, longueur, titre, mode « tel quel ». Listes par langue : À éviter (les
familles des 3 langues, pour un acheteur qui écrit dans une autre langue), marques (+ liste internationale), balises
traduites ([Coro] → à corriger). Dans la langue : âge (six years old, seis años), occasion, message de fin, style
(native English pronunciation + clear vocals / native Spanish pronunciation). Non contrôlé (« à vérifier ») : accords,
surnoms familiaux, syllabes, prénoms courants et tiret du prénom. email_e2 est écrit dans la langue de l’acheteur ; les
messages pour la personne restent en français. Propriétés du questionnaire v2 (« _v ») : lues par
pipeline/lire_commande.py (codes → libellés français canoniques, brief identique pour une commande française).

Entrées (dans le dossier de la commande) :
  brief.json        format de commandes/_exemple/brief.json (facultatif si proprietes.json est là)
  paroles.txt       paroles au format Suno (balises [Verse 1]…, prénom avec tiret « A-dam »)
  style.txt         ligne « Style » Suno (facultatif mais attendu)
  proprietes.json   facultatif : propriétés de ligne BRUTES du questionnaire (clés exactes : « Prénom »,
                    « À éviter », « Paroles – Refrain »…), en objet {clé: valeur}, en liste
                    [{"key", "value"}] (customAttributes Shopify) ou en ligne de commande entière.
                    Elles font foi : si brief.json les a recopiées autrement, c’est signalé.
                    Sans ce fichier, brief.json → "proprietes_brutes" est utilisé s’il est rempli.

Sortie : rapport en 4 rubriques (À CORRIGER · À VÉRIFIER · QUESTIONS À POSER · OK) et JSON avec
"email_e2" (ligne de prononciation, questions de doute à mettre en tête de l’email E2, informations à dire).
Code de sortie : 0 = rien à corriger · 1 = au moins un point À CORRIGER · 2 = entrée illisible.

Exception volontaire et assumée (décidée par un humain) : ajouter le code EXACT du contrôle dans brief.json →
"controle_ignorer": ["prenom.tiret"] (le point passe en « ignoré », le reste est contrôlé). Seuls les codes de la
liste IGNORABLES sont acceptés ; À éviter, marques, parenthèses, nombres, orthographe du prénom… ne s’ignorent jamais.

Règles : TADASONG.md §8.1, .claude/skills/commandes/SKILL.md §3 à §5, recherche/process-apres-achat.md §2.
Aucune dépendance : bibliothèque standard de Python 3.9+. Le script ne modifie jamais paroles.txt ni brief.json.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import langues  # noqa: E402  (anglais / espagnol : listes et phrases au client ; le français reste ici, inchangé)
import lire_commande  # noqa: E402  (questionnaire v2 : propriétés cachées et codes de choix)

VERSION = 2

# Niveaux des constats
CORRIGER, VERIFIER, QUESTION, INFO, OK, IGNORE = "a_corriger", "a_verifier", "question", "a_dire_au_client", "ok", "ignore"

# ==========================================================================
# 1. Normalisation Unicode
# ==========================================================================
APOSTROPHES = "’‘ʼʹ`´′＇"
TIRETS = "‐‑‒–—―−﹘﹣－"
ESPACES = "       　"
# Caractères invisibles : toute la catégorie Unicode « Cf » (espace de largeur nulle, trait d’union conditionnel,
# marques de direction U+200E/U+200F/U+202A–U+202E/U+2066–U+2069, BOM…). Plages tirées de unicodedata.
INVISIBLES_RE = re.compile("[­؀-؅؜۝܏࣢᠎​-‏‪-‮"
                           "⁠-⁤⁦-⁯﻿￹-￻\U000110bd\U000110cd\U00013430-\U00013438"
                           "\U0001bca0-\U0001bca3\U0001d173-\U0001d17a\U000e0001\U000e0020-\U000e007f]")
TIRET_DANS_MOT_RE = re.compile(r"(?<=[^\W\d_])[‐‑‒–—―−﹘﹣－](?=[^\W\d_])")
_TABLE = {ord(c): "'" for c in APOSTROPHES}
_TABLE.update({ord(c): "-" for c in TIRETS})
_TABLE.update({ord(c): " " for c in ESPACES})
# Parenthèses et crochets « exotiques » (copier-coller, claviers asiatiques) : ramenés à ( ) et [ ] pour l’analyse,
# et signalés à part (Suno ne reconnaît que les crochets ASCII).
PAR_EXOTIQUES = ("（﹙⁽₍❨❪⸨⦅⟮", "）﹚⁾₎❩❫⸩⦆⟯")
CROCHETS_EXOTIQUES = ("【〔［〖〘〚⟦⦋⦍⦏⁅〈⟨",
                      "】〕］〗〙〛⟧⦌⦎⦐⁆〉⟩")
_TABLE.update({ord(c): "(" for c in PAR_EXOTIQUES[0]})
_TABLE.update({ord(c): ")" for c in PAR_EXOTIQUES[1]})
_TABLE.update({ord(c): "[" for c in CROCHETS_EXOTIQUES[0]})
_TABLE.update({ord(c): "]" for c in CROCHETS_EXOTIQUES[1]})


def parenthese_exotique(c):
    return c not in "()" and "PARENTHESIS" in unicodedata.name(c, "")


def crochet_exotique(c):
    return c not in "[]{}" and "BRACKET" in unicodedata.name(c, "")

WORD_RE = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")  # mots, composés à tiret gardés entiers (A-dam, grand-père)
LETTRES_RE = re.compile(r"[^\W\d_]+")


def canon(s):
    """NFC, sans caractère invisible, apostrophes → ', tirets → -, espaces spéciales → espace."""
    s = unicodedata.normalize("NFC", s or "")
    s = INVISIBLES_RE.sub("", s)
    return s.translate(_TABLE)


def fold(s):
    """Forme de comparaison : canon + minuscules + sans accents (œ → oe)."""
    s = canon(s).lower().replace("œ", "oe").replace("æ", "ae").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c))


def cle(s):
    """Lettres seules, pliées : « Pat’ Patrouille » → patpatrouille, « A-dam » → adam."""
    return re.sub(r"[^a-z0-9]", "", fold(s))


def pfold(s):
    """Clé « phonétique » grossière pour rapprocher Théo / Té-o, Raphaël / Ra-fa-ël."""
    s = cle(s).replace("ph", "f").replace("h", "").replace("y", "i")
    s = s.replace("qu", "k").replace("ck", "k")
    s = re.sub(r"c(?=[aou])", "k", s)
    return re.sub(r"(.)\1+", r"\1", s)


def mots(s):
    return WORD_RE.findall(canon(s))


def dehyph(s):
    return canon(s).replace("-", "").replace(" ", "")


def ligne_pliee(s):
    """Texte plié, ponctuation → espaces, entouré d’espaces (pour chercher une expression)."""
    return " " + re.sub(r"[^a-z0-9']+", " ", fold(s).replace("-", " ")).strip() + " "


def levenshtein(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


SUFFIXES = ("issements", "issement", "ements", "ement", "ations", "ation", "euses", "euse", "eurs", "eur", "eux",
            "ances", "ance", "ences", "ence", "ites", "ite", "ives", "ive", "ifs", "if", "ions", "ons", "ent", "ez",
            "ais", "ait", "ant", "er", "es", "e", "s", "x")


def racine(m):
    m = fold(m).replace("-", "").replace("'", "")
    for suf in SUFFIXES:
        if m.endswith(suf) and len(m) - len(suf) >= 3:
            return m[: -len(suf)]
    return m


STOP = set("""a ai as au aux avec avoir c ca ce ces cet cette chez comme d dans de des du elle elles en es est et etre
eu il ils j je jusqu jusque l la le les leur leurs lui m ma mais me mes moi mon n ne ni nos notre nous on ont ou
par pas plus pour qu que qui s sa se ses si son sont sur t ta te tes toi ton tout tous toute toutes tu un une vos
votre vous y tres bien aussi si""".split())


def mots_contenu(texte, min_len=3, stop=STOP):
    return [m for m in mots(texte) if len(cle(m)) >= min_len and fold(m) not in stop]


# Mots qui ne sont jamais des prénoms, même avec une majuscule (début de phrase de l’Entourage, titres).
MOTS_NON_NOMS = STOP | set("""il elle ils elles on nous vous je j tu moi toi lui eux c ce ca cela ceci celui celle ceux
celles qui que quoi dont ou mais donc or ni car quand lorsque puis alors ensuite enfin aussi toujours souvent parfois
depuis pendant chaque tout toute tous toutes sans pour par chez dans sur sous entre vers avant apres y oui non bien
tres voici voila surtout meme encore deja ici la-bas leur leurs mon ma mes ton ta tes son sa ses notre nos votre vos
le la les l un une des du de d et avec est sont a ont etait sera adore adorent aime aiment joue jouent vit vivent
habite habitent fait font va vont dit disent rien personne beaucoup peu plusieurs certains autre autres
noel paques halloween janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre lundi mardi
mercredi jeudi vendredi samedi dimanche""".split())
TITRES_CIVILITE = set("m mme mmes mlle mlles mr mrs dr pr monsieur madame mademoiselle docteur".split())


def correspond(tokens_plies, texte_plie, mots_cles):
    """Un mot-clé (plié) est-il présent ? Court (≤ 4) : mot exact (+s/x) ; long : début de mot ; avec espace : expression."""
    for kw in mots_cles:
        kw = fold(kw)
        if " " in kw:
            if " " + kw + " " in texte_plie:
                return kw
            continue
        for t in tokens_plies:
            if len(kw) <= 4:
                if t in (kw, kw + "s", kw + "x"):
                    return kw
            elif t.startswith(kw):
                return kw
    return None


# ==========================================================================
# 2. Nombres en lettres (pour les suggestions)
# ==========================================================================
UNITES = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze",
          "treize", "quatorze", "quinze", "seize"]
DIZAINES = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante"}


def _moins_de_100(n):
    if n < 17:
        return UNITES[n]
    if n < 20:
        return "dix-" + UNITES[n - 10]
    d, u = divmod(n, 10)
    if d == 7:
        return "soixante et onze" if n == 71 else "soixante-" + _moins_de_100(n - 60)
    if d == 8:
        return "quatre-vingts" if u == 0 else "quatre-vingt-" + UNITES[u]
    if d == 9:
        return "quatre-vingt-" + _moins_de_100(n - 80)
    if u == 0:
        return DIZAINES[d]
    if u == 1:
        return DIZAINES[d] + " et un"
    return DIZAINES[d] + "-" + UNITES[u]


def _moins_de_1000(n):
    c, r = divmod(n, 100)
    if c == 0:
        return _moins_de_100(r)
    tete = "cent" if c == 1 else UNITES[c] + " cent"
    if r == 0:
        return tete + ("s" if c > 1 else "")
    return tete + " " + _moins_de_100(r)


def en_lettres(n):
    if n < 1000:
        return _moins_de_1000(n)
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        tete = "mille" if m == 1 else re.sub(r"(cent|vingt)s$", r"\1", _moins_de_1000(m)) + " mille"
        return tete + (" " + _moins_de_1000(r) if r else "")
    return None


def ordinal(n, feminin=False):
    if n == 1:
        return "première" if feminin else "premier"
    w = en_lettres(n)
    if not w:
        return None
    if w.endswith("cinq"):
        return w + "uième"
    if w.endswith("neuf"):
        return w[:-1] + "vième"
    if w.endswith("e"):
        w = w[:-1]
    elif w.endswith(("cents", "vingts")):
        w = w[:-1]
    return w + "ième"


ROMAIN_RE = re.compile(r"(M{0,3})(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})(er|re|ère|e|ème|nd|nde)?")
_VAL_ROMAINS = {"M": 1000, "D": 500, "C": 100, "L": 50, "X": 10, "V": 5, "I": 1}


def romain(w):
    """« XXIe » → 21, « Ier » → 1, « IV » → 4 ; None sinon. « Le », « Ce », « De », « Me », « Il » ne sont pas des
    chiffres romains : une lettre seule n’est acceptée que pour I, V, X suivis d’un suffixe (Ier, Ve, Xe)."""
    m = ROMAIN_RE.fullmatch(w)
    if not m or "-" in w:
        return None
    r, suf = w[:len(w) - len(m.group(5) or "")], m.group(5)
    if not r or not r.isupper():
        return None
    if len(r) == 1 and (not suf or r not in "IVX"):
        return None
    if set(r) & set("DM") or (not suf and set(r) - set("IVX")):  # « CD », « MC », « XL » : sigles, pas des nombres
        return None
    total, prev = 0, 0
    for c in reversed(r):
        v = _VAL_ROMAINS[c]
        total += -v if v < prev else v
        prev = max(prev, v)
    return total or None


NOMBRE_RE = re.compile(r"\d+(?:[.,:hH]\d+)*(?:\s?(?:ère|ere|er|re|ème|eme|nde|nd|e)\b)?")


def suggestion_nombre(txt):
    t = txt.strip()
    m = re.fullmatch(r"(\d+)\s?(ère|ere|er|re|ème|eme|nde|nd|e)", t)
    if m:
        return ordinal(int(m.group(1)), feminin=m.group(2) in ("ère", "ere", "re", "nde"))
    m = re.fullmatch(r"(\d{1,2})[hH:](\d{2})?", t)
    if m:
        h = en_lettres(int(m.group(1)))
        s = f"{h} heure" + ("s" if int(m.group(1)) > 1 else "")
        if m.group(2) and int(m.group(2)):
            s += " " + en_lettres(int(m.group(2)))
        return s
    if t.isdigit():
        return en_lettres(int(t))
    return None


# ==========================================================================
# 3. Listes de référence
# ==========================================================================
# Prénoms courants en France (orthographe usuelle). Sert à repérer un prénom rare (→ question de prononciation)
# et un accent oublié à la saisie (« Lea » → « Léa ? »).
PRENOMS_COURANTS = """
Aaron Achille Adam Adem Adrien Ali Alexandre Alexis Amir Anas Antoine Antonin Arthur Augustin Axel Ayden Aylan Ayoub
Baptiste Basile Bastien Benjamin Bruno Charles Christophe Clément Côme Corentin Cyril Damien Daniel David Denis Diego
Dylan Eden Elias Eliott Élio Elyes Émile Enzo Éric Esteban Ethan Évan Félix Florian François Frédéric Gabin Gabriel
Gaël Gaspard Gilles Grégoire Guillaume Hamza Henri Hugo Ibrahim Ilyes Ilyès Imran Isaac Ismaël Jacques Jean Jérôme
Jo Jonas Joseph Jules Julien Kenzo Kévin Kylian Laurent Lenny Léo Léon Liam Loan Logan Lorenzo Louis Luca Lucas
Ludovic Lyam Malo Marc Marceau Marcel Marius Martin Mathéo Mathias Mathieu Mathis Mattéo Matteo Max Maxence Maxime
Maël Mehdi Michel Milo Mohamed Naël Nathan Nicolas Noah Noam Noé Nolan Olivier Oscar Owen Pablo Pascal Patrick Paul
Philippe Pierre Quentin Rafael Raphaël Rayan Rayane Rémi Robin Romain Sacha Sami Samuel Sébastien Simon Stéphane
Sylvain Thibault Théo Thomas Tiago Timéo Timothée Titouan Tom Tristan Valentin Victor Vincent Wassim Xavier Yanis
Yann Youssef Yves Zayn Adèle Agathe Alba Alice Alicia Alix Alya Ambre Amélie Anaïs Anna Anne Annie Apolline Assia
Audrey Aurélie Ava Aya Barbara Bérénice Brigitte Camille Capucine Carla Caroline Catherine Céline Chantal Charlotte
Chloé Christine Claire Clara Clémence Colette Constance Delphine Denise Diane Dominique Éléonore Élena Élise Ella
Élodie Éloïse Elsa Émilie Emma Emmy Eva Ève Évelyne Fanny Faustine Florence Françoise Gabrielle Gaëlle Ginette
Hanna Hélène Héloïse Inaya Inès Iris Isabelle Jacqueline Jade Jasmine Jeanne Joséphine Josette Julia Julie Juliette
Justine Karine Kenza Laetitia Lana Laura Laure Léa Léana Léna Lila Lili Lilia Lilou Lily Lina Lisa Livia Lola Lou
Louane Louise Luna Lucie Lucile Lya Lyna Madeleine Maëlle Maëlys Maëva Manon Margaux Margot Marie Marine Marion
Martine Mathilde Maya Mélanie Mélia Mélina Mia Mila Monique Mya Myriam Nadia Nathalie Nina Ninon Noa Noémie Nora
Nour Océane Odette Olivia Patricia Paulette Pauline Perrine Rachel Romane Rosalie Rose Salomé Sandrine Sara Sarah
Simone Sofia Soline Sophie Stéphanie Suzanne Sylvie Tess Thaïs Valentine Valérie Véronique Victoire Victoria
Virginie Yasmine Yuna Zélie Zoé Zoë Margot Lilian Lilian Lino Marin Malone Ruben Raphael Tiphaine Noëlie Gaby
""".split()
PRENOMS_PLIES = {}
for _p in PRENOMS_COURANTS:
    PRENOMS_PLIES.setdefault(cle(_p), set()).add(_p)

# Prénoms que Suno risque de lire à l’anglaise (SKILL §4 : prévenir l’humain).
PRENOMS_ANGLAIS = {cle(x) for x in """Nathan Ethan Ryan Rayan Dylan Evan Logan Jordan Bryan Brandon Jason Kevin Steven
Liam Noah Mason Jayden Ayden Aiden Owen Kylian Killian Nolan Jessy Kelly Jennifer Jessica Ashley Lily Billy Jimmy
Johnny Mike Eden Ava Jade Grace Kate Sean""".split()}

# Personnages, marques, clubs, célébrités (TADASONG §6.1, SKILL §4). (forme affichée, variantes, peut être un prénom)
MARQUES = [
    ("Pat’Patrouille", ["Pat Patrouille", "Patpatrouille", "Paw Patrol"], False),
    ("Pyjamasques", ["PJ Masks"], False), ("Peppa Pig", ["Peppa"], False), ("Bluey", [], False),
    ("T’choupi", ["Tchoupi"], False), ("Petit Ours Brun", [], False), ("Trotro", [], False),
    ("Simba", [], True), ("Mufasa", [], False), ("Roi Lion", [], False), ("Elsa", [], True), ("Anna", [], True),
    ("Olaf", [], True), ("Reine des neiges", ["Frozen"], False), ("Raiponce", ["Rapunzel"], False),
    ("Cendrillon", [], False), ("Blanche-Neige", [], False), ("Ariel", [], True), ("Petite Sirène", [], False),
    ("Vaiana", ["Moana"], True), ("Mulan", [], False), ("Pocahontas", [], False), ("Jasmine", [], True),
    ("Aladdin", [], False), ("La Belle et la Bête", [], False), ("Mickey", [], False), ("Minnie", [], False),
    ("Donald Duck", [], False), ("Pluto", [], False), ("Winnie l’ourson", ["Winnie"], True), ("Tigrou", [], False),
    ("Bourriquet", [], False), ("Porcinet", [], False), ("Stitch", [], False), ("Nemo", [], True),
    ("Buzz l’Éclair", ["Buzz Lightyear"], False), ("Toy Story", [], False), ("Flash McQueen", ["McQueen"], False),
    ("Shrek", [], False), ("Minions", ["Minion"], False), ("Kung Fu Panda", [], False),
    ("Spider-Man", ["Spiderman"], False), ("Batman", [], False), ("Superman", [], False), ("Iron Man", [], False),
    ("Hulk", [], False), ("Captain America", [], False), ("Avengers", [], False), ("Marvel", [], False),
    ("Wonder Woman", [], False), ("Barbie", [], False), ("Polly Pocket", [], False), ("Playmobil", [], False),
    ("Lego", ["Duplo"], False), ("Pokémon", ["Pokemon"], False), ("Pikachu", [], False),
    ("Super Mario", ["Mario"], True), ("Luigi", [], True), ("Sonic", [], False), ("Zelda", [], True),
    ("Minecraft", [], False), ("Fortnite", [], False), ("Roblox", [], False), ("Among Us", [], False),
    ("Nintendo", [], False), ("PlayStation", [], False), ("Xbox", [], False), ("YouTube", [], False),
    ("TikTok", [], False), ("Disney", [], False), ("Pixar", [], False), ("DreamWorks", [], False),
    ("Hello Kitty", [], False), ("Barbapapa", [], False), ("Babar", [], False), ("Tintin", [], False),
    ("Astérix", ["Asterix"], False), ("Obélix", ["Obelix"], False), ("Schtroumpf", ["Smurf"], False),
    ("Sophie la girafe", [], False), ("Kinder", [], False), ("Nutella", [], False), ("Haribo", [], False),
    ("Coca-Cola", ["Coca"], False), ("McDonald’s", ["McDo", "Happy Meal"], False), ("Nike", [], False),
    ("Adidas", [], False), ("PSG", ["Paris Saint-Germain"], False), ("Real Madrid", [], False), ("Barça", [], False),
    ("Mbappé", ["Mbappe"], False), ("Messi", [], False), ("Ronaldo", [], False), ("Neymar", [], False),
    ("Griezmann", [], False), ("Zidane", [], False), ("Harry Potter", [], False), ("Hermione", [], True),
    ("Poudlard", ["Hogwarts"], False), ("Star Wars", [], False), ("Dark Vador", ["Darth Vader"], False),
    ("Yoda", [], False), ("Jedi", [], False), ("Totoro", [], False), ("Miraculous", ["Ladybug"], False),
    ("Gabby", ["Gabby’s Dollhouse"], True), ("Encanto", [], False), ("Bambi", [], False), ("Dumbo", [], False),
    ("Peter Pan", [], False), ("Fée Clochette", [], False), ("Pinocchio", [], False),
    ("Bob l’éponge", ["SpongeBob"], False), ("Dora", [], True), ("Oui-Oui", [], False),
    ("Masha et Michka", [], False), ("Maya l’abeille", [], False), ("Titeuf", [], False),
    ("Sam le pompier", [], False), ("Thomas le petit train", [], False), ("Robocar Poli", [], False),
    ("Power Rangers", [], False), ("Transformers", [], False), ("Hot Wheels", [], False),
    ("Monster High", [], False), ("LOL Surprise", [], False), ("Squishmallows", ["Squishmallow"], False),
    ("Taylor Swift", [], False), ("Stromae", [], False), ("Aya Nakamura", [], False),
    ("Michael Jackson", [], False), ("Beyoncé", ["Beyonce"], False), ("Céline Dion", [], False),
    ("Johnny Hallyday", [], False), ("Kendji", [], False), ("Squeezie", [], False), ("Gims", [], False),
    ("Indila", [], False), ("Chantal Goya", [], False), ("Henri Dès", [], False), ("Aldebert", [], False),
    ("Ed Sheeran", [], False), ("Billie Eilish", [], False), ("Bruno Mars", [], False), ("Coldplay", [], False),
    ("Imagine Dragons", [], False), ("Daft Punk", [], False), ("Bob Marley", [], False), ("Adele", [], True),
]

# Titres faits de mots courants : écrits en minuscules (« une petite sirène »), c’est peut-être une simple image.
MARQUES_MOTS_COURANTS = {"Petit Ours Brun", "Roi Lion", "Reine des neiges", "Petite Sirène", "La Belle et la Bête",
                         "Fée Clochette"}
# Noms faits de mots très courants : comptés seulement s’ils sont écrits exactement ainsi (tiret et majuscules),
# sinon « Oui, oui, on chante » serait pris pour le personnage.
MARQUES_FORME_EXACTE = {"Oui-Oui"}
# Artistes et célébrités : seuls noms cherchés dans style.txt quelle que soit la casse (« bright sonic textures »
# n’est pas le personnage Sonic ; une marque n’y est signalée qu’avec sa majuscule).
ARTISTES = {"Taylor Swift", "Stromae", "Aya Nakamura", "Michael Jackson", "Beyoncé", "Céline Dion", "Johnny Hallyday",
            "Kendji", "Squeezie", "Gims", "Indila", "Chantal Goya", "Henri Dès", "Aldebert", "Ed Sheeran",
            "Billie Eilish", "Bruno Mars", "Coldplay", "Imagine Dragons", "Daft Punk", "Bob Marley", "Adele",
            "Mbappé", "Messi", "Ronaldo", "Neymar", "Griezmann", "Zidane", "Disney", "Pixar", "DreamWorks"}

PASSIONS_QUIZ = {cle(x) for x in ["Les dinosaures", "Les licornes", "L’espace", "Le foot", "La danse", "Les animaux",
                                  "Le dessin", "La musique", "Les voitures", "La mer", "Les chevaux", "Les super-héros"]}
# Libellé du questionnaire → clé de PASSION_MOTS (pour retrouver les mots de la passion dans une autre langue)
PASSION_DE_LIBELLE = {cle(x): k for x, k in [
    ("Les dinosaures", "dinosaure"), ("Les licornes", "licorne"), ("L’espace", "espace"), ("Le foot", "foot"),
    ("La danse", "danse"), ("Les animaux", "animaux"), ("Le dessin", "dessin"), ("La musique", "musique"),
    ("Les voitures", "voiture"), ("La mer", "mer"), ("Les chevaux", "cheval"), ("Les super-héros", "superheros")]}
# Mots qui montrent qu’une passion est évoquée (pliés, sans accents).
PASSION_MOTS = {
    "dinosaure": ["dino", "dinosaure", "t-rex", "trex", "tyrannosaure", "triceratops", "diplodocus", "diplo", "raptor",
                  "velociraptor", "brachiosaure", "stegosaure", "pterodactyle", "fossile", "jurassique"],
    "licorne": ["licorne", "arc-en-ciel", "criniere", "paillette"],
    "espace": ["espace", "etoile", "planete", "fusee", "lune", "comete", "galaxie", "astronaute", "voie lactee",
               "cosmos", "decollage", "orbite", "navette", "cosmonaute", "univers"],
    "astronaute": ["astronaute", "cosmonaute", "fusee", "casque", "decollage", "espace", "combinaison", "apesanteur"],
    "foot": ["foot", "football", "ballon", "but", "buts", "match", "maillot", "crampon", "gardien", "stade",
             "dribble", "penalty", "champion"],
    "danse": ["danse", "danser", "danseur", "danseuse", "ballerine", "pirouette", "tutu", "choregraphie", "entrechat"],
    "animaux": ["animaux", "animal", "chien", "chat", "lapin", "lion", "elephant", "girafe", "oiseau", "zoo",
                "ferme", "poney", "cheval", "singe"],
    "dessin": ["dessin", "dessine", "crayon", "feutre", "colorie", "couleur", "peinture", "peindre", "pinceau"],
    "musique": ["musique", "chante", "chanson", "guitare", "piano", "tambour", "note", "melodie", "batterie",
                "micro", "violon"],
    "voiture": ["voiture", "auto", "moteur", "course", "vroum", "bolide", "pilote", "circuit", "roue", "camion",
                "klaxon"],
    "mer": ["mer", "vague", "ocean", "plage", "sable", "poisson", "bateau", "coquillage", "dauphin", "baleine",
            "marin"],
    "cheval": ["cheval", "chevaux", "poney", "galop", "criniere", "cavalier", "cavaliere", "sabot", "ecurie", "trot"],
    "superheros": ["heros", "super", "cape", "pouvoir", "heroine", "masque", "sauve", "voler"],
}

# « À éviter » : mots de la même famille (sous-espèces, diminutifs, verbe…). Si l’un d’eux est chanté, le sujet
# l’est aussi → à corriger. Les mots d’ambiance d’une passion (PASSION_MOTS : étoile pour l’espace…) donnent
# seulement « à vérifier ».
SYNONYMES_EVITER = {
    "dinosaure": ["dino", "t-rex", "trex", "tyrannosaure", "triceratops", "diplodocus", "diplo", "raptor",
                  "velociraptor", "brachiosaure", "stegosaure", "pterodactyle", "pteranodon", "jurassique"],
    "mort": ["mourir", "meurt", "meurent", "mourra", "mourront", "mourrait", "decede", "decedee", "deces", "defunt",
             "defunte"],
    "araignee": ["mygale", "tarentule"],
    "serpent": ["vipere", "cobra", "boa", "python", "couleuvre", "crotale"],
    "loup": ["louve", "louveteau"],
    "fantome": ["spectre", "revenant"],
    "sorciere": ["sorcier"],
    "monstre": ["monstrueux", "monstrueuse"],
    "maladie": ["malade", "hopital"],
    "hopital": ["malade"],
    "divorce": ["separation", "separes", "divorces"],
    "requin": [],
    "noir": ["obscurite"],
}
# Expressions figées : « le Père Noël » n’est pas « son père ».
FIGEES_EVITER = {("pere", "noel"), ("papa", "noel"), ("mere", "noel"), ("pere", "fouettard")}


def formes_proches(k):
    """Formes d’un mot plié (sans accents) : pluriel, féminin, diminutifs courants (mort → morte, chat → chaton)."""
    k = k.strip("-'")
    out, bases = {k}, {k}
    if len(k) > 3 and k[-1] in "sx":
        bases.add(k[:-1])
    if k.endswith("aux"):
        bases.add(k[:-3] + "al")
    for b in list(bases):
        out |= {b, b + "s", b + "x", b + "on", b + "ons", b + "et", b + "ets", b + "ette", b + "ettes"}
        if len(b) >= 4 and not b.endswith("r"):  # « mer » + e = « mère » : pas de féminin en -e après r
            out |= {b + "e", b + "es"}
        if b.endswith("e") and len(b) > 4:
            out |= {b[:-1], b[:-1] + "s"}
        if b.endswith("eur"):
            out |= {b[:-3] + "euse", b[:-3] + "euses", b[:-3] + "rice", b[:-3] + "rices"}
        if b.endswith("eux"):
            out |= {b[:-1] + "se", b[:-1] + "ses"}
        if b.endswith("euse"):
            out |= {b[:-4] + "eux", b[:-4] + "eur", b[:-4] + "eurs"}
        if b.endswith("if"):
            out |= {b[:-1] + "ve", b[:-1] + "ves"}
        if b.endswith("ive"):
            out |= {b[:-2] + "f", b[:-2] + "fs"}
        if b.endswith(("ien", "on")):
            out |= {b + "ne", b + "nes"}
        if b.endswith("er") and len(b) >= 5:  # premier → première (mais « mer » n’est pas « mère »)
            out |= {b[:-2] + "ere", b[:-2] + "eres"}
        if b.endswith("ere"):
            out |= {b[:-3] + "er", b[:-3] + "ers"}
        if b.endswith("al"):
            out.add(b[:-2] + "aux")
    return {x.replace("-", "") for x in out if len(x) >= 2}


# Qualités du questionnaire : (masculin, féminin, neutre) — sections/order-quiz.liquid
QUALITES = [("Drôle", "Drôle", "Drôle"), ("Courageux", "Courageuse", "Courageux·se"),
            ("Curieux", "Curieuse", "Curieux·se"), ("Généreux", "Généreuse", "Généreux·se"),
            ("Câlin", "Câline", "Câlin·e"), ("Rêveur", "Rêveuse", "Rêveur·se"), ("Malin", "Maligne", "Malin·e"),
            ("Gentil", "Gentille", "Gentil·le"), ("Plein d’énergie", "Pleine d’énergie", "Plein·e d’énergie"),
            ("Créatif", "Créative", "Créatif·ve"), ("Doux", "Douce", "Doux·ce"), ("Bavard", "Bavarde", "Bavard·e")]
QUALITE_MOTS = {
    "drole": ["drole", "rire", "rigolo", "blague", "farceur", "rigole", "fou rire", "grimace"],
    "courag": ["courag", "brave", "audace", "audacieu", "peur de rien", "intrepide"],
    "curieu": ["curieu", "question", "pourquoi", "decouvr", "explor"],
    "genereu": ["genereu", "partage", "donne", "prete", "offre"],
    "calin": ["calin", "bisou", "serre", "tendresse"],
    "reveu": ["reve", "reveu", "songe", "imagin", "nuage"],
    "malin": ["malin", "maligne", "astuce", "ruse", "fute", "idee"],
    "gentil": ["gentil", "adorable", "grand coeur", "gros coeur"],
    "plein": ["energie", "bondi", "saute", "tourbillon", "file", "fonce", "court partout"],
    "creati": ["creati", "invente", "imagin", "construi", "fabrique"],
    "dou": ["doux", "douce", "douceur", "tendre"],
    "bavard": ["bavard", "parle", "papote", "raconte", "jacasse"],
}

# Paires masculin / féminin qui disent le genre de l’enfant (accords « Pour »). Les épicènes n’y sont pas.
PAIRES = [("petit", "petite"), ("grand", "grande"), ("beau", "belle"), ("joli", "jolie"), ("fort", "forte"),
          ("fier", "fière"), ("heureux", "heureuse"), ("courageux", "courageuse"), ("curieux", "curieuse"),
          ("généreux", "généreuse"), ("joyeux", "joyeuse"), ("merveilleux", "merveilleuse"),
          ("précieux", "précieuse"), ("malicieux", "malicieuse"), ("audacieux", "audacieuse"),
          ("lumineux", "lumineuse"), ("rêveur", "rêveuse"), ("danseur", "danseuse"), ("chanteur", "chanteuse"),
          ("farceur", "farceuse"), ("câlin", "câline"), ("malin", "maligne"), ("gentil", "gentille"),
          ("créatif", "créative"), ("sportif", "sportive"), ("doux", "douce"), ("bavard", "bavarde"),
          ("coquin", "coquine"), ("mignon", "mignonne"), ("gourmand", "gourmande"), ("rigolo", "rigolote"),
          ("prince", "princesse"), ("roi", "reine"), ("héros", "héroïne"), ("champion", "championne"),
          ("chevalier", "chevalière"), ("magicien", "magicienne"), ("explorateur", "exploratrice"),
          ("aventurier", "aventurière"), ("inventeur", "inventrice"), ("acteur", "actrice"), ("sorcier", "sorcière"),
          ("garçon", "fille"), ("né", "née"), ("aimé", "aimée"), ("adoré", "adorée"), ("chéri", "chérie"),
          ("meilleur", "meilleure"), ("premier", "première"), ("tout petit", "toute petite"), ("lion", "lionne"),
          ("pirate", "pirate"), ("plein", "pleine")]
def lx(mot):
    """Clé du lexique des accords : minuscules AVEC accents (« adore » verbe ≠ « adoré » participe)."""
    return canon(mot).lower()


LEXIQUE = {}
for _m, _f in PAIRES:
    if _m == _f:
        continue
    for _forme, _g, _autre in ((_m, "m", _f), (_f, "f", _m)):
        for _x in (_forme, _forme + "s"):
            LEXIQUE.setdefault(lx(_x), (_g, _autre))
LEXIQUE[lx("heureux")] = ("m", "heureuse")
LEXIQUE[lx("héros")] = ("m", "héroïne")
for _m, _f, _n in QUALITES:
    if fold(_m) != fold(_f):
        LEXIQUE.setdefault(lx(_m), ("m", _f.lower()))
        LEXIQUE.setdefault(lx(_f), ("f", _m.lower()))

# Mots qui suivent un adjectif sans être un nom (« tu es grand maintenant ») : l’adjectif reste attribut.
ADVERBES = set("""maintenant aujourd hui toujours demain hier encore deja ici partout enfin souvent bientot ensemble
tellement trop vraiment autant alors desormais dehors dedans jamais beaucoup assez tant pareil aussi moins plus""".split())
# Noms de rôle genrés qui, en tête de groupe, décrivent l’enfant (« Le roi des dinos, le champion de la Terre »).
ROLES = [("roi", "reine"), ("prince", "princesse"), ("héros", "héroïne"), ("champion", "championne"),
         ("chevalier", "chevalière"), ("magicien", "magicienne"), ("explorateur", "exploratrice"),
         ("aventurier", "aventurière"), ("inventeur", "inventrice"), ("acteur", "actrice"), ("sorcier", "sorcière"),
         ("garçon", "fille"), ("danseur", "danseuse"), ("chanteur", "chanteuse"), ("farceur", "farceuse")]
ROLES_LX = {canon(x).lower() for paire in ROLES for m in paire for x in (m, m + "s")}

# Entourage : déterminants, relations (→ famille), appellations affectueuses
DETERMINANTS = set("son sa ses mon ma mes ton ta tes notre nos votre vos leur leurs le la les l un une des du de d et "
                   "avec aussi qui est sont a ont en au aux deux trois quatre cinq".split())
DET_SIMPLES = set("le la l les un une son sa ses mon ma mes ton ta tes notre nos votre vos leur leurs".split())
ADJ_RELATION = set("petit petite petits petites grand grande grands grandes meilleur meilleure demi tout toute "
                   "adore adoree cher chere vieux vieille nouveau nouvelle".split())
FAMILLES = {
    "frere": ["frere", "demi-frere", "frerot", "frangin"], "soeur": ["soeur", "demi-soeur", "soeurette", "frangine"],
    "cousin": ["cousin", "cousine"], "ami": ["ami", "amie", "copain", "copine", "pote", "camarade"],
    "pere": ["papa", "pere"], "mere": ["maman", "mere"], "parents": ["parents"],
    "grandpere": ["grand-pere", "grand-papa"], "grandmere": ["grand-mere", "grand-maman"],
    "grandsparents": ["grands-parents", "grand-parents"],
    "oncle": ["oncle", "tonton"], "tante": ["tante", "tata", "tatie", "tati", "taty"],
    "parrain": ["parrain"], "marraine": ["marraine"], "filleul": ["filleul", "filleule"],
    "neveu": ["neveu", "niece"], "nounou": ["nounou", "nourrice"], "maitre": ["maitre", "maitresse"],
    "voisin": ["voisin", "voisine"], "jumeau": ["jumeau", "jumelle", "jumeaux", "jumelles"], "bebe": ["bebe"],
    "chien": ["chien", "chienne", "chiot", "toutou"], "chat": ["chat", "chatte", "chaton", "minou"],
    "lapin": ["lapin", "lapine"], "hamster": ["hamster"], "cochondinde": ["cochon d'inde", "cobaye"],
    "poisson": ["poisson"], "tortue": ["tortue"], "cheval": ["cheval", "jument", "poney"],
    "oiseau": ["oiseau", "perruche", "perroquet", "canari"], "souris": ["souris"], "furet": ["furet"],
    "doudou": ["doudou", "peluche"],
}
FAMILLE_DE = {}
for _fam, _l in FAMILLES.items():
    for _x in _l:
        FAMILLE_DE[_x] = _fam
GENRE_REL = {"cousin": "m", "cousine": "f", "ami": "m", "amie": "f", "copain": "m", "copine": "f", "chien": "m",
             "chienne": "f", "chat": "m", "chatte": "f", "voisin": "m", "voisine": "f", "jumeau": "m",
             "jumelle": "f", "filleul": "m", "filleule": "f", "neveu": "m", "niece": "f", "maitre": "m",
             "maitresse": "f", "lapin": "m", "lapine": "f"}
# Appellations affectueuses : même mot, plusieurs orthographes (Papi / Papy). Clé = groupe.
# Comparées AVEC les accents (« même » n’est pas « mémé »).
APPELLATIONS = {
    "papi": ["papi", "papy", "papie"], "mamie": ["mamie", "mamy", "mami", "mammy"], "pepe": ["pépé", "pepe", "pépè"],
    "meme": ["mémé", "mémée"], "tata": ["tata"], "tatie": ["tatie", "tati", "taty"], "tonton": ["tonton"],
    "nounou": ["nounou"], "papou": ["papou"], "mamou": ["mamou"], "mamina": ["mamina"],
    "bonpapa": ["bon-papa", "bonpapa"], "bonnemaman": ["bonne-maman", "bonnemaman"], "papet": ["papet"],
}
GROUPE_APPEL = {}
for _g, _l in APPELLATIONS.items():
    for _x in _l:
        GROUPE_APPEL[canon(_x).casefold()] = _g


def groupe_appel(mot):
    k = canon(mot).casefold()
    return GROUPE_APPEL.get(k) or (GROUPE_APPEL.get(k[:-1]) if k.endswith("s") else None)
PARENTE_APPEL = {  # mot générique écrit par le client → appellations qui en sont un « surnom »
    "grand-pere": {"papi", "pepe", "papou", "bonpapa", "papet"}, "grand-papa": {"papi", "pepe", "papou", "bonpapa"},
    "grand-mere": {"mamie", "meme", "mamou", "mamina", "bonnemaman"},
    "grand-maman": {"mamie", "meme", "mamou", "mamina", "bonnemaman"},
    "grands-parents": {"papi", "pepe", "papou", "bonpapa", "mamie", "meme", "mamou", "mamina", "bonnemaman"},
    "oncle": {"tonton"}, "tante": {"tata", "tatie"}, "nourrice": {"nounou"},
}

OCCASIONS = {  # mots affichés avec accents ; la comparaison se fait sans accents
    "anniversaire": ["anniversaire", "bougie", "gâteau", "souffle", "fête", "happy birthday"],
    "noel": ["Noël", "sapin", "réveillon", "guirlande", "lutin", "traîneau", "renne", "décembre", "flocon", "neige",
             "Père Noël"],
    "naissance": ["naissance", "née", "tu es né", "il est né", "naître", "bienvenue", "berceau", "nouveau-né", "arrivée", "arrivé",
                  "premier cri", "venu au monde", "venue au monde"],
    "histoire du soir": ["nuit", "dodo", "dors", "dormir", "endors", "endort", "rêve", "étoile", "lune",
                         "bonne nuit", "oreiller", "couette", "berce", "sommeil"],
    "juste pour dire je t'aime": ["aime", "amour", "cœur", "je t'aime", "tendresse"],
}

# Découpage de l’Entourage et des consignes « À éviter » (motifs d’avant, inchangés ; exportés pour le Worker)
SEP_ENTOURAGE = re.compile(r"[,;/+]|\s+et\s+|\s+&\s+|\s+avec\s+|\.\s+")
SEP_EVITER = r"\s+et\s+|\s+ou\s+|\s+ni\s+"
PREFIXES_EVITER = re.compile(
    r"^(?:(?:ne pas|ne jamais|surtout pas|pas) (?:dire|parler de|mettre|utiliser|citer|evoquer|mentionner)|"
    r"pas de|pas le|pas la|pas les|pas|eviter|evitez|aucun|aucune|jamais|sans|surtout pas|le mot|les mots|"
    r"le surnom|les surnoms|le sujet|les sujets|le theme|parler de|mention de|la mention|de|du|des|le|la|"
    r"les|un|une|son|sa|ses|mot|surnom|sujet|svp|merci)(?:\s+|$)|^(?:pas d'|d'|l'|qu')\s*")
POLITESSE_FIN_RE = re.compile(r"\s+(?:please|thanks|thank you|por favor|gracias|svp|merci|s'il vous plait)$")
ABREVIATIONS_FR = re.compile(r"(?<![\w-])(M|Mme|Mlle|Dr|Pr|St|Ste|etc|cf|ex|env|km|kg|cm|min|sec|bd|av)\.")

IMPERSONNEL_RE = re.compile(r"\bil (y a|y avait|y aura|est temps|etait une fois|faut|fallait|fait|faisait|pleut|"
                            r"neige|suffit|reste|parait|vaut mieux|s'agit|se peut|manque|etait|sera une fois)\b")

# Balises Suno (SKILL §4 : en anglais, seules sur leur ligne)
_N = r"(\s*\d+)?"  # numéro facultatif : [Chorus 2], [Bridge 1]…
BALISES_EN = [(r"verse" + _N, "verse"), (r"pre-?\s?chorus" + _N, "prechorus"), (r"post-?\s?chorus" + _N, "postchorus"),
              (r"(final|last) chorus" + _N, "finalchorus"), (r"(chorus|hook)" + _N, "chorus"), (r"bridge" + _N, "bridge"),
              (r"outro" + _N, "outro"), (r"intro" + _N, "intro")]
MODIFS_EN = (r"(whisper(ed)?|spoken( word)?|instrumental( break)?|break|interlude|(guitar |piano )?solo|drop|"
             r"fade ?out|end|beat|build ?up|silence|applause|(kids )?choir|harmon(y|ies)|soft(ly)?|slow(er)?|"
             r"faster|key change|gang vocals|humming|(male|female) vocals?|duet|spoken intro|melodic interlude)")
BALISES_FR = [(r"couplet(\s*\d+)?", "verse", "[Verse {n}]"), (r"pr[eé]-?\s?refrain", "prechorus", "[Pre-Chorus]"),
              (r"(refrain final|dernier refrain)", "finalchorus", "[Final Chorus]"),
              (r"refrain(\s*\d+)?", "chorus", "[Chorus]"), (r"pont", "bridge", "[Bridge]"),
              (r"(fin|final|conclusion)", "outro", "[Outro]"), (r"introduction", "intro", "[Intro]"),
              (r"(chuchot[eé]e?|murmur[eé]e?|parl[eé]e?)", "modif", "[Whispered]")]
# « (bis) », « bis », « x2 », « ×3 », « (ter) » en fin de vers (texte du client) → vers répété.
REPET_FIN_RE = re.compile(r"(?:^|\s)(\(?\s*(?:bis|ter)\s*\)?|\(?\s*[x×]\s?(\d)\s*\)?)\s*[.!]?\s*$", re.I)
# Contenu entre parenthèses qui est une indication de chant, pas des paroles.
INDICATION_RE = re.compile(r"\b(choeur|choeurs|tous|ensemble|chuchot\w*|murmur\w*|parle|parlee?|voix|refrain|"
                           r"couplet|fort|doucement|lent|lentement|vite|rapide|echo|solo|musique|instrumental|pause|"
                           r"silence|applaudi\w*|rires?|repeter|reprise|fin)\b")
ENTETE_SANS_CROCHETS = re.compile(r"(couplet|refrain|pont|verse|chorus|bridge|outro|intro|pre-?\s?chorus|"
                                  r"pre-?\s?refrain|refrain final|final chorus|dernier refrain)\s*\d*")
LIGNES_SECTION = {  # (minimum, maximum) de vers chantés, d’après SKILL §4
    "verse": (2, 8), "prechorus": (1, 4), "chorus": (2, 8), "finalchorus": (2, 8), "postchorus": (1, 4),
    "bridge": (1, 6), "outro": (1, 4), "intro": (1, 4),
}
NOMS_SECTIONS = {"verse": "couplet", "prechorus": "pré-refrain", "chorus": "refrain", "finalchorus": "refrain final",
                 "postchorus": "post-refrain", "bridge": "pont", "outro": "outro", "intro": "intro",
                 "aucune": "avant la 1re balise"}

STYLES = {"berceuse": ["lullaby"], "comptine": ["nursery", "children's song", "comptine"], "pop": ["pop"],
          "pop-rock": ["rock"], "rap enfant": ["hip hop", "hip-hop", "rap"], "variete francaise": ["variete", "chanson"],
          "reggae doux": ["reggae"], "electro joyeuse": ["electro"]}
TONS = {"tendre": ["tender", "heartfelt", "gentle", "soft"], "rigolo": ["funny", "playful", "fun"],
        "epique": ["epic", "triumphant", "cinematic"]}
VARIANTES_PACK = {"67609403163015": "chanson", "67609403621767": "clip", "67609403654535": "premium"}

# Clés du questionnaire (theme/assets/quiz.js, lineProperties) → champs de brief.json (SKILL §3)
CLES_QUIZ = {
    "prenom": "prenom", "prononciation": "prononciation", "age": "age", "pour": "pour", "lien": "lien",
    "occasion": "occasion", "de la part de": "de_la_part_de", "mode": "mode", "passions": "passions",
    "qualites": "qualites", "entourage": "entourage", "anecdotes": "anecdotes", "message de fin": "message_fin",
    "a eviter": "a_eviter", "paroles - couplet 1": "pc:couplet1", "paroles - refrain": "pc:refrain",
    "paroles - couplet 2": "pc:couplet2", "paroles - pont": "pc:pont", "chanter": "chanter",
    "auteur des paroles": "auteur_paroles", "style": "style_client", "voix": "voix", "ton": "ton",
    "photo": "photo", "2e version - souhait": "version2_souhait", "_pack": "pack", "_commande_id": "commande_id_quiz",
}


def cle_prop(k):
    return re.sub(r"\s+", " ", fold(k)).strip()


# ==========================================================================
# 4. Lecture des entrées
# ==========================================================================
class EntreeInvalide(Exception):
    pass


def lire_texte(p):
    try:
        return Path(p).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise EntreeInvalide(f"{p} n’est pas en UTF-8")


def lire_json(p):
    try:
        return json.loads(lire_texte(p))
    except json.JSONDecodeError as e:
        raise EntreeInvalide(f"{p} : JSON illisible ({e.msg}, ligne {e.lineno})")


def _reconnues(d):
    return any(cle_prop(k) in CLES_QUIZ for k in d) or lire_commande.version(d) >= 2


def _ligne_chanson(d):
    """Ligne de la chanson : « Prénom » (v1) ou, en v2, _commande_id sans _pour (contrat ; « Prénom » peut être
    traduit dans le résumé visible)."""
    return any(cle_prop(k) == "prenom" for k in d) or (lire_commande.version(d) >= 2
                                                        and lire_commande.est_ligne_chanson(d))


def _choisir_ligne(lignes, commande_id):
    if commande_id and any(d.get("_commande_id") for d in lignes):
        lignes = [d for d in lignes if d.get("_commande_id") == commande_id]
    if not lignes:
        raise EntreeInvalide("aucune ligne de chanson (avec « Prénom ») dans la commande"
                             + (f" pour _commande_id « {commande_id} »" if commande_id else ""))
    if len(lignes) > 1:
        raise EntreeInvalide("plusieurs chansons dans la commande : préciser --commande-id <_commande_id> "
                             "(ou commande_id_quiz dans brief.json)")
    return lignes[0]


def proprietes_en_dict(data, commande_id=None):
    """Accepte {clé: valeur}, [{"key","value"}], [{"name","value"}], un nœud de ligne, une liste de lignes ou une
    commande entière. Une forme inconnue lève EntreeInvalide (jamais ignorée en silence)."""
    if isinstance(data, list):
        if all(isinstance(x, dict) and "key" in x for x in data):
            return {str(x["key"]): "" if x.get("value") is None else str(x["value"]) for x in data}
        if all(isinstance(x, dict) and "name" in x for x in data):
            return {str(x["name"]): "" if x.get("value") is None else str(x["value"]) for x in data}
        lignes = []
        for n in data:  # liste de lignes (nœuds de commande)
            try:
                d = proprietes_en_dict(n)
            except EntreeInvalide:
                continue
            if _ligne_chanson(d):
                lignes.append(d)
        if lignes:
            return _choisir_ligne(lignes, commande_id)
        raise EntreeInvalide("propriétés : liste non reconnue (attendu [{\"key\": …, \"value\": …}])")
    if not isinstance(data, dict):
        raise EntreeInvalide("propriétés : format non reconnu")
    if isinstance(data.get("lineItems"), (dict, list)):
        noeuds = data["lineItems"].get("nodes", data["lineItems"].get("edges", [])) \
            if isinstance(data["lineItems"], dict) else data["lineItems"]
        noeuds = [n.get("node", n) if isinstance(n, dict) else n for n in noeuds]
        return proprietes_en_dict(noeuds, commande_id) if noeuds else _choisir_ligne([], commande_id)
    for k in ("customAttributes", "properties"):
        if isinstance(data.get(k), (list, dict)):
            d = proprietes_en_dict(data[k])
            vid = str(((data.get("variant") or {}).get("id")) or data.get("variant_id") or "")
            pack = VARIANTES_PACK.get(vid.rsplit("/", 1)[-1])
            if pack and "_pack" not in d:
                d["_pack"] = pack
            return d
    plat = {str(k): "" if v is None else str(v) for k, v in data.items() if not isinstance(v, (dict, list))}
    if _reconnues(plat) or not data:
        return plat
    # forme inconnue ({"ligne": [...]}…) : on cherche les propriétés plus bas, sinon on le dit
    trouves = []
    for v in data.values():
        if isinstance(v, (dict, list)) and v:
            try:
                d = proprietes_en_dict(v, commande_id)
            except EntreeInvalide:
                continue
            if _reconnues(d):
                trouves.append(d)
    if len(trouves) == 1:
        return trouves[0]
    if trouves:
        return _choisir_ligne([d for d in trouves if _ligne_chanson(d)], commande_id)
    raise EntreeInvalide("propriétés : format non reconnu (aucune clé du questionnaire : « Prénom », « À éviter »…)")


def brief_depuis_proprietes(props, avertissements=None):
    """Propriétés d’une ligne → champs de brief.json. v1 (clés françaises) : lecture d’avant, inchangée. v2 (« _v ») :
    lire_commande les traduit en propriétés v1 équivalentes (codes → libellés français canoniques), lues ici par le
    même code (brief identique pour une commande française), puis ajoute langue, langue_chant, racine, fuseau,
    cadeau_fuseau. avertissements : liste de (code, message) complétée si un code est inconnu."""
    if lire_commande.version(props) >= 2:
        b = brief_depuis_proprietes(lire_commande.proprietes_v1_equivalentes(props, avertissements))
        b.update(lire_commande.champs_langue(props, avertissements))
        return b
    b = {"paroles_client": {}}
    for k, v in props.items():
        champ = CLES_QUIZ.get(cle_prop(k))
        if not champ:
            continue
        v = canon(v).strip()
        if champ.startswith("pc:"):
            b["paroles_client"][champ[3:]] = v
        elif champ in ("passions", "qualites"):
            b[champ] = [x.strip() for x in v.split(",") if x.strip()]
        else:
            b[champ] = v
    return b


def texte_champ(v):
    if v is None:
        return ""
    if isinstance(v, list):
        return ", ".join(str(x) for x in v if x)
    if isinstance(v, dict):
        return "\n".join(str(x) for x in v.values() if x)
    return str(v)


def compare_valeur(a, b):
    return re.sub(r"\s+", " ", canon(texte_champ(a))).strip() == re.sub(r"\s+", " ", canon(texte_champ(b))).strip()


def genre_pour(v):
    f = cle(texte_champ(v))
    if f in ("il", "garcon", "masculin", "m", "lui", "homme"):
        return "il"
    if f in ("elle", "fille", "feminin", "f", "femme"):
        return "elle"
    if f.startswith("neutr") or f in ("n", "iel"):
        return "neutre"
    return None


def pack_de(v):
    """« Pack Clip illustré animé » est un clip : « clip » est testé avant « animé » (dessin animé 3D = Premium)."""
    f = fold(texte_champ(v))
    if "premium" in f or "3d" in f:
        return "premium"
    if "clip" in f:
        return "clip"
    if "anime" in f:
        return "premium"
    if "chanson" in f:
        return "chanson"
    return None


# ==========================================================================
# 5. Lecture des paroles
# ==========================================================================
class Ligne:
    __slots__ = ("num", "brut", "texte", "type", "section")

    def __init__(self, num, brut, texte, type_):
        self.num, self.brut, self.texte, self.type, self.section = num, brut, texte, type_, None


class Section:
    def __init__(self, tag, type_, num):
        self.tag, self.type, self.num, self.lignes = tag, type_, num, []


def classer_balise(contenu, traduites=()):
    """→ ("en", type) | ("fr", type, suggestion) | ("traduite", type, suggestion) | ("inconnue",)
    traduites : balises d’une autre langue à refuser aussi (pipeline/langues.py → BALISES_TRADUITES, ex. [Coro])."""
    t = re.split(r"[:|]| - ", fold(contenu))[0].strip()
    for motif, type_ in BALISES_EN:
        if re.fullmatch(motif, t):
            return ("en", type_)
    if re.fullmatch(MODIFS_EN, t):
        return ("en", "modif")
    for motif, type_, sugg in BALISES_FR:
        m = re.fullmatch(motif, t)
        if m:
            num = re.search(r"\d+", t)
            return ("fr", type_, sugg.format(n=num.group() if num else "1"))
    for motif, type_, sugg in traduites:
        if re.fullmatch(motif, t):
            num = re.search(r"\d+", t)
            return ("traduite", type_, sugg.format(n=num.group() if num else "1"))
    return ("inconnue",)


def lire_paroles(texte, traduites=()):
    lignes, sections, cur = [], [], None
    for i, brut in enumerate(texte.splitlines(), 1):
        t = canon(brut).strip()
        if not t:
            lignes.append(Ligne(i, brut, t, "vide"))
            continue
        m = re.fullmatch(r"\[([^\[\]]+)\]", t)
        if m:
            L = Ligne(i, brut, t, "balise")
            lignes.append(L)
            kind = classer_balise(m.group(1), traduites)
            type_ = kind[1] if kind[0] in ("en", "fr", "traduite") else "autre"
            if type_ not in ("modif", "autre"):
                cur = Section(m.group(1).strip(), type_, i)
                sections.append(cur)
            continue
        L = Ligne(i, brut, t, "chant")
        if cur is None:
            cur = Section(None, "aucune", i)
            sections.append(cur)
        L.section = cur
        cur.lignes.append(L)
        lignes.append(L)
    return lignes, sections


def syllabes_mot(m):
    """Nombre de syllabes approché. Les hiatus des prénoms comptent pour deux : No-ah, Zo-e, Ma-elle, Le-a,
    Le-o, Lou-ise, Lou-ane, Mi-a, I-an (mais Jean, beau, Georges, cœur restent d’un seul tenant)."""
    lettres = [c for c in canon(m).lower() if c.isalpha()]
    voy = set("aeiouyàâäéèêëîïôöùûüÿœæ")
    n, prev_v = 0, False
    for i, c in enumerate(lettres):
        v = c in voy
        p1 = lettres[i - 1] if i > 0 else ""
        p2 = lettres[i - 2] if i > 1 else ""
        nx = lettres[i + 1] if i + 1 < len(lettres) else ""
        hiatus = bool(p1) and (
            c in "ëïüÿé" or p1 in "éèê"
            or (p1 == "i" and c in "ao" and (i == 1 or p2 not in voy))
            or (p1 == "o" and c == "a")
            or (p1 == "o" and c == "e" and nx != "u")
            or (p1 == "a" and c == "e")
            or (p1 == "e" and c == "a" and nx not in ("u", "n", "m"))
            or (p1 == "e" and c == "o" and p2 != "g")
            or (p1 == "u" and p2 == "o" and c in "iaeé"))
        if v and (not prev_v or hiatus):
            n += 1
        prev_v = v
    w = "".join(lettres)
    if n > 1 and re.search(r"[^aeiouyàâäéèêëîïôöùûü](e|es)$", w):
        n -= 1
    return n if lettres else 0


def syllabes_ligne(t):
    return sum(syllabes_mot(m) for m in LETTRES_RE.findall(canon(t)))


def lignes_txt(nums):
    nums = sorted(set(nums))
    if not nums:
        return ""
    return ("l. " if len(nums) == 1 else "l. ") + ", ".join(str(n) for n in nums[:12]) + (" …" if len(nums) > 12 else "")


def extrait(t, n=60):
    t = canon(t).strip()
    return t if len(t) <= n else t[: n - 1] + "…"


# ==========================================================================
# 6. Le contrôle
# ==========================================================================
# Contrôles qu’une exception notée dans brief.json → "controle_ignorer" peut neutraliser : codes EXACTS uniquement.
# Jamais : À éviter, marques, parenthèses, nombres, balises en français, orthographe ou forme du prénom, entourage
# absent, accords, mode « tel quel »… (consignes du client ou règles qui font échouer Suno).
# « structure.premium » et « style.premium » n’existent plus depuis le 02/10/2026 (Premium = chanson complète, même
# structure que les autres packs, ici comme dans le Worker paroles-ia/src/controle.js).
IGNORABLES = {
    "prenom.tiret", "prenom.anglais", "prenom.frequence", "prenom.refrain", "prenom.prononciation",
    "prenom.minuscule", "prenom.ressemblance", "prenom.suno_absent",
    "longueur.section", "longueur.vers", "longueur.total", "structure.refrain",
    "balises.inconnue", "balises.debut", "balises.section_vide",
    "style.genre", "style.ton", "style.prononciation",
    "age", "occasion", "message_fin", "contenu.passion", "contenu.qualite", "contenu.anecdote",
    "entourage.guillemets", "entourage.appellation", "entourage.inconnu", "appellation.ajout",
    "accords.pronom", "accords.qualite", "mode_b.refrains", "mode_b.auteur", "mode_b.adaptation", "titre.absent",
    "fenetre",
}


FORMES_LANGUE = {"fr": formes_proches, "en": lambda k: langues.formes_proches(k, "en"),
                 "es": lambda k: langues.formes_proches(k, "es")}
RACINE_LANGUE = {"fr": racine, "en": lambda m: langues.racine(m, "en"), "es": lambda m: langues.racine(m, "es")}
_FAMILLES_EVITER = {}


def familles_eviter_langues():
    """{concept: {langue: [mots pliés]}} : familles « À éviter » des 3 langues (le français = SYNONYMES_EVITER)."""
    if not _FAMILLES_EVITER:
        for concept, lst in SYNONYMES_EVITER.items():
            _FAMILLES_EVITER[concept] = {"fr": [concept] + list(lst)}
            for lg in ("en", "es"):
                _FAMILLES_EVITER[concept][lg] = [fold(m) for m in langues.SYNONYMES_EVITER[lg].get(concept, [])]
    return _FAMILLES_EVITER


class Profil:
    """Listes et fonctions du contrôle pour la langue des paroles. fr : EXACTEMENT les listes de ce fichier (aucun
    changement de comportement) ; en, es : listes de pipeline/langues.py (contrôle allégé, voir Controle)."""

    def __init__(self, langue, langue_client=None):
        self.langue = langue
        self.langue_client = langue_client or langue
        if langue == "fr":
            self.stop, self.mots_non_noms, self.titres = STOP, MOTS_NON_NOMS, TITRES_CIVILITE
            self.familles, self.famille_de, self.genre_rel = FAMILLES, FAMILLE_DE, GENRE_REL
            self.det, self.det_simples, self.adj_rel = DETERMINANTS, DET_SIMPLES, ADJ_RELATION
            self.appellations, self.parente_appel, self.groupe_appel = APPELLATIONS, PARENTE_APPEL, groupe_appel
            self.parents_mots = ["papa", "maman", "pere", "mere"]
            self.sep_entourage, self.sep_eviter, self.prefixes_eviter = SEP_ENTOURAGE, SEP_EVITER, [PREFIXES_EVITER]
            self.occasions, self.synonymes, self.figees = OCCASIONS, SYNONYMES_EVITER, FIGEES_EVITER
            self.garde_figee = ("noel", "fouettard")
            self.passion_mots, self.qualite_mots = PASSION_MOTS, QUALITE_MOTS
            self.marques, self.artistes = MARQUES, ARTISTES
            self.mots_courants, self.ambigus = MARQUES_MOTS_COURANTS, set()
            self.racine, self.formes = racine, formes_proches
            self.abreviations, self.indications = ABREVIATIONS_FR, INDICATION_RE
            self.nombre_re, self.suggestion = NOMBRE_RE, suggestion_nombre
            self.balises_traduites, self.entete = [], ENTETE_SANS_CROCHETS
            if self.langue_client != "fr":
                self._textes_client_en(self.langue_client)
            return
        L = langues
        self.stop, self.mots_non_noms, self.titres = L.STOP[langue], L.MOTS_NON_NOMS[langue], L.TITRES_CIVILITE[langue]
        self.familles, self.genre_rel = L.FAMILLES[langue], L.GENRE_REL[langue]
        self.famille_de = {x: fam for fam, lst in self.familles.items() for x in lst}
        self.det, self.det_simples, self.adj_rel = L.DETERMINANTS[langue], L.DET_SIMPLES[langue], L.ADJ_RELATION[langue]
        self.appellations, self.parente_appel = {}, {}
        self.groupe_appel = lambda mot: None   # surnoms (Grandma, Nana…) : rangés dans les relations, non contrôlés
        self.parents_mots = L.PARENTS_MOTS[langue]
        self.sep_entourage = L.SEPARATEURS_ENTOURAGE[langue]
        # « À éviter » peut être écrit dans la langue de l’acheteur, différente de celle des paroles : les 3 langues
        self.sep_eviter = "|".join([SEP_EVITER] + list(L.SEPARATEURS_EVITER.values()))
        self.prefixes_eviter = [PREFIXES_EVITER] + list(L.PREFIXES_EVITER.values())
        self.occasions, self.synonymes = L.OCCASIONS[langue], L.SYNONYMES_EVITER[langue]
        self.figees = set(FIGEES_EVITER) | L.FIGEES_EVITER["en"] | L.FIGEES_EVITER["es"]
        self.garde_figee = tuple(sorted({b_ for _, b_ in self.figees}))
        self.passion_mots, self.qualite_mots = L.PASSION_MOTS[langue], L.QUALITE_MOTS[langue]
        self.marques = list(MARQUES) + L.MARQUES_INTERNATIONALES
        self.artistes = set(ARTISTES) | L.ARTISTES_INTERNATIONAUX
        self.mots_courants = set(MARQUES_MOTS_COURANTS) | L.MOTS_COURANTS_INTERNATIONAUX
        self.ambigus = L.AMBIGUS_INTERNATIONAUX
        self.racine = lambda m: L.racine(m, langue)
        self.formes = lambda k: L.formes_proches(k, langue)
        self.abreviations, self.indications = L.ABREVIATIONS_RE[langue], L.INDICATIONS_RE[langue]
        self.nombre_re = L.NOMBRE_RE[langue]
        self.suggestion = lambda t: L.suggestion_nombre(t, langue)
        self.balises_traduites = [x for lst in L.BALISES_TRADUITES.values() for x in lst]   # [Coro], [Estrofa]…
        self.entete = L.ENTETE_SANS_CROCHETS[langue]
        if self.langue_client != langue:
            self._textes_client_en(self.langue_client)

    def _textes_client_en(self, lc):
        """Acheteur dans une autre langue que les paroles : ses réponses (Entourage, À éviter…) sont lues avec les
        mots des DEUX langues (pronoms, liens de parenté, déterminants). Jamais utilisé pour une commande 100 %
        française."""
        if lc == "fr":
            mnn, tit, fam, det, dets, adj, sep = (MOTS_NON_NOMS, TITRES_CIVILITE, FAMILLE_DE, DETERMINANTS, DET_SIMPLES,
                                                  ADJ_RELATION, SEP_ENTOURAGE)
            stop = STOP
        else:
            L = langues
            mnn, tit, det, dets, adj = (L.MOTS_NON_NOMS[lc], L.TITRES_CIVILITE[lc], L.DETERMINANTS[lc],
                                        L.DET_SIMPLES[lc], L.ADJ_RELATION[lc])
            fam = {x: f for f, lst in L.FAMILLES[lc].items() for x in lst}
            sep, stop = L.SEPARATEURS_ENTOURAGE[lc], L.STOP[lc]
        self.mots_non_noms = set(self.mots_non_noms) | set(mnn)
        self.titres = set(self.titres) | set(tit)
        self.famille_de = {**fam, **self.famille_de}
        self.det, self.det_simples = set(self.det) | set(det), set(self.det_simples) | set(dets)
        self.adj_rel = set(self.adj_rel) | set(adj)
        self.stop = set(self.stop) | set(stop)
        self.sep_entourage = re.compile(self.sep_entourage.pattern + "|" + sep.pattern)
        self.sep_eviter = "|".join([SEP_EVITER] + list(langues.SEPARATEURS_EVITER.values()))
        self.prefixes_eviter = [PREFIXES_EVITER] + list(langues.PREFIXES_EVITER.values())


PROFIL_FR = Profil("fr")


class Controle:
    def __init__(self, brief, props, paroles_txt, style_txt, version_courte=False, extra_marques=(),
                 avertissements=(), langue=None, langue_client=None):
        """langue : langue des PAROLES (fr|en|es ; défaut brief.json → langue_chant, puis langue, puis « fr »).
        langue_client : langue de l’acheteur, celle des phrases de email_e2 (défaut brief.json → langue, puis la
        langue des paroles). En anglais et en espagnol, contrôle allégé : tout ce qui ne dépend pas de la langue est
        gardé, les garde-fous (À éviter, marques, balises) ont des listes par langue, âge / occasion / message / style
        suivent la langue ; accords, surnoms, syllabes et prénoms courants → « non contrôlé » (à vérifier)."""
        self.constats = []
        self.questions, self.informations = [], []
        self.ligne_prononciation = None
        self.brief_existe = brief is not None
        self.brief = brief or {}
        self.props = props
        self.ignorer, refuses = set(), []
        demandes = self.brief.get("controle_ignorer") or []
        for x in (demandes if isinstance(demandes, list) else [demandes]):
            (self.ignorer.add if str(x) in IGNORABLES else refuses.append)(str(x))
        for x in refuses:
            self.add(VERIFIER, "controle_ignorer.refuse", f"brief.json → controle_ignorer : « {x} » refusé (code "
                     f"inexact, ou contrôle impératif : À éviter, marques, parenthèses, nombres, orthographe du "
                     f"prénom…). Ce contrôle reste actif. Codes acceptés : voir IGNORABLES dans le script.")
        for code, msg in avertissements:
            self.add(CORRIGER, code, msg)
        self.version_courte = bool(version_courte or self.brief.get("version_courte"))
        self.paroles_brut = paroles_txt
        self.style_brut = style_txt
        avert_v2 = []
        self.b = self._fusionner(avert_v2)
        for code, msg in avert_v2:
            self.add(VERIFIER, code, msg)
        self._choisir_langues(langue, langue_client)
        self.lignes, self.sections = lire_paroles(paroles_txt, self.L.balises_traduites)
        self.chant = [L for L in self.lignes if L.type == "chant"]
        self.marques = list(self.L.marques) + [(m, [], False) for m in extra_marques if m.strip()]
        for champ in ("passions", "qualites"):  # « Les dinosaures, Le foot » saisi en texte → liste
            if isinstance(self.b.get(champ), str):
                self.b[champ] = [x.strip() for x in canon(self.b[champ]).split(",") if x.strip()]
            elif self.b.get(champ) is not None and not isinstance(self.b.get(champ), list):
                self.b[champ] = [texte_champ(self.b[champ])]
        self.P = canon(texte_champ(self.b.get("prenom"))).strip()
        self.S = None
        self.genre = genre_pour(self.b.get("pour"))
        self.pack = pack_de(self.b.get("pack")) or pack_de(self.b.get("_pack"))
        self.mode_b = "ecris" in fold(texte_champ(self.b.get("mode")))
        ch = fold(texte_champ(self.b.get("chanter")))
        self.tel_quel = self.mode_b and "tel" in ch
        self.rime = self.mode_b and "adapt" in ch
        self.adulte = "adulte" in fold(texte_champ(self.b.get("lien")))
        opts = fold(texte_champ(self.b.get("options")))
        self.express = bool(self.b.get("express")) or "express" in opts
        self.noms_brief = set()      # clés des noms propres écrits par le client (repérage des personnes inventées)
        self.lignes_nom = set()      # lignes où le prénom est chanté
        self.n_prenom = 0
        self.tokens_chant = [(L, m) for L in self.chant for m in WORD_RE.finditer(L.texte)]
        self.plies_chant = [fold(m.group(0)) for _, m in self.tokens_chant]
        self.texte_chant_plie = " ".join(ligne_pliee(L.texte) for L in self.chant)
        pc = self.b.get("paroles_client") or {}
        self.texte_client_paroles = texte_champ(pc)  # mode B : paroles écrites par le client
        self.mots_client_plies = {fold(w) for w in mots(self.texte_client_paroles)}
        self.exempts_forts, self.exempts_faibles = set(), set()  # noms réels (contrôle des marques), voir c_entourage
        self.questions_parentheses = {}

    # ------------------------------------------------------------------ outils
    def add(self, niveau, code, message, lignes=None, suggestion=None):
        if niveau in (CORRIGER, VERIFIER) and code in self.ignorer:
            niveau = IGNORE
        c = OrderedDict([("niveau", niveau), ("controle", code), ("message", message)])
        if lignes:
            c["lignes"] = sorted(set(lignes))
        if suggestion:
            c["suggestion"] = suggestion
        self.constats.append(c)

    def question(self, code, texte, lignes=None):
        if texte not in self.questions:
            self.questions.append(texte)
            self.add(QUESTION, code, texte, lignes)

    def info(self, code, texte):
        if texte not in self.informations:
            self.informations.append(texte)
            self.add(INFO, code, texte)

    def remplacements_brief(self):
        r = self.brief.get("remplacements_pdf")
        if r in (None, "", [], {}):
            return {}
        if not isinstance(r, dict):
            if not any(c["controle"] == "entrees.remplacements_pdf" for c in self.constats):
                self.add(CORRIGER, "entrees.remplacements_pdf", "brief.json → remplacements_pdf doit être un objet "
                         "{\"Li-na\": \"Lina\"} : le PDF et l’email ne pourraient pas remettre les prénoms d’aplomb.")
            return {}
        return {str(k): texte_champ(v) for k, v in r.items()}

    def a(self, niveau):
        return [c for c in self.constats if c["niveau"] == niveau]

    def _choisir_langues(self, langue, langue_client):
        brut = texte_champ(langue or self.b.get("langue_chant") or self.b.get("langue") or "fr")
        self.langue = langues.langue_ou_none(brut)
        if self.langue is None:
            self.add(CORRIGER, "langue.inconnue", f"Langue des paroles « {extrait(brut, 20)} » non prise en charge "
                     f"(fr, en, es) : à trancher par la personne. Contrôle fait en français en attendant.")
            self.langue = "fr"
        brut_c = texte_champ(langue_client or self.b.get("langue") or self.langue)
        self.lc = langues.langue_ou_none(brut_c)
        if self.lc is None:
            self.add(CORRIGER, "langue.inconnue", f"Langue de l’acheteur « {extrait(brut_c, 20)} » non prise en "
                     f"charge (fr, en, es) : à trancher par la personne (phrases au client mises dans la langue des "
                     f"paroles en attendant).")
            self.lc = self.langue
        self.L = PROFIL_FR if (self.langue, self.lc) == ("fr", "fr") else Profil(self.langue, self.lc)
        self.nom_langue = langues.NOMS_LANGUES[self.langue]

    def txt(self, code, **valeurs):
        """Phrase au client (email E2) dans la langue de l’acheteur (pipeline/langues.py → TEXTES_CLIENT)."""
        return langues.texte_client(code, self.lc, **valeurs)

    def citer(self, x):
        return langues.citer(x, self.lc)

    def non_controle(self, code, quoi):
        """Contrôle allégé (anglais, espagnol) : ce point n’est pas vérifié automatiquement, à relire."""
        self.add(VERIFIER, code, f"Non contrôlé en {self.nom_langue} (contrôle allégé) : {quoi}. À relire à la main.")

    def nom_affiche(self):
        return self.P or "l’enfant"

    # ------------------------------------------------------------------ 0. entrées
    def _fusionner(self, avertissements=None):
        b = dict(self.brief)
        if not self.props:
            return b
        r = brief_depuis_proprietes(self.props, avertissements)
        if not self.brief_existe:
            b.update(r)
            return b
        # « langue » et « langue_chant » n’existent que pour une commande v2 (questionnaire traduit)
        graves = {"prenom", "a_eviter", "entourage", "message_fin", "mode", "chanter", "pour", "langue",
                  "langue_chant"}
        for champ, v in r.items():
            if champ == "paroles_client":
                for part, txt in v.items():
                    avant = (b.get("paroles_client") or {}).get(part)
                    if avant is not None and not compare_valeur(avant, txt):
                        self.add(CORRIGER, "entrees.paroles_client",
                                 f"brief.json → paroles_client.{part} ne reprend pas exactement le texte du client "
                                 f"(propriété « Paroles – … » de la commande).")
                b["paroles_client"] = dict(v)
                continue
            if champ not in b or b.get(champ) in (None, "", [], {}):
                if champ in ("langue", "langue_chant") and v == "fr":   # français = valeur par défaut, rien à dire
                    b[champ] = v
                    continue
                if champ in graves and v not in ("", [], {}):
                    self.add(CORRIGER, "entrees." + champ, f"brief.json → « {champ} » est vide mais la commande dit "
                             f"« {extrait(texte_champ(v), 50)} » : la commande fait foi, corriger brief.json.")
                b[champ] = v
                continue
            if compare_valeur(b[champ], v):
                continue
            if champ == "prenom" and canon(texte_champ(b[champ])).casefold() == canon(v).casefold():
                self.add(OK, "entrees.prenom", f"Prénom : majuscules ajustées dans brief.json (« {v} » saisi).")
                b[champ] = canon(texte_champ(b[champ]))
                continue
            niveau = CORRIGER if champ in graves else VERIFIER
            self.add(niveau, "entrees." + champ,
                     f"brief.json → « {champ} » vaut « {extrait(texte_champ(b[champ]), 50)} » mais la commande dit "
                     f"« {extrait(v, 50)} » : la commande fait foi, corriger brief.json.")
            b[champ] = v
        return b

    # ------------------------------------------------------------------ 1. Unicode
    def c_unicode(self):
        invis, tirets, nfd = [], [], []
        for i, brut in enumerate(self.paroles_brut.splitlines(), 1):
            if INVISIBLES_RE.search(brut) or any(unicodedata.category(c) == "Cf" for c in brut):
                invis.append(i)
            if TIRET_DANS_MOT_RE.search(unicodedata.normalize("NFC", brut)):
                tirets.append(i)
            if unicodedata.normalize("NFC", brut) != brut:
                nfd.append(i)
        if invis:
            self.add(CORRIGER, "unicode.invisible", "Caractère invisible (espace de largeur nulle, trait d’union "
                     "conditionnel, marque de direction…) : il casse la recherche du prénom et peut gêner Suno. Le "
                     "supprimer.", invis)
        if tirets:
            self.add(CORRIGER, "unicode.tiret", "Tiret spécial (– — ‑) à l’intérieur d’un mot : utiliser le tiret "
                     "simple « - » (Té-o), sinon le PDF et l’email ne remettent pas le prénom d’aplomb.", tirets)
        if nfd:
            self.add(CORRIGER, "unicode.nfd", "Accents « décomposés » (copier-coller Mac) : réenregistrer le texte en "
                     "forme normale NFC, sinon les remplacements de prénom échouent.", nfd)
        if self.style_brut and (any(unicodedata.category(c) == "Cf" for c in self.style_brut)
                                or unicodedata.normalize("NFC", self.style_brut) != self.style_brut):
            self.add(VERIFIER, "unicode.style", "style.txt contient des caractères invisibles ou décomposés.")
        if not (invis or tirets or nfd):
            self.add(OK, "unicode", "Texte propre (aucun caractère invisible, tirets et accents normaux).")

    # ------------------------------------------------------------------ 2. balises
    def c_balises(self):
        n_ok, francais, inconnues, inline, entetes, repet, traduites = [], [], [], [], [], [], []
        exotiques = [L for L in self.lignes if any(crochet_exotique(c) for c in L.brut)]
        for L in exotiques:
            car = "".join(dict.fromkeys(c for c in L.brut if crochet_exotique(c)))
            self.add(CORRIGER, "balises.crochets", f"Crochets non standard « {car} » : Suno ne reconnaît que [ ] "
                     f"(il chanterait la balise). Écrire « {extrait(L.texte, 30)} » avec [ ].", [L.num])
        for L in self.lignes:
            if L.type == "balise":
                contenu = L.texte[1:-1]
                k = classer_balise(contenu, self.L.balises_traduites)
                if k[0] == "en":
                    n_ok.append(L.texte)
                elif k[0] == "fr":
                    francais.append((L.num, L.texte, k[2]))
                elif k[0] == "traduite":
                    traduites.append((L.num, L.texte, k[2]))
                else:
                    inconnues.append((L.num, L.texte))
            elif L.type == "chant":
                if "[" in L.texte or "]" in L.texte:
                    inline.append(L.num)
                nu = fold(L.texte).strip(" *#_(){}<>:-.=")
                if ENTETE_SANS_CROCHETS.fullmatch(nu) or self.L.entete.fullmatch(nu):
                    entetes.append((L.num, L.texte))
                if re.search(r"\((bis|ter|x\s?\d)\)|(^|\s)(x|×)\s?\d\b|\bbis\b|\bter\b", fold(L.texte)):
                    repet.append(L.num)
        for num, t, sugg in francais:
            self.add(CORRIGER, "balises.francais", f"Balise en français {t} : Suno comprend les balises anglaises "
                     f"(SKILL §4). Écrire {sugg}.", [num], sugg)
        for num, t, sugg in traduites:
            self.add(CORRIGER, "balises.traduite", f"Balise traduite {t} : Suno comprend seulement les balises "
                     f"anglaises et chanterait celle-ci. Écrire {sugg}.", [num], sugg)
        for num, t in inconnues:
            self.add(VERIFIER, "balises.inconnue", f"Balise inconnue {t} : Suno peut l’ignorer ou la mal comprendre.",
                     [num])
        if inline:
            self.add(CORRIGER, "balises.dans_ligne", "Crochets au milieu d’une ligne chantée : une balise doit être "
                     "seule sur sa ligne.", inline)
        for num, t in entetes:
            self.add(CORRIGER, "balises.sans_crochets", f"« {extrait(t, 30)} » ressemble à un titre de section sans "
                     f"crochets : Suno le chanterait. Écrire la balise entre crochets, ex. [Chorus].", [num])
        if repet:
            self.add(CORRIGER, "balises.repetition", "Indication de répétition (bis, x2…) : Suno la chante. Écrire "
                     "les vers en entier.", repet)
        sans_balise = [s for s in self.sections if s.type == "aucune"]
        if not any(L.type == "balise" for L in self.lignes):
            self.add(CORRIGER, "balises.absentes", "Aucune balise [Verse 1] / [Chorus]… : la structure Suno manque.")
        elif sans_balise:
            self.add(VERIFIER, "balises.debut", "Des vers précèdent la première balise.",
                     [L.num for L in sans_balise[0].lignes])
        vides = [s for s in self.sections if s.type != "aucune" and not s.lignes]
        for s in vides:
            self.add(VERIFIER, "balises.section_vide", f"Section [{s.tag}] sans aucun vers.", [s.num])
        if n_ok and not (francais or inline or entetes or repet or exotiques or traduites):
            self.add(OK, "balises", f"Balises Suno entre crochets, en anglais ({len(n_ok)}).")

    # ------------------------------------------------------------------ 3. parenthèses
    def c_parentheses(self):
        lignes = [L for L in self.lignes if "(" in L.texte or ")" in L.texte
                  or any(parenthese_exotique(c) for c in L.brut)]
        if lignes:
            for L in lignes:
                exo = "".join(dict.fromkeys(c for c in L.brut if parenthese_exotique(c)))
                self.add(CORRIGER, "parentheses", f"Parenthèse{f' (forme spéciale « {exo} »)' if exo else ''} : Suno "
                         f"chante le contenu en chœur. « {extrait(L.brut)} »", [L.num],
                         "retirer les parenthèses (ou toute la partie entre parenthèses)")
        else:
            self.add(OK, "parentheses", "Aucune parenthèse.")

    # ------------------------------------------------------------------ 4. nombres, symboles, sigles
    def c_nombres(self):
        trouve = False
        for L in self.chant:
            for m in self.L.nombre_re.finditer(L.texte):
                trouve = True
                s = self.L.suggestion(m.group(0))
                self.add(CORRIGER, "nombres", f"Nombre en chiffres « {m.group(0).strip()} » : l’écrire en lettres "
                         f"(Suno lit mal les chiffres)." + (f" → « {s} »" if s else ""), [L.num], s)
            symb = [c for c in L.texte if c in "%&+=@#*_/\\|<>{}~^$€£°§·•" or unicodedata.category(c) == "So"]
            if symb:
                trouve = True
                self.add(CORRIGER, "symboles", f"Symbole non chantable « {''.join(dict.fromkeys(symb))} » "
                         f"(point médian, barre, emoji…) : l’écrire en toutes lettres.", [L.num])
            romains = []
            for w in WORD_RE.findall(L.texte):
                n = romain(w)
                if n:
                    romains.append(w)
                    sugg = ordinal(n) if re.search(r"[a-zè]$", w) else en_lettres(n)
                    if self.langue != "fr":
                        sugg = langues.nombre_en_lettres(n, self.langue)
                    self.add(CORRIGER, "nombres", f"Chiffre romain « {w} » : l’écrire en lettres (Suno l’épelle)."
                             + (f" → « {sugg} »" if sugg else ""), [L.num], sugg)
            autres = [c for c in L.texte if unicodedata.category(c) == "No"]
            if romains or autres:
                trouve = True
            if autres:
                self.add(CORRIGER, "nombres", f"Chiffre spécial « {''.join(dict.fromkeys(autres))} » (exposant, "
                         f"fraction, chiffre entouré) : l’écrire en lettres.", [L.num])
            sig = [w for w in WORD_RE.findall(L.texte) if w.isupper() and sum(c.isalpha() for c in w) >= 2
                   and w not in romains]
            if sig:
                trouve = True
                self.add(CORRIGER, "sigles", f"Sigle ou mot en capitales ({', '.join(sig)}) : Suno risque de "
                         f"l’épeler. L’écrire en minuscules ou en toutes lettres.", [L.num])
            ab = self.L.abreviations.findall(L.texte)
            if ab:
                trouve = True
                self.add(CORRIGER, "abreviations", f"Abréviation ({', '.join(a + '.' for a in ab)}) : écrire le mot "
                         f"entier.", [L.num])
        if not trouve:
            self.add(OK, "nombres", "Nombres et dates en lettres, aucun symbole, sigle ni abréviation.")

    # ------------------------------------------------------------------ 5. prénom
    def formes_trouvees(self, cibles, nmots=1, minuscules=None):
        """Occurrences dans les vers chantés dont la clé (ou la clé phonétique) vaut une des cibles.
        Un mot tout en minuscules sans tiret (« une rose », « une pierre ») n’est pas compté comme le prénom :
        il est mis de côté dans `minuscules` (liste) si on la fournit."""
        cibles = [c for c in cibles if c and len(cle(c)) >= 2]
        cles_ = {cle(c) for c in cibles}
        pcles = {pfold(c) for c in cibles if len(cle(c)) >= 3}
        res = []
        for L in self.chant:
            toks = list(WORD_RE.finditer(L.texte))
            i = 0
            while i < len(toks):
                pris = False
                for k in range(1, max(1, nmots) + 1):
                    j = i + k - 1
                    if j >= len(toks):
                        break
                    span = L.texte[toks[i].start():toks[j].end()]
                    exact = cle(span) in cles_
                    if not (exact or pfold(span) in pcles):
                        continue
                    if span[:1].islower() and "-" not in span:
                        if not exact:
                            continue
                        if minuscules is not None:
                            minuscules.append((L.num, span))
                    else:
                        res.append((L.num, span, i))
                    i = j + 1
                    pris = True
                    break
                if not pris:
                    i += 1
        return res

    def c_prenom(self):
        P = self.P
        if not P:
            self.add(CORRIGER, "prenom.absent_brief", "Aucun prénom dans le brief ni dans la commande.")
            return
        pron = canon(texte_champ(self.b.get("prononciation"))).strip()
        S_brief = canon(texte_champ(self.b.get("prenom_suno"))).strip()
        nmots = max(1, len(P.split()))
        minus = []
        occ = self.formes_trouvees([P, S_brief, pron if len(cle(pron)) >= 3 else ""], nmots, minus)
        for num, f in minus:
            self.add(VERIFIER, "prenom.minuscule", f"« {f} » en minuscules : si c’est le prénom, écrire « {S_brief or P} » ; "
                     f"sinon (mot courant), rien à faire.", [num])
        formes = Counter(f for _, f, _ in occ)
        # forme chantée : brief.json, sinon déduite des paroles (la forme à tiret la plus fréquente)
        S = S_brief
        if not S and formes:
            avec_tiret = [f for f, _ in formes.most_common() if "-" in f]
            S = avec_tiret[0] if avec_tiret else formes.most_common(1)[0][0]
            if self.brief_existe:
                self.add(VERIFIER, "prenom.suno_absent", f"brief.json n’a pas de « prenom_suno » : forme déduite des "
                         f"paroles « {S} ». L’ajouter dans brief.json (le PDF et l’email en ont besoin).")
        self.S = S or P
        S = self.S
        bons = [n for n, f, _ in occ if f == S]
        self.lignes_nom = set(bons)
        # 5a. forme chantée vs prénom saisi
        self._valider_forme(P, S, pron)
        # 5b. occurrences écrites autrement
        for f, n in formes.items():
            if f == S:
                continue
            nums = [x for x, ff, _ in occ if ff == f]
            if dehyph(f) == dehyph(P) and f.replace("-", "") == f and "-" in S:
                self.add(CORRIGER, "prenom.sans_tiret", f"« {f} » sans tiret ({n} fois) alors que la forme chantée est "
                         f"« {S} » : l’écrire « {S} » partout.", nums, S)
            elif f.casefold() == S.casefold():
                self.add(CORRIGER, "prenom.casse", f"« {f} » : majuscules différentes de « {S} » (le PDF et l’email "
                         f"ne le remettraient pas d’aplomb).", nums, S)
            else:
                pourquoi = "accent différent" if fold(f) == fold(S) or fold(dehyph(f)) == fold(dehyph(P)) else \
                    "orthographe différente"
                self.add(CORRIGER, "prenom.orthographe", f"« {f} » : {pourquoi} du prénom saisi « {P} » (forme chantée "
                         f"« {S} »). Écrire « {S} ».", nums, S)
        total = len(bons)
        self.n_prenom = total
        if not occ:
            niveau = VERIFIER if self.mode_b else CORRIGER
            self.add(niveau, "prenom.absent", f"Le prénom « {P} » n’apparaît dans aucun vers.")
        elif total and not self.mode_b and not self.version_courte and total < 6:
            self.add(VERIFIER, "prenom.frequence", f"Le prénom revient {total} fois (SKILL §4 : 6 à 10 fois).")
        elif total and not self.mode_b and len(self.lignes_nom) > 10:
            self.add(VERIFIER, "prenom.frequence", f"Le prénom est chanté sur {len(self.lignes_nom)} vers (SKILL §4 : "
                     f"6 à 10 fois) : risque de lassitude.", sorted(self.lignes_nom))
        # 5c. refrain qui commence et finit par le prénom
        refrains = [s for s in self.sections if s.type in ("chorus", "finalchorus") and s.lignes]
        if refrains and not self.mode_b:
            r = refrains[0]
            k_nom = {cle(S), cle(P)}
            premiers = WORD_RE.findall(r.lignes[0].texte)
            if not premiers or cle(premiers[0]) not in k_nom:
                self.add(VERIFIER, "prenom.refrain", f"Le 1er refrain ne commence pas par « {S} » (SKILL §4 : le refrain "
                         f"commence et finit par le prénom).", [r.lignes[0].num])
            elif not any(cle(w) in k_nom for w in WORD_RE.findall(r.lignes[-1].texte)):
                self.add(VERIFIER, "prenom.refrain", f"Le dernier vers du refrain ne contient pas « {S} ».",
                         [r.lignes[-1].num])
        # 5d. ressemblances (faute de frappe)
        kP = cle(P)
        deja = {(n, i) for n, _, i in occ}
        exclus = {cle(x) for x in ("Noël", "Elle", "Belle", "Lune", "Terre")}
        for L in self.chant:
            for i, m in enumerate(WORD_RE.finditer(L.texte)):
                w = m.group(0)
                if (L.num, i) in deja or not w[0].isupper() or (i == 0 and "-" not in w):
                    continue
                kw = cle(w)
                if kw in exclus or kw in self.noms_brief or len(kP) < 4:
                    continue
                seuil = 1 if len(kP) < 7 else 2
                if 0 < levenshtein(kw, kP) <= seuil:
                    self.add(VERIFIER, "prenom.ressemblance", f"« {w} » ressemble au prénom « {P} » : faute de frappe ?",
                             [L.num])
        if total and not any(c["controle"].startswith("prenom.") and c["niveau"] == CORRIGER for c in self.constats):
            self.add(OK, "prenom", f"Prénom : « {P} » saisi, chanté « {S} » ({total} fois), écrit pareil partout.")
        # 5e. email E2 : ligne de prononciation + questions
        self.ligne_prononciation = self.txt("ligne_prononciation", S=S)
        if self.langue == "fr" and self.lc == "fr":
            self._questions_prenom(P, S, pron)
        elif self.langue == "fr":
            self.add(VERIFIER, "prenom.non_controle", f"Acheteur en {langues.NOMS_LANGUES[self.lc]} : les questions "
                     f"automatiques sur le prénom (accent oublié, prénom rare) ne sont pas posées. Les poser à la "
                     f"main si besoin.")
        else:
            self.non_controle("prenom.non_controle", "prénoms courants, accent oublié à la saisie, prénom rare (la "
                              "ligne « Le prénom sera chanté… » reste posée au client)")

    def _valider_forme(self, P, S, pron):
        if re.search(r"[^\w\- ]", S) or re.search(r"\d|_", S):
            self.add(CORRIGER, "prenom.forme", f"Forme chantée « {S} » : seulement des lettres et des tirets.")
        if P[:1].isupper() and S[:1].islower():
            self.add(CORRIGER, "prenom.casse", f"Forme chantée « {S} » : mettre la majuscule comme « {P} ».")
        Pc, Sc = dehyph(P), dehyph(S)
        accents_P = Counter(c for c in canon(P).lower() if unicodedata.decomposition(c))
        accents_S = Counter(c for c in canon(S).lower() if unicodedata.decomposition(c))
        suit_pron = bool(pron) and (Sc.casefold() == dehyph(pron).casefold() or pfold(S) == pfold(pron))
        if Sc.casefold() == Pc.casefold():
            pass
        elif suit_pron:
            self.add(OK, "prenom.forme", f"Forme chantée « {S} » écrite d’après la prononciation donnée « {pron} ».")
        elif fold(Sc) == fold(Pc) or pfold(S) == pfold(P):
            perdus = accents_P - accents_S
            if perdus:
                self.add(CORRIGER, "prenom.accent", f"Forme chantée « {S} » : l’accent de « {P} » "
                         f"({', '.join(perdus)}) a disparu, Suno risque de mal le prononcer.")
            else:
                self.add(OK, "prenom.forme", f"Forme chantée « {S} » réécrite pour la prononciation de « {P} » "
                         f"(comme « Té-o » pour Théo).")
        else:
            self.add(CORRIGER, "prenom.forme", f"Forme chantée « {S} » ne correspond pas au prénom saisi « {P} »"
                     + (f" ni à sa prononciation « {pron} »." if pron else "."))
        if self.langue != "fr":
            self._valider_forme_langue(S, pron)
            return
        if "-" not in S and syllabes_mot(P) >= 2:
            self.add(CORRIGER, "prenom.tiret", f"« {S} » sans tiret : TADASONG §8.1 demande le prénom découpé avec "
                     f"un tiret pour la prononciation française (ex. Té-o, A-dam, I-nès).")
        if pron and "-" in pron and re.fullmatch(r"[^\W\d_]+(?:\s*-\s*[^\W\d_]+)+", pron):
            n_pron = len(re.split(r"\s*-\s*", pron))
            n_S = len(S.split("-"))
            if n_pron != n_S:
                self.add(CORRIGER, "prenom.prononciation", f"Prononciation donnée « {pron} » ({n_pron} syllabes) mais "
                         f"forme chantée « {S} » ({n_S} morceau{'x' if n_S > 1 else ''}) : découper comme le client "
                         f"(SKILL §4, « ma-èl » → « Ma-ël »).")
        elif pron:
            self.add(VERIFIER, "prenom.prononciation", f"Prononciation en texte libre « {pron} » : vérifier à la main "
                     f"que « {S} » la respecte.")
        if cle(P) in PRENOMS_ANGLAIS:
            self.add(VERIFIER, "prenom.anglais", f"« {P} » risque d’être chanté à l’anglaise : écouter le prénom dans "
                     f"Suno ; si besoin, essayer sans tiret ou avec une voix féminine (SKILL §4).")

    def _valider_forme_langue(self, S, pron):
        """Anglais, espagnol : pas de tiret exigé (la règle du tiret vaut pour la prononciation française)."""
        if pron:
            self.add(VERIFIER, "prenom.prononciation", f"Prononciation donnée « {pron} » : vérifier à la main que "
                     f"« {S} » la respecte (non contrôlé en {self.nom_langue}).")

    def _questions_prenom(self, P, S, pron):
        connus = PRENOMS_PLIES.get(cle(P), set())
        if connus and P not in connus and not any(P.casefold() == c.casefold() for c in connus):
            avec_accent = sorted(c for c in connus if fold(c) == fold(P) and c != P and canon(c) != fold(c).title()
                                 and c[1:].casefold() != P[1:].casefold())
            if avec_accent and not any(unicodedata.decomposition(ch) for ch in P):
                prop = " ou ".join(f"« {c} »" for c in avec_accent)
                self.question("prenom.accent_saisi", self.txt("prenom.accent_saisi", P=P, prop=prop))
        if not pron and not connus:
            fin = fold(P)[-1:] if P else ""
            q = self.txt("prenom.rare.debut", P=P)
            if fin in ("s", "t", "x", "z", "d"):
                q += self.txt("prenom.rare.final", fin=fin, S=S)
            else:
                q += self.txt("prenom.rare.si", S=S)
            q += self.txt("prenom.rare.fin")
            self.question("prenom.rare", q)

    # ------------------------------------------------------------------ 6. entourage
    def analyser_entourage(self, texte):
        """Découpe l’Entourage en morceaux {noms, appellations, relations}. Les pronoms, mots-outils et civilités
        (Il, Elle, Ils, Mme, M., Dr…) ne sont jamais des noms ; un mot à majuscule en début de phrase qui n’est pas un
        prénom courant est « incertain » (à vérifier, pas à corriger)."""
        res = []
        texte = canon(texte)
        texte = re.sub(r"(?i)\bgrand(s?)\s+(p[èe]re|m[èe]re|parents|papa|maman)\b", r"grand\1-\2", texte)
        for phrase in re.split(r"(?<=[.!?…])\s+|\n+", texte):
            premier = True
            morceaux = []
            for ch in self.L.sep_entourage.split(phrase):
                ch = ch.strip(" .!?:-«»\"“”()")
                if not ch:
                    continue
                guill = re.findall(r"[«\"“]\s*([^»\"”]+?)\s*[»\"”]", ch)
                noms, appels, rels, incertains = [], [], [], set()
                for t in WORD_RE.findall(ch):
                    debut, premier = premier, False
                    f = fold(t)
                    fs = f[:-1] if f.endswith("s") and len(f) > 3 else f
                    if f in self.L.mots_non_noms or f in self.L.titres or f in self.L.adj_rel:
                        continue
                    if self.L.groupe_appel(t):
                        appels.append(t)
                    elif f in self.L.famille_de or fs in self.L.famille_de or f in self.L.parente_appel:
                        rels.append(t)
                    elif t[0].isupper() and len(cle(t)) >= 2:
                        noms.append(t)
                        if debut and cle(t) not in PRENOMS_PLIES:
                            incertains.add(t)
                if rels or appels:
                    incertains = set()
                morceaux.append({"texte": ch, "noms": noms, "appellations": appels, "relations": rels,
                                 "guillemets": guill, "incertains": incertains})
            # apposition : « Il a un chien, Pixel » et « Lili, la nounou » ne forment qu’un seul proche
            fus = []
            for mc in morceaux:
                prec = fus[-1] if fus else None
                det = fold((WORD_RE.findall(mc["texte"]) or [""])[0]) in self.L.det
                if prec and not prec["noms"] and prec["relations"] and not prec["appellations"] \
                        and mc["noms"] and not mc["relations"] and not mc["appellations"]:
                    pass
                elif prec and prec["noms"] and not prec["relations"] and not prec["appellations"] and det \
                        and not mc["noms"] and (mc["relations"] or mc["appellations"]):
                    pass
                else:
                    fus.append(mc)
                    continue
                prec["texte"] += ", " + mc["texte"]
                for k in ("noms", "appellations", "relations", "guillemets"):
                    prec[k] = prec[k] + mc[k]
                prec["incertains"] |= mc["incertains"]
            res += fus
        return res

    def noms_avec_lien(self, texte):
        """Noms propres collés à un lien (« son chat Simba », « Simba le chat », « Simba, son chat », « tata Elsa ») :
        ce sont de vraies personnes ou de vrais animaux, même si le nom est aussi celui d’un personnage."""
        res = set()
        toks = WORD_RE.findall(canon(texte))
        for i, t in enumerate(toks):
            if not t[:1].isupper() or fold(t) in self.L.mots_non_noms or len(cle(t)) < 2:
                continue
            voisins = []
            j = i - 1
            while j >= 0 and fold(toks[j]) in self.L.adj_rel:
                j -= 1
            if j >= 0:
                voisins.append(toks[j])
            j = i + 1
            while j < len(toks) and (fold(toks[j]) in self.L.det_simples or fold(toks[j]) in self.L.adj_rel) and j < i + 3:
                j += 1
            if j < len(toks):
                voisins.append(toks[j])
            for v in voisins:
                fv = fold(v)
                if self.L.groupe_appel(v) or fv in self.L.famille_de or (fv.endswith("s") and fv[:-1] in self.L.famille_de) \
                        or fv in self.L.parente_appel:
                    res.add(cle(t))
        return res

    def c_entourage(self):
        ent = texte_champ(self.b.get("entourage"))
        for champ in ("de_la_part_de", "anecdotes", "message_fin"):
            for m in WORD_RE.findall(canon(texte_champ(self.b.get(champ)))):
                if m[0].isupper() and fold(m) not in self.L.mots_non_noms:
                    self.noms_brief.add(cle(m))
        for m in WORD_RE.findall(canon(self.texte_client_paroles)):  # mode B : noms écrits par le client
            if m[0].isupper() and fold(m) not in self.L.mots_non_noms:
                self.noms_brief.add(cle(m))
        # Noms réels, exemptés du contrôle des marques (un chien « Simba », une sœur « Elsa ») :
        # forts = prénom, « De la part de », tout nom collé à un lien ; faibles = autres noms de l’Entourage.
        # Un nom cité seulement dans les anecdotes ou le message (« il chante Elsa ») n’est PAS exempté.
        self.exempts_forts = {cle(self.P)} if self.P else set()
        for m in WORD_RE.findall(canon(texte_champ(self.b.get("de_la_part_de")))):
            if m[0].isupper() and fold(m) not in self.L.mots_non_noms and not self.L.groupe_appel(m):
                self.exempts_forts.add(cle(m))
        for champ in ("entourage", "anecdotes", "message_fin", "de_la_part_de"):
            self.exempts_forts |= self.noms_avec_lien(texte_champ(self.b.get(champ)))
        self.exempts_forts |= self.noms_avec_lien(self.texte_client_paroles)
        for mc in self.analyser_entourage(ent):
            for n in mc["noms"]:
                (self.exempts_forts if mc["relations"] or mc["appellations"] else self.exempts_faibles).add(cle(n))
        if not ent.strip() or self.mode_b:
            if ent.strip() and self.mode_b:
                self.add(VERIFIER, "entourage.mode_b", "Mode « J’écris mes paroles » avec un entourage rempli : "
                         "non contrôlé (on garde le texte du client).")
            return
        morceaux = self.analyser_entourage(ent)
        remplacements = {canon(k): v for k, v in self.remplacements_brief().items()}
        cites = []
        for mc in morceaux:
            for n in mc["noms"]:
                self.noms_brief.add(cle(n))
        for mc in morceaux:
            rels_client = {self.L.famille_de.get(fold(r), self.L.famille_de.get(fold(r)[:-1])) for r in mc["relations"]}
            rels_client.discard(None)
            for n in mc["noms"]:
                occ = self.formes_trouvees([n], max(1, len(n.split())))
                bonnes = [(num, f) for num, f, _ in occ if f == n or (("-" in f) and dehyph(f) == dehyph(n))]
                autres = [(num, f) for num, f, _ in occ if (num, f) not in bonnes]
                for num, f in autres:
                    self.add(CORRIGER, "entourage.orthographe", f"« {f} » : le client a écrit « {n} ». Recopier "
                             f"exactement (accents, majuscules).", [num], n)
                if not occ:
                    if n in mc["incertains"]:
                        self.add(VERIFIER, "entourage.absent", f"« {n} » (début de phrase : « {extrait(mc['texte'], 40)} ») "
                                 f"n’est cité dans aucun vers : si c’est un proche, le citer ; si c’est un simple mot, "
                                 f"rien à faire.")
                    else:
                        self.add(CORRIGER, "entourage.absent", f"« {n} » ({extrait(mc['texte'], 40)}) n’est cité dans "
                                 f"aucun vers (SKILL §4 : chaque proche au moins une fois).")
                    continue
                cites.append(n)
                for num, f in bonnes:
                    if "-" in f and f != n and f not in remplacements:
                        niveau = CORRIGER if self.brief_existe else VERIFIER
                        self.add(niveau, "entourage.remplacement_pdf", f"« {f} » est écrit avec tiret : ajouter "
                                 f"\"{f}\": \"{n}\" dans brief.json → remplacements_pdf (sinon le PDF et l’email "
                                 f"affichent « {f} »).", [num])
                        remplacements[f] = n
                self._lien_devine(n, bonnes, mc, rels_client)
            if not mc["noms"]:
                cherche = mc["appellations"] or mc["relations"]
                if not cherche:
                    continue
                cles_ = []
                for w in cherche:
                    f = fold(w)
                    fam = self.L.famille_de.get(f) or self.L.famille_de.get(f[:-1])
                    g = self.L.groupe_appel(w)
                    if g:
                        cles_ += self.L.appellations[g]
                    if fam:
                        cles_ += self.L.familles[fam]
                    for g2 in self.L.parente_appel.get(f, ()):
                        cles_ += self.L.appellations[g2]
                    if fam == "parents":
                        cles_ += self.L.parents_mots
                    cles_.append(f)
                if correspond(self.plies_chant, self.texte_chant_plie, cles_):
                    cites.append(extrait(mc["texte"], 30))
                else:
                    niveau = CORRIGER if mc["appellations"] else VERIFIER
                    self.add(niveau, "entourage.absent", f"« {extrait(mc['texte'], 40)} » n’est pas cité "
                             f"(mot pour mot introuvable).")
            for g in mc["guillemets"]:
                if g and not correspond(self.plies_chant, self.texte_chant_plie, [fold(g)]) and \
                        cle(g) not in {cle(x) for x in mc["noms"]}:
                    self.add(VERIFIER, "entourage.guillemets", f"Détail entre guillemets « {g} » "
                             f"({extrait(mc['texte'], 40)}) non repris.")
            if mc["appellations"] and mc["noms"]:
                groupes = {self.L.groupe_appel(a) for a in mc["appellations"]}
                if not any(self.L.groupe_appel(m.group(0)) in groupes for _, m in self.tokens_chant):
                    self.add(VERIFIER, "entourage.appellation", f"Le client dit « {extrait(mc['texte'], 40)} » : "
                             f"l’appellation n’est pas reprise dans les paroles.")
        if cites:
            self.add(OK, "entourage", "Proches cités : " + ", ".join(dict.fromkeys(cites)) + ".")

    def _lien_devine(self, nom, occurrences, mc, rels_client):
        """Un lien de parenté (« son cousin Sacha ») posé dans les paroles mais pas donné par le client."""
        for num, forme in occurrences:
            L = next(x for x in self.chant if x.num == num)
            toks = list(WORD_RE.finditer(L.texte))
            idx = next((i for i, m in enumerate(toks) if m.group(0) == forme or cle(m.group(0)) == cle(forme)), None)
            if idx is None:
                continue
            j = idx - 1
            while j >= 0 and fold(toks[j].group(0)) in self.L.adj_rel:
                j -= 1
            if j < 0:
                continue
            w = fold(toks[j].group(0))
            fam = self.L.famille_de.get(w) or self.L.famille_de.get(w[:-1] if w.endswith("s") else w)
            if not fam or self.L.groupe_appel(toks[j].group(0)):
                continue
            debut = j - 1 if j >= 1 and fold(toks[j - 1].group(0)) in self.L.det else j
            phrase = L.texte[toks[debut].start():toks[idx - 1].end()]
            if rels_client:
                if fam not in rels_client and not (fam in ("grandpere", "grandmere") and "grandsparents" in rels_client):
                    self.add(CORRIGER, "entourage.lien", f"« {phrase} » : le client a écrit « {extrait(mc['texte'], 40)} » "
                             f"(lien différent).", [num])
                else:
                    gp = self.L.genre_rel.get(w.rstrip("s"))
                    gc = {self.L.genre_rel.get(fold(r).rstrip("s")) for r in mc["relations"]} - {None}
                    if gp and gc and gp not in gc:
                        self.add(CORRIGER, "entourage.lien", f"« {phrase} » : le client a écrit "
                                 f"« {extrait(mc['texte'], 40)} » (masculin / féminin différent).", [num])
            elif not mc["appellations"]:
                self.question("entourage.lien", self.txt("entourage.lien", nom=nom, phrase=phrase), [num])
            return

    # ------------------------------------------------------------------ 7. appellations (Papi / Papy…)
    def c_appellations(self):
        if self.langue != "fr":
            exemples = {"en": "Grandma / Granny / Nana", "es": "Abuela / Abuelita / Yaya"}.get(self.langue, "")
            self.non_controle("appellation.non_controle", f"surnoms familiaux ({exemples}…) et prénoms ajoutés qui ne "
                              f"viennent pas des réponses du client")
            return
        champs = ["entourage", "de_la_part_de", "anecdotes", "message_fin"]
        client_txt = " \n ".join(texte_champ(self.b.get(c)) for c in champs)
        client_txt += " \n " + texte_champ(self.b.get("paroles_client"))
        orth_client, parente = {}, set()
        norm_client = re.sub(r"(?i)\bgrand(s?)\s+(p[èe]re|m[èe]re|parents|papa|maman)\b", r"grand\1-\2",
                             canon(client_txt))
        for t in WORD_RE.findall(norm_client):
            g = groupe_appel(t)
            if g:
                orth_client.setdefault(g, set()).add(t.casefold())
            parente |= PARENTE_APPEL.get(fold(t), set())
        vus = {}
        for L in self.chant:
            toks = WORD_RE.findall(L.texte)
            for i, t in enumerate(toks):
                g = groupe_appel(t)
                if not g:
                    continue
                suite = toks[i + 1] if i + 1 < len(toks) and toks[i + 1][0].isupper() else ""
                vus.setdefault(g, []).append((L.num, t, (t + " " + suite).strip()))
        for g, lst in vus.items():
            if g in orth_client:
                mauvais = [(n, t) for n, t, _ in lst if t.casefold() not in orth_client[g]]
                if mauvais:
                    ecrit = sorted({t for _, t in mauvais})
                    attendu = " / ".join(sorted({x.capitalize() for x in orth_client[g]}))
                    self.add(CORRIGER, "appellation.orthographe", f"« {', '.join(ecrit)} » : le client écrit « {attendu} ». "
                             f"Garder son orthographe.", [n for n, _ in mauvais], attendu)
            elif g in parente and self.lc != "fr":
                self.add(VERIFIER, "appellation.surnom", f"Nous avons écrit « {lst[0][2]} » : surnom à confirmer avec "
                         f"l’acheteur (question non posée automatiquement : acheteur en "
                         f"{langues.NOMS_LANGUES[self.lc]}).", [lst[0][0]])
            elif g in parente:
                self.question("appellation.surnom", self.txt("appellation.surnom", appel=lst[0][2],
                                                             nom=self.nom_affiche()), [lst[0][0]])
            else:
                self.add(VERIFIER, "appellation.ajout", f"« {lst[0][2]} » n’apparaît pas dans les réponses du client : "
                         f"personne ajoutée ? (ne jamais inventer un proche)", [n for n, _, _ in lst])
        # prénoms courants ajoutés qui ne viennent pas du client
        connus = self.noms_brief | {cle(self.P), cle(self.S or "")} | {cle(x) for x in
                                                                     mots(texte_champ(self.b.get("entourage")))} \
            | {cle(x) for x in mots(self.texte_client_paroles)}
        for L in self.chant:
            for i, m in enumerate(WORD_RE.finditer(L.texte)):
                w = m.group(0)
                if i == 0 or not w[0].isupper():
                    continue
                k = cle(w)
                if k in PRENOMS_PLIES and k not in connus and pfold(w) not in {pfold(x) for x in [self.P, self.S or ""]}:
                    self.add(VERIFIER, "entourage.inconnu", f"« {w} » : prénom absent des réponses du client "
                             f"(personne inventée ?).", [L.num])

    # ------------------------------------------------------------------ 8. À éviter
    def termes_a_eviter(self):
        txt = canon(texte_champ(self.b.get("a_eviter")))
        termes = []
        for morceau in re.split(r"[,;\n]|" + self.L.sep_eviter + r"|\.\s+", txt):
            m = morceau.strip(" .!:-«»\"“”'")
            avant = None
            while avant != m:
                avant = m
                for prefixes in self.L.prefixes_eviter:
                    mm = prefixes.match(fold(m))
                    if mm and mm.end() > 0:
                        m = m[mm.end():].strip(" .!:-«»\"“”'")
                        break
                if self.L is not PROFIL_FR:   # « no spiders please », « nada de arañas, por favor »
                    mm = POLITESSE_FIN_RE.search(fold(m))
                    if mm:
                        m = m[:mm.start()].strip(" .!:-«»\"“”'")
            if len(cle(m)) >= 3:
                termes.append(m)
        return termes

    def _famille_eviter(self, k):
        """Mots stricts (même famille) et mots d’ambiance (thème) liés au mot plié k."""
        if self.L is not PROFIL_FR:
            return self._famille_eviter_langues(k)
        ks = {k} | ({k[:-1]} if len(k) > 3 and k[-1] in "sx" else set())
        stricts, theme = set(), set()
        for cle_s, lst in SYNONYMES_EVITER.items():
            if ks & formes_proches(cle_s) or (len(k) >= 5 and racine(k) == racine(cle_s)):
                stricts |= {cle_s, *lst}
        for x in ks:
            fam = FAMILLE_DE.get(x)
            if fam:
                stricts |= {fold(m) for m in FAMILLES[fam]}
            g = groupe_appel(x)
            if g:
                stricts |= {fold(m) for m in APPELLATIONS[g]}
            for g2 in PARENTE_APPEL.get(x, ()):
                stricts |= {fold(m) for m in APPELLATIONS[g2]}
        for cle_p, lst in PASSION_MOTS.items():
            if racine(cle_p) == racine(k) or cle(k).startswith(cle(cle_p)):
                theme |= {fold(m) for m in lst}
        stricts.discard(k)
        return stricts, theme - stricts

    def _famille_eviter_langues(self, k):
        """Anglais, espagnol, ou acheteur dans une autre langue que les paroles : familles « À éviter » des 3 langues
        (même concept : mort / death / muerte), reconnues sur le mot du client, cherchées dans les paroles."""
        ks = {k} | ({k[:-1]} if len(k) > 3 and k[-1] in "sx" else set())
        stricts, theme = set(), set()
        for concept, par_langue in familles_eviter_langues().items():
            for lg, membres in par_langue.items():
                f, r = FORMES_LANGUE[lg], RACINE_LANGUE[lg]
                if any(ks & f(m) or (len(k) >= 5 and r(k) == r(m)) for m in membres):
                    stricts |= {m for lst in par_langue.values() for m in lst}
                    break
        for x in ks:
            fam = self.L.famille_de.get(x)
            if fam:
                stricts |= {fold(m) for m in self.L.familles.get(fam, [])}
            g = self.L.groupe_appel(x)
            if g:
                stricts |= {fold(m) for m in self.L.appellations[g]}
        for cle_p, lst in PASSION_MOTS.items():
            proche = racine(cle_p) == racine(k) or cle(k).startswith(cle(cle_p)) \
                or any(k == fold(m) for m in self.L.passion_mots.get(cle_p, []))
            if proche:
                theme |= {fold(m) for m in self.L.passion_mots.get(cle_p, lst)}
        stricts.discard(k)
        return stricts, theme - stricts

    def _mot_dans(self, k, toks, avec_famille=True):
        """Le mot plié k (ou une forme proche, ou un mot de sa famille) est-il dans toks [(brut, plié)] ?
        → (mot tel qu’écrit, strict)."""
        if self.L is PROFIL_FR:
            formes = formes_proches(k)
        else:   # le mot du client peut être dans sa langue ou dans celle des paroles
            formes = set().union(*(FORMES_LANGUE[lg](k) for lg in {self.langue, self.lc}))
        stricts, theme = self._famille_eviter(k) if avec_famille else (set(), set())
        f_stricts = set().union(*(self.L.formes(x) for x in stricts)) if stricts else set()
        for brut, t in toks:
            tt = t.replace("-", "")
            if tt in formes or (len(k) >= 5 and self.L.racine(tt) == self.L.racine(k)) or tt in f_stricts:
                return brut, True
        for brut, t in toks:
            tt = t.replace("-", "")
            if any(tt == x.replace("-", "") or (len(x) >= 5 and tt.startswith(x.replace("-", ""))) for x in theme):
                return brut, False
        return None, False

    def c_a_eviter(self):
        termes = self.termes_a_eviter()
        if not termes:
            if texte_champ(self.b.get("a_eviter")).strip():
                self.add(VERIFIER, "a_eviter", f"« À éviter » non découpé en mots : relire à la main "
                         f"« {extrait(texte_champ(self.b.get('a_eviter')), 60)} ».")
            else:
                self.add(OK, "a_eviter", "« À éviter » : rien de demandé.")
            return
        titre = canon(texte_champ(self.b.get("titre")))
        cibles = [(L.num, L.texte) for L in self.chant] + ([(0, titre)] if titre else [])
        alerte = False
        for t in termes:
            mots_t = [w for w in mots(t) if fold(w) not in self.L.stop]
            phrase = ligne_pliee(t).strip()
            garde_figee = any(x in phrase.split() for x in self.L.garde_figee)
            touches, partiels, vus, vus_p = [], [], [], []
            for num, texte in cibles:
                lp = ligne_pliee(texte)
                toks = [(w, fold(w)) for w in WORD_RE.findall(texte)]
                if not garde_figee:  # « le Père Noël » ne compte pas pour « son père »
                    sauter = set()
                    for i in range(len(toks) - 1):
                        if (toks[i][1], toks[i + 1][1]) in self.L.figees:
                            sauter |= {i, i + 1}
                    toks = [x for i, x in enumerate(toks) if i not in sauter]
                if " " + phrase + " " in lp and (garde_figee or len(mots_t) > 1):
                    touches.append(num)
                    vus.append(phrase)
                    continue
                if len(mots_t) <= 1:
                    k = fold(mots_t[0]) if mots_t else phrase
                    if " " in k:
                        continue
                    trouve, strict = self._mot_dans(k, toks)
                    if trouve and strict:
                        touches.append(num)
                        vus.append(trouve)
                    elif trouve:
                        partiels.append(num)
                        vus_p.append(trouve)
                else:
                    contenu = [fold(w) for w in mots_t if len(cle(w)) >= 4]
                    res = [self._mot_dans(w, toks, avec_famille=False)[0] for w in contenu]
                    presents = [r for r in res if r]
                    if contenu and len(presents) == len(contenu):
                        touches.append(num)
                        vus += presents
                    elif presents:
                        partiels.append(num)
                        vus_p += presents
            vus_txt = ", ".join(f"« {v} »" for v in dict.fromkeys(vus))
            vus_p_txt = ", ".join(f"« {v} »" for v in dict.fromkeys(vus_p))
            if touches:
                alerte = True
                ou = "le titre contient" if touches == [0] else \
                    "les paroles" + (" et le titre" if 0 in touches else "") + " contiennent"
                self.add(CORRIGER, "a_eviter", f"« {t} » est dans « À éviter » mais {ou} {vus_txt} : consigne "
                         f"impérative du client.", [n for n in touches if n])
            if partiels:
                alerte = True
                self.add(VERIFIER, "a_eviter", f"« À éviter » dit « {t} » : {vus_p_txt} apparaît, vérifier que le "
                         f"sujet n’est pas évoqué.", [n for n in partiels if n])
        if self.lc != self.langue:
            self.add(VERIFIER, "a_eviter.langue", f"« À éviter » écrit en {langues.NOMS_LANGUES[self.lc]}, paroles en "
                     f"{self.nom_langue} : seules les familles connues (mort, araignée, serpent, loup…) sont traduites "
                     f"automatiquement. Relire le sens de chaque consigne.")
        if not alerte:
            self.add(OK, "a_eviter", "« À éviter » : " + ", ".join(f"« {t} »" for t in termes) + " absent(s) des "
                     "paroles et du titre (mot, pluriel, féminin, mots de la même famille). Le sens reste à relire.")

    # ------------------------------------------------------------------ 9. marques et personnages
    def marques_dans(self, texte, artistes_seulement_sans_maj=False):
        """Marques / personnages présents. Un nom en N mots est cherché sur N mots au plus, séparés seulement par
        une espace, un tiret ou une apostrophe (« Pat’ Patrouille », « Spider-Man », « Spiderman ») : jamais en
        recollant des mots voisins (« je dis » n’est pas « Jedi », « d’or à » n’est pas « Dora », « Oui, oui » n’est
        pas « Oui-Oui »). artistes_seulement_sans_maj (style.txt) : en minuscules, seuls les artistes comptent."""
        t = canon(texte)
        toks = list(LETTRES_RE.finditer(t))
        k = [cle(m.group(0)) for m in toks]
        res = []
        for nom, variantes, prenom_possible in self.marques:
            for v in [nom] + variantes:
                parts = [x for x in (cle(w) for w in LETTRES_RE.findall(canon(v))) if x]
                kv = "".join(parts)
                if len(kv) < 3:
                    continue
                trouve = None
                for i in range(len(toks)):
                    if not kv.startswith(k[i]):
                        continue
                    acc = ""
                    for j in range(i, min(i + len(parts), len(toks))):
                        if j > i and not re.fullmatch(r"[\s'\-]*", t[toks[j - 1].end():toks[j].start()]):
                            break
                        acc += k[j]
                        if acc in (kv, kv + "s"):
                            span = t[toks[i].start():toks[j].end()]
                            if nom in MARQUES_FORME_EXACTE and span != canon(v):
                                break
                            maj = any(m.group(0)[:1].isupper() for m in toks[i:j + 1])
                            if artistes_seulement_sans_maj and not maj and nom not in self.L.artistes:
                                break
                            trouve = maj
                            break
                        if not kv.startswith(acc):
                            break
                    if trouve is not None:
                        break
                if trouve is not None:
                    res.append((nom, prenom_possible, v, trouve))
                    break
        return res

    def _statut_nom(self, v, pp):
        """Un nom de personnage chanté : « fort » (vrai nom donné avec un lien) / « faible » (nom de l’Entourage) /
        « client_b » (écrit dans les paroles du client, sans lien) / None (personnage à remplacer)."""
        k = cle(v)
        if k in self.exempts_forts:
            return "fort"
        if pp and k in self.exempts_faibles:
            return "faible"
        if pp and self.mode_b and k in {cle(w) for w in mots(self.texte_client_paroles)}:
            return "client_b"
        return None

    def c_marques(self):
        trouve = False
        for L in self.chant:
            for nom, pp, v, maj in self.marques_dans(L.texte):
                if (nom in self.L.mots_courants and not maj) or nom in self.L.ambigus:
                    self.add(VERIFIER, "marques.evocation", f"« {extrait(v, 30).lower()} » rappelle « {nom} » : vérifier "
                             f"que ce n’est pas le personnage (sinon, l’évoquer autrement).", [L.num])
                    continue
                statut = self._statut_nom(v, pp)
                if statut in ("fort", "faible"):
                    self.add(VERIFIER, "marques.prenom", f"« {v} » est aussi un nom de personnage ou de marque : c’est "
                             f"le vrai nom donné par le client"
                             + (" (avec son lien)" if statut == "fort" else " dans l’Entourage") +
                             ", on le garde, mais Suno peut le refuser (si besoin, l’écrire avec un tiret).", [L.num])
                    continue
                if statut == "client_b":
                    self.add(VERIFIER, "marques.prenom", f"« {v} » (écrit dans les paroles du client) : vrai prénom "
                             f"ou personnage ? Question posée au client.", [L.num])
                    self.question("marques.client_b", self.txt("marques.client_b", v=v), [L.num])
                    continue
                trouve = True
                self.add(CORRIGER, "marques", f"« {nom} » : personnage, marque, club ou célébrité. L’évoquer à notre façon "
                         f"(TADASONG §6.1) ; Suno bloque souvent ces noms.", [L.num])
        titre = texte_champ(self.b.get("titre"))
        for nom, pp, v, maj in self.marques_dans(titre):
            if (nom in self.L.mots_courants and not maj) or nom in self.L.ambigus:
                continue
            if self._statut_nom(v, pp) not in ("fort", "faible"):
                trouve = True
                self.add(CORRIGER, "marques.titre", f"Titre : « {nom} » est un personnage ou une marque.")
        # ce que le client a écrit (champs du questionnaire)
        champs = ["passions", "anecdotes", "entourage", "message_fin", "de_la_part_de", "qualites", "paroles_client",
                  "version2_souhait"]
        cites_client = {}   # nom de la liste → forme reconnue chez le client (« Paw Patrol »)
        for c in champs:
            for nom, pp, v, maj in self.marques_dans(texte_champ(self.b.get(c))):
                if (nom in self.L.mots_courants and not maj) or nom in self.L.ambigus:
                    continue
                if self._statut_nom(v, pp) in ("fort", "faible"):
                    continue
                cites_client.setdefault(nom, v)
        for nom, v in cites_client.items():
            dans_paroles = any(nom == n for L in self.chant for n, _, _, _ in self.marques_dans(L.texte))
            if not dans_paroles:   # acheteur non francophone : sa forme à lui, pas le titre français
                self.info("marques.client", self.txt("marques.client", nom=nom if self.lc == "fr" else v))
        # passions ajoutées à la main par le client, recopiées telles quelles
        for p in self.b.get("passions") or []:
            if isinstance(p, str) and cle(p) not in PASSIONS_QUIZ and not self.marques_dans(p):
                contenu = [w for w in mots(p) if fold(w) not in self.L.stop and w[0].isupper() and len(cle(w)) >= 4
                           and fold(w) not in self.L.famille_de]
                for w in contenu:
                    nums = [L.num for L in self.chant if w in WORD_RE.findall(L.texte)]
                    if nums:
                        self.add(VERIFIER, "marques.passion", f"Passion ajoutée par le client « {p} » citée telle quelle "
                                 f"(« {w} ») : si c’est un personnage, une marque ou un jeu, l’évoquer autrement.", nums)
        if not trouve:
            self.add(OK, "marques", "Aucun personnage, marque, club ni célébrité de la liste de base.")

    # ------------------------------------------------------------------ 10. accords (« Pour »)
    def _autre_personne(self, tok, kS):
        """Le mot désigne-t-il quelqu’un d’autre que l’enfant (proche, animal, prénom) ?"""
        f = fold(tok)
        if cle(tok) in kS or f in MOTS_NON_NOMS:
            return False
        return bool(f in FAMILLE_DE or (f.endswith("s") and f[:-1] in FAMILLE_DE) or groupe_appel(tok)
                    or f in PARENTE_APPEL or tok[:1].isupper())

    def c_accords(self):
        if self.langue != "fr":
            if any("·" in L.texte for L in self.chant):
                self.add(CORRIGER, "accords.point_median", "Point médian (·) : imprononçable. Choisir un mot épicène.",
                         [L.num for L in self.chant if "·" in L.texte])
            pour = texte_champ(self.b.get("pour")) or "?"
            self.non_controle("accords.non_controle", f"accords avec Pour = {pour} (" + {
                "en": "he / she / they, his / her / their", "es": "él / ella, pequeño / pequeña, -o / -a, niño / niña"
            }.get(self.langue, "") + ")")
            return
        g = self.genre
        if not g:
            self.add(VERIFIER, "accords.pour", f"Champ « Pour » vide ou inconnu (« {texte_champ(self.b.get('pour'))} ») : "
                     f"accords non contrôlés.")
            return
        attendu = {"il": "m", "elle": "f"}.get(g)
        S = self.S or self.P
        kS = {cle(S), cle(self.P)}
        copules = {("tu", "es"), ("t", "es"), ("tu", "seras"), ("tu", "deviens"), ("tu", "restes"), ("tu", "etais"),
                   ("t", "etais")}
        arret = {"et", "qui", "que", "quand", "avec", "comme", "mais", "car", "dans", "sur", "pour", "sous", "chez",
                 "on", "il", "elle", "je", "nous", "vous", "tu", "t", "de", "du", "a", "au", "aux", "en"}
        det_role = {"le", "la", "l", "un", "une", "mon", "ma", "ton", "ta", "notre", "votre"}
        possessifs_pl = {"mes", "tes", "ses", "nos", "vos", "leurs", "ces"}
        ponct = re.compile(r"[,;:.!?…]")
        fautes = []
        for L in self.chant:
            ms = list(WORD_RE.finditer(L.texte))
            toks = [m.group(0) for m in ms]
            f = [fold(t) for t in toks]
            x = [lx(t) for t in toks]

            def coupure(k):  # ponctuation entre le mot k et le suivant
                return k + 1 >= len(ms) or bool(ponct.search(L.texte[ms[k].end():ms[k + 1].start()]))

            def partitif(k):  # « le plus beau DES cadeaux », « la plus belle DE MES étoiles » : accord avec ce nom
                j = k + 1
                if coupure(k):
                    return False
                if f[j] == "des":
                    return True
                if f[j] in ("de", "d") and j + 1 < len(f) and (f[j + 1] in possessifs_pl or f[j + 1] == "entre"):
                    return True
                return f[j] == "de" and j + 2 < len(f) and f[j + 1] in ("tous", "toutes") and f[j + 2] in \
                    possessifs_pl | {"les"}

            def superlatif_partitif(k):
                return k >= 1 and f[k - 1] == "plus" and partitif(k)

            def groupe_ferme(k):  # « le champion [de la Terre] » puis ponctuation ou fin : pas de verbe derrière
                if coupure(k):
                    return True
                j = k + 1
                if f[j] not in ("de", "des", "du", "d"):
                    return False
                j += 1
                while j < len(f) and f[j] in DET_SIMPLES and not coupure(j - 1):
                    j += 1
                if j < len(f) and x[j] in LEXIQUE and not coupure(j - 1):   # « des petits dinos »
                    j += 1
                return j < len(f) and not coupure(j - 1) and coupure(j)     # un seul nom, puis fin du groupe

            def devant_un_nom(k):  # « joyeux anniversaire », « petite étoile » : l’adjectif va avec ce nom-là
                return (not coupure(k) and x[k + 1] not in LEXIQUE and f[k + 1] not in STOP
                        and f[k + 1] not in DETERMINANTS and f[k + 1] not in ADVERBES and cle(toks[k + 1]) not in kS)

            cand = {}
            for i in range(len(f)):
                debut = None
                if i + 1 < len(f) and (f[i], f[i + 1]) in copules:      # « tu es… », « t’es… »
                    debut, fin = i + 2, i + 7
                elif f[i] == "toi":                                      # « toi, la plus… »
                    debut, fin = i + 1, i + 5
                if debut is not None:
                    for k in range(debut, min(fin, len(f))):
                        if f[k] in arret:
                            break
                        if x[k] in LEXIQUE and not devant_un_nom(k) and not superlatif_partitif(k):
                            cand[k] = CORRIGER
                        if coupure(k):
                            break
                if cle(toks[i]) in kS:
                    k = i + 1                                            # « I-nès, princesse… », « Inès la douce »
                    while k < len(f) and k < i + 5:
                        if cle(toks[k]) in kS or f[k] in DETERMINANTS or f[k] == "plus":
                            k += 1
                            continue
                        if x[k] in LEXIQUE and not devant_un_nom(k) and not superlatif_partitif(k):
                            cand[k] = CORRIGER
                        break
                    j = i - 1                                            # « ma petite Inès »
                    while j >= 0 and not coupure(j):
                        if x[j] in LEXIQUE:
                            cand[j] = CORRIGER
                        elif not (f[j] in DETERMINANTS or f[j] == "plus"):
                            break
                        j -= 1
                # rôle ou superlatif en tête de groupe, sans sujet : « Le roi des dinos, le champion de la Terre »,
                # « Six ans aujourd’hui, le plus fort de l’univers ». Au refrain (ou sur un vers avec le prénom),
                # c’est l’enfant → à corriger ; ailleurs → à vérifier. « Papa, le roi des crêpes » est ignoré.
                if (i == 0 or coupure(i - 1)) and f[i] in det_role and not (i > 0 and self._autre_personne(toks[i - 1], kS)):
                    k = None
                    j = i + 1
                    if j + 1 < len(f) and f[j] == "plus" and x[j + 1] in LEXIQUE and not partitif(j + 1) \
                            and not devant_un_nom(j + 1):
                        k = j + 1
                    else:
                        while j < len(f) and x[j] in LEXIQUE and x[j] not in ROLES_LX and not coupure(j):
                            j += 1
                        if j < len(f) and x[j] in ROLES_LX and not (j + 1 < len(f) and not coupure(j)
                                                                    and self._autre_personne(toks[j + 1], kS)):
                            k = j
                    if k is not None and k not in cand and groupe_ferme(k):
                        au_refrain = L.section is not None and L.section.type in ("chorus", "finalchorus")
                        cand[k] = CORRIGER if (au_refrain or L.num in self.lignes_nom) else VERIFIER
            mauvais = []
            for k in sorted(cand):
                gk, autre = LEXIQUE[x[k]]
                if (attendu and gk != attendu) or g == "neutre":
                    mauvais.append((toks[k], autre, cand[k]))
            for w, autre, niveau in dict.fromkeys(mauvais):
                fautes.append(L.num)
                if self.tel_quel and fold(w) in self.mots_client_plies:
                    # « Chanter tel quel » : on ne change pas le mot du client, on lui pose la question
                    if g == "neutre":
                        q = self.txt("accords.client.neutre", w=w)
                    else:
                        q = self.txt("accords.client.genre", w=w, g=g.capitalize(), autre=autre)
                    if self.lc != "fr":   # acheteur non francophone : la question française n’est pas posée
                        self.add(VERIFIER, "accords.client", f"« {w} » (texte du client, « tel quel ») ne s’accorde pas "
                                 f"avec Pour = {g.capitalize()} : question à poser à la main en "
                                 f"{langues.NOMS_LANGUES[self.lc]}, mot gardé.", [L.num])
                        continue
                    self.add(VERIFIER, "accords.client", f"« {w} » (texte du client, « tel quel ») ne s’accorde pas "
                             f"avec Pour = {g.capitalize()} : question posée au client, mot gardé.", [L.num])
                    self.question("accords.client", q, [L.num])
                elif g == "neutre":
                    self.add(niveau, "accords", f"« {w} » : Pour = Neutre, utiliser un mot épicène (magique, drôle, "
                             f"formidable…) ou tourner la phrase autrement.", [L.num])
                else:
                    self.add(niveau, "accords", f"« {w} » ne s’accorde pas avec Pour = {g.capitalize()} : "
                             f"écrire « {autre} »." + ("" if niveau == CORRIGER else " (si c’est bien l’enfant)"),
                             [L.num], autre)
        # pronoms
        pron_faux = {"il": r"\belle\b", "elle": r"\bil\b", "neutre": r"\b(il|elle)\b"}[g]
        lignes_p, seuls = [], []
        prec = {}
        for s_ in self.sections:
            for a, b_ in zip(s_.lignes, s_.lignes[1:]):
                prec[b_.num] = a
        for L in self.chant:
            t = IMPERSONNEL_RE.sub(" ", fold(L.texte))
            if re.search(pron_faux, t):
                lignes_p.append(L.num)
                contexte = WORD_RE.findall(L.texte) + (WORD_RE.findall(prec[L.num].texte) if L.num in prec else [])
                if not any(self._autre_personne(w, kS) for w in contexte):
                    seuls.append(L.num)
        if lignes_p:
            if g == "neutre":
                self.add(VERIFIER, "accords.pronom", "Pour = Neutre : « il » / « elle » utilisé. Vérifier qu’il ne "
                         "désigne pas l’enfant (SKILL §4 : parler avec « tu »).", lignes_p)
            else:
                faux = "elle" if g == "il" else "il"
                if len(seuls) >= 3:
                    self.add(CORRIGER, "accords.pronom", f"« {faux} » revient {len(seuls)} fois sans autre personne à "
                             f"côté alors que Pour = {g.capitalize()} : paroles écrites pour un autre enfant ? Écrire "
                             f"« {'il' if g == 'il' else 'elle'} » ou le prénom.", seuls)
                else:
                    self.add(VERIFIER, "accords.pronom", f"« {faux} » utilisé alors que Pour = {g.capitalize()} : "
                             f"vérifier qu’il désigne quelqu’un d’autre que {self.nom_affiche()}.", lignes_p)
        # qualités choisies, accordées au mauvais genre ailleurs dans le texte
        if attendu:
            for m_, f_, n_ in QUALITES:
                mauvaise = f_ if attendu == "m" else m_
                if fold(m_) == fold(f_):
                    continue
                nums = [L.num for L in self.chant if fold(mauvaise) in [fold(x) for x in WORD_RE.findall(L.texte)]
                        and L.num not in fautes]
                if nums:
                    self.add(VERIFIER, "accords.qualite", f"« {mauvaise.lower()} » (forme {'féminine' if attendu == 'm' else 'masculine'}) "
                             f"apparaît : vérifier qu’il ne qualifie pas {self.nom_affiche()}.", nums)
        if any("·" in L.texte for L in self.chant):
            self.add(CORRIGER, "accords.point_median", "Point médian (·) : imprononçable. Choisir un mot épicène.",
                     [L.num for L in self.chant if "·" in L.texte])
        if not fautes:
            self.add(OK, "accords", f"Accords cohérents avec Pour = {g.capitalize()} (contrôle automatique des "
                     f"tournures « tu es… », « {S}, … »).")

    # ------------------------------------------------------------------ 11. âge, occasion, message de fin
    def c_age_occasion_message(self):
        if self.mode_b:
            return
        if self.langue != "fr":
            self._age_occasion_message_langue()
            return
        age = re.search(r"\d+", texte_champ(self.b.get("age")))
        occ_txt = texte_champ(self.b.get("occasion"))
        occ_f = fold(occ_txt)
        if age:
            n = int(age.group())
            mot = fold(en_lettres(n) or "").replace("-", " ")
            ordi = fold(ordinal(n) or "").replace("-", " ")
            tp = self.texte_chant_plie
            unite = ("an", "ans", "bougie", "bougies", "printemps", "hivers", "etes")
            present = n > 0 and (any(f" {mot} {u} " in tp for u in unite) or (ordi and f" {ordi} " in tp))
            en_chiffres = [L.num for L in self.chant if re.search(rf"(?<!\d){n}(?!\d)", L.texte)]
            if present:
                self.add(OK, "age", f"Âge présent en lettres (« {en_lettres(n)} »).")
            elif en_chiffres:
                self.add(CORRIGER, "age", f"Âge écrit en chiffres : écrire « {en_lettres(n)} ».", en_chiffres,
                         en_lettres(n))
            elif n > 0:
                niveau = CORRIGER if ("anniversaire" in occ_f or not self.adulte) else VERIFIER
                self.add(niveau, "age", f"Âge donné ({n} ans) mais « {en_lettres(n)} ans » n’apparaît pas.")
        if occ_txt.strip():
            cle_occ = next((k for k in OCCASIONS if occ_f.startswith(fold(k))), None)
            if cle_occ:
                kw = correspond(self.plies_chant, self.texte_chant_plie, OCCASIONS[cle_occ])
                if kw:
                    self.add(OK, "occasion", f"Occasion « {occ_txt} » évoquée (« {kw} »).")
                else:
                    self.add(CORRIGER, "occasion", f"L’occasion « {occ_txt} » n’est pas évoquée (aucun mot comme "
                             f"{', '.join(OCCASIONS[cle_occ][:4])}…).")
            else:
                detail = occ_txt.split(":", 1)[-1]
                contenu = [racine(w) for w in mots_contenu(detail, 4)]
                racines = {racine(t) for t in self.plies_chant}
                if contenu and any(r in racines for r in contenu):
                    self.add(OK, "occasion", f"Occasion « {occ_txt} » évoquée.")
                else:
                    self.add(VERIFIER, "occasion", f"Occasion « {occ_txt} » : rien de reconnu dans les paroles, "
                             f"vérifier qu’elle est évoquée.")
        msg = texte_champ(self.b.get("message_fin"))
        if msg.strip():
            contenu = [racine(w) for w in mots_contenu(msg, 3)]
            if not contenu:
                return
            outro = [L for s in self.sections if s.type == "outro" for L in s.lignes] or \
                    (self.sections[-1].lignes if self.sections else [])
            r_outro = {racine(w) for L in outro for w in WORD_RE.findall(L.texte)}
            r_tout = {racine(t) for t in self.plies_chant}
            part_outro = sum(r in r_outro for r in contenu) / len(contenu)
            part_tout = sum(r in r_tout for r in contenu) / len(contenu)
            if part_outro >= 0.6:
                self.add(OK, "message_fin", f"Message de fin repris dans l’Outro (« {extrait(msg, 40)} »).")
            elif part_tout >= 0.6:
                self.add(VERIFIER, "message_fin", f"Message de fin présent, mais pas dans l’Outro (SKILL §4).")
            else:
                self.add(CORRIGER, "message_fin", f"Message de fin du client absent : « {extrait(msg, 60)} ».")

    def _age_occasion_message_langue(self):
        """Anglais, espagnol : âge en lettres (six years old, cumples seis…), mots de l’occasion et message de fin
        dans la langue des paroles (pipeline/langues.py)."""
        lg, rl = self.langue, self.L.racine
        age = re.search(r"\d+", texte_champ(self.b.get("age")))
        occ_txt = texte_champ(self.b.get("occasion"))
        occ_f = fold(occ_txt)
        if age:
            n = int(age.group())
            sugg = langues.age_en_lettres(n, lg)
            en_chiffres = [L.num for L in self.chant if re.search(rf"(?<!\d){n}(?!\d)", L.texte)]
            if langues.age_present(n, self.texte_chant_plie, lg):
                self.add(OK, "age", f"Âge présent en lettres (« {langues.nombre_en_lettres(n, lg)} »).")
            elif en_chiffres:
                self.add(CORRIGER, "age", f"Âge écrit en chiffres : écrire « {sugg} ».", en_chiffres, sugg)
            elif n > 0:
                niveau = CORRIGER if ("anniversaire" in occ_f or not self.adulte) else VERIFIER
                self.add(niveau, "age", f"Âge donné ({n} ans) mais « {sugg} » n’apparaît pas (formes acceptées : "
                         + {"en": "« six years », « turning six », « sixth birthday »",
                            "es": "« seis años », « cumples seis », « sexto cumpleaños »"}.get(lg, "") + ").")
        if occ_txt.strip():
            cle_occ = next((k for k in OCCASIONS if occ_f.startswith(fold(k))), None)
            if cle_occ:
                kws = self.L.occasions.get(cle_occ, [])
                kw = correspond(self.plies_chant, self.texte_chant_plie, kws)
                if kw:
                    self.add(OK, "occasion", f"Occasion « {occ_txt} » évoquée (« {kw} »).")
                else:
                    self.add(CORRIGER, "occasion", f"L’occasion « {occ_txt} » n’est pas évoquée (aucun mot comme "
                             f"{', '.join(kws[:4])}…).")
            else:
                detail = occ_txt.split(":", 1)[-1]
                contenu = [rl(w) for w in mots_contenu(detail, 4, self.L.stop)]
                if contenu and any(r in {rl(t) for t in self.plies_chant} for r in contenu):
                    self.add(OK, "occasion", f"Occasion « {occ_txt} » évoquée.")
                else:
                    self.add(VERIFIER, "occasion", f"Occasion « {occ_txt} » : rien de reconnu dans les paroles, "
                             f"vérifier qu’elle est évoquée.")
        msg = texte_champ(self.b.get("message_fin"))
        if msg.strip():
            contenu = [rl(w) for w in mots_contenu(msg, 3, self.L.stop)]
            if not contenu:
                return
            outro = [L for s in self.sections if s.type == "outro" for L in s.lignes] or \
                    (self.sections[-1].lignes if self.sections else [])
            r_outro = {rl(w) for L in outro for w in WORD_RE.findall(L.texte)}
            r_tout = {rl(t) for t in self.plies_chant}
            part_outro = sum(r in r_outro for r in contenu) / len(contenu)
            part_tout = sum(r in r_tout for r in contenu) / len(contenu)
            if part_outro >= 0.6:
                self.add(OK, "message_fin", f"Message de fin repris dans l’Outro (« {extrait(msg, 40)} »).")
            elif part_tout >= 0.6:
                self.add(VERIFIER, "message_fin", "Message de fin présent, mais pas dans l’Outro (SKILL §4).")
            elif self.lc != self.langue:
                self.add(VERIFIER, "message_fin", f"Message de fin écrit en {langues.NOMS_LANGUES[self.lc]}, paroles "
                         f"en {self.nom_langue} : vérifier qu’il est repris (traduit) dans l’Outro : "
                         f"« {extrait(msg, 60)} ».")
            else:
                self.add(CORRIGER, "message_fin", f"Message de fin du client absent : « {extrait(msg, 60)} ».")

    # ------------------------------------------------------------------ 12. passions, qualités, anecdotes
    def c_contenu(self):
        if self.mode_b:
            return
        if self.langue != "fr":
            self._contenu_langue()
            return
        racines = {racine(t) for t in self.plies_chant}
        manquantes = []
        for p in self.b.get("passions") or []:
            p = texte_champ(p)
            if self.marques_dans(p):
                continue
            kws = []
            for w in mots_contenu(p, 3):
                r = racine(w)
                kws.append(fold(w))
                for k, lst in PASSION_MOTS.items():
                    if racine(k) == r or cle(k) == cle(w) or cle(w).startswith(cle(k)):
                        kws += lst
            if not (correspond(self.plies_chant, self.texte_chant_plie, kws)
                    or any(racine(w) in racines for w in mots_contenu(p, 4))):
                manquantes.append(p)
        for p in manquantes:
            self.add(VERIFIER, "contenu.passion", f"Passion « {p} » non reconnue mot pour mot (peut être évoquée "
                     f"autrement : à relire).")
        q_manq = []
        for q in self.b.get("qualites") or []:
            q = texte_champ(q)
            kws = [fold(w) for w in mots_contenu(q, 3)]
            for k, lst in QUALITE_MOTS.items():
                if cle(q).startswith(k) or any(cle(w).startswith(k) for w in mots(q)):
                    kws += lst
            if not correspond(self.plies_chant, self.texte_chant_plie, kws):
                q_manq.append(q)
        for q in q_manq:
            self.add(VERIFIER, "contenu.qualite", f"Qualité « {q} » non reconnue dans les paroles.")
        anec = texte_champ(self.b.get("anecdotes"))
        if anec.strip():
            contenu = [racine(w) for w in mots_contenu(anec, 5) if cle(w) != cle(self.P)]
            if contenu and not any(r in racines for r in contenu):
                self.add(VERIFIER, "contenu.anecdote", f"Anecdote non reprise ? « {extrait(anec, 60)} »")
        if not manquantes and not q_manq and (self.b.get("passions") or self.b.get("qualites")):
            self.add(OK, "contenu", "Passions et qualités évoquées.")

    def _contenu_langue(self):
        """Anglais, espagnol : passions et qualités (libellés français canoniques ou texte libre) cherchées avec les
        mots de la langue des paroles. Seulement « à vérifier », comme en français."""
        stop, rl = set(self.L.stop) | STOP, self.L.racine
        racines = {rl(t) for t in self.plies_chant}
        manquantes = []
        for p in self.b.get("passions") or []:
            p = texte_champ(p)
            if self.marques_dans(p):
                continue
            kws = list(self.L.passion_mots.get(PASSION_DE_LIBELLE.get(cle(p)), []))
            for w in mots_contenu(p, 3, stop):
                kws.append(fold(w))
                for k in PASSION_MOTS:
                    if racine(k) == racine(w) or cle(k) == cle(w) or cle(w).startswith(cle(k)):
                        kws += self.L.passion_mots.get(k, [])
                for lst in self.L.passion_mots.values():
                    if fold(w) in {fold(x) for x in lst} or rl(w) in {rl(x) for x in lst}:
                        kws += lst
            if not (correspond(self.plies_chant, self.texte_chant_plie, kws)
                    or any(rl(w) in racines for w in mots_contenu(p, 4, stop))):
                manquantes.append(p)
        for p in manquantes:
            self.add(VERIFIER, "contenu.passion", f"Passion « {p} » non reconnue mot pour mot (peut être évoquée "
                     f"autrement : à relire).")
        q_manq = []
        for q in self.b.get("qualites") or []:
            q = texte_champ(q)
            kws = [fold(w) for w in mots_contenu(q, 3, stop)]
            for k, lst in self.L.qualite_mots.items():
                if cle(q).startswith(k) or any(cle(w).startswith(k) for w in mots(q)) \
                        or any(fold(w) in {fold(x) for x in lst} for w in mots(q)):
                    kws += lst
            if not correspond(self.plies_chant, self.texte_chant_plie, kws):
                q_manq.append(q)
        for q in q_manq:
            self.add(VERIFIER, "contenu.qualite", f"Qualité « {q} » non reconnue dans les paroles.")
        anec = texte_champ(self.b.get("anecdotes"))
        if anec.strip():
            contenu = [rl(w) for w in mots_contenu(anec, 5, stop) if cle(w) != cle(self.P)]
            if contenu and not any(r in racines for r in contenu):
                self.add(VERIFIER, "contenu.anecdote", f"Anecdote non reprise ? « {extrait(anec, 60)} »")
        if not manquantes and not q_manq and (self.b.get("passions") or self.b.get("qualites")):
            self.add(OK, "contenu", "Passions et qualités évoquées.")

    # ------------------------------------------------------------------ 13. longueur et structure
    def c_longueur(self):
        n = len(self.chant)
        for s in self.sections:
            if s.type not in LIGNES_SECTION or self.tel_quel:
                continue
            lo, hi = LIGNES_SECTION[s.type]
            if s.lignes and not lo <= len(s.lignes) <= hi:
                self.add(VERIFIER, "longueur.section", f"[{s.tag}] : {len(s.lignes)} vers (attendu {lo} à {hi}).",
                         [s.num])
        if self.langue == "fr":
            longues = [L.num for L in self.chant if syllabes_ligne(L.texte) > 20 or len(L.texte) > 110]
            courtes = [L.num for L in self.chant if syllabes_ligne(L.texte) < 3 and s_type(L) not in ("outro", "intro")]
            m_long, m_court = ("Vers très long (> 20 syllabes environ) : difficile à chanter (viser 8 à 13).",
                               "Vers très court (< 3 syllabes).")
        else:   # syllabes non comptées en anglais / espagnol : mots et signes seulement
            longues = [L.num for L in self.chant if len(WORD_RE.findall(L.texte)) > 16 or len(L.texte) > 110]
            courtes = [L.num for L in self.chant if len(WORD_RE.findall(L.texte)) < 2
                       and s_type(L) not in ("outro", "intro")]
            m_long, m_court = ("Vers très long (plus de 16 mots ou 110 signes) : difficile à chanter.",
                               "Vers très court (un seul mot).")
            self.non_controle("longueur.non_controle", "syllabes des vers (" + {
                "en": "viser 6 à 10 syllabes, rimes AABB ou ABCB", "es": "viser environ 8 syllabes, rime assonante "
                "acceptée"}.get(self.langue, "") + ")")
        if longues:
            self.add(VERIFIER, "longueur.vers", m_long, longues)
        if courtes and not self.tel_quel:
            self.add(VERIFIER, "longueur.vers", m_court, courtes)
        if not self.version_courte and not self.tel_quel:
            if n < 18:
                self.add(VERIFIER if self.mode_b else CORRIGER, "longueur.total", f"{n} vers chantés : trop court pour une chanson de 2 min à "
                         f"2 min 30 (viser environ 26 à 34 vers, SKILL §4). Version courte voulue ? relancer avec "
                         f"--version-courte.")
            elif n < 24:
                self.add(VERIFIER, "longueur.total", f"{n} vers chantés : un peu court (viser environ 26 à 34).")
            elif n > 44:
                self.add(VERIFIER, "longueur.total", f"{n} vers chantés : long (plus de 3 min ?).")
            else:
                self.add(OK, "longueur", f"{n} vers chantés : longueur normale pour 2 à 3 min.")
        elif self.version_courte:
            self.add(OK, "longueur", f"Version courte demandée : {n} vers.")
        # refrains identiques
        refrains = [s for s in self.sections if s.type in ("chorus", "finalchorus") and s.lignes]
        if len(refrains) > 1 and not self.mode_b:
            ref = [fold(L.texte) for L in refrains[0].lignes]
            diff = [s for s in refrains[1:] if [fold(L.texte) for L in s.lignes] != ref]
            if diff:
                self.add(VERIFIER, "structure.refrain", "Refrain différent d’un passage à l’autre (SKILL §4 : "
                         "refrain identique à chaque passage).", [s.num for s in diff])
        # Pack Premium : structure normale d’une chanson complète (décision du 02/10/2026 : le dessin animé 3D couvre
        # TOUTE la chanson) ; plus de règle « couplet 1 puis refrain tout de suite » ni de « no intro » imposé.

    # ------------------------------------------------------------------ 14. mode « J’écris mes paroles »
    def c_mode_b(self):
        if not self.mode_b:
            return
        pc = self.b.get("paroles_client") or {}
        if not isinstance(pc, dict):
            pc = {"couplet1": texte_champ(pc)}
        if not any(texte_champ(v).strip() for v in pc.values()):
            self.add(CORRIGER, "mode_b.vide", "Mode « J’écris mes paroles » mais aucune parole du client dans le brief.")
            return
        if not texte_champ(self.b.get("auteur_paroles")).strip():
            self.add(VERIFIER, "mode_b.auteur", "Case « Je suis l’auteur de ces paroles » absente de la commande : "
                     "le signaler au fondateur.")
        remplacements = {canon(k): v for k, v in self.remplacements_brief().items()}
        if self.S and self.S != self.P:
            remplacements.setdefault(self.S, self.P)
        client_mots = {cle(w) for w in mots(texte_champ(pc))}
        for L in self.chant:
            for w in WORD_RE.findall(L.texte):
                if "-" in w and cle(w) in client_mots and w not in remplacements:
                    remplacements[w] = dehyph(w)

        def remplacer(t):
            for a, b in sorted(remplacements.items(), key=lambda kv: -len(kv[0])):
                t = re.sub(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", b, t)
            return t

        def mots_paroles(lignes):
            out = []
            for L in lignes:
                out += [(w.lower(), L.num) for w in WORD_RE.findall(remplacer(L.texte))]
            return out

        def tokeniser(t):
            t = self.L.nombre_re.sub(lambda m: " " + (self.L.suggestion(m.group(0)) or m.group(0)) + " ", t)
            return [w.lower() for w in WORD_RE.findall(t)]

        def mots_client(texte):
            """Mots du client, comparés à ceux des paroles. « (bis) », « x2 »… → vers répété ; mêmes remplacements
            que les paroles (« A-dam » écrit par le client = « Adam ») ; mots entre parenthèses GARDÉS (on retire les
            signes, pas les mots) et repérés : [(début, fin, texte, indication de chant ?)]."""
            lignes_c = []
            for ligne in canon(texte).splitlines():
                m = REPET_FIN_RE.search(ligne)
                if not m:
                    lignes_c.append(ligne)
                    continue
                n = 3 if "ter" in m.group(1).lower() else int(m.group(2) or 2)
                base = ligne[:m.start()].rstrip()
                if not base.strip() and lignes_c:      # « (bis) » seul sur sa ligne : répète le vers précédent
                    lignes_c += [lignes_c[-1]] * (n - 1)
                else:
                    lignes_c += [base] * n
            t = remplacer("\n".join(lignes_c))
            words, groupes, pos = [], [], 0
            for m in re.finditer(r"\(([^()]*)\)", t):
                words += tokeniser(t[pos:m.start()])
                d = len(words)
                words += tokeniser(m.group(1))
                if len(words) > d:
                    ind = fold(m.group(1))
                    groupes.append((d, len(words), m.group(1).strip(),
                                    bool(INDICATION_RE.search(ind) or self.L.indications.search(ind))))
                pos = m.end()
            words += tokeniser(t[pos:])
            return words, groupes

        verses = [s for s in self.sections if s.type == "verse"]
        refrains = [s for s in self.sections if s.type in ("chorus", "finalchorus")]
        ponts = [s for s in self.sections if s.type == "bridge"]
        paires = []
        if texte_champ(pc.get("couplet1")).strip():
            paires.append(("Couplet 1", pc["couplet1"], verses[0] if verses else None))
        if texte_champ(pc.get("couplet2")).strip():
            paires.append(("Couplet 2", pc["couplet2"], verses[1] if len(verses) > 1 else None))
        if texte_champ(pc.get("refrain")).strip():
            for i, r in enumerate(refrains or [None]):
                paires.append((f"Refrain ({'1er' if i == 0 else f'{i + 1}e'} passage)" if refrains else "Refrain",
                               pc["refrain"], r))
        if texte_champ(pc.get("pont")).strip():
            paires.append(("Pont", pc["pont"], ponts[0] if ponts else None))
        utilisees = {id(s) for _, _, s in paires if s is not None}
        a_sim, b_sim = [], []
        nb_diff = 0
        for nom, txt, sec in paires:
            if sec is None:
                self.add(CORRIGER if self.tel_quel else VERIFIER, "mode_b.manque",
                         f"{nom} du client absent des paroles (aucune section correspondante).")
                continue
            pa = mots_paroles(sec.lignes)
            b_words = [w for w, _ in pa]
            a_words, groupes = mots_client(texte_champ(txt))
            sm = difflib.SequenceMatcher(None, a_words, b_words, autojunk=False)
            a_sim += a_words
            b_sim += b_words
            if not self.tel_quel:
                continue
            egaux = {i for op, i1, i2, _, _ in sm.get_opcodes() if op == "equal" for i in range(i1, i2)}
            retires = set()  # mots entre parenthèses entièrement absents des paroles
            for d, fin, gtxt, indication in groupes:
                idx = set(range(d, fin))
                if idx & egaux:
                    if indication and idx <= egaux:
                        self.add(VERIFIER, "mode_b.parentheses", f"{nom} : « {gtxt} » était entre parenthèses chez "
                                 f"le client et il est chanté : indication de chant plutôt que paroles ? (sinon "
                                 f"balise, ex. [Whispered]).", [sec.num])
                    continue
                retires |= idx
                if not indication and not self.questions_parentheses.get(gtxt):
                    self.questions_parentheses[gtxt] = True
                    self.add(VERIFIER, "mode_b.parentheses", f"{nom} : « {gtxt} » était entre parenthèses chez le "
                             f"client et n’est pas chanté : question posée au client.", [sec.num])
                    self.question("mode_b.parentheses", self.txt("mode_b.parentheses", g=gtxt), [sec.num])
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == "equal":
                    continue
                ia = [i for i in range(i1, i2) if i not in retires]
                if not ia and j1 == j2:
                    continue
                seg_a, seg_b = " ".join(a_words[i] for i in ia), " ".join(b_words[j1:j2])
                noms = [n for n, _, _, _ in self.marques_dans(seg_a)] if seg_a else []
                if noms:
                    if not all(any(self.citer(n) in i for i in self.informations) for n in noms):
                        self.info("mode_b.marque", self.txt("mode_b.marque", noms=", ".join(noms), seg_b=seg_b))
                    continue
                nums = [pa[j][1] for j in range(j1, j2)] or ([pa[j1 - 1][1]] if j1 > 0 and pa else [sec.num])
                nb_diff += 1
                if seg_a and seg_b:
                    msg = f"{nom} : « {seg_a} » devient « {seg_b} »"
                elif seg_a:
                    msg = f"{nom} : « {seg_a} » a disparu"
                else:
                    msg = f"{nom} : « {seg_b} » ajouté"
                self.add(CORRIGER, "mode_b.difference", msg + " (« Chanter tel quel » : garder le texte du client).",
                         nums)
        extra = [s for s in self.sections if s.lignes and id(s) not in utilisees]
        if self.tel_quel:
            for s in extra:
                self.add(CORRIGER, "mode_b.ajout", f"[{s.tag or 'sans balise'}] : {len(s.lignes)} vers qui ne viennent "
                         f"pas du client (« tel quel » : ne rien ajouter).", [L.num for L in s.lignes])
            if texte_champ(pc.get("refrain")).strip() and len(refrains) != 3:
                self.add(VERIFIER, "mode_b.refrains", f"{len(refrains)} passage(s) du refrain (SKILL §4 : [Chorus] "
                         f"répété 3 fois).")
            if not nb_diff and not extra:
                self.add(OK, "mode_b", "« Chanter tel quel » : texte du client gardé mot pour mot (balises, tirets "
                         "des prénoms, nombres en lettres et parenthèses mis à part ; ponctuation et majuscules "
                         "ignorées).")
        else:
            ratio = difflib.SequenceMatcher(None, a_sim, b_sim, autojunk=False).ratio() if a_sim else 0
            if ratio < 0.35:
                self.add(VERIFIER, "mode_b.adaptation", f"« Adapter pour la rime » : texte très éloigné de celui du "
                         f"client (ressemblance {round(ratio * 100)} %). Garder le sens et les phrases clés.")
            else:
                self.add(OK, "mode_b", f"« Adapter pour la rime » : ressemblance avec le texte du client "
                         f"{round(ratio * 100)} %.")
            self.info("mode_b.adaptation", self.txt("mode_b.adaptation"))

    # ------------------------------------------------------------------ 15. style Suno
    def c_style(self):
        st = self.style_brut
        if st is None:
            self.add(CORRIGER, "style.absent", "style.txt absent (SKILL §5).")
            return
        lignes = [x for x in canon(st).splitlines() if x.strip()]
        if not lignes:
            self.add(CORRIGER, "style.absent", "style.txt est vide.")
            return
        s = " ".join(x.strip() for x in lignes)
        f = fold(s)
        fautes = 0
        if len(lignes) > 1:
            fautes += 1
            self.add(CORRIGER, "style.lignes", f"style.txt : {len(lignes)} lignes, une seule attendue (SKILL §5).")
        if len(s) > 200:
            fautes += 1
            self.add(CORRIGER, "style.longueur", f"style.txt : {len(s)} signes (200 maximum, SKILL §5).")
        if self.langue != "fr":
            fautes += self._style_langue(f)
        elif "native french pronunciation" not in f:
            fautes += 1
            if "french pronunciation" in f:
                self.add(VERIFIER, "style.prononciation", "style.txt : « … French pronunciation » sans « native » "
                         "(TADASONG §8.1 accepte « clear », SKILL §5 demande « native ») : préférer « native French "
                         "pronunciation ».")
            else:
                self.add(CORRIGER, "style.prononciation", "style.txt : ajouter « native French pronunciation ».")
        for nom, _, _, _ in self.marques_dans(s, artistes_seulement_sans_maj=True):
            fautes += 1
            self.add(CORRIGER, "style.artiste", f"style.txt : « {nom} » (jamais de nom d’artiste ni de marque).")
        if re.search(r"\b(in the style of|style of|sounds like|inspired by|a la maniere de|facon)\b\s+\S", f) or \
                re.search(r"\blike\s+[A-Z]", canon(s)):
            fautes += 1
            self.add(VERIFIER, "style.artiste", "style.txt : « like … / in the style of … » : vérifier qu’aucun "
                     "artiste n’est cité.")
        voix = fold(texte_champ(self.b.get("voix")))
        femme = re.search(r"\b(female|girl|woman)\b", f)
        homme = re.search(r"\b(male|boy|man)\b", f)
        if voix.startswith("femin") and (homme or not femme):
            fautes += 1
            self.add(CORRIGER, "style.voix", "Voix « Féminine » demandée : le style doit dire « female vocal » "
                     "(et pas « male »).")
        if voix.startswith("mascul") and (femme or not homme):
            fautes += 1
            self.add(CORRIGER, "style.voix", "Voix « Masculine » demandée : le style doit dire « male vocal » "
                     "(et pas « female »).")
        if self.adulte and re.search(r"\b(children'?s?|kids?|nursery)\b", f):
            fautes += 1
            self.add(CORRIGER, "style.adulte", "Chanson pour un·e adulte : enlever « children’s » / « kids » du style.")
        sc = fold(texte_champ(self.b.get("style_client")))
        cle_st = next((k for k in STYLES if sc.startswith(k)), None)
        if cle_st and not any(k in f for k in STYLES[cle_st]):
            fautes += 1
            self.add(VERIFIER, "style.genre", f"Style « {texte_champ(self.b.get('style_client'))} » choisi : le style "
                     f"Suno ne contient pas {' / '.join(STYLES[cle_st])}.")
        ton = fold(texte_champ(self.b.get("ton")))
        cle_ton = next((k for k in TONS if ton.startswith(k)), None)
        if cle_ton and not any(re.search(rf"\b{k}", f) for k in TONS[cle_ton]):
            fautes += 1
            self.add(VERIFIER, "style.ton", f"Ton « {texte_champ(self.b.get('ton'))} » : le style ne contient pas "
                     f"{' / '.join(TONS[cle_ton])}.")
        if not fautes:
            pron = {"fr": "française", "en": "anglaise", "es": "espagnole"}[self.langue]
            self.add(OK, "style", f"style.txt conforme ({len(s)} signes, prononciation {pron}, voix et ton "
                     f"cohérents).")

    def _style_langue(self, f):
        """Anglais / espagnol : mentions exigées (pipeline/langues.py → PRONONCIATION_STYLE), et pas de « French »."""
        fautes = 0
        for x in langues.PRONONCIATION_STYLE[self.langue]:
            if fold(x) in f:
                continue
            fautes += 1
            sans_native = fold(x).replace("native ", "")
            if x.startswith("native") and sans_native in f:
                self.add(VERIFIER, "style.prononciation", f"style.txt : « {x.replace('native ', '…')} » sans « native » : "
                         f"préférer « {x} ».")
            else:
                self.add(CORRIGER, "style.prononciation", f"style.txt : ajouter « {x} » (chanson en {self.nom_langue}).")
        if re.search(r"\bfrench\b", f):
            fautes += 1
            self.add(CORRIGER, "style.langue", f"style.txt : « French » pour une chanson en {self.nom_langue} : Suno "
                     f"chanterait avec un accent français. Retirer « French » (et toute autre langue).")
        autres = [m for lg, m in langues.MOT_LANGUE_STYLE.items() if lg not in ("fr", self.langue)
                  and re.search(rf"\b{m}\b", f)]
        if autres:
            fautes += 1
            self.add(CORRIGER, "style.langue", f"style.txt : « {autres[0].capitalize()} » pour une chanson en "
                     f"{self.nom_langue} : à retirer.")
        return fautes

    # ------------------------------------------------------------------ 16. titre
    def c_titre(self):
        titre = canon(texte_champ(self.b.get("titre"))).strip()
        if not titre:
            if self.brief_existe:
                self.add(VERIFIER, "titre.absent", "brief.json : pas de « titre ».")
            return
        fautes = 0
        if len(titre) > 35:
            fautes += 1
            self.add(CORRIGER, "titre.longueur", f"Titre de {len(titre)} signes (35 maximum, SKILL §4).")
        S = self.S or ""
        if S and "-" in S and S != self.P and re.search(r"(?<![\w-])" + re.escape(S) + r"(?![\w-])", titre):
            fautes += 1
            self.add(CORRIGER, "titre.tiret", f"Titre : le prénom s’écrit « {self.P} » (sans tiret, réservé à Suno).")
        for w in WORD_RE.findall(titre):
            if w.casefold() != self.P.casefold() and w != S and (cle(w) == cle(self.P) or pfold(w) == pfold(self.P)) \
                    and "-" not in w:
                fautes += 1
                self.add(CORRIGER, "titre.prenom", f"Titre : « {w} » au lieu de « {self.P} ».")
        if not fautes:
            self.add(OK, "titre", f"Titre « {titre} » ({len(titre)} signes).")

    # ------------------------------------------------------------------ 17. fenêtre de relecture
    def c_fenetre(self):
        if self.questions and (self.express or self.tel_quel):
            pourquoi = "commande express" if self.express else "« Chanter tel quel »"
            self.add(VERIFIER, "fenetre", f"{pourquoi} : pas de fenêtre de relecture de 12 h. Les questions ci-dessous "
                     f"ne peuvent pas attendre : poser la question tout de suite ou trancher avec le fondateur.")

    # ------------------------------------------------------------------ tout
    def lancer(self):
        if not self.chant:
            self.add(CORRIGER, "paroles.vides", "paroles.txt ne contient aucun vers.")
        etapes = [self.c_unicode, self.c_balises, self.c_parentheses, self.c_nombres, self.c_entourage,
                  self.c_prenom, self.c_appellations, self.c_a_eviter, self.c_marques, self.c_accords,
                  self.c_age_occasion_message, self.c_contenu, self.c_longueur, self.c_mode_b, self.c_style,
                  self.c_titre, self.c_fenetre]
        for e in etapes:
            e()
        return self

    def resultat(self, source=""):
        n = Counter(c["niveau"] for c in self.constats)
        code = 1 if n[CORRIGER] else 0
        res = OrderedDict([
            ("version", VERSION),
            ("dossier", source),
            ("commande", texte_champ(self.b.get("commande"))),
            ("statut", "A_CORRIGER" if code else "PRET"),
            ("code_sortie", code),
            ("resume", OrderedDict([("a_corriger", n[CORRIGER]), ("a_verifier", n[VERIFIER]),
                                    ("questions", n[QUESTION]), ("a_dire_au_client", n[INFO]), ("ok", n[OK]),
                                    ("ignores", n[IGNORE])])),
            ("prenom", OrderedDict([("saisi", self.P), ("chante", self.S), ("occurrences", self.n_prenom)])),
            ("fenetre_relecture", not (self.express or self.tel_quel)),
            ("email_e2", OrderedDict([("ligne_prononciation", self.ligne_prononciation),
                                      ("questions", self.questions), ("informations", self.informations)])),
            ("constats", self.constats),
        ])
        if (self.langue, self.lc) != ("fr", "fr"):   # commande 100 % française : JSON inchangé
            res["langue"], res["langue_client"] = self.langue, self.lc
        return res


def s_type(L):
    return L.section.type if L.section else "aucune"


# ==========================================================================
# 7. Rapport lisible
# ==========================================================================
def rapport(res, ctrl):
    out = []
    b = ctrl.b
    pack = {"chanson": "Chanson", "clip": "Clip illustré", "premium": "Premium 3D"}.get(ctrl.pack, "pack ?")
    mode = "J’écris mes paroles" + (" · tel quel" if ctrl.tel_quel else " · adapter pour la rime" if ctrl.rime else "") \
        if ctrl.mode_b else "On écrit pour vous"
    cmd = texte_champ(b.get("commande")) or "commande ?"
    langue = ""
    if (ctrl.langue, ctrl.lc) != ("fr", "fr"):
        langue = f" · paroles en {ctrl.nom_langue}"
        if ctrl.lc != ctrl.langue:
            langue += f", acheteur en {langues.NOMS_LANGUES[ctrl.lc]}"
        if ctrl.langue != "fr":
            langue += " (contrôle allégé)"
    out.append(f"Contrôle des paroles · {cmd} · {ctrl.P or '?'} (chanté « {ctrl.S or '?'} ») · {pack} · {mode}"
               + (" · express" if ctrl.express else "") + langue)
    r = res["resume"]
    etat = "À CORRIGER" if res["code_sortie"] else "PRÊT pour l’email E2"
    out.append(f"Résultat : {etat} — {r['a_corriger']} à corriger · {r['a_verifier']} à vérifier · "
               f"{r['questions']} question(s) · {r['ok']} OK" + (f" · {r['ignores']} ignoré(s)" if r["ignores"] else ""))

    def bloc(titre, niveau, marque):
        cs = [c for c in res["constats"] if c["niveau"] == niveau]
        if not cs:
            return
        out.append("")
        out.append(titre)
        for c in cs:
            l = f" ({lignes_txt(c['lignes'])})" if c.get("lignes") else ""
            out.append(f"  {marque} {c['message']}{l}")

    bloc("À CORRIGER", CORRIGER, "[X]")
    bloc("À VÉRIFIER (pour toi, pas pour le client)", VERIFIER, "[!]")
    e2 = res["email_e2"]
    out.append("")
    out.append("QUESTIONS À POSER AU CLIENT (en tête de l’email E2)")
    if e2["ligne_prononciation"]:
        out.append(f"  [?] {e2['ligne_prononciation']}")
    for q in e2["questions"]:
        out.append(f"  [?] {q}")
    if e2["informations"]:
        out.append("")
        out.append("À DIRE AU CLIENT (dans l’email E2)")
        for i in e2["informations"]:
            out.append(f"  [i] {i}")
    if not res["fenetre_relecture"]:
        out.append("  (pas de fenêtre de relecture : express ou « tel quel »)")
    bloc("IGNORÉ (exception notée dans brief.json → controle_ignorer)", IGNORE, "[-]")
    bloc("OK", OK, "[ok]")
    return "\n".join(out)


# ==========================================================================
# 8. Programme
# ==========================================================================
def main(argv=None):
    ap = argparse.ArgumentParser(description="Contrôle des paroles d’une commande Tadasong (avant E2 et Suno)")
    ap.add_argument("dossier", nargs="?", help="dossier de la commande (brief.json, paroles.txt, style.txt)")
    ap.add_argument("--brief", help="brief.json (défaut : <dossier>/brief.json)")
    ap.add_argument("--paroles", help="paroles.txt (défaut : <dossier>/paroles.txt)")
    ap.add_argument("--style", help="style.txt (défaut : <dossier>/style.txt)")
    ap.add_argument("--proprietes", help="propriétés brutes du questionnaire, JSON (défaut : <dossier>/proprietes.json)")
    ap.add_argument("--commande-id", help="_commande_id de la chanson si la commande en contient plusieurs")
    ap.add_argument("--version-courte", action="store_true", help="paroles courtes voulues (pas de contrôle de durée)")
    ap.add_argument("--marques-extra", help="fichier texte : une marque ou un personnage de plus par ligne")
    ap.add_argument("--langue", choices=langues.LANGUES,
                    help="langue des paroles (défaut : brief.json → langue_chant, puis langue, puis fr)")
    ap.add_argument("--langue-client", choices=langues.LANGUES,
                    help="langue de l’acheteur pour email_e2 (défaut : brief.json → langue, puis langue des paroles)")
    ap.add_argument("--json", action="store_true", help="JSON seul sur la sortie standard (aucun fichier écrit)")
    ap.add_argument("--sortie-json", help="où écrire le JSON (défaut : <dossier>/controle_paroles.json)")
    ap.add_argument("--pas-de-fichier", action="store_true", help="n’écrit pas le JSON à côté des paroles")
    a = ap.parse_args(argv)

    dossier = Path(a.dossier) if a.dossier else None
    try:
        def chemin(opt, nom):
            if opt:
                return Path(opt)
            return dossier / nom if dossier else None

        p_brief, p_paroles = chemin(a.brief, "brief.json"), chemin(a.paroles, "paroles.txt")
        p_style, p_props = chemin(a.style, "style.txt"), chemin(a.proprietes, "proprietes.json")
        if dossier and not dossier.is_dir():
            raise EntreeInvalide(f"dossier introuvable : {dossier}")
        if not p_paroles or not p_paroles.exists():
            raise EntreeInvalide(f"paroles introuvables : {p_paroles or '(donner un dossier ou --paroles)'}")
        brief = lire_json(p_brief) if p_brief and p_brief.exists() else None
        if a.brief and brief is None:
            raise EntreeInvalide(f"brief introuvable : {a.brief}")
        if brief is not None and not isinstance(brief, dict):
            raise EntreeInvalide("brief.json doit contenir un objet JSON")
        props, avert = None, []
        commande_id = a.commande_id or (texte_champ(brief.get("commande_id_quiz")).strip() if brief else "") or None
        if p_props and p_props.exists():
            props = proprietes_en_dict(lire_json(p_props), commande_id)
        elif a.proprietes:
            raise EntreeInvalide(f"propriétés introuvables : {a.proprietes}")
        elif brief and brief.get("proprietes_brutes"):
            try:
                props = proprietes_en_dict(brief["proprietes_brutes"], commande_id)
            except EntreeInvalide as e:
                avert.append(("entrees.proprietes", f"brief.json → proprietes_brutes illisible ({e}) : les réponses "
                              f"de la commande n’ont pas pu être comparées au brief. Recopier les propriétés telles "
                              f"que reçues (liste [{{\"key\", \"value\"}}])."))
        if brief is None and not props:
            raise EntreeInvalide("ni brief.json ni proprietes.json : rien à comparer")
        paroles = lire_texte(p_paroles)
        style = lire_texte(p_style) if p_style and p_style.exists() else None
        extra = lire_texte(a.marques_extra).splitlines() if a.marques_extra else []
    except EntreeInvalide as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2

    ctrl = Controle(brief, props, paroles, style, a.version_courte, extra, avert, a.langue, a.langue_client).lancer()
    source = dossier.name if dossier else p_paroles.parent.name
    res = ctrl.resultat(source)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return res["code_sortie"]
    print(rapport(res, ctrl))
    sortie = Path(a.sortie_json) if a.sortie_json else (dossier / "controle_paroles.json" if dossier else None)
    if sortie and not a.pas_de_fichier:
        sortie.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nJSON -> {sortie}")
    return res["code_sortie"]


if __name__ == "__main__":
    sys.exit(main())
