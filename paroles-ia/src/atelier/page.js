// Page « Atelier » (iPhone d’abord), servie telle quelle par le Worker : HTML, CSS, JS et manifeste.
// boutique/ROUTINE-CLOUD.md §3.3 (écrans) et §3.8 (en-têtes). La page ne contient AUCUNE donnée : elle les lit
// ensuite par /atelier/api/commandes (cookie obligatoire). Aucun script en ligne (CSP « default-src 'self' »),
// aucune police ni image externe, aucun pixel, noindex.
//
// Le script de la page est écrit ici sous forme de fonctions JavaScript normales, puis servi par .toString() :
// les fonctions « pures » (analyser, nomRessemble, enTeteMp3, quand…) sont aussi testées directement dans Node
// (tests/atelier.test.js). Règle : ces fonctions ne doivent utiliser AUCUN nom défini ailleurs dans ce fichier,
// sauf les autres fonctions de la liste FONCTIONS_PAGE.

export const CSP = "default-src 'self'; connect-src 'self' https://shopify-staged-uploads.storage.googleapis.com https://*.storage.googleapis.com https://shopify.s3.amazonaws.com; img-src 'self' data:; media-src 'self' blob:; frame-ancestors 'none'";

export const ENTETES_PAGE = {
  "content-security-policy": CSP,
  "x-robots-tag": "noindex",
  "cache-control": "no-store",
  "referrer-policy": "no-referrer",
  "x-content-type-options": "nosniff",
  "x-frame-options": "DENY",
};

// ------------------------------------------------------------------------------------------------ HTML
export const PAGE_HTML = `<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<meta name="format-detection" content="telephone=no">
<meta name="theme-color" content="#45185A">
<meta name="apple-mobile-web-app-title" content="Atelier">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<title>Atelier Tadasong</title>
<link rel="manifest" href="/atelier/manifest.webmanifest">
<link rel="stylesheet" href="/atelier/app.css">
<script src="/atelier/app.js" defer></script>
</head>
<body>
<header class="barre">
  <a class="marque" href="#/"><span class="marque-nom">Tadasong</span><span class="marque-atelier">Atelier</span></a>
  <div class="barre-actions">
    <button type="button" class="icone" id="btn-actualiser" aria-label="Actualiser">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/></svg>
    </button>
    <a class="icone" id="btn-reglages" href="#/reglages" aria-label="Réglages">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>
    </a>
  </div>
</header>
<main id="vue" tabindex="-1"><p class="chargement">Chargement…</p></main>
<div id="toast" class="toast" role="status" aria-live="polite" hidden></div>
<noscript><p class="carte">L’Atelier a besoin de JavaScript.</p></noscript>
</body>
</html>
`;

// ------------------------------------------------------------------------------------------------ CSS
export const PAGE_CSS = `/* Atelier Tadasong — palette « Lever de rideau » (mockups/rideau/style.css), polices du système (CSP) */
:root {
  --prune: #45185A; --prune-hover: #56216E; --framboise: #B53A6E; --velours: #8E2A58;
  --or: #EDB445; --or-clair: #F7D98B; --creme: #FBF5EC; --lin: #FFFCF7; --encre: #241330; --fumee: #655470;
  --lilas: #D8CCF0; --brume: #EFEAFB; --rose: #F3D9E2; --vert: #2A6F4D; --vert-clair: #DDF1E5; --rouge: #A3263F;
  --ligne: rgba(69, 24, 90, .14);
  --ombre: 0 1px 2px rgba(36, 19, 48, .05), 0 14px 30px -20px rgba(36, 19, 48, .35);
  --display: 'Bodoni 72', 'Bodoni Moda', Didot, 'Iowan Old Style', Georgia, serif;
  --texte: -apple-system, BlinkMacSystemFont, 'Figtree', 'Segoe UI', Roboto, sans-serif;
  --mono: ui-monospace, 'SF Mono', Menlo, monospace;
  color-scheme: light;
}
*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0; min-height: 100vh; background: var(--creme); color: var(--encre);
  font: 400 17px/1.5 var(--texte); -webkit-font-smoothing: antialiased;
  padding-bottom: calc(32px + env(safe-area-inset-bottom, 0px));
}
a { color: var(--prune); }
button, input, select, textarea { font: inherit; color: inherit; }
:focus-visible { outline: 3px solid var(--or); outline-offset: 2px; border-radius: 10px; }
[hidden] { display: none !important; }
.lecteur-seul { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }

.barre {
  position: sticky; top: 0; z-index: 10; display: flex; align-items: center; justify-content: space-between;
  padding: calc(10px + env(safe-area-inset-top, 0px)) max(16px, env(safe-area-inset-right, 0px)) 10px max(16px, env(safe-area-inset-left, 0px));
  background: var(--prune); color: var(--creme); box-shadow: 0 6px 18px -12px rgba(36, 19, 48, .6);
}
.marque { display: flex; align-items: center; gap: 8px; min-height: 44px; padding-right: 8px; color: inherit; text-decoration: none; }
.marque-nom { font: italic 500 24px/1 var(--display); letter-spacing: .01em; }
.marque-atelier { font-size: 12px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--or); }
.barre-actions { display: flex; gap: 6px; }
.icone {
  display: inline-grid; place-items: center; width: 44px; height: 44px; border-radius: 12px; border: 0;
  background: rgba(251, 245, 236, .1); color: var(--creme); cursor: pointer;
}
.icone svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.icone.tourne svg { animation: tourne 1s linear infinite; }
@keyframes tourne { to { transform: rotate(360deg); } }

main { max-width: 640px; margin: 0 auto; padding: 16px max(16px, env(safe-area-inset-left, 0px)) 0 max(16px, env(safe-area-inset-right, 0px)); outline: none; }
h1 { font: 500 30px/1.15 var(--display); margin: 8px 0 6px; color: var(--prune); }
h2 { font: 700 13px/1.2 var(--texte); letter-spacing: .12em; text-transform: uppercase; color: var(--fumee); margin: 28px 0 10px; display: flex; align-items: center; gap: 8px; }
h3 { font: 700 18px/1.3 var(--texte); margin: 0 0 4px; }
p { margin: 6px 0; }
.chargement { color: var(--fumee); text-align: center; padding: 40px 0; }
.compteur { display: inline-grid; place-items: center; min-width: 24px; height: 24px; padding: 0 7px; border-radius: 99px; background: var(--framboise); color: #fff; font-size: 13px; letter-spacing: 0; }
.compteur.zero { background: var(--lilas); color: var(--prune); }

.carte { background: var(--lin); border: 1px solid var(--ligne); border-radius: 18px; padding: 16px; margin: 0 0 12px; box-shadow: var(--ombre); }
.carte.rideau { background: linear-gradient(135deg, var(--prune), var(--velours)); color: var(--creme); border: 0; }
.carte.rideau a { color: var(--or-clair); }
.carte.alerte { border-color: var(--framboise); background: #FFF7FA; }
.carte.calme { box-shadow: none; }
.carte-lien { display: block; color: inherit; text-decoration: none; }
.ligne-titre { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
.ligne-titre > * { min-width: 0; }
.ligne-titre > .pastille { flex: 0 0 auto; max-width: 45%; }
/* un long mot sans espace (texte venu de la routine ou d’un client) ne doit jamais élargir la page */
h1, h3, .carte p, .carte li, .toast { overflow-wrap: anywhere; }
.sous { color: var(--fumee); font-size: 15px; }
.carte.rideau .sous { color: rgba(251, 245, 236, .82); }
.texte-long { white-space: pre-wrap; overflow-wrap: anywhere; }

.pastille { display: inline-block; max-width: 100%; padding: 3px 10px; border-radius: 99px; font-size: 13px; font-weight: 700; background: var(--brume); color: var(--prune); overflow-wrap: anywhere; }
.pastille.or { background: var(--or-clair); color: var(--encre); }
.pastille.rose { background: var(--rose); color: var(--velours); }
.pastille.vert { background: var(--vert-clair); color: var(--vert); }
.pastille.rouge { background: #FBE1E6; color: var(--rouge); }

.boutons { display: grid; gap: 10px; margin-top: 14px; }
.boutons.deux { grid-template-columns: 1fr 1fr; }
.bouton {
  display: flex; align-items: center; justify-content: center; gap: 8px; width: 100%; min-height: 54px; padding: 12px 18px;
  border-radius: 14px; border: 2px solid var(--prune); background: var(--prune); color: var(--creme);
  font-weight: 700; font-size: 17px; text-align: center; text-decoration: none; cursor: pointer;
  -webkit-tap-highlight-color: transparent; touch-action: manipulation;
}
.bouton:active { transform: scale(.985); }
.bouton[disabled] { opacity: .45; cursor: not-allowed; }
.bouton.secondaire { background: transparent; color: var(--prune); }
.bouton.or { background: var(--or); border-color: var(--or); color: var(--encre); }
.bouton.danger { background: transparent; border-color: var(--rouge); color: var(--rouge); }
.bouton.confirmer { background: var(--framboise); border-color: var(--framboise); color: #fff; }
.bouton.petit { min-height: 44px; font-size: 15px; padding: 8px 14px; }
.carte.rideau .bouton.secondaire { color: var(--creme); border-color: rgba(251, 245, 236, .5); }
.retour { display: inline-flex; align-items: center; gap: 6px; min-height: 44px; color: var(--prune); font-weight: 700; text-decoration: none; }

.cadre { border: 1px solid var(--ligne); border-radius: 14px; background: #fff; margin: 12px 0; overflow: hidden; }
.cadre-tete { display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 8px 8px 8px 14px; background: var(--brume); }
.cadre-tete strong { font-size: 14px; letter-spacing: .08em; text-transform: uppercase; color: var(--prune); }
.cadre-corps { padding: 12px 14px; white-space: pre-wrap; overflow-wrap: anywhere; font-size: 16px; max-height: 50vh; overflow: auto; -webkit-overflow-scrolling: touch; }
.copie-ok { background: var(--vert) !important; border-color: var(--vert) !important; color: #fff !important; }

.rappel { background: var(--or-clair); border-radius: 14px; padding: 12px 14px; font-weight: 600; }
.aide { font-size: 15px; color: var(--fumee); }
.erreur { color: var(--rouge); font-weight: 600; }

label.champ { display: block; font-weight: 700; margin: 14px 0 6px; }
input[type=text], input[type=password], select, textarea {
  width: 100%; font-size: 17px; padding: 14px; border-radius: 14px; border: 1.5px solid var(--ligne); background: #fff;
}
textarea { min-height: 180px; resize: vertical; line-height: 1.45; }
.choix { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.choix label { display: flex; align-items: center; justify-content: center; min-height: 50px; padding: 8px; border-radius: 14px; border: 2px solid var(--ligne); font-weight: 700; text-align: center; background: #fff; }
.choix input { position: absolute; opacity: 0; pointer-events: none; }
.choix input:checked + span { color: var(--prune); }
.choix label:has(input:checked) { border-color: var(--prune); background: var(--brume); }
.case { display: flex; gap: 12px; align-items: flex-start; padding: 14px; margin: 12px 0; border-radius: 14px; background: #fff; border: 1.5px solid var(--ligne); font-weight: 600; }
.case input { width: 26px; height: 26px; flex: none; margin: 0; accent-color: var(--prune); }
.fichier { position: relative; overflow: hidden; }
.fichier input { position: absolute; inset: 0; opacity: 0; font-size: 200px; cursor: pointer; }
.controles { list-style: none; padding: 0; margin: 12px 0; }
.controles li { padding: 6px 0; display: flex; gap: 10px; }
.controles .ok::before { content: "✓"; color: var(--vert); font-weight: 800; }
.controles .ko::before { content: "✗"; color: var(--rouge); font-weight: 800; }
.controles .attente::before { content: "…"; color: var(--fumee); font-weight: 800; }
audio { width: 100%; margin: 8px 0; }
.barre-progres { height: 12px; border-radius: 99px; background: var(--brume); overflow: hidden; margin: 14px 0 4px; }
.barre-progres span { display: block; height: 100%; width: 0; background: linear-gradient(90deg, var(--framboise), var(--or)); transition: width .2s; }
.liste-notes { list-style: none; margin: 0; padding: 0; }
.liste-notes li { border-top: 1px solid var(--ligne); padding: 12px 0; }
.liste-notes li:first-child { border-top: 0; }
.infos { margin: 6px 0 0; padding-left: 18px; color: var(--fumee); font-size: 15px; }
.vide { color: var(--fumee); padding: 6px 2px 2px; }
.pied { text-align: center; color: var(--fumee); font-size: 14px; margin: 28px 0 0; }

.toast {
  position: fixed; left: 50%; bottom: calc(18px + env(safe-area-inset-bottom, 0px)); transform: translateX(-50%);
  width: min(560px, calc(100% - 32px)); padding: 14px 18px; border-radius: 14px; z-index: 30;
  background: var(--encre); color: var(--creme); font-weight: 600; box-shadow: 0 18px 40px -18px rgba(0, 0, 0, .6);
}
.toast.erreur { background: var(--rouge); color: #fff; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
`;

// ------------------------------------------------------------------------------------------------ manifeste
export const MANIFESTE = JSON.stringify({
  name: "Atelier Tadasong",
  short_name: "Atelier",
  lang: "fr",
  start_url: "/atelier",
  scope: "/atelier",
  display: "standalone",
  background_color: "#FBF5EC",
  theme_color: "#45185A",
});

// ================================================================================================ script de la page
// Fonctions pures (testées dans Node) ------------------------------------------------------------

function libelleEtape(e) {
  return ({ "a-ecrire": "Paroles à écrire", "paroles-envoyees": "Paroles envoyées", "en-production": "En production", livre: "Livrée" })[e] || "Nouvelle commande";
}

function libelleAFaire(a) {
  return ({
    ecrire: "Paroles à écrire", attente_client: "Réponse du client attendue", confirmer_aucune_reponse: "Le client a-t-il répondu ?",
    suno: "À créer dans Suno", production: "Claude produit", accord: "Attend votre accord", doute: "Question pour vous",
    verifier_page: "Page cadeau à regarder", mac: "Attend le Mac", livre: "Livrée", rien: "Rien à faire",
  })[a] || "";
}

function libellePack(p) {
  return ({ chanson: "Chanson", clip: "Clip illustré", premium: "Premium 3D" })[p] || (p ? String(p) : "");
}

/** Langue des paroles notée par la routine (vitrine tadasong.routine, chansons non françaises seulement). */
function libelleLangue(l) {
  return ({ en: "Paroles en anglais", es: "Paroles en espagnol" })[l] || "";
}

/** « aujourd’hui 9 h 07 », « hier 19 h 05 », « demain 7 h 15 », « sam. 12/10 à 9 h 05 » (heure de Paris). */
function quand(iso, maintenant) {
  const t = Date.parse(iso || "");
  if (!Number.isFinite(t)) return "";
  const parts = (ms, o) => Object.fromEntries(new Intl.DateTimeFormat("fr-FR", Object.assign({ timeZone: "Europe/Paris" }, o)).formatToParts(new Date(ms)).map((x) => [x.type, x.value]));
  const jour = (ms) => { const p = parts(ms, { year: "numeric", month: "2-digit", day: "2-digit" }); return p.year + "-" + p.month + "-" + p.day; };
  const hm = parts(t, { hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
  const heure = Number(hm.hour) + " h " + hm.minute;
  const j = jour(t);
  if (j === jour(maintenant)) return "aujourd’hui " + heure;
  if (j === jour(maintenant - 86400000)) return "hier " + heure;
  if (j === jour(maintenant + 86400000)) return "demain " + heure;
  const d = parts(t, { weekday: "short", day: "2-digit", month: "2-digit" });
  return d.weekday + " " + d.day + "/" + d.month + " à " + heure;
}

function simplifier(t) {
  return String(t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}

/** Le nom du fichier ressemble-t-il au titre attendu (ou contient-il le prénom) ? Le nom n’est jamais envoyé. */
function nomRessemble(nomFichier, titre, prenom) {
  const nom = simplifier(String(nomFichier || "").replace(/\.mp3$/i, "")).replace(/ /g, "");
  if (!nom) return false;
  const p = simplifier(prenom).replace(/ /g, "");
  if (p.length >= 2 && nom.includes(p)) return true;
  const vides = ["les", "des", "une", "pour", "avec", "dans", "the", "and", "son", "ses", "aux", "qui", "que", "est", "mon", "ton", "sur", "par", "plus", "tout"];
  const mots = simplifier(titre).split(" ").filter((m) => m.length >= 3 && !vides.includes(m));
  if (!mots.length) return true;
  return mots.filter((m) => nom.includes(m)).length / mots.length >= 0.5;
}

/** Premiers octets d’un MP3 : « ID3 » (étiquettes) ou synchronisation de trame MPEG (11 bits à 1). */
function enTeteMp3(o) {
  if (!o || o.length < 3) return false;
  if (o[0] === 0x49 && o[1] === 0x44 && o[2] === 0x33) return true;
  return o[0] === 0xff && (o[1] & 0xe0) === 0xe0;
}

function aucuneReponseConfirmee(atelier, chanson, routine) {
  const le = Date.parse((atelier && atelier.aucune_reponse && atelier.aucune_reponse.le) || "");
  if (!Number.isFinite(le)) return false;
  const ref = Date.parse((chanson && chanson.fin_fenetre) || "") || Date.parse((routine && routine.maj_le) || "") || 0;
  return le >= ref;
}

/**
 * Réponse de /atelier/api/commandes (réponses Shopify brutes) → ce que la page affiche :
 * { passage, erreurs, commandes, aFaire, enCours, livrees }.
 */
function analyser(rep, maintenant) {
  const suite = rep && rep.actives_suite ? rep.actives_suite : null;
  const blocs = [rep && rep.actives, suite, rep && rep.recentes].filter((b, i) => i !== 1 || b);
  const erreurs = [], avertissements = [];
  const vus = {};
  const commandes = [];
  const pageSuivante = (b) => !!(b && b.data && b.data.orders && b.data.orders.pageInfo && b.data.orders.pageInfo.hasNextPage);
  if (pageSuivante(suite || (rep && rep.actives))) avertissements.push("Plus de " + (suite ? 100 : 50) + " commandes en cours : les plus récentes ne sont pas affichées ici (elles restent dans Shopify et Claude les traite).");
  if (pageSuivante(rep && rep.recentes)) avertissements.push("Plus de 50 commandes livrées en 10 jours : les plus anciennes ne sont pas affichées.");
  for (const b of blocs) {
    if (!b || !b.data) { erreurs.push((b && b.errors && b.errors[0] && b.errors[0].message) || "réponse de Shopify incomplète"); continue; }
    if (b.errors && b.errors.length) erreurs.push(b.errors[0].message || "erreur Shopify");
    const nodes = (b.data.orders && Array.isArray(b.data.orders.nodes)) ? b.data.orders.nodes : [];
    for (const o of nodes) {
      if (!o || typeof o.id !== "string" || vus[o.id]) continue;
      vus[o.id] = true;
      const rv = o.routine && o.routine.jsonValue;
      const av = o.atelier && o.atelier.jsonValue;
      const routine = rv && typeof rv === "object" && rv.v === 1 ? rv : null;
      const atelier = av && typeof av === "object" && av.v === 1 ? av : { v: 1, notes: [], accords: [], mp3: {}, aucune_reponse: null };
      const tags = Array.isArray(o.tags) ? o.tags : [];
      const etape = ["livre", "en-production", "paroles-envoyees", "a-ecrire"].find((t) => tags.includes(t)) || (routine && routine.etape) || "";
      const chansons = routine && Array.isArray(routine.chansons) ? routine.chansons.filter((c) => c && typeof c.id === "string") : [];
      const demandes = routine && Array.isArray(routine.demandes) ? routine.demandes.filter((d) => d && typeof d.id === "string") : [];
      const accords = Array.isArray(atelier.accords) ? atelier.accords.filter(Boolean) : [];
      const notes = Array.isArray(atelier.notes) ? atelier.notes.filter((n) => n && Number.isInteger(n.n)) : [];
      const lues = Number(routine && routine.notes_lues_jusqua) || 0;
      commandes.push({
        id: o.id.split("/").pop(), gid: o.id, nom: String(o.name || ""), cree: o.createdAt, etape, tags, routine, atelier,
        formatInconnu: !!(rv && !routine) || !!(av && !(av.v === 1)), chansons, demandes, accords, notes, lues,
        nonLues: notes.filter((n) => n.n > lues).length,
        express: tags.includes("express") || chansons.some((c) => c.express),
        prenoms: chansons.map((c) => c.prenom).filter(Boolean).join(", "),
        packs: chansons.map((c) => libellePack(c.pack)).filter((x, i, t) => x && t.indexOf(x) === i).join(", "),
        mp3: atelier.mp3 && typeof atelier.mp3 === "object" ? atelier.mp3 : {},
      });
    }
  }
  const aFaire = [], enCours = [], livrees = [];
  for (const c of commandes) {
    const repondues = {};
    for (const a of c.accords) repondues[a.demande] = a.reponse;
    for (const ch of c.chansons) {
      if (ch.a_faire !== "suno") continue;
      const versions = ch.suno && Number(ch.suno.versions) >= 2 ? [1, 2] : [1];
      for (const v of versions) {
        if (!c.mp3[v === 2 ? ch.id + "~2" : ch.id]) aFaire.push({ type: "suno", commande: c, chanson: ch, version: v, ordre: 0 });
      }
    }
    for (const d of c.demandes) if (!(d.id in repondues)) aFaire.push({ type: "demande", commande: c, demande: d, ordre: d.type === "credits_premium" || d.type === "doute" ? 1 : 2 });
    const aConfirmer = c.chansons.filter((ch) => ch.a_faire === "confirmer_aucune_reponse" && !aucuneReponseConfirmee(c.atelier, ch, c.routine));
    if (aConfirmer.length) aFaire.push({ type: "aucune_reponse", commande: c, chanson: aConfirmer[0], ordre: 3 });
    (c.etape === "livre" ? livrees : enCours).push(c);
  }
  const echeance = (x) => Date.parse((x.chanson && x.chanson.livraison_max) || "") || Date.parse(x.commande.cree || "") || 0;
  aFaire.sort((a, b) => (b.commande.express - a.commande.express) || (a.ordre - b.ordre) || (echeance(a) - echeance(b)));
  enCours.sort((a, b) => (b.express - a.express) || (Date.parse(a.cree || "") - Date.parse(b.cree || "")));
  const pv = rep && rep.actives && rep.actives.data && rep.actives.data.shop && rep.actives.data.shop.passage;
  const passage = pv && pv.jsonValue && typeof pv.jsonValue === "object" ? Object.assign({ maj: pv.updatedAt }, pv.jsonValue) : null;
  return { passage, erreurs, avertissements, commandes, aFaire, enCours, livrees, maintenant };
}

// Interface (navigateur seulement) ----------------------------------------------------------------
function atelierClient() {
  "use strict";
  const vue = document.getElementById("vue");
  const toastEl = document.getElementById("toast");
  const btnActualiser = document.getElementById("btn-actualiser");
  let etat = null, boutique = "", chargeLe = 0, vueCourante = "", connectee = true, minuteurToast = 0, routeAffichee = "";

  // ---------- outils
  function h(tag, attrs) {
    const el = document.createElement(tag);
    if (attrs) {
      for (const k of Object.keys(attrs)) {
        const v = attrs[k];
        if (v === null || v === undefined || v === false) continue;
        if (k === "class") el.className = v;
        else if (k === "texte") el.textContent = v;
        else if (k.slice(0, 2) === "on") el.addEventListener(k.slice(2), v);
        else el.setAttribute(k, v === true ? "" : String(v));
      }
    }
    for (let i = 2; i < arguments.length; i++) ajouter(el, arguments[i]);
    return el;
  }
  function ajouter(el, x) {
    if (x === null || x === undefined || x === false) return;
    if (Array.isArray(x)) { x.forEach((y) => ajouter(el, y)); return; }
    el.append(x instanceof Node ? x : document.createTextNode(String(x)));
  }
  // Remplace l’écran : null / false ignorés, listes aplaties (vue.replaceChildren écrirait « null » en toutes lettres)
  function remplacer() {
    vue.replaceChildren();
    for (let i = 0; i < arguments.length; i++) ajouter(vue, arguments[i]);
  }
  const lienSur = (u, debuts) => (typeof u === "string" && debuts.some((d) => u.indexOf(d) === 0) ? u : null);
  const pause = (ms) => new Promise((r) => setTimeout(r, ms));
  const stock = {
    lire(k, defaut) { try { const v = localStorage.getItem("atelier:" + k); return v === null ? defaut : JSON.parse(v); } catch (e) { return defaut; } },
    ecrire(k, v) { try { if (v === null) localStorage.removeItem("atelier:" + k); else localStorage.setItem("atelier:" + k, JSON.stringify(v)); } catch (e) { /* navigation privée */ } },
    /** Tout ce que l’Atelier a gardé sur cet appareil (brouillons de notes, tickets de dépôt). */
    vider() {
      try {
        const cles = [];
        for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.indexOf("atelier:") === 0) cles.push(k); }
        cles.forEach((k) => localStorage.removeItem(k));
      } catch (e) { /* navigation privée */ }
    },
  };

  function toast(message, erreur) {
    clearTimeout(minuteurToast);
    toastEl.textContent = message;
    toastEl.className = "toast" + (erreur ? " erreur" : "");
    toastEl.hidden = false;
    minuteurToast = setTimeout(() => { toastEl.hidden = true; }, erreur ? 7000 : 4000);
  }

  function retour(lien, texte) { return h("a", { class: "retour", href: lien || "#/" }, "← " + (texte || "Retour")); }

  /** Bouton à double appui : 1er appui → « Confirmer : … » pendant 5 s, 2e appui → action. */
  function boutonConfirme(libelle, confirmation, classe, action) {
    let arme = false, minuteur = 0;
    const b = h("button", { type: "button", class: "bouton " + (classe || "") }, libelle);
    b.addEventListener("click", async () => {
      if (!arme) {
        arme = true;
        b.textContent = confirmation;
        b.classList.add("confirmer");
        minuteur = setTimeout(() => { arme = false; b.textContent = libelle; b.classList.remove("confirmer"); }, 5000);
        return;
      }
      clearTimeout(minuteur);
      arme = false;
      b.disabled = true;
      try { await action(b); } finally { b.disabled = false; b.textContent = libelle; b.classList.remove("confirmer"); }
    });
    return b;
  }

  async function api(methode, chemin, corps) {
    const entetes = { "X-Atelier": "1" };
    if (corps !== undefined) entetes["Content-Type"] = "application/json";
    let r;
    try {
      r = await fetch("/atelier/api/" + chemin, { method: methode, credentials: "same-origin", cache: "no-store", headers: entetes, body: corps === undefined ? undefined : JSON.stringify(corps) });
    } catch (e) {
      return { ok: false, code: "reseau", message: "Pas de connexion. Vérifiez le réseau, puis réessayez." };
    }
    if (r.status === 204) return { ok: true, statut: 204 };
    let j = null;
    try { j = await r.json(); } catch (e) { /* illisible */ }
    if (!j || typeof j !== "object") j = { ok: false, code: "illisible", message: "Réponse illisible (" + r.status + "). Réessayez." };
    j.statut = r.status;
    if (r.status === 401 && j.code === "non_connecte") afficherConnexion();
    return j;
  }

  // ---------- connexion
  async function connecter(cle) {
    const r = await api("POST", "connexion", { cle });
    if (!r.ok) return r;
    connectee = true;
    return r;
  }

  function afficherConnexion(message) {
    connectee = false;
    vueCourante = "connexion";
    routeAffichee = ""; // après reconnexion, le 1er écran reprend le focus
    const champ = h("input", { type: "password", name: "password", id: "cle", autocomplete: "current-password", autocapitalize: "off", autocorrect: "off", spellcheck: "false", required: true, placeholder: "atl1_…" });
    const msg = h("p", { class: "erreur", role: "alert" }, message || "");
    const form = h("form", { class: "carte", autocomplete: "on" },
      h("h1", null, "Atelier"),
      h("p", null, "Ouvrez le lien secret de l’Atelier rangé dans l’appli Mots de passe, ou touchez le champ « Clé » : l’iPhone vous la propose."),
      h("label", { class: "champ", for: "identifiant" }, "Identifiant"),
      h("input", { type: "text", name: "username", id: "identifiant", value: "atelier", autocomplete: "username", readonly: true }),
      h("label", { class: "champ", for: "cle" }, "Clé"),
      champ,
      h("div", { class: "boutons" }, h("button", { type: "submit", class: "bouton" }, "Entrer")),
      msg);
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      let v = champ.value.trim();
      const m = /[#&]k=([A-Za-z0-9_-]+)/.exec(v);
      if (m) v = m[1];
      if (!v) return;
      msg.textContent = "Connexion…";
      const r = await connecter(v);
      if (!r.ok) { msg.textContent = r.message || "Clé refusée."; return; }
      champ.value = "";
      msg.textContent = "";
      await charger();
      location.hash = "#/";
      rendre();
    });
    remplacer(form);
  }

  // ---------- données
  async function charger() {
    btnActualiser.classList.add("tourne");
    const r = await api("GET", "commandes");
    btnActualiser.classList.remove("tourne");
    if (!connectee) return false;
    if (!r.ok) { toast(r.message || "Lecture impossible.", true); if (!etat) afficherErreur(r.message); return false; }
    boutique = typeof r.boutique === "string" ? r.boutique : "";
    etat = analyser(r, Date.now());
    chargeLe = Date.now();
    reprendreDepots();
    return true;
  }

  function afficherErreur(message) {
    remplacer(h("div", { class: "carte alerte" },
      h("h3", null, "Lecture impossible"),
      h("p", null, message || "Shopify ne répond pas."),
      h("div", { class: "boutons" }, h("button", { type: "button", class: "bouton", onclick: () => { charger().then((ok) => ok && rendre()); } }, "Réessayer"))));
  }

  const commandeParId = (id) => (etat ? etat.commandes.find((c) => c.id === id) : null);
  const titreCommande = (c) => [c.nom, c.prenoms, c.packs].filter(Boolean).join(" · ");
  const lienShopify = (c) => (boutique ? "https://admin.shopify.com/store/" + encodeURIComponent(boutique) + "/orders/" + encodeURIComponent(c.id) : null);

  // ---------- « Lancer la suite maintenant »
  function boutonLancer(classe) {
    const b = h("button", { type: "button", class: "bouton " + (classe || "or") }, "Lancer la suite maintenant");
    const dernier = stock.lire("passage", 0);
    if (Date.now() - dernier < 600000) { b.disabled = true; b.textContent = "Passage demandé ✓"; }
    b.addEventListener("click", async () => {
      b.disabled = true;
      b.textContent = "Demande en cours…";
      const r = await api("POST", "passage", {});
      if (r.ok) {
        stock.ecrire("passage", Date.now());
        b.textContent = "Passage demandé ✓";
        toast("Passage lancé : l’email récapitulatif arrivera à la fin.");
        const s = lienSur(r.session_url, ["https://claude.ai/"]);
        if (s) b.after(h("p", null, h("a", { href: s, target: "_blank", rel: "noopener noreferrer" }, "Suivre le passage (claude.ai)")));
      } else {
        toast(r.message || "Impossible de lancer le passage.", true);
        b.textContent = "Lancer la suite maintenant";
        b.disabled = r.code === "trop_tot";
      }
    });
    return b;
  }

  // ---------- accord / doute
  function carteDemande(c, d) {
    const reponse = c.accords.find((a) => a.demande === d.id);
    const types = { credits_premium: "Accord : crédits Premium", doute: "Question de Claude", verifier_page: "Page cadeau à regarder", resend_manuel: "À faire dans Resend", mac: "Attend le Mac" };
    const carte = h("div", { class: "carte" + (reponse ? " calme" : "") },
      h("div", { class: "ligne-titre" }, h("h3", null, types[d.type] || "Demande"), h("span", { class: "pastille rose" }, c.nom)),
      h("p", { class: "texte-long" }, String(d.texte || "")),
      Number.isFinite(d.cout_credits) ? h("p", { class: "sous" }, "Coût annoncé : ≈ " + d.cout_credits + " crédits Higgsfield") : null,
      d.le ? h("p", { class: "sous" }, "Demandé " + quand(d.le, Date.now())) : null);
    if (reponse) { carte.append(h("p", null, h("span", { class: "pastille vert" }, "Réponse envoyée : " + reponse.reponse + " ✓"))); return carte; }
    const choix = Array.isArray(d.choix) ? d.choix.filter((x) => x === "oui" || x === "non") : (d.type === "mac" ? [] : ["oui", "non"]);
    if (!choix.length) { carte.append(h("p", { class: "aide" }, "Rien à répondre ici : écrivez une note si besoin.")); return carte; }
    const envoyer = async (rep) => {
      const r = await api("POST", "accord", { commande: c.id, demande: d.id, reponse: rep, cout_credits: Number.isFinite(d.cout_credits) ? d.cout_credits : null });
      if (r.ok) { toast("Réponse envoyée ✓ Claude la lira au prochain passage."); await charger(); rendre(); }
      else toast(r.message || "Réponse refusée.", true);
    };
    const libOui = d.type === "credits_premium" ? "Oui, lancer" : d.type === "resend_manuel" ? "C’est fait" : d.type === "verifier_page" ? "Page vérifiée : OK" : "Oui";
    const libNon = d.type === "verifier_page" ? "Il y a un problème" : "Non";
    const boutons = h("div", { class: "boutons" + (choix.length === 2 ? " deux" : "") });
    if (choix.includes("oui")) {
      boutons.append(d.type === "credits_premium"
        ? boutonConfirme(libOui, "Confirmer : ≈ " + d.cout_credits + " crédits", "", () => envoyer("oui"))
        : h("button", { type: "button", class: "bouton", onclick: (e) => { e.currentTarget.disabled = true; envoyer("oui"); } }, libOui));
    }
    if (choix.includes("non")) boutons.append(h("button", { type: "button", class: "bouton secondaire", onclick: (e) => { e.currentTarget.disabled = true; envoyer("non"); } }, libNon));
    carte.append(boutons);
    if (d.type === "doute") carte.append(h("p", { class: "aide" }, "Besoin d’expliquer ? ", h("a", { href: "#/note/" + c.id }, "Écrire une note « consigne »")));
    return carte;
  }

  function boutonAucuneReponse(c, classe) {
    return boutonConfirme("Le client n’a pas répondu", "Confirmer : aucune réponse", classe || "secondaire", async () => {
      const r = await api("POST", "aucune-reponse", { commande: c.id });
      if (r.ok) { toast("C’est noté ✓ La création démarrera au prochain passage."); await charger(); rendre(); }
      else toast(r.message || "Refusé.", true);
    });
  }

  // ---------- écran d’accueil
  function vueAccueil() {
    vueCourante = "accueil";
    const m = Date.now();
    const p = etat.passage;
    const sessionUrl = p && lienSur(p.session, ["https://claude.ai/"]);
    const blocPassage = h("section", { class: "carte rideau" },
      h("p", { class: "sous" }, "Dernier passage de Claude"),
      h("h3", null, p && p.le ? quand(p.le, m) : p && p.maj ? quand(p.maj, m) : "pas encore noté"),
      p && p.resume ? h("p", null, String(p.resume)) : null,
      sessionUrl ? h("p", null, h("a", { href: sessionUrl, target: "_blank", rel: "noopener noreferrer" }, "Voir ce qu’a fait Claude")) : null,
      h("div", { class: "boutons" }, boutonLancer("or")));
    const elems = [h("h1", { class: "lecteur-seul" }, "Atelier Tadasong : accueil"), blocPassage];
    if (etat.erreurs.length) elems.push(h("div", { class: "carte alerte" }, h("p", { class: "erreur" }, "Shopify : " + etat.erreurs.join(" ; "))));
    for (const a of etat.avertissements || []) elems.push(h("div", { class: "carte alerte" }, h("p", null, a)));

    elems.push(h("h2", null, "À faire", h("span", { class: "compteur" + (etat.aFaire.length ? "" : " zero") }, String(etat.aFaire.length))));
    if (!etat.aFaire.length) elems.push(h("p", { class: "vide" }, "Rien à faire pour vous. Claude s’occupe du reste."));
    for (const x of etat.aFaire) {
      const c = x.commande;
      if (x.type === "suno") {
        elems.push(h("div", { class: "carte" },
          h("div", { class: "ligne-titre" }, h("h3", null, "Créer dans Suno · " + (x.chanson.prenom || "?")), c.express ? h("span", { class: "pastille or" }, "Express") : null),
          h("p", { class: "sous" }, [c.nom, libellePack(x.chanson.pack), x.version === 2 ? "2e version" : null].filter(Boolean).join(" · ")),
          libelleLangue(x.chanson.langue) ? h("p", null, h("span", { class: "pastille rose" }, libelleLangue(x.chanson.langue))) : null,
          x.chanson.livraison_max ? h("p", { class: "sous" }, "Livraison promise avant " + quand(x.chanson.livraison_max, m)) : null,
          h("div", { class: "boutons deux" },
            h("a", { class: "bouton", href: "#/suno/" + c.id + "/" + encodeURIComponent(x.chanson.id) }, "Textes Suno"),
            h("a", { class: "bouton secondaire", href: "#/mp3/" + c.id + "/" + encodeURIComponent(x.chanson.id) + "/" + x.version }, "Déposer le MP3"))));
      } else if (x.type === "demande") {
        elems.push(carteDemande(c, x.demande));
      } else if (x.type === "aucune_reponse") {
        elems.push(h("div", { class: "carte" },
          h("div", { class: "ligne-titre" }, h("h3", null, "Le client a-t-il répondu ?"), h("span", { class: "pastille rose" }, c.nom)),
          h("p", null, (c.prenoms || "") + (x.chanson.fin_fenetre ? " · fenêtre finie " + quand(x.chanson.fin_fenetre, m) : "")),
          h("p", { class: "aide" }, "Relisez bonjour@tadasong.com. S’il a répondu, recopiez sa réponse dans une note."),
          h("div", { class: "boutons" }, boutonAucuneReponse(c, ""), h("a", { class: "bouton secondaire", href: "#/note/" + c.id }, "Il a répondu : écrire la note"))));
      }
    }

    elems.push(h("h2", null, "En cours", h("span", { class: "compteur zero" }, String(etat.enCours.length))));
    if (!etat.enCours.length) elems.push(h("p", { class: "vide" }, "Aucune commande en cours."));
    for (const c of etat.enCours) elems.push(ligneCommande(c, m));

    elems.push(h("h2", null, "Livrées (10 jours)", h("span", { class: "compteur zero" }, String(etat.livrees.length))));
    if (!etat.livrees.length) elems.push(h("p", { class: "vide" }, "Aucune livraison ces 10 derniers jours."));
    for (const c of etat.livrees) elems.push(ligneCommande(c, m));

    elems.push(h("p", { class: "pied" }, "Actualisé " + quand(new Date(chargeLe).toISOString(), m)));
    remplacer(...elems);
  }

  function ligneCommande(c, m) {
    const ch = c.chansons[0];
    const aFaire = c.chansons.map((x) => x.a_faire).find((a) => a && a !== "rien" && a !== "livre");
    return h("a", { class: "carte carte-lien", href: "#/commande/" + c.id },
      h("div", { class: "ligne-titre" }, h("h3", null, titreCommande(c) || c.nom),
        h("span", { class: "pastille" + (c.etape === "livre" ? " vert" : "") }, aFaire ? libelleAFaire(aFaire) : libelleEtape(c.etape))),
      !c.routine ? h("p", { class: "sous" }, c.formatInconnu ? "Données d’une version inconnue : à voir avec Claude." : "Nouvelle commande : Claude s’en occupe au prochain passage.") : null,
      ch && ch.texte ? h("p", { class: "sous" }, String(ch.texte)) : null,
      ch && ch.fin_fenetre && Date.parse(ch.fin_fenetre) > m ? h("p", { class: "sous" }, "Réponse du client attendue avant " + quand(ch.fin_fenetre, m)) : null,
      c.express ? h("span", { class: "pastille or" }, "Express") : null,
      c.nonLues ? h("p", { class: "sous" }, c.nonLues + (c.nonLues > 1 ? " notes pas encore lues par Claude" : " note pas encore lue par Claude")) : null);
  }

  // ---------- carte d’une commande
  function vueCommande(id) {
    vueCourante = "commande";
    const c = commandeParId(id);
    if (!c) { remplacer(retour(), h("p", { class: "carte" }, "Commande introuvable (livrée depuis plus de 10 jours ?).")); return; }
    const m = Date.now();
    const elems = [retour(), h("h1", null, c.nom), h("p", null, h("span", { class: "pastille" + (c.etape === "livre" ? " vert" : "") }, libelleEtape(c.etape)), " ", c.express ? h("span", { class: "pastille or" }, "Express") : null)];
    if (c.formatInconnu) elems.push(h("div", { class: "carte alerte" }, h("p", null, "Données d’une version inconnue : l’Atelier n’écrit rien sur cette commande. À voir avec Claude sur le Mac.")));
    if (!c.routine && !c.formatInconnu) elems.push(h("p", { class: "carte" }, "Nouvelle commande : Claude écrit les paroles au prochain passage."));
    for (const ch of c.chansons) {
      const carte = h("div", { class: "carte" },
        h("div", { class: "ligne-titre" }, h("h3", null, (ch.prenom || "?") + " · " + libellePack(ch.pack)), h("span", { class: "pastille" }, libelleAFaire(ch.a_faire) || "—")),
        ch.texte ? h("p", null, String(ch.texte)) : null,
        libelleLangue(ch.langue) ? h("p", null, h("span", { class: "pastille rose" }, libelleLangue(ch.langue))) : null,
        ch.fin_fenetre ? h("p", { class: "sous" }, "Réponse du client attendue avant " + quand(ch.fin_fenetre, m)) : null,
        ch.livraison_max ? h("p", { class: "sous" }, "Livraison promise avant " + quand(ch.livraison_max, m)) : null);
      const versions = ch.suno && Number(ch.suno.versions) >= 2 ? [1, 2] : [1];
      for (const v of versions) {
        const depot = c.mp3[v === 2 ? ch.id + "~2" : ch.id];
        if (depot) {
          const duree = Number(depot.duree_s) ? " (" + Math.floor(depot.duree_s / 60) + " min " + String(Math.round(depot.duree_s % 60)).padStart(2, "0") + ")" : "";
          carte.append(h("p", null, h("span", { class: "pastille vert" }, "MP3" + (v === 2 ? " v2" : "") + " déposé ✓"), " ", quand(depot.depose_le, m) + duree));
          if (ch.a_faire === "suno" || ch.a_faire === "doute") carte.append(h("a", { class: "bouton secondaire petit", href: "#/mp3/" + c.id + "/" + encodeURIComponent(ch.id) + "/" + v + "/remplacer" }, "Remplacer ce MP3"));
        } else if (ch.a_faire === "suno" || ch.a_faire === "doute") {
          carte.append(h("div", { class: "boutons deux" },
            ch.suno ? h("a", { class: "bouton", href: "#/suno/" + c.id + "/" + encodeURIComponent(ch.id) }, "Textes Suno") : null,
            h("a", { class: "bouton secondaire", href: "#/mp3/" + c.id + "/" + encodeURIComponent(ch.id) + "/" + v }, "Déposer le MP3" + (v === 2 ? " (v2)" : ""))));
        }
      }
      elems.push(carte);
    }
    for (const d of c.demandes) elems.push(carteDemande(c, d));
    const infos = c.routine && Array.isArray(c.routine.infos) ? c.routine.infos.slice(0, 10) : [];
    if (infos.length) elems.push(h("h2", null, "Ce que Claude a fait"), h("div", { class: "carte calme" }, h("ul", { class: "infos" }, infos.map((x) => h("li", null, String(x))))));

    elems.push(h("h2", null, "Notes pour Claude", h("span", { class: "compteur" + (c.nonLues ? "" : " zero") }, String(c.notes.length))));
    if (!c.notes.length) elems.push(h("p", { class: "vide" }, "Aucune note."));
    else {
      const prenomDe = (cid) => { const x = c.chansons.find((y) => y.id === cid); return x ? x.prenom : null; };
      elems.push(h("div", { class: "carte calme" }, h("ul", { class: "liste-notes" }, c.notes.slice().reverse().map((n) => h("li", null,
        h("p", { class: "sous" }, ["n° " + n.n, n.type === "consigne" ? "Consigne" : "Réponse du client", n.chanson ? prenomDe(n.chanson) : null, quand(n.le, m)].filter(Boolean).join(" · "), " ",
          n.n <= c.lues ? h("span", { class: "pastille vert" }, "lue par Claude ✓") : h("span", { class: "pastille" }, "pas encore lue")),
        h("p", { class: "texte-long" }, String(n.texte || "")))))));
    }
    const shop = lienShopify(c);
    elems.push(h("div", { class: "boutons" },
      h("a", { class: "bouton", href: "#/note/" + c.id }, "Note pour Claude"),
      c.etape !== "livre" ? boutonAucuneReponse(c) : null,
      shop ? h("a", { class: "bouton secondaire", href: shop, target: "_blank", rel: "noopener noreferrer" }, "Ouvrir dans Shopify") : null));
    remplacer(...elems);
  }

  // ---------- Suno
  async function copier(texte, bouton) {
    let ok = false;
    try { await navigator.clipboard.writeText(texte); ok = true; } catch (e) {
      const t = h("textarea", { readonly: true });
      t.value = texte;
      document.body.append(t);
      t.select();
      try { ok = document.execCommand("copy"); } catch (e2) { ok = false; }
      t.remove();
    }
    const avant = bouton.textContent;
    bouton.textContent = ok ? "Copié ✓" : "Échec";
    if (ok) bouton.classList.add("copie-ok");
    setTimeout(() => { bouton.textContent = avant; bouton.classList.remove("copie-ok"); }, 1800);
  }

  function cadre(titre, texte) {
    const b = h("button", { type: "button", class: "bouton petit" }, "Copier");
    b.style.width = "auto";
    b.addEventListener("click", () => copier(texte, b));
    return h("div", { class: "cadre" }, h("div", { class: "cadre-tete" }, h("strong", null, titre), b), h("div", { class: "cadre-corps" }, texte));
  }

  function vueSuno(id, chansonId) {
    vueCourante = "suno";
    const c = commandeParId(id);
    const ch = c && c.chansons.find((x) => x.id === chansonId);
    if (!ch || !ch.suno) { remplacer(retour(), h("p", { class: "carte" }, "Les textes Suno ne sont pas (ou plus) disponibles pour cette chanson.")); return; }
    const s = ch.suno;
    const elems = [retour("#/commande/" + c.id, c.nom), h("h1", null, "Suno · " + (ch.prenom || "")),
      h("p", { class: "rappel" }, "Mode Custom · le prénom doit être chanté « " + (s.prenom_chante || ch.prenom || "") + " »"),
      libelleLangue(ch.langue) ? h("p", { class: "rappel" }, libelleLangue(ch.langue) + " : vérifiez à l’écoute que Suno chante bien dans cette langue.") : null,
      cadre("Titre", String(s.titre || "")), cadre("Style", String(s.style || "")), cadre("Paroles", String(s.paroles || "")),
      h("div", { class: "boutons" },
        h("a", { class: "bouton or", href: "https://suno.com/create", target: "_blank", rel: "noopener noreferrer" }, "Ouvrir Suno"),
        h("a", { class: "bouton", href: "#/mp3/" + c.id + "/" + encodeURIComponent(ch.id) + "/1" }, "Déposer le MP3"))];
    if (Number(s.versions) >= 2) {
      const s2 = ch.suno2 && typeof ch.suno2 === "object" ? ch.suno2 : {};
      elems.push(h("h2", null, "2e version"), h("p", { class: "aide" }, "Même titre et mêmes paroles, sauf indication ci-dessous ; seul le style change."));
      if (s2.titre) elems.push(cadre("Titre (v2)", String(s2.titre)));
      elems.push(cadre("Style (v2)", String(s2.style || "")));
      if (s2.paroles) elems.push(cadre("Paroles (v2)", String(s2.paroles)));
      elems.push(h("div", { class: "boutons" }, h("a", { class: "bouton", href: "#/mp3/" + c.id + "/" + encodeURIComponent(ch.id) + "/2" }, "Déposer le MP3 de la 2e version")));
    }
    elems.push(h("p", { class: "aide" }, "Dans Suno : Create, écoutez les 2 propositions, vérifiez le prénom, puis Télécharger → MP3. Revenez ici pour le déposer."));
    remplacer(...elems);
  }

  // ---------- dépôt du MP3
  function vueMp3(id, chansonId, version, remplacer) {
    vueCourante = "mp3";
    const c = commandeParId(id);
    const ch = c && c.chansons.find((x) => x.id === chansonId);
    if (!ch) { remplacer(retour(), h("p", { class: "carte" }, "Chanson introuvable. Actualisez.")); return; }
    const cle = version === 2 ? ch.id + "~2" : ch.id;
    const existant = c.mp3[cle];
    const titre = (ch.suno && ch.suno.titre) || "";
    let fichier = null, duree = null, nomOk = true, lecteurUrl = null;

    const controles = h("ul", { class: "controles" });
    const lecteur = h("audio", { controls: true, preload: "metadata", hidden: true });
    const alerteNom = h("div", { class: "carte alerte", hidden: true });
    const caseNom = h("input", { type: "checkbox" });
    alerteNom.append(h("p", null, "Le nom du fichier ne ressemble pas au titre « " + titre + " »."), h("label", { class: "case" }, caseNom, h("span", null, "C’est bien la chanson de " + (ch.prenom || "ce client") + ".")));
    const caseAucune = h("input", { type: "checkbox" });
    const caseRemplacer = h("input", { type: "checkbox", checked: remplacer ? true : null });
    const progres = h("div", { class: "barre-progres", hidden: true }, h("span", null));
    const etatTexte = h("p", { class: "aide", role: "status" });
    const envoyerBtn = h("button", { type: "button", class: "bouton", disabled: true }, "Envoyer le MP3");
    const choisir = h("input", { type: "file", accept: ".mp3,audio/mpeg" });

    function ligne(cls, t) { return h("li", { class: cls }, t); }
    function majBouton() {
      const ok = fichier && duree && (nomOk || caseNom.checked) && (!existant || caseRemplacer.checked);
      envoyerBtn.disabled = !ok;
    }
    caseNom.addEventListener("change", majBouton);
    caseRemplacer.addEventListener("change", majBouton);

    choisir.addEventListener("change", async () => {
      const f = choisir.files && choisir.files[0];
      fichier = null; duree = null;
      controles.replaceChildren();
      lecteur.hidden = true;
      alerteNom.hidden = true;
      if (lecteurUrl) { URL.revokeObjectURL(lecteurUrl); lecteurUrl = null; }
      majBouton();
      if (!f) return;
      const ext = /\.mp3$/i.test(f.name);
      controles.append(ligne(ext ? "ok" : "ko", ext ? "Extension .mp3" : "Ce n’est pas un fichier .mp3"));
      const octets = new Uint8Array(await f.slice(0, 10).arrayBuffer());
      const entete = enTeteMp3(octets);
      controles.append(ligne(entete ? "ok" : "ko", entete ? "Contenu MP3 reconnu" : "Le contenu ne ressemble pas à un MP3"));
      const taille = f.size <= 15 * 1024 * 1024 && f.size >= 100000;
      controles.append(ligne(taille ? "ok" : "ko", (f.size / 1048576).toFixed(1).replace(".", ",") + " Mo" + (taille ? "" : " : refusé (entre 0,1 et 15 Mo)")));
      const lDuree = ligne("attente", "Lecture de la durée…");
      controles.append(lDuree);
      if (!ext || !entete || !taille) { lDuree.remove(); return; }
      lecteurUrl = URL.createObjectURL(f);
      lecteur.src = lecteurUrl;
      const d = await new Promise((ok) => {
        const fin = setTimeout(() => ok(NaN), 10000);
        lecteur.addEventListener("loadedmetadata", () => { clearTimeout(fin); ok(lecteur.duration); }, { once: true });
        lecteur.addEventListener("error", () => { clearTimeout(fin); ok(NaN); }, { once: true });
        lecteur.load();
      });
      const dureeOk = Number.isFinite(d) && d >= 60 && d <= 360;
      lDuree.className = dureeOk ? "ok" : "ko";
      lDuree.textContent = Number.isFinite(d) ? "Durée " + Math.floor(d / 60) + " min " + String(Math.round(d % 60)).padStart(2, "0") + (dureeOk ? "" : " : refusée (entre 1 et 6 min)") : "Durée illisible : ce fichier est-il bien un MP3 ?";
      lecteur.hidden = false;
      if (!dureeOk) return;
      nomOk = nomRessemble(f.name, titre, ch.prenom);
      alerteNom.hidden = nomOk;
      fichier = f;
      duree = Math.round(d * 10) / 10;
      majBouton();
    });

    envoyerBtn.addEventListener("click", async () => {
      if (!fichier) return;
      envoyerBtn.disabled = true;
      choisir.disabled = true;
      progres.hidden = false;
      const barre = progres.firstChild;
      etatTexte.textContent = "Préparation…";
      const echec = (msg) => { etatTexte.textContent = msg; etatTexte.className = "erreur"; envoyerBtn.disabled = false; choisir.disabled = false; toast(msg, true); };
      const cible = await api("POST", "mp3/cible", { commande: c.id, chanson: ch.id, version, taille: fichier.size });
      if (!cible.ok) return echec(cible.message || "Dépôt refusé.");
      etatTexte.textContent = "Envoi du fichier…";
      try {
        await new Promise((ok, ko) => {
          const fd = new FormData();
          for (const p of cible.parametres || []) fd.append(p.name, p.value);
          fd.append("file", fichier);
          const x = new XMLHttpRequest();
          x.open("POST", cible.url);
          x.upload.onprogress = (e) => { if (e.lengthComputable) barre.style.width = Math.round((e.loaded / e.total) * 100) + "%"; };
          x.onload = () => (x.status >= 200 && x.status < 300 ? ok() : ko(new Error(String(x.status))));
          x.onerror = () => ko(new Error("réseau"));
          x.send(fd);
        });
      } catch (e) {
        return echec("L’envoi du fichier a échoué (" + e.message + "). Vérifiez le réseau, puis réessayez.");
      }
      barre.style.width = "100%";
      etatTexte.textContent = "Shopify range le fichier…";
      let r = await api("POST", "mp3/enregistrer", { ticket: cible.ticket, duree_s: duree, nom_ok: nomOk, aucune_reponse: caseAucune.checked, remplacer: !!existant && caseRemplacer.checked });
      if (r.ok && r.etat === "en_cours" && r.ticket) {
        const suite = r.ticket;
        memoriserDepot(suite, cle);
        for (let i = 0; i < 40 && r.ok && r.etat === "en_cours"; i++) { await pause(4000); r = await api("GET", "mp3/etat?ticket=" + encodeURIComponent(suite)); }
        if (r.ok && r.etat === "en_cours") { etatTexte.textContent = "Shopify traite encore le fichier : l’Atelier vérifiera tout seul à la prochaine ouverture."; return; }
        oublierDepot(suite);
      }
      if (!r.ok) return echec(r.message || "Enregistrement refusé.");
      etatTexte.textContent = "";
      await charger();
      remplacer(retour("#/commande/" + c.id, c.nom),
        h("div", { class: "carte" }, h("h1", null, "MP3 reçu ✓"),
          h("p", null, "Claude le prendra au prochain passage (9 h ou 19 h), ou tout de suite avec le bouton ci-dessous."),
          r.etiquette === false ? h("p", { class: "aide" }, "Note : l’étiquette « atelier-note » n’a pas pu être posée ; ce n’est pas grave pour une commande en cours.") : null,
          r.ancien_supprime === false ? h("p", { class: "aide" }, "L’ancien MP3 n’a pas pu être supprimé de Shopify Fichiers (à supprimer à la main plus tard).") : null,
          h("div", { class: "boutons" }, boutonLancer("or"), h("a", { class: "bouton secondaire", href: "#/" }, "Retour à l’accueil"))));
    });

    const elems = [retour("#/commande/" + c.id, c.nom), h("h1", null, "Déposer le MP3"),
      h("p", null, (ch.prenom || "") + " · " + c.nom + (version === 2 ? " · 2e version" : "") + (titre ? " · « " + titre + " »" : "")),
      h("p", { class: "aide" }, "Dans l’appli Suno : Télécharger → MP3. Puis choisissez le fichier ici (Fichiers → Téléchargements)."),
      h("label", { class: "bouton or fichier" }, "Choisir le MP3", choisir),
      controles, lecteur, alerteNom];
    if (existant) elems.push(h("div", { class: "carte alerte" }, h("p", null, "Un MP3 est déjà déposé (" + quand(existant.depose_le, Date.now()) + "). Le nouveau le remplacera et l’ancien sera supprimé de Shopify Fichiers."), h("label", { class: "case" }, caseRemplacer, h("span", null, "Remplacer l’ancien MP3"))));
    elems.push(h("label", { class: "case" }, caseAucune, h("span", null, "J’ai relu bonjour@ : pas de réponse de ce client (ou je l’ai notée)")),
      progres, etatTexte, h("div", { class: "boutons" }, envoyerBtn));
    remplacer(...elems);
  }

  // Dépôts dont Shopify n’avait pas fini le traitement : repris à la prochaine ouverture (30 min au plus).
  function memoriserDepot(ticket, cle) {
    const l = stock.lire("depots", []).filter((x) => x && x.jusqua > Date.now());
    l.push({ ticket, cle, jusqua: Date.now() + 30 * 60000 });
    stock.ecrire("depots", l.slice(-10));
  }
  function oublierDepot(ticket) { stock.ecrire("depots", stock.lire("depots", []).filter((x) => x && x.ticket !== ticket)); }
  async function reprendreDepots() {
    const l = stock.lire("depots", []).filter((x) => x && x.jusqua > Date.now());
    stock.ecrire("depots", l.length ? l : null);
    for (const d of l) {
      const r = await api("GET", "mp3/etat?ticket=" + encodeURIComponent(d.ticket));
      if (r.ok && r.etat === "en_cours") continue;
      oublierDepot(d.ticket);
      if (r.ok) toast("MP3 enregistré ✓");
      else toast(r.message || "Un dépôt de MP3 a échoué : recommencez-le.", true);
    }
  }

  // ---------- note pour Claude
  function vueNote(id) {
    vueCourante = "note";
    const c = commandeParId(id);
    if (!c) { remplacer(retour(), h("p", { class: "carte" }, "Commande introuvable.")); return; }
    const brouillonCle = "brouillon:" + c.id;
    const zone = h("textarea", { id: "note", maxlength: "2000", placeholder: "Recopiez la réponse du client telle quelle, ou écrivez votre consigne." });
    zone.value = stock.lire(brouillonCle, "");
    const compteur = h("p", { class: "aide" });
    const majCompteur = () => { compteur.textContent = Array.from(zone.value).length + " / 2 000 signes"; stock.ecrire(brouillonCle, zone.value || null); };
    zone.addEventListener("input", majCompteur);
    majCompteur();
    const radio = (valeur, texte, coche) => h("label", null, h("input", { type: "radio", name: "type", value: valeur, checked: coche ? true : null }), h("span", null, texte));
    const choix = h("div", { class: "choix", role: "radiogroup" }, radio("client", "Réponse du client", true), radio("consigne", "Consigne de ma part", false));
    const select = h("select", { id: "chanson" }, h("option", { value: "" }, "Toute la commande"), c.chansons.map((ch) => h("option", { value: ch.id }, (ch.prenom || ch.id) + " · " + libellePack(ch.pack))));
    const msg = h("p", { class: "erreur", role: "alert" });
    const bouton = h("button", { type: "button", class: "bouton" }, "Envoyer à Claude");
    bouton.addEventListener("click", async () => {
      const texte = zone.value.trim();
      if (!texte) { msg.textContent = "Écrivez quelque chose avant d’envoyer."; return; }
      bouton.disabled = true;
      const type = choix.querySelector("input:checked").value;
      const r = await api("POST", "note", { commande: c.id, chanson: select.value || null, type, texte });
      bouton.disabled = false;
      if (!r.ok) { msg.textContent = r.message || "Note refusée."; return; }
      stock.ecrire(brouillonCle, null);
      toast("Note n° " + r.n + " envoyée ✓ Claude la lira au prochain passage.");
      await charger();
      location.hash = "#/commande/" + c.id;
    });
    remplacer(retour("#/commande/" + c.id, c.nom), h("h1", null, "Note pour Claude"), h("p", null, titreCommande(c)),
      h("label", { class: "champ" }, "C’est…"), choix,
      c.chansons.length > 1 ? [h("label", { class: "champ", for: "chanson" }, "Chanson concernée"), select] : null,
      h("label", { class: "champ", for: "note" }, "Texte"), zone, compteur, msg,
      h("div", { class: "boutons" }, bouton),
      h("p", { class: "aide" }, "Claude lit la note au prochain passage (9 h ou 19 h), ou tout de suite avec « Lancer la suite maintenant ». Une note ne vaut jamais accord de dépense : pour les crédits, utilisez les boutons Oui / Non."));
  }

  // ---------- réglages
  function vueReglages() {
    vueCourante = "reglages";
    remplacer(retour(), h("h1", null, "Réglages"),
      h("div", { class: "carte" },
        h("p", null, "Cet appareil reste connecté 60 jours. La clé n’est jamais gardée par la page."),
        h("div", { class: "boutons" }, boutonConfirme("Déconnecter cet appareil", "Confirmer la déconnexion", "danger", async () => {
          await api("POST", "deconnexion", {});
          stock.vider(); // brouillons (texte des clients) et tickets : rien ne reste sur l’appareil
          etat = null;
          afficherConnexion("Appareil déconnecté.");
        }))),
      h("p", { class: "aide" }, "Lien perdu ou volé : changez la clé ATELIER_CLE dans Cloudflare (paroles-ia/ATELIER.md, « Changer la clé depuis l’iPhone »). Tous les appareils sont alors déconnectés."));
  }

  // ---------- navigation
  function rendre() {
    if (!connectee) return;
    if (!etat) { remplacer(h("p", { class: "chargement" }, "Chargement…")); charger().then((ok) => { if (ok) rendre(); }); return; }
    const r = (location.hash || "#/").slice(1).split("/").filter(Boolean).map((x) => { try { return decodeURIComponent(x); } catch (e) { return ""; } });
    if (r[0] === "commande") vueCommande(r[1]);
    else if (r[0] === "suno") vueSuno(r[1], r[2]);
    else if (r[0] === "mp3") vueMp3(r[1], r[2], Number(r[3]) === 2 ? 2 : 1, r[4] === "remplacer");
    else if (r[0] === "note") vueNote(r[1]);
    else if (r[0] === "reglages") vueReglages();
    else vueAccueil();
    window.scrollTo(0, 0);
    // nouvel écran : le focus va au début du contenu (VoiceOver ne reste pas sur un élément supprimé) ;
    // une simple actualisation du même écran ne déplace pas le focus
    const route = location.hash || "#/";
    if (route !== routeAffichee) {
      routeAffichee = route;
      try { vue.focus({ preventScroll: true }); } catch (e) { /* ancien navigateur */ }
    }
  }

  // lien secret ouvert alors que l’Atelier est déjà ouvert : seul le « # » change (pas de rechargement)
  window.addEventListener("hashchange", async () => {
    if (/(?:^#|&)k=/.test(location.hash || "")) {
      if (await connecterDepuisAdresse()) { etat = null; rendre(); }
      return;
    }
    rendre();
  });
  btnActualiser.addEventListener("click", async () => { if (await charger()) { if (vueCourante !== "mp3" && vueCourante !== "note") rendre(); toast("Actualisé ✓"); } });
  document.addEventListener("visibilitychange", async () => {
    if (document.visibilityState !== "visible" || !connectee || Date.now() - chargeLe < 30000) return;
    if (await charger() && (vueCourante === "accueil" || vueCourante === "commande")) rendre();
  });

  /** Clé dans l’adresse (#k=…) : retirée de l’adresse TOUT DE SUITE, puis connexion. → null (pas de clé), true, false. */
  async function connecterDepuisAdresse() {
    const hash = location.hash || "";
    if (!/(?:^#|&)k=/.test(hash)) return null;
    history.replaceState(null, "", "/atelier"); // la clé quitte l’adresse et l’historique (captures, partage)
    const m = /(?:^#|&)k=([A-Za-z0-9_-]+)/.exec(hash);
    const r = m ? await connecter(m[1]) : { ok: false, message: "Lien incomplet : recopiez le lien entier." };
    if (!r.ok) { afficherConnexion(r.message || "Clé refusée."); return false; }
    toast("Connectée ✓ Pensez à ajouter l’Atelier à l’écran d’accueil.");
    return true;
  }

  async function demarrer() {
    if ((await connecterDepuisAdresse()) === false) return;
    if (await charger()) rendre();
  }
  demarrer();
}

const FONCTIONS_PAGE = [libelleEtape, libelleAFaire, libellePack, libelleLangue, quand, simplifier, nomRessemble, enTeteMp3, aucuneReponseConfirmee, analyser, atelierClient];

// « __name » : l’outil de mise en ligne (esbuild de wrangler, option keep_names) ajoute des appels __name(f, "f")
// DANS le texte des fonctions ; servis par .toString(), ils plantaient la page (« Chargement… » sans fin, 03/10/2026).
// keep_names = false dans wrangler.atelier.toml les supprime ; cette définition reste en secours.
export const PAGE_JS = `"use strict";\n(function () {\nvar __name = function (f) { return f; };\n${FONCTIONS_PAGE.map(String).join("\n\n")}\n\nif (typeof document !== "undefined") atelierClient();\n})();\n`;

// Pour les tests (Node) : les fonctions pures de la page.
export const pourTests = { libelleEtape, libelleAFaire, libellePack, quand, simplifier, nomRessemble, enTeteMp3, aucuneReponseConfirmee, analyser };
