"""Envoie des fichiers locaux vers les cibles renvoyées par la mutation Shopify `stagedUploadsCreate`.

Aucun jeton Shopify n'est nécessaire : chaque cible est une adresse déjà signée (stockage Google)
valable un temps limité. Le script fait, pour chaque fichier, un POST « multipart/form-data » avec
TOUS les paramètres de la cible, dans l'ordre reçu, puis le champ `file` EN DERNIER (exigence Shopify).
Le fichier est lu par morceaux (pas chargé en mémoire) : un clip de 60 Mo passe sans souci.

Il affiche ensuite les entrées prêtes pour la mutation `fileCreate` (originalSource = resourceUrl).

Usage :
  # 1) cas général : la réponse de stagedUploadsCreate enregistrée dans un fichier, puis les fichiers
  #    DANS LE MÊME ORDRE que l'entrée de stagedUploadsCreate
  python3 pipeline/staged_upload.py --cibles cibles.json clip.mp4 paroles.pdf
  # 2) page cadeau : l'ordre et les noms viennent de page_cadeau.json (pipeline/page_cadeau.py preparer)
  python3 pipeline/staged_upload.py --cibles commandes/1001/page_cadeau_cibles.json --etat commandes/1001/page_cadeau.json

`cibles.json` accepte : la réponse complète ({"data": {"stagedUploadsCreate": …}}), {"stagedUploadsCreate": …},
{"stagedTargets": […]}, une liste de cibles, ou une seule cible {"url", "resourceUrl", "parameters"}.
Seule la méthode POST est prise en charge (httpMethod: "POST" dans stagedUploadsCreate).

Sortie : JSON {"files": [...]} sur la sortie standard (ou --sortie fichier.json), à passer tel quel
comme variables de la mutation `EnregistrerFichiers` (fileCreate). Avec --etat, il est aussi rangé
dans page_cadeau.json (variables.EnregistrerFichiers). Code de retour 0 si tout est parti, 1 sinon.
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

MORCEAU = 1 << 20  # 1 Mo
TYPES_FICHIER = {  # extension -> (contentType fileCreate, type MIME)
    ".mp4": ("VIDEO", "video/mp4"), ".mov": ("VIDEO", "video/quicktime"), ".webm": ("VIDEO", "video/webm"),
    ".jpg": ("IMAGE", "image/jpeg"), ".jpeg": ("IMAGE", "image/jpeg"), ".png": ("IMAGE", "image/png"),
    ".webp": ("IMAGE", "image/webp"), ".gif": ("IMAGE", "image/gif"),
    ".pdf": ("FILE", "application/pdf"), ".mp3": ("FILE", "audio/mpeg"), ".m4a": ("FILE", "audio/mp4"),
    ".wav": ("FILE", "audio/wav"), ".zip": ("FILE", "application/zip"),
}
EXPLICATIONS = {  # code d'erreur du stockage Google -> explication simple
    "EntityTooLarge": "le fichier est plus gros que la taille annoncée à stagedUploadsCreate (fileSize) : refaire la cible avec la bonne taille",
    "EntityTooSmall": "le fichier est plus petit que la taille annoncée (fileSize) : refaire la cible avec la bonne taille",
    "AccessDenied": "accès refusé : cible expirée ou paramètres modifiés. Refaire stagedUploadsCreate puis relancer",
    "ExpiredToken": "cible expirée : refaire stagedUploadsCreate puis relancer",
    "SignatureDoesNotMatch": "signature refusée : un paramètre a été modifié ou mal recopié. Refaire stagedUploadsCreate",
    "InvalidPolicyDocument": "règles d'envoi refusées : un paramètre a été modifié. Refaire stagedUploadsCreate",
    "MalformedPOSTRequest": "requête mal formée (ordre des champs ?). Le champ file doit être le dernier",
    "InvalidArgument": "un paramètre est invalide (souvent le Content-Type ou la taille)",
}


class Erreur(Exception):
    pass


# --------------------------------------------------------------------------
# Lecture des cibles
# --------------------------------------------------------------------------
def lire_cibles(chemin):
    try:
        brut = json.loads(Path(chemin).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Erreur(f"fichier de cibles introuvable : {chemin}")
    except json.JSONDecodeError as e:
        raise Erreur(f"{chemin} n'est pas un JSON valide ({e})")
    d = brut
    for cle in ("data", "stagedUploadsCreate"):
        if isinstance(d, dict) and cle in d:
            d = d[cle]
    if isinstance(d, dict) and d.get("userErrors"):
        raise Erreur("stagedUploadsCreate a renvoyé des erreurs : " + json.dumps(d["userErrors"], ensure_ascii=False))
    if isinstance(d, dict) and "stagedTargets" in d:
        d = d["stagedTargets"]
    if isinstance(d, dict) and "url" in d:
        d = [d]
    if not isinstance(d, list) or not d:
        raise Erreur(f"aucune cible trouvée dans {chemin} (attendu : stagedTargets[] avec url, resourceUrl, parameters)")
    cibles = []
    for i, c in enumerate(d, 1):
        if not isinstance(c, dict) or not c.get("url") or not c.get("resourceUrl"):
            raise Erreur(f"cible n° {i} incomplète (url ou resourceUrl manquant)")
        params = c.get("parameters") or []
        if not isinstance(params, list) or any(not isinstance(p, dict) or "name" not in p for p in params):
            raise Erreur(f"cible n° {i} : « parameters » doit être une liste de {{name, value}}")
        cibles.append({"url": c["url"], "resourceUrl": c["resourceUrl"],
                       "parameters": [(str(p["name"]), "" if p.get("value") is None else str(p["value"])) for p in params]})
    return cibles


def verifier_adresse(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme == "https" and u.hostname:
        return
    if u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost", "::1"):
        return  # tests locaux uniquement
    raise Erreur(f"adresse de cible refusée (https attendu) : {url}")


def lire_politique(params):
    """Décode la « policy » du stockage Google (base64 JSON) : taille autorisée, date d'expiration."""
    valeur = dict(params).get("policy")
    if not valeur:
        return {}
    try:
        doc = json.loads(base64.b64decode(valeur + "=" * (-len(valeur) % 4)).decode("utf-8"))
    except Exception:
        return {}
    info = {}
    for cond in doc.get("conditions", []):
        if isinstance(cond, list) and len(cond) == 3 and str(cond[0]).lower() == "content-length-range":
            try:
                info["taille_min"], info["taille_max"] = int(cond[1]), int(cond[2])
            except (TypeError, ValueError):
                pass
    if doc.get("expiration"):
        try:
            info["expiration"] = datetime.fromisoformat(doc["expiration"].replace("Z", "+00:00"))
        except ValueError:
            pass
    return info


def nom_ascii(nom):
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", nom).strip("_")
    return base or "fichier"


# --------------------------------------------------------------------------
# Corps multipart lu par morceaux
# --------------------------------------------------------------------------
class CorpsMultipart:
    def __init__(self, champs, chemin, nom_fichier, type_mime):
        self.frontiere = "----TadasongEnvoi" + secrets.token_hex(12)
        b = self.frontiere
        debut = bytearray()
        for nom, valeur in champs:
            if "\r" in nom or "\n" in nom or '"' in nom:
                raise Erreur(f"nom de paramètre inattendu : {nom!r}")
            debut += (f'--{b}\r\nContent-Disposition: form-data; name="{nom}"\r\n\r\n').encode("utf-8")
            debut += valeur.encode("utf-8") + b"\r\n"
        debut += (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{nom_fichier}"\r\n'
                  f"Content-Type: {type_mime}\r\n\r\n").encode("utf-8")
        self.debut = bytes(debut)
        self.fin = f"\r\n--{b}--\r\n".encode("utf-8")
        self.chemin = chemin
        self.taille_fichier = os.path.getsize(chemin)
        self.longueur = len(self.debut) + self.taille_fichier + len(self.fin)
        self.envoye = 0

    def __iter__(self):
        self.envoye = 0
        yield self.debut
        with open(self.chemin, "rb") as f:
            while True:
                morceau = f.read(MORCEAU)
                if not morceau:
                    break
                self.envoye += len(morceau)
                yield morceau
        yield self.fin


def nom_envoye(cible, chemin, nom_prevu=None):
    """Nom de fichier transmis au stockage : jamais le nom local (il contient souvent le prénom de l'enfant).
    1) le nom anonyme prévu (page_cadeau.json, celui donné à stagedUploadsCreate) ; 2) la fin de la clé de la cible
    (Shopify y met ce même nom) ; 3) « fichier » + extension."""
    if nom_prevu:
        return nom_ascii(nom_prevu)
    cle = dict(cible["parameters"]).get("key", "")
    fin = cle.rsplit("/", 1)[-1] if cle else ""
    if fin and "${" not in fin and "." in fin:
        return nom_ascii(fin)
    return "fichier" + Path(chemin).suffix.lower()


def envoyer(cible, chemin, type_mime, essais=3, delai=120, journal=print, nom_fichier=None):
    corps = CorpsMultipart(cible["parameters"], chemin, nom_envoye(cible, chemin, nom_fichier), type_mime)
    entetes = {"Content-Type": f"multipart/form-data; boundary={corps.frontiere}",
               "Content-Length": str(corps.longueur), "User-Agent": "tadasong-staged-upload/1"}
    derniere = None
    for essai in range(1, essais + 1):
        req = urllib.request.Request(cible["url"], data=corps, headers=entetes, method="POST")
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=delai) as rep:
                rep.read(4096)
                return rep.status, time.time() - t0
        except urllib.error.HTTPError as e:
            texte = e.read(4000).decode("utf-8", "replace")
            code = re.search(r"<Code>([^<]+)</Code>", texte)
            code = code.group(1) if code else ""
            msg = re.search(r"<Message>([^<]+)</Message>", texte)
            detail = f"HTTP {e.code}" + (f" {code}" if code else "") + (f" : {msg.group(1)}" if msg else "")
            if code in EXPLICATIONS:
                detail += f"\n    → {EXPLICATIONS[code]}"
            derniere = Erreur(detail)
            if e.code not in (408, 429) and e.code < 500:
                raise derniere  # erreur définitive : inutile de réessayer
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            raison = getattr(e, "reason", e)
            derniere = Erreur(f"connexion impossible ({raison})")
        if essai < essais:
            attente = 3 * essai
            journal(f"    nouvel essai dans {attente} s ({derniere})")
            time.sleep(attente)
    raise derniere


# --------------------------------------------------------------------------
# Programme
# --------------------------------------------------------------------------
def deviner(chemin, impose=None):
    ext = Path(chemin).suffix.lower()
    content_type, mime = TYPES_FICHIER.get(ext, ("FILE", mimetypes.guess_type(str(chemin))[0] or "application/octet-stream"))
    return (impose or content_type), mime


def main(argv=None):
    ap = argparse.ArgumentParser(description="Envoi de fichiers vers les cibles de stagedUploadsCreate (Shopify)")
    ap.add_argument("fichiers", nargs="*", help="fichiers locaux, dans l'ordre des cibles")
    ap.add_argument("--cibles", required=True, help="JSON renvoyé par stagedUploadsCreate")
    ap.add_argument("--etat", help="page_cadeau.json (pipeline/page_cadeau.py) : donne les fichiers, l'ordre et les noms")
    ap.add_argument("--sortie", help="écrit les variables fileCreate dans ce fichier (sinon : sortie standard)")
    ap.add_argument("--alt", default="", help="texte alternatif commun (mode sans --etat)")
    ap.add_argument("--essais", type=int, default=3, help="nombre d'essais par fichier en cas de coupure (défaut 3)")
    ap.add_argument("--delai", type=int, default=120, help="délai réseau en secondes (défaut 120)")
    a = ap.parse_args(argv)

    def dire(*x):
        print(*x, file=sys.stderr)

    try:
        cibles = lire_cibles(a.cibles)
        etat, chemin_etat, infos = None, None, []
        if a.etat:
            if a.fichiers:
                raise Erreur("donner soit --etat, soit une liste de fichiers, pas les deux")
            chemin_etat = Path(a.etat)
            etat = json.loads(chemin_etat.read_text(encoding="utf-8"))
            for f in etat.get("fichiers", []):
                p = Path(f["local"])
                if not p.is_absolute():
                    p = chemin_etat.parent / p
                infos.append({"chemin": p, "role": f.get("role", ""), "contentType": f.get("contentType"),
                              "mimeType": f.get("mimeType"), "filename": f.get("filename"), "alt": f.get("alt", ""),
                              "fileSize": f.get("fileSize")})
        else:
            infos = [{"chemin": Path(x), "role": "", "contentType": None, "mimeType": None, "filename": None,
                      "alt": a.alt, "fileSize": None} for x in a.fichiers]
        if not infos:
            raise Erreur("aucun fichier à envoyer")
        if len(infos) != len(cibles):
            raise Erreur(f"{len(infos)} fichier(s) pour {len(cibles)} cible(s) : il en faut autant, dans le même ordre "
                         "que l'entrée de stagedUploadsCreate")

        # Vérifications avant tout envoi
        maintenant = datetime.now(timezone.utc)
        for i, (info, cible) in enumerate(zip(infos, cibles), 1):
            p = info["chemin"]
            if not p.is_file():
                raise Erreur(f"fichier n° {i} introuvable : {p}")
            taille = p.stat().st_size
            if taille == 0:
                raise Erreur(f"fichier n° {i} vide : {p}")
            if info["fileSize"] is not None and str(info["fileSize"]) != str(taille):
                raise Erreur(f"{p.name} : {taille} octets, mais {info['fileSize']} annoncés à stagedUploadsCreate "
                             "(fichier modifié depuis « preparer » ? relancer preparer puis stagedUploadsCreate)")
            verifier_adresse(cible["url"])
            pol = lire_politique(cible["parameters"])
            if "taille_max" in pol and not (pol["taille_min"] <= taille <= pol["taille_max"]):
                raise Erreur(f"{p.name} : {taille} octets, hors de la plage acceptée par la cible "
                             f"({pol['taille_min']}–{pol['taille_max']}). Refaire stagedUploadsCreate avec le bon fileSize")
            if pol.get("expiration") and pol["expiration"] <= maintenant:
                raise Erreur(f"la cible n° {i} a expiré le {pol['expiration']:%d/%m/%Y %H:%M} UTC : refaire stagedUploadsCreate")
            ct, mime = deviner(p, info["contentType"])
            info["contentType"], info["mimeType"] = ct, info["mimeType"] or mime
            param_type = dict(cible["parameters"]).get("Content-Type")
            if param_type and param_type.split(";")[0].strip().lower() != info["mimeType"].lower():
                dire(f"  ! {p.name} : la cible attend {param_type}, le fichier semble être {info['mimeType']} "
                     "(on envoie avec le type de la cible)")
                info["mimeType"] = param_type
            info["taille"] = taille

        # Envoi
        sorties = []
        for i, (info, cible) in enumerate(zip(infos, cibles), 1):
            p = info["chemin"]
            nom_role = f" [{info['role']}]" if info["role"] else ""
            dire(f"→ {i}/{len(infos)}{nom_role} {p.name} ({info['taille'] / 1e6:.1f} Mo)…")
            statut, duree = envoyer(cible, p, info["mimeType"], a.essais, a.delai, dire, info["filename"])
            dire(f"  ok (HTTP {statut}, {duree:.1f} s)")
            entree = {"originalSource": cible["resourceUrl"], "contentType": info["contentType"]}
            if info["filename"]:
                entree["filename"] = info["filename"]
            if info["alt"]:
                entree["alt"] = info["alt"]
            entree["duplicateResolutionMode"] = "APPEND_UUID"
            sorties.append(entree)
            info["resourceUrl"] = cible["resourceUrl"]
    except Erreur as e:
        dire(f"ÉCHEC : {e}")
        return 1
    except KeyboardInterrupt:
        dire("Interrompu.")
        return 1

    variables = {"files": sorties}
    texte = json.dumps(variables, ensure_ascii=False, indent=2)
    if a.sortie:
        Path(a.sortie).write_text(texte + "\n", encoding="utf-8")
        dire(f"Variables fileCreate -> {a.sortie}")
    if etat is not None:
        for f, info in zip(etat["fichiers"], infos):
            f["resourceUrl"] = info["resourceUrl"]
        etat.setdefault("variables", {})["EnregistrerFichiers"] = variables
        etat.setdefault("journal", []).append({"etape": "fichiers envoyés (staged upload)",
                                              "le": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        chemin_etat.write_text(json.dumps(etat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        dire(f"Rangé dans {chemin_etat} (variables.EnregistrerFichiers)")
    if not a.sortie:
        print(texte)
    dire(f"Terminé : {len(sorties)} fichier(s) envoyé(s). Étape suivante : mutation EnregistrerFichiers (fileCreate) "
         "avec ces variables" + (", réponse à enregistrer puis « page_cadeau.py enregistres »." if etat is not None else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
