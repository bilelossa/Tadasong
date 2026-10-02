// Tests de l’outil du Mac (outils/espace_paroles.py) et de l’export des listes, sur des copies FICTIVES.
// Le dossier personnel est remplacé par un dossier temporaire : ~/.tadasong n’est jamais touché.
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { verifierJeton } from "../src/jeton.js";

const RACINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
let tmp, home;
const py = (args, opts = {}) => spawnSync("python3", ["outils/espace_paroles.py", ...args], { cwd: RACINE, encoding: "utf8", env: { ...process.env, HOME: home }, ...opts });

before(() => {
  tmp = fs.mkdtempSync(path.join(process.env.TADASONG_TESTS_TMP || os.tmpdir(), "paroles-ia-"));
  home = path.join(tmp, "home");
  fs.mkdirSync(home);
  for (const d of ["1001", "1001-2"]) fs.cpSync(path.join(RACINE, "tests/donnees", d), path.join(tmp, d), { recursive: true });
});

after(() => fs.rmSync(tmp, { recursive: true, force: true }));

test("listes.json est à jour avec pipeline/controle_paroles.py", () => {
  const r = spawnSync("python3", ["outils/exporter_listes.py", "--verifier"], { cwd: RACINE, encoding: "utf8" });
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test("secret : créé en 600 sans être affiché ; mode tube refusé hors terminal", () => {
  const r = py(["secret"]);
  assert.equal(r.status, 0, r.stderr);
  const f = path.join(home, ".tadasong", "paroles.env");
  assert.equal(fs.statSync(f).mode & 0o777, 0o600);
  const valeur = fs.readFileSync(f, "utf8").match(/PAROLES_HMAC_SECRET=(\S+)/)[1];
  assert.ok(valeur.length >= 48);
  assert.ok(!r.stdout.includes(valeur));
  assert.equal(py(["secret"]).status, 2, "ne remplace pas un secret existant sans --remplacer");
  const tube = py(["secret", "--vers-wrangler"]);
  assert.equal(tube.status, 2);
  assert.ok(!tube.stdout.includes(valeur), "jamais affiché quand l’entrée n’est pas un vrai terminal");
});

test("lien : jeton valide pour le Worker, 30 jours", async () => {
  const r = py(["lien", path.join(tmp, "1001")]);
  assert.equal(r.status, 0, r.stderr);
  const lien = r.stdout.trim();
  assert.match(lien, /^https:\/\/tadasong\.com\/pages\/mes-paroles#c=[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/);
  const secret = fs.readFileSync(path.join(home, ".tadasong", "paroles.env"), "utf8").match(/PAROLES_HMAC_SECRET=(\S+)/)[1];
  const j = await verifierJeton(secret, lien.split("#c=")[1]);
  assert.equal(j.ok, true);
  assert.equal(j.commande, "1234567890");
  assert.equal(j.chanson, "TS-TEST-ADAM");
  assert.ok(Math.abs(j.expire - (Date.now() / 1000 + 30 * 86400)) < 60);
});

test("brief-ia : rien de privé ne part vers l’IA", () => {
  const r = py(["brief-ia", path.join(tmp, "1001")]);
  assert.equal(r.status, 0, r.stderr);
  for (const prive of ["exemple.invalid", "client-fictif", "1234567890", "gid://", "#TEST", "email"]) assert.ok(!r.stdout.includes(prive), prive);
  const b = JSON.parse(r.stdout);
  assert.deepEqual(b.regles.entourage_noms, ["Pixel"]);
  assert.deepEqual(b.regles.a_eviter_termes, ["araignées"]);
});

test("metachamp : refusé si le contrôle Python n’est pas au code 0", () => {
  const d = path.join(tmp, "casse");
  fs.cpSync(path.join(tmp, "1001"), d, { recursive: true });
  fs.writeFileSync(path.join(d, "paroles.txt"), fs.readFileSync(path.join(d, "paroles.txt"), "utf8").replace("casque argenté", "casque (argenté)"));
  const r = py(["metachamp", d]);
  assert.equal(r.status, 2);
  assert.match(r.stderr, /code 0/);
});

test("metachamp --actuel (E2b) puis appliquer (paroles validées → paroles.txt)", () => {
  const v1 = JSON.parse(py(["metachamp", path.join(tmp, "1001"), path.join(tmp, "1001-2")]).stdout);
  // la personne corrige à la main (E2b) : nouvelle version « humain », historique gardé
  const p = path.join(tmp, "1001", "paroles.txt");
  fs.writeFileSync(p, fs.readFileSync(p, "utf8").replace("casque argenté", "casque doré"));
  v1.chansons["TS-TEST-ADAM"].retouches_ia = 3;
  v1.chansons["TS-TEST-ADAM"].statut = "a_revoir";
  fs.writeFileSync(path.join(tmp, "actuel.json"), JSON.stringify(v1));
  const r = py(["metachamp", path.join(tmp, "1001"), "--actuel", path.join(tmp, "actuel.json")]);
  assert.equal(r.status, 0, r.stderr);
  const v2 = JSON.parse(r.stdout);
  const ch = v2.chansons["TS-TEST-ADAM"];
  assert.equal(ch.versions.length, 2);
  assert.equal(ch.versions[1].par, "humain");
  assert.equal(ch.version_courante, 2);
  assert.equal(ch.statut, "en_attente");
  assert.equal(ch.retouches_ia, 3, "les retouches IA restent comptées");
  assert.ok(v2.chansons["TS-TEST-THEO"], "l’autre chanson est gardée");
  // le client valide la version 2 (simulé), puis la routine recopie
  ch.statut = "validees";
  ch.valide_version = 2;
  ch.valide_le = "2026-10-12T09:05:00+02:00";
  ch.derogations = [{ code: "entourage.absent", forme: "Pixel", texte: "« Pixel » n’est plus cité (demande du client)" }];
  fs.writeFileSync(path.join(tmp, "valide.json"), JSON.stringify(v2));
  fs.writeFileSync(p, "ancienne version\n");
  const a = py(["appliquer", path.join(tmp, "1001"), path.join(tmp, "valide.json")]);
  assert.equal(a.status, 0, a.stderr);
  assert.match(fs.readFileSync(p, "utf8"), /casque doré/);
  assert.equal(fs.readFileSync(p + ".avant-espace", "utf8"), "ancienne version\n");
  const brief = JSON.parse(fs.readFileSync(path.join(tmp, "1001", "brief.json"), "utf8"));
  assert.equal(brief.validation, "client");
  assert.equal(brief.prenom_suno, "A-dam");
  assert.match(a.stdout, /Pixel/);
  // « à revoir » traité sans changer les paroles (ex. demande sur la musique) : --rouvrir
  v2.chansons["TS-TEST-THEO"].statut = "a_revoir";
  fs.writeFileSync(path.join(tmp, "theo.json"), JSON.stringify(v2));
  const ro = JSON.parse(py(["metachamp", path.join(tmp, "1001-2"), "--actuel", path.join(tmp, "theo.json"), "--rouvrir"]).stdout);
  assert.equal(ro.chansons["TS-TEST-THEO"].statut, "en_attente");
  assert.equal(ro.chansons["TS-TEST-THEO"].versions.length, 1);
  const pasValide = py(["appliquer", path.join(tmp, "1001-2"), path.join(tmp, "valide.json")]);
  assert.equal(pasValide.status, 2, "une chanson non validée n’est jamais recopiée");
});
