// Tests du pont de la routine (Worker « tadasong-atelier », boutique/ROUTINE-CLOUD.md §3.5) contre un faux Shopify.
// Données FICTIVES. Lancer : npm test   (depuis paroles-ia/)
import { test, before, after, beforeEach, describe } from "node:test";
import assert from "node:assert/strict";
import worker from "../src/atelier/index.js";
import { reinitialiserLimites } from "../src/atelier/session.js";
import { PONT_REQUETES_PAR_MINUTE, PONT_MAX_OCTETS } from "../src/atelier/pont.js";
import { fauxShopifyAtelier, envDeTest, appeler, routineInes, CLE_ROUTINE, CLE_ATELIER } from "./faux-shopify-atelier.js";

let shop, env;
before(async () => {
  shop = await fauxShopifyAtelier();
  env = envDeTest(shop);
  for (let i = 0; i < 12; i++) shop.ajouterCommande({ id: String(5000 + i), tags: i === 11 ? ["livre"] : ["en-production"], routine: routineInes(String(5000 + i)) });
});
after(() => shop.fermer());
beforeEach(() => {
  reinitialiserLimites();
  shop.etat.pannes = 0;
  shop.etat.avantEcriture.length = 0;
  shop.vider();
});

const pont = (methode, chemin, { corps, cle = CLE_ROUTINE, brut, e = env } = {}) =>
  appeler(worker, e, methode, chemin, { corps, brut, atelier: false, origine: null, entetes: cle === null ? {} : { Authorization: `Bearer ${cle}` } });

const mf = (extra = {}) => ({ ownerId: "gid://shopify/Order/5000", namespace: "tadasong", key: "dossier", type: "json", value: JSON.stringify({ v: 1, dossier: "5000", fichiers: {} }), compareDigest: null, ...extra });

describe("pont : clé", () => {
  test("sans clé → 401 cle_absente ; mauvaise clé → 401 cle_invalide ; bonne clé → { ok, v: 1 }", async () => {
    const sans = await pont("GET", "/routine/v1/sante", { cle: null });
    assert.equal(sans.statut, 401);
    assert.equal(sans.json.code, "cle_absente");
    const mauvaise = await pont("GET", "/routine/v1/sante", { cle: "rtn1_une-autre-cle-fictive-0123456789abcdefABCDEF" });
    assert.equal(mauvaise.statut, 401);
    assert.equal(mauvaise.json.code, "cle_invalide");
    const ok = await pont("GET", "/routine/v1/sante");
    assert.equal(ok.statut, 200);
    assert.deepEqual(ok.json, { ok: true, v: 1 });
  });

  test("la clé de l’Atelier n’ouvre pas le pont ; un cookie non plus", async () => {
    assert.equal((await pont("GET", "/routine/v1/sante", { cle: CLE_ATELIER })).statut, 401);
    const r = await appeler(worker, env, "GET", "/routine/v1/sante", { cookie: "atl_s=nimporte.quoi", origine: null, atelier: false });
    assert.equal(r.json.code, "cle_absente");
  });

  test("ROUTINE_CLE absente ou trop courte dans Cloudflare : tout est refusé", async () => {
    for (const ROUTINE_CLE of [undefined, "", "rtn1_court"]) {
      const e = { ...env, ROUTINE_CLE };
      assert.equal((await pont("GET", "/routine/v1/sante", { e, cle: ROUTINE_CLE || "rtn1_court" })).statut, 401);
    }
  });

  test("pas de CORS sur le pont", async () => {
    const r = await pont("GET", "/routine/v1/sante");
    assert.equal(r.entetes.get("access-control-allow-origin"), null);
  });
});

describe("pont : lire", () => {
  test("relais BRUT de RoutineLire : pages de 10, shop.id, curseur", async () => {
    const r = await pont("POST", "/routine/v1/lire", { corps: { requete: "financial_status:paid -status:cancelled -tag:livre", apres: null, leger: false } });
    assert.equal(r.statut, 200);
    assert.equal(r.texte, shop.etat.reponses.at(-1), "réponse de Shopify relayée octet pour octet");
    const q = shop.etat.requetes.at(-1);
    assert.equal(q.op, "RoutineLire");
    assert.match(q.query, /orders\(first: 10, after: \$after/);
    assert.match(q.query, /shop \{ id \}/);
    assert.deepEqual(q.variables, { q: "financial_status:paid -status:cancelled -tag:livre", after: null });
    assert.equal(r.json.data.shop.id, "gid://shopify/Shop/7770001");
    assert.equal(r.json.data.orders.nodes.length, 10);
    assert.equal(r.json.data.orders.pageInfo.hasNextPage, true);
    assert.ok(r.json.extensions.cost, "rien n’est retiré de la réponse");
    const suite = await pont("POST", "/routine/v1/lire", { corps: { requete: "financial_status:paid -status:cancelled -tag:livre", apres: r.json.data.orders.pageInfo.endCursor } });
    assert.equal(suite.json.data.orders.nodes.length, 1);
    assert.equal(suite.json.data.orders.pageInfo.hasNextPage, false);
  });

  test("lecture légère (RoutineLireLeger, 50 par page) : routine et atelier seulement", async () => {
    const r = await pont("POST", "/routine/v1/lire", { corps: { requete: "tag:en-production", leger: true } });
    assert.equal(r.statut, 200);
    assert.equal(shop.etat.requetes.at(-1).op, "RoutineLireLeger");
    assert.match(shop.etat.requetes.at(-1).query, /orders\(first: 50/);
    assert.equal(r.json.data.orders.nodes.length, 11);
    assert.equal(r.json.data.orders.nodes[0].routine.jsonValue.chansons[0].prenom, "Inès");
    assert.equal(r.texte, shop.etat.reponses.at(-1));
  });

  test("requêtes mal formées → 400 ; mauvaise méthode → 405 ; route inconnue → 404", async () => {
    for (const corps of [{}, { requete: "" }, { requete: "tag:x\nOR 1" }, { requete: 12 }, { requete: "tag:a", apres: 3 }, { requete: "tag:a", apres: "pas un curseur !" }, { requete: "tag:a", leger: "oui" }, { requete: "x".repeat(1001) }]) {
      const r = await pont("POST", "/routine/v1/lire", { corps });
      assert.equal(r.statut, 400, JSON.stringify(corps).slice(0, 60));
      assert.equal(r.json.code, "requete_invalide");
    }
    assert.equal((await pont("POST", "/routine/v1/lire", { brut: "pas du json" })).json.code, "requete_invalide");
    assert.equal((await pont("GET", "/routine/v1/lire")).statut, 405);
    assert.equal((await pont("POST", "/routine/v1/sante", { corps: {} })).statut, 405);
    assert.equal((await pont("POST", "/routine/v1/etiquettes", { corps: {} })).statut, 404);
    assert.equal(shop.etat.requetes.length, 0, "rien n’est parti vers Shopify");
  });

  test("Shopify en panne (503 deux fois) → 503 shopify_indisponible", async () => {
    shop.etat.pannes = 2;
    const r = await pont("POST", "/routine/v1/lire", { corps: { requete: "tag:livre" } });
    assert.equal(r.statut, 503);
    assert.equal(r.json.code, "shopify_indisponible");
  });

  test("une panne passagère (503 une fois) est réessayée", async () => {
    shop.etat.pannes = 1;
    assert.equal((await pont("POST", "/routine/v1/lire", { corps: { requete: "tag:livre" } })).statut, 200);
  });
});

describe("pont : écrire (liste blanche figée)", () => {
  test("création d’un dossier (compareDigest null) : relais brut de RoutineEcrire", async () => {
    const r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf()] } });
    assert.equal(r.statut, 200);
    assert.equal(r.texte, shop.etat.reponses.at(-1));
    assert.equal(shop.etat.requetes.at(-1).op, "RoutineEcrire");
    assert.deepEqual(r.json.data.metafieldsSet.userErrors, []);
    assert.equal(JSON.parse(shop.commande("5000").mf.dossier.value).dossier, "5000");
  });

  test("STALE_OBJECT relayé tel quel (jamais d’écrasement)", async () => {
    const r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf({ ownerId: "gid://shopify/Order/5001", key: "routine", value: "{\"v\":1}", compareDigest: "empreinte-perimee" })] } });
    assert.equal(r.statut, 200);
    assert.equal(r.json.data.metafieldsSet.userErrors[0].code, "STALE_OBJECT");
    assert.equal(JSON.parse(shop.commande("5001").mf.routine.value).chansons[0].prenom, "Inès", "valeur intacte");
  });

  test("toutes les clés permises passent, avec leur type", async () => {
    const o = "gid://shopify/Order/5002";
    const lots = [
      ["dossier", "json"], ["dossier_2", "json"], ["dossier_9", "json"], ["paroles", "json"],
      ["paroles_journal", "multi_line_text_field"],
    ];
    for (const [key, type] of lots) {
      const r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [{ ownerId: o, namespace: "tadasong", key, type, value: type === "json" ? "{}" : "ligne 1\nligne 2", compareDigest: null }] } });
      assert.equal(r.statut, 200, key);
      assert.deepEqual(r.json.data.metafieldsSet.userErrors, [], key);
    }
    const fin = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [{ ownerId: o, namespace: "tadasong", key: "fin_fenetre", type: "single_line_text_field", value: "2026-10-12T21:15:00+02:00" }] } });
    assert.equal(fin.statut, 200, "fin_fenetre : compareDigest facultatif");
    const passage = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [{ ownerId: "gid://shopify/Shop/7770001", namespace: "tadasong", key: "passage", type: "json", value: JSON.stringify({ le: "2026-10-12T09:07:00+02:00", resume: "2 choses à faire" }) }] } });
    assert.equal(passage.statut, 200, "métachamp de boutique « passage »");
    assert.equal(JSON.parse(shop.etat.boutique.mf.passage.value).resume, "2 choses à faire");
  });

  test("tout le reste → 403 cle_interdite (atelier, autre espace, autre type, autre propriétaire)", async () => {
    const interdits = [
      mf({ key: "atelier" }),                        // écrit SEULEMENT par la page
      mf({ key: "page_cadeau" }),
      mf({ key: "dossier_1" }), mf({ key: "dossier_10" }),
      mf({ namespace: "custom" }),
      mf({ type: "multi_line_text_field" }),
      mf({ key: "paroles_journal", type: "json" }),
      mf({ ownerId: "gid://shopify/Customer/5000" }),
      mf({ ownerId: "gid://shopify/Order/5000/../Shop/1" }),
      mf({ ownerId: "gid://shopify/Shop/7770001" }),  // boutique : seulement « passage »
      mf({ key: "passage" }),                        // « passage » : seulement sur la boutique
    ];
    for (const m of interdits) {
      const r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf(), m] } });
      assert.equal(r.statut, 403, `${m.ownerId} ${m.namespace}.${m.key} ${m.type}`);
      assert.equal(r.json.code, "cle_interdite");
    }
    assert.equal(shop.etat.requetes.length, 0, "aucune écriture partielle : rien n’est parti vers Shopify");
  });

  test("compareDigest obligatoire (sauf fin_fenetre et passage) ; champs inconnus refusés", async () => {
    const { compareDigest, ...sansDigest } = mf();
    assert.equal(compareDigest, null);
    let r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [sansDigest] } });
    assert.equal(r.statut, 400);
    assert.match(r.json.detail, /compareDigest obligatoire/);
    r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [{ ...mf({ key: "paroles_journal", type: "multi_line_text_field", value: "x" }), compareDigest: undefined }] } });
    assert.equal(r.statut, 400, "undefined disparaît du JSON : compareDigest absent");
    r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf({ compareDigest: 12 })] } });
    assert.equal(r.statut, 400);
    r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf({ id: "gid://shopify/Metafield/1" })] } });
    assert.equal(r.statut, 400);
    r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf({ value: { v: 1 } })] } });
    assert.equal(r.statut, 400, "la valeur est un texte JSON, pas un objet");
  });

  test("1 à 5 métachamps par appel", async () => {
    assert.equal((await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [] } })).statut, 400);
    assert.equal((await pont("POST", "/routine/v1/ecrire", { corps: { metafields: mf() } })).statut, 400);
    const six = ["dossier", "dossier_2", "dossier_3", "dossier_4", "dossier_5", "dossier_6"].map((key) => mf({ ownerId: "gid://shopify/Order/5003", key }));
    assert.equal((await pont("POST", "/routine/v1/ecrire", { corps: { metafields: six } })).statut, 400);
    const r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: six.slice(0, 5) } });
    assert.equal(r.statut, 200);
    assert.equal(r.json.data.metafieldsSet.metafields.length, 5);
  });

  test("plafonds : dossier 120 000 octets, routine 16 000, corps 400 000 → 413 trop_grand", async () => {
    const texte = (n) => JSON.stringify({ t: "é".repeat(n) }); // « é » = 2 octets
    let r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf({ value: texte(60000) })] } });
    assert.equal(r.statut, 413);
    assert.equal(r.json.code, "trop_grand");
    r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf({ ownerId: "gid://shopify/Order/5004", value: texte(59000) })] } });
    assert.equal(r.statut, 200, "≈ 118 000 octets : accepté");
    r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf({ key: "routine", value: texte(8000) })] } });
    assert.equal(r.statut, 413);
    const gros = ["dossier", "dossier_2", "dossier_3", "dossier_4"].map((key) => mf({ key, value: "x".repeat(110000) }));
    r = await pont("POST", "/routine/v1/ecrire", { corps: { metafields: gros } });
    assert.equal(r.statut, 413, "corps > 400 000 octets");
    assert.equal(PONT_MAX_OCTETS, 400000);
  });

  test("limite : 120 requêtes par minute (réglable pour le test) → 429", async () => {
    assert.equal(PONT_REQUETES_PAR_MINUTE, 120);
    const e = { ...env, PONT_REQUETES_PAR_MINUTE: "5" };
    for (let i = 0; i < 5; i++) assert.equal((await pont("GET", "/routine/v1/sante", { e })).statut, 200);
    const r = await pont("GET", "/routine/v1/sante", { e });
    assert.equal(r.statut, 429);
    assert.equal(r.json.code, "trop_de_requetes");
  });

  test("ATELIER_ACTIF = non (ou absent) coupe aussi le pont → 503 atelier_coupe", async () => {
    for (const ATELIER_ACTIF of ["non", undefined]) {
      const r = await pont("POST", "/routine/v1/lire", { corps: { requete: "tag:livre" }, e: { ...env, ATELIER_ACTIF } });
      assert.equal(r.statut, 503);
      assert.equal(r.json.code, "atelier_coupe");
    }
  });
});

describe("pont : journaux", () => {
  test("une ligne par appel, sans clé, sans valeur, sans prénom", async () => {
    const lignes = [];
    const avant = { log: console.log, warn: console.warn, error: console.error };
    console.log = console.warn = console.error = (...a) => lignes.push(a.join(" "));
    try {
      await pont("POST", "/routine/v1/lire", { corps: { requete: "tag:en-production" } });
      await pont("POST", "/routine/v1/ecrire", { corps: { metafields: [mf({ ownerId: "gid://shopify/Order/5005", value: JSON.stringify({ prenom: "Prénom-Secret-Inès", paroles: "Paroles secrètes" }) })] } });
      await pont("GET", "/routine/v1/sante", { cle: "rtn1_mauvaise-cle-fictive-0123456789abcdefABCDEF" });
    } finally {
      Object.assign(console, avant);
    }
    assert.equal(lignes.length, 3);
    const tout = lignes.join("\n");
    for (const interdit of [CLE_ROUTINE, "rtn1_", "Bearer", "Inès", "Paroles secrètes", "tag:en-production"]) assert.ok(!tout.includes(interdit), `« ${interdit} » dans les journaux`);
    const ecrire = JSON.parse(lignes[1]);
    assert.equal(ecrire.action, "ecrire");
    assert.equal(ecrire.commande, "5005");
    assert.equal(ecrire.metachamps, 1);
    assert.ok(Number.isInteger(ecrire.ms));
  });
});
