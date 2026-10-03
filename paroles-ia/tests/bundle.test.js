// Le script de la page Atelier tel qu'il est VRAIMENT mis en ligne (après l'outil de mise en ligne de wrangler).
// Bug du 03/10/2026 : esbuild (option keep_names) ajoutait des appels __name(f, "f") dans le texte des fonctions
// servies par .toString() ; dans le navigateur, __name n'existait pas → « Chargement… » sans fin.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath, pathToFileURL } from "node:url";
import { PAGE_JS } from "../src/atelier/page.js";

const RACINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

/** Objet « tout-terrain » : remplace document, window, localStorage… (chaque propriété et chaque appel le renvoient). */
function faux() {
  const p = new Proxy(function () {}, {
    get: (t, k) => (k === Symbol.toPrimitive ? () => "" : k === "then" ? undefined : p),
    apply: () => p,
    construct: () => p,
    set: () => true,
  });
  return p;
}

/** Exécute le script comme le navigateur ; renvoie l'erreur __name éventuelle (les autres erreurs du faux DOM sont ignorées). */
async function erreurNom(js) {
  const f = faux();
  const contexte = vm.createContext({
    document: f, window: f, location: f, navigator: f, localStorage: f, sessionStorage: f, history: f,
    fetch: () => new Promise(() => {}), setTimeout, clearTimeout, setInterval, clearInterval, console,
  });
  const erreurs = [];
  try { vm.runInContext(js, contexte, { filename: "app.js" }); } catch (e) { erreurs.push(e); }
  await new Promise((r) => setTimeout(r, 20));
  return erreurs.find((e) => e && /__name/.test(String(e.message))) || null;
}

test("page Atelier : le script tient même si l'outil ajoute des appels __name (secours)", async () => {
  // simule keep_names : un appel __name au début du corps de atelierClient, comme esbuild le place
  const js = PAGE_JS.replace(/function atelierClient\(\) \{/, (m) => m + '\n  __name(atelierClient, "atelierClient");');
  assert.notEqual(js, PAGE_JS, "atelierClient introuvable dans PAGE_JS");
  assert.equal(await erreurNom(js), null);
});

test("page Atelier : le script mis en ligne (wrangler --dry-run) ne contient pas d'appel __name et démarre", async (t) => {
  const sortie = fs.mkdtempSync(path.join(os.tmpdir(), "atelier-bundle-"));
  const r = spawnSync("npx", ["wrangler", "deploy", "--dry-run", "-c", "wrangler.atelier.toml", "--outdir", sortie],
    { cwd: RACINE, encoding: "utf-8", timeout: 120000 });
  if (r.status !== 0) { t.skip("wrangler indisponible ici : " + (r.stderr || r.error || "").toString().slice(0, 200)); return; }
  const fichier = path.join(sortie, "index.js");
  const bundle = fs.readFileSync(fichier, "utf-8");
  const module = await import(pathToFileURL(fichier).href);
  const rep = await module.default.fetch(new Request("https://atelier.test/atelier/app.js"), { ATELIER_ACTIF: "oui" }, { waitUntil() {} });
  assert.equal(rep.status, 200);
  const js = await rep.text();
  assert.ok(js.includes("function atelierClient"), "app.js inattendu");
  assert.equal((js.match(/__name\(/g) || []).length, 0, "appels __name dans app.js : keep_names doit rester à false");
  assert.equal(await erreurNom(js), null);
  assert.ok(bundle.length > 0);
  fs.rmSync(sortie, { recursive: true, force: true });
});

test("page Atelier : chaque écran passe par remplacer() (vue.replaceChildren écrirait « null » ou « [object …] »)", () => {
  const appels = PAGE_JS.match(/vue\.replaceChildren\(/g) || [];
  assert.equal(appels.length, 1, "seule remplacer() doit appeler vue.replaceChildren");
  assert.ok(/function remplacer\(\) \{\n\s*vue\.replaceChildren\(\);/.test(PAGE_JS));
});
