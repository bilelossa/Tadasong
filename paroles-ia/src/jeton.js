// Jeton du lien privé (format v1, fabriqué sur le Mac par outils/espace_paroles.py « lien ») :
//   base64url(JSON {"v":1,"o":"<id numérique de la commande>","c":"<_commande_id de la chanson>","e":<expiration, s>})
//   "." base64url(HMAC-SHA256(secret, première partie))
// La signature est vérifiée par crypto.subtle.verify (comparaison à temps constant, faite par Web Crypto).
// Pas de base de données : le jeton dit seulement QUELLE chanson de QUELLE commande ; tout le reste est lu
// dans Shopify.

const ENC = new TextEncoder();
export const DUREE_MAX_S = 45 * 86400; // un lien est fabriqué pour 30 jours ; au-delà de 45 jours, il est refusé

function b64uVersOctets(s) {
  if (!/^[A-Za-z0-9_-]+$/.test(s)) throw new Error("base64url");
  const b64 = s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4);
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

export function octetsVersB64u(o) {
  let bin = "";
  for (const x of new Uint8Array(o)) bin += String.fromCharCode(x);
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

const clesEnCache = new Map();
async function cleHmac(secret) {
  let k = clesEnCache.get(secret);
  if (!k) {
    k = await crypto.subtle.importKey("raw", ENC.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign", "verify"]);
    clesEnCache.clear();
    clesEnCache.set(secret, k);
  }
  return k;
}

/** Fabrique un jeton (tests et outils ; en production, c’est le script Python du Mac qui les fabrique). */
export async function signerJeton(secret, { o, c, e }) {
  const charge = octetsVersB64u(ENC.encode(JSON.stringify({ v: 1, o: String(o), c, e })));
  const sig = await crypto.subtle.sign("HMAC", await cleHmac(secret), ENC.encode(charge));
  return `${charge}.${octetsVersB64u(sig)}`;
}

/**
 * Vérifie un jeton. → { ok: true, commande, chanson, expire } ou { ok: false, code: "lien_invalide" | "lien_expire" }
 * Révocation d’un seul lien : la chanson peut porter « lien_min_e » (métachamp) ; un jeton dont l’expiration est
 * plus ancienne est refusé (vérifié dans index.js, après lecture de la commande).
 */
export async function verifierJeton(secret, jeton, maintenantS = Math.floor(Date.now() / 1000)) {
  const invalide = { ok: false, code: "lien_invalide" };
  if (!secret || String(secret).length < 32) throw new Error("PAROLES_HMAC_SECRET absent ou trop court");
  if (typeof jeton !== "string" || jeton.length > 400) return invalide;
  const parts = jeton.split(".");
  if (parts.length !== 2 || !parts[0] || !parts[1]) return invalide;
  let sig, charge;
  try {
    sig = b64uVersOctets(parts[1]);
    // une seule écriture acceptée pour la signature (pas de variante base64url « non canonique »)
    if (sig.length !== 32 || octetsVersB64u(sig) !== parts[1]) return invalide;
    const ok = await crypto.subtle.verify("HMAC", await cleHmac(secret), sig, ENC.encode(parts[0]));
    if (!ok) return invalide;
    charge = JSON.parse(new TextDecoder().decode(b64uVersOctets(parts[0])));
  } catch {
    return invalide;
  }
  if (!charge || typeof charge !== "object" || charge.v !== 1) return invalide;
  const { o, c, e } = charge;
  // types stricts : o et c sont des textes (jamais une liste ni un nombre), e un entier
  if (typeof o !== "string" || typeof c !== "string" || !Number.isInteger(e)) return invalide;
  if (!/^\d{1,20}$/.test(o) || !/^[A-Za-z0-9_-]{1,64}$/.test(c)) return invalide;
  if (e - maintenantS > DUREE_MAX_S) return invalide;
  if (e <= maintenantS) return { ok: false, code: "lien_expire" };
  return { ok: true, commande: o, chanson: c, expire: e };
}
