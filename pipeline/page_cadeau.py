"""Prépare, pas à pas, la page cadeau privée d'une chanson (une page Shopify par chanson livrée).

Ce script ne parle JAMAIS à Shopify : il fabrique les variables des opérations GraphQL de
boutique/PAGE-CADEAU.md et vérifie les réponses que Claude a reçues du connecteur Shopify.
Tout est rangé dans <dossier>/page_cadeau.json (dossier privé de la commande).

Étapes (voir aussi .claude/skills/commandes/SKILL.md §9) :
  1. preparer  <dossier>                      adresse secrète, fichiers à envoyer, variables PreparerEnvoi
     -> mutation PreparerEnvoi (stagedUploadsCreate), réponse enregistrée dans <dossier>/page_cadeau_cibles.json
     -> python3 pipeline/staged_upload.py --cibles <dossier>/page_cadeau_cibles.json --etat <dossier>/page_cadeau.json
     -> mutation EnregistrerFichiers (fileCreate), réponse enregistrée dans <dossier>/page_cadeau_enregistres.json
  2. enregistres <dossier> --reponse <dossier>/page_cadeau_enregistres.json
                                              note les identifiants Shopify (nettoyage), variables EtatFichiers
     -> requête EtatFichiers jusqu'à READY, réponse enregistrée dans <dossier>/page_cadeau_fichiers.json
  3. completer <dossier> --etat-fichiers <dossier>/page_cadeau_fichiers.json
                                              contrôle READY + durée de la vidéo, variables CreerPageCadeau
     -> mutation CreerPageCadeau (pageCreate), réponse enregistrée dans <dossier>/page_cadeau_creee.json
  4. lier      <dossier> --page <dossier>/page_cadeau_creee.json
                                              enregistre la page PUIS la contrôle, variables LierPageACommande
     -> requête VerifierPageCadeau, réponse dans <dossier>/page_cadeau_verif.json
  5. verifier  <dossier> --verif <dossier>/page_cadeau_verif.json
                                              contrôle final, liste des vérifications à l'œil, variables
                                              LierPageACommande recalculées (toutes les chansons de la commande)
     -> emails (pipeline/email_resend.py : cadeau, cadeau-parti, tada), puis mutation LivrerCommande (SKILL §9 :
        liens de la page sur la commande + exécution + étiquettes livre et page-cadeau ; mêmes variables id et
        metafields que LierPageACommande, qui reste utilisable seule)
  Reprendre après une page créée mais non enregistrée : lier <dossier> --page-id gid://shopify/Page/… --handle cadeau-…
  Corriger un texte d'une page créée : preparer --refaire, puis completer --memes-fichiers -> CompleterPageCadeau
  Corriger l'envoi cadeau (adresse, date, mot) : corriger-envoi <dossier> … -> met à jour brief.json et donne les
     commandes email_resend.py à lancer (canal « resend », réglage actuel) ; avec --commande-lue et le canal
     « mechanic » (plan B) : variables CorrigerEnvoiCadeau (métachamp lu par Mechanic)
  Plus tard : nettoyer <dossier>              variables SupprimerPageCadeau (fin de conservation, accord du fondateur)
              nettoyer <dossier> --anciens-seulement   variables SupprimerFichiers (fichiers remplacés ou en échec)

Langue de la page = langue de la chanson (brief.json → langue_chant, sinon langue, sinon français) : adresse avec le
préfixe de cette langue (pipeline/emails/config.json → prefixes : /en, /es ; rien en français), titre d'onglet et aperçu
WhatsApp traduits, titres des strophes dans la langue, et métachamp de page tadasong.langue (« en » ou « es » ; absent en
français, comme avant). Une langue non prise en charge arrête tout.

Les variables utiles s'affichent à la fin (sortie standard, JSON) ; le reste du texte va sur stderr.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from handle_cadeau import handle_depuis_code, handle_valide, nouveau_code, noms_fichiers  # noqa: E402
from paroles_pdf import lire_sections, suspects, typo  # noqa: E402
import langues  # noqa: E402
import langues_emails as le  # noqa: E402

DOMAINE_DEFAUT = "https://tadasong.com"   # domaine principal (shop.primaryDomain, requête DefinitionsCadeau) lu le 01/10/2026 ; sinon --domaine
TITRE_SEO = "Un cadeau t’attend"                      # onglet + aperçu WhatsApp : jamais de prénom
DESCRIPTION_SEO = "Une chanson créée rien que pour toi. Ouvre ton cadeau !"
EMAIL_RE = re.compile(r"^[A-Za-z0-9._+'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")  # = validation du métachamp
# = contrôle de la tâche Mechanic (adresse du destinataire de l'email cadeau)
EMAIL_MECHANIC = re.compile(r"^[A-Za-z0-9.!#$%&'*+\-/=?^_`{|}~]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
                            r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$")
GID_COMMANDE = re.compile(r"^gid://shopify/Order/\d+$")
LIMITES = {"destinataire": 60, "de_la_part": 80, "titre": 120, "message": 1000, "email_remerciement": 254}
ETIQUETTE = "page-cadeau"
# Variables liées à la page elle-même : gardées quand on refait les fichiers (preparer --refaire)
VARIABLES_DURABLES = ("LierPageACommande", "VerifierPageCadeau")
# Erreurs de fileCreate liées au nom imposé : on réessaie sans « filename » ni « duplicateResolutionMode »
ERREURS_NOM = {"MISMATCHED_FILENAME_AND_ORIGINAL_SOURCE", "INVALID_DUPLICATE_MODE_FOR_TYPE", "INVALID_FILENAME",
               "INVALID_FILENAME_EXTENSION", "FILENAME_ALREADY_EXISTS", "INVALID_DUPLICATE_RESOLUTION_MODE",
               "UNSUPPORTED_MEDIA_TYPE_FOR_FILENAME_UPDATE"}
FUSEAU = ZoneInfo("Europe/Paris")
JOURS = ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche")
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre")
EXT_VIDEO = (".mp4", ".mov", ".webm")
EXT_IMAGE = (".png", ".jpg", ".jpeg", ".webp")
TITRES_STROPHES = ("Intro", "Couplet", "Pré-refrain", "Refrain", "Dernier refrain", "Pont", "Final")


class Erreur(Exception):
    pass


def dire(*x):
    print(*x, file=sys.stderr)


def instant():
    """Heure actuelle (UTC). Comme pipeline/email_resend.py : TADASONG_MAINTENANT=2026-10-24T20:00:00+02:00 la fixe
    pour les tests (simulations), sinon l'heure réelle."""
    force = os.environ.get("TADASONG_MAINTENANT")
    if force:
        try:
            d = datetime.fromisoformat(force)
        except ValueError:
            d = None
        if d is None or d.tzinfo is None:
            raise Erreur("TADASONG_MAINTENANT doit être une date ISO avec décalage horaire (ex. 2026-10-24T20:00:00+02:00)")
        return d.astimezone(timezone.utc)
    return datetime.now(timezone.utc)


def maintenant():
    return instant().strftime("%Y-%m-%dT%H:%M:%SZ")


def masquer(email):
    if not email or "@" not in email:
        return email or ""
    nom, dom = email.split("@", 1)
    return (nom[:1] + "***@" + dom) if nom else email


def propre(texte, multiligne=False):
    """Retire les caractères de contrôle ; garde les retours à la ligne si multiligne."""
    t = unicodedata.normalize("NFC", str(texte or ""))
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    t = "".join(c for c in t if c == "\n" or unicodedata.category(c)[0] != "C" or c == " ")
    if not multiligne:
        t = " ".join(t.split())
    else:
        t = "\n".join(" ".join(l.split()) for l in t.split("\n"))
        t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t.strip()


def lire_json(chemin):
    try:
        return json.loads(Path(chemin).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Erreur(f"fichier introuvable : {chemin}")
    except json.JSONDecodeError as e:
        raise Erreur(f"{chemin} n'est pas un JSON valide ({e})")


def ecrire_json(chemin, donnees):
    Path(chemin).write_text(json.dumps(donnees, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def creuser(d, *cles):
    """Accepte la réponse brute du connecteur ({"data": {...}}) ou la partie utile."""
    if isinstance(d, dict) and "data" in d and isinstance(d["data"], dict):
        d = d["data"]
    for c in cles:
        if isinstance(d, dict) and c in d:
            d = d[c]
    return d


def noter_envoye(etat, gid, role, statut):
    """Garde la trace de chaque fichier créé chez Shopify (même en échec) pour pouvoir le supprimer ensuite."""
    if not gid:
        return
    liste = etat.setdefault("envoyes", [])
    for x in liste:
        if x["gid"] == gid:
            x["statut"] = statut or x.get("statut")
            x["role"] = x.get("role") or role
            return
    liste.append({"gid": gid, "role": role, "statut": statut, "le": maintenant()})


def brief_commande(brief):
    """commande_gid et commande_id_quiz lus dans brief.json (contrôle du format du gid)."""
    gid = str(brief.get("commande_gid") or "").strip()
    if not GID_COMMANDE.match(gid):
        raise Erreur(f"brief.json : « commande_gid » absent ou invalide ({gid or 'vide'}). Attendu gid://shopify/Order/<n°> "
                     "(champ « id » de la commande, SKILL §3) : indispensable pour lier la page à la commande.")
    return gid, str(brief.get("commande_id_quiz") or "").strip()


def reglages():
    """pipeline/emails/config.json (préfixes de langue des adresses) ; {} s'il est illisible."""
    try:
        return json.loads((Path(__file__).resolve().parent / "emails" / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def langue_page(brief):
    """Langue de la page = langue de la chanson (langue_chant, sinon langue, sinon fr). Non prise en charge : arrêt
    (jamais une page française à la place)."""
    langue = le.langue_chanson(brief)
    if langue is None:
        brute = le.valeur_brute(brief, "langue_chant") or le.valeur_brute(brief, "langue")
        raise Erreur(f"brief.json : langue de la chanson « {brute[:20]} » non prise en charge (fr, en, es) : page non préparée")
    return langue


def prefixe_page(langue):
    """Préfixe d'adresse de la langue de la page (config.json → prefixes) : « » en français, « /en », « /es »."""
    try:
        return le.prefixe(langue, reglages())
    except ValueError as e:
        raise Erreur(str(e))


def titre_seo(langue="fr"):
    return TITRE_SEO if langue == "fr" else le.texte("seo_titre", langue)


def description_seo(langue="fr"):
    return DESCRIPTION_SEO if langue == "fr" else le.texte("seo_description", langue)


# --------------------------------------------------------------------------
# Médias locaux
# --------------------------------------------------------------------------
def sonder(chemin):
    """Durée (s), largeur, hauteur via ffprobe (None si indisponible)."""
    if not shutil.which("ffprobe"):
        return {}
    try:
        sortie = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                                 "-of", "json", str(chemin)], capture_output=True, text=True, timeout=60).stdout
        d = json.loads(sortie or "{}")
    except Exception:
        return {}
    info = {}
    try:
        info["duree_s"] = round(float(d.get("format", {}).get("duration")), 2)
    except (TypeError, ValueError):
        pass
    for s in d.get("streams", []):
        if s.get("codec_type") == "video" and s.get("width"):
            info["largeur"], info["hauteur"] = int(s["width"]), int(s["height"])
            break
    return info


def choisir(dossier_liv, extensions, preferes, nom_role, impose=None, obligatoire=False):
    if impose:
        p = Path(impose)
        if not p.is_file():
            raise Erreur(f"{nom_role} introuvable : {impose}")
        return p
    if not dossier_liv.is_dir():
        if obligatoire:
            raise Erreur(f"dossier {dossier_liv} absent : préparer d'abord la livraison (SKILL §9.1)")
        return None
    candidats = sorted(p for p in dossier_liv.iterdir() if p.is_file() and p.suffix.lower() in extensions
                       and not p.name.startswith("."))
    if not candidats:
        if obligatoire:
            raise Erreur(f"aucun fichier {nom_role} ({', '.join(extensions)}) dans {dossier_liv}")
        return None
    if len(candidats) == 1:
        return candidats[0]
    for motif in preferes:
        bons = [p for p in candidats if re.search(motif, p.name, re.I)]
        if len(bons) == 1:
            return bons[0]
    noms = ", ".join(p.name for p in candidats)
    raise Erreur(f"plusieurs fichiers {nom_role} possibles ({noms}) : préciser lequel avec --{nom_role}")


def typo_l(t, remplacements, langue="fr"):
    return typo(t, remplacements) if langue == "fr" else langues.typo(t, remplacements, langue)


def paroles_page(texte, remplacements, langue="fr"):
    """Texte Suno -> texte du métachamp « paroles » : une strophe par paragraphe (ligne vide entre deux),
    titre de strophe (Couplet 1, Refrain… ; Verse 1, Chorus… ; Estrofa 1, Estribillo…) sur la 1re ligne. Refrains écrits
    en entier, prénoms sans tiret."""
    blocs = []
    for s in lire_sections(texte, langue):
        vers = [typo_l(v[0], remplacements, langue) for v in s["vers"] if v]
        if vers:
            blocs.append("\n".join(([s["label"]] if s["label"] else []) + vers))
    return "\n\n".join(blocs)


# --------------------------------------------------------------------------
# 1. preparer
# --------------------------------------------------------------------------
def est_anonyme(brief):
    """Cadeau anonyme = envoi direct signé « Anonyme » (questionnaire). Sans envoi direct, l'acheteur partage lui-même
    le lien : jamais anonyme, même sans nom « De la part de »."""
    signature = propre((brief.get("cadeau") or {}).get("signature"))
    return re.sub(r"^de la part de\s*:?\s*", "", signature, flags=re.I).strip().lower() == "anonyme"


def donnees_affichees(brief, langue="fr"):
    """Ce que la page affichera. Règles : boutique/PAGE-CADEAU.md §3."""
    cadeau = brief.get("cadeau") or {}
    remarques = []
    destinataire = propre(brief.get("prenom"))
    if not destinataire:
        raise Erreur("brief.json : « prenom » manquant (prénom affiché sur la page)")

    signature = propre(cadeau.get("signature"))
    anonyme = est_anonyme(brief)
    if signature:  # « De la part de : Mamie Jo » ou « Anonyme » (envoi direct)
        de = "" if anonyme else re.sub(r"^de la part de\s*:?\s*", "", signature, flags=re.I).strip()
    else:          # pas d'envoi direct (lien partagé par l'acheteur) : champ « De la part de » de l'étape 2
        de = re.sub(r"^de la part de\s*:?\s*", "", propre(brief.get("de_la_part_de")), flags=re.I).strip()
    message = propre(cadeau.get("message"), multiligne=True)

    accord = propre(cadeau.get("remerciement_email")).lower() in ("oui", "yes", "true", "1")
    email = propre((brief.get("client") or {}).get("email")).strip()
    email_page, raison = "", ""
    if not accord:
        raison = ("l’acheteur n’a pas coché « me remercier par email »" if "remerciement_email" in cadeau
                  else "pas d’accord noté dans la commande (questionnaire sans la case « me remercier par email »)")
    elif anonyme:
        raison = "cadeau anonyme : l’email révélerait qui offre"
    elif not de:
        raison = ("aucun nom « De la part de » : le bouton s’écrit « Remercier {de} » et ne s’affiche pas sans nom. "
                  "Demander le nom à l’acheteur dans l’email des paroles (SKILL §4), le noter dans brief.json → "
                  "de_la_part_de, puis relancer preparer")
    elif not email:
        raison = "email de l’acheteur absent du brief (client.email)"
    elif len(email) > LIMITES["email_remerciement"] or not EMAIL_RE.match(email):
        raison = f"email de l’acheteur refusé par la validation du métachamp ({masquer(email)})"
    else:
        email_page = email
    if accord and raison:
        remarques.append("Bouton Remercier sans email : " + raison)

    titre = typo_l(propre(brief.get("titre")), {}, langue)
    if not titre:
        raise Erreur("brief.json : « titre » manquant")
    valeurs = {"destinataire": destinataire, "de_la_part": de, "titre": titre, "message": message,
               "email_remerciement": email_page}
    for cle, maxi in LIMITES.items():
        if len(valeurs.get(cle, "")) > maxi:
            raise Erreur(f"« {cle} » fait {len(valeurs[cle])} caractères (maximum {maxi} pour le métachamp) : "
                         "raccourcir dans brief.json")
    return valeurs, (raison if not email_page else ""), remarques


def cmd_preparer(a):
    dossier = Path(a.dossier).resolve()
    brief = lire_json(dossier / "brief.json")
    chemin_etat = dossier / "page_cadeau.json"
    etat = lire_json(chemin_etat) if chemin_etat.exists() else {}
    if etat.get("page", {}).get("id") and not a.refaire:
        raise Erreur(f"la page existe déjà ({etat['page'].get('url')}). Pour la modifier : preparer --refaire (même adresse), "
                     "puis completer --memes-fichiers → CompleterPageCadeau (PAGE-CADEAU.md §4.3).")
    # Vérifié AVANT tout envoi : sans commande_gid, la page créée ne pourrait pas être liée à la commande.
    commande_gid, commande_id_quiz = brief_commande(brief)
    langue = langue_page(brief)

    if a.nouveau_code and etat.get("page", {}).get("id"):
        raise Erreur("--nouveau-code impossible : la page est déjà créée à cette adresse")
    code = etat.get("code") if (etat.get("code") and not a.nouveau_code) else nouveau_code()
    handle = handle_depuis_code(code)
    domaine = (a.domaine or etat.get("domaine") or DOMAINE_DEFAUT).rstrip("/")
    if not re.match(r"^https://[a-z0-9.-]+$", domaine):
        raise Erreur(f"domaine invalide : {domaine} (attendu : https://… sans chemin)")

    valeurs, raison_sans_email, remarques = donnees_affichees(brief, langue)
    if not commande_id_quiz:
        remarques.append("commande_id_quiz absent de brief.json (le _commande_id de la ligne) : la page ne sera pas "
                         "dans « Pages cadeau » de la commande, seulement dans « Page cadeau » (impossible si la commande "
                         "a plusieurs chansons ; avec Mechanic en plan B, il ne la retrouverait pas)")

    # Paroles
    paroles_txt = dossier / "paroles.txt"
    remplacements = dict(brief.get("remplacements_pdf") or {})
    if brief.get("prenom_suno") and brief["prenom_suno"] != brief.get("prenom"):
        remplacements.setdefault(brief["prenom_suno"], brief["prenom"])
    paroles = ""
    if paroles_txt.exists():
        texte = paroles_txt.read_text(encoding="utf-8")
        paroles = paroles_page(texte, remplacements, langue)
        for mot in suspects([paroles], {}):
            remarques.append(f"« {mot} » ressemble à un prénom à tiret : l’ajouter à remplacements_pdf puis relancer")
    else:
        remarques.append("paroles.txt absent : la page n’affichera pas les paroles")

    # Fichiers
    pack = (brief.get("pack") or "").lower()
    liv = dossier / "livraison"
    noms = noms_fichiers(code)
    fichiers = []
    video = None if pack == "chanson" else choisir(liv, EXT_VIDEO, [r"clip"], "video", a.video,
                                                   obligatoire=pack in ("clip", "premium"))
    audio = None if a.sans_audio else choisir(liv, (".mp3",), [r"- tadasong\.mp3$", r"tadasong"], "audio", a.audio,
                                              obligatoire=(pack == "chanson"))
    pdf = choisir(liv, (".pdf",), [r"paroles"], "pdf", a.pdf)
    if pdf is None and (dossier / "paroles.pdf").is_file():
        pdf = dossier / "paroles.pdf"
    affiche = a.affiche
    if affiche is None and video is None:  # pack Chanson : la pochette sert d'image au lecteur audio
        affiche = choisir(liv, EXT_IMAGE, [r"pochette", r"cover"], "affiche", None)
        if affiche is None and (dossier / "cover_titled.png").is_file():
            affiche = dossier / "cover_titled.png"
    if video is None and audio is None:
        raise Erreur("ni vidéo ni MP3 : rien à faire écouter sur la page")

    def ajouter(role, p, resource, content_type, mime, nom, alt):
        p = Path(os.path.abspath(p))  # sans résoudre les liens : on garde « livraison/… »
        taille = p.stat().st_size
        local = str(p)
        for base in (Path(os.path.abspath(a.dossier)), dossier):
            if p.is_relative_to(base):
                local = str(p.relative_to(base))
                break
        f = {"role": role, "local": local,
             "filename": nom, "resource": resource, "contentType": content_type, "mimeType": mime,
             "fileSize": str(taille), "alt": alt}
        f.update(sonder(p) if role in ("video", "audio", "poster") else {})
        fichiers.append(f)
        return f

    if video:
        ext = Path(video).suffix.lower()
        mime = {".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm"}[ext]
        f = ajouter("video", video, "VIDEO", "VIDEO", mime, noms["video"].replace(".mp4", ext), le.texte("alt_video", langue))
        if f["fileSize"] and int(f["fileSize"]) > 1_000_000_000:
            raise Erreur("vidéo > 1 Go : limite Shopify dépassée")
        if f.get("duree_s") and f["duree_s"] > 600:
            raise Erreur("vidéo > 10 min : limite Shopify dépassée")
        if f.get("largeur") and f.get("hauteur") and (max(f["largeur"], f["hauteur"]) > 3840
                                                       or min(f["largeur"], f["hauteur"]) > 2160):
            raise Erreur(f"vidéo {f['largeur']}×{f['hauteur']} : au-delà de la 4K (3840×2160), limite Shopify dépassée")
        if not f.get("duree_s"):
            remarques.append("durée de la vidéo inconnue (ffprobe absent ?) : contrôle de durée impossible à l’étape 2")
    if audio:
        ajouter("audio", audio, "FILE", "FILE", "audio/mpeg", noms["audio"], le.texte("alt_audio", langue))
    if pdf:
        ajouter("pdf_paroles", pdf, "FILE", "FILE", "application/pdf", noms["pdf_paroles"], le.texte("alt_pdf", langue))
    else:
        remarques.append("pas de PDF des paroles : pas de bouton « Télécharger les paroles »")
    if affiche:
        ext = Path(affiche).suffix.lower()
        if ext not in EXT_IMAGE:
            raise Erreur(f"affiche : format {ext} non pris en charge ({', '.join(EXT_IMAGE)})")
        mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}[ext]
        f = ajouter("poster", affiche, "IMAGE", "IMAGE", mime, noms["poster"] + ext, le.texte("alt_poster", langue))
        if int(f["fileSize"]) > 20_000_000 or (f.get("largeur", 0) * f.get("hauteur", 0)) > 20_000_000:
            raise Erreur("image > 20 Mo ou > 20 mégapixels : limite Shopify dépassée, la réduire")

    entrees = []
    for f in fichiers:
        e = {"resource": f["resource"], "filename": f["filename"], "mimeType": f["mimeType"], "httpMethod": "POST"}
        if f["resource"] != "IMAGE":
            e["fileSize"] = f["fileSize"]
        entrees.append(e)

    suffixe = re.search(r"-(\d+)$", dossier.name)
    titre_page = f"Cadeau {brief.get('commande') or '#' + dossier.name}" + (f" ({suffixe.group(1)})" if suffixe else "")
    # Fichiers déjà créés chez Shopify par un envoi précédent : on garde leurs identifiants pour les réutiliser
    # (completer --memes-fichiers, seulement ceux validés par completer) ou les supprimer ensuite
    # (nettoyer --anciens-seulement), y compris ceux d'un envoi en échec (FAILED) ou jamais validé.
    anciens = etat.get("anciens_fichiers", [])
    connus = {x["gid"] for x in anciens}
    for f in etat.get("fichiers", []):
        if f.get("gid") and f["gid"] not in connus:
            anciens.append({"role": f["role"], "gid": f["gid"], "filename": f.get("filename", ""),
                            "remplace_le": maintenant(), "reutilisable": True})
            connus.add(f["gid"])
    for x in etat.get("envoyes", []):
        if x.get("gid") and x["gid"] not in connus:
            anciens.append({"role": x.get("role") or "", "gid": x["gid"], "statut": x.get("statut"),
                            "remplace_le": maintenant(), "reutilisable": False})
            connus.add(x["gid"])
    if anciens:
        etat["anciens_fichiers"] = anciens
    etat["envoyes"] = []
    # On ne garde que les variables liées à la page elle-même (son identifiant ne change pas).
    variables = {k: v for k, v in (etat.get("variables") or {}).items() if k in VARIABLES_DURABLES}
    variables["PreparerEnvoi"] = {"input": entrees}
    etat.update({
        "version": 1, "dossier": dossier.name, "commande": brief.get("commande", ""),
        "commande_gid": commande_gid, "commande_id_quiz": commande_id_quiz,
        "code": code, "handle": handle, "domaine": domaine,
        "url": etat["page"]["url"] if etat.get("page", {}).get("url") else f"{domaine}{prefixe_page(langue)}/pages/{handle}",
        "titre_page": titre_page, "textes": {**valeurs, "paroles": paroles},
        "fichiers": fichiers, "variables": variables,
    })
    if langue != "fr":
        etat["langue"] = langue                     # completer, lier et verifier la relisent (absente = français)
    else:
        etat.pop("langue", None)
    etat.setdefault("journal", []).append({"etape": "preparer", "le": maintenant()})
    ecrire_json(chemin_etat, etat)

    dire(f"Page cadeau pour {valeurs['destinataire']} ({etat['commande'] or dossier.name}) — {chemin_etat}")
    dire(f"  adresse prévue : {etat['url']}")
    if langue != "fr":
        dire(f"  langue de la page : {langues.NOMS_LANGUES[langue]} (langue de la chanson ; métachamp tadasong.langue = {langue})")
    dire(f"  de la part de : {valeurs['de_la_part'] or ('(anonyme)' if est_anonyme(brief) else '(aucun nom)')}")
    dire(f"  bouton Remercier : " + (f"oui → {masquer(valeurs['email_remerciement'])}" if valeurs["email_remerciement"]
                                     else f"non ({raison_sans_email})"))
    dire(f"  message : {'oui' if valeurs['message'] else 'aucun'} · paroles : {paroles.count(chr(10) + chr(10)) + 1 if paroles else 0} strophe(s)")
    for f in fichiers:
        extra = f" · {f['duree_s']} s" if f.get("duree_s") else ""
        dire(f"  fichier {f['role']:<11} {f['local']}  ({int(f['fileSize']) / 1e6:.1f} Mo{extra}) -> {f['filename']}")
    for r in remarques:
        dire(f"  ! {r}")
    dire("Étape suivante : mutation PreparerEnvoi avec les variables ci-dessous, réponse à enregistrer dans "
         f"{dossier / 'page_cadeau_cibles.json'}")
    print(json.dumps(etat["variables"]["PreparerEnvoi"], ensure_ascii=False, indent=2))


# --------------------------------------------------------------------------
# 2. enregistres (réponse de fileCreate)
# --------------------------------------------------------------------------
def cmd_enregistres(a):
    dossier = Path(a.dossier).resolve()
    chemin_etat = dossier / "page_cadeau.json"
    etat = lire_json(chemin_etat)
    rep = creuser(lire_json(a.reponse), "fileCreate")
    if not isinstance(rep, dict) or ("files" not in rep and "userErrors" not in rep):
        raise Erreur("réponse EnregistrerFichiers inattendue (attendu fileCreate { files, userErrors })")
    fichiers = etat.get("fichiers", [])
    par_alt = {f.get("alt"): f["role"] for f in fichiers if f.get("alt")}
    par_nom = {f.get("filename"): f["role"] for f in fichiers if f.get("filename")}
    crees, ids = {}, []
    for i, n in enumerate(rep.get("files") or []):
        if not n or not n.get("id"):
            continue
        role = par_alt.get(n.get("alt")) or par_nom.get(n.get("filename")) or role_du_noeud(n)
        noter_envoye(etat, n["id"], role, n.get("fileStatus"))
        ids.append(n["id"])
        if role:
            crees[role] = n["id"]
    erreurs = rep.get("userErrors") or []
    if erreurs:
        codes = {e.get("code") for e in erreurs}
        entrees = (etat.get("variables", {}).get("EnregistrerFichiers") or {}).get("files", [])
        if codes and codes <= ERREURS_NOM and entrees:
            # Nom imposé refusé (ex. vidéo) : on refait l'appel SANS filename ni duplicateResolutionMode pour les
            # fichiers concernés ; Shopify reprend alors le nom de la cible d'envoi, déjà anonyme (tadasong-<code>-…).
            index = {int(e["field"][1]) for e in erreurs
                     if isinstance(e.get("field"), list) and len(e["field"]) > 1 and str(e["field"][1]).isdigit()}
            nouvelles = []
            for i, e in enumerate(entrees):
                role_i = fichiers[i]["role"] if i < len(fichiers) else None
                if role_i in crees:
                    continue  # déjà créé par cet appel : ne pas le doubler
                e2 = dict(e)
                if not index or i in index:
                    e2.pop("filename", None)
                    e2.pop("duplicateResolutionMode", None)
                nouvelles.append(e2)
            etat["variables"]["EnregistrerFichiers"] = {"files": nouvelles}
            etat.setdefault("journal", []).append({"etape": "fileCreate refusé (nom) : variables sans nom imposé", "le": maintenant()})
            ecrire_json(chemin_etat, etat)
            print(json.dumps(etat["variables"]["EnregistrerFichiers"], ensure_ascii=False, indent=2))
            raise Erreur("fileCreate a refusé le nom imposé (" + ", ".join(sorted(codes)) + ") : relancer EnregistrerFichiers "
                         "avec les variables ci-dessus (sans « filename » pour le(s) fichier(s) concerné(s) ; le nom vient "
                         "alors de la cible d’envoi, déjà anonyme). Puis enregistrer la nouvelle réponse et relancer « enregistres ».")
        ecrire_json(chemin_etat, etat)
        raise Erreur("fileCreate a renvoyé des erreurs : " + json.dumps(erreurs, ensure_ascii=False))
    if not ids:
        raise Erreur("aucun fichier dans la réponse de fileCreate")
    manquants = [f["role"] for f in fichiers if f["role"] not in crees]
    etat["variables"]["EtatFichiers"] = {"ids": [x["gid"] for x in etat["envoyes"] if x["gid"] in ids]}
    etat.setdefault("journal", []).append({"etape": "fichiers enregistrés (fileCreate)", "le": maintenant()})
    ecrire_json(chemin_etat, etat)
    if manquants:
        dire(f"  ! rôle non reconnu dans la réponse pour : {', '.join(manquants)} (completer le retrouvera par le type de fichier)")
    dire(f"{len(ids)} fichier(s) enregistré(s) chez Shopify (identifiants notés dans page_cadeau.json, pour le nettoyage). "
         f"Étape suivante : requête EtatFichiers toutes les ~10 s avec les variables ci-dessous, jusqu’à READY ; "
         f"réponse à enregistrer dans {dossier / 'page_cadeau_fichiers.json'}")
    print(json.dumps(etat["variables"]["EtatFichiers"], ensure_ascii=False, indent=2))


# --------------------------------------------------------------------------
# 3. completer
# --------------------------------------------------------------------------
def role_du_noeud(n):
    gid = n.get("id", "")
    if "/Video/" in gid or "sources" in n:
        return "video"
    if "/MediaImage/" in gid or "image" in n:
        return "poster"
    mime = (n.get("mimeType") or "").lower()
    if mime == "application/pdf":
        return "pdf_paroles"
    if mime.startswith("audio/"):
        return "audio"
    url = (n.get("url") or "").lower().split("?")[0]
    if url.endswith(".pdf"):
        return "pdf_paroles"
    if url.endswith((".mp3", ".m4a", ".wav")):
        return "audio"
    return None


def controler_video(n, f, erreurs):
    duree_ms = n.get("duration")
    if duree_ms is None:
        erreurs.append("vidéo : durée inconnue (fichier pas encore prêt ?)")
    elif f.get("duree_s"):
        ecart = abs(duree_ms / 1000 - f["duree_s"])
        if ecart > 1.0:
            erreurs.append(f"vidéo : {duree_ms / 1000:.1f} s chez Shopify, {f['duree_s']} s en local : vidéo tronquée ? "
                           "Ne pas créer la page, vérifier le fichier")
    mp4 = [s for s in (n.get("sources") or []) if (s.get("format") == "mp4" or s.get("mimeType") == "video/mp4") and s.get("url")]
    if not mp4:
        erreurs.append("vidéo : aucune source MP4 (la page ne pourrait pas la lire)")
    return max((s.get("height") or 0) for s in mp4) if mp4 else 0


def page_deja_creee(dossier, etat):
    """Une réponse pageCreate réussie existe mais la page n'est pas enregistrée (lier pas lancé ou interrompu)."""
    if etat.get("page", {}).get("id"):
        return None
    creee = dossier / "page_cadeau_creee.json"
    if not creee.exists():
        return None
    try:
        rep = creuser(lire_json(creee), "pageCreate")
    except Erreur:
        return None
    page = rep.get("page") if isinstance(rep, dict) else None
    return page if page and page.get("id") else None


def cmd_completer(a):
    dossier = Path(a.dossier).resolve()
    chemin_etat = dossier / "page_cadeau.json"
    etat = lire_json(chemin_etat)
    orpheline = page_deja_creee(dossier, etat)
    if orpheline:
        raise Erreur(f"une page a déjà été créée ({orpheline['id']}, {orpheline.get('handle')}) d’après page_cadeau_creee.json, "
                     f"mais elle n’est pas enregistrée : lancer d’abord « lier {a.dossier} --page {dossier / 'page_cadeau_creee.json'} » "
                     "(sinon une 2e page serait créée). Si cette page a été supprimée dans Shopify, renommer page_cadeau_creee.json.")
    roles = {f["role"]: f for f in etat.get("fichiers", [])}
    connus = {x["gid"]: x.get("role") for x in etat.get("envoyes", [])}
    erreurs, gids, vus, en_attente = [], {}, set(), False

    if a.etat_fichiers:
        noeuds = creuser(lire_json(a.etat_fichiers), "nodes")
        if not isinstance(noeuds, list):
            raise Erreur("réponse EtatFichiers inattendue (liste « nodes » absente)")
        for n in noeuds:
            if not n:
                erreurs.append("un identifiant de fichier est introuvable chez Shopify (nœud null)")
                continue
            statut = n.get("fileStatus")
            role = connus.get(n.get("id")) or role_du_noeud(n)
            noter_envoye(etat, n.get("id"), role, statut)
            if role not in roles:
                if statut not in (None, "READY"):
                    # rôle encore inconnu : un fichier générique en traitement n'a ni url ni type MIME
                    en_attente = True
                    erreurs.append(f"fichier {n.get('id')} : statut {statut} — "
                                   + ("échec du traitement Shopify" if statut == "FAILED" else "pas encore prêt, relancer EtatFichiers dans 10 secondes"))
                else:
                    dire(f"  (fichier {n.get('id')} ignoré : rôle {role or 'inconnu'})")
                continue
            vus.add(role)
            if role in gids:
                erreurs.append(f"deux fichiers pour le rôle {role} : garder le bon avec --gid {role}=…")
                continue
            if statut != "READY":
                if statut == "FAILED":
                    erreurs.append(f"{role} : échec du traitement Shopify {json.dumps(n.get('fileErrors'), ensure_ascii=False)} "
                                   "— refaire l’envoi (preparer --refaire, PAGE-CADEAU.md §4.5)")
                else:
                    erreurs.append(f"{role} : statut {statut} — pas encore prêt, relancer EtatFichiers dans 10 secondes")
                continue
            f = roles[role]
            if role == "video":
                f["hauteur_max_mp4"] = controler_video(n, f, erreurs)
                f["duree_shopify_s"] = round(n["duration"] / 1000, 2) if n.get("duration") is not None else None
            elif role in ("audio", "pdf_paroles") and n.get("originalFileSize") not in (None, ""):
                if str(n["originalFileSize"]) != f["fileSize"]:
                    erreurs.append(f"{role} : {n['originalFileSize']} octets chez Shopify, {f['fileSize']} en local")
            gids[role] = n["id"]
    for paire in a.gid or []:
        role, _, gid = paire.partition("=")
        if role not in roles or not gid.startswith("gid://shopify/"):
            raise Erreur(f"--gid {paire} : attendu rôle=gid://shopify/… avec rôle parmi {', '.join(roles)}")
        gids[role] = gid
    repris_en_ligne = set()
    if a.memes_fichiers:  # correction de texte seulement : on garde les fichiers déjà validés (jamais un fichier en échec)
        anciens = etat.get("anciens_fichiers", [])
        for role in roles:
            if role not in gids:
                dernier = next((x for x in reversed(anciens) if x["role"] == role and x.get("reutilisable", True)), None)
                if dernier:
                    gids[role] = dernier["gid"]
                    repris_en_ligne.add(role)
    for role in roles:
        if role not in gids and role not in vus and not en_attente:
            erreurs.append(f"{role} : aucun fichier Shopify trouvé")
    if erreurs:
        ecrire_json(chemin_etat, etat)  # garde les identifiants vus (nettoyage des fichiers en échec)
        raise Erreur("page NON prête :\n  - " + "\n  - ".join(erreurs))
    # Un fichier utilisé par la page ne doit jamais être dans la liste « à supprimer »
    en_usage = set(gids.values())
    if "anciens_fichiers" in etat:
        etat["anciens_fichiers"] = [x for x in etat["anciens_fichiers"] if x["gid"] not in en_usage]

    textes = etat["textes"]
    langue = etat.get("langue") or "fr"
    mf = [{"namespace": "seo", "key": "hidden", "type": "number_integer", "value": "1"},
          {"namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": titre_seo(langue)},
          {"namespace": "global", "key": "description_tag", "type": "single_line_text_field",
           "value": description_seo(langue)}]
    for cle, typ in (("destinataire", "single_line_text_field"), ("de_la_part", "single_line_text_field"),
                     ("email_remerciement", "single_line_text_field"), ("titre", "single_line_text_field"),
                     ("message", "multi_line_text_field"), ("paroles", "multi_line_text_field")):
        if textes.get(cle):  # Shopify refuse les valeurs vides : un champ absent = pas affiché
            mf.append({"namespace": "tadasong", "key": cle, "type": typ, "value": textes[cle]})
    if etat.get("commande"):
        mf.append({"namespace": "tadasong", "key": "commande", "type": "single_line_text_field", "value": etat["commande"]})
    if langue != "fr":       # langue de la page (= de la chanson) ; absent = français, comme avant
        mf.append({"namespace": "tadasong", "key": "langue", "type": "single_line_text_field", "value": langue})
    for role in ("video", "audio", "pdf_paroles", "poster"):
        if role in gids:
            mf.append({"namespace": "tadasong", "key": role, "type": "file_reference", "value": gids[role]})
            roles[role]["gid"] = gids[role]
    page = {"title": etat["titre_page"], "handle": etat["handle"], "templateSuffix": "cadeau", "isPublished": True,
            "body": "", "metafields": mf}
    if len(mf) > 25:
        raise Erreur("plus de 25 métachamps : trop pour un seul appel")
    etat["variables"]["CreerPageCadeau"] = {"page": page}
    etat["variables"]["EtatFichiers"] = {"ids": list(gids.values())}
    deja = etat.get("page", {}).get("id")
    cles = [m["key"] for m in mf if m["namespace"] == "tadasong"]
    a_retirer = [c for c in etat.get("cles_en_ligne", []) if c not in cles]
    etat["cles_en_ligne"] = cles
    if deja:  # page déjà en ligne (preparer --refaire) : on la met à jour, même adresse
        etat["variables"]["CompleterPageCadeau"] = {"id": deja, "page": {"templateSuffix": "cadeau", "metafields": mf}}
        if a_retirer:  # pageUpdate n'efface pas un champ qu'on n'envoie plus
            etat["variables"]["RetirerChampsPage"] = {"champs": [{"ownerId": deja, "namespace": "tadasong", "key": c}
                                                                 for c in a_retirer]}
    etat.setdefault("journal", []).append({"etape": "completer (fichiers READY)", "le": maintenant()})
    ecrire_json(chemin_etat, etat)
    v = roles.get("video")
    if v and "video" in repris_en_ligne:
        dire(f"Vidéo : fichier déjà en ligne repris ({gids['video']}), sa durée a été contrôlée à sa 1re mise en ligne.")
    elif v and v.get("duree_shopify_s") is not None:
        dire(f"Vidéo prête : {v.get('duree_shopify_s')} s chez Shopify (local {v.get('duree_s')} s), MP4 jusqu’à {v.get('hauteur_max_mp4')}p")
    if deja:
        dire(f"Fichiers prêts : {', '.join(gids)}. La page existe déjà : mutation CompleterPageCadeau (pageUpdate) avec "
             "les variables ci-dessous, puis VerifierPageCadeau et « verifier ». Fichiers remplacés : à supprimer "
             "ensuite avec « nettoyer --anciens-seulement » (PAGE-CADEAU.md §4.4).")
        print(json.dumps(etat["variables"]["CompleterPageCadeau"], ensure_ascii=False, indent=2))
        if a_retirer:
            dire(f"Champs à retirer de la page ({', '.join(a_retirer)}) : mutation RetirerChampsPage avec "
                 "variables.RetirerChampsPage de page_cadeau.json (PAGE-CADEAU.md §4.3).")
        return
    dire(f"Fichiers prêts : {', '.join(gids)}. Étape suivante : mutation CreerPageCadeau avec les variables ci-dessous, "
         f"réponse à enregistrer dans {dossier / 'page_cadeau_creee.json'}")
    print(json.dumps(etat["variables"]["CreerPageCadeau"], ensure_ascii=False, indent=2))


# --------------------------------------------------------------------------
# 4. lier
# --------------------------------------------------------------------------
def chansons_de_la_commande(dossier, commande_gid):
    """Les dossiers de chanson de la même commande (1001, 1001-2…), triés, avec leur page_cadeau.json s'il existe."""
    res = []
    for d in sorted((p for p in dossier.parent.iterdir() if p.is_dir()), key=lambda p: (len(p.name), p.name)):
        try:
            b = json.loads((d / "brief.json").read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            continue
        if not commande_gid or b.get("commande_gid") != commande_gid:
            continue
        try:
            e = json.loads((d / "page_cadeau.json").read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            e = {}
        res.append((d, b, e))
    return res


def variables_lien(dossier, etat):
    """Variables de LierPageACommande, recalculées à partir de TOUTES les chansons de la commande (dossiers frères).
    - page_cadeau (URL) : la page de la 1re chanson qui en a une (lien de secours ; en plan B, Mechanic ne le lit
      que si la commande ne contient qu'une chanson) ;
    - pages_cadeau (JSON) : TOUJOURS, une adresse par _commande_id (commande_id_quiz), même pour une seule chanson.
    Renvoie (variables, chansons sans page)."""
    gid = etat["commande_gid"]
    chansons = chansons_de_la_commande(dossier, gid)
    avec_page = [(d, b, e) for d, b, e in chansons if e.get("page", {}).get("url")]
    if not avec_page:
        raise Erreur("aucune page enregistrée pour cette commande (lancer « lier » d’abord)")
    carte, sans_id = {}, []
    for d, b, e in avec_page:
        cle = str(b.get("commande_id_quiz") or e.get("commande_id_quiz") or "").strip()
        if not cle:
            sans_id.append(d.name)
            continue
        if cle in carte and carte[cle] != e["page"]["url"]:
            raise Erreur(f"deux pages pour la même chanson « {cle} » ({d.name}) : vérifier commande_id_quiz dans les brief.json")
        carte[cle] = e["page"]["url"]
    if sans_id and len(chansons) > 1:
        raise Erreur(f"dossier(s) {', '.join(sans_id)} : commande_id_quiz absent de brief.json (le _commande_id de la ligne), "
                     "indispensable quand une commande a plusieurs chansons")
    mf = [{"ownerId": gid, "namespace": "tadasong", "key": "page_cadeau", "type": "url", "value": avec_page[0][2]["page"]["url"]}]
    if carte:
        mf.append({"ownerId": gid, "namespace": "tadasong", "key": "pages_cadeau", "type": "json",
                   "value": json.dumps(carte, ensure_ascii=False, separators=(",", ":"))})
    sans_page = [d.name for d, b, e in chansons if not e.get("page", {}).get("url")]
    return {"id": gid, "metafields": mf}, sans_page


def avertir_chansons_sans_page(sans_page):
    if sans_page:
        dire(f"  ! commande à plusieurs chansons : {', '.join(sans_page)} n’a pas encore sa page. Attendre sa page avant "
             "LivrerCommande (SKILL §9) : la commande n’est marquée « livre » et exécutée qu’une fois TOUTES ses "
             "chansons livrées. « verifier » (ou « lier ») recalcule les liens de toutes les chansons.")


def cmd_lier(a):
    dossier = Path(a.dossier).resolve()
    chemin_etat = dossier / "page_cadeau.json"
    etat = lire_json(chemin_etat)
    brief_path = dossier / "brief.json"
    brief = lire_json(brief_path)
    if a.page:
        rep = creuser(lire_json(a.page), "pageCreate")
        if isinstance(rep, dict) and rep.get("userErrors"):
            raise Erreur("pageCreate a renvoyé des erreurs : " + json.dumps(rep["userErrors"], ensure_ascii=False))
        page = rep.get("page") if isinstance(rep, dict) else None
        if not page or not page.get("id"):
            raise Erreur("réponse pageCreate sans page (id absent)")
    else:
        if not (a.page_id and a.handle):
            raise Erreur("donner --page <réponse pageCreate> ou bien --page-id et --handle")
        page = {"id": a.page_id, "handle": a.handle}
    if not str(page["id"]).startswith("gid://shopify/Page/") or not page.get("handle"):
        raise Erreur(f"identifiant ou adresse de page inattendus : {page.get('id')} / {page.get('handle')}")

    # 1) Enregistrer la page AVANT tout contrôle : elle existe chez Shopify, il ne faut jamais en créer une 2e.
    url = f"{etat['domaine']}{prefixe_page(etat.get('langue') or 'fr')}/pages/{page['handle']}"
    deja = etat.get("page", {})
    etat["page"] = {"id": page["id"], "handle": page["handle"], "url": url,
                    "cree_le": deja.get("cree_le") if deja.get("id") == page["id"] else maintenant()}
    etat["url"] = url
    etat.setdefault("variables", {})["VerifierPageCadeau"] = {"id": page["id"]}
    etat.setdefault("journal", []).append({"etape": "page enregistrée", "le": maintenant()})
    ecrire_json(chemin_etat, etat)
    brief["page_cadeau"] = {"id": page["id"], "handle": page["handle"], "url": url, "cree_le": etat["page"]["cree_le"]}
    ecrire_json(brief_path, brief)
    reprise = f"lier {a.dossier} --page-id {page['id']} --handle {page['handle']}"

    # 2) Contrôles de la page renvoyée par pageCreate
    pbs = []
    if page["handle"] != etat["handle"]:
        if not page["handle"].startswith("cadeau-") or etat["code"] not in page["handle"]:
            raise Erreur(f"adresse renvoyée inattendue ({page['handle']}, sans le code secret {etat['code']}) : page enregistrée, "
                         "à vérifier dans l’admin (Boutique en ligne → Pages) avant d’aller plus loin")
        pbs.append(f"adresse différente de celle prévue ({page['handle']} au lieu de {etat['handle']}) : "
                   "c’est l’adresse renvoyée par Shopify qui compte")
    a_corriger = {}
    if "templateSuffix" in page and page["templateSuffix"] != "cadeau":
        a_corriger["templateSuffix"] = "cadeau"
    if "seoHidden" in page and (page["seoHidden"] or {}).get("value") != "1":
        a_corriger["metafields"] = [{"namespace": "seo", "key": "hidden", "type": "number_integer", "value": "1"}]
    if a_corriger:
        etat["variables"]["CompleterPageCadeau"] = {"id": page["id"], "page": a_corriger}
        ecrire_json(chemin_etat, etat)
        print(json.dumps(etat["variables"]["CompleterPageCadeau"], ensure_ascii=False, indent=2))
        quoi = []
        if "templateSuffix" in a_corriger:
            quoi.append(f"modèle « {page['templateSuffix']} » au lieu de « cadeau » (si le thème publié n’a pas ce modèle : "
                        "publier d’abord le thème sur mesure, PAGE-CADEAU.md §2.3)")
        if "metafields" in a_corriger:
            quoi.append("seo.hidden absent : la page pourrait apparaître dans le plan du site et la recherche")
        raise Erreur(f"page enregistrée ({page['id']}) mais à corriger : {' ; '.join(quoi)}. Lancer CompleterPageCadeau avec les "
                     f"variables ci-dessus, puis « {reprise} ».")
    if "isPublished" in page and not page["isPublished"]:
        pbs.append("page non publiée : le destinataire verrait une erreur 404")

    # 3) La commande : relue dans brief.json (corrigé entre-temps, peut-être)
    try:
        commande_gid, commande_id_quiz = brief_commande(brief)
    except Erreur as e:
        raise Erreur(f"page enregistrée ({page['id']}), mais {e} Corriger brief.json, puis « {reprise} ».")
    etat["commande_gid"], etat["commande_id_quiz"] = commande_gid, commande_id_quiz
    ecrire_json(chemin_etat, etat)

    # 4) Liens sur la commande (toutes les chansons)
    variables, sans_page = variables_lien(dossier, etat)
    etat["variables"]["LierPageACommande"] = variables
    etat["journal"].append({"etape": "page créée et liée (variables)", "le": maintenant()})
    ecrire_json(chemin_etat, etat)

    for p in pbs:
        dire(f"  ! {p}")
    avertir_chansons_sans_page(sans_page)
    dire(f"Page créée : {url}")
    dire(f"Étape suivante : requête VerifierPageCadeau avec {{\"id\": \"{page['id']}\"}}, réponse dans "
         f"{dossier / 'page_cadeau_verif.json'}, puis : page_cadeau.py verifier. "
         "Pour mémoire, les variables id et metafields ci-dessous : NE RIEN LANCER maintenant. « verifier » les "
         "recalcule, et elles servent à la mutation LivrerCommande à la fin de la livraison (SKILL §9.4) :")
    print(json.dumps(variables, ensure_ascii=False, indent=2))


# --------------------------------------------------------------------------
# 5. verifier
# --------------------------------------------------------------------------
def cmd_verifier(a):
    dossier = Path(a.dossier).resolve()
    chemin_etat = dossier / "page_cadeau.json"
    etat = lire_json(chemin_etat)
    if not etat.get("page", {}).get("id"):
        raise Erreur("page non enregistrée : lancer d’abord « lier » (--page <réponse pageCreate>, ou --page-id et --handle)")
    creer = (etat.get("variables") or {}).get("CreerPageCadeau")
    if not creer:
        raise Erreur("variables de la page absentes (preparer relancé ?) : relancer « completer » (avec --memes-fichiers "
                     "si les fichiers n’ont pas changé), puis CompleterPageCadeau si besoin, puis « verifier »")
    page = creuser(lire_json(a.verif), "page")
    if not isinstance(page, dict) or not page.get("id"):
        raise Erreur("réponse VerifierPageCadeau sans page : mauvais identifiant ou page supprimée")
    erreurs = []
    if page.get("id") != etat["page"]["id"]:
        erreurs.append(f"page lue {page.get('id')} ≠ page enregistrée {etat['page']['id']}")
    if page.get("templateSuffix") != "cadeau":
        erreurs.append(f"modèle « {page.get('templateSuffix')} » au lieu de « cadeau »")
    if not page.get("isPublished"):
        erreurs.append("page non publiée")
    if (page.get("seoHidden") or {}).get("value") != "1":
        erreurs.append("seo.hidden ≠ 1 (page visible dans le plan du site / la recherche)")
    if "titreSeo" in page and (page["titreSeo"] or {}).get("value") != titre_seo(etat.get("langue") or "fr"):
        erreurs.append("titre d’onglet (global.title_tag) absent ou différent : le titre de la page s’afficherait dans WhatsApp")
    if page.get("handle") != etat["page"].get("handle"):
        erreurs.append(f"adresse {page.get('handle')} ≠ {etat['page'].get('handle')}")
    lus = {n["key"]: n for n in (page.get("metafields") or {}).get("nodes", [])}
    attendus = {m["key"]: m for m in creer["page"]["metafields"] if m["namespace"] == "tadasong"}
    for cle, m in attendus.items():
        n = lus.get(cle)
        if not n:
            erreurs.append(f"métachamp tadasong.{cle} absent")
            continue
        if m["type"] == "file_reference":
            ref = n.get("reference") or {}
            if n.get("value") != m["value"]:
                erreurs.append(f"tadasong.{cle} pointe vers {n.get('value')} au lieu de {m['value']}")
            if ref.get("fileStatus") not in (None, "READY"):
                erreurs.append(f"tadasong.{cle} : fichier {ref.get('fileStatus')}")
            if cle == "video":
                f = next((f for f in etat["fichiers"] if f["role"] == "video"), {})
                controler_video(ref, f, erreurs)
        elif n.get("value") != m["value"]:
            erreurs.append(f"tadasong.{cle} différent de la valeur prévue")
    for cle in lus:
        if cle not in attendus:
            erreurs.append(f"métachamp en trop : tadasong.{cle} (à supprimer s’il ne doit pas s’afficher, RetirerChampsPage)")
    if erreurs:
        raise Erreur("vérification ÉCHOUÉE :\n  - " + "\n  - ".join(erreurs))

    # Liens sur la commande recalculés : une autre chanson de la commande a peut-être eu sa page depuis « lier ».
    if not GID_COMMANDE.match(etat.get("commande_gid") or ""):
        raise Erreur(f"commande_gid invalide dans page_cadeau.json : corriger brief.json puis "
                     f"« lier {a.dossier} --page-id {etat['page']['id']} --handle {etat['page']['handle']} »")
    variables, sans_page = variables_lien(dossier, etat)
    etat["variables"]["LierPageACommande"] = variables
    etat.setdefault("journal", []).append({"etape": "page vérifiée (API)", "le": maintenant()})
    ecrire_json(chemin_etat, etat)
    t = etat["textes"]
    url = etat["page"]["url"]
    dire("Vérification API : OK (modèle cadeau, publiée, masquée des moteurs, données et fichiers en place).")
    dire("À regarder à l’œil par le fondateur (connecté à l’admin) :")
    dire(f"  adresse de la page (thème sur mesure publié le 03/10/2026) : {url}")
    dire("  1. le rideau s’ouvre, « Ta-da ! », prénom : " + t["destinataire"])
    duree = next((f.get("duree_s") for f in etat["fichiers"] if f["role"] == "video"), None)
    dire("  2. la vidéo (ou la chanson) se lit JUSQU’À LA FIN" + (f" (≈ {duree} s)" if duree else ""))
    dire("  3. « Remercier » : " + (f"ouvre un email à {masquer(t['email_remerciement'])}" if t.get("email_remerciement")
                                    else "pas de bouton email (pas d’accord, cadeau anonyme ou aucun nom « De la part de »)"))
    dire("  4. le mot, la signature (" + (t["de_la_part"] or "aucune") + "), les paroles, les téléchargements")
    if sans_page:
        avertir_chansons_sans_page(sans_page)
        dire("Puis, une fois TOUTES les pages de la commande créées et vérifiées : emails de chaque chanson "
             "(email_resend.py : cadeau / cadeau-parti / tada), et mutation LivrerCommande (relancer « verifier » sur la "
             "dernière chanson pour avoir les variables id et metafields complètes) (SKILL §9).")
    else:
        dire("Puis, après le « c’est bon » du fondateur : emails (email_resend.py : cadeau / cadeau-parti si envoi direct, "
             f"puis tada), et mutation LivrerCommande : variables id et metafields ci-dessous (liens de toutes les chansons), "
             f"+ exécution + étiquettes livre et « {ETIQUETTE} » (SKILL §9).")
    print(json.dumps(variables, ensure_ascii=False, indent=2))


# --------------------------------------------------------------------------
# Corriger l'envoi cadeau : adresse, date, mot, prénom (canal Resend ; plan B Mechanic)
# --------------------------------------------------------------------------
def libelle_envoi(texte, fuseau=None):
    """« 2026-12-31 08:00 » (heure de Paris) -> « Jeudi 31 décembre 2026 à 08:00 (Europe/Paris) – 2026-12-31T08:00:00+01:00 »,
    le format du questionnaire (partie après « – » : date ISO lue par email_resend.py et, en plan B, par Mechanic).
    fuseau (--fuseau America/New_York) : la date est lue à l'heure de ce fuseau (client hors d'Europe), noté entre
    parenthèses ; l'email « Ta-da ! » l'affiche alors dans ce fuseau."""
    zone = FUSEAU
    if fuseau:
        if not le.fuseau_valide(fuseau):
            raise Erreur(f"fuseau « {fuseau} » inconnu : nom IANA attendu, ex. America/New_York, Europe/London")
        zone = ZoneInfo(fuseau)
    t = texte.strip().replace("T", " ")
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2}) (\d{1,2})[:h](\d{2})$", t) or None
    if m:
        a_, mo, j, h, mi = map(int, m.groups())
    else:
        m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4}) (\d{1,2})[:h](\d{2})$", t)
        if not m:
            raise Erreur(f"date « {texte} » illisible : écrire AAAA-MM-JJ HH:MM (heure de Paris), ex. 2026-12-31 08:00")
        j, mo, a_, h, mi = map(int, m.groups())
    try:
        d = datetime(a_, mo, j, h, mi, tzinfo=zone)
    except ValueError:
        raise Erreur(f"date « {texte} » impossible")
    iso = d.isoformat()
    return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]} {d.year} à {d:%H:%M} ({zone.key}) – {iso}", d


def canal_cadeau():
    """Qui envoie l'email cadeau : pipeline/emails/config.json → canal_cadeau (« resend » par défaut, TADASONG.md §13)."""
    try:
        c = json.loads((Path(__file__).resolve().parent / "emails" / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "resend"
    return c.get("canal_cadeau") if c.get("canal_cadeau") in ("resend", "mechanic") else "resend"


# Resend ne programme pas à plus de 30 jours : même marge que pipeline/email_resend.py (MAX_AVANCE = 30 j − 1 h)
AVANCE_MAX_RESEND = timedelta(days=30) - timedelta(hours=1)


def date_claire(d):
    d = d.astimezone(FUSEAU)
    return f"{JOURS[d.weekday()].lower()} {d.day} {MOIS[d.month - 1]} {d.year} à {d:%H:%M}"


def consignes_resend(a, dossier, corr, brief):
    """Canal Resend : ce qu'il faut lancer avec pipeline/email_resend.py, d'après le journal des emails de la chanson,
    la nouvelle date (30 jours au plus chez Resend) et l'étape de la chanson (déjà livrée ou non)."""
    try:
        emails = json.loads((dossier / "emails" / "journal.json").read_text(encoding="utf-8")).get("emails", [])
    except (OSError, ValueError):
        emails = []
    emails = [e for e in emails if not e.get("test")]
    e4 = [e for e in emails if e.get("modele") == "cadeau"]
    v4 = max([int(e.get("version", 1)) for e in e4] or [0]) + 1
    v5 = max([int(e.get("version", 1)) for e in emails if e.get("modele") == "cadeau-parti"] or [0]) + 1
    cmd, d = "python3 pipeline/email_resend.py", a.dossier
    eti = '--etiquettes "<étiquettes de la commande>"'
    statut = e4[-1].get("statut") if e4 else None
    contenu = any(k in corr for k in ("Cadeau – email", "Cadeau – message", "Cadeau – destinataire"))
    livre = brief.get("etape") == "livre" or bool(brief.get("livre_le"))
    quand = None
    try:
        iso = (brief.get("cadeau") or {}).get("envoi_iso")
        quand = datetime.fromisoformat(iso) if iso else None
    except ValueError:
        quand = None
    trop_loin = bool(quand and not a.des_que_pret and quand > instant() + AVANCE_MAX_RESEND)
    des_le = date_claire(quand - AVANCE_MAX_RESEND) if trop_loin else ""
    a_programmer = (f"  → ChangerEtape : « cadeau-a-programmer » au lieu de « cadeau-programme » (règle des étiquettes "
                    f"cadeau, SKILL §1), puis lors d’un passage à partir du {des_le} : {cmd} schedule {d} cadeau --le auto "
                    f"--version {v4} {eti}, puis {cmd} schedule {d} cadeau-parti --le auto --version {v5} {eti}")
    prevenir = ("L’acheteur a reçu l’ancienne date dans l’email « Ta-da ! » : c’est la personne qui lui confirme le "
                "changement en répondant à son email (rien n’est renvoyé automatiquement).")
    if statut is None or statut == "echec":
        if not livre:
            return ["Email cadeau (E4) pas encore programmé et chanson pas encore livrée : rien à changer chez Resend. "
                    "La livraison (SKILL §9.3) utilisera ces nouvelles valeurs de brief.json."]
        if a.des_que_pret:
            l = [f"Chanson déjà livrée, E4 pas encore parti : envoi immédiat (d’abord --dry-run) : "
                 f"{cmd} send {d} cadeau --version {v4} {eti}   (pas d’E5) ; puis étiquettes cadeau selon SKILL §1."]
        elif trop_loin:
            l = [f"Chanson déjà livrée, E4 pas encore programmé (« cadeau-a-programmer ») et la date est encore à plus de "
                 f"30 jours : rien à lancer. À programmer lors d’un passage à partir du {des_le} "
                 f"(schedule … cadeau --le auto --version {v4}, SKILL §9.5)."]
        else:
            l = [f"Chanson déjà livrée, E4 pas encore programmé : la nouvelle date est à 30 jours ou moins, on le programme "
                 f"maintenant (d’abord --dry-run) :",
                 f"  1. {cmd} schedule {d} cadeau --le auto --version {v4} {eti}",
                 f"  2. {cmd} schedule {d} cadeau-parti --le auto --version {v5} {eti}",
                 "  3. ChangerEtape : « cadeau-programme » au lieu de « cadeau-a-programmer » (règle des étiquettes cadeau, SKILL §1)"]
        return l + [prevenir]
    if statut == "en_cours":
        return [f"E4 v{e4[-1].get('version')} : envoi interrompu au dernier passage. Relancer d’abord la même commande "
                f"(même requête, sans doublon), puis relancer corriger-envoi."]
    if statut == "envoye":
        return [f"E4 déjà parti ({e4[-1].get('maj_le')}) : la correction ne le renvoie pas. Si l’email a rebondi "
                f"(« status » : bounced ou failed) et que la personne accepte un nouvel envoi à la nouvelle adresse : "
                f"{cmd} send {d} cadeau --version {v4} {eti} (d’abord --dry-run ; la commande ne doit pas encore porter "
                f"« cadeau-envoye », SKILL §9.5)."]
    if statut == "annule":
        if trop_loin:
            return [f"E4 annulé (définitif). Si le cadeau n’est plus annulé : la date est à plus de 30 jours, à programmer "
                    f"lors d’un passage à partir du {des_le} : {cmd} schedule {d} cadeau --le auto --version {v4} {eti} "
                    f"(étiquette « cadeau-a-programmer » en attendant)."]
        nouveau = (f"{cmd} send {d} cadeau --version {v4} {eti}" if a.des_que_pret
                   else f"{cmd} schedule {d} cadeau --le auto --version {v4} {eti}")
        return [f"E4 annulé (définitif) : nouvel envoi avec une nouvelle version, si le cadeau n’est plus annulé : {nouveau}"]
    # statut « programme »
    if contenu or a.des_que_pret or trop_loin:
        pourquoi = ("son contenu (adresse, mot ou prénom) ou son heure change : un email programmé ne peut changer que de date"
                    if (contenu or a.des_que_pret) else
                    "la nouvelle date est à plus de 30 jours : Resend ne peut pas la reprogrammer si loin "
                    "(« reschedule » refuserait, code 3)")
        l = [f"E4 est programmé et {pourquoi}. Après « oui » de la personne, dans l’ordre (d’abord --dry-run pour les envois) :",
             f"  1. {cmd} cancel {d} cadeau --oui                (annule aussi E5 « cadeau parti »)"]
        if a.des_que_pret:
            l.append(f"  2. {cmd} send {d} cadeau --version {v4} {eti}   (part tout de suite ; pas d’E5)")
        elif trop_loin:
            l.append("  2." + a_programmer[3:])
        else:
            l.append(f"  2. {cmd} schedule {d} cadeau --le auto --version {v4} {eti}")
            l.append(f"  3. {cmd} schedule {d} cadeau-parti --le auto --version {v5} {eti}")
        return l + ([prevenir] if livre else [])
    return [f"Seule la date change : {cmd} reschedule {d} cadeau --le auto   (E5 suit à la même heure ; clé « gestion » "
            f"nécessaire, sinon le script donne la marche à suivre dans resend.com)"] + ([prevenir] if livre else [])


def cmd_corriger_envoi(a):
    dossier = Path(a.dossier).resolve()
    brief_path = dossier / "brief.json"
    brief = lire_json(brief_path)
    canal = canal_cadeau()
    if canal == "mechanic":
        if not a.commande_lue:
            raise Erreur("config.json → canal_cadeau = « mechanic » (plan B) : --commande-lue obligatoire (réponse "
                         "LienCadeauCommande, PAGE-CADEAU.md §4.6)")
        commande_gid, chanson = brief_commande(brief)
        if not chanson:
            raise Erreur("brief.json : commande_id_quiz absent (le _commande_id de la ligne) : Mechanic ne saurait pas à "
                         "quel cadeau appliquer la correction")
    else:
        commande_gid, chanson = str(brief.get("commande_gid") or ""), str(brief.get("commande_id_quiz") or dossier.name)
    corr = {}
    if a.email is not None:
        email = propre(a.email)
        if len(email) > 254 or not EMAIL_MECHANIC.match(email):
            raise Erreur(f"adresse « {email} » refusée (format invalide)")
        corr["Cadeau – email"] = email
    if a.date and a.des_que_pret:
        raise Erreur("donner --date OU --des-que-pret, pas les deux")
    if a.fuseau and not a.date:
        raise Erreur("--fuseau va avec --date (fuseau de l'heure donnée)")
    if a.date:
        corr["Cadeau – envoi le"], quand = libelle_envoi(a.date, a.fuseau)
        if quand <= instant():
            dire("  ! date déjà passée : " + ("l’email partira au prochain passage de Mechanic (10 min), si la commande "
                                              "est « livre »" if canal == "mechanic" else
                                              "Resend refusera de programmer : utiliser --des-que-pret (envoi immédiat)"))
    if a.des_que_pret:
        corr["Cadeau – envoi le"] = "Dès que c’est prêt (correction)"
    if a.sans_message:
        corr["Cadeau – message"] = ""
    elif a.message is not None:
        message = propre(a.message.replace("\\n", "\n"), multiligne=True)
        if len(message) > LIMITES["message"]:
            raise Erreur(f"mot de {len(message)} caractères (maximum {LIMITES['message']})")
        corr["Cadeau – message"] = message
    if a.destinataire is not None:
        prenom = propre(a.destinataire)
        if not prenom or len(prenom) > LIMITES["destinataire"]:
            raise Erreur("prénom du destinataire vide ou trop long")
        corr["Cadeau – destinataire"] = prenom
    if not corr:
        raise Erreur("rien à corriger : --email, --date / --des-que-pret, --message / --sans-message, --destinataire")

    variables, reservations = None, []
    if canal == "mechanic":
        # Corrections déjà présentes sur la commande (autres chansons) : on les garde.
        lue = creuser(lire_json(a.commande_lue), "order")
        if not isinstance(lue, dict) or lue.get("id") != commande_gid:
            raise Erreur(f"--commande-lue : réponse LienCadeauCommande d’une autre commande ({(lue or {}).get('id')}) "
                         f"ou vide ; attendu {commande_gid}")
        mfs = {n["key"]: n.get("value") for n in (lue.get("metafields") or {}).get("nodes", [])}
        actuelles = {}
        if mfs.get("cadeau_corrections"):
            try:
                actuelles = json.loads(mfs["cadeau_corrections"])
            except json.JSONDecodeError:
                raise Erreur("le métachamp cadeau_corrections actuel n’est pas un JSON valide : le regarder dans l’admin avant d’écrire")
            if not isinstance(actuelles, dict):
                raise Erreur("le métachamp cadeau_corrections actuel n’est pas un objet JSON")
        reservations = sorted(k for k in mfs if k.startswith("cadeau_envoi"))
        entree = dict(actuelles.get(chanson) or {})
        entree.update(corr)
        actuelles[chanson] = entree
        valeur = json.dumps(actuelles, ensure_ascii=False, separators=(",", ":"))
        if len(valeur.encode("utf-8")) > 60000:
            raise Erreur("corrections trop longues pour un métachamp (64 Ko)")
        variables = {"id": commande_gid, "corrections": valeur}
    elif a.commande_lue:
        dire("  (canal « resend » : --commande-lue ignoré, aucune mutation Shopify n’est nécessaire)")

    # Trace dans brief.json ; le mot et le prénom servent aussi à la page cadeau
    cadeau = brief.setdefault("cadeau", {})
    if "Cadeau – email" in corr:
        cadeau["email"] = corr["Cadeau – email"]
    if "Cadeau – envoi le" in corr:
        cadeau["envoi_le"] = corr["Cadeau – envoi le"]
        iso = re.search(r"\d{4}-\d{2}-\d{2}T[\d:]+[+-]\d{2}:\d{2}", corr["Cadeau – envoi le"])
        cadeau["envoi_iso"] = iso.group(0) if iso else ""
    if "Cadeau – message" in corr:
        cadeau["message"] = corr["Cadeau – message"]
    if "Cadeau – destinataire" in corr:
        cadeau["destinataire"] = corr["Cadeau – destinataire"]
    brief.setdefault("corrections_envoi", []).append({"le": maintenant(), **{k: (masquer(v) if "email" in k else v)
                                                                          for k, v in corr.items()}})
    ecrire_json(brief_path, brief)

    dire(f"Correction de l’envoi cadeau de {brief.get('commande') or dossier.name} (chanson {chanson}) :")
    for k, v in corr.items():
        dire(f"  {k} → {masquer(v) if 'email' in k else (v or '(vide)')}")
    if reservations:
        dire(f"  ! réservation(s) Mechanic déjà présente(s) sur la commande ({', '.join(reservations)}) : la correction ne "
             "change pas un cadeau DÉJÀ parti ou en cours d’envoi. Pour renvoyer : MECHANIC-cadeau.md §8 « Renvoyer un cadeau ».")
    if "Cadeau – message" in corr and (dossier / "page_cadeau.json").exists():
        dire("  ! le mot s’affiche aussi sur la page cadeau : la corriger avec preparer --refaire puis completer "
             "--memes-fichiers (PAGE-CADEAU.md §4.3)")
    if canal == "mechanic":
        dire("Étape suivante : annoncer la correction au fondateur, puis mutation CorrigerEnvoiCadeau avec les variables "
             "ci-dessous (Mechanic l’applique au prochain passage).")
        print(json.dumps(variables, ensure_ascii=False, indent=2))
        return
    dire("brief.json mis à jour (canal « resend » : aucune mutation Shopify). Ensuite :")
    for ligne in consignes_resend(a, dossier, corr, brief):
        dire("  " + ligne)


# --------------------------------------------------------------------------
# Plus tard : nettoyer
# --------------------------------------------------------------------------
def cmd_nettoyer(a):
    dossier = Path(a.dossier).resolve()
    etat = lire_json(dossier / "page_cadeau.json")
    anciens = [x["gid"] for x in etat.get("anciens_fichiers", [])]
    if a.anciens_seulement:  # fichiers remplacés (nouveau clip…) ou d'un envoi en échec : la page reste
        if not anciens:
            raise Erreur("aucun ancien fichier à supprimer")
        variables = {"fileIds": anciens}
        etat.setdefault("variables", {})["SupprimerFichiers"] = variables
        ecrire_json(dossier / "page_cadeau.json", etat)
        dire(f"Suppression DÉFINITIVE de {len(anciens)} ancien(s) fichier(s) qui ne sont pas sur la page "
             "(remplacés ou en échec, PAGE-CADEAU.md §4.4 et §4.5) : seulement avec l’accord du fondateur, "
             "après avoir vérifié la page.")
        print(json.dumps(variables, ensure_ascii=False, indent=2))
        return
    if not etat.get("page", {}).get("id"):
        raise Erreur("aucune page créée pour ce dossier (pour les seuls fichiers déjà envoyés : --anciens-seulement)")
    fichiers = ([f["gid"] for f in etat.get("fichiers", []) if f.get("gid")] + anciens
                + [x["gid"] for x in etat.get("envoyes", []) if x.get("gid")])
    variables = {"pageId": etat["page"]["id"], "fileIds": list(dict.fromkeys(fichiers))}
    etat["variables"]["SupprimerPageCadeau"] = variables
    ecrire_json(dossier / "page_cadeau.json", etat)
    dire(f"Suppression DÉFINITIVE de {etat['page']['url']} et de {len(variables['fileIds'])} fichier(s) (PAGE-CADEAU.md §6) : "
         "seulement avec l’accord écrit du fondateur, une fois la durée de conservation passée. "
         "Vérifier d’abord que le cadeau est parti (étiquette cadeau-envoye) ou qu’il n’y avait pas d’envoi direct.")
    print(json.dumps(variables, ensure_ascii=False, indent=2))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Page cadeau privée Tadasong : variables des opérations Shopify")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("preparer", help="adresse secrète + fichiers à envoyer")
    p.add_argument("dossier")
    p.add_argument("--domaine", help=f"domaine principal de la boutique (défaut {DOMAINE_DEFAUT})")
    p.add_argument("--video"), p.add_argument("--audio"), p.add_argument("--pdf"), p.add_argument("--affiche")
    p.add_argument("--sans-audio", action="store_true", help="ne pas mettre le MP3 sur la page (packs vidéo)")
    p.add_argument("--nouveau-code", action="store_true", help="nouvelle adresse (seulement si la page n'existe pas)")
    p.add_argument("--refaire", action="store_true", help="repartir des fichiers alors que la page existe (même adresse)")
    p = sp.add_parser("enregistres", help="réponse de fileCreate : identifiants notés + variables EtatFichiers")
    p.add_argument("dossier")
    p.add_argument("--reponse", required=True, help="réponse de la mutation EnregistrerFichiers (JSON)")
    p = sp.add_parser("completer", help="contrôle des fichiers Shopify + variables pageCreate")
    p.add_argument("dossier")
    p.add_argument("--etat-fichiers", help="réponse de la requête EtatFichiers (JSON)")
    p.add_argument("--gid", action="append", help="rôle=gid://shopify/… (forcer un fichier)")
    p.add_argument("--memes-fichiers", action="store_true",
                   help="page déjà créée, textes corrigés : reprendre les fichiers déjà en ligne (sans nouvel envoi)")
    p = sp.add_parser("lier", help="enregistre et contrôle la page créée + variables du lien sur la commande")
    p.add_argument("dossier")
    p.add_argument("--page", help="réponse de la mutation CreerPageCadeau (JSON)")
    p.add_argument("--page-id"), p.add_argument("--handle")
    p = sp.add_parser("verifier", help="contrôle final (réponse de VerifierPageCadeau)")
    p.add_argument("dossier")
    p.add_argument("--verif", required=True)
    p = sp.add_parser("corriger-envoi", help="corriger l'adresse, la date ou le mot de l'envoi cadeau (brief.json + "
                                             "commandes email_resend.py ; plan B Mechanic : variables CorrigerEnvoiCadeau)")
    p.add_argument("dossier")
    p.add_argument("--commande-lue", help="plan B Mechanic seulement : réponse de la requête LienCadeauCommande (JSON), "
                                          "lue juste avant (inutile avec le canal « resend »)")
    p.add_argument("--email", help="nouvelle adresse du destinataire")
    p.add_argument("--date", help="nouvelle date d'envoi, heure de Paris : « AAAA-MM-JJ HH:MM »")
    p.add_argument("--fuseau", help="avec --date : fuseau IANA de cette heure (client hors d'Europe, ex. America/New_York ; "
                                    "défaut Europe/Paris)")
    p.add_argument("--des-que-pret", action="store_true", help="envoyer dès que c'est prêt (à la livraison, ou tout de suite si déjà livré)")
    p.add_argument("--message", help="nouveau mot (\\n pour un retour à la ligne)")
    p.add_argument("--sans-message", action="store_true", help="retirer le mot")
    p.add_argument("--destinataire", help="nouveau prénom du destinataire (dans l'email)")
    p = sp.add_parser("nettoyer", help="variables de suppression (fin de conservation)")
    p.add_argument("dossier")
    p.add_argument("--anciens-seulement", action="store_true",
                   help="seulement les fichiers remplacés ou en échec, la page reste")
    a = ap.parse_args(argv)
    try:
        {"preparer": cmd_preparer, "enregistres": cmd_enregistres, "completer": cmd_completer, "lier": cmd_lier,
         "verifier": cmd_verifier, "corriger-envoi": cmd_corriger_envoi, "nettoyer": cmd_nettoyer}[a.cmd](a)
    except Erreur as e:
        dire(f"ÉCHEC : {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
