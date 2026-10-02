// Accès à l’API Admin GraphQL de Shopify. Opérations validées le 01/10/2026 avec validate_graphql_codeblocks
// (schéma Admin 2026-10). Le Worker ne lit JAMAIS les lignes de commande : ni email, ni adresse, ni nom du client.
//
// Jeton d’accès, au choix :
//  1. SHOPIFY_CLIENT_ID + SHOPIFY_CLIENT_SECRET (appli du Dev Dashboard, voie officielle depuis le 01/01/2026) :
//     le Worker demande lui-même un jeton « client credentials » (valable 24 h) et le garde en mémoire.
//  2. SHOPIFY_ADMIN_TOKEN : jeton fixe d’une ancienne appli créée dans l’admin (si elle existe déjà).

export const Q_LECTURE = `query ParolesCommande($id: ID!) {
  order(id: $id) {
    id
    name
    cancelledAt
    closed
    tags
    paroles: metafield(namespace: "tadasong", key: "paroles") {
      jsonValue
      compareDigest
    }
    journal: metafield(namespace: "tadasong", key: "paroles_journal") {
      value
      compareDigest
    }
  }
}`;

export const M_ECRITURE = `mutation EnregistrerParoles($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) {
    metafields {
      key
      compareDigest
      updatedAt
    }
    userErrors {
      field
      message
      code
    }
  }
}`;

export const M_ETIQUETTES = `mutation EtiquettesParoles($id: ID!, $ajouter: [String!]!, $retirer: [String!]!) {
  ajout: tagsAdd(id: $id, tags: $ajouter) {
    node { id }
    userErrors { field message }
  }
  retrait: tagsRemove(id: $id, tags: $retirer) {
    node { id }
    userErrors { field message }
  }
}`;

export const M_AJOUT = `mutation AjouterEtiquettes($id: ID!, $ajouter: [String!]!) {
  ajout: tagsAdd(id: $id, tags: $ajouter) {
    node { id }
    userErrors { field message }
  }
}`;

export const M_RETRAIT = `mutation RetirerEtiquettes($id: ID!, $retirer: [String!]!) {
  retrait: tagsRemove(id: $id, tags: $retirer) {
    node { id }
    userErrors { field message }
  }
}`;

export class ErreurShopify extends Error {
  constructor(message, { statut = 0, temporaire = true } = {}) {
    super(message);
    this.statut = statut;
    this.temporaire = temporaire;
  }
}

export class Concurrence extends Error {}

/** Taille maximale écrite dans le métachamp json (limite Shopify : 128 Ko ; marge pour l’encodage). */
export const TAILLE_MAX = 120000;

let jetonEnMemoire = null; // { cle, valeur, expire }

function base(env) {
  if (env.SHOPIFY_URL_BASE) return env.SHOPIFY_URL_BASE.replace(/\/$/, ""); // tests : faux Shopify local
  if (!/^[a-z0-9-]+\.myshopify\.com$/.test(env.SHOPIFY_BOUTIQUE || "")) throw new ErreurShopify("SHOPIFY_BOUTIQUE invalide", { temporaire: false });
  return `https://${env.SHOPIFY_BOUTIQUE}`;
}

async function jetonAcces(env, forcer = false) {
  if (env.SHOPIFY_CLIENT_ID && env.SHOPIFY_CLIENT_SECRET) {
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
      throw new ErreurShopify(`jeton Shopify : réseau (${e.name})`);
    }
    if (!rep.ok) {
      // Raison donnée par Shopify (ex. shop_not_permitted, invalid_client) : jamais de secret dans cette réponse.
      let raison = "";
      try { const e = await rep.json(); raison = String(e.error || "") + (e.error_description ? " – " + String(e.error_description) : ""); } catch (_) {}
      throw new ErreurShopify(`jeton Shopify : HTTP ${rep.status}${raison ? " (" + raison.slice(0, 100) + ")" : ""}`, { statut: rep.status, temporaire: rep.status >= 500 });
    }
    const d = await rep.json().catch(() => ({}));
    if (!d.access_token) throw new ErreurShopify("jeton Shopify : réponse sans access_token", { temporaire: false });
    const duree = Math.max(60, Number(d.expires_in) || 3600);
    jetonEnMemoire = { cle: cleCache, valeur: d.access_token, expire: Date.now() + (duree - 300) * 1000 };
    return d.access_token;
  }
  if (env.SHOPIFY_ADMIN_TOKEN) return env.SHOPIFY_ADMIN_TOKEN;
  throw new ErreurShopify("aucun accès Shopify configuré (SHOPIFY_CLIENT_ID/SECRET ou SHOPIFY_ADMIN_TOKEN)", { temporaire: false });
}

export function oublierJeton() {
  jetonEnMemoire = null;
}

const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

/** Appel GraphQL : 1 nouvel essai sur 401 (jeton expiré), 429 / THROTTLED, 5xx ou coupure réseau. */
export async function graphql(env, query, variables) {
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
        signal: AbortSignal.timeout(Number(env.SHOPIFY_DELAI_MS) || 10000),
      });
    } catch (e) {
      derniere = new ErreurShopify(`Shopify : réseau (${e.name})`);
      await attendre(300);
      continue;
    }
    if (rep.status === 401) { oublierJeton(); derniere = new ErreurShopify("Shopify : 401", { statut: 401 }); continue; }
    if (rep.status === 429 || rep.status >= 500) { derniere = new ErreurShopify(`Shopify : HTTP ${rep.status}`, { statut: rep.status }); await attendre(1000); continue; }
    if (!rep.ok) throw new ErreurShopify(`Shopify : HTTP ${rep.status}`, { statut: rep.status, temporaire: false });
    const d = await rep.json().catch(() => null);
    if (!d) { derniere = new ErreurShopify("Shopify : réponse illisible"); continue; }
    if (d.errors?.length) {
      if (d.errors.some((e) => e.extensions?.code === "THROTTLED")) { derniere = new ErreurShopify("Shopify : THROTTLED", { statut: 429 }); await attendre(1000); continue; }
      throw new ErreurShopify(`Shopify : ${d.errors.map((e) => e.message).join(" ; ").slice(0, 200)}`, { temporaire: false });
    }
    return d.data;
  }
  throw derniere;
}

export const gidCommande = (id) => `gid://shopify/Order/${id}`;

/** Lit la commande : { id, name, annulee, fermee, tags, valeur (objet), digest, journal, digestJournal } ou null. */
export async function lireCommande(env, idCommande) {
  const d = await graphql(env, Q_LECTURE, { id: gidCommande(idCommande) });
  const o = d?.order;
  if (!o) return null;
  return {
    id: o.id,
    name: o.name,
    annulee: !!o.cancelledAt,
    fermee: !!o.closed,
    tags: o.tags || [],
    valeur: o.paroles ? o.paroles.jsonValue : null,
    digest: o.paroles ? o.paroles.compareDigest : null,
    journal: o.journal ? o.journal.value : "",
    digestJournal: o.journal ? o.journal.compareDigest : null,
  };
}

/** Écrit la valeur et le journal en une opération atomique, seulement si personne ne les a changés entre-temps. */
export async function ecrireParoles(env, commande, valeur, journal) {
  const texte = JSON.stringify(valeur);
  if (new TextEncoder().encode(texte).length > TAILLE_MAX) throw new ErreurShopify("valeur trop grande (128 Ko maximum)", { temporaire: false });
  const metafields = [
    { ownerId: commande.id, namespace: "tadasong", key: "paroles", type: "json", value: texte, compareDigest: commande.digest },
    { ownerId: commande.id, namespace: "tadasong", key: "paroles_journal", type: "multi_line_text_field", value: journal, compareDigest: commande.digestJournal },
  ];
  const d = await graphql(env, M_ECRITURE, { metafields });
  const errs = d?.metafieldsSet?.userErrors || [];
  if (errs.some((e) => e.code === "STALE_OBJECT")) throw new Concurrence("modifié entre-temps");
  if (errs.length) throw new ErreurShopify(`metafieldsSet : ${errs.map((e) => e.code || e.message).join(", ")}`, { temporaire: false });
  return d.metafieldsSet.metafields;
}

/** Étiquettes : 2e appel, seulement après une écriture réussie. Une liste vide n’est pas envoyée. */
export async function changerEtiquettes(env, commande, ajouter, retirer) {
  ajouter = ajouter.filter((t) => !commande.tags.includes(t));
  retirer = retirer.filter((t) => commande.tags.includes(t));
  if (!ajouter.length && !retirer.length) return;
  let d;
  if (ajouter.length && retirer.length) d = await graphql(env, M_ETIQUETTES, { id: commande.id, ajouter, retirer });
  else if (ajouter.length) d = await graphql(env, M_AJOUT, { id: commande.id, ajouter });
  else d = await graphql(env, M_RETRAIT, { id: commande.id, retirer });
  const errs = [...(d?.ajout?.userErrors || []), ...(d?.retrait?.userErrors || [])];
  if (errs.length) throw new ErreurShopify(`étiquettes : ${errs.map((e) => e.message).join(", ")}`, { temporaire: false });
}
