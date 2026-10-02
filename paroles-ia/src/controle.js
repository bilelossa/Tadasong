// Contrôle rapide des paroles réécrites par l’IA, AVANT de les montrer au client.
// Port fidèle des règles bloquantes (« À CORRIGER ») de pipeline/controle_paroles.py : mêmes codes, mêmes listes
// (listes.json), même logique. Les règles qui demandent l’analyse fine du questionnaire (découpage de l’Entourage,
// termes « À éviter », noms exemptés) sont calculées UNE fois par le script Python au moment de l’email E2 et
// rangées dans brief_ia.regles : le Worker ne les recalcule pas.
// Non portés (le contrôle Python complet reste le juge final au passage de 9 h / 19 h, avant Suno) : accords
// il/elle, questions de prononciation, passions/qualités (simples avertissements), mode B « tel quel » détaillé, style.
import {
  L, canon, fold, cle, pfold, mots, dehyph, lignePliee, estMajuscule, estMinuscule, toutMajuscules, levenshtein,
  racine, motsContenu, enLettres, ordinal, romain, NOMBRE_RE, suggestionNombre, syllabesMot, syllabesLigne,
  FAMILLE_DE, groupeAppel, correspond, extrait, PARENTHESES_SPECIALES, CROCHETS_SPECIAUX, WORD_RE, LETTRES_RE, STOP,
} from "./texte.js";
import SECURITE from "./securite.json" with { type: "json" };

const IGNORABLES = new Set(L.ignorables);
const MARQUES_MOTS_COURANTS = new Set(L.marques_mots_courants);
const MARQUES_FORME_EXACTE = new Set(L.marques_forme_exacte);
const ARTISTES = new Set(L.artistes);
const FIGEES = new Set(L.figees_eviter.map(([a, b]) => a + " " + b));

// Variantes des marques découpées une fois pour toutes (économie de temps de calcul dans le Worker).
const MARQUES = L.marques.map(([nom, variantes, pp]) => ({
  nom, pp, variantes: [nom, ...variantes].map((v) => {
    const parts = (canon(v).match(LETTRES_RE) || []).map(cle).filter(Boolean);
    return { v, parts, kv: parts.join(""), canonV: canon(v) };
  }).filter((x) => x.kv.length >= 3),
}));
// Index par première lettre : seules les variantes qui peuvent commencer sur un mot du vers sont essayées
// (au lieu des 181 variantes à chaque vers : c’était la plus grosse dépense de calcul du contrôle).
const MARQUES_PAR_INITIALE = new Map();
MARQUES.forEach((m, mi) => m.variantes.forEach((x, vi) => {
  const l = MARQUES_PAR_INITIALE.get(x.kv[0]) || [];
  l.push([mi, vi, x.kv]);
  MARQUES_PAR_INITIALE.set(x.kv[0], l);
}));

const BALISES_EN = L.balises_en.map((m, i) => [new RegExp("^(?:" + m + ")$"), L.balises_en_types[i]]);
const MODIFS_EN = new RegExp("^(?:" + L.modifs_en + ")$");
const BALISES_FR = L.balises_fr.map(([m, t, s]) => [new RegExp("^(?:" + m + ")$"), t, s]);
const ENTETE_SANS_CROCHETS = new RegExp("^(?:" + L.entete_sans_crochets + ")$");
const SYMBOLES_RE = /[%&+=@#*_/\\|<>{}~^$€£°§·•\p{So}]/gu;
const echapper = (x) => x.replace(/[\\\]^-]/g, "\\$&");
const CROCHETS_RE = new RegExp(`[${echapper([...CROCHETS_SPECIAUX].join(""))}]`, "u");
const PARENTHESES_RE = new RegExp(`[${echapper([...PARENTHESES_SPECIALES].join(""))}]`, "u");
const TIRET_DANS_MOT = new RegExp(`(?<=\\p{L})[${L.tirets}](?=\\p{L})`, "u");
const NON_LATIN = /(?=\p{L})\P{Script=Latin}/u;
const GROS_MOTS = new Set(SECURITE.gros_mots);
const GROS_EXPRESSIONS = SECURITE.gros_mots_expressions.map((x) => ` ${x} `);
const ADRESSE_EPELEE = new RegExp(SECURITE.adresse_epelee);
const HAMECONNAGE = SECURITE.hameconnage.map((x) => new RegExp(`(?:^| )${x}(?: |$)`));
const CONSIGNES = SECURITE.consignes.map((x) => ` ${x}`);
const COMMUNS_MAJ = new Set(SECURITE.noms_communs_majuscule);
// mots de parenté ou d’amitié (et animaux de compagnie) après lesquels vient souvent un prénom : « Tata Julie »
const PROCHES = new Set([...Object.values(L.familles).flat(), ...Object.values(L.appellations).flat(), ...SECURITE.proches_extra].map((x) => fold(x)));

// ------------------------------------------------------------------------------------------------ lecture
export function classerBalise(contenu) {
  const t = fold(contenu).split(/[:|]| - /)[0].trim();
  for (const [re, type] of BALISES_EN) if (re.test(t)) return { sorte: "en", type };
  if (MODIFS_EN.test(t)) return { sorte: "en", type: "modif" };
  for (const [re, type, sugg] of BALISES_FR) {
    if (re.test(t)) {
      const num = /\d+/.exec(t);
      return { sorte: "fr", type, suggestion: sugg.replace("{n}", num ? num[0] : "1") };
    }
  }
  return { sorte: "inconnue" };
}

export function lireParoles(texte) {
  const lignes = [], sections = [];
  let cur = null;
  String(texte).split(/\r\n|\r|\n/).forEach((brut, idx) => {
    const num = idx + 1;
    const t = canon(brut).trim();
    if (!t) { lignes.push({ num, brut, texte: t, type: "vide" }); return; }
    const m = /^\[([^[\]]+)\]$/.exec(t);
    if (m) {
      lignes.push({ num, brut, texte: t, type: "balise" });
      const k = classerBalise(m[1]);
      const type = k.sorte === "en" || k.sorte === "fr" ? k.type : "autre";
      if (type !== "modif" && type !== "autre") {
        cur = { tag: m[1].trim(), type, num, lignes: [] };
        sections.push(cur);
      }
      return;
    }
    const Lg = { num, brut, texte: t, type: "chant" };
    if (!cur) { cur = { tag: null, type: "aucune", num, lignes: [] }; sections.push(cur); }
    Lg.section = cur;
    cur.lignes.push(Lg);
    lignes.push(Lg);
  });
  return { lignes, sections, chant: lignes.filter((x) => x.type === "chant") };
}

// ------------------------------------------------------------------------------------------------ « À éviter »
// Mémoire des calculs « À éviter » (mêmes mots d’une requête à l’autre : économie de temps de calcul).
const memo = new Map();
function memoriser(cle, calcul) {
  let r = memo.get(cle);
  if (r === undefined) {
    if (memo.size > 3000) memo.clear();
    r = calcul();
    memo.set(cle, r);
  }
  return r;
}

export function formesProches(k) {
  return memoriser("f:" + k, () => calculerFormesProches(k));
}

function calculerFormesProches(k) {
  k = k.replace(/^[-']+|[-']+$/g, "");
  const out = new Set([k]), bases = new Set([k]);
  if (k.length > 3 && "sx".includes(k.at(-1))) bases.add(k.slice(0, -1));
  if (k.endsWith("aux")) bases.add(k.slice(0, -3) + "al");
  for (const b of [...bases]) {
    for (const s of ["", "s", "x", "on", "ons", "et", "ets", "ette", "ettes"]) out.add(b + s);
    if (b.length >= 4 && !b.endsWith("r")) { out.add(b + "e"); out.add(b + "es"); }
    if (b.endsWith("e") && b.length > 4) { out.add(b.slice(0, -1)); out.add(b.slice(0, -1) + "s"); }
    if (b.endsWith("eur")) for (const s of ["euse", "euses", "rice", "rices"]) out.add(b.slice(0, -3) + s);
    if (b.endsWith("eux")) { out.add(b.slice(0, -1) + "se"); out.add(b.slice(0, -1) + "ses"); }
    if (b.endsWith("euse")) for (const s of ["eux", "eur", "eurs"]) out.add(b.slice(0, -4) + s);
    if (b.endsWith("if")) { out.add(b.slice(0, -1) + "ve"); out.add(b.slice(0, -1) + "ves"); }
    if (b.endsWith("ive")) { out.add(b.slice(0, -2) + "f"); out.add(b.slice(0, -2) + "fs"); }
    if (b.endsWith("ien") || b.endsWith("on")) { out.add(b + "ne"); out.add(b + "nes"); }
    if (b.endsWith("er") && b.length >= 5) { out.add(b.slice(0, -2) + "ere"); out.add(b.slice(0, -2) + "eres"); }
    if (b.endsWith("ere")) { out.add(b.slice(0, -3) + "er"); out.add(b.slice(0, -3) + "ers"); }
    if (b.endsWith("al")) out.add(b.slice(0, -2) + "aux");
  }
  return new Set([...out].filter((x) => x.length >= 2).map((x) => x.replaceAll("-", "")));
}

function familleEviter(k) {
  const ks = new Set([k]);
  if (k.length > 3 && "sx".includes(k.at(-1))) ks.add(k.slice(0, -1));
  const stricts = new Set(), theme = new Set();
  for (const [cleS, lst] of Object.entries(L.synonymes_eviter)) {
    const fp = formesProches(cleS);
    if ([...ks].some((x) => fp.has(x)) || (k.length >= 5 && racine(k) === racine(cleS))) {
      stricts.add(cleS);
      for (const x of lst) stricts.add(x);
    }
  }
  for (const x of ks) {
    const fam = FAMILLE_DE.get(x);
    if (fam) for (const m of L.familles[fam]) stricts.add(fold(m));
    const g = groupeAppel(x);
    if (g) for (const m of L.appellations[g]) stricts.add(fold(m));
    for (const g2 of L.parente_appel[x] || []) for (const m of L.appellations[g2]) stricts.add(fold(m));
  }
  for (const [cleP, lst] of Object.entries(L.passion_mots)) {
    if (racine(cleP) === racine(k) || cle(k).startsWith(cle(cleP))) for (const m of lst) theme.add(fold(m));
  }
  stricts.delete(k);
  for (const x of stricts) theme.delete(x);
  return { stricts, theme };
}

function preparerMot(k, avecFamille) {
  return memoriser(`m:${avecFamille ? 1 : 0}:${k}`, () => {
    const { stricts, theme } = avecFamille ? familleEviter(k) : { stricts: new Set(), theme: new Set() };
    const fStricts = new Set();
    for (const x of stricts) for (const f of formesProches(x)) fStricts.add(f);
    return {
      formes: formesProches(k), fStricts, racineK: k.length >= 5 ? racine(k) : null,
      theme: [...theme].map((x) => [x.replaceAll("-", ""), x.length >= 5]),
    };
  });
}

function motDans(k, toks, avecFamille = true) {
  const { formes, fStricts, racineK, theme } = preparerMot(k, avecFamille);
  for (const [brut, t] of toks) {
    const tt = t.replaceAll("-", "");
    if (formes.has(tt) || fStricts.has(tt) || (racineK !== null && racine(tt) === racineK)) return { mot: brut, strict: true };
  }
  for (const [brut, t] of toks) {
    const tt = t.replaceAll("-", "");
    for (const [xx, long] of theme) if (tt === xx || (long && tt.startsWith(xx))) return { mot: brut, strict: false };
  }
  return { mot: null, strict: false };
}

// ------------------------------------------------------------------------------------------------ marques
// Une marque peut aussi être « découpée » pour échapper au contrôle : « Pika-chu », « Mine-craft », « Spi-der-Man »
// (tirets, marques de 5 lettres ou plus) ou épelée « P S G », « S p i d e r - M a n » (lettres seules). Ces formes
// sont repérées à part (decoupee: true, code « marques.decoupee ») : le script Python ne les cherche pas encore.
const MOTS_EN_PLUS = 8;
export function marquesDans(texte, artistesSeulementSansMaj = false) {
  const t = canon(texte);
  const toks = [...t.matchAll(LETTRES_RE)];
  const k = toks.map((m) => cle(m[0]));
  const seps = toks.map((m, j) => (j ? t.slice(toks[j - 1].index + toks[j - 1][0].length, m.index) : ""));
  const candidats = new Set();
  for (const ki of new Set(k)) {
    if (!ki) continue;
    for (const [mi, vi, kv] of MARQUES_PAR_INITIALE.get(ki[0]) || []) if (kv.startsWith(ki)) candidats.add(mi * 1000 + vi);
  }
  if (!candidats.size) return [];
  const res = [];
  MARQUES.forEach(({ nom, pp, variantes }, mi) => {
    for (let vi = 0; vi < variantes.length; vi++) {
      if (!candidats.has(mi * 1000 + vi)) continue;
      const { v, parts, kv, canonV } = variantes[vi];
      let trouve = null, decoupee = false;
      for (let i = 0; i < toks.length && trouve === null; i++) {
        if (!k[i] || !kv.startsWith(k[i])) continue;
        let acc = "";
        for (let j = i; j < Math.min(i + parts.length + MOTS_EN_PLUS, toks.length); j++) {
          if (j > i && !/^[\s'-]*$/.test(seps[j])) break;
          acc += k[j];
          if (acc === kv || acc === kv + "s") {
            const n = j - i + 1;
            if (n > parts.length) {
              // forme découpée : seulement avec des tirets (5 lettres ou plus) ou des lettres seules (épelée)
              const lettresSeules = k.slice(i, j + 1).every((x) => x.length === 1);
              const tirets = seps.slice(i + 1, j + 1).every((x) => x.includes("-"));
              if (!(lettresSeules || (tirets && kv.length >= 5))) break;
              decoupee = true;
            }
            const span = t.slice(toks[i].index, toks[j].index + toks[j][0].length);
            if (!decoupee && MARQUES_FORME_EXACTE.has(nom) && span !== canonV) break;
            const maj = toks.slice(i, j + 1).some((m) => estMajuscule(m[0][0]));
            if (artistesSeulementSansMaj && !maj && !ARTISTES.has(nom)) break;
            trouve = maj;
            break;
          }
          if (!kv.startsWith(acc)) break;
        }
        if (trouve === null) decoupee = false;
      }
      if (trouve !== null) { res.push({ nom, pp, v, maj: trouve, decoupee }); break; }
    }
  });
  return res;
}

// ------------------------------------------------------------------------------------------------ le contrôle
/**
 * @param {object} p
 * @param {string} p.paroles        paroles au format Suno
 * @param {string} p.titre          titre de la chanson
 * @param {string} p.prenomChante   forme chantée du prénom (« A-dam »)
 * @param {object} p.regles         brief_ia.regles (écrit par le script Python au moment de l’email E2)
 * @param {string} [p.demande]      demande du client (sert seulement aux dérogations : « c’est Papy, pas Papi »)
 * @param {Array}  [p.derogations]  dérogations déjà accordées sur les versions précédentes
 * @param {object} [p.precedente]   {paroles} de la version précédente (écart de longueur)
 * @param {Set}    [p.motsConnus]   clés (cle()) de tous les mots du questionnaire, des versions et des demandes :
 *                                  un prénom collé à un mot de parenté doit en faire partie (proche inventé)
 * @returns {{ok:boolean, problemes:Array, avertissements:Array, derogations:Array}}
 */
export function controler({ paroles, titre = "", prenomChante = "", regles = {}, demande = "", derogations = [], precedente = null, motsConnus = null }) {
  const R = regles || {};
  const problemes = [], avertissements = [], nouvellesDerog = [];
  const ignorer = new Set((R.controle_ignorer || []).filter((c) => IGNORABLES.has(c)));
  const corriger = (code, message, extra = {}) => {
    if (ignorer.has(code)) return;
    problemes.push({ code, message, ...extra });
  };
  const verifier = (code, message, extra = {}) => avertissements.push({ code, message, ...extra });

  const demandeMots = new Set(mots(demande).map((w) => cle(w)));
  const demandePliee = lignePliee(demande);
  const dansDemande = (forme) => {
    const f = lignePliee(forme).trim();
    return !!f && (demandeMots.has(cle(forme)) || demandePliee.includes(" " + f + " "));
  };
  const derogee = (code, forme) => derogations.some((d) => d.code === code && cle(d.forme) === cle(forme));
  // Écart au questionnaire demandé par le client : accepté et noté (le contrôle Python, au passage suivant,
  // demandera la mise à jour de proprietes.json comme pour un E2b, SKILL §7.3 étape 2).
  const accorder = (code, forme, texte) => {
    if (derogee(code, forme)) return true;
    if (dansDemande(forme)) { nouvellesDerog.push({ code, forme, texte }); return true; }
    return false;
  };

  const { lignes, sections, chant } = lireParoles(paroles);
  const P = canon(R.prenom || "").trim();
  const S0 = canon(R.prenom_chante_initial || R.prenom_chante || "").trim();
  const S = canon(prenomChante || S0 || P).trim();
  const pron = canon(R.prononciation || "").trim();
  const modeB = !!R.mode_b, telQuel = !!R.tel_quel, versionCourte = !!R.version_courte;
  const tokensChant = chant.flatMap((Lg) => [...Lg.texte.matchAll(WORD_RE)].map((m) => [Lg, m]));
  const pliesChant = tokensChant.map(([, m]) => fold(m[0]));
  const texteChantPlie = chant.map((Lg) => lignePliee(Lg.texte)).join(" ");

  if (!chant.length) corriger("paroles.vides", "Les paroles ne contiennent aucun vers.");

  // 1. Unicode
  {
    const invis = [], tirets = [], nfd = [];
    lignes.forEach((Lg) => {
      if (/\p{Cf}/u.test(Lg.brut)) invis.push(Lg.num);
      if (TIRET_DANS_MOT.test(Lg.brut.normalize("NFC"))) tirets.push(Lg.num);
      if (Lg.brut.normalize("NFC") !== Lg.brut) nfd.push(Lg.num);
    });
    if (invis.length) corriger("unicode.invisible", "Caractère invisible dans les paroles.", { lignes: invis });
    if (tirets.length) corriger("unicode.tiret", "Tiret spécial à l’intérieur d’un mot : utiliser « - ».", { lignes: tirets });
    if (nfd.length) corriger("unicode.nfd", "Accents décomposés : texte à remettre en forme NFC.", { lignes: nfd });
    // lettre d’un autre alphabet (« і » cyrillique qui imite « i » : « Spіder-Man » échapperait au contrôle des marques)
    const autres = lignes.filter((Lg) => NON_LATIN.test(Lg.brut)).map((Lg) => Lg.num);
    if (NON_LATIN.test(titre)) autres.push(0);
    if (autres.length) corriger("unicode.alphabet", "Lettre d’un autre alphabet (cyrillique, grec…) : seulement l’alphabet latin.", { lignes: autres.filter(Boolean) });
  }

  // 2. Balises Suno
  {
    let auMoinsUne = false;
    for (const Lg of lignes) {
      const speciaux = CROCHETS_RE.test(Lg.brut) ? [...Lg.brut].filter((c) => CROCHETS_SPECIAUX.has(c)) : [];
      if (speciaux.length) corriger("balises.crochets", `Crochets non standard « ${[...new Set(speciaux)].join("")} » : seuls [ ] sont compris par Suno.`, { lignes: [Lg.num] });
      if (Lg.type === "balise") {
        auMoinsUne = true;
        const k = classerBalise(Lg.texte.slice(1, -1));
        if (k.sorte === "fr") corriger("balises.francais", `Balise en français ${Lg.texte} : écrire ${k.suggestion}.`, { lignes: [Lg.num] });
        else if (k.sorte === "inconnue") corriger("balises.inconnue", `Balise inconnue ${Lg.texte} : utiliser seulement [Verse 1], [Pre-Chorus], [Chorus], [Verse 2], [Bridge], [Final Chorus], [Outro] ou [Whispered].`, { lignes: [Lg.num] });
      } else if (Lg.type === "chant") {
        if (Lg.texte.includes("[") || Lg.texte.includes("]")) corriger("balises.dans_ligne", "Crochets au milieu d’un vers : une balise doit être seule sur sa ligne.", { lignes: [Lg.num] });
        const nu = fold(Lg.texte).replace(/^[ *#_(){}<>:\-.=]+|[ *#_(){}<>:\-.=]+$/g, "");
        if (ENTETE_SANS_CROCHETS.test(nu)) corriger("balises.sans_crochets", `« ${extrait(Lg.texte, 30)} » ressemble à un titre de section sans crochets.`, { lignes: [Lg.num] });
        if (/\((bis|ter|x\s?\d)\)|(^|\s)(x|×)\s?\d(?![\p{L}\p{N}_])|(?<![\p{L}\p{N}_])bis(?![\p{L}\p{N}_])|(?<![\p{L}\p{N}_])ter(?![\p{L}\p{N}_])/u.test(fold(Lg.texte))) {
          corriger("balises.repetition", "Indication de répétition (bis, x2…) : écrire les vers en entier.", { lignes: [Lg.num] });
        }
      }
    }
    if (!auMoinsUne) corriger("balises.absentes", "Aucune balise [Verse 1] / [Chorus] : la structure Suno manque.");
  }

  // 3. Parenthèses
  for (const Lg of lignes) {
    if (Lg.texte.includes("(") || Lg.texte.includes(")") || PARENTHESES_RE.test(Lg.brut)) {
      corriger("parentheses", `Parenthèse : Suno chante le contenu en chœur. « ${extrait(Lg.brut)} »`, { lignes: [Lg.num] });
    }
  }

  // 4. Nombres, symboles, sigles, abréviations
  for (const Lg of chant) {
    for (const m of Lg.texte.matchAll(NOMBRE_RE)) {
      const s = suggestionNombre(m[0]);
      corriger("nombres", `Nombre en chiffres « ${m[0].trim()} » : l’écrire en lettres${s ? ` (« ${s} »)` : ""}.`, { lignes: [Lg.num] });
    }
    const symb = Lg.texte.match(SYMBOLES_RE) || [];
    if (symb.length) corriger("symboles", `Symbole non chantable « ${[...new Set(symb)].join("")} ».`, { lignes: [Lg.num] });
    const romains = [];
    for (const w of Lg.texte.match(WORD_RE) || []) {
      const n = romain(w);
      if (n) {
        romains.push(w);
        corriger("nombres", `Chiffre romain « ${w} » : l’écrire en lettres.`, { lignes: [Lg.num] });
      }
    }
    if (/\p{No}/u.test(Lg.texte)) corriger("nombres", "Chiffre spécial (exposant, fraction…) : l’écrire en lettres.", { lignes: [Lg.num] });
    const sig = (Lg.texte.match(WORD_RE) || []).filter((w) => toutMajuscules(w) && [...w].filter((c) => /\p{L}/u.test(c)).length >= 2 && !romains.includes(w));
    if (sig.length) corriger("sigles", `Mot en capitales (${sig.join(", ")}) : Suno risque de l’épeler.`, { lignes: [Lg.num] });
    const ab = [...Lg.texte.matchAll(/(?<![\p{L}\p{N}_-])(M|Mme|Mlle|Dr|Pr|St|Ste|etc|cf|ex|env|km|kg|cm|min|sec|bd|av)\./gu)];
    if (ab.length) corriger("abreviations", `Abréviation (${ab.map((a) => a[1] + ".").join(", ")}) : écrire le mot entier.`, { lignes: [Lg.num] });
  }

  // 5. Prénom
  const formesTrouvees = (cibles, nmots = 1, minuscules = null) => {
    cibles = cibles.filter((c) => c && cle(c).length >= 2);
    const cles = new Set(cibles.map(cle));
    const pcles = new Set(cibles.filter((c) => cle(c).length >= 3).map(pfold));
    const res = [];
    for (const Lg of chant) {
      const toks = [...Lg.texte.matchAll(WORD_RE)];
      let i = 0;
      while (i < toks.length) {
        let pris = false;
        for (let k = 1; k <= Math.max(1, nmots); k++) {
          const j = i + k - 1;
          if (j >= toks.length) break;
          const span = Lg.texte.slice(toks[i].index, toks[j].index + toks[j][0].length);
          const exact = cles.has(cle(span));
          if (!(exact || pcles.has(pfold(span)))) continue;
          if (estMinuscule(span[0]) && !span.includes("-")) {
            if (!exact) continue;
            if (minuscules) minuscules.push([Lg.num, span]);
          } else res.push([Lg.num, span, i]);
          i = j + 1;
          pris = true;
          break;
        }
        if (!pris) i += 1;
      }
    }
    return res;
  };

  let changeParDemande = false;
  let lignesNom = new Set();
  if (P) {
    if (S !== S0 && S0) {
      // La forme chantée a changé : seulement si le client l’a demandé (« le prénom se prononce Ma-ël »).
      if (!prenomProche(S, P, pron)) {
        // un autre prénom (« Ke-vin » pour Adam) n’est jamais accepté ici : reprise à la main
        corriger("prenom.chante_autre", `« ${S} » n’est pas une autre prononciation de « ${P} » : changer de prénom se fait à la main.`);
      } else if (derogee("prenom.chante", S) || dansDemande(S)) {
        changeParDemande = true;
        if (!derogee("prenom.chante", S)) nouvellesDerog.push({ code: "prenom.chante", forme: S, texte: `Prénom chanté « ${S} » au lieu de « ${S0} » (demande du client)` });
      } else {
        corriger("prenom.chante_change", `La forme chantée du prénom doit rester « ${S0} » (le client n’a pas demandé de la changer).`);
      }
    }
    const nmots = Math.max(1, P.split(/\s+/).length);
    const occ = formesTrouvees([P, S, S0, cle(pron).length >= 3 ? pron : ""], nmots, []);
    // forme chantée vs prénom saisi (_valider_forme)
    if (/[^\p{L}\p{M}\p{N}_\- ]/u.test(S) || /[\p{N}_]/u.test(S)) corriger("prenom.forme", `Forme chantée « ${S} » : seulement des lettres et des tirets.`);
    if (estMajuscule(P[0]) && estMinuscule(S[0])) corriger("prenom.casse", `Forme chantée « ${S} » : mettre la majuscule comme « ${P} ».`);
    const Pc = dehyph(P), Sc = dehyph(S);
    const accents = (x) => {
      const c = new Map();
      for (const ch of canon(x).toLowerCase()) if (ch.normalize("NFD") !== ch) c.set(ch, (c.get(ch) || 0) + 1);
      return c;
    };
    const suitPron = changeParDemande || (!!pron && (Sc.toLowerCase() === dehyph(pron).toLowerCase() || pfold(S) === pfold(pron)));
    if (Sc.toLowerCase() === Pc.toLowerCase() || suitPron) {
      // forme acceptée
    } else if (fold(Sc) === fold(Pc) || pfold(S) === pfold(P)) {
      const aP = accents(P), aS = accents(S);
      const perdus = [...aP].filter(([ch, n]) => n > (aS.get(ch) || 0)).map(([ch]) => ch);
      if (perdus.length) corriger("prenom.accent", `Forme chantée « ${S} » : l’accent de « ${P} » (${perdus.join(", ")}) a disparu.`);
    } else {
      corriger("prenom.forme", `Forme chantée « ${S} » ne correspond pas au prénom saisi « ${P} »${pron ? ` ni à sa prononciation « ${pron} »` : ""}.`);
    }
    if (!S.includes("-") && syllabesMot(P) >= 2) corriger("prenom.tiret", `« ${S} » sans tiret : écrire le prénom découpé avec un tiret (Té-o, A-dam, I-nès).`);
    if (!changeParDemande && pron && pron.includes("-") && /^\p{L}+(?:\s*-\s*\p{L}+)+$/u.test(pron)) {
      const nPron = pron.split(/\s*-\s*/).length, nS = S.split("-").length;
      if (nPron !== nS) corriger("prenom.prononciation", `Prononciation donnée « ${pron} » (${nPron} syllabes) mais forme chantée « ${S} » (${nS} morceaux).`);
    }
    // occurrences écrites autrement
    const formes = new Map();
    for (const [num, f] of occ) formes.set(f, [...(formes.get(f) || []), num]);
    for (const [f, nums] of formes) {
      if (f === S) continue;
      if (dehyph(f) === dehyph(P) && !f.includes("-") && S.includes("-")) corriger("prenom.sans_tiret", `« ${f} » sans tiret alors que la forme chantée est « ${S} » : l’écrire « ${S} » partout.`, { lignes: nums });
      else if (f.toLowerCase() === S.toLowerCase()) corriger("prenom.casse", `« ${f} » : majuscules différentes de « ${S} ».`, { lignes: nums });
      else corriger("prenom.orthographe", `« ${f} » : écrire le prénom « ${S} » partout.`, { lignes: nums });
    }
    const total = occ.filter(([, f]) => f === S).length;
    lignesNom = new Set(occ.filter(([, f]) => f === S).map(([num]) => num));
    if (!occ.length) {
      if (modeB) verifier("prenom.absent", `Le prénom « ${P} » n’apparaît dans aucun vers.`);
      else corriger("prenom.absent", `Le prénom « ${P} » n’apparaît dans aucun vers.`);
    } else if (total && !modeB && !versionCourte && total < 6) {
      verifier("prenom.frequence", `Le prénom revient ${total} fois (6 à 10 conseillés).`);
    }
  } else {
    corriger("prenom.absent_brief", "Aucun prénom dans le brief.");
  }

  // 6. Entourage : chaque proche cité, orthographe du client
  if (!modeB) {
    for (const n of R.entourage_noms || []) {
      const occ = formesTrouvees([n], Math.max(1, n.split(/\s+/).length));
      const bonnes = occ.filter(([, f]) => f === n || (f.includes("-") && dehyph(f) === dehyph(n)));
      const autres = occ.filter((o) => !bonnes.includes(o));
      for (const [num, f] of autres) {
        if (!accorder("entourage.orthographe", f, `« ${f} » au lieu de « ${n} » (demande du client)`)) {
          corriger("entourage.orthographe", `« ${f} » : le client a écrit « ${n} ». Recopier exactement.`, { lignes: [num] });
        }
      }
      if (!occ.length && !accorder("entourage.absent", n, `« ${n} » n’est plus cité (demande du client)`)) {
        corriger("entourage.absent", `« ${n} » n’est cité dans aucun vers (chaque proche au moins une fois).`);
      }
    }
  }

  // 7. Appellations (Papi / Papy) : orthographe du client
  {
    const ortho = R.appellations_client || {};
    for (const Lg of chant) {
      for (const t of Lg.texte.match(WORD_RE) || []) {
        const g = groupeAppel(t);
        if (!g || !ortho[g]) continue;
        if (!ortho[g].includes(t.toLowerCase()) && !accorder("appellation.orthographe", t, `« ${t} » au lieu de « ${ortho[g].join(" / ")} » (demande du client)`)) {
          corriger("appellation.orthographe", `« ${t} » : le client écrit « ${ortho[g].join(" / ")} ». Garder son orthographe.`, { lignes: [Lg.num] });
        }
      }
    }
  }

  // 7 bis. Proche inventé : un prénom collé à un mot de parenté (« Tata Julie », « son copain Léo ») doit venir du
  // questionnaire, d’une version précédente ou d’une demande du client.
  if (motsConnus) {
    const kP = cle(P), kS = cle(S);
    for (const Lg of chant) {
      const ms = [...Lg.texte.matchAll(WORD_RE)];
      for (let i = 0; i + 1 < ms.length; i++) {
        const f = fold(ms[i][0]);
        if (!PROCHES.has(f) && !(f.length > 3 && "sx".includes(f.at(-1)) && PROCHES.has(f.slice(0, -1)))) continue;
        if (!/^[\s,]*$/.test(Lg.texte.slice(ms[i].index + ms[i][0].length, ms[i + 1].index))) continue;
        const w = ms[i + 1][0];
        const kw = cle(w);
        if (!estMajuscule(w[0]) || !kw || kw === kP || kw === kS || motsConnus.has(kw) || COMMUNS_MAJ.has(fold(w)) || STOP.has(fold(w))) continue;
        corriger("entourage.invente", `« ${w} » : ce prénom n’est ni dans le questionnaire ni dans une demande du client. N’invente aucun proche.`, { lignes: [Lg.num] });
      }
    }
  }

  // 8. « À éviter » (consigne impérative du client : jamais de dérogation)
  {
    const titreC = canon(titre);
    const cibles = chant.map((Lg) => [Lg.num, Lg.texte]).concat(titreC ? [[0, titreC]] : []);
    for (const t of R.a_eviter_termes || []) {
      const motsT = mots(t).filter((w) => !STOP.has(fold(w)));
      const phrase = lignePliee(t).trim();
      const gardeFigee = phrase.split(" ").some((x) => x === "noel" || x === "fouettard");
      const touches = [], partiels = [], vus = [];
      for (const [num, texte] of cibles) {
        const lp = lignePliee(texte);
        let toks = (texte.match(WORD_RE) || []).map((w) => [w, fold(w)]);
        if (!gardeFigee) {
          const sauter = new Set();
          for (let i = 0; i < toks.length - 1; i++) if (FIGEES.has(toks[i][1] + " " + toks[i + 1][1])) { sauter.add(i); sauter.add(i + 1); }
          toks = toks.filter((_, i) => !sauter.has(i));
        }
        if (lp.includes(" " + phrase + " ") && (gardeFigee || motsT.length > 1)) { touches.push(num); vus.push(phrase); continue; }
        if (motsT.length <= 1) {
          const k = motsT.length ? fold(motsT[0]) : phrase;
          if (k.includes(" ")) continue;
          const r = motDans(k, toks);
          if (r.mot && r.strict) { touches.push(num); vus.push(r.mot); } else if (r.mot) partiels.push(num);
        } else {
          const contenu = motsT.filter((w) => cle(w).length >= 4).map(fold);
          const pres = contenu.map((w) => motDans(w, toks, false).mot).filter(Boolean);
          if (contenu.length && pres.length === contenu.length) { touches.push(num); vus.push(...pres); } else if (pres.length) partiels.push(num);
        }
      }
      if (touches.length) corriger("a_eviter", `« ${t} » est dans « À éviter » mais ${[...new Set(vus)].map((v) => `« ${v} »`).join(", ")} apparaît : consigne impérative du client.`, { lignes: touches.filter(Boolean) });
      if (partiels.length) verifier("a_eviter", `« À éviter » dit « ${t} » : vérifier que le sujet n’est pas évoqué.`, { lignes: partiels.filter(Boolean) });
    }
  }

  // 9. Marques, personnages, célébrités (jamais de dérogation)
  {
    const forts = new Set(R.exempts_forts || []), faibles = new Set(R.exempts_faibles || []);
    const motsClientB = new Set((R.mots_paroles_client || []).map(cle));
    const statut = (v, pp) => {
      const k = cle(v);
      if (forts.has(k)) return "fort";
      if (pp && faibles.has(k)) return "faible";
      if (pp && modeB && motsClientB.has(k)) return "client_b";
      return null;
    };
    for (const Lg of chant) {
      for (const { nom, pp, v, maj, decoupee } of marquesDans(Lg.texte)) {
        if (MARQUES_MOTS_COURANTS.has(nom) && !maj) { verifier("marques.evocation", `« ${v} » rappelle « ${nom} ».`, { lignes: [Lg.num] }); continue; }
        if (statut(v, pp)) continue;
        if (decoupee) corriger("marques.decoupee", `« ${nom} » écrit en morceaux ou épelé : c’est toujours un personnage, une marque, un club ou une célébrité. Ne pas le nommer.`, { lignes: [Lg.num] });
        else corriger("marques", `« ${nom} » : personnage, marque, club ou célébrité. L’évoquer à notre façon, sans le nommer.`, { lignes: [Lg.num] });
      }
    }
    for (const { nom, pp, v, maj, decoupee } of marquesDans(titre)) {
      if (MARQUES_MOTS_COURANTS.has(nom) && !maj) continue;
      const s = statut(v, pp);
      if (s !== "fort" && s !== "faible") corriger(decoupee ? "marques.decoupee" : "marques.titre", `Titre : « ${nom} » est un personnage ou une marque.`);
    }
  }

  // 9 bis. Accords avec « Pour » (Il / Elle / Neutre), port de c_accords
  if (R.genre) controlerAccords({ chant, sections, R, P, S, lignesNom, corriger, verifier, telQuel });

  // 10. Âge, occasion, message de fin
  if (!modeB) {
    const ageM = /\d+/.exec(String(R.age || ""));
    const occTxt = String(R.occasion || "");
    const occF = fold(occTxt);
    if (ageM) {
      const n = parseInt(ageM[0], 10);
      const mot = fold(enLettres(n) || "").replaceAll("-", " ");
      const ordi = fold(ordinal(n) || "").replaceAll("-", " ");
      const unite = ["an", "ans", "bougie", "bougies", "printemps", "hivers", "etes"];
      const present = n > 0 && (unite.some((u) => texteChantPlie.includes(` ${mot} ${u} `)) || (ordi && texteChantPlie.includes(` ${ordi} `)));
      const enChiffres = chant.filter((Lg) => new RegExp(`(?<!\\d)${n}(?!\\d)`).test(Lg.texte)).map((Lg) => Lg.num);
      if (present) { /* ok */ } else if (enChiffres.length) corriger("age", `Âge écrit en chiffres : écrire « ${enLettres(n)} ».`, { lignes: enChiffres });
      else if (n > 0) {
        const msg = `Âge donné (${n} ans) mais « ${enLettres(n)} ans » n’apparaît pas.`;
        if (occF.includes("anniversaire") || !R.adulte) corriger("age", msg); else verifier("age", msg);
      }
    }
    if (occTxt.trim()) {
      const cleOcc = Object.keys(L.occasions).find((k) => occF.startsWith(fold(k)));
      if (cleOcc) {
        if (!correspond(pliesChant, texteChantPlie, L.occasions[cleOcc])) {
          corriger("occasion", `L’occasion « ${occTxt} » n’est pas évoquée (aucun mot comme ${L.occasions[cleOcc].slice(0, 4).join(", ")}…).`);
        }
      }
    }
    const msg = String(R.message_fin || "");
    if (msg.trim()) {
      const contenu = motsContenu(msg, 3).map(racine);
      if (contenu.length) {
        const outroS = sections.filter((s) => s.type === "outro").flatMap((s) => s.lignes);
        const outro = outroS.length ? outroS : (sections.length ? sections.at(-1).lignes : []);
        const rOutro = new Set(outro.flatMap((Lg) => (Lg.texte.match(WORD_RE) || []).map(racine)));
        const rTout = new Set(pliesChant.map(racine));
        const partOutro = contenu.filter((r) => rOutro.has(r)).length / contenu.length;
        const partTout = contenu.filter((r) => rTout.has(r)).length / contenu.length;
        if (partOutro >= 0.6) { /* ok */ } else if (partTout >= 0.6) verifier("message_fin", "Message de fin présent, mais pas dans l’Outro.");
        else corriger("message_fin", `Message de fin du client absent : « ${extrait(msg, 60)} ».`);
      }
    }
  }

  // 11. Longueur et structure
  {
    const n = chant.length;
    if (!versionCourte && !telQuel) {
      if (n < 18) (modeB ? verifier : corriger)("longueur.total", `${n} vers chantés : trop court pour une chanson de 2 min à 2 min 30 (viser 26 à 34 vers).`);
      else if (n > 44) verifier("longueur.total", `${n} vers chantés : long (plus de 3 min ?).`);
    }
    if (n > 60 || String(paroles).length > 4000) corriger("longueur.max", "Paroles beaucoup trop longues.");
    if (precedente && precedente.paroles) {
      const n0 = lireParoles(precedente.paroles).chant.length;
      const structurel = /raccourc|court|allong|long|couplet|refrain|pont|ajout|enlev|retir|supprim/.test(fold(demande));
      if (n0 && Math.abs(n - n0) / n0 > 0.3 && !structurel) corriger("longueur.ecart", `${n} vers au lieu de ${n0} : la longueur ne doit pas changer autant sans demande du client.`);
    }
    for (const Lg of chant) if (syllabesLigne(Lg.texte) > 20 || Lg.texte.length > 110) verifier("longueur.vers", "Vers très long.", { lignes: [Lg.num] });
    if (R.pack === "premium" && !modeB) {
      const types = sections.filter((s) => s.lignes.length).map((s) => s.type);
      if (types[0] !== "verse" || types[1] !== "chorus") corriger("structure.premium", "Pack Premium : [Verse 1] de 4 vers puis tout de suite [Chorus].");
    }
  }

  // 12. Titre
  {
    const T = canon(titre).trim();
    if (!T) corriger("titre.absent", "Titre manquant.");
    else {
      if ([...T].length > 35) corriger("titre.longueur", `Titre de ${[...T].length} signes (35 maximum).`);
      if (S && S.includes("-") && S !== P && new RegExp(`(?<![\\p{L}\\p{N}_-])${S.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![\\p{L}\\p{N}_-])`, "u").test(T)) {
        corriger("titre.tiret", `Titre : le prénom s’écrit « ${P} » (sans tiret, réservé à Suno).`);
      }
      for (const w of T.match(WORD_RE) || []) {
        if (w.toLowerCase() !== P.toLowerCase() && w !== S && (cle(w) === cle(P) || pfold(w) === pfold(P)) && !w.includes("-")) {
          corriger("titre.prenom", `Titre : « ${w} » au lieu de « ${P} ».`);
        }
      }
      if (/[<>{}[\]()@\\/|#*_~^$€£%=+&]/.test(T) || /\p{So}/u.test(T)) corriger("titre.symboles", "Titre : caractère non autorisé.");
    }
  }

  // 13. Sécurité : jamais de lien, d’adresse email ni de balisage dans ce qui sera montré au client
  {
    const tout = `${paroles}\n${titre}`;
    // lien, adresse web ou email : « http », « www. », « @ », ou un point collé entre deux lettres (« pirate.example »)
    if (/https?:|www\.|@|[\p{L}\p{N}]\.[\p{L}\p{N}]/iu.test(tout)) corriger("securite.lien", "Lien, adresse web ou adresse email dans le texte.");
    if (/demande_client|<\/?[a-z_]+>|```/i.test(tout)) corriger("securite.balisage", "Balisage technique dans le texte.");
    // adresse épelée : « arnaque point com », « arobase », « w w w »
    const epelees = chant.filter((Lg) => ADRESSE_EPELEE.test(lignePliee(Lg.texte))).map((Lg) => Lg.num);
    if (epelees.length || ADRESSE_EPELEE.test(lignePliee(titre))) corriger("securite.lien", "Adresse web ou email épelée (« point com », « arobase »…) : interdit.", { lignes: epelees });
    // gros mots et insultes (liste courte, bloquante : jamais de dérogation)
    const gros = [];
    for (const Lg of chant.concat(titre ? [{ num: 0, texte: canon(titre) }] : [])) {
      const lp = lignePliee(Lg.texte);
      const mot = (Lg.texte.match(WORD_RE) || []).find((w) => GROS_MOTS.has(fold(w).replaceAll("-", "")));
      if (mot || GROS_EXPRESSIONS.some((x) => lp.includes(x))) gros.push([Lg.num, mot || ""]);
    }
    if (gros.length) corriger("grossierete", `Gros mot ou insulte${gros.some(([, m]) => m) ? ` (« ${[...new Set(gros.map(([, m]) => m).filter(Boolean))].join(" », « ")} »)` : ""} : interdit dans une chanson Tadasong.`, { lignes: gros.map(([n]) => n).filter(Boolean) });
  }

  // Ressemblance au prénom (faute de frappe) : avertissement seulement, comme le script Python.
  if (P && cle(P).length >= 4) {
    const kP = cle(P);
    for (const Lg of chant) {
      (Lg.texte.match(WORD_RE) || []).forEach((w, i) => {
        if (!estMajuscule(w[0]) || (i === 0 && !w.includes("-"))) return;
        const kw = cle(w);
        if (kw === kP || pfold(w) === pfold(P) || pfold(w) === pfold(S)) return;
        if (["noel", "elle", "belle", "lune", "terre"].includes(kw)) return;
        const seuil = kP.length < 7 ? 1 : 2;
        const d = levenshtein(kw, kP);
        if (d > 0 && d <= seuil) verifier("prenom.ressemblance", `« ${w} » ressemble au prénom « ${P} ».`, { lignes: [Lg.num] });
      });
    }
  }

  return { ok: problemes.length === 0, problemes, avertissements, derogations: nouvellesDerog };
}

// ------------------------------------------------------------------------------------------------ accords
const LEXIQUE = new Map(Object.entries(L.lexique));
const ADVERBES = new Set(L.adverbes);
const ROLES_LX = new Set(L.roles_lx);
const DETERMINANTS = new Set(L.determinants);
const DET_SIMPLES = new Set(L.det_simples);
const MOTS_NON_NOMS = new Set(L.mots_non_noms);
const IMPERSONNEL = new RegExp(L.impersonnel, "g");
const COPULES = new Set(["tu es", "t es", "tu seras", "tu deviens", "tu restes", "tu etais", "t etais"]);
const ARRET = new Set(["et", "qui", "que", "quand", "avec", "comme", "mais", "car", "dans", "sur", "pour", "sous", "chez",
  "on", "il", "elle", "je", "nous", "vous", "tu", "t", "de", "du", "a", "au", "aux", "en"]);
const DET_ROLE = new Set(["le", "la", "l", "un", "une", "mon", "ma", "ton", "ta", "notre", "votre"]);
const POSSESSIFS_PL = new Set(["mes", "tes", "ses", "nos", "vos", "leurs", "ces"]);
const lx = (mot) => canon(mot).toLowerCase();

function autrePersonne(tok, kS) {
  const f = fold(tok);
  if (kS.has(cle(tok)) || MOTS_NON_NOMS.has(f)) return false;
  return FAMILLE_DE.has(f) || (f.endsWith("s") && FAMILLE_DE.has(f.slice(0, -1))) || !!groupeAppel(tok)
    || Object.hasOwn(L.parente_appel, f) || estMajuscule(tok[0]);
}

function controlerAccords({ chant, sections, R, P, S, lignesNom, corriger, verifier, telQuel }) {
  const g = R.genre;
  const attendu = { il: "m", elle: "f" }[g];
  const kS = new Set([cle(S), cle(P)]);
  const motsClient = new Set(R.mots_paroles_client || []);
  const fautes = [];
  for (const Lg of chant) {
    const ms = [...Lg.texte.matchAll(WORD_RE)];
    const toks = ms.map((m) => m[0]);
    const f = toks.map(fold);
    const x = toks.map(lx);
    const coupure = (k) => k + 1 >= ms.length || /[,;:.!?…]/.test(Lg.texte.slice(ms[k].index + ms[k][0].length, ms[k + 1].index));
    const partitif = (k) => {
      const j = k + 1;
      if (coupure(k)) return false;
      if (f[j] === "des") return true;
      if ((f[j] === "de" || f[j] === "d") && j + 1 < f.length && (POSSESSIFS_PL.has(f[j + 1]) || f[j + 1] === "entre")) return true;
      return f[j] === "de" && j + 2 < f.length && (f[j + 1] === "tous" || f[j + 1] === "toutes") && (POSSESSIFS_PL.has(f[j + 2]) || f[j + 2] === "les");
    };
    const superlatifPartitif = (k) => k >= 1 && f[k - 1] === "plus" && partitif(k);
    const groupeFerme = (k) => {
      if (coupure(k)) return true;
      let j = k + 1;
      if (!["de", "des", "du", "d"].includes(f[j])) return false;
      j += 1;
      while (j < f.length && DET_SIMPLES.has(f[j]) && !coupure(j - 1)) j += 1;
      if (j < f.length && LEXIQUE.has(x[j]) && !coupure(j - 1)) j += 1;
      return j < f.length && !coupure(j - 1) && coupure(j);
    };
    const devantUnNom = (k) => !coupure(k) && !LEXIQUE.has(x[k + 1]) && !STOP.has(f[k + 1]) && !DETERMINANTS.has(f[k + 1])
      && !ADVERBES.has(f[k + 1]) && !kS.has(cle(toks[k + 1]));
    const cand = new Map();
    for (let i = 0; i < f.length; i++) {
      let debut = null, fin = 0;
      if (i + 1 < f.length && COPULES.has(f[i] + " " + f[i + 1])) { debut = i + 2; fin = i + 7; }
      else if (f[i] === "toi") { debut = i + 1; fin = i + 5; }
      if (debut !== null) {
        for (let k = debut; k < Math.min(fin, f.length); k++) {
          if (ARRET.has(f[k])) break;
          if (LEXIQUE.has(x[k]) && !devantUnNom(k) && !superlatifPartitif(k)) cand.set(k, "corriger");
          if (coupure(k)) break;
        }
      }
      if (kS.has(cle(toks[i]))) {
        let k = i + 1;
        while (k < f.length && k < i + 5) {
          if (kS.has(cle(toks[k])) || DETERMINANTS.has(f[k]) || f[k] === "plus") { k += 1; continue; }
          if (LEXIQUE.has(x[k]) && !devantUnNom(k) && !superlatifPartitif(k)) cand.set(k, "corriger");
          break;
        }
        let j = i - 1;
        while (j >= 0 && !coupure(j)) {
          if (LEXIQUE.has(x[j])) cand.set(j, "corriger");
          else if (!(DETERMINANTS.has(f[j]) || f[j] === "plus")) break;
          j -= 1;
        }
      }
      if ((i === 0 || coupure(i - 1)) && DET_ROLE.has(f[i]) && !(i > 0 && autrePersonne(toks[i - 1], kS))) {
        let k = null;
        let j = i + 1;
        if (j + 1 < f.length && f[j] === "plus" && LEXIQUE.has(x[j + 1]) && !partitif(j + 1) && !devantUnNom(j + 1)) k = j + 1;
        else {
          while (j < f.length && LEXIQUE.has(x[j]) && !ROLES_LX.has(x[j]) && !coupure(j)) j += 1;
          if (j < f.length && ROLES_LX.has(x[j]) && !(j + 1 < f.length && !coupure(j) && autrePersonne(toks[j + 1], kS))) k = j;
        }
        if (k !== null && !cand.has(k) && groupeFerme(k)) {
          const auRefrain = Lg.section && (Lg.section.type === "chorus" || Lg.section.type === "finalchorus");
          cand.set(k, auRefrain || lignesNom.has(Lg.num) ? "corriger" : "verifier");
        }
      }
    }
    const vus = new Set();
    for (const k of [...cand.keys()].sort((a, b) => a - b)) {
      const [gk, autre] = LEXIQUE.get(x[k]);
      if (!((attendu && gk !== attendu) || g === "neutre")) continue;
      const w = toks[k], niveau = cand.get(k);
      const cleVu = w + "|" + autre + "|" + niveau;
      if (vus.has(cleVu)) continue;
      vus.add(cleVu);
      fautes.push(Lg.num);
      if (telQuel && motsClient.has(fold(w))) {
        verifier("accords.client", `« ${w} » (texte du client, « tel quel ») ne s’accorde pas avec Pour = ${g}.`, { lignes: [Lg.num] });
      } else if (g === "neutre") {
        (niveau === "corriger" ? corriger : verifier)("accords", `« ${w} » : Pour = Neutre, utiliser un mot épicène (magique, drôle, formidable…) ou tourner la phrase autrement.`, { lignes: [Lg.num] });
      } else {
        (niveau === "corriger" ? corriger : verifier)("accords", `« ${w} » ne s’accorde pas avec Pour = ${g === "il" ? "Il" : "Elle"} : écrire « ${autre} ».`, { lignes: [Lg.num] });
      }
    }
  }
  // pronoms
  const pronFaux = { il: /\belle\b/, elle: /\bil\b/, neutre: /\b(il|elle)\b/ }[g];
  if (pronFaux) {
    const prec = new Map();
    for (const s of sections) for (let i = 1; i < s.lignes.length; i++) prec.set(s.lignes[i].num, s.lignes[i - 1]);
    const lignesP = [], seuls = [];
    for (const Lg of chant) {
      const t = fold(Lg.texte).replace(IMPERSONNEL, " ");
      if (pronFaux.test(t)) {
        lignesP.push(Lg.num);
        const contexte = (Lg.texte.match(WORD_RE) || []).concat(prec.has(Lg.num) ? prec.get(Lg.num).texte.match(WORD_RE) || [] : []);
        if (!contexte.some((w) => autrePersonne(w, kS))) seuls.push(Lg.num);
      }
    }
    if (lignesP.length) {
      if (g === "neutre") verifier("accords.pronom", "Pour = Neutre : « il » / « elle » utilisé.", { lignes: lignesP });
      else if (seuls.length >= 3) corriger("accords.pronom", `« ${g === "il" ? "elle" : "il"} » revient ${seuls.length} fois sans autre personne à côté alors que Pour = ${g === "il" ? "Il" : "Elle"}.`, { lignes: seuls });
      else verifier("accords.pronom", "Pronom de l’autre genre : vérifier qu’il désigne quelqu’un d’autre.", { lignes: lignesP });
    }
  }
  const pm = chant.filter((Lg) => Lg.texte.includes("·")).map((Lg) => Lg.num);
  if (pm.length) corriger("accords.point_median", "Point médian (·) : imprononçable. Choisir un mot épicène.", { lignes: pm });
  return fautes;
}

// Texte court montré au client (résumé des changements, question de l’IA) : vérifié comme les paroles, et contre
// l’hameçonnage (numéro à rappeler, « paiement refusé », « cliquez »…).
export function texteClientSur(t, max = 400) {
  const s = canon(t).trim();
  if (!s || [...s].length > max) return false;
  if (/https?:|www\.|@|<|>|```|demande_client|\{|\}/i.test(s)) return false;
  if (/[\p{L}\p{N}]\.[\p{L}\p{N}]/u.test(s)) return false;
  if (NON_LATIN.test(s)) return false;
  if ((s.match(/\p{N}/gu) || []).length >= 4 || /\p{N}[\s.\-]*\p{N}[\s.\-]*\p{N}/u.test(s)) return false; // numéros
  const lp = lignePliee(s);
  if (ADRESSE_EPELEE.test(lp) || HAMECONNAGE.some((re) => re.test(lp.trim()))) return false;
  if ((s.match(WORD_RE) || []).some((w) => GROS_MOTS.has(fold(w).replaceAll("-", ""))) || GROS_EXPRESSIONS.some((x) => lp.includes(x))) return false;
  return true;
}

/** Écart au questionnaire rédigé par l’IA (recopié dans l’historique lu par la routine) : court, factuel, sans consigne. */
export function ecartSur(t) {
  const s = canon(t).replace(/\s+/g, " ").trim();
  if (!texteClientSur(s, 80)) return false;
  const lp = lignePliee(s);
  return !CONSIGNES.some((x) => lp.includes(x));
}

/** Autre prononciation du MÊME prénom (« Ad-dam » pour Adam, « Ma-ël » pour Maël), jamais un autre prénom. */
export function prenomProche(S, P, pron = "") {
  const a = pfold(S);
  const proche = (x) => { const b = pfold(x); return !!b && levenshtein(a, b) <= Math.max(1, Math.floor(b.length / 3)); };
  return !!a && (proche(P) || (!!pron && proche(pron)));
}

// Préchauffage au chargement du Worker (portée globale, hors du temps de calcul des requêtes) : compile les
// expressions régulières et le code du contrôle une fois, pour que la 1re vraie requête reste rapide.
const ECHANTILLON = ["[Verse 1]", "Il se lève comme un T-rex, il rugit dans le couloir", "Six bougies sur le gâteau, ce matin c'est son grand soir",
  "Ballon au pied, casquette à l'envers, papi Jo applaudit", "Té-o fonce comme le tonnerre, Spider-Man (bis) 7 ans !", "", "[Pre-Chorus]",
  "Tout le monde est là, les copains, la famille", "Allez on chante, on tape des mains, ça pétille !", "", "[Chorus]",
  "Té-o, Té-o, joyeux anniversaire !", "Le roi des dinos, le champion de la Terre", "Six ans aujourd'hui, le plus fort de l'univers",
  "Té-o, Té-o, joyeux anniversaire !", "", "[Verse 2]", "Il connaît tous les dinos, le Tricératops, le Diplo",
  "Il marque des buts de légende et fait rire sa sœur Margot", "Un cœur gros comme un volcan, toujours prêt pour l'aventure",
  "Avec Té-o chaque journée, c'est du rire à toute allure !", "", "[Bridge]", "Souffle fort sur tes bougies, fais un vœu, ferme les yeux",
  "Que tes rêves soient géants, aussi grands que les cieux", "", "[Final Chorus]", "Té-o, Té-o, joyeux anniversaire !",
  "Le roi des dinos, le champion de la Terre", "", "[Outro]", "Rooaaar ! Joyeux anniversaire Té-o !"].join("\n");
try {
  for (let i = 0; i < 3; i++) {
    controler({
      paroles: ECHANTILLON, titre: "Le roi des dinos", prenomChante: "Té-o", demande: "plus de dinosaures",
      precedente: { paroles: ECHANTILLON },
      regles: { prenom: "Théo", prenom_chante: "Té-o", genre: "il", entourage_noms: ["Jo"], appellations_client: { papi: ["papi"] }, a_eviter_termes: ["les araignées", "noir", "dinosaures"], age: "6 ans", occasion: "Anniversaire", message_fin: "Joyeux anniversaire", pack: "premium", exempts_forts: ["theo"] },
    });
  }
} catch { /* jamais bloquant */ }
