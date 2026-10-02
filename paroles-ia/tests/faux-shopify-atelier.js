// Faux serveurs locaux pour les tests du Worker « tadasong-atelier » : un faux Shopify (jeton « client credentials »,
// opérations de boutique/ROUTINE-CLOUD.md §2.11 : commandes, métachamps avec compareDigest, étiquettes, fichiers)
// et une fausse API « /fire » de routine. Données FICTIVES (Inès, Adam, Théo), aucun appel vers Internet.
import http from "node:http";
import crypto from "node:crypto";

function demarrer(gerer) {
  return new Promise((ok) => {
    const serveur = http.createServer(async (req, res) => {
      let corps = "";
      for await (const morceau of req) corps += morceau;
      let r;
      try { r = await gerer(req, corps); } catch (e) { r = { statut: 500, corps: { errors: [{ message: `erreur du faux serveur : ${e.message}` }] } }; }
      if (r.delai) await new Promise((x) => setTimeout(x, r.delai));
      if (r.couper) { req.socket.destroy(); return; }
      const texte = typeof r.corps === "string" ? r.corps : JSON.stringify(r.corps ?? {});
      if (r.surTexte) r.surTexte(texte);
      res.writeHead(r.statut || 200, { "content-type": r.type || "application/json", ...(r.entetes || {}) });
      res.end(texte);
    });
    serveur.listen(0, "127.0.0.1", () => ok({ serveur, url: `http://127.0.0.1:${serveur.address().port}` }));
  });
}

const empreinte = (v) => crypto.createHash("sha256").update(v).digest("hex");
const COUT = { requestedQueryCost: 12, actualQueryCost: 8, throttleStatus: { maximumAvailable: 2000, currentlyAvailable: 1992, restoreRate: 100 } };

// ------------------------------------------------------------------------------------------------ recherche
/** Petit moteur de recherche Shopify : termes séparés par des espaces (ET), « OR » entre groupes. */
function correspond(c, q) {
  return q.split(/\s+OR\s+/).some((groupe) => groupe.trim().split(/\s+/).every((terme) => {
    const neg = terme.startsWith("-");
    const t = neg ? terme.slice(1) : terme;
    let ok;
    let m;
    if (t === "financial_status:paid") ok = c.financier === "PAID";
    else if (t === "status:cancelled") ok = !!c.cancelledAt;
    else if ((m = /^tag:([a-z0-9-]+)$/.exec(t))) ok = c.tags.includes(m[1]);
    else if ((m = /^updated_at:>=(\d{4}-\d{2}-\d{2})$/.exec(t))) ok = c.updatedAt.slice(0, 10) >= m[1];
    else throw new Error(`terme de recherche inconnu du faux Shopify : ${terme}`);
    return neg ? !ok : ok;
  }));
}

// ------------------------------------------------------------------------------------------------ faux Shopify
export async function fauxShopifyAtelier({ clientId = "id-atelier-test", clientSecret = "secret-atelier-test" } = {}) {
  const etat = {
    commandes: new Map(),
    boutique: { id: "gid://shopify/Shop/7770001", mf: {} },
    fichiers: new Map(),
    cibles: new Map(),        // resourceUrl → { nom, taille }
    operations: [],           // noms des opérations reçues
    requetes: [],             // { op, query, variables }
    reponses: [],             // texte EXACT de chaque réponse GraphQL (contrôle du relais brut)
    jetonsValides: new Set(),
    pannes: 0,                // prochaines requêtes GraphQL en 503
    avantEcriture: [],        // fonctions appelées juste avant une écriture de métachamps, UNE par écriture (concurrence simulée)
    pretApres: 0,             // nombre de lectures AtelierEtatMp3 avant READY
    echecFichier: false,      // le prochain fichier passe FAILED
    tailleRecue: null,        // taille « reçue » par Shopify (sinon celle annoncée)
    refusEtiquette: false,
    prochainFichier: 900001,
  };

  const mfVue = (m, json) => (m ? (json ? { jsonValue: JSON.parse(m.value), compareDigest: m.digest, updatedAt: m.updatedAt } : { value: m.value, compareDigest: m.digest, updatedAt: m.updatedAt }) : null);
  const vueCommande = (c, champs) => {
    const o = { id: c.id, name: c.name, createdAt: c.createdAt, cancelledAt: c.cancelledAt, tags: [...c.tags] };
    if (champs === "atelier") {
      o.routine = mfVue(c.mf.routine, true);
      o.atelier = mfVue(c.mf.atelier, true);
    } else {
      Object.assign(o, {
        updatedAt: c.updatedAt, displayFinancialStatus: c.financier, displayFulfillmentStatus: c.tags.includes("livre") ? "FULFILLED" : "UNFULFILLED",
        closed: false, customAttributes: [], lineItems: { nodes: c.lignes },
        finFenetre: mfVue(c.mf.fin_fenetre, false) && { value: c.mf.fin_fenetre.value, compareDigest: c.mf.fin_fenetre.digest },
        paroles: c.mf.paroles ? { jsonValue: JSON.parse(c.mf.paroles.value), compareDigest: c.mf.paroles.digest } : null,
        journal: c.mf.paroles_journal ? { value: c.mf.paroles_journal.value, compareDigest: c.mf.paroles_journal.digest } : null,
        dossiers: { nodes: Object.entries(c.mf).map(([key, m]) => ({ key, type: m.type, value: m.value, compareDigest: m.digest, updatedAt: m.updatedAt })) },
      });
    }
    return o;
  };

  function ecrireMetachamps(liste) {
    if (etat.avantEcriture.length) etat.avantEcriture.shift()(); // une écriture concurrente par écriture reçue
    const erreurs = [];
    liste.forEach((m, i) => {
      const proprio = m.ownerId === etat.boutique.id ? etat.boutique : etat.commandes.get(m.ownerId);
      if (!proprio) { erreurs.push({ field: ["metafields", String(i), "ownerId"], message: "Owner does not exist", code: "INVALID" }); return; }
      const actuel = proprio.mf[m.key];
      if ("compareDigest" in m && (m.compareDigest === null ? !!actuel : !actuel || actuel.digest !== m.compareDigest)) {
        erreurs.push({ field: ["metafields", String(i), "compareDigest"], message: "The resource has been updated since it was loaded.", code: "STALE_OBJECT" });
      }
      if (m.type === "json") { try { JSON.parse(m.value); } catch { erreurs.push({ field: ["metafields", String(i), "value"], message: "Value is invalid JSON", code: "INVALID_VALUE" }); } }
    });
    if (erreurs.length) return { metafieldsSet: { metafields: [], userErrors: erreurs } };
    const faits = liste.map((m) => {
      const proprio = m.ownerId === etat.boutique.id ? etat.boutique : etat.commandes.get(m.ownerId);
      proprio.mf[m.key] = { value: m.value, type: m.type, digest: empreinte(m.value), updatedAt: new Date().toISOString() };
      if (proprio !== etat.boutique) proprio.updatedAt = new Date().toISOString();
      return { key: m.key, namespace: m.namespace, compareDigest: proprio.mf[m.key].digest, updatedAt: proprio.mf[m.key].updatedAt };
    });
    return { metafieldsSet: { metafields: faits, userErrors: [] } };
  }

  function pageDe(liste, premiers, apres) {
    const debut = apres ? Number(Buffer.from(apres, "base64").toString()) : 0;
    const morceau = liste.slice(debut, debut + premiers);
    const fin = debut + morceau.length;
    return { morceau, pageInfo: { hasNextPage: fin < liste.length, endCursor: morceau.length ? Buffer.from(String(fin)).toString("base64") : null } };
  }

  const { serveur, url } = await demarrer(async (req, corps) => {
    if (req.url === "/admin/oauth/access_token" && req.method === "POST") {
      const p = new URLSearchParams(corps);
      if (p.get("grant_type") !== "client_credentials" || p.get("client_id") !== clientId || p.get("client_secret") !== clientSecret) return { statut: 400, corps: { error: "invalid_client" } };
      const jeton = `jeton-atelier-${etat.jetonsValides.size + 1}`;
      etat.jetonsValides.add(jeton);
      return { corps: { access_token: jeton, scope: "write_orders,write_files,read_products", expires_in: 86399 } };
    }
    if (etat.pannes > 0) { etat.pannes--; return { statut: 503, type: "text/html", corps: "<html>Service Unavailable</html>" }; }
    if (req.url !== "/admin/api/2026-10/graphql.json" || req.method !== "POST") return { statut: 404, corps: { errors: "Not Found" } };
    if (!etat.jetonsValides.has(req.headers["x-shopify-access-token"])) return { statut: 401, corps: { errors: "[API] Invalid API key or access token" } };
    const { query, variables } = JSON.parse(corps);
    const op = /(?:query|mutation)\s+(\w+)/.exec(query)[1];
    etat.operations.push(op);
    etat.requetes.push({ op, query, variables });
    const brut = (data) => ({ corps: { data, extensions: { cost: COUT } }, surTexte: (t) => etat.reponses.push(t) });

    if (op === "AtelierCommandes") {
      // comme la vraie requête : $inverse obligatoire (Boolean!), pages de 50, « orders » AVANT « shop » dans la réponse
      if (typeof variables.inverse !== "boolean") return { corps: { errors: [{ message: "Variable $inverse of type Boolean! was provided invalid value", extensions: { code: "INVALID_VARIABLE" } }] } };
      const premiers = Number(/orders\(first: (\d+)/.exec(query)[1]);
      const liste = [...etat.commandes.values()].filter((c) => correspond(c, variables.q))
        .sort((a, b) => (variables.inverse ? b.createdAt.localeCompare(a.createdAt) : a.createdAt.localeCompare(b.createdAt)));
      const { morceau, pageInfo } = pageDe(liste, premiers, variables.apres);
      return brut({ orders: { pageInfo, nodes: morceau.map((c) => vueCommande(c, "atelier")) }, shop: { id: etat.boutique.id, passage: mfVue(etat.boutique.mf.passage, true) && { jsonValue: JSON.parse(etat.boutique.mf.passage.value), updatedAt: etat.boutique.mf.passage.updatedAt } } });
    }
    if (op === "AtelierCommande") {
      const c = etat.commandes.get(variables.id);
      return brut({ order: c ? vueCommande(c, "atelier") : null });
    }
    if (op === "RoutineLire" || op === "RoutineLireLeger") {
      const premiers = Number(/orders\(first: (\d+)/.exec(query)[1]);
      const liste = [...etat.commandes.values()].filter((c) => correspond(c, variables.q)).sort((a, b) => a.createdAt.localeCompare(b.createdAt));
      const { morceau, pageInfo } = pageDe(liste, premiers, variables.after);
      return brut({ shop: { id: etat.boutique.id }, orders: { pageInfo, nodes: morceau.map((c) => vueCommande(c, op === "RoutineLire" ? "complet" : "atelier")) } });
    }
    if (op === "RoutineEcrire" || op === "AtelierEcrire") return brut(ecrireMetachamps(variables.metafields));
    if (op === "AtelierEtiquette") {
      const c = etat.commandes.get(variables.id);
      if (etat.refusEtiquette) return brut({ tagsAdd: { node: null, userErrors: [{ field: ["id"], message: "refus simulé" }] } });
      if (!c.tags.includes("atelier-note")) c.tags.push("atelier-note");
      return brut({ tagsAdd: { node: { id: c.id }, userErrors: [] } });
    }
    if (op === "AtelierCibleMp3") {
      const [entree] = variables.input;
      const cle = `tmp/7770001/files/${crypto.randomUUID()}/${entree.filename}`;
      const resourceUrl = `https://shopify-staged-uploads.storage.googleapis.com/${cle}`;
      etat.cibles.set(resourceUrl, { nom: entree.filename, taille: Number(entree.fileSize) });
      return brut({ stagedUploadsCreate: { stagedTargets: [{ url: "https://shopify-staged-uploads.storage.googleapis.com/", resourceUrl,
        parameters: [{ name: "Content-Type", value: "audio/mpeg" }, { name: "success_action_status", value: "201" }, { name: "acl", value: "private" },
          { name: "key", value: cle }, { name: "x-goog-date", value: "20261012T093000Z" }, { name: "policy", value: "cG9saWN5LWZpY3RpdmU=" }] }], userErrors: [] } });
    }
    if (op === "AtelierEnregistrerMp3") {
      const [f] = variables.files;
      const cible = etat.cibles.get(f.originalSource);
      if (!cible) return brut({ fileCreate: { files: [], userErrors: [{ field: ["files", "0", "originalSource"], message: "Invalid source", code: "INVALID" }] } });
      const id = `gid://shopify/GenericFile/${etat.prochainFichier++}`;
      etat.fichiers.set(id, { id, nom: f.filename, taille: etat.tailleRecue ?? cible.taille, lectures: 0, echec: etat.echecFichier, supprime: false });
      etat.echecFichier = false;
      return brut({ fileCreate: { files: [{ id, fileStatus: "UPLOADED", url: null, mimeType: "audio/mpeg", originalFileSize: null }], userErrors: [] } });
    }
    if (op === "AtelierEtatMp3") {
      return brut({ nodes: variables.ids.map((id) => {
        const f = etat.fichiers.get(id);
        if (!f || f.supprime) return null;
        f.lectures++;
        if (f.echec) return { id, fileStatus: "FAILED", fileErrors: [{ code: "UNKNOWN", details: null, message: "fichier illisible" }], url: null, mimeType: "audio/mpeg", originalFileSize: null };
        if (f.lectures <= etat.pretApres) return { id, fileStatus: "PROCESSING", fileErrors: [], url: null, mimeType: "audio/mpeg", originalFileSize: null };
        return { id, fileStatus: "READY", fileErrors: [], url: `https://cdn.shopify.com/s/files/1/0777/0001/files/${f.nom}?v=1`, mimeType: "audio/mpeg", originalFileSize: f.taille };
      }) });
    }
    if (op === "AtelierSupprimerMp3") {
      const faits = variables.fileIds.filter((id) => etat.fichiers.has(id));
      for (const id of faits) etat.fichiers.get(id).supprime = true;
      return brut({ fileDelete: { deletedFileIds: faits, userErrors: [] } });
    }
    return { corps: { errors: [{ message: `opération inconnue du faux Shopify : ${op}` }] } };
  });

  let n = 0;
  return {
    url, etat, fermer: () => new Promise((ok) => serveur.close(ok)),
    ajouterCommande({ id, name, tags = [], routine, atelier, cancelledAt = null, financier = "PAID", createdAt, mf = {} }) {
      const gid = `gid://shopify/Order/${id}`;
      const quand = createdAt || new Date(Date.now() - (100 - ++n) * 60000).toISOString();
      const c = { id: gid, name: name || `#${String(id).slice(-4)}`, tags: [...tags], cancelledAt, financier, createdAt: quand, updatedAt: quand, mf: {},
        lignes: [{ id: `gid://shopify/LineItem/${id}1`, title: "Chanson personnalisée", quantity: 1, variant: { id: "gid://shopify/ProductVariant/1" }, customAttributes: [{ key: "_commande_id", value: "c_fictif" }] }] };
      const poser = (k, v, type = "json") => { const t = typeof v === "string" ? v : JSON.stringify(v); c.mf[k] = { value: t, type, digest: empreinte(t), updatedAt: quand }; };
      if (routine !== undefined) poser("routine", routine);
      if (atelier !== undefined) poser("atelier", atelier);
      for (const [k, v] of Object.entries(mf)) poser(k, v.value ?? v, v.type || "json");
      etat.commandes.set(gid, c);
      return c;
    },
    commande(id) { return etat.commandes.get(`gid://shopify/Order/${id}`); },
    atelier(id) { const m = etat.commandes.get(`gid://shopify/Order/${id}`).mf.atelier; return m ? JSON.parse(m.value) : null; },
    /** Modifie un métachamp « de l’extérieur » (autre appareil, autre passage) : son empreinte change. */
    modifier(id, cle, f) {
      const c = etat.commandes.get(`gid://shopify/Order/${id}`);
      const v = c.mf[cle] ? JSON.parse(c.mf[cle].value) : null;
      const t = JSON.stringify(f(v) ?? v);
      c.mf[cle] = { value: t, type: "json", digest: empreinte(t), updatedAt: new Date().toISOString() };
    },
    vider() { etat.operations.length = 0; etat.requetes.length = 0; etat.reponses.length = 0; },
    /** Boutique vide : plus aucune commande, aucun fichier, aucune cible (tests qui comptent tout). */
    effacerTout() { etat.commandes.clear(); etat.fichiers.clear(); etat.cibles.clear(); },
  };
}

// ------------------------------------------------------------------------------------------------ fausse routine
export async function fausseRoutine() {
  const etat = { appels: [], statut: 200 };
  const { serveur, url } = await demarrer(async (req, corps) => {
    etat.appels.push({ url: req.url, entetes: req.headers, corps: corps ? JSON.parse(corps) : null });
    if (req.headers.authorization !== "Bearer sk-ant-oat01-jeton-routine-test") return { statut: 401, corps: { type: "error", error: { type: "authentication_error", message: "invalid token" } } };
    if (etat.statut !== 200) return { statut: etat.statut, corps: { type: "error", error: { type: "api_error", message: "simulé" } } };
    return { corps: { type: "routine_fire", claude_code_session_id: "session_01TEST", claude_code_session_url: "https://claude.ai/code/session_01TEST" } };
  });
  return { url, etat, adresse: `${url}/v1/claude_code/routines/trig_01TEST/fire`, fermer: () => new Promise((ok) => serveur.close(ok)) };
}

// ------------------------------------------------------------------------------------------------ données fictives
export const CLE_ATELIER = "atl1_TEST-cle-atelier-fictive-0123456789abcdefABCDEF";
export const CLE_ROUTINE = "rtn1_TEST-cle-routine-fictive-0123456789abcdefABCDEF";
export const ORIGINE = "https://tadasong-atelier.exemple.workers.dev";

export function envDeTest(shop, extra = {}) {
  return {
    SHOPIFY_URL_BASE: shop.url,
    SHOPIFY_BOUTIQUE: "eak722-v2.myshopify.com",
    SHOPIFY_API_VERSION: "2026-10",
    SHOPIFY_CLIENT_ID: "id-atelier-test",
    SHOPIFY_CLIENT_SECRET: "secret-atelier-test",
    SHOPIFY_PAUSE_MS: "10",
    ATELIER_ACTIF: "oui",
    ATELIER_CLE: CLE_ATELIER,
    ROUTINE_CLE: CLE_ROUTINE,
    MP3_ATTENTE_MS: "300",
    MP3_INTERVALLE_MS: "40",
    ...extra,
  };
}

/** tadasong.routine (§2.5) fictif : Inès (Clip, à créer dans Suno). */
export function routineInes(dossier = "1042", extra = {}) {
  return {
    v: 1, maj_le: "2026-10-11T09:12:40+02:00", session: "https://claude.ai/code/session_01FICTIF", passage: null, etape: "en-production",
    chansons: [{
      id: "c_ines01", dossier, prenom: "Inès", pack: "clip", express: false, etape: "en-production", a_faire: "suno",
      texte: "Chanson à créer dans Suno (validée par le client le 11/10 à 8 h 10)", fin_fenetre: null, livraison_max: "2026-10-12T14:20:00+02:00",
      suno: { titre: "Inès et la licorne", style: "French children's pop, ukulele, joyful, native French pronunciation", paroles: "[Verse 1]\nI-nès galope sur sa licorne\n\n[Chorus]\nI-nès, I-nès !", prenom_chante: "I-nès", versions: 1 },
      mp3_attendu: { duree_min_s: 60, duree_max_s: 360 }, page_cadeau: null,
    }],
    demandes: [], notes_lues_jusqua: 0, infos: ["E2 envoyé le 10/10 à 19 h 12", "Validée par le client le 11/10 à 8 h 10"],
    ...extra,
  };
}

/** Adam (Premium) : demande de crédits en attente de votre « oui ». */
export function routineAdam(dossier = "1043") {
  return {
    v: 1, maj_le: "2026-10-11T09:12:40+02:00", session: null, passage: null, etape: "en-production",
    chansons: [{ id: "c_adam01", dossier, prenom: "Adam", pack: "premium", express: true, etape: "en-production", a_faire: "accord", texte: "Attend votre accord pour le dessin animé", fin_fenetre: null, livraison_max: "2026-10-12T09:00:00+02:00", page_cadeau: null }],
    demandes: [
      { id: "d_1043_k7q2", type: "credits_premium", chanson: "c_adam01", texte: "Dessin animé 3D d’Adam : environ 72 crédits (≈ 3,60 €). Solde : 143.", cout_credits: 72, choix: ["oui", "non"], le: "2026-10-11T09:12:00+02:00" },
      { id: "d_1043_q1", type: "doute", chanson: "c_adam01", texte: "Le client écrit « Adam » mais le questionnaire dit « Adem » : garder Adam ?", choix: ["oui", "non"], le: "2026-10-11T09:12:00+02:00" },
    ],
    notes_lues_jusqua: 0, infos: [],
  };
}

/** Théo (Chanson) : fenêtre de 12 h finie, à confirmer « aucune réponse ». */
export function routineTheo(dossier = "1044") {
  return {
    v: 1, maj_le: "2026-10-11T09:12:40+02:00", session: null, passage: null, etape: "paroles-envoyees",
    chansons: [{ id: "c_theo01", dossier, prenom: "Théo", pack: "chanson", express: false, etape: "paroles-envoyees", a_faire: "confirmer_aucune_reponse", texte: "Fenêtre finie : le client a-t-il répondu ?", fin_fenetre: "2026-10-11T07:15:00+02:00", livraison_max: "2026-10-12T19:01:00+02:00", page_cadeau: null }],
    demandes: [], notes_lues_jusqua: 0, infos: [],
  };
}

/** Appel direct du Worker (sans réseau) : renvoie statut, en-têtes, texte et JSON. */
export async function appeler(worker, env, methode, chemin, { corps, cookie, origine = ORIGINE, atelier = true, entetes = {}, type = "application/json", brut } = {}) {
  const h = { ...entetes };
  if (atelier) h["X-Atelier"] = "1";
  if (origine) h.Origin = origine;
  if (cookie) h.Cookie = cookie;
  if (corps !== undefined || brut !== undefined) h["Content-Type"] = type;
  const req = new Request(`${ORIGINE}${chemin}`, { method: methode, headers: h, body: brut !== undefined ? brut : corps === undefined ? undefined : JSON.stringify(corps) });
  const rep = await worker.fetch(req, env, { waitUntil() {} });
  const texte = await rep.text();
  let json = null;
  try { json = texte ? JSON.parse(texte) : null; } catch { /* page HTML, CSS… */ }
  return { statut: rep.status, entetes: rep.headers, texte, json };
}

/** Connexion avec la clé → valeur à mettre dans l’en-tête Cookie. */
export async function seConnecter(worker, env, cle = CLE_ATELIER, ip = "203.0.113.7") {
  const r = await appeler(worker, env, "POST", "/atelier/api/connexion", { corps: { cle }, entetes: { "CF-Connecting-IP": ip } });
  if (r.statut !== 204) throw new Error(`connexion refusée : ${r.statut} ${r.texte}`);
  return r.entetes.get("set-cookie").split(";")[0];
}
