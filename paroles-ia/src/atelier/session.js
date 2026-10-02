// Sécurité du Worker « tadasong-atelier » (boutique/ROUTINE-CLOUD.md §3.2, §3.5, §3.8) et outils communs.
//
// - Clés : ATELIER_CLE (format atl1_…, la page) et ROUTINE_CLE (format rtn1_…, le pont). Au moins 36 caractères
//   après le préfixe, lettres, chiffres, « - » et « _ » (secours depuis l’iPhone : deux mots de passe forts de
//   l’appli Mots de passe collés l’un à l’autre). Comparées à temps constant (SHA-256 des deux valeurs, puis
//   crypto.subtle.timingSafeEqual sur Cloudflare).
// - Cookie « atl_s » (60 jours) et tickets MP3 (15 min) : signés HMAC-SHA256 par des clés DÉRIVÉES d’ATELIER_CLE.
//   Changer ATELIER_CLE déconnecte tous les appareils et rend tous les tickets invalides.
// - Rien de secret n’est jamais écrit dans les journaux.

const ENC = new TextEncoder();
const DEC = new TextDecoder();

export const MOTIF_ATELIER = /^atl1_[A-Za-z0-9_-]{36,200}$/;
export const MOTIF_ROUTINE = /^rtn1_[A-Za-z0-9_-]{36,200}$/;
export const COOKIE = "atl_s";
export const DUREE_COOKIE_S = 60 * 86400;
export const DUREE_TICKET_S = 15 * 60;

// ------------------------------------------------------------------------------------------------ erreurs
export const ERREURS = {
  non_connecte: [401, "Ouvrez le lien secret de l’Atelier (rangé dans l’appli Mots de passe) pour vous connecter."],
  cle_absente: [401, "Clé absente."],
  cle_invalide: [401, "Cette clé n’est pas la bonne. Vérifiez le lien rangé dans l’appli Mots de passe."],
  trop_de_requetes: [429, "Trop d’essais en peu de temps. Attendez une minute, puis réessayez."],
  origine_refusee: [403, "Accès refusé."],
  cle_interdite: [403, "Écriture refusée : ce métachamp n’est pas autorisé pour le pont."],
  requete_invalide: [400, "Requête incomplète. Rechargez la page, puis réessayez."],
  route_inconnue: [404, "Adresse inconnue."],
  methode_non_autorisee: [405, "Méthode non autorisée."],
  trop_grand: [413, "Trop grand."],
  atelier_coupe: [503, "L’Atelier est coupé (ATELIER_ACTIF = non)."],
  shopify_indisponible: [503, "Shopify ne répond pas pour le moment. Réessayez dans quelques minutes."],
  commande_introuvable: [404, "Commande introuvable. Rechargez la page."],
  commande_annulee: [409, "Cette commande est annulée."],
  chanson_inconnue: [409, "Cette chanson n’est pas (encore) connue de l’Atelier. Rechargez la page après le prochain passage."],
  format_inconnu: [409, "Données d’une version inconnue : rien n’a été écrit. Prévenez Claude (session du Mac)."],
  texte_vide: [400, "Écrivez quelque chose avant d’envoyer."],
  texte_trop_long: [400, "Texte trop long : 2 000 signes au plus."],
  trop_de_notes: [409, "Trop de notes pas encore lues par Claude sur cette commande. Lancez un passage, puis réessayez."],
  occupe: [409, "Quelqu’un a écrit en même temps sur cette commande. Réessayez."],
  demande_inconnue: [409, "Cette demande n’existe plus (Claude l’a peut-être déjà traitée). Rechargez la page."],
  cout_different: [409, "Le coût a changé depuis l’affichage. Rechargez la page, puis répondez de nouveau."],
  deja_repondu: [409, "Vous avez déjà répondu autrement à cette demande. Pour changer d’avis, écrivez une note « consigne »."],
  mp3_pas_attendu: [409, "Cette chanson n’attend pas de MP3 en ce moment."],
  version_inconnue: [400, "Cette version n’existe pas pour cette chanson."],
  taille_invalide: [400, "Taille du fichier refusée (15 Mo au plus)."],
  duree_invalide: [400, "Durée refusée : la chanson doit durer entre 1 et 6 minutes."],
  ticket_invalide: [400, "Envoi non reconnu. Recommencez le dépôt du MP3."],
  ticket_expire: [410, "Envoi trop ancien (plus de 15 minutes). Recommencez le dépôt du MP3."],
  taille_differente: [409, "Le fichier reçu par Shopify n’a pas la taille annoncée. Recommencez le dépôt."],
  mp3_deja_depose: [409, "Un MP3 est déjà déposé pour cette chanson. Utilisez « Remplacer » si c’était une erreur."],
  passage_en_cours: [409, "Claude est en train de traiter cette commande : le MP3 ne peut pas être remplacé pour le moment. Réessayez après le passage (au plus 3 h), ou écrivez une note « consigne »."],
  mp3_echec: [422, "Shopify n’a pas pu traiter ce fichier. Vérifiez que c’est bien un MP3, puis recommencez."],
  shopify_refus: [409, "Shopify a refusé l’opération. Réessayez ; si cela continue, prévenez Claude."],
  trop_tot: [429, "Un passage a déjà été demandé il y a moins de 10 minutes."],
  non_configure: [409, "Le bouton n’est pas encore réglé (paroles-ia/ATELIER.md, étape 8)."],
  declencheur_refuse: [502, "La routine a refusé l’appel (jeton à vérifier, ATELIER.md étape 8)."],
  declencheur_indisponible: [503, "La routine ne répond pas. Utilisez « Run now » sur claude.ai/code/routines."],
  erreur_interne: [500, "Une erreur est survenue. Réessayez dans quelques minutes."],
};

export class Arret extends Error {
  constructor(code, extra = {}) {
    super(code);
    this.code = code;
    this.extra = extra;
  }
}

const ENTETES_JSON = {
  "content-type": "application/json; charset=utf-8",
  "cache-control": "no-store",
  "x-content-type-options": "nosniff",
  "referrer-policy": "no-referrer",
  "x-robots-tag": "noindex",
};

export function repondre(statut, corps, entetes = {}) {
  return new Response(typeof corps === "string" ? corps : JSON.stringify(corps), { status: statut, headers: { ...ENTETES_JSON, ...entetes } });
}

export function erreur(code, extra = {}, entetes = {}) {
  const [statut, message] = ERREURS[code] || ERREURS.erreur_interne;
  return repondre(statut, { ok: false, code: ERREURS[code] ? code : "erreur_interne", message, ...extra }, entetes);
}

/** Une ligne par action : route, code, durée, n° de commande. JAMAIS de prénom, de note, de nom de fichier,
 *  d’adresse signée, de ticket, de clé ni de cookie. */
export const journaliser = (x) => console.log(JSON.stringify(x));

// ------------------------------------------------------------------------------------------------ heure de Paris
const FMT = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Europe/Paris", year: "numeric", month: "2-digit", day: "2-digit",
  hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
});

/** « 2026-10-11T10:02:00+02:00 » (même format que src/etat.js). */
export function heureParis(ms = Date.now()) {
  const d = new Date(Math.floor(ms / 1000) * 1000);
  const p = Object.fromEntries(FMT.formatToParts(d).map((x) => [x.type, x.value]));
  const local = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second);
  const dec = Math.round((local - d.getTime()) / 60000);
  const a = Math.abs(dec);
  return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}:${p.second}${dec >= 0 ? "+" : "-"}${String(Math.floor(a / 60)).padStart(2, "0")}:${String(a % 60).padStart(2, "0")}`;
}

// ------------------------------------------------------------------------------------------------ limites
// En mémoire (par instance du Worker) + limiteur Cloudflare s’il est configuré (binding LIMITEUR, facultatif).
const compteurs = new Map();

export function reinitialiserLimites() {
  compteurs.clear();
}

function fenetre(cle, periodeS) {
  const t = Date.now();
  const liste = (compteurs.get(cle) || []).filter((x) => t - x < periodeS * 1000);
  compteurs.set(cle, liste);
  if (compteurs.size > 5000) compteurs.clear();
  return liste;
}

/** Compte un appel ; Arret("trop_de_requetes") au-delà de max par période. */
export async function limiter(env, cle, max, periodeS = 60) {
  if (env.LIMITEUR?.limit) {
    try {
      const { success } = await env.LIMITEUR.limit({ key: cle });
      if (!success) throw new Arret("trop_de_requetes");
    } catch (e) { if (e instanceof Arret) throw e; }
  }
  const liste = fenetre(cle, periodeS);
  if (liste.length >= max) throw new Arret("trop_de_requetes");
  liste.push(Date.now());
}

/** Échecs seulement (connexion) : compterEchec() après un refus, depasse() avant d’essayer. */
export const echecs = {
  depasse: (cle, max, periodeS = 60) => fenetre(cle, periodeS).length >= max,
  compter: (cle, periodeS = 60) => fenetre(cle, periodeS).push(Date.now()),
};

// ------------------------------------------------------------------------------------------------ corps JSON
/**
 * Corps JSON (objet) lu PAR MORCEAUX et coupé dès qu’il dépasse max octets : un envoi sans « content-length »
 * (ou qui ment) ne peut pas faire lire des dizaines de Mo au Worker.
 */
export async function lireCorps(request, max = 8192, codeTrop = "requete_invalide") {
  const n = Number(request.headers.get("content-length") || 0);
  if (n > max) throw new Arret(codeTrop);
  let t = "";
  if (request.body) {
    const lecteur = request.body.getReader();
    const morceaux = [];
    let total = 0;
    for (;;) {
      const { done, value } = await lecteur.read();
      if (done) break;
      total += value.byteLength;
      if (total > max) {
        try { await lecteur.cancel(); } catch (_) { /* rien */ }
        throw new Arret(codeTrop);
      }
      morceaux.push(value);
    }
    const tout = new Uint8Array(total);
    let o = 0;
    for (const m of morceaux) { tout.set(m, o); o += m.byteLength; }
    t = DEC.decode(tout);
  }
  try {
    const d = JSON.parse(t || "{}");
    if (!d || typeof d !== "object" || Array.isArray(d)) throw new Error();
    return d;
  } catch {
    throw new Arret("requete_invalide");
  }
}

// ------------------------------------------------------------------------------------------------ base64url
export function b64u(octets) {
  let bin = "";
  for (const x of new Uint8Array(octets)) bin += String.fromCharCode(x);
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function deB64u(s) {
  if (typeof s !== "string" || !/^[A-Za-z0-9_-]+$/.test(s)) throw new Error("base64url");
  const bin = atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4));
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

export function aleatoire(n = 12) {
  const alphabet = "abcdefghijklmnopqrstuvwxyz0123456789";
  const o = crypto.getRandomValues(new Uint8Array(n));
  let s = "";
  for (const x of o) s += alphabet[x % 36]; // biais négligeable (256 % 36 = 4) : nom de fichier, pas un secret
  return s;
}

// ------------------------------------------------------------------------------------------------ comparaison
/** Égalité à temps constant : SHA-256 des deux valeurs, puis comparaison des empreintes (32 octets). */
export async function egalTempsConstant(a, b) {
  const [ha, hb] = await Promise.all([
    crypto.subtle.digest("SHA-256", ENC.encode(String(a))),
    crypto.subtle.digest("SHA-256", ENC.encode(String(b))),
  ]);
  if (typeof crypto.subtle.timingSafeEqual === "function") return crypto.subtle.timingSafeEqual(ha, hb); // Cloudflare
  const x = new Uint8Array(ha), y = new Uint8Array(hb);
  let diff = 0;
  for (let i = 0; i < x.length; i++) diff |= x[i] ^ y[i];
  return diff === 0;
}

/**
 * Clé configurée utilisable : bon format ET au moins 12 caractères différents après le préfixe. Refuse une clé
 * devinable, par exemple l’exemple « atl1_xxxx-xxxx-… » recopié tel quel (une vraie clé en a environ 30).
 */
export const DIFFERENTS_MIN = 12;
export function cleSolide(cle, motif) {
  const s = String(cle || "");
  return motif.test(s) && new Set(s.slice(5)).size >= DIFFERENTS_MIN;
}

/** Vérifie une clé reçue contre la clé configurée. Clé configurée absente, mal formée ou trop simple : tout est refusé. */
export async function cleAcceptee(recue, configuree, motif) {
  if (!cleSolide(configuree, motif)) return false;
  if (typeof recue !== "string" || recue.length > 260) return false;
  return egalTempsConstant(recue, configuree);
}

// ------------------------------------------------------------------------------------------------ clés dérivées
const clesDerivees = new Map();

/** Clé HMAC dérivée d’ATELIER_CLE pour un usage (« cookie », « ticket ») : HMAC-SHA256(ATELIER_CLE, étiquette). */
async function cleDerivee(env, usage) {
  const maitre = String(env.ATELIER_CLE || "");
  if (!cleSolide(maitre, MOTIF_ATELIER)) throw new Arret("non_connecte");
  const id = `${usage}\u0000${maitre}`;
  let k = clesDerivees.get(id);
  if (!k) {
    const base = await crypto.subtle.importKey("raw", ENC.encode(maitre), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
    const brut = await crypto.subtle.sign("HMAC", base, ENC.encode(`tadasong-atelier/v1/${usage}`));
    k = await crypto.subtle.importKey("raw", brut, { name: "HMAC", hash: "SHA-256" }, false, ["sign", "verify"]);
    if (clesDerivees.size > 8) clesDerivees.clear();
    clesDerivees.set(id, k);
  }
  return k;
}

async function signer(env, usage, donnees) {
  const charge = b64u(ENC.encode(JSON.stringify(donnees)));
  const sig = await crypto.subtle.sign("HMAC", await cleDerivee(env, usage), ENC.encode(charge));
  return `${charge}.${b64u(sig)}`;
}

/** → données (objet) si la signature est bonne, sinon null. Signature vérifiée par Web Crypto (temps constant). */
async function verifier(env, usage, jeton) {
  if (typeof jeton !== "string" || jeton.length > 3000) return null;
  const parts = jeton.split(".");
  if (parts.length !== 2) return null;
  try {
    const sig = deB64u(parts[1]);
    if (sig.length !== 32 || b64u(sig) !== parts[1]) return null;
    if (!(await crypto.subtle.verify("HMAC", await cleDerivee(env, usage), sig, ENC.encode(parts[0])))) return null;
    const d = JSON.parse(DEC.decode(deB64u(parts[0])));
    return d && typeof d === "object" && !Array.isArray(d) ? d : null;
  } catch (e) {
    if (e instanceof Arret) throw e;
    return null;
  }
}

// ------------------------------------------------------------------------------------------------ cookie
export async function creerCookie(env, maintenantS = Math.floor(Date.now() / 1000)) {
  const i = b64u(crypto.getRandomValues(new Uint8Array(12)));
  return signer(env, "cookie", { v: 1, i, e: maintenantS + DUREE_COOKIE_S });
}

export function enteteCookie(valeur) {
  return `${COOKIE}=${valeur}; Path=/atelier; Max-Age=${DUREE_COOKIE_S}; HttpOnly; Secure; SameSite=Strict`;
}

export const COOKIE_EFFACE = `${COOKIE}=; Path=/atelier; Max-Age=0; HttpOnly; Secure; SameSite=Strict`;

/** → { id } (identifiant de l’appareil, pour les limites) si le cookie est valide et pas expiré, sinon null. */
export async function lireSession(env, request) {
  const brut = request.headers.get("Cookie") || "";
  const m = new RegExp(`(?:^|;\\s*)${COOKIE}=([A-Za-z0-9_.-]+)`).exec(brut);
  if (!m) return null;
  const d = await verifier(env, "cookie", m[1]);
  if (!d || d.v !== 1 || typeof d.i !== "string" || !Number.isInteger(d.e)) return null;
  if (d.e <= Math.floor(Date.now() / 1000)) return null;
  return { id: d.i };
}

// ------------------------------------------------------------------------------------------------ tickets
/** Ticket signé (dépôt du MP3) : fixe commande, chanson, version, adresse de dépôt, nom, taille… */
export async function signerTicket(env, donnees, dureeS = DUREE_TICKET_S, maintenantS = Math.floor(Date.now() / 1000)) {
  return signer(env, "ticket", { ...donnees, v: 1, e: maintenantS + dureeS });
}

/** → { ok: true, ticket } | { ok: false, code: "ticket_invalide" | "ticket_expire" } */
export async function verifierTicket(env, ticket) {
  const d = await verifier(env, "ticket", ticket);
  if (!d || d.v !== 1 || !Number.isInteger(d.e)) return { ok: false, code: "ticket_invalide" };
  if (d.e <= Math.floor(Date.now() / 1000)) return { ok: false, code: "ticket_expire" };
  return { ok: true, ticket: d };
}
