// Outils de texte : port fidèle des fonctions de pipeline/controle_paroles.py (§1 et §2 du script Python).
// Les listes viennent de listes.json, généré par outils/exporter_listes.py (une seule source : le script Python).
import L from "./listes.json" with { type: "json" };

export { L };

const TABLE = new Map();
for (const c of L.apostrophes) TABLE.set(c, "'");
for (const c of L.tirets) TABLE.set(c, "-");
for (const c of L.espaces) TABLE.set(c, " ");
for (const c of L.parentheses_exotiques[0]) TABLE.set(c, "(");
for (const c of L.parentheses_exotiques[1]) TABLE.set(c, ")");
for (const c of L.crochets_exotiques[0]) TABLE.set(c, "[");
for (const c of L.crochets_exotiques[1]) TABLE.set(c, "]");

// Parenthèses et crochets « exotiques » (le script Python les repère par leur nom Unicode : PARENTHESIS / BRACKET).
export const PARENTHESES_SPECIALES = new Set([...L.parentheses_exotiques.join(""), ..."﴾﴿︵︶⏜⏝"]);
export const CROCHETS_SPECIAUX = new Set([...L.crochets_exotiques.join(""), ..."「」『』｢｣﹁﹂﹃﹄﹇﹈⎡⎢⎣⎤⎥⎦⸢⸣⸤⸥⸦⸧"]);

export const WORD_RE = /[\p{L}\p{M}]+(?:-[\p{L}\p{M}]+)*/gu; // mots, composés à tiret gardés entiers (A-dam)
export const LETTRES_RE = /[\p{L}\p{M}]+/gu;
const INVISIBLES = /\p{Cf}/gu;

export function canon(s) {
  s = String(s ?? "").normalize("NFC").replace(INVISIBLES, "");
  let out = "";
  for (const c of s) out += TABLE.get(c) ?? c;
  return out;
}

// Petite mémoire pour les mots courts (le contrôle replie les mêmes mots des centaines de fois par requête).
const memoFold = new Map(), memoRacine = new Map();

export function fold(s) {
  s = String(s ?? "");
  if (s.length > 40) return calculerFold(s);
  let r = memoFold.get(s);
  if (r === undefined) {
    if (memoFold.size > 20000) memoFold.clear();
    r = calculerFold(s);
    memoFold.set(s, r);
  }
  return r;
}

function calculerFold(s) {
  s = canon(s).toLowerCase().replaceAll("œ", "oe").replaceAll("æ", "ae").replaceAll("ß", "ss");
  return s.normalize("NFKD").replace(/\p{M}/gu, "");
}

export function cle(s) {
  return fold(s).replace(/[^a-z0-9]/g, "");
}

export function pfold(s) {
  let x = cle(s).replaceAll("ph", "f").replaceAll("h", "").replaceAll("y", "i");
  x = x.replaceAll("qu", "k").replaceAll("ck", "k");
  x = x.replace(/c(?=[aou])/g, "k");
  return x.replace(/(.)\1+/g, "$1");
}

export function mots(s) {
  return canon(s).match(WORD_RE) || [];
}

export function motsAvecPosition(s) {
  return [...String(s).matchAll(WORD_RE)];
}

export function dehyph(s) {
  return canon(s).replaceAll("-", "").replaceAll(" ", "");
}

export function lignePliee(s) {
  return " " + fold(s).replaceAll("-", " ").replace(/[^a-z0-9']+/g, " ").trim() + " ";
}

export function estMajuscule(c) {
  return !!c && /\p{Lu}/u.test(c);
}

export function estMinuscule(c) {
  return !!c && /\p{Ll}/u.test(c);
}

// str.isupper() de Python : au moins une lettre à casse, et aucune minuscule.
export function toutMajuscules(w) {
  return /\p{Lu}|\p{Lt}/u.test(w) && !/\p{Ll}/u.test(w);
}

export function levenshtein(a, b) {
  if (a === b) return 0;
  let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    for (let j = 1; j <= b.length; j++) {
      cur.push(Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] !== b[j - 1] ? 1 : 0)));
    }
    prev = cur;
  }
  return prev[b.length];
}

export function racine(m) {
  let r = memoRacine.get(m);
  if (r === undefined) {
    if (memoRacine.size > 20000) memoRacine.clear();
    r = calculerRacine(m);
    memoRacine.set(m, r);
  }
  return r;
}

function calculerRacine(m) {
  m = fold(m).replaceAll("-", "").replaceAll("'", "");
  for (const suf of L.suffixes) {
    if (m.endsWith(suf) && m.length - suf.length >= 3) return m.slice(0, -suf.length);
  }
  return m;
}

export const STOP = new Set(L.stop);

export function motsContenu(texte, minLen = 3, stop = STOP) {
  return mots(texte).filter((m) => cle(m).length >= minLen && !stop.has(fold(m)));
}

// --------------------------------------------------------------------------------------------- nombres en lettres
const UNITES = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze",
  "treize", "quatorze", "quinze", "seize"];
const DIZAINES = { 2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante" };

function moinsDe100(n) {
  if (n < 17) return UNITES[n];
  if (n < 20) return "dix-" + UNITES[n - 10];
  const d = Math.floor(n / 10), u = n % 10;
  if (d === 7) return n === 71 ? "soixante et onze" : "soixante-" + moinsDe100(n - 60);
  if (d === 8) return u === 0 ? "quatre-vingts" : "quatre-vingt-" + UNITES[u];
  if (d === 9) return "quatre-vingt-" + moinsDe100(n - 80);
  if (u === 0) return DIZAINES[d];
  if (u === 1) return DIZAINES[d] + " et un";
  return DIZAINES[d] + "-" + UNITES[u];
}

function moinsDe1000(n) {
  const c = Math.floor(n / 100), r = n % 100;
  if (c === 0) return moinsDe100(r);
  const tete = c === 1 ? "cent" : UNITES[c] + " cent";
  if (r === 0) return tete + (c > 1 ? "s" : "");
  return tete + " " + moinsDe100(r);
}

export function enLettres(n) {
  if (n < 1000) return moinsDe1000(n);
  if (n < 1_000_000) {
    const m = Math.floor(n / 1000), r = n % 1000;
    const tete = m === 1 ? "mille" : moinsDe1000(m).replace(/(cent|vingt)s$/, "$1") + " mille";
    return tete + (r ? " " + moinsDe1000(r) : "");
  }
  return null;
}

export function ordinal(n, feminin = false) {
  if (n === 1) return feminin ? "première" : "premier";
  let w = enLettres(n);
  if (!w) return null;
  if (w.endsWith("cinq")) return w + "uième";
  if (w.endsWith("neuf")) return w.slice(0, -1) + "vième";
  if (w.endsWith("e")) w = w.slice(0, -1);
  else if (w.endsWith("cents") || w.endsWith("vingts")) w = w.slice(0, -1);
  return w + "ième";
}

const ROMAIN_RE = /^(M{0,3})(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})(er|re|ère|e|ème|nd|nde)?$/;
const VAL_ROMAINS = { M: 1000, D: 500, C: 100, L: 50, X: 10, V: 5, I: 1 };

export function romain(w) {
  const m = ROMAIN_RE.exec(w);
  if (!m || w.includes("-")) return null;
  const suf = m[5] || "";
  const r = w.slice(0, w.length - suf.length);
  if (!r || !toutMajuscules(r)) return null;
  if (r.length === 1 && (!suf || !"IVX".includes(r))) return null;
  const lettres = new Set(r);
  if (lettres.has("D") || lettres.has("M")) return null;
  if (!suf && [...lettres].some((c) => !"IVX".includes(c))) return null;
  let total = 0, prev = 0;
  for (const c of [...r].reverse()) {
    const v = VAL_ROMAINS[c];
    total += v < prev ? -v : v;
    prev = Math.max(prev, v);
  }
  return total || null;
}

export const NOMBRE_RE = /\p{Nd}+(?:[.,:hH]\p{Nd}+)*(?:\s?(?:ère|ere|er|re|ème|eme|nde|nd|e)(?![\p{L}\p{N}_]))?/gu;

export function suggestionNombre(txt) {
  const t = txt.trim();
  let m = /^(\d+)\s?(ère|ere|er|re|ème|eme|nde|nd|e)$/.exec(t);
  if (m) return ordinal(parseInt(m[1], 10), ["ère", "ere", "re", "nde"].includes(m[2]));
  m = /^(\d{1,2})[hH:](\d{2})?$/.exec(t);
  if (m) {
    const h = parseInt(m[1], 10);
    let s = `${enLettres(h)} heure` + (h > 1 ? "s" : "");
    if (m[2] && parseInt(m[2], 10)) s += " " + enLettres(parseInt(m[2], 10));
    return s;
  }
  if (/^\d+$/.test(t)) return enLettres(parseInt(t, 10));
  return null;
}

// --------------------------------------------------------------------------------------------- syllabes
const VOY = new Set("aeiouyàâäéèêëîïôöùûüÿœæ");

export function syllabesMot(m) {
  const lettres = [...canon(m).toLowerCase()].filter((c) => /\p{L}/u.test(c));
  let n = 0, prevV = false;
  for (let i = 0; i < lettres.length; i++) {
    const c = lettres[i];
    const v = VOY.has(c);
    const p1 = i > 0 ? lettres[i - 1] : "";
    const p2 = i > 1 ? lettres[i - 2] : "";
    const nx = i + 1 < lettres.length ? lettres[i + 1] : "";
    const hiatus = !!p1 && (
      "ëïüÿé".includes(c) || "éèê".includes(p1)
      || (p1 === "i" && "ao".includes(c) && (i === 1 || !VOY.has(p2)))
      || (p1 === "o" && c === "a")
      || (p1 === "o" && c === "e" && nx !== "u")
      || (p1 === "a" && c === "e")
      || (p1 === "e" && c === "a" && !["u", "n", "m"].includes(nx))
      || (p1 === "e" && c === "o" && p2 !== "g")
      || (p1 === "u" && p2 === "o" && "iaeé".includes(c)));
    if (v && (!prevV || hiatus)) n += 1;
    prevV = v;
  }
  const w = lettres.join("");
  if (n > 1 && /[^aeiouyàâäéèêëîïôöùûü](e|es)$/.test(w)) n -= 1;
  return lettres.length ? n : 0;
}

export function syllabesLigne(t) {
  return (canon(t).match(LETTRES_RE) || []).reduce((s, m) => s + syllabesMot(m), 0);
}

// --------------------------------------------------------------------------------------------- familles, appellations
export const FAMILLE_DE = new Map();
for (const [fam, lst] of Object.entries(L.familles)) for (const x of lst) FAMILLE_DE.set(x, fam);

const GROUPE_APPEL = new Map();
for (const [g, lst] of Object.entries(L.appellations)) for (const x of lst) GROUPE_APPEL.set(canon(x).toLowerCase(), g);

export function groupeAppel(mot) {
  const k = canon(mot).toLowerCase();
  return GROUPE_APPEL.get(k) || (k.endsWith("s") ? GROUPE_APPEL.get(k.slice(0, -1)) : undefined) || null;
}

export function correspond(tokensPlies, textePlie, motsCles) {
  for (let kw of motsCles) {
    kw = fold(kw);
    if (kw.includes(" ")) {
      if (textePlie.includes(" " + kw + " ")) return kw;
      continue;
    }
    for (const t of tokensPlies) {
      if (kw.length <= 4) {
        if (t === kw || t === kw + "s" || t === kw + "x") return kw;
      } else if (t.startsWith(kw)) return kw;
    }
  }
  return null;
}

export function extrait(t, n = 60) {
  t = canon(t).trim();
  return [...t].length <= n ? t : [...t].slice(0, n - 1).join("") + "…";
}
