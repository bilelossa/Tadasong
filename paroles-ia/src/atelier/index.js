// Worker Cloudflare « tadasong-atelier » : la page privée « Atelier » (iPhone) et le pont de la routine cloud.
// Contrat : boutique/ROUTINE-CLOUD.md §3 (routes §3.4, pont §3.5, en-têtes et journaux §3.8). Mise en place :
// paroles-ia/ATELIER.md. Ce Worker est séparé de « tadasong-paroles » (espace paroles des clients, inchangé).
//
//   GET  /atelier, /atelier/app.js, /atelier/app.css, /atelier/manifest.webmanifest   page sans données
//   POST /atelier/api/connexion        { cle }                                   → 204 + cookie atl_s (60 jours)
//   POST /atelier/api/deconnexion      {}                                        → efface le cookie
//   GET  /atelier/api/commandes                                                  → réponses Shopify brutes
//   POST /atelier/api/note             { commande, chanson, type, texte }        → { n }
//   POST /atelier/api/accord           { commande, demande, reponse, cout_credits }
//   POST /atelier/api/aucune-reponse   { commande }
//   POST /atelier/api/mp3/cible        { commande, chanson, version, taille }    → { url, parametres, ticket }
//   POST /atelier/api/mp3/enregistrer  { ticket, duree_s, nom_ok, aucune_reponse, remplacer? }
//   GET  /atelier/api/mp3/etat?ticket=…                                          → en_cours / pret / echec
//   POST /atelier/api/passage          {}                                        → { session_url } (bouton « Lancer la suite »)
//   GET  /atelier/api/sante                                                      → { ok: true }
//   /routine/v1/…                                                                 pont (pont.js)
//
// Tout POST de la page exige du JSON, l’en-tête « X-Atelier: 1 » et une Origin égale à l’adresse du Worker.
// ATELIER_ACTIF ≠ « oui » coupe la page ET le pont.
import {
  Arret, repondre, erreur, journaliser, heureParis, limiter, echecs, lireCorps, cleAcceptee, MOTIF_ATELIER,
  creerCookie, enteteCookie, COOKIE_EFFACE, lireSession,
} from "./session.js";
import { relayer, suitePage, ErreurShopify, Q_ATELIER_COMMANDES, modifierAtelier, chansonsDe, routineDe, ATELIER_MAX } from "./shopify_atelier.js";
import { pont } from "./pont.js";
import { cible, enregistrer, etat, idCommande, idChanson } from "./mp3.js";
import { lancerPassage } from "./declencheur.js";
import { PAGE_HTML, PAGE_CSS, PAGE_JS, MANIFESTE, ENTETES_PAGE } from "./page.js";

export const NOTES_MAX = 40;
export const NOTE_SIGNES_MAX = 2000;
export const ACCORDS_MAX = 100;
export const Q_ACTIVES = "financial_status:paid -status:cancelled -tag:livre";

const ROUTES = {
  connexion: "POST", deconnexion: "POST", commandes: "GET", note: "POST", accord: "POST", "aucune-reponse": "POST",
  "mp3/cible": "POST", "mp3/enregistrer": "POST", "mp3/etat": "GET", passage: "POST", sante: "GET",
};

const STATIQUES = {
  "/atelier": [PAGE_HTML, "text/html; charset=utf-8"],
  "/atelier/": [PAGE_HTML, "text/html; charset=utf-8"],
  "/atelier/app.js": [PAGE_JS, "text/javascript; charset=utf-8"],
  "/atelier/app.css": [PAGE_CSS, "text/css; charset=utf-8"],
  "/atelier/manifest.webmanifest": [MANIFESTE, "application/manifest+json; charset=utf-8"],
};

function page(corps, type, statut = 200) {
  return new Response(corps, { status: statut, headers: { ...ENTETES_PAGE, "content-type": type } });
}

const PAGE_COUPEE = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Atelier coupé</title></head><body><p>L’Atelier est coupé (ATELIER_ACTIF = non dans Cloudflare).</p></body></html>`;

// Caractères invisibles ou trompeurs retirés d’une note (texte caché lu par Claude mais pas à l’écran) :
// contrôles (sauf \n et \t), « format » Unicode (Cf : espaces de largeur nulle, inversions de sens, tiret
// conditionnel U+00AD, U+061C, « tags » U+E0000–E007F…), usage privé (Co), demi-surrogats (Cs), sélecteurs de
// variation, remplissages Hangul et braille vide.
const INVISIBLES = /(?![\n\t])[\p{Cc}\p{Cf}\p{Co}\p{Cs}\u{FE00}-\u{FE0F}\u{E0100}-\u{E01EF}\u115F\u1160\u3164\uFFA0\u2800]/gu;

/** Texte d’une note : NFC, sans caractères invisibles (texte caché), retours à la ligne gardés. */
export function nettoyerTexte(t) {
  if (typeof t !== "string") return null;
  return t.normalize("NFC").replace(/\r\n?|[\u2028\u2029\u0085]/g, "\n")
    .replace(INVISIBLES, "")
    .replace(/[ \t]+\n/g, "\n").replace(/\n{4,}/g, "\n\n\n").trim();
}

// ------------------------------------------------------------------------------------------------ connexion
async function connexion(request, env) {
  const ip = request.headers.get("CF-Connecting-IP") || "inconnue";
  const cle = `connexion:${ip}`;
  if (echecs.depasse(cle, 5, 60)) throw new Arret("trop_de_requetes");
  const c = await lireCorps(request, 1024);
  if (!(await cleAcceptee(c.cle, env.ATELIER_CLE, MOTIF_ATELIER))) {
    echecs.compter(cle, 60);
    throw new Arret("cle_invalide");
  }
  return new Response(null, { status: 204, headers: { "set-cookie": enteteCookie(await creerCookie(env)), "cache-control": "no-store", "referrer-policy": "no-referrer" } });
}

// ------------------------------------------------------------------------------------------------ commandes
async function commandes(env) {
  const j10 = new Date(Date.now() - 10 * 86400000).toISOString().slice(0, 10);
  // relayées TELLES QUELLES (texte brut, jamais analysé) : 0 calcul ; la page les met en forme.
  // En cours : les plus anciennes d’abord, 2 pages de 50 au plus (au-delà, la page affiche un bandeau).
  // Livrées : les plus récentes d’abord, 1 page.
  const [actives, recentes] = await Promise.all([
    relayer(env, Q_ATELIER_COMMANDES, { q: Q_ACTIVES, inverse: false, apres: null }),
    relayer(env, Q_ATELIER_COMMANDES, { q: `tag:livre updated_at:>=${j10}`, inverse: true, apres: null }),
  ]);
  const curseur = suitePage(actives);
  const suite = curseur ? await relayer(env, Q_ATELIER_COMMANDES, { q: Q_ACTIVES, inverse: false, apres: curseur }) : "null";
  const boutique = JSON.stringify(String(env.SHOPIFY_BOUTIQUE || "").replace(/\.myshopify\.com$/, ""));
  return repondre(200, `{"ok":true,"code":"ok","boutique":${boutique},"maintenant":"${heureParis()}","actives":${actives},"actives_suite":${suite},"recentes":${recentes}}`);
}

// ------------------------------------------------------------------------------------------------ note
async function note(request, env, session, ctx) {
  const c = await lireCorps(request, 16384);
  const id = idCommande(c.commande);
  if (!id || (c.type !== "client" && c.type !== "consigne")) throw new Arret("requete_invalide");
  ctx.commande = id;
  const chanson = c.chanson === null || c.chanson === undefined ? null : idChanson(c.chanson);
  if (c.chanson !== null && c.chanson !== undefined && !chanson) throw new Arret("requete_invalide");
  const texte = nettoyerTexte(c.texte);
  if (texte === null) throw new Arret("requete_invalide");
  if (!texte) throw new Arret("texte_vide");
  if ([...texte].length > NOTE_SIGNES_MAX) throw new Arret("texte_trop_long");
  await limiter(env, `note:${session.id}`, Number(env.NOTES_PAR_MINUTE) || 20, 60);
  const r = await modifierAtelier(env, id, (cmd, at) => {
    if (chanson && !chansonsDe(cmd).some((x) => x.id === chanson)) throw new Arret("chanson_inconnue");
    // numéro toujours plus grand que tout ce que la routine a déjà lu (même si tadasong.atelier a été vidé)
    const lues = Number.isInteger(routineDe(cmd)?.notes_lues_jusqua) ? routineDe(cmd).notes_lues_jusqua : 0;
    const n = Math.max(lues, at.notes.reduce((m, x) => Math.max(m, Number.isInteger(x?.n) ? x.n : 0), 0)) + 1;
    at.notes.push({ n, le: heureParis(), chanson, type: c.type, texte });
    // 40 dernières notes gardées : on n’efface que des notes déjà lues par la routine
    const tropGros = () => new TextEncoder().encode(JSON.stringify(at)).length > ATELIER_MAX;
    while ((at.notes.length > NOTES_MAX || tropGros()) && at.notes.length > 1 && at.notes[0].n <= lues) at.notes.shift();
    // trop de notes pas encore lues (en nombre OU en taille) : message clair plutôt que « Trop grand »
    if (at.notes.length > NOTES_MAX || tropGros()) throw new Arret("trop_de_notes");
    return { n };
  });
  return repondre(200, { ok: true, code: "note_enregistree", n: r.n, etiquette: r.etiquette });
}

// ------------------------------------------------------------------------------------------------ accord
async function accord(request, env, ctx) {
  const c = await lireCorps(request);
  const id = idCommande(c.commande);
  const demande = typeof c.demande === "string" && /^[A-Za-z0-9_~.-]{1,80}$/.test(c.demande) ? c.demande : null;
  if (!id || !demande || (c.reponse !== "oui" && c.reponse !== "non")) throw new Arret("requete_invalide");
  ctx.commande = id;
  const cout = c.cout_credits ?? null;
  if (cout !== null && (typeof cout !== "number" || !Number.isFinite(cout) || cout < 0)) throw new Arret("requete_invalide");
  const r = await modifierAtelier(env, id, (cmd, at) => {
    const routine = routineDe(cmd);
    const d = (Array.isArray(routine?.demandes) ? routine.demandes : []).find((x) => x && x.id === demande);
    if (!d) throw new Arret("demande_inconnue");
    // un accord ne vaut que pour CETTE demande et CE coût (§4.6)
    if ((d.cout_credits ?? null) !== cout) throw new Arret("cout_different");
    if (Array.isArray(d.choix) && !d.choix.includes(c.reponse)) throw new Arret("requete_invalide");
    const deja = at.accords.find((a) => a && a.demande === demande);
    if (deja) {
      if (deja.reponse === c.reponse) return { rien: true };
      throw new Arret("deja_repondu");
    }
    at.accords.push({ demande, reponse: c.reponse, cout_credits: cout, le: heureParis() });
    if (at.accords.length > ACCORDS_MAX) at.accords.splice(0, at.accords.length - ACCORDS_MAX);
    return {};
  });
  return repondre(200, { ok: true, code: r.rien ? "deja_enregistre" : "accord_enregistre", reponse: c.reponse, etiquette: r.etiquette });
}

// ------------------------------------------------------------------------------------------------ aucune réponse
async function aucuneReponse(request, env, ctx) {
  const c = await lireCorps(request);
  const id = idCommande(c.commande);
  if (!id) throw new Arret("requete_invalide");
  ctx.commande = id;
  let le;
  const r = await modifierAtelier(env, id, (cmd, at) => {
    le = heureParis();
    at.aucune_reponse = { le };
    return {};
  });
  return repondre(200, { ok: true, code: "aucune_reponse_notee", le, etiquette: r.etiquette });
}

// ------------------------------------------------------------------------------------------------ routeur Atelier
async function atelier(request, env, url, ctx) {
  const p = url.pathname;
  if ((request.method === "GET" || request.method === "HEAD") && Object.hasOwn(STATIQUES, p)) {
    ctx.journal = false; // pas une action
    return page(...STATIQUES[p]);
  }
  if (!p.startsWith("/atelier/api/")) throw new Arret("route_inconnue");
  const route = p.slice("/atelier/api/".length);
  if (!Object.hasOwn(ROUTES, route)) throw new Arret("route_inconnue");
  if (request.method !== ROUTES[route]) throw new Arret("methode_non_autorisee");
  if (route === "sante") return repondre(200, { ok: true });

  // requêtes forgées depuis un autre site : en-tête maison, Origin exacte, JSON
  if (request.headers.get("X-Atelier") !== "1") throw new Arret("origine_refusee");
  const origine = request.headers.get("Origin");
  if (request.method === "POST") {
    if (origine !== url.origin) throw new Arret("origine_refusee");
    if (!/^application\/json\b/i.test(request.headers.get("Content-Type") || "")) throw new Arret("requete_invalide");
  } else if (origine && origine !== url.origin) {
    throw new Arret("origine_refusee");
  }

  if (route === "connexion") return connexion(request, env);
  if (route === "deconnexion") return new Response(null, { status: 204, headers: { "set-cookie": COOKIE_EFFACE, "cache-control": "no-store" } });

  const session = await lireSession(env, request);
  if (!session) throw new Arret("non_connecte");
  await limiter(env, `api:${session.id}`, Number(env.API_PAR_MINUTE) || 120, 60);

  switch (route) {
    case "commandes": return commandes(env);
    case "note": return note(request, env, session, ctx);
    case "accord": return accord(request, env, ctx);
    case "aucune-reponse": return aucuneReponse(request, env, ctx);
    case "mp3/cible": {
      const c = await lireCorps(request);
      ctx.commande = idCommande(c.commande) || undefined;
      return repondre(200, await cible(env, c));
    }
    case "mp3/enregistrer": return repondre(200, await enregistrer(env, await lireCorps(request)));
    case "mp3/etat": return repondre(200, await etat(env, url.searchParams.get("ticket") || ""));
    case "passage": {
      await lireCorps(request, 1024);
      return repondre(200, await lancerPassage(env));
    }
    default: throw new Arret("route_inconnue");
  }
}

// ------------------------------------------------------------------------------------------------ point d’entrée
export default {
  async fetch(request, env) {
    const debut = Date.now();
    const url = new URL(request.url);
    const ctx = { commande: undefined, action: undefined, journal: true, alerte: undefined };
    const route = url.pathname.slice(0, 60); // jamais l’adresse complète (ticket dans ?ticket=…)
    const estPont = url.pathname.startsWith("/routine/");
    const estAtelier = url.pathname === "/atelier" || url.pathname.startsWith("/atelier/");
    let code = "ok";
    try {
      if (!estPont && !estAtelier) throw new Arret("route_inconnue");
      if (env.ATELIER_ACTIF !== "oui") {
        if (estAtelier && !url.pathname.startsWith("/atelier/api/")) { code = "atelier_coupe"; return page(PAGE_COUPEE, "text/html; charset=utf-8", 503); }
        throw new Arret("atelier_coupe");
      }
      const rep = estPont ? await pont(request, env, url, ctx) : await atelier(request, env, url, ctx);
      return rep;
    } catch (e) {
      if (e instanceof Arret) { code = e.code; return erreur(e.code, e.extra); }
      if (e instanceof ErreurShopify) { code = "shopify_indisponible"; ctx.erreur = e.code; return erreur("shopify_indisponible"); }
      code = "erreur_interne";
      ctx.erreur = String(e?.name || "Error").slice(0, 40); // jamais le message (il peut citer des données)
      return erreur("erreur_interne");
    } finally {
      if (ctx.journal) {
        journaliser({ route, action: ctx.action, code, ms: Date.now() - debut, commande: ctx.commande, metachamps: ctx.metachamps, erreur: ctx.erreur, alerte: ctx.alerte });
      }
    }
  },
};
