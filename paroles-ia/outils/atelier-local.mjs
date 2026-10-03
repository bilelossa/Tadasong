// Atelier en local, pour le regarder dans un vrai navigateur SANS Shopify ni Cloudflare :
// le Worker (src/atelier/index.js) tourne dans Node, branché sur le faux Shopify des tests (données FICTIVES).
// Lancer : node paroles-ia/outils/atelier-local.mjs   → http://localhost:8799/atelier
// Clé de connexion : CLE_ATELIER de tests/faux-shopify-atelier.js (clé de test, jamais la vraie).
// Créé le 03/10/2026 après le bug « Chargement… » sans fin (la page n'avait jamais tourné dans un navigateur).
import http from "node:http";
import worker from "../src/atelier/index.js";
import { fauxShopifyAtelier, envDeTest, routineInes, routineAdam, routineTheo } from "../tests/faux-shopify-atelier.js";
import crypto from "node:crypto";

const PORT = Number(process.env.PORT || 8799);
const shop = await fauxShopifyAtelier();
const env = { ...envDeTest(shop), SHOPIFY_PAUSE_MS: "0" };

// Commandes fictives : une de chaque écran (Suno à faire, accord Premium + doute, « le client a-t-il répondu ? », livrée)
shop.ajouterCommande({ id: 9001042, name: "#1042", tags: ["en-production"], routine: routineInes("1042") });
shop.ajouterCommande({ id: 9001043, name: "#1043", tags: ["en-production", "express"], routine: routineAdam("1043") });
shop.ajouterCommande({ id: 9001044, name: "#1044", tags: ["paroles-envoyees"], routine: routineTheo("1044") });
// deux chansons dans la même commande (liste « Chanson concernée » de la note)
const deux = routineInes("1046");
deux.chansons.push({ ...deux.chansons[0], id: "c_noe01", prenom: "Noé", suno: { ...deux.chansons[0].suno, titre: "Noé le pirate", prenom_chante: "No-é" } });
shop.ajouterCommande({ id: 9001046, name: "#1046", tags: ["en-production"], routine: deux });
shop.ajouterCommande({ id: 9001045, name: "#1045", tags: ["livre"], routine: { v: 1, etape: "livre", chansons: [{ id: "c_lea01", dossier: "1045", prenom: "Léa", pack: "chanson", etape: "livre", a_faire: null }], demandes: [], notes_lues_jusqua: 0, infos: [] } });
// « Dernier passage » : même forme que celui écrit par la vraie routine le 03/10/2026
const passage = JSON.stringify({ v: 1, le: new Date(Date.now() - 20 * 60000).toISOString(), session: null, resume: "rien à faire", higgsfield: { solde: 312.38, le: new Date().toISOString() } });
shop.etat.boutique.mf.passage = { value: passage, type: "json", digest: crypto.createHash("sha256").update(passage).digest("hex"), updatedAt: new Date().toISOString() };

http.createServer(async (req, res) => {
  let corps = [];
  for await (const m of req) corps.push(m);
  const url = `http://localhost:${PORT}${req.url}`;
  const entetes = new Headers();
  for (const [k, v] of Object.entries(req.headers)) entetes.set(k, Array.isArray(v) ? v.join(", ") : v);
  entetes.set("cf-connecting-ip", "127.0.0.1");
  const demande = new Request(url, { method: req.method, headers: entetes, body: ["GET", "HEAD"].includes(req.method) ? undefined : Buffer.concat(corps) });
  let rep;
  try { rep = await worker.fetch(demande, env, { waitUntil() {} }); } catch (e) { res.writeHead(500); res.end(String(e && e.stack || e)); return; }
  const h = {};
  rep.headers.forEach((v, k) => { if (k !== "set-cookie") h[k] = v; });
  const cookies = rep.headers.getSetCookie ? rep.headers.getSetCookie() : [];
  if (cookies.length) h["set-cookie"] = cookies;
  res.writeHead(rep.status, h);
  res.end(Buffer.from(await rep.arrayBuffer()));
}).listen(PORT, "127.0.0.1", () => console.log(`Atelier local : http://localhost:${PORT}/atelier`));
