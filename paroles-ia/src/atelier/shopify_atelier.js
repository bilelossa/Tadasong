// Accès Shopify du Worker « tadasong-atelier » (appli « Tadasong – Atelier » du Dev Dashboard : write_orders,
// write_files, read_products). Opérations de boutique/ROUTINE-CLOUD.md §2.11, validées le 02/10/2026 avec
// validate_graphql_codeblocks (schéma Admin 2026-10). Deux adaptations voulues par le §3.5, validées elles aussi :
// le pont lit par pages de 10 (RoutineLire) et ajoute « shop { id } » en tête de la réponse.
//
// Deux façons d’appeler Shopify :
//  - graphql()  : réponse LUE (petites opérations : une commande, une écriture, une étiquette, un fichier) ;
//  - relayer()  : réponse relayée TELLE QUELLE, sans JSON.parse (listes de commandes, pont de la routine), pour
//                 rester sous les 10 ms de calcul de l’offre gratuite de Cloudflare.
// Le jeton « client credentials » est recopié de src/shopify.js (jetonAcces n’y est pas exporté) : ce Worker a sa
// propre appli, donc son propre jeton.

import { Arret, journaliser } from "./session.js";

export const Q_ROUTINE_LIRE = `query RoutineLire($q: String!, $after: String) {
  shop { id }
  orders(first: 10, after: $after, query: $q, sortKey: CREATED_AT) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id
      name
      createdAt
      updatedAt
      displayFinancialStatus
      displayFulfillmentStatus
      cancelledAt
      closed
      tags
      customAttributes { key value }
      lineItems(first: 20) {
        nodes { id title quantity variant { id } customAttributes { key value } }
      }
      finFenetre: metafield(namespace: "tadasong", key: "fin_fenetre") { value compareDigest }
      paroles: metafield(namespace: "tadasong", key: "paroles") { jsonValue compareDigest }
      journal: metafield(namespace: "tadasong", key: "paroles_journal") { value compareDigest }
      dossiers: metafields(namespace: "tadasong", first: 30) { nodes { key type value compareDigest updatedAt } }
    }
  }
}`;

export const Q_ROUTINE_LIRE_LEGER = `query RoutineLireLeger($q: String!, $after: String) {
  shop { id }
  orders(first: 50, after: $after, query: $q, sortKey: CREATED_AT) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id name createdAt cancelledAt tags
      routine: metafield(namespace: "tadasong", key: "routine") { jsonValue compareDigest }
      atelier: metafield(namespace: "tadasong", key: "atelier") { jsonValue compareDigest }
    }
  }
}`;

export const M_ROUTINE_ECRIRE = `mutation RoutineEcrire($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) {
    metafields { key namespace compareDigest updatedAt }
    userErrors { field message code }
  }
}`;

// « orders » EN PREMIER et « pageInfo » en tête : la réponse brute commence alors toujours par
// {"data":{"orders":{"pageInfo":{"hasNextPage":…,"endCursor":…}, ce qui permet de savoir s’il y a une page
// suivante SANS analyser la réponse (suitePage). Validée le 02/10/2026 (validate_graphql_codeblocks, 2026-10).
// Commandes en cours : les plus ANCIENNES d’abord ($inverse = false), donc les plus urgentes ne sautent jamais.
export const Q_ATELIER_COMMANDES = `query AtelierCommandes($q: String!, $inverse: Boolean!, $apres: String) {
  orders(first: 50, after: $apres, query: $q, sortKey: CREATED_AT, reverse: $inverse) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id name createdAt cancelledAt tags
      routine: metafield(namespace: "tadasong", key: "routine") { jsonValue compareDigest updatedAt }
      atelier: metafield(namespace: "tadasong", key: "atelier") { jsonValue compareDigest updatedAt }
    }
  }
  shop {
    id
    passage: metafield(namespace: "tadasong", key: "passage") { jsonValue updatedAt }
  }
}`;

const DEBUT_PAGE = /^\s*\{\s*"data"\s*:\s*\{\s*"orders"\s*:\s*\{\s*"pageInfo"\s*:\s*\{\s*"hasNextPage"\s*:\s*true\s*,\s*"endCursor"\s*:\s*"([A-Za-z0-9+/=_-]{1,1000})"/;

/** Curseur de la page suivante lu au DÉBUT de la réponse brute (sans JSON.parse), ou null. */
export function suitePage(texte) {
  const m = DEBUT_PAGE.exec(String(texte).slice(0, 2000));
  return m ? m[1] : null;
}

export const Q_ATELIER_COMMANDE = `query AtelierCommande($id: ID!) {
  order(id: $id) {
    id name cancelledAt tags
    routine: metafield(namespace: "tadasong", key: "routine") { jsonValue compareDigest }
    atelier: metafield(namespace: "tadasong", key: "atelier") { jsonValue compareDigest }
  }
}`;

// Même mutation que RoutineEcrire, sous un autre nom (journaux et faux Shopify distinguent l’Atelier du pont).
export const M_ATELIER_ECRIRE = `mutation AtelierEcrire($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) {
    metafields { key namespace compareDigest updatedAt }
    userErrors { field message code }
  }
}`;

export const M_ATELIER_ETIQUETTE = `mutation AtelierEtiquette($id: ID!) {
  tagsAdd(id: $id, tags: ["atelier-note"]) { node { id } userErrors { field message } }
}`;

export const M_ATELIER_CIBLE_MP3 = `mutation AtelierCibleMp3($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
    userErrors { field message }
  }
}`;

export const M_ATELIER_ENREGISTRER_MP3 = `mutation AtelierEnregistrerMp3($files: [FileCreateInput!]!) {
  fileCreate(files: $files) {
    files { id fileStatus ... on GenericFile { url mimeType originalFileSize } }
    userErrors { field message code }
  }
}`;

export const Q_ATELIER_ETAT_MP3 = `query AtelierEtatMp3($ids: [ID!]!) {
  nodes(ids: $ids) {
    id
    ... on GenericFile { fileStatus fileErrors { code details message } url mimeType originalFileSize }
  }
}`;

// Suppression DÉFINITIVE : seulement pour remplacer un MP3 déposé par erreur, quand la personne appuie sur
// « Remplacer » (ROUTINE-CLOUD.md §2.11).
export const M_ATELIER_SUPPRIMER_MP3 = `mutation AtelierSupprimerMp3($fileIds: [ID!]!) {
  fileDelete(fileIds: $fileIds) { deletedFileIds userErrors { field message code } }
}`;

/** Erreur Shopify réduite à un code court (jamais de message brut dans les journaux). */
export class ErreurShopify extends Error {
  constructor(code, { statut = 0, temporaire = true } = {}) {
    super(code);
    this.code = code;
    this.statut = statut;
    this.temporaire = temporaire;
  }
}

export class Concurrence extends Error {}

let jetonEnMemoire = null; // { cle, valeur, expire }

export function oublierJeton() {
  jetonEnMemoire = null;
}

function base(env) {
  if (env.SHOPIFY_URL_BASE) return env.SHOPIFY_URL_BASE.replace(/\/$/, ""); // tests : faux Shopify local
  if (!/^[a-z0-9-]+\.myshopify\.com$/.test(env.SHOPIFY_BOUTIQUE || "")) throw new ErreurShopify("boutique_invalide", { temporaire: false });
  return `https://${env.SHOPIFY_BOUTIQUE}`;
}

async function jetonAcces(env, forcer = false) {
  if (!env.SHOPIFY_CLIENT_ID || !env.SHOPIFY_CLIENT_SECRET) throw new ErreurShopify("acces_non_configure", { temporaire: false });
  const cleCache = env.SHOPIFY_CLIENT_ID;
  if (!forcer && jetonEnMemoire && jetonEnMemoire.cle === cleCache && jetonEnMemoire.expire > Date.now()) return jetonEnMemoire.valeur;
  let rep;
  try {
    rep = await fetch(`${base(env)}/admin/oauth/access_token`, {
      method: "POST",
      headers: { "content-type": "application/x-www-form-urlencoded", accept: "application/json" },
      body: new URLSearchParams({ grant_type: "client_credentials", client_id: env.SHOPIFY_CLIENT_ID, client_secret: env.SHOPIFY_CLIENT_SECRET }),
      signal: AbortSignal.timeout(10000),
    });
  } catch (e) {
    throw new ErreurShopify("jeton_reseau");
  }
  if (!rep.ok) {
    // raison donnée par Shopify (ex. app_not_installed, invalid_client) : un code, jamais un secret
    let raison = "";
    try { raison = String((await rep.json()).error || "").replace(/[^a-z_]/g, "").slice(0, 40); } catch (_) { /* rien */ }
    throw new ErreurShopify(`jeton_http_${rep.status}${raison ? "_" + raison : ""}`, { statut: rep.status, temporaire: rep.status >= 500 });
  }
  const d = await rep.json().catch(() => ({}));
  if (!d.access_token) throw new ErreurShopify("jeton_absent", { temporaire: false });
  const duree = Math.max(60, Number(d.expires_in) || 3600);
  jetonEnMemoire = { cle: cleCache, valeur: d.access_token, expire: Date.now() + (duree - 300) * 1000 };
  return d.access_token;
}

const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

/**
 * Envoie l’opération ; 1 nouvel essai sur 401 (jeton expiré), 429, 5xx ou coupure réseau.
 * → la réponse HTTP (statut 200, JSON) NON lue.
 */
async function envoyer(env, query, variables) {
  const version = env.SHOPIFY_API_VERSION || "2026-10";
  let derniere;
  for (let essai = 0; essai < 2; essai++) {
    const jeton = await jetonAcces(env, essai > 0 && derniere?.statut === 401);
    let rep;
    try {
      rep = await fetch(`${base(env)}/admin/api/${version}/graphql.json`, {
        method: "POST",
        headers: { "content-type": "application/json", accept: "application/json", "X-Shopify-Access-Token": jeton },
        body: JSON.stringify({ query, variables }),
        signal: AbortSignal.timeout(Number(env.SHOPIFY_DELAI_MS) || 15000),
      });
    } catch (e) {
      derniere = new ErreurShopify("reseau");
      await attendre(300);
      continue;
    }
    if (rep.status === 401) { oublierJeton(); derniere = new ErreurShopify("http_401", { statut: 401 }); continue; }
    if (rep.status === 429 || rep.status >= 500) {
      derniere = new ErreurShopify(`http_${rep.status}`, { statut: rep.status });
      await attendre(Number(env.SHOPIFY_PAUSE_MS ?? 1000));
      continue;
    }
    if (!rep.ok) throw new ErreurShopify(`http_${rep.status}`, { statut: rep.status, temporaire: false });
    if (!/json/i.test(rep.headers.get("content-type") || "")) { derniere = new ErreurShopify("reponse_non_json"); continue; }
    return rep;
  }
  throw derniere;
}

/** Réponse relayée TELLE QUELLE (texte JSON brut de Shopify, jamais analysé). */
export async function relayer(env, query, variables) {
  const rep = await envoyer(env, query, variables);
  return rep.text();
}

/** Réponse lue (petites opérations). Erreurs GraphQL → ErreurShopify (code seulement). */
export async function graphql(env, query, variables) {
  for (let essai = 0; essai < 2; essai++) {
    const rep = await envoyer(env, query, variables);
    const d = await rep.json().catch(() => null);
    if (!d) throw new ErreurShopify("reponse_illisible");
    if (d.errors?.length) {
      if (d.errors.some((e) => e.extensions?.code === "THROTTLED") && essai === 0) { await attendre(Number(env.SHOPIFY_PAUSE_MS ?? 1000)); continue; }
      const code = String(d.errors[0]?.extensions?.code || "graphql").replace(/[^A-Za-z_]/g, "").slice(0, 40);
      throw new ErreurShopify(`graphql_${code}`, { temporaire: code === "THROTTLED" });
    }
    return d.data;
  }
  throw new ErreurShopify("graphql_THROTTLED");
}

export const gidCommande = (id) => `gid://shopify/Order/${id}`;

/** Commande vue par l’Atelier : { id, name, annulee, tags, routine, atelier, digestAtelier } ou null. */
export async function lireCommandeAtelier(env, idCommande) {
  const d = await graphql(env, Q_ATELIER_COMMANDE, { id: gidCommande(idCommande) });
  const o = d?.order;
  if (!o) return null;
  return {
    id: o.id,
    name: o.name,
    annulee: !!o.cancelledAt,
    tags: o.tags || [],
    routine: o.routine ? o.routine.jsonValue : null,
    atelier: o.atelier ? o.atelier.jsonValue : null,
    digestAtelier: o.atelier ? o.atelier.compareDigest : null,
  };
}

/** Écrit tadasong.atelier seulement si personne ne l’a changé depuis la lecture (compareDigest). */
export async function ecrireAtelier(env, commande, texte) {
  const metafields = [{ ownerId: commande.id, namespace: "tadasong", key: "atelier", type: "json", value: texte, compareDigest: commande.digestAtelier }];
  const d = await graphql(env, M_ATELIER_ECRIRE, { metafields });
  const errs = d?.metafieldsSet?.userErrors || [];
  if (errs.some((e) => e.code === "STALE_OBJECT")) throw new Concurrence("modifié entre-temps");
  if (errs.length) throw new ErreurShopify(`metafieldsSet_${String(errs[0].code || "erreur").replace(/[^A-Za-z_]/g, "")}`, { temporaire: false });
  return d.metafieldsSet.metafields;
}

/**
 * Étiquette « atelier-note » (la routine la retire quand elle a tout lu). Toujours envoyée APRÈS l’écriture, même
 * si la lecture la montrait déjà : la routine a pu la retirer entre-temps (tagsAdd ne change rien si elle y est).
 */
export async function poserEtiquette(env, commande) {
  const d = await graphql(env, M_ATELIER_ETIQUETTE, { id: commande.id });
  if (d?.tagsAdd?.userErrors?.length) throw new ErreurShopify("etiquette_refusee", { temporaire: false });
  return true;
}

// ------------------------------------------------------------------------------------------------ transaction
// tadasong.atelier (§2.6, v1 figé) : écrit SEULEMENT par ce Worker. Toute écriture porte le compareDigest lu juste
// avant ; sur STALE_OBJECT, on relit et on réapplique, 3 essais au plus (une note ne se perd pas).

export const ATELIER_MAX = 100000; // octets (§2.3)

export function atelierVide() {
  return { v: 1, notes: [], accords: [], mp3: {}, aucune_reponse: null, passage_demande: null };
}

/** Valeur lue → objet de travail ; version inconnue → Arret("format_inconnu") (rien n’est écrit). */
export function normaliserAtelier(at) {
  if (at === null || at === undefined) return atelierVide();
  if (typeof at !== "object" || Array.isArray(at) || at.v !== 1) throw new Arret("format_inconnu");
  const r = { ...atelierVide(), ...at };
  if (!Array.isArray(r.notes) || !Array.isArray(r.accords) || !r.mp3 || typeof r.mp3 !== "object" || Array.isArray(r.mp3)) throw new Arret("format_inconnu");
  return r;
}

/** tadasong.routine (§2.5) ou null ; version inconnue → Arret("format_inconnu"). */
export function routineDe(cmd) {
  const r = cmd.routine;
  if (r === null || r === undefined) return null;
  if (typeof r !== "object" || Array.isArray(r) || r.v !== 1) throw new Arret("format_inconnu");
  return r;
}

export function chansonsDe(cmd) {
  const r = routineDe(cmd);
  return Array.isArray(r?.chansons) ? r.chansons.filter((c) => c && typeof c === "object" && typeof c.id === "string") : [];
}

const octets = (t) => new TextEncoder().encode(t).length;

/**
 * Lit la commande, applique appliquer(cmd, atelier) (qui modifie l’objet atelier, renvoie un résultat, ou
 * { rien: true }), écrit avec compareDigest, puis pose l’étiquette « atelier-note ».
 * → { ...résultat, cmd, etiquette: true | false }
 */
export async function modifierAtelier(env, idCommande, appliquer) {
  for (let essai = 0; essai < 3; essai++) {
    const cmd = await lireCommandeAtelier(env, idCommande);
    if (!cmd) throw new Arret("commande_introuvable");
    if (cmd.annulee) throw new Arret("commande_annulee");
    const at = normaliserAtelier(cmd.atelier);
    const r = appliquer(cmd, at) || {};
    if (r.rien) return { ...r, cmd, etiquette: cmd.tags.includes("atelier-note") };
    const texte = JSON.stringify(at);
    if (octets(texte) > ATELIER_MAX) throw new Arret("trop_grand");
    try {
      await ecrireAtelier(env, cmd, texte);
    } catch (e) {
      if (e instanceof Concurrence) continue;
      throw e;
    }
    let etiquette = true;
    try {
      await poserEtiquette(env, cmd);
    } catch (e) {
      // le métachamp fait foi ; la routine lit de toute façon les commandes pas encore livrées
      etiquette = false;
      journaliser({ niveau: "attention", action: "etiquette", commande: idCommande, erreur: e.code || "erreur" });
    }
    return { ...r, cmd, etiquette };
  }
  throw new Arret("occupe");
}
