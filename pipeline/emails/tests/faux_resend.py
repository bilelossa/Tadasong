"""Faux serveur Resend local (127.0.0.1) pour tester pipeline/email_resend.py sans compte ni clé réelle.

Il imite ce que décrit la doc officielle (resend.com/docs, consultée le 01/10/2026) :
  POST /emails · GET /emails/{id} · PATCH /emails/{id} · POST /emails/{id}/cancel
  - Authorization: Bearer re_… obligatoire (401 missing_api_key), User-Agent obligatoire (403) ;
  - Idempotency-Key : même clé + même contenu -> même id, rien de renvoyé ; même clé + autre contenu -> 409 ;
  - une clé qui commence par « re_envoi » joue le rôle d'une clé « Sending access » : GET / PATCH / cancel -> 401
    restricted_api_key ;
  - erreurs forcées : srv.forcer(statut, nom, message, entetes, si="…") met une réponse en file d'attente (avec si=,
    seulement pour une requête dont le chemin contient ce texte) ; srv.forcer_brut(statut, octets) : réponse non JSON.
Chaque requête reçue est gardée dans srv.requetes (méthode, chemin, en-têtes, corps brut, JSON).
"""
import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class FauxResend:
    def __init__(self):
        self.requetes = []
        self.file = []
        self.emails = {}
        self.idem = {}
        self.verrou = threading.Lock()
        faux = self

        class Gestion(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _repondre(self, statut, corps, entetes=None):
                brut = corps if isinstance(corps, bytes) else json.dumps(corps).encode()
                self.send_response(statut)
                self.send_header("Content-Type", "application/json")
                for k, v in (entetes or {}).items():
                    self.send_header(k, str(v))
                self.send_header("Content-Length", str(len(brut)))
                self.end_headers()
                self.wfile.write(brut)

            def _traiter(self):
                n = int(self.headers.get("Content-Length") or 0)
                brut = self.rfile.read(n) if n else b""
                try:
                    donnees = json.loads(brut.decode("utf-8")) if brut else None
                except ValueError:
                    donnees = "JSON INVALIDE"
                with faux.verrou:
                    faux.requetes.append({"methode": self.command, "chemin": self.path,
                                          "en_tetes": {k.lower(): v for k, v in self.headers.items()},
                                          "brut": brut, "json": donnees})
                    force = next((f for f in faux.file if f[3] is None or f[3] in self.path), None)
                    if force:
                        faux.file.remove(force)
                if force:
                    statut, corps, entetes, _ = force
                    return self._repondre(statut, corps, entetes)
                auth = self.headers.get("Authorization", "")
                if not auth.startswith("Bearer re_"):
                    return self._repondre(401, {"statusCode": 401, "name": "missing_api_key",
                                                "message": "Missing API key in the authorization header."})
                if not self.headers.get("User-Agent"):
                    return self._repondre(403, {"statusCode": 403, "name": "validation_error", "message": "error code: 1010"})
                envoi_seul = auth.startswith("Bearer re_envoi")
                morceaux = self.path.strip("/").split("/")
                if self.command == "POST" and morceaux == ["emails"]:
                    if not isinstance(donnees, dict) or not all(donnees.get(k) for k in ("from", "to", "subject")):
                        return self._repondre(422, {"statusCode": 422, "name": "missing_required_field",
                                                    "message": "Missing `to`, `from` or `subject` field."})
                    if self.headers.get("Content-Type") != "application/json":
                        return self._repondre(400, {"statusCode": 400, "name": "validation_error", "message": "Content-Type"})
                    cle = self.headers.get("Idempotency-Key")
                    with faux.verrou:
                        if cle:
                            if cle in faux.idem:
                                ancien_brut, ident = faux.idem[cle]
                                if ancien_brut != brut:
                                    return self._repondre(409, {"statusCode": 409, "name": "invalid_idempotent_request",
                                                                "message": "This idempotency key has been used with this HTTP "
                                                                           "method and endpoint within the last 24 hours, but "
                                                                           "the request body was modified."})
                                return self._repondre(200, {"id": ident})
                        ident = str(uuid.uuid4())
                        if cle:
                            faux.idem[cle] = (brut, ident)
                        faux.emails[ident] = {"donnees": donnees, "etat": "scheduled" if donnees.get("scheduled_at") else "delivered",
                                              "scheduled_at": donnees.get("scheduled_at")}
                    return self._repondre(200, {"id": ident})
                if len(morceaux) >= 2 and morceaux[0] == "emails":
                    if envoi_seul:
                        return self._repondre(401, {"statusCode": 401, "name": "restricted_api_key",
                                                    "message": "This API key is restricted to only send emails."})
                    e = faux.emails.get(morceaux[1])
                    if not e:
                        return self._repondre(404, {"statusCode": 404, "name": "not_found", "message": "Email not found"})
                    if self.command == "GET" and len(morceaux) == 2:
                        return self._repondre(200, {"object": "email", "id": morceaux[1], "last_event": e["etat"],
                                                    "scheduled_at": e["scheduled_at"], "subject": e["donnees"]["subject"]})
                    if self.command == "PATCH" and len(morceaux) == 2:
                        if e["etat"] != "scheduled":
                            return self._repondre(422, {"statusCode": 422, "name": "validation_error",
                                                        "message": "Email is not scheduled."})
                        e["scheduled_at"] = (donnees or {}).get("scheduled_at")
                        return self._repondre(200, {"object": "email", "id": morceaux[1]})
                    if self.command == "POST" and morceaux[2:] == ["cancel"]:
                        if e["etat"] != "scheduled":
                            return self._repondre(422, {"statusCode": 422, "name": "validation_error",
                                                        "message": "Email is not scheduled."})
                        e["etat"] = "canceled"
                        return self._repondre(200, {"object": "email", "id": morceaux[1]})
                return self._repondre(404, {"statusCode": 404, "name": "not_found",
                                            "message": "The requested endpoint does not exist."})

            do_GET = do_POST = do_PATCH = _traiter

        self.serveur = ThreadingHTTPServer(("127.0.0.1", 0), Gestion)
        self.url = f"http://127.0.0.1:{self.serveur.server_address[1]}"
        self.fil = threading.Thread(target=self.serveur.serve_forever, daemon=True)

    def forcer(self, statut, nom, message="", entetes=None, si=None):
        self.file.append((statut, {"statusCode": statut, "name": nom, "message": message}, entetes or {}, si))

    def forcer_brut(self, statut, octets, entetes=None, si=None):
        self.file.append((statut, octets, entetes or {}, si))

    def demarrer(self):
        self.fil.start()
        return self

    def arreter(self):
        self.serveur.shutdown()
        self.serveur.server_close()
