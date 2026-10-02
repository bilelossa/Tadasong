"""Faux serveurs locaux (127.0.0.1) pour tester la routine cloud sans réseau, sans clé et sans Shopify réel.

FauxPont : imite le pont de l'Atelier (boutique/ROUTINE-CLOUD.md §3.5) ET la boutique Shopify derrière lui :
  GET /routine/v1/sante · POST /routine/v1/lire · POST /routine/v1/ecrire, liste blanche des clés, compareDigest
  (STALE_OBJECT, écriture atomique), réponses au format de RoutineLire / RoutineLireLeger / RoutineEcrire (§2.11).
  Sert aussi de faux CDN : GET /cdn/<nom> renvoie les octets donnés par pont.deposer(nom, octets).
  cle=None : mode « proxy » (le script ne doit envoyer AUCUN en-tête Authorization, sinon 400 en_tete_inattendu) ;
  cle="rtn1_…" : en-tête « Bearer <cle> » obligatoire (401 cle_invalide).
FauxProxyResend : imite le proxy d'Anthropic devant Resend. Il REFUSE toute requête qui porte déjà un en-tête
  Authorization (le script ne doit jamais en envoyer en mode proxy), puis ajoute la clé factice et relaie au faux
  Resend de pipeline/emails/tests/faux_resend.py. GET /domains répond comme Resend avec une clé « envoi seulement ».
Données 100 % fictives. Chaque requête est gardée dans .requetes (méthode, chemin, en-têtes, JSON).
"""
import hashlib
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BOUTIQUE = "gid://shopify/Shop/77000000001"
CLES_JSON = {"paroles", "routine", "dossier", *(f"dossier_{k}" for k in range(2, 10))}
TYPES = {**{k: "json" for k in CLES_JSON}, "paroles_journal": "multi_line_text_field",
         "fin_fenetre": "single_line_text_field"}


class _Serveur:
    def __init__(self):
        self.requetes = []
        self.verrou = threading.Lock()
        faux = self

        class Gestion(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def repondre(self, statut, corps, type_="application/json"):
                brut = corps if isinstance(corps, bytes) else json.dumps(corps, ensure_ascii=False).encode("utf-8")
                self.send_response(statut)
                self.send_header("Content-Type", type_)
                self.send_header("Content-Length", str(len(brut)))
                self.end_headers()
                self.wfile.write(brut)

            def traiter(self):
                n = int(self.headers.get("Content-Length") or 0)
                brut = self.rfile.read(n) if n else b""
                try:
                    donnees = json.loads(brut.decode("utf-8")) if brut else None
                except ValueError:
                    donnees = None
                q = {"methode": self.command, "chemin": self.path, "brut": brut, "json": donnees,
                     "en_tetes": {k.lower(): v for k, v in self.headers.items()}}
                with faux.verrou:
                    faux.requetes.append(q)
                statut, corps, type_ = faux.repondre_a(q)
                self.repondre(statut, corps, type_)

            do_GET = do_POST = do_PATCH = do_HEAD = traiter

        self.serveur = ThreadingHTTPServer(("127.0.0.1", 0), Gestion)
        self.url = f"http://127.0.0.1:{self.serveur.server_address[1]}"
        threading.Thread(target=self.serveur.serve_forever, daemon=True).start()

    def arreter(self):
        self.serveur.shutdown()
        self.serveur.server_close()


def empreinte(valeur, n):
    return hashlib.sha256(f"{n}|{valeur}".encode("utf-8")).hexdigest()[:24]


class FauxPont(_Serveur):
    def __init__(self, cle=None, taille_page=10):
        self.cle = cle
        self.taille_page = taille_page
        self.commandes = {}          # gid → commande fictive (+ « mf » : métachamps tadasong)
        self.boutique_mf = {}
        self.cdn = {}
        self.n = 0
        self.pannes = 0              # nombre de 503 à renvoyer avant de répondre normalement
        self.perdre_reponse = False  # écrit, puis répond 503 (réponse « perdue »)
        super().__init__()

    # ---- données fictives -------------------------------------------------------------------------------
    def ajouter_commande(self, numero, chansons, tags=("paroles-envoyees",), cree="2026-10-12T06:20:11Z"):
        gid = f"gid://shopify/Order/91000000{numero}"
        lignes = [{"id": f"gid://shopify/LineItem/{numero}{i}", "title": "Chanson personnalisée", "quantity": 1,
                   "variant": {"id": "gid://shopify/ProductVariant/1"},
                   "customAttributes": [{"key": "_commande_id", "value": c}, {"key": "_pack", "value": p}]}
                  for i, (c, p) in enumerate(chansons)]
        self.commandes[gid] = {"id": gid, "name": f"#{numero}", "createdAt": cree, "updatedAt": cree,
                               "displayFinancialStatus": "PAID", "displayFulfillmentStatus": "UNFULFILLED",
                               "cancelledAt": None, "closed": False, "tags": list(tags), "customAttributes": [],
                               "lignes": lignes, "mf": {}}
        return gid

    def ecrire_direct(self, gid, cle, valeur, type_="json"):
        """Écriture « par quelqu'un d'autre » (autre passage, Worker, Mac) : change le compareDigest."""
        self.n += 1
        v = valeur if isinstance(valeur, str) else json.dumps(valeur, ensure_ascii=False, separators=(",", ":"))
        mf = self.boutique_mf if gid == BOUTIQUE else self.commandes[gid]["mf"]
        mf[cle] = {"type": type_, "value": v, "digest": empreinte(v, self.n), "updatedAt": f"2026-10-12T07:{self.n % 60:02d}:00Z"}

    def valeur(self, gid, cle):
        m = (self.boutique_mf if gid == BOUTIQUE else self.commandes[gid]["mf"]).get(cle)
        if m is None:
            return None
        return json.loads(m["value"]) if m["type"] == "json" else m["value"]

    def deposer(self, nom, octets):
        self.cdn[nom] = octets
        return f"{self.url}/cdn/{nom}"

    def ecritures(self):
        return [q for q in self.requetes if q["chemin"] == "/routine/v1/ecrire"]

    # ---- réponses ---------------------------------------------------------------------------------------
    def repondre_a(self, q):
        if q["chemin"].startswith("/cdn/"):
            b = self.cdn.get(q["chemin"][5:])
            return (200, b, "audio/mpeg") if b is not None else (404, {"ok": False}, "application/json")
        auth = q["en_tetes"].get("authorization")
        if self.cle is None and auth is not None:
            return 400, {"ok": False, "code": "en_tete_inattendu"}, "application/json"
        if self.cle is not None and auth != f"Bearer {self.cle}":
            return 401, {"ok": False, "code": "cle_invalide" if auth else "cle_absente"}, "application/json"
        if self.pannes > 0:
            self.pannes -= 1
            return 503, {"ok": False, "code": "shopify_indisponible"}, "application/json"
        if q["methode"] == "GET" and q["chemin"] == "/routine/v1/sante":
            return 200, {"ok": True, "v": 1}, "application/json"
        if q["methode"] == "POST" and q["chemin"] == "/routine/v1/lire":
            return self.lire(q["json"] or {})
        if q["methode"] == "POST" and q["chemin"] == "/routine/v1/ecrire":
            return self.ecrire(q["json"] or {})
        return 404, {"ok": False, "code": "introuvable"}, "application/json"

    def _mf(self, c, cle, json_=False):
        m = c["mf"].get(cle)
        if m is None:
            return None
        if json_:
            return {"jsonValue": json.loads(m["value"]), "compareDigest": m["digest"]}
        return {"value": m["value"], "compareDigest": m["digest"]}

    def noeud(self, c, leger):
        if leger:
            return {"id": c["id"], "name": c["name"], "createdAt": c["createdAt"], "cancelledAt": c["cancelledAt"],
                    "tags": list(c["tags"]), "routine": self._mf(c, "routine", True), "atelier": self._mf(c, "atelier", True)}
        n = {k: c[k] for k in ("id", "name", "createdAt", "updatedAt", "displayFinancialStatus", "displayFulfillmentStatus",
                               "cancelledAt", "closed", "customAttributes")}
        n["tags"] = list(c["tags"])
        n["lineItems"] = {"nodes": json.loads(json.dumps(c["lignes"]))}
        n["finFenetre"] = self._mf(c, "fin_fenetre")
        n["paroles"] = self._mf(c, "paroles", True)
        n["journal"] = self._mf(c, "paroles_journal")
        n["dossiers"] = {"nodes": [{"key": k, "type": m["type"], "value": m["value"], "compareDigest": m["digest"],
                                    "updatedAt": m["updatedAt"]} for k, m in sorted(c["mf"].items())]}
        return n

    def choisir(self, requete):
        q = str(requete or "")
        tout = list(self.commandes.values())
        if q.startswith("id:"):
            return [c for c in tout if c["id"].rsplit("/", 1)[1] == q[3:].strip()]
        if q.startswith("tag:") and " " not in q:
            return [c for c in tout if q[4:] in c["tags"]]
        return [c for c in tout if not c["cancelledAt"]]

    def lire(self, corps):
        leger = bool(corps.get("leger"))
        choix = self.choisir(corps.get("requete"))
        taille = 50 if leger else self.taille_page
        debut = int(corps.get("apres") or 0)
        page = choix[debut:debut + taille]
        suite = debut + taille < len(choix)
        return 200, {"data": {"shop": {"id": BOUTIQUE}, "orders": {
            "pageInfo": {"hasNextPage": suite, "endCursor": str(debut + taille) if suite else None},
            "nodes": [self.noeud(c, leger) for c in page]}}}, "application/json"

    def ecrire(self, corps):
        mfs = corps.get("metafields")
        if not isinstance(mfs, list) or not 1 <= len(mfs) <= 5:
            return 400, {"ok": False, "code": "requete_invalide"}, "application/json"
        for m in mfs:
            owner, cle, typ = str(m.get("ownerId") or ""), m.get("key"), m.get("type")
            if m.get("namespace") != "tadasong":
                return 403, {"ok": False, "code": "cle_interdite"}, "application/json"
            if owner == BOUTIQUE and cle == "passage" and typ == "json":
                continue
            if owner not in self.commandes or TYPES.get(cle) != typ:
                return 403, {"ok": False, "code": "cle_interdite"}, "application/json"
            if cle != "fin_fenetre" and "compareDigest" not in m:
                return 400, {"ok": False, "code": "requete_invalide"}, "application/json"
        with self.verrou:
            for m in mfs:                                    # tout ou rien (metafieldsSet est atomique)
                mf = self.boutique_mf if m["ownerId"] == BOUTIQUE else self.commandes[m["ownerId"]]["mf"]
                if "compareDigest" in m:
                    actuel = (mf.get(m["key"]) or {}).get("digest")
                    if actuel != m["compareDigest"]:
                        return 200, {"data": {"metafieldsSet": {"metafields": None, "userErrors": [
                            {"field": ["metafields", "0"], "message": "The resource has been updated since it was loaded.",
                             "code": "STALE_OBJECT"}]}}}, "application/json"
                if m["type"] == "json" and len(m["value"].encode("utf-8")) > 128 * 1024:
                    return 200, {"data": {"metafieldsSet": {"metafields": None, "userErrors": [
                        {"field": ["metafields", "0", "value"], "message": "Value is too long.",
                         "code": "LESS_THAN_OR_EQUAL_TO"}]}}}, "application/json"
            sortie = []
            for m in mfs:
                gid = m["ownerId"]
                self.n += 1
                mf = self.boutique_mf if gid == BOUTIQUE else self.commandes[gid]["mf"]
                mf[m["key"]] = {"type": m["type"], "value": m["value"], "digest": empreinte(m["value"], self.n),
                                "updatedAt": f"2026-10-12T08:{self.n % 60:02d}:00Z"}
                sortie.append({"key": m["key"], "namespace": "tadasong", "compareDigest": mf[m["key"]]["digest"],
                               "updatedAt": mf[m["key"]]["updatedAt"]})
        if self.perdre_reponse:
            self.perdre_reponse = False
            return 503, {"ok": False, "code": "shopify_indisponible"}, "application/json"
        return 200, {"data": {"metafieldsSet": {"metafields": sortie, "userErrors": []}}}, "application/json"


class FauxProxyResend(_Serveur):
    """Proxy d'Anthropic simulé devant le faux Resend. ajoute_cle=False : le proxy n'ajoute rien (API credential absente)."""

    CLE_PROXY = "re_envoi_seulement_AJOUTEE_PAR_LE_PROXY_42"   # factice, « Sending access »

    def __init__(self, resend, ajoute_cle=True):
        self.resend = resend
        self.ajoute_cle = ajoute_cle
        self.refus = []              # requêtes refusées parce qu'elles portaient déjà Authorization
        super().__init__()

    def repondre_a(self, q):
        if "authorization" in q["en_tetes"]:
            self.refus.append(q["chemin"])
            return 400, {"statusCode": 400, "name": "validation_error",
                         "message": "TEST : le script a envoyé un en-tête Authorization en mode proxy"}, "application/json"
        if q["methode"] == "GET" and q["chemin"] == "/domains":
            if not self.ajoute_cle:
                return 401, {"statusCode": 401, "name": "missing_api_key", "message": "Missing API key"}, "application/json"
            return 401, {"statusCode": 401, "name": "restricted_api_key",
                         "message": "This API key is restricted to only send emails."}, "application/json"
        entetes = {k: v for k, v in q["en_tetes"].items() if k not in ("host", "content-length", "connection")}
        if self.ajoute_cle:
            entetes["authorization"] = f"Bearer {self.CLE_PROXY}"
        req = urllib.request.Request(self.resend.url + q["chemin"], data=q["brut"] or None, method=q["methode"],
                                     headers=entetes)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, r.read(), "application/json"
        except urllib.error.HTTPError as e:
            return e.code, e.read(), "application/json"
