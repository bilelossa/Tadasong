// Port fidèle : le contrôle JavaScript du Worker doit trouver EXACTEMENT les mêmes problèmes bloquants que
// pipeline/controle_paroles.py sur les 40 cas fictifs de pipeline/tests_controle/cas/ (règles portées), et sur les cas
// du questionnaire v2 de cas_v2/ (français, anglais, espagnol, acheteur et chanson de langues différentes).
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { controler } from "../src/controle.js";

const RACINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

// Règles « À CORRIGER » du script Python portées dans le Worker (mêmes codes).
const PORTEES = new Set(["paroles.vides", "unicode.invisible", "unicode.tiret", "unicode.nfd", "balises.crochets",
  "balises.francais", "balises.traduite", "balises.dans_ligne", "balises.sans_crochets", "balises.repetition", "balises.absentes",
  "parentheses", "nombres", "symboles", "sigles", "abreviations", "prenom.sans_tiret", "prenom.casse",
  "prenom.orthographe", "prenom.forme", "prenom.accent", "prenom.tiret", "prenom.absent", "prenom.prononciation",
  "entourage.orthographe", "entourage.absent", "appellation.orthographe", "a_eviter", "marques", "marques.titre",
  "accords", "accords.pronom", "accords.point_median", "age", "occasion", "message_fin", "longueur.total",
  "titre.longueur", "titre.tiret", "titre.prenom"]);
// « structure.premium » n’existe plus (02/10/2026) : le Premium a la même structure que les autres packs. Si l’un des
// deux contrôles l’émettait encore, le cas 40 (Premium à structure complète) ferait échouer la comparaison.
// Règles propres au Worker (plus strictes, voulues) : un titre est obligatoire pour une version IA ; marques
// découpées ou épelées, autre alphabet, gros mots, adresse épelée, proche inventé, autre prénom (src/securite.json,
// à reprendre dans le script Python).
const PROPRES_AU_WORKER = new Set(["titre.absent", "marques.decoupee", "unicode.alphabet", "grossierete", "securite.lien",
  "entourage.invente", "prenom.chante_autre"]);

const cas = JSON.parse(execFileSync("python3", ["tests/parite_python.py"], { cwd: RACINE, encoding: "utf8", maxBuffer: 1 << 26 }));

test("les 40 cas fictifs du contrôle Python sont lus", () => {
  assert.ok(cas.length >= 40);
  assert.ok(cas.some((c) => c.cas.startsWith("40_") && c.brief_ia.regles.pack === "premium"), "cas 40 Premium absent");
  assert.deepEqual(cas.filter((c) => c.erreur), []);
});

test("cas v2 lus : français, anglais, espagnol, acheteur français et chanson espagnole", () => {
  const v2 = cas.filter((c) => c.v2);
  assert.ok(v2.length >= 9, `${v2.length} cas v2`);
  for (const [lp, lc] of [["fr", "fr"], ["en", "en"], ["es", "es"], ["es", "fr"]]) {
    assert.ok(v2.some((c) => c.langue === lp && c.langue_client === lc && c.brief_ia.regles.langue === lp), `${lp}/${lc} absent`);
  }
  // les pièges anglais et espagnols bloquent bien (balise traduite, marque internationale, À éviter…)
  for (const nom of ["44_", "46_"]) assert.ok(v2.find((c) => c.cas.startsWith(nom)).constats.some((x) => x.niveau === "a_corriger"), nom);
});

for (const c of cas) {
  test(`même verdict que Python : ${c.cas}${c.v2 ? ` (${c.langue}/${c.langue_client})` : ""}`, () => {
    const py = new Set(c.constats.filter((x) => x.niveau === "a_corriger" && PORTEES.has(x.controle)).map((x) => x.controle));
    const r = controler({ paroles: c.paroles, titre: c.titre, prenomChante: c.prenom_chante, regles: c.brief_ia.regles });
    const js = new Set(r.problemes.map((p) => p.code).filter((x) => !PROPRES_AU_WORKER.has(x)));
    assert.deepEqual([...js].sort(), [...py].sort());
  });
}

test("temps de calcul du contrôle, dans les 3 langues (le Worker gratuit a 10 ms de CPU par requête)", () => {
  let pire = 0;
  for (const c of cas) {
    const args = { paroles: c.paroles, titre: c.titre, prenomChante: c.prenom_chante, regles: c.brief_ia.regles };
    controler(args); // préchauffage
    const t0 = performance.now();
    for (let i = 0; i < 5; i++) controler(args);
    pire = Math.max(pire, (performance.now() - t0) / 5);
  }
  console.log(`  contrôle JS : ${pire.toFixed(2)} ms au pire (moyenne de 5 passages, après préchauffage)`);
  assert.ok(pire < 5, `contrôle trop lent : ${pire} ms`);
});
