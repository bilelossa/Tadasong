#!/usr/bin/env python3
"""Fichiers de langue du thème Tadasong : assembler puis vérifier.

Utilisation (depuis la racine du dépôt) :
  python3 outils/i18n_theme.py              assemble theme/locales/{fr.default,en,es}.json puis vérifie
  python3 outils/i18n_theme.py --verifier   vérifie seulement (n'écrit rien ; échoue si les fichiers
                                            de langue ne sont plus à jour par rapport aux fragments)
  python3 outils/i18n_theme.py --details    affiche aussi les clés jamais utilisées
  python3 outils/i18n_theme.py --fr-modifie un texte français a été changé exprès dans un fragment :
                                            l'écart avec le dernier commit devient un avertissement

Sources : theme-i18n/<zone>.<fr|en|es>.json (une zone = un morceau du thème, même arborescence de clés
dans les 3 langues). Les fichiers theme/locales/*.json sont GÉNÉRÉS : on modifie les fragments, puis on
relance ce script. Le français (fr.default.json) est la langue principale de la boutique.

Ordre des clés : celui du fr.default.json actuel, puis les clés nouvelles dans l'ordre des fragments
(diff git lisible). Le script n'écrit rien s'il trouve une erreur d'assemblage.

Vérifications (code de sortie 1 en cas d'erreur) :
  - JSON valides (en-tête /* */ toléré), sans clé en double, valeurs texte uniquement ;
  - mêmes clés dans les 3 langues (fragments et fichiers assemblés), aucune collision entre zones ;
  - non-régression : les clés françaises du dernier commit (git HEAD) existent avec la même valeur ;
  - mêmes variables {{ x }} et {x} dans les 3 langues ;
  - toutes les clés passées au filtre « t » dans theme/**/*.liquid existent (clés écrites en toutes
    lettres ou construites avec assign / append / split / for, et clés passées aux snippets), ainsi
    que les formats de date (date: format: 'x' → date_formats.x) ;
  - dictionnaires JS : chaque texte demandé par main.js, gift.js, paroles.js et quiz.js existe dans le
    dictionnaire rempli par le Liquid (sinon le français de secours s'afficherait en anglais / espagnol) ;
  - taille des fichiers de langue (limite Shopify : 1,5 Mo).
Bibliothèque standard seulement (Python 3.9+).
"""
import argparse
import html
import json
import re
import subprocess
import sys
from collections import OrderedDict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
THEME = RACINE / "theme"
FRAGMENTS = RACINE / "theme-i18n"
LOCALES = THEME / "locales"
LANGUES = ("fr", "en", "es")
FICHIER = {"fr": "fr.default.json", "en": "en.json", "es": "es.json"}
LIMITE_OCTETS = 1_500_000          # taille maximale d'un fichier de langue Shopify
PLURIELS = {"zero", "one", "two", "few", "many", "other"}
ESPACES_SYSTEME = ("shopify.", "customer_accounts.")   # textes fournis par Shopify, hors du thème


class Rapport:
    """Erreurs (bloquantes), avertissements et informations, affichés à la fin."""

    def __init__(self):
        self.erreurs, self.avertissements, self.infos = [], [], []

    def erreur(self, msg):
        self.erreurs.append(msg)

    def avert(self, msg):
        self.avertissements.append(msg)

    def info(self, msg):
        self.infos.append(msg)

    def afficher(self, limite=40):
        for titre, liste in (("Informations", self.infos), ("Avertissements", self.avertissements),
                             ("ERREURS", self.erreurs)):
            if not liste:
                continue
            print(f"\n{titre} ({len(liste)}) :")
            for m in liste[:limite]:
                print(f"  - {m}")
            if len(liste) > limite:
                print(f"  … et {len(liste) - limite} de plus")


# ---------------------------------------------------------------- JSON

def _sans_doublons(paires):
    d = OrderedDict()
    for k, v in paires:
        if k in d:
            raise ValueError(f"clé en double « {k} »")
        d[k] = v
    return d


def lire_json(chemin):
    """Lit un fichier JSON du thème (en-tête /* … */ toléré) ; refuse les clés en double."""
    texte = Path(chemin).read_text(encoding="utf-8")
    texte = re.sub(r"\A\s*/\*.*?\*/", "", texte, count=1, flags=re.S)
    return json.loads(texte, object_pairs_hook=_sans_doublons)


def texte_json(donnees):
    return json.dumps(donnees, ensure_ascii=False, indent=2) + "\n"


def aplatir(d, prefixe="", rapport=None, source=""):
    """{"a": {"b": "x"}} → {"a.b": "x"} en gardant l'ordre."""
    plat = OrderedDict()
    for k, v in d.items():
        cle = f"{prefixe}.{k}" if prefixe else k
        if isinstance(v, dict):
            if not v and rapport:
                rapport.erreur(f"{source} : « {cle} » est un objet vide")
            plat.update(aplatir(v, cle, rapport, source))
        elif isinstance(v, str):
            plat[cle] = v
        elif rapport:
            rapport.erreur(f"{source} : « {cle} » n'est pas un texte ({type(v).__name__})")
    return plat


def deplier(plat):
    """{"a.b": "x"} → {"a": {"b": "x"}} ; l'ordre des sous-clés suit l'ordre de « plat »."""
    arbre = OrderedDict()
    for cle, v in plat.items():
        noeud = arbre
        parties = cle.split(".")
        for p in parties[:-1]:
            noeud = noeud.setdefault(p, OrderedDict())
        noeud[parties[-1]] = v
    return arbre


def conflits_feuille_branche(cles):
    """Clés à la fois texte et dossier (ex. « a.b » et « a.b.c ») : impossibles en JSON."""
    ensemble = set(cles)
    out = []
    for c in ensemble:
        parties = c.split(".")
        for i in range(1, len(parties)):
            if ".".join(parties[:i]) in ensemble:
                out.append((".".join(parties[:i]), c))
    return sorted(out)


# ---------------------------------------------------------------- fragments et assemblage

def charger_fragments(rapport):
    """{zone: {langue: {clé plate: texte}}} ; contrôle les 3 langues et la parité de chaque zone."""
    zones = OrderedDict()
    fichiers = sorted(FRAGMENTS.glob("*.json"))
    if not fichiers:
        rapport.erreur(f"aucun fragment dans {FRAGMENTS}")
    for f in fichiers:
        m = re.fullmatch(r"([a-z0-9_-]+)\.(fr|en|es)\.json", f.name)
        if not m:
            rapport.erreur(f"theme-i18n/{f.name} : nom attendu <zone>.<fr|en|es>.json")
            continue
        zone, langue = m.groups()
        try:
            donnees = lire_json(f)
        except (ValueError, OSError) as e:
            rapport.erreur(f"theme-i18n/{f.name} : JSON invalide ({e})")
            continue
        zones.setdefault(zone, {})[langue] = aplatir(donnees, rapport=rapport, source=f"theme-i18n/{f.name}")
    for zone, par_langue in zones.items():
        manquantes = [l for l in LANGUES if l not in par_langue]
        if manquantes:
            rapport.erreur(f"zone « {zone} » : fragment(s) absent(s) : {', '.join(manquantes)}")
            continue
        ref = set(par_langue["fr"])
        for l in ("en", "es"):
            autre = set(par_langue[l])
            for c in sorted(ref - autre):
                rapport.erreur(f"zone « {zone} » : « {c} » existe en fr mais pas en {l}")
            for c in sorted(autre - ref):
                rapport.erreur(f"zone « {zone} » : « {c} » existe en {l} mais pas en fr")
    return zones


def assembler(zones, fr_actuel, rapport):
    """Fusionne les zones : {langue: {clé plate: texte}} dans l'ordre (fr actuel, puis fragments)."""
    proprietaire = OrderedDict()
    for zone, par_langue in zones.items():
        for c in par_langue.get("fr", {}):
            proprietaire.setdefault(c, []).append(zone)
    for c, zs in proprietaire.items():
        if len(zs) < 2:
            continue
        valeurs = {(z, l): zones[z][l].get(c) for z in zs for l in LANGUES if l in zones[z]}
        identiques = all(valeurs[(zs[0], l)] == valeurs[(z, l)]
                         for z in zs for l in LANGUES if (z, l) in valeurs and (zs[0], l) in valeurs)
        msg = f"collision : « {c} » est défini dans plusieurs zones ({', '.join(zs)})"
        if identiques:
            rapport.avert(msg + " avec les mêmes textes")
        else:
            rapport.erreur(msg + " avec des textes différents")
    for a, b in conflits_feuille_branche(proprietaire):
        rapport.erreur(f"« {a} » est un texte et aussi un dossier (« {b} »)")
    for c in fr_actuel:
        if c not in proprietaire:
            rapport.erreur(f"« {c} » est dans theme/locales/fr.default.json mais dans aucun fragment "
                           "(ajoute-la dans un fragment, sinon elle serait supprimée)")
    ordre = [c for c in fr_actuel if c in proprietaire] + [c for c in proprietaire if c not in fr_actuel]
    resultat = {}
    for l in LANGUES:
        resultat[l] = OrderedDict()
        for c in ordre:
            z = proprietaire[c][0]
            if c in zones[z].get(l, {}):
                resultat[l][c] = zones[z][l][c]
    return resultat


def lire_locale(langue, rapport, obligatoire=True):
    chemin = LOCALES / FICHIER[langue]
    if not chemin.exists():
        if obligatoire:
            rapport.erreur(f"theme/locales/{FICHIER[langue]} est absent")
        return None
    try:
        return aplatir(lire_json(chemin), rapport=rapport, source=f"theme/locales/{FICHIER[langue]}")
    except (ValueError, OSError) as e:
        rapport.erreur(f"theme/locales/{FICHIER[langue]} : JSON invalide ({e})")
        return None


def ecrire_locales(resultat):
    """Écrit les 3 fichiers (seulement ceux qui changent) ; renvoie la liste des fichiers écrits."""
    ecrits = []
    for l in LANGUES:
        chemin = LOCALES / FICHIER[l]
        contenu = texte_json(deplier(resultat[l]))
        if not chemin.exists() or chemin.read_text(encoding="utf-8") != contenu:
            chemin.write_text(contenu, encoding="utf-8")
            ecrits.append(f"theme/locales/{FICHIER[l]}")
    return ecrits


def fr_du_dernier_commit():
    """Clés françaises de git HEAD (référence de non-régression), ou None si git est indisponible."""
    try:
        r = subprocess.run(["git", "show", "HEAD:theme/locales/fr.default.json"], cwd=RACINE,
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    try:
        texte = re.sub(r"\A\s*/\*.*?\*/", "", r.stdout, count=1, flags=re.S)
        return aplatir(json.loads(texte, object_pairs_hook=OrderedDict))
    except ValueError:
        return None


# ---------------------------------------------------------------- contrôles des fichiers de langue

VAR_LIQUID = re.compile(r"\{\{\s*([\w.]+)\s*\}\}")
VAR_JS = re.compile(r"(?<!\{)\{(\w+)\}(?!\})")
BALISE = re.compile(r"<\s*/?\s*[a-zA-Z][^>]*>")


def verifier_locales(locales, rapport, fragments=None, reference=None, fr_modifie=False):
    """locales : {langue: {clé plate: texte}} lus sur le disque."""
    fr = locales["fr"]
    for l in ("en", "es"):
        autre = locales[l]
        for c in [c for c in fr if c not in autre]:
            rapport.erreur(f"{FICHIER[l]} : clé absente « {c} » (présente dans fr.default.json)")
        for c in [c for c in autre if c not in fr]:
            rapport.erreur(f"{FICHIER[l]} : clé en trop « {c} » (absente de fr.default.json)")
    for l in LANGUES:
        for c, v in locales[l].items():
            if not v.strip():
                rapport.avert(f"{FICHIER[l]} : « {c} » est vide (Shopify afficherait « translation missing »)")
            if not c.endswith("_html") and BALISE.search(v):
                rapport.avert(f"{FICHIER[l]} : « {c} » contient du HTML mais son nom ne finit pas par _html "
                              "(le HTML serait affiché tel quel)")
    for c, v in fr.items():
        for l in ("en", "es"):
            w = locales[l].get(c)
            if w is None:
                continue
            for nom, motif in (("{{ … }}", VAR_LIQUID), ("{…}", VAR_JS)):
                a, b = sorted(set(motif.findall(v))), sorted(set(motif.findall(w)))
                if a != b:
                    rapport.erreur(f"« {c} » : variables {nom} différentes entre fr {a} et {l} {b}")
    # pluriels : un dossier qui contient one / other doit avoir au moins one et other dans chaque langue
    for l in LANGUES:
        dossiers = {}
        for c in locales[l]:
            if "." in c and c.rsplit(".", 1)[1] in PLURIELS:
                dossiers.setdefault(c.rsplit(".", 1)[0], set()).add(c.rsplit(".", 1)[1])
        for d, formes in dossiers.items():
            if not {"one", "other"} <= formes:
                rapport.avert(f"{FICHIER[l]} : pluriel « {d} » incomplet ({', '.join(sorted(formes))})")
    for l in LANGUES:
        taille = (LOCALES / FICHIER[l]).stat().st_size
        if taille > LIMITE_OCTETS:
            rapport.erreur(f"{FICHIER[l]} : {taille} octets, au-delà de la limite Shopify (1,5 Mo)")
    if fragments is not None:
        for l in LANGUES:
            if list(locales[l].items()) != list(fragments[l].items()):
                rapport.erreur(f"{FICHIER[l]} n'est pas à jour par rapport à theme-i18n/ : "
                               "lance « python3 outils/i18n_theme.py »")
    if reference is None:
        rapport.avert("non-régression non vérifiée : git HEAD:theme/locales/fr.default.json illisible")
    else:
        changees = 0
        signaler = rapport.avert if fr_modifie else rapport.erreur
        for c, v in reference.items():
            if c not in fr:
                signaler(f"non-régression : « {c} » (dernier commit) a disparu de fr.default.json")
                changees += 1
            elif fr[c] != v:
                signaler(f"non-régression : « {c} » a changé en français : {v!r} → {fr[c]!r}")
                changees += 1
        if not changees:
            rapport.info(f"non-régression : les {len(reference)} clés françaises du dernier commit "
                         "sont présentes avec la même valeur")


# ---------------------------------------------------------------- clés utilisées dans le Liquid
# Petit évaluateur statique : il exécute « à blanc » assign / capture / for / if / case / render et les
# filtres de texte (split, append, replace…) pour retrouver les clés construites, par exemple
# 'quiz.passions.' | append: code | replace: '-', '_' | t dans une boucle sur une liste écrite en dur.
# Une valeur est None (inconnue), ("s", frozenset de textes possibles) ou ("l", tuple : liste).

JETON = re.compile(r"\{\{-?(.*?)-?\}\}|\{%-?(.*?)-?%\}", re.S)
BLOCS_IGNORES = ("comment", "raw", "schema", "javascript", "stylesheet", "doc")
FILTRE_T = re.compile(r"\|\s*t\b(?![\w-])")


def decouper(texte, sep):
    """Découpe sur « sep » hors des guillemets."""
    morceaux, cour, guill = [], [], None
    for ch in texte:
        if guill:
            cour.append(ch)
            if ch == guill:
                guill = None
        elif ch in "'\"":
            guill = ch
            cour.append(ch)
        elif ch == sep:
            morceaux.append("".join(cour))
            cour = []
        else:
            cour.append(ch)
    morceaux.append("".join(cour))
    return morceaux


def union(a, b):
    if a is None or b is None or a[0] != "s" or b[0] != "s":
        return None
    return ("s", a[1] | b[1])


def _par_texte(val, fonction):
    if val is None or val[0] != "s":
        return None
    return ("s", frozenset(fonction(s) for s in val[1]))


def appliquer(nom, args, val):
    """Applique un filtre Liquid connu ; tout autre filtre rend la valeur inconnue."""
    if val is None:
        return None
    if val[0] == "l":
        if nom == "join":
            sep = args[0] if args else None
            return None if sep is None or len(sep[1]) != 1 else ("s", frozenset([next(iter(sep[1])).join(val[1])]))
        if nom in ("first", "last") and val[1]:
            return ("s", frozenset([val[1][0] if nom == "first" else val[1][-1]]))
        if nom in ("uniq", "compact", "sort", "reverse"):
            return val
        return None

    def un(i):
        a = args[i] if len(args) > i else None
        return next(iter(a[1])) if a and a[0] == "s" and len(a[1]) == 1 else None

    if nom in ("append", "prepend"):
        a = args[0] if args else None
        if a is None or a[0] != "s":
            return None
        return ("s", frozenset((s + x) if nom == "append" else (x + s) for s in val[1] for x in a[1]))
    simples = {
        "strip_newlines": lambda s: s.replace("\r", "").replace("\n", ""),
        "strip": str.strip, "lstrip": str.lstrip, "rstrip": str.rstrip,
        "downcase": str.lower, "upcase": str.upper,
    }
    if nom in simples:
        return _par_texte(val, simples[nom])
    if nom in ("replace", "replace_first", "remove", "remove_first"):
        a = un(0)
        b = "" if nom.startswith("remove") else un(1)
        if a is None or b is None:
            return None
        n = 1 if nom.endswith("_first") else -1
        return _par_texte(val, lambda s: s.replace(a, b, n))
    if nom == "split":
        sep = un(0)
        if sep is None or len(val[1]) != 1:
            return None
        items = next(iter(val[1])).split(sep) if sep else list(next(iter(val[1])))
        while items and items[-1] == "":
            items.pop()            # comme Liquid : pas d'élément vide final
        return ("l", tuple(items))
    if nom == "default":
        return union(val, args[0]) if args else val
    return None


OUVRANTS = {"for": "endfor", "tablerow": "endtablerow", "if": "endif", "unless": "endunless",
            "case": "endcase", "capture": "endcapture", "form": "endform", "paginate": "endpaginate",
            "style": "endstyle"}
INTERMEDIAIRES = ("else", "elsif", "when")


def _mot(corps):
    m = re.match(r"\w+", corps)
    return m.group(0) if m else ""


def lire_instructions(texte):
    """Liste plate (genre, corps, ligne) ; genre : texte, sortie ou balise. Commentaires et schéma retirés."""
    out, pos, sauter = [], 0, None
    for m in JETON.finditer(texte):
        ligne = texte.count("\n", 0, m.start()) + 1
        if not sauter and m.start() > pos:
            out.append(("texte", texte[pos:m.start()], ligne))
        pos = m.end()
        if m.group(1) is not None:
            if not sauter:
                out.append(("sortie", m.group(1), ligne))
            continue
        corps = m.group(2).strip()
        mot = _mot(corps)
        if sauter:
            if mot == "end" + sauter:
                sauter = None
            continue
        if corps.startswith("#"):
            continue
        if mot in BLOCS_IGNORES:
            sauter = mot
        elif mot == "liquid":
            sous = None
            for i, l in enumerate(corps[len("liquid"):].split("\n")):
                l = l.strip()
                mo = _mot(l)
                if not l or l.startswith("#"):
                    continue
                if sous:
                    sous = None if mo == "end" + sous else sous
                    continue
                if mo in BLOCS_IGNORES:
                    sous = mo
                elif mo == "echo":
                    out.append(("sortie", l[4:], ligne + i))
                else:
                    out.append(("balise", l, ligne + i))
        else:
            out.append(("balise", corps, ligne))
    if not sauter and pos < len(texte):
        out.append(("texte", texte[pos:], texte.count("\n", 0, pos) + 1))
    return out


def arbre(instructions):
    """Regroupe les blocs (for, if, unless, case, capture…) : [genre, corps, ligne] ou
    ["bloc", mot, ligne, [(mot de branche, en-tête, [enfants]), …]]."""
    racine = []
    pile = [(None, racine)]
    for genre, corps, ligne in instructions:
        mot = _mot(corps) if genre == "balise" else ""
        if genre == "balise" and mot in OUVRANTS:
            noeud = ["bloc", mot, ligne, [(mot, corps[len(mot):].strip(), [])]]
            pile[-1][1].append(noeud)
            pile.append((noeud, noeud[3][0][2]))
        elif genre == "balise" and mot in INTERMEDIAIRES and pile[-1][0] is not None:
            noeud = pile[-1][0]
            noeud[3].append((mot, corps[len(mot):].strip(), []))
            pile[-1] = (noeud, noeud[3][-1][2])
        elif genre == "balise" and mot.startswith("end") and len(pile) > 1 and OUVRANTS.get(pile[-1][0][1]) == mot:
            pile.pop()
        else:
            pile[-1][1].append([genre, corps, ligne])
    return racine


def fusion(envs):
    """Variables après plusieurs chemins possibles : même valeur, ou union des valeurs."""
    if len(envs) == 1:
        return envs[0]
    out = {}
    for k in set().union(*envs):
        vals = [e[k] for e in envs if k in e]
        v = vals[0]
        for w in vals[1:]:
            if w != v:
                v = union(v, w)
        out[k] = v
    return out


class AnalyseLiquid:
    """Exécute « à blanc » chaque fichier Liquid et relève chaque clé passée au filtre « t ».
    Les boucles sur des listes connues sont déroulées une valeur à la fois ; une condition qu'on ne peut
    pas trancher fait suivre les deux chemins."""

    def __init__(self, rapport):
        self.rapport = rapport
        self.usages = set()            # (fichier, ligne, clé, avec_count)
        self.params_snippets = {}      # snippet → paramètres passés à « t » (ex. quiz-setting → {key})
        self.inconnues = set()         # (fichier, ligne, expression) : clés impossibles à calculer

    # -- valeurs
    def terme(self, t):
        t = t.strip()
        if len(t) >= 2 and t[0] == t[-1] and t[0] in "'\"":
            return ("s", frozenset([t[1:-1]]))
        if t in self.env:
            return self.env[t]
        if re.fullmatch(r"-?\d+", t):
            return ("s", frozenset([t]))
        m = re.fullmatch(r"([\w.]+)\[(.+)\]", t)
        if m and m.group(1) in self.env:
            base, idx = self.env[m.group(1)], self.terme(m.group(2))
            if base and base[0] == "l":
                if idx and idx[0] == "s" and all(re.fullmatch(r"\d+", i) for i in idx[1]):
                    return ("s", frozenset(base[1][int(i)] for i in idx[1] if int(i) < len(base[1])))
                return ("s", frozenset(base[1]))       # indice inconnu : n'importe quel élément
        return None

    def evaluer(self, expr, ligne):
        morceaux = decouper(expr, "|")
        base = morceaux[0].strip()
        val = self.terme(base)
        for f in morceaux[1:]:
            nom, _, reste = f.strip().partition(":")
            nom = nom.strip()
            if nom == "t":
                self.cle_t(val, ligne, expr, base, avec_count="count:" in reste.replace(" ", ""))
                val = None
                continue
            if nom == "date":                 # date: format: 'x' → clé date_formats.x
                fm = re.search(r"format:\s*(['\"])([\w-]+)\1", reste)
                if fm:
                    self.usages.add((self.fichier, ligne, "date_formats." + fm.group(2), False))
            args = []
            for a in decouper(reste, ",") if reste.strip() else []:
                if re.match(r"\s*\w+\s*:", a) and not re.match(r"\s*['\"]", a):
                    continue          # argument nommé : sans effet sur les filtres suivis
                args.append(self.terme(a))
            val = appliquer(nom, args, val)
        return val

    def cle_t(self, val, ligne, expr, base, avec_count=False):
        if val is not None and val[0] == "s":
            for k in val[1]:
                self.usages.add((self.fichier, ligne, k, avec_count))
            return
        if re.fullmatch(r"\w+", base) and base not in self.env and self.snippet:
            self.params_snippets.setdefault(self.snippet, set()).add(base)
            return
        self.inconnues.add((self.fichier, ligne, expr.strip()))

    def condition(self, texte):
        """True, False, ou None si on ne peut pas trancher."""
        for sep, tous in ((r"\s+or\s+", False), (r"\s+and\s+", True)):
            parts = re.split(sep, texte.strip())
            if len(parts) > 1:
                rs = [self.condition(p) for p in parts]
                if tous:
                    return False if False in rs else (None if None in rs else True)
                return True if True in rs else (None if None in rs else False)
        m = re.fullmatch(r"(.+?)\s*(==|!=|<>|contains)\s*(.+)", texte.strip(), re.S)
        if m:
            a, b = self.terme(m.group(1)), self.terme(m.group(3))
            if not (a and b and a[0] == b[0] == "s"):
                return None
            rs = {(y in x) if m.group(2) == "contains" else ((x == y) == (m.group(2) == "=="))
                  for x in a[1] for y in b[1]}
            return rs.pop() if len(rs) == 1 else None
        return {"true": True, "false": False}.get(texte.strip())

    # -- exécution
    def executer(self, noeuds):
        for n in noeuds:
            if n[0] == "texte":
                if self.captures:
                    self.captures[-1][0].append(n[1])
            elif n[0] == "sortie":
                if self.captures:
                    self.captures[-1][1] = True
                self.evaluer(n[1], n[2])
            elif n[0] == "balise":
                self.instruction(n[1], n[2])
            else:
                self.bloc(n)

    def chemins(self, branches, decider):
        """Suit chaque branche possible ; decider(mot, en-tête) → True / False / None."""
        depart, envs = self.env, []
        for mot, entete, corps in branches:
            r = decider(mot, entete)
            if r is False:
                continue
            if r is None and self.captures:
                self.captures[-1][1] = True
            self.env = dict(depart)
            self.executer(corps)
            envs.append(self.env)
            if r is True:
                break
        else:
            envs.append(dict(depart))       # aucune branche certaine : le chemin « rien » reste possible
        self.env = fusion(envs)

    def bloc(self, n):
        _, mot, ligne, branches = n
        entete = branches[0][1]
        if mot in ("if", "unless"):
            def decider(m, e):
                if m == "else":
                    return True
                r = self.condition(e)
                return (not r if r is not None else None) if m == "unless" else r
            self.chemins(branches, decider)
        elif mot == "case":
            sujet = self.terme(entete)

            def decider(m, e):
                if m == "case":
                    return False            # texte avant le premier « when » : jamais affiché
                if m == "else":
                    return True
                rs = set()
                for v in re.split(r"\s*,\s*|\s+or\s+", e):
                    b = self.terme(v)
                    if not (sujet and b and sujet[0] == b[0] == "s"):
                        return None
                    rs |= {x == y for x in sujet[1] for y in b[1]}
                return True if rs == {True} else (False if rs == {False} else None)
            self.chemins(branches, decider)
        elif mot == "capture":
            self.captures.append([[], False])
            self.executer(branches[0][2])
            morceaux, dynamique = self.captures.pop()
            if self.captures:
                self.captures[-1][1] = True
            self.affecter(entete.strip("'\" "), None if dynamique else ("s", frozenset(["".join(morceaux).strip()])))
        elif mot in ("for", "tablerow"):
            f = re.match(r"(\w+)\s+in\s+(\([^)]*\)|[\w.\[\]'\"-]+)", entete)
            nom = f.group(1) if f else ""
            coll = self.terme(f.group(2)) if f else None
            items = list(coll[1]) if coll and coll[0] == "l" else None
            avant = {k: self.env[k] for k in (nom, "forloop.index0", "forloop.index") if k in self.env}
            if self.captures and (items is None or len(items) != 1):
                self.captures[-1][1] = True
            for i, it in enumerate(items if items is not None else [None]):
                self.env[nom] = None if it is None else ("s", frozenset([it]))
                self.env["forloop.index0"] = None if it is None else ("s", frozenset([str(i)]))
                self.env["forloop.index"] = None if it is None else ("s", frozenset([str(i + 1)]))
                self.executer(branches[0][2])
            for b in branches[1:]:          # {% else %} d'une boucle vide
                if items is None or not items:
                    self.executer(b[2])
            for k in (nom, "forloop.index0", "forloop.index"):
                if k in avant:
                    self.env[k] = avant[k]
                else:
                    self.env.pop(k, None)
        else:                               # form, paginate, style : contenu exécuté une fois
            self.evaluer_arguments(entete, ligne)
            for b in branches:
                self.executer(b[2])

    def evaluer_arguments(self, texte, ligne):
        if FILTRE_T.search(texte):
            for a in decouper(texte, ","):
                self.evaluer(a.split(":", 1)[-1] if re.match(r"\s*\w+\s*:", a) else a, ligne)

    def affecter(self, nom, val):
        self.env[nom] = val

    def instruction(self, corps, ligne):
        mot = _mot(corps)
        reste = corps[len(mot):]
        if self.captures and mot not in ("assign", "increment", "decrement"):
            self.captures[-1][1] = True             # contenu calculé : valeur de la capture inconnue
        if mot == "assign":
            a = re.match(r"\s*([\w.\[\]'\"-]+)\s*=\s*(.*)\Z", reste, re.S)
            if a:
                self.affecter(a.group(1), self.evaluer(a.group(2), ligne))
        elif mot in ("render", "include"):
            self.rendu(reste, ligne)
        elif mot in ("break", "continue", "cycle", "increment", "decrement", "section", "sections",
                     "layout", "content_for", "else", "elsif", "when") or mot.startswith("end"):
            pass
        elif FILTRE_T.search(corps):
            self.rapport.avert(f"{self.fichier}:{ligne} : balise « {mot} » avec le filtre t non analysée")

    def rendu(self, reste, ligne):
        m = re.match(r"\s*(['\"])([\w.-]+)\1\s*,?(.*)\Z", reste, re.S)
        if not m:
            return
        snippet, args = m.group(2), m.group(3)
        params = self.params_snippets.get(snippet, set())
        for a in decouper(args, ","):
            p = re.match(r"\s*(\w+)\s*:\s*(.*)\Z", a, re.S)
            if not p:
                continue
            val = self.evaluer(p.group(2), ligne)
            if p.group(1) in params:
                self.cle_t(val, ligne, f"{snippet} › {p.group(1)}: {p.group(2).strip()}", "")

    def analyser_fichier(self, chemin, snippet=None):
        self.fichier = chemin.relative_to(RACINE).as_posix()
        self.snippet = snippet
        self.env, self.captures = {}, []
        self.executer(arbre(lire_instructions(chemin.read_text(encoding="utf-8"))))

    def analyser_theme(self):
        fichiers = sorted(THEME.rglob("*.liquid"))
        snippets = [f for f in fichiers if f.parent.name == "snippets"]
        # 1er passage : paramètres de snippets passés au filtre t (ex. {{ key | t }} dans quiz-setting)
        for f in snippets:
            self.analyser_fichier(f, snippet=f.stem)
        self.usages, self.inconnues = set(), set()
        # 2e passage : tous les fichiers ; les rendus de snippets fournissent les clés de leurs paramètres
        for f in fichiers:
            self.analyser_fichier(f, snippet=f.stem if f in snippets else None)
        return sorted(self.usages)


def verifier_usages(fr, rapport):
    analyse = AnalyseLiquid(rapport)
    usages = analyse.analyser_theme()
    feuilles = set(fr)
    utilisees = set()
    for fichier, ligne, cle, avec_count in usages:
        if not cle or cle.endswith(".") or cle.startswith(ESPACES_SYSTEME):
            continue
        if cle in feuilles:
            utilisees.add(cle)
            continue
        enfants = {c[len(cle) + 1:] for c in feuilles if c.startswith(cle + ".")}
        if enfants and enfants <= PLURIELS:
            utilisees.update(f"{cle}.{e}" for e in enfants)
            if not avec_count:
                rapport.avert(f"{fichier}:{ligne} : « {cle} » est un pluriel, utilisé sans count")
        elif enfants:
            rapport.erreur(f"{fichier}:{ligne} : « {cle} » est un dossier de clés, pas un texte")
        else:
            rapport.erreur(f"{fichier}:{ligne} : clé « {cle} » absente des fichiers de langue")
    for fichier, ligne, expr in sorted(analyse.inconnues):
        rapport.avert(f"{fichier}:{ligne} : clé calculée non vérifiable : {expr[:90]}")
    nb_fichiers = len({u[0] for u in usages})
    rapport.info(f"Liquid : {len(usages)} appels au filtre t ({len({u[2] for u in usages})} clés distinctes) "
                 f"dans {nb_fichiers} fichiers")
    for s, p in sorted(analyse.params_snippets.items()):
        rapport.info(f"snippet « {s} » : clé reçue par le paramètre {', '.join(sorted(p))}")
    return utilisees


# ---------------------------------------------------------------- dictionnaires JS

def _lire(rel):
    chemin = THEME / rel
    return chemin.read_text(encoding="utf-8") if chemin.exists() else ""


def arguments_appels(js, nom):
    """Texte des arguments de chaque appel « nom(…) » (parenthèses équilibrées, chaînes sautées)."""
    out = []
    for m in re.finditer(r"(?<![\w.$])" + re.escape(nom) + r"\s*\(", js):
        j, prof = m.end(), 1
        while j < len(js) and prof:
            c = js[j]
            if c in "'\"`":
                j += 1
                while j < len(js) and js[j] != c:
                    j += 2 if js[j] == "\\" else 1
            elif c == "(":
                prof += 1
            elif c == ")":
                prof -= 1
            j += 1
        out.append(js[m.end():j - 1])
    return out


def litteraux(texte):
    return re.findall(r"'([^'\\\n]*)'|\"([^\"\\\n]*)\"", texte)


def _bloc(texte, debut, fin):
    i = texte.find(debut)
    if i < 0:
        return ""
    j = texte.find(fin, i + len(debut))
    return texte[i + len(debut): j if j >= 0 else len(texte)]


def verifier_js(fr, rapport):
    entree = r"^\s*[\"']?(\w+)[\"']?\s*:\s*\{\{\s*'([\w.]+)'\s*\|\s*t\b"
    # 1) window.TADA_T (layout/theme.liquid) → main.js (tx('clé', 'secours')) et gift.js (TADA_T.clé)
    tada = dict(re.findall(entree, _bloc(_lire("layout/theme.liquid"), "window.TADA_T = {", "};"), re.M))
    demandes = {}
    for a in arguments_appels(_lire("assets/main.js"), "tx"):
        lits = litteraux(a)
        if lits:
            demandes.setdefault(lits[0][0] or lits[0][1], "assets/main.js")
    for k in re.findall(r"TADA_T\.(\w+)|TADA_T\[['\"](\w+)", _lire("assets/gift.js")):
        demandes.setdefault(k[0] or k[1], "assets/gift.js")
    for k, f in sorted(demandes.items()):
        if k not in tada:
            rapport.erreur(f"{f} demande « {k} », absent de window.TADA_T (layout/theme.liquid)")
    # 2) config « t » de sections/lyrics-review.liquid → assets/paroles.js (t('clé'), repli DEF français)
    texte_lr = _lire("sections/lyrics-review.liquid")
    conf = dict(re.findall(entree, _bloc(texte_lr, '"t": {', "</script>"), re.M))
    js = _lire("assets/paroles.js")
    demandes = set()
    for a in arguments_appels(js, "t"):
        demandes.update(x or y for x, y in litteraux(a))
    for x, y in re.findall(r"\[\s*'(\w+)'\s*,\s*'(\w+)'\s*,\s*(?:true|false)\s*\]", js):
        demandes.update((x, y))                 # table des erreurs : t(k[0]), t(k[1])
    defauts = set(re.findall(r"(?:^|[{,])\s*(\w+)\s*:\s*'", _bloc(js, "var DEF = {", "};"), re.M))
    for k in sorted((demandes | defauts) - set(conf)):
        rapport.erreur(f"assets/paroles.js demande « {k} », absent de la config « t » de lyrics-review.liquid"
                       " (texte français ou vide en anglais / espagnol)")
    # 3) bloc data-quiz-i18n de sections/order-quiz.liquid → assets/quiz.js (tr('clé'), repli FR_TEXTS)
    texte_q = _lire("sections/order-quiz.liquid")
    m = re.search(r"\{%-?\s*capture i18n_list\s*-?%\}(.*?)\{%-?\s*endcapture", texte_q, re.S)
    liste = [k for k in re.sub(r"\s+", "", m.group(1)).split(",") if k] if m else []
    js = _lire("assets/quiz.js")
    espaces = tuple(sorted({k.split(".")[0] + "." for k in liste}))
    demandes = set()
    for x, y in litteraux(js):
        v = x or y
        if espaces and v.startswith(espaces) and re.fullmatch(r"[\w.]+", v):
            demandes.add(v)
    for k in sorted(demandes - set(liste)):
        if k.endswith(".") and any(x.startswith(k) for x in liste):
            continue                       # préfixe d'une clé calculée, ex. tr('langues.' + code)
        rapport.erreur(f"assets/quiz.js utilise « {k} », absent du bloc data-quiz-i18n (order-quiz.liquid)")
    fr_js = {}
    bloc = _bloc(js, "var FR_TEXTS = {", "};")
    for k, v in re.findall(r'"([\w.]+)"\s*:\s*("(?:[^"\\]|\\.)*")', bloc):
        fr_js[k] = json.loads(v)
    for k in liste:
        if k not in fr_js:
            rapport.avert(f"assets/quiz.js : « {k} » n'a pas de texte français de secours (FR_TEXTS)")
        elif ("quiz." + k) in fr and html.unescape(fr["quiz." + k]) != fr_js[k]:
            rapport.avert(f"assets/quiz.js : secours français de « {k} » différent de quiz.{k} (fr.default.json)")
    rapport.info(f"JS : TADA_T {len(tada)} textes ; paroles.js {len(conf)} textes ; quiz.js {len(liste)} textes")


# ---------------------------------------------------------------- programme

def main(argv=None):
    ap = argparse.ArgumentParser(description="Assemble et vérifie les fichiers de langue du thème.")
    ap.add_argument("--verifier", action="store_true", help="vérifier seulement, sans rien écrire")
    ap.add_argument("--details", action="store_true", help="lister aussi les clés jamais utilisées")
    ap.add_argument("--fr-modifie", action="store_true",
                    help="changement VOULU d'un texte français : la non-régression devient un avertissement")
    opts = ap.parse_args(argv)
    rapport = Rapport()

    zones = charger_fragments(rapport)
    fr_actuel = lire_locale("fr", rapport, obligatoire=False) or OrderedDict()
    attendu = assembler(zones, fr_actuel, rapport)
    print(f"Fragments : {len(zones)} zones ({', '.join(zones)}) ; {len(attendu['fr'])} clés après fusion.")
    if rapport.erreurs:
        print("Assemblage impossible : aucun fichier écrit.")
        rapport.afficher()
        return 1
    if not opts.verifier:
        ecrits = ecrire_locales(attendu)
        print("Écrits : " + (", ".join(ecrits) if ecrits else "aucun (déjà à jour)"))

    locales = {l: lire_locale(l, rapport) for l in LANGUES}
    if any(v is None for v in locales.values()):
        rapport.afficher()
        return 1
    verifier_locales(locales, rapport, fragments=attendu, reference=fr_du_dernier_commit(),
                     fr_modifie=opts.fr_modifie)
    utilisees = verifier_usages(locales["fr"], rapport)
    verifier_js(locales["fr"], rapport)
    jamais = [c for c in locales["fr"] if c not in utilisees]
    rapport.info(f"{len(locales['fr'])} clés par langue ; {len(jamais)} jamais demandées par le Liquid "
                 "(normal pour les clés gardées par compatibilité)")
    if opts.details:
        for c in jamais:
            rapport.info(f"jamais utilisée : {c}")
    rapport.afficher(limite=10_000 if opts.details else 40)
    print("\nRésultat : " + ("ÉCHEC" if rapport.erreurs else "OK")
          + f" ({len(rapport.erreurs)} erreur(s), {len(rapport.avertissements)} avertissement(s))")
    return 1 if rapport.erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
