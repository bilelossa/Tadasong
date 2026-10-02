// Faux serveurs locaux pour les tests : un faux Shopify (API Admin GraphQL + jeton « client credentials ») et une
// fausse API Anthropic. Aucune donnée réelle, aucun appel vers Internet.
import http from "node:http";
import crypto from "node:crypto";

function demarrer(gerer) {
  return new Promise((ok) => {
    const serveur = http.createServer(async (req, res) => {
      let corps = "";
      for await (const morceau of req) corps += morceau;
      let r;
      try { r = await gerer(req, corps); } catch (e) { r = { statut: 500, corps: { type: "error", error: { type: "api_error", message: `erreur du faux serveur : ${e.message}` } } }; }
      if (r.delai) await new Promise((x) => setTimeout(x, r.delai));
      if (r.couper) { req.socket.destroy(); return; }
      res.writeHead(r.statut || 200, { "content-type": "application/json", ...(r.entetes || {}) });
      res.end(typeof r.corps === "string" ? r.corps : JSON.stringify(r.corps ?? {}));
    });
    serveur.listen(0, "127.0.0.1", () => ok({ serveur, url: `http://127.0.0.1:${serveur.address().port}` }));
  });
}

const empreinte = (v) => crypto.createHash("sha256").update(v).digest("hex");

// ------------------------------------------------------------------------------------------------ faux Shopify
export async function fauxShopify({ clientId = "id-appli-test", clientSecret = "secret-appli-test" } = {}) {
  const etat = {
    commandes: new Map(),
    operations: [],      // noms des opérations GraphQL reçues
    jetonsDelivres: 0,
    jetonsValides: new Set(),
    pannes: 0,           // nombre de prochaines requêtes qui renvoient 503
    ralentir: 0,         // ms
    avantEcriture: null, // fonction(commande) appelée juste avant une écriture (concurrence simulée)
    derniereVariables: null,
  };
  const { serveur, url } = await demarrer(async (req, corps) => {
    if (etat.pannes > 0) { etat.pannes--; return { statut: 503, corps: { errors: "Service Unavailable" } }; }
    if (req.url === "/admin/oauth/access_token" && req.method === "POST") {
      const p = new URLSearchParams(corps);
      if (p.get("grant_type") !== "client_credentials" || p.get("client_id") !== clientId || p.get("client_secret") !== clientSecret) {
        return { statut: 400, corps: { error: "invalid_client" } };
      }
      const jeton = `jeton-cc-${++etat.jetonsDelivres}`;
      etat.jetonsValides.add(jeton);
      return { corps: { access_token: jeton, scope: "write_orders", expires_in: 86399 } };
    }
    if (req.url !== "/admin/api/2026-10/graphql.json" || req.method !== "POST") return { statut: 404, corps: { errors: "Not Found" } };
    if (!etat.jetonsValides.has(req.headers["x-shopify-access-token"])) return { statut: 401, corps: { errors: "[API] Invalid API key or access token" } };
    const { query, variables } = JSON.parse(corps);
    const op = /(?:query|mutation)\s+(\w+)/.exec(query)[1];
    etat.operations.push(op);
    etat.derniereVariables = variables;
    const r = { delai: etat.ralentir };
    if (op === "ParolesCommande") {
      const c = etat.commandes.get(variables.id);
      if (!c) return { ...r, corps: { data: { order: null } } };
      const mf = (k, json) => (c.mf[k] ? (json ? { jsonValue: JSON.parse(c.mf[k].value), compareDigest: c.mf[k].digest } : { value: c.mf[k].value, compareDigest: c.mf[k].digest }) : null);
      return { ...r, corps: { data: { order: { id: c.id, name: c.name, cancelledAt: c.cancelledAt, closed: c.closed, tags: [...c.tags], paroles: mf("paroles", true), journal: mf("paroles_journal", false) } } } };
    }
    if (op === "EnregistrerParoles") {
      const liste = variables.metafields;
      const c = etat.commandes.get(liste[0].ownerId);
      if (etat.avantEcriture) { const f = etat.avantEcriture; etat.avantEcriture = null; f(c); }
      const erreurs = [];
      for (const m of liste) {
        const actuel = c.mf[m.key];
        if (!("compareDigest" in m)) continue;
        if (m.compareDigest === null ? !!actuel : !actuel || actuel.digest !== m.compareDigest) {
          erreurs.push({ field: ["metafields", "0", "compareDigest"], message: "The resource has been updated since it was loaded.", code: "STALE_OBJECT" });
        }
        if (m.type === "json") { try { JSON.parse(m.value); } catch { erreurs.push({ field: ["value"], message: "invalid json", code: "INVALID_VALUE" }); } }
      }
      if (erreurs.length) return { ...r, corps: { data: { metafieldsSet: { metafields: [], userErrors: erreurs } } } };
      for (const m of liste) c.mf[m.key] = { value: m.value, digest: empreinte(m.value) };
      return { ...r, corps: { data: { metafieldsSet: { metafields: liste.map((m) => ({ key: m.key, compareDigest: c.mf[m.key].digest, updatedAt: new Date().toISOString() })), userErrors: [] } } } };
    }
    if (["EtiquettesParoles", "AjouterEtiquettes", "RetirerEtiquettes"].includes(op)) {
      const c = etat.commandes.get(variables.id);
      const data = {};
      if (variables.ajouter) { for (const t of variables.ajouter) if (!c.tags.includes(t)) c.tags.push(t); data.ajout = { node: { id: c.id }, userErrors: [] }; }
      if (variables.retirer) { c.tags = c.tags.filter((t) => !variables.retirer.includes(t)); data.retrait = { node: { id: c.id }, userErrors: [] }; }
      return { ...r, corps: { data } };
    }
    return { statut: 200, corps: { errors: [{ message: `opération inconnue ${op}` }] } };
  });
  return {
    url, etat, fermer: () => new Promise((ok) => serveur.close(ok)),
    ajouterCommande({ id, name = "#1001", tags = [], valeur, cancelledAt = null, closed = false }) {
      const gid = `gid://shopify/Order/${id}`;
      const c = { id: gid, name, tags: [...tags], cancelledAt, closed, mf: {} };
      if (valeur !== undefined) { const v = JSON.stringify(valeur); c.mf.paroles = { value: v, digest: empreinte(v) }; }
      etat.commandes.set(gid, c);
      return c;
    },
    commande(id) { return etat.commandes.get(`gid://shopify/Order/${id}`); },
    valeur(id) { const c = etat.commandes.get(`gid://shopify/Order/${id}`); return c.mf.paroles ? JSON.parse(c.mf.paroles.value) : null; },
    journal(id) { return etat.commandes.get(`gid://shopify/Order/${id}`).mf.paroles_journal?.value || ""; },
    modifierValeur(id, f) {
      const c = etat.commandes.get(`gid://shopify/Order/${id}`);
      const v = JSON.parse(c.mf.paroles.value);
      f(v);
      const t = JSON.stringify(v);
      c.mf.paroles = { value: t, digest: empreinte(t) };
    },
  };
}

// ------------------------------------------------------------------------------------------------ fausse API Anthropic
export function reponseIA(donnees, { stop_reason = "end_turn", entree = 3000, sortie = 800, model = "claude-sonnet-5-5", texte } = {}) {
  return {
    corps: {
      id: `msg_test_${crypto.randomUUID()}`, type: "message", role: "assistant", model,
      content: [{ type: "text", text: texte ?? JSON.stringify(donnees) }],
      stop_reason, stop_sequence: null, stop_details: stop_reason === "refusal" ? { type: "refusal", category: "general_harms", explanation: null } : null,
      usage: { input_tokens: entree, output_tokens: sortie },
    },
  };
}

export async function fausseIA() {
  const etat = { requetes: [], file: [], parDefaut: null };
  const { serveur, url } = await demarrer(async (req, corps) => {
    if (new URL(req.url, "http://x").pathname !== "/v1/messages" || req.method !== "POST") return { statut: 404, corps: { type: "error", error: { type: "not_found_error", message: "Not found" } } };
    const r = { entetes: req.headers, corps: JSON.parse(corps), adresse: req.url };
    etat.requetes.push(r);
    if (req.headers["x-api-key"] !== "cle-anthropic-test") return { statut: 401, corps: { type: "error", error: { type: "authentication_error", message: "invalid x-api-key" } } };
    const suivant = etat.file.length ? etat.file.shift() : etat.parDefaut;
    if (!suivant) return { statut: 500, corps: { type: "error", error: { type: "api_error", message: "file vide" } } };
    return typeof suivant === "function" ? suivant(r) : suivant;
  });
  return { url, etat, fermer: () => new Promise((ok) => serveur.close(ok)) };
}
