// Contrôle rapide des paroles réécrites par l’IA, AVANT de les montrer au client.
// Port fidèle des règles bloquantes (« À CORRIGER ») de pipeline/controle_paroles.py : mêmes codes, mêmes listes
// (listes.json), même logique. Les règles qui demandent l’analyse fine du questionnaire (découpage de l’Entourage,
// termes « À éviter », noms exemptés) sont calculées UNE fois par le script Python au moment de l’email E2 et
// rangées dans brief_ia.regles : le Worker ne les recalcule pas.
// Non portés (le contrôle Python complet reste le juge final au passage de 9 h / 19 h, avant Suno) : accords
// il/elle, questions de prononciation, passions/qualités (simples avertissements), mode B « tel quel » détaillé, style.
//
// Langues (paroles en anglais ou en espagnol, client d’une autre langue) : même logique que le « Profil » de
// pipeline/controle_paroles.py. Règles neutres (format Suno, chiffres, symboles, balises, prénom, entourage, marques,
// sécurité) : bloquantes partout. Règles de langue : bloquantes quand une liste existe pour la langue (listes.json →
// langues.en / langues.es : âge, occasion, message de fin, « À éviter », abréviations, balises traduites, marques
// internationales) ; sans liste (accords, surnoms familiaux, tiret du prénom), simple avertissement « …non_controle ».
// Sécurité (src/securite.json) : listes PAR LANGUE, jamais fusionnées (paroles → langue des paroles ; résumé et
// question de l’IA → langue du client). Une commande française (sans langue, ou fr / fr) est contrôlée comme avant.
import {
  L, canon, fold, cle, pfold, mots, dehyph, lignePliee, estMajuscule, estMinuscule, toutMajuscules, levenshtein,
  racine, motsContenu, enLettres, ordinal, romain, NOMBRE_RE, suggestionNombre, syllabesMot, syllabesLigne,
  FAMILLE_DE, groupeAppel, correspond, extrait, PARENTHESES_SPECIALES, CROCHETS_SPECIAUX, WORD_RE, LETTRES_RE, STOP,
} from "./texte.js";
import SECURITE from "./securite.json" with { type: "json" };
import { langueOuNull } from "./i18n.js";

const IGNORABLES = new Set(L.ignorables);
const MARQUES_MOTS_COURANTS = new Set(L.marques_mots_courants);
const MARQUES_FORME_EXACTE = new Set(L.marques_forme_exacte);
const ARTISTES = new Set(L.artistes);
const FIGEES = new Set(L.figees_eviter.map(([a, b]) => a + " " + b));

// Variantes des marques découpées une fois pour toutes (économie de temps de calcul dans le Worker).
function preparerMarques(liste) {
  const marques = liste.map(([nom, variantes, pp]) => ({
    nom, pp, variantes: [nom, ...variantes].map((v) => {
      const parts = (canon(v).match(LETTRES_RE) || []).map(cle).filter(Boolean);
      return { v, parts, kv: parts.join(""), canonV: canon(v) };
    }).filter((x) => x.kv.length >= 3),
  }));
  // Index par première lettre : seules les variantes qui peuvent commencer sur un mot du vers sont essayées
  // (au lieu des 181 variantes à chaque vers : c’était la plus grosse dépense de calcul du contrôle).
  const index = new Map();
  marques.forEach((m, mi) => m.variantes.forEach((x, vi) => {
    const l = index.get(x.kv[0]) || [];
    l.push([mi, vi, x.kv]);
    index.set(x.kv[0], l);
  }));
  return { marques, index };
}
const MARQ_FR = { ...preparerMarques(L.marques), motsCourants: MARQUES_MOTS_COURANTS, ambigus: new Set(), artistes: ARTISTES };
// Paroles en anglais ou en espagnol : liste française + liste internationale (Patrulla Canina, Bob Esponja…), comme
// Profil.marques de pipeline/controle_paroles.py ; « ambigus » (Pluto, Encanto…) = simple avertissement.
const INTL = L.langues?.en || {};
const MARQ_INTL = {
  ...preparerMarques([...L.marques, ...(INTL.marques || [])]),
  motsCourants: new Set([...MARQUES_MOTS_COURANTS, ...(INTL.marques_mots_courants || [])]),
  ambigus: new Set(INTL.marques_ambigus || []), artistes: new Set([...ARTISTES, ...(INTL.artistes || [])]),
};

// ------------------------------------------------------------------------------------------------ langues
// Morphologie simple de l’anglais et de l’espagnol (port de pipeline/langues.py : racine, _formes_en, _formes_es).
const LANGUES_L = L.langues || {};
function racineLangue(m, lg) {
  m = fold(m).replaceAll("-", "").replaceAll("'", "");
  for (const suf of LANGUES_L[lg]?.suffixes || []) if (m.endsWith(suf) && m.length - suf.length >= 3) return m.slice(0, -suf.length);
  return m;
}
function formesEn(k) {
  const bases = new Set([k]);
  if (k.length > 4 && k.endsWith("ies")) bases.add(k.slice(0, -3) + "y");
  if (k.length > 4 && k.endsWith("ves")) { bases.add(k.slice(0, -3) + "f"); bases.add(k.slice(0, -3) + "fe"); }
  if (k.length > 4 && k.endsWith("es")) bases.add(k.slice(0, -2));
  if (k.length > 3 && k.endsWith("s")) bases.add(k.slice(0, -1));
  const out = new Set(bases);
  for (const b of bases) {
    for (const x of [b + "s", b + "es", b + "ing", b + "ed"]) out.add(x);
    if (b.endsWith("y")) { out.add(b.slice(0, -1) + "ies"); out.add(b.slice(0, -1) + "ied"); }
    if (b.endsWith("f")) out.add(b.slice(0, -1) + "ves");
    if (b.endsWith("fe")) out.add(b.slice(0, -2) + "ves");
    if (b.endsWith("e")) { out.add(b.slice(0, -1) + "ing"); out.add(b + "d"); }
    if (b.length >= 3 && !"aeiouyw".includes(b.at(-1))) {
      const d = b.at(-1);
      for (const x of [b + "y", b + "ie", b + "ies", b + d + "y", b + d + "ie", b + d + "ies", b + d + "ing", b + d + "ed"]) out.add(x);
    }
  }
  return out;
}
function formesEs(k) {
  const bases = new Set([k]);
  if (k.length > 4 && k.endsWith("ces")) bases.add(k.slice(0, -3) + "z");
  if (k.length > 4 && k.endsWith("es")) bases.add(k.slice(0, -2));
  if (k.length > 3 && k.endsWith("s")) bases.add(k.slice(0, -1));
  const out = new Set(bases);
  for (const b of bases) {
    out.add(b + "s"); out.add(b + "es");
    if (b.endsWith("z")) out.add(b.slice(0, -1) + "ces");
    const f = b.slice(-1);
    if (f === "o" || f === "a") for (const x of ["o", "a", "os", "as", "ito", "ita", "itos", "itas", "illo", "illa", "illos", "illas", "ote", "ota"]) out.add(b.slice(0, -1) + x);
    else if (f === "e") for (const x of ["cito", "cita", "citos", "citas"]) out.add(b + x);
    else if (f && !"aeiou".includes(f)) for (const x of ["a", "as", "es", "cito", "cita", "citos", "citas"]) out.add(b + x);
  }
  return out;
}
/** Formes proches d’un mot plié dans une langue (fr : formesProches, inchangée). */
function formesLangue(k, lg) {
  if (lg === "fr") return formesProches(k);
  return memoriser(`F:${lg}:${k}`, () => {
    const kk = fold(k).replace(/^[-']+|[-']+$/g, "");
    return new Set([...(lg === "en" ? formesEn(kk) : formesEs(kk))].filter((x) => x.length >= 2).map((x) => x.replaceAll("-", "")));
  });
}
const racineDe = (lg) => (lg === "fr" ? racine : (m) => racineLangue(m, lg));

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
// Sécurité par langue (jamais fusionnées) : gros mots, adresse épelée, hameçonnage, consignes, proches, noms communs.
const SECU = {};
for (const lg of ["fr", "en", "es"]) {
  const x = SECURITE[lg];
  if (!x) continue;
  const familles = lg === "fr" ? [...Object.values(L.familles).flat(), ...Object.values(L.appellations).flat()]
    : Object.values(L.langues?.[lg]?.familles || {}).flat();
  SECU[lg] = {
    gros: new Set(x.gros_mots), grosExpr: x.gros_mots_expressions.map((e) => ` ${e} `), adresse: new RegExp(x.adresse_epelee),
    hamecon: x.hameconnage.map((e) => new RegExp(`(?:^| )${e}(?: |$)`)), consignes: x.consignes.map((e) => ` ${e}`),
    communs: new Set(x.noms_communs_majuscule),
    // mots de parenté ou d’amitié (et animaux de compagnie) après lesquels vient souvent un prénom : « Tata Julie »
    proches: new Set([...familles, ...x.proches_extra].map((e) => fold(e))),
  };
}
const secu = (lg) => SECU[lg] || SECU.fr;
const COMMUNS_MAJ = SECU.fr.communs, PROCHES = SECU.fr.proches;

// Balises écrites dans une autre langue que l’anglais ([Coro], [Estrofa]…) : à corriger dans des paroles anglaises
// ou espagnoles (pipeline/langues.py BALISES_TRADUITES ; Suno les chanterait).
const BALISES_TRADUITES = ["fr", "en", "es"].flatMap((lg) => LANGUES_L[lg]?.balises || [])
  .map(([m, t, s]) => [new RegExp("^(?:" + m + ")$"), t, s]);
const ABREVIATIONS_FR = /(?<![\p{L}\p{N}_-])(M|Mme|Mlle|Dr|Pr|St|Ste|etc|cf|ex|env|km|kg|cm|min|sec|bd|av)\./gu;
/** Motif Python (« \w » Unicode) → expression JavaScript équivalente. */
const regexPython = (m, drapeaux = "gu") => (m ? new RegExp(m.replaceAll("[\\w-]", "[\\p{L}\\p{N}_-]"), drapeaux) : null);

const famDe = (familles) => new Map(Object.entries(familles || {}).flatMap(([fam, lst]) => lst.map((x) => [x, fam])));
const PROFILS = new Map();
/**
 * Listes et fonctions du contrôle pour une chanson en langue lp et un client de langue lc (Profil du script Python).
 * fr / fr : les listes françaises d’avant, sans aucun changement.
 */
export function profil(lp = "fr", lc = null) {
  lp = langueOuNull(lp) || "fr";
  lc = langueOuNull(lc) || lp;
  const k = `${lp}/${lc}`;
  if (PROFILS.has(k)) return PROFILS.get(k);
  const P = { cle: k, lp, lc, fr: lp === "fr" && lc === "fr", secu: secu(lp) };
  const X = LANGUES_L[lp] || {};
  if (lp === "fr") {
    Object.assign(P, {
      stop: STOP, familles: L.familles, familleDe: FAMILLE_DE, groupeAppel, appellations: L.appellations, figees: FIGEES,
      garde: ["noel", "fouettard"], passion: L.passion_mots, racine, formes: formesProches, marques: MARQ_FR,
      balisesTraduites: [], entete: null, abreviations: ABREVIATIONS_FR,
    });
  } else {
    const figees = new Set([...FIGEES, ...["en", "es"].flatMap((g) => (LANGUES_L[g]?.figees_eviter || []).map(([a, b]) => `${a} ${b}`))]);
    Object.assign(P, {
      stop: new Set(X.stop || []), familles: X.familles || {}, familleDe: famDe(X.familles), groupeAppel: () => null,
      appellations: {}, figees, garde: [...new Set([...figees].map((x) => x.split(" ")[1]))].sort(), passion: X.passion_mots || {},
      racine: (m) => racineLangue(m, lp), formes: (x) => formesLangue(x, lp), marques: MARQ_INTL,
      balisesTraduites: BALISES_TRADUITES, abreviations: regexPython(X.abreviations) || ABREVIATIONS_FR,
      entete: X.entete_sans_crochets ? new RegExp(`^(?:${X.entete_sans_crochets})$`) : null,
    });
  }
  if (lc !== lp) { // acheteur d’une autre langue : ses réponses sont lues avec les mots des deux langues
    const Y = LANGUES_L[lc] || {};
    P.stop = new Set([...P.stop, ...(lc === "fr" ? STOP : Y.stop || [])]);
    P.familleDe = new Map([...(lc === "fr" ? FAMILLE_DE : famDe(Y.familles)), ...P.familleDe]);
  }
  PROFILS.set(k, P);
  return P;
}

// Demande qui touche à la structure (la longueur peut alors changer de plus de 30 %), dans la langue du client.
const STRUCTUREL = {
  fr: /raccourc|court|allong|long|couplet|refrain|pont|ajout|enlev|retir|supprim/,
  en: /short|long|verse|chorus|bridge|outro|add|remov|delete|cut|drop|extra|more line|fewer|less/,
  es: /cort|larg|estrofa|estribillo|coro|puente|anad|agreg|quit|elimin|borr|sac|mas verso|menos/,
};

/** « 6 » → « six » / « seis » (anglais, espagnol) : suggestion pour l’IA, d’après listes.json (0 à 120). */
function suggestionLangue(txt, lg) {
  const X = LANGUES_L[lg] || {};
  const m = /^(\d+)\s*(\D*)$/.exec(String(txt).trim());
  if (!m) return null;
  const n = parseInt(m[1], 10);
  return (m[2] ? X.ordinaux?.[n] : X.nombres?.[n]) || null;
}

/** Âge chanté en lettres (pipeline/langues.py age_present) ; tp : vers pliés « mot mot » entourés d’espaces. */
export function agePresent(n, tp, lg) {
  const X = LANGUES_L[lg];
  if (!X || n <= 0) return false;
  if (n >= (X.nombres || []).length) return true; // au-delà de 120 : laissé au contrôle Python (juge final)
  const plie = (x) => fold(x || "").replaceAll("-", " ");
  const mots_ = lg === "en" ? [plie(X.nombres[n])] : [plie(X.nombres[n]), plie(X.nombres_apocope[n])];
  const ordis = (lg === "en" ? [X.ordinaux[n]] : [X.ordinaux[n], X.ordinaux_apocope[n], (X.ordinaux[n] || "").replace(/o\b/g, "a")]).map(plie).filter(Boolean);
  const apres = lg === "en" ? ["birthday", "year", "birthdays"] : ["cumpleanos", "cumple", "ano", "aniversario"];
  for (const m of mots_) {
    if ((X.unites_age || []).some((u) => tp.includes(` ${m} ${u} `)) || (X.avant_age || []).some((v) => tp.includes(` ${v} ${m} `))) return true;
  }
  return ordis.some((o) => apres.some((a) => tp.includes(` ${o} ${a} `)));
}

/** Port de Controle._age_occasion_message_langue (paroles en anglais ou en espagnol). */
function ageOccasionMessageLangue({ R, chant, sections, pliesChant, texteChantPlie, corriger, verifier, lgP, lgC, PR }) {
  const X = LANGUES_L[lgP] || {};
  const ageM = /\d+/.exec(String(R.age || ""));
  const occTxt = String(R.occasion || "");
  const occF = fold(occTxt);
  if (ageM) {
    const n = parseInt(ageM[0], 10);
    const nb = lgP === "en" ? X.nombres?.[n] : X.nombres_apocope?.[n];
    const sugg = nb ? (lgP === "en" ? `${nb} year${n !== 1 ? "s" : ""} old` : `${nb} año${n !== 1 ? "s" : ""}`) : String(n);
    const enChiffres = chant.filter((Lg) => new RegExp(`(?<!\\d)${n}(?!\\d)`).test(Lg.texte)).map((Lg) => Lg.num);
    if (agePresent(n, texteChantPlie, lgP)) { /* ok */ } else if (enChiffres.length) corriger("age", `Âge écrit en chiffres : écrire « ${sugg} ».`, { lignes: enChiffres });
    else if (n > 0) {
      const msg = `Âge donné (${n} ans) mais « ${sugg} » n’apparaît pas (${lgP === "en" ? "« six years », « turning six », « sixth birthday »" : "« seis años », « cumples seis », « sexto cumpleaños »"}).`;
      if (occF.includes("anniversaire") || !R.adulte) corriger("age", msg); else verifier("age", msg);
    }
  }
  if (occTxt.trim()) {
    const cleOcc = Object.keys(L.occasions).find((k) => occF.startsWith(fold(k)));
    if (cleOcc) {
      const kws = X.occasions?.[cleOcc] || [];
      if (!correspond(pliesChant, texteChantPlie, kws)) corriger("occasion", `L’occasion « ${occTxt} » n’est pas évoquée (aucun mot comme ${kws.slice(0, 4).join(", ")}…).`);
    }
  }
  const msg = String(R.message_fin || "");
  if (msg.trim()) {
    const contenu = motsContenu(msg, 3, PR.stop).map(PR.racine);
    if (contenu.length) {
      const outroS = sections.filter((s) => s.type === "outro").flatMap((s) => s.lignes);
      const outro = outroS.length ? outroS : (sections.length ? sections.at(-1).lignes : []);
      const rOutro = new Set(outro.flatMap((Lg) => (Lg.texte.match(WORD_RE) || []).map(PR.racine)));
      const rTout = new Set(pliesChant.map(PR.racine));
      const partOutro = contenu.filter((r) => rOutro.has(r)).length / contenu.length;
      const partTout = contenu.filter((r) => rTout.has(r)).length / contenu.length;
      if (partOutro >= 0.6) { /* ok */ } else if (partTout >= 0.6) verifier("message_fin", "Message de fin présent, mais pas dans l’Outro.");
      else if (lgC !== lgP) verifier("message_fin", `Message de fin écrit dans une autre langue que les paroles : vérifier qu’il est repris (traduit) dans l’Outro : « ${extrait(msg, 60)} ».`);
      else corriger("message_fin", `Message de fin du client absent : « ${extrait(msg, 60)} ».`);
    }
  }
}

// ------------------------------------------------------------------------------------------------ lecture
export function classerBalise(contenu, traduites = []) {
  const t = fold(contenu).split(/[:|]| - /)[0].trim();
  for (const [re, type] of BALISES_EN) if (re.test(t)) return { sorte: "en", type };
  if (MODIFS_EN.test(t)) return { sorte: "en", type: "modif" };
  for (const [re, type, sugg] of BALISES_FR) {
    if (re.test(t)) {
      const num = /\d+/.exec(t);
      return { sorte: "fr", type, suggestion: sugg.replace("{n}", num ? num[0] : "1") };
    }
  }
  for (const [re, type, sugg] of traduites) {
    if (re.test(t)) {
      const num = /\d+/.exec(t);
      return { sorte: "traduite", type, suggestion: sugg.replace("{n}", num ? num[0] : "1") };
    }
  }
  return { sorte: "inconnue" };
}

export function lireParoles(texte, traduites = []) {
  const lignes = [], sections = [];
  let cur = null;
  String(texte).split(/\r\n|\r|\n/).forEach((brut, idx) => {
    const num = idx + 1;
    const t = canon(brut).trim();
    if (!t) { lignes.push({ num, brut, texte: t, type: "vide" }); return; }
    const m = /^\[([^[\]]+)\]$/.exec(t);
    if (m) {
      lignes.push({ num, brut, texte: t, type: "balise" });
      const k = classerBalise(m[1], traduites);
      const type = k.sorte === "en" || k.sorte === "fr" || k.sorte === "traduite" ? k.type : "autre";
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

// Familles « À éviter » des 3 langues, rangées par concept (mort / death / muerte) : comme
// familles_eviter_langues() de pipeline/controle_paroles.py.
let FAMILLES_EVITER = null;
function famillesEviterLangues() {
  if (!FAMILLES_EVITER) {
    FAMILLES_EVITER = Object.entries(L.synonymes_eviter).map(([concept, lst]) => [concept, {
      fr: [concept, ...lst],
      en: (LANGUES_L.en?.synonymes_eviter?.[concept] || []).map((m) => fold(m)),
      es: (LANGUES_L.es?.synonymes_eviter?.[concept] || []).map((m) => fold(m)),
    }]);
  }
  return FAMILLES_EVITER;
}

/** Paroles en anglais ou en espagnol, ou client d’une autre langue (Profil non français du script Python). */
function familleEviterLangues(k, P) {
  const ks = new Set([k]);
  if (k.length > 3 && "sx".includes(k.at(-1))) ks.add(k.slice(0, -1));
  const stricts = new Set(), theme = new Set();
  for (const [, parLangue] of famillesEviterLangues()) {
    for (const [lg, membres] of Object.entries(parLangue)) {
      const r = racineDe(lg);
      if (membres.some((m) => { const f = formesLangue(m, lg); return [...ks].some((x) => f.has(x)) || (k.length >= 5 && r(k) === r(m)); })) {
        for (const lst of Object.values(parLangue)) for (const m of lst) stricts.add(m);
        break;
      }
    }
  }
  for (const x of ks) {
    const fam = P.familleDe.get(x);
    if (fam) for (const m of P.familles[fam] || []) stricts.add(fold(m));
    const g = P.groupeAppel(x);
    if (g) for (const m of P.appellations[g]) stricts.add(fold(m));
  }
  for (const [cleP, lst] of Object.entries(L.passion_mots)) {
    const autres = P.passion[cleP];
    const proche = racine(cleP) === racine(k) || cle(k).startsWith(cle(cleP)) || (autres || []).some((m) => k === fold(m));
    if (proche) for (const m of autres || lst) theme.add(fold(m));
  }
  stricts.delete(k);
  for (const x of stricts) theme.delete(x);
  return { stricts, theme };
}

function preparerMot(k, avecFamille, P = null) {
  const pf = !P || P.fr;
  return memoriser(`m:${avecFamille ? 1 : 0}:${pf ? "" : P.cle}:${k}`, () => {
    const { stricts, theme } = !avecFamille ? { stricts: new Set(), theme: new Set() } : pf ? familleEviter(k) : familleEviterLangues(k, P);
    const fStricts = new Set();
    for (const x of stricts) for (const f of (pf ? formesProches(x) : P.formes(x))) fStricts.add(f);
    // le mot du client peut être dans sa langue ou dans celle des paroles
    const formes = pf ? formesProches(k) : new Set([...new Set([P.lp, P.lc])].flatMap((lg) => [...formesLangue(k, lg)]));
    const rac = pf ? racine : P.racine;
    return {
      formes, fStricts, racineK: k.length >= 5 ? rac(k) : null, rac,
      theme: [...theme].map((x) => [x.replaceAll("-", ""), x.length >= 5]),
    };
  });
}

function motDans(k, toks, avecFamille = true, P = null) {
  const { formes, fStricts, racineK, theme, rac } = preparerMot(k, avecFamille, P);
  for (const [brut, t] of toks) {
    const tt = t.replaceAll("-", "");
    if (formes.has(tt) || fStricts.has(tt) || (racineK !== null && rac(tt) === racineK)) return { mot: brut, strict: true };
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
export function marquesDans(texte, artistesSeulementSansMaj = false, M = MARQ_FR) {
  const { marques: MARQUES, index: MARQUES_PAR_INITIALE, artistes: ARTISTES_M } = M;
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
            if (artistesSeulementSansMaj && !maj && !ARTISTES_M.has(nom)) break;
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
 * @param {string} [p.langue]       langue des paroles (fr | en | es ; défaut regles.langue, sinon fr)
 * @param {string} [p.langueClient] langue du client (défaut regles.langue_client, sinon la langue des paroles)
 * @returns {{ok:boolean, problemes:Array, avertissements:Array, derogations:Array}}
 */
export function controler({ paroles, titre = "", prenomChante = "", regles = {}, demande = "", derogations = [], precedente = null, motsConnus = null, langue = null, langueClient = null }) {
  const R = regles || {};
  const lgP = langueOuNull(langue) || langueOuNull(R.langue) || "fr";
  const lgC = langueOuNull(langueClient) || langueOuNull(R.langue_client) || lgP;
  const PR = profil(lgP, lgC);
  const nonControle = (code, quoi) => verifier(code, `Non contrôlé en ${{ en: "anglais", es: "espagnol" }[lgP] || lgP} (contrôle allégé) : ${quoi}. À relire à la main.`);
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

  const { lignes, sections, chant } = lireParoles(paroles, PR.balisesTraduites);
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
        const k = classerBalise(Lg.texte.slice(1, -1), PR.balisesTraduites);
        if (k.sorte === "fr") corriger("balises.francais", `Balise en français ${Lg.texte} : écrire ${k.suggestion}.`, { lignes: [Lg.num] });
        else if (k.sorte === "traduite") corriger("balises.traduite", `Balise traduite ${Lg.texte} : Suno comprend seulement les balises anglaises, écrire ${k.suggestion}.`, { lignes: [Lg.num] });
        else if (k.sorte === "inconnue") corriger("balises.inconnue", `Balise inconnue ${Lg.texte} : utiliser seulement [Verse 1], [Pre-Chorus], [Chorus], [Verse 2], [Bridge], [Final Chorus], [Outro] ou [Whispered].`, { lignes: [Lg.num] });
      } else if (Lg.type === "chant") {
        if (Lg.texte.includes("[") || Lg.texte.includes("]")) corriger("balises.dans_ligne", "Crochets au milieu d’un vers : une balise doit être seule sur sa ligne.", { lignes: [Lg.num] });
        const nu = fold(Lg.texte).replace(/^[ *#_(){}<>:\-.=]+|[ *#_(){}<>:\-.=]+$/g, "");
        if (ENTETE_SANS_CROCHETS.test(nu) || (PR.entete && PR.entete.test(nu))) corriger("balises.sans_crochets", `« ${extrait(Lg.texte, 30)} » ressemble à un titre de section sans crochets.`, { lignes: [Lg.num] });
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
      const s = lgP === "fr" ? suggestionNombre(m[0]) : suggestionLangue(m[0], lgP);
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
    const ab = [...Lg.texte.matchAll(PR.abreviations)];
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
    if (lgP === "fr" && !S.includes("-") && syllabesMot(P) >= 2) corriger("prenom.tiret", `« ${S} » sans tiret : écrire le prénom découpé avec un tiret (Té-o, A-dam, I-nès).`);
    if (lgP === "fr" && !changeParDemande && pron && pron.includes("-") && /^\p{L}+(?:\s*-\s*\p{L}+)+$/u.test(pron)) {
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

  // 7. Appellations (Papi / Papy) : orthographe du client (paroles anglaises ou espagnoles : non contrôlé)
  if (lgP !== "fr") nonControle("appellation.non_controle", "surnoms familiaux (Grandma / Nana, Abuela / Yaya…)");
  else {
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
    const proches = lgP === "fr" ? PROCHES : PR.secu.proches, communs = lgP === "fr" ? COMMUNS_MAJ : PR.secu.communs;
    for (const Lg of chant) {
      const ms = [...Lg.texte.matchAll(WORD_RE)];
      for (let i = 0; i + 1 < ms.length; i++) {
        const f = fold(ms[i][0]);
        if (!proches.has(f) && !(f.length > 3 && "sx".includes(f.at(-1)) && proches.has(f.slice(0, -1)))) continue;
        if (!/^[\s,]*$/.test(Lg.texte.slice(ms[i].index + ms[i][0].length, ms[i + 1].index))) continue;
        const w = ms[i + 1][0];
        const kw = cle(w);
        if (!estMajuscule(w[0]) || !kw || kw === kP || kw === kS || motsConnus.has(kw) || communs.has(fold(w)) || PR.stop.has(fold(w))) continue;
        if (lgP !== "fr" && proches.has(fold(w))) continue; // « Grandma », « Mom » : un lien, pas un prénom
        corriger("entourage.invente", `« ${w} » : ce prénom n’est ni dans le questionnaire ni dans une demande du client. N’invente aucun proche.`, { lignes: [Lg.num] });
      }
    }
  }

  // 8. « À éviter » (consigne impérative du client : jamais de dérogation)
  {
    const titreC = canon(titre);
    const cibles = chant.map((Lg) => [Lg.num, Lg.texte]).concat(titreC ? [[0, titreC]] : []);
    for (const t of R.a_eviter_termes || []) {
      const motsT = mots(t).filter((w) => !PR.stop.has(fold(w)));
      const phrase = lignePliee(t).trim();
      const gardeFigee = phrase.split(" ").some((x) => PR.garde.includes(x));
      const touches = [], partiels = [], vus = [];
      for (const [num, texte] of cibles) {
        const lp = lignePliee(texte);
        let toks = (texte.match(WORD_RE) || []).map((w) => [w, fold(w)]);
        if (!gardeFigee) {
          const sauter = new Set();
          for (let i = 0; i < toks.length - 1; i++) if (PR.figees.has(toks[i][1] + " " + toks[i + 1][1])) { sauter.add(i); sauter.add(i + 1); }
          toks = toks.filter((_, i) => !sauter.has(i));
        }
        if (lp.includes(" " + phrase + " ") && (gardeFigee || motsT.length > 1)) { touches.push(num); vus.push(phrase); continue; }
        if (motsT.length <= 1) {
          const k = motsT.length ? fold(motsT[0]) : phrase;
          if (k.includes(" ")) continue;
          const r = motDans(k, toks, true, PR);
          if (r.mot && r.strict) { touches.push(num); vus.push(r.mot); } else if (r.mot) partiels.push(num);
        } else {
          const contenu = motsT.filter((w) => cle(w).length >= 4).map(fold);
          const pres = contenu.map((w) => motDans(w, toks, false, PR).mot).filter(Boolean);
          if (contenu.length && pres.length === contenu.length) { touches.push(num); vus.push(...pres); } else if (pres.length) partiels.push(num);
        }
      }
      if (touches.length) corriger("a_eviter", `« ${t} » est dans « À éviter » mais ${[...new Set(vus)].map((v) => `« ${v} »`).join(", ")} apparaît : consigne impérative du client.`, { lignes: touches.filter(Boolean) });
      if (partiels.length) verifier("a_eviter", `« À éviter » dit « ${t} » : vérifier que le sujet n’est pas évoqué.`, { lignes: partiels.filter(Boolean) });
    }
    if (lgC !== lgP && (R.a_eviter_termes || []).length) verifier("a_eviter.langue", "« À éviter » écrit dans une autre langue que les paroles : seules les familles connues sont traduites automatiquement.");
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
      for (const { nom, pp, v, maj, decoupee } of marquesDans(Lg.texte, false, PR.marques)) {
        if ((PR.marques.motsCourants.has(nom) && !maj) || PR.marques.ambigus.has(nom)) { verifier("marques.evocation", `« ${v} » rappelle « ${nom} ».`, { lignes: [Lg.num] }); continue; }
        if (statut(v, pp)) continue;
        if (decoupee) corriger("marques.decoupee", `« ${nom} » écrit en morceaux ou épelé : c’est toujours un personnage, une marque, un club ou une célébrité. Ne pas le nommer.`, { lignes: [Lg.num] });
        else corriger("marques", `« ${nom} » : personnage, marque, club ou célébrité. L’évoquer à notre façon, sans le nommer.`, { lignes: [Lg.num] });
      }
    }
    for (const { nom, pp, v, maj, decoupee } of marquesDans(titre, false, PR.marques)) {
      if ((PR.marques.motsCourants.has(nom) && !maj) || PR.marques.ambigus.has(nom)) continue;
      const s = statut(v, pp);
      if (s !== "fort" && s !== "faible") corriger(decoupee ? "marques.decoupee" : "marques.titre", `Titre : « ${nom} » est un personnage ou une marque.`);
    }
  }

  // 9 bis. Accords avec « Pour » (Il / Elle / Neutre), port de c_accords
  if (lgP !== "fr") {
    const pm = chant.filter((Lg) => Lg.texte.includes("·")).map((Lg) => Lg.num);
    if (pm.length) corriger("accords.point_median", "Point médian (·) : imprononçable. Choisir un mot épicène.", { lignes: pm });
    nonControle("accords.non_controle", `accords avec Pour = ${R.genre || "?"} (${lgP === "en" ? "he / she / they, his / her / their" : "él / ella, pequeño / pequeña, niño / niña"})`);
  } else if (R.genre) controlerAccords({ chant, sections, R, P, S, lignesNom, corriger, verifier, telQuel });

  // 10. Âge, occasion, message de fin (paroles anglaises ou espagnoles : dans leur langue)
  if (!modeB && lgP !== "fr") ageOccasionMessageLangue({ R, chant, sections, pliesChant, texteChantPlie, corriger, verifier, lgP, lgC, PR });
  else if (!modeB) {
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
      const d = fold(demande);
      const structurel = STRUCTUREL.fr.test(d) || [lgP, lgC].some((lg) => lg !== "fr" && STRUCTUREL[lg]?.test(d));
      if (n0 && Math.abs(n - n0) / n0 > 0.3 && !structurel) corriger("longueur.ecart", `${n} vers au lieu de ${n0} : la longueur ne doit pas changer autant sans demande du client.`);
    }
    // syllabes comptées en français seulement (anglais, espagnol : nombre de mots, comme le script Python)
    for (const Lg of chant) if ((lgP === "fr" ? syllabesLigne(Lg.texte) > 20 : (Lg.texte.match(WORD_RE) || []).length > 16) || Lg.texte.length > 110) verifier("longueur.vers", "Vers très long.", { lignes: [Lg.num] });
    // Pack Premium : même structure que les autres packs (décision du 02/10/2026 : le dessin animé 3D couvre TOUTE la
    // chanson). Plus de règle « [Verse 1] puis tout de suite [Chorus] », comme dans pipeline/controle_paroles.py.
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
    const { adresse, gros: grosMots, grosExpr } = PR.secu;
    const epelees = chant.filter((Lg) => adresse.test(lignePliee(Lg.texte))).map((Lg) => Lg.num);
    if (epelees.length || adresse.test(lignePliee(titre))) corriger("securite.lien", "Adresse web ou email épelée (« point com », « arobase »…) : interdit.", { lignes: epelees });
    // gros mots et insultes (liste courte, bloquante : jamais de dérogation)
    const gros = [];
    for (const Lg of chant.concat(titre ? [{ num: 0, texte: canon(titre) }] : [])) {
      const lp = lignePliee(Lg.texte);
      const mot = (Lg.texte.match(WORD_RE) || []).find((w) => grosMots.has(fold(w).replaceAll("-", "")));
      if (mot || grosExpr.some((x) => lp.includes(x))) gros.push([Lg.num, mot || ""]);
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
/** langue : celle du texte (langue du client pour le résumé et la question de l’IA). Listes de CETTE langue seulement. */
export function texteClientSur(t, max = 400, langue = "fr") {
  const X = secu(langueOuNull(langue) || "fr");
  const s = canon(t).trim();
  if (!s || [...s].length > max) return false;
  if (/https?:|www\.|@|<|>|```|demande_client|\{|\}/i.test(s)) return false;
  if (/[\p{L}\p{N}]\.[\p{L}\p{N}]/u.test(s)) return false;
  if (NON_LATIN.test(s)) return false;
  if ((s.match(/\p{N}/gu) || []).length >= 4 || /\p{N}[\s.\-]*\p{N}[\s.\-]*\p{N}/u.test(s)) return false; // numéros
  const lp = lignePliee(s);
  if (X.adresse.test(lp) || X.hamecon.some((re) => re.test(lp.trim()))) return false;
  if ((s.match(WORD_RE) || []).some((w) => X.gros.has(fold(w).replaceAll("-", ""))) || X.grosExpr.some((x) => lp.includes(x))) return false;
  return true;
}

/** Écart au questionnaire rédigé par l’IA (recopié dans l’historique lu par la routine) : court, factuel, sans consigne.
 *  Il est écrit en français, mais peut citer les mots d’un client d’une autre langue (langueClient) : ses gros mots et
 *  ses mots « consigne » sont alors vérifiés aussi, chaque liste dans sa langue. */
export function ecartSur(t, langueClient = "fr") {
  const lc = langueOuNull(langueClient) || "fr";
  const s = canon(t).replace(/\s+/g, " ").trim();
  if (!texteClientSur(s, 80, lc)) return false;
  const lp = lignePliee(s);
  return ![...new Set(["fr", lc])].some((lg) => secu(lg).consignes.some((x) => lp.includes(x)));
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
// Paroles anglaises et espagnoles FICTIVES : profils, familles « À éviter » des 3 langues, marques internationales.
const ECHANTILLON_EN = ["[Verse 1]", "Emma wakes up with a smile, it’s her sixth birthday today", "With Biscuit and her brother Leo, she dances all the way",
  "Paw Patrol (bis) 7 candles, Mr. Moon is shining bright", "Happy birthday Emma, we love you to the moon tonight", "", "[Coro]",
  "Emma, Emma, dancing queen of the stars", "Make a wish and blow the candles, Aunt Julie plays guitars", "", "[Outro]",
  "We love you to the moon and back, happy birthday Emma!"].join("\n");
const ECHANTILLON_ES = ["[Verse 1]", "Lucía sonríe con su gato Coco, hoy cumples seis años", "¡Feliz Navidad, pequeña! Con la Patrulla Canina 7",
  "Sr. Sol y tía Julia cantan con mucha alegría", "", "[Estribillo]", "Lucía, Lucía, estrella de la Navidad", "", "[Outro]",
  "Te queremos mucho, feliz Navidad Lucía"].join("\n");
try {
  for (let i = 0; i < 3; i++) {
    controler({
      paroles: ECHANTILLON, titre: "Le roi des dinos", prenomChante: "Té-o", demande: "plus de dinosaures",
      precedente: { paroles: ECHANTILLON },
      regles: { prenom: "Théo", prenom_chante: "Té-o", genre: "il", entourage_noms: ["Jo"], appellations_client: { papi: ["papi"] }, a_eviter_termes: ["les araignées", "noir", "dinosaures"], age: "6 ans", occasion: "Anniversaire", message_fin: "Joyeux anniversaire", pack: "premium", exempts_forts: ["theo"] },
    });
    controler({
      paroles: ECHANTILLON_EN, titre: "Emma, Queen of the Stars", prenomChante: "Emma", demande: "make it shorter please", precedente: { paroles: ECHANTILLON_EN },
      motsConnus: new Set(["emma", "biscuit", "leo"]), langue: "en", langueClient: i === 2 ? "fr" : "en",
      regles: { prenom: "Emma", prenom_chante: "Emma", genre: "elle", entourage_noms: ["Leo", "Biscuit"], a_eviter_termes: ["spiders", "the dark"], age: "6", occasion: "Anniversaire", message_fin: "We love you to the moon and back", pack: "clip" },
    });
    controler({
      paroles: ECHANTILLON_ES, titre: "Lucía, estrella de Navidad", prenomChante: "Lucía", demande: "más corto, con Coco", precedente: { paroles: ECHANTILLON_ES },
      motsConnus: new Set(["lucia", "coco"]), langue: "es", langueClient: i === 2 ? "fr" : "es",
      regles: { prenom: "Lucía", prenom_chante: "Lucía", genre: "neutre", entourage_noms: ["Coco"], a_eviter_termes: ["arañas", "la oscuridad"], age: "5", occasion: "Noël", message_fin: "Te queremos mucho", pack: "chanson" },
    });
  }
  for (const [t, lg] of [["Here is your new chorus, click here to pay", "en"], ["Aquí tienes tu nuevo estribillo con Coco", "es"]]) { texteClientSur(t, 400, lg); ecartSur(t, lg); }
} catch { /* jamais bloquant */ }
