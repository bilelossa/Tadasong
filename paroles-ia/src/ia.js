// Appel à l’API Messages d’Anthropic (SDK officiel @anthropic-ai/sdk, compatible Cloudflare Workers).
// Le modèle se règle dans wrangler.toml (MODELE_IA). La requête est construite selon le modèle :
//  - Claude Sonnet 5.5 (défaut) et Claude Opus 5.5 : réflexion adaptative (jamais « disabled », refusé en 400),
//    niveau d’effort EFFORT_IA (défaut « low » : réponse en quelques secondes) ;
//  - Claude Haiku 4.5 : pas de paramètre d’effort (refusé par ce modèle).
// Sortie JSON imposée (output_config.format json_schema). Pas de temperature, pas de « prefill ».
// max_tokens = 3000 par défaut (IA_MAX_TOKENS) : borne le coût d’un appel (≈ 0,037 $ au pire avec Sonnet 5.5).
// Repli serveur en cas de refus (fallbacks: "default", en-tête bêta server-side-fallback-2026-07-01) sur les
// modèles qui l’acceptent, désactivable avec REPLI_REFUS = "non".
import Anthropic from "@anthropic-ai/sdk";
import { INVITE_SYSTEME, SCHEMA_REPONSE } from "./invite.js";

export const MODELE_DEFAUT = "claude-sonnet-5-5";
export const MAX_TOKENS_DEFAUT = 3000; // réflexion comprise ; une réponse (paroles complètes en JSON) fait ≈ 700 jetons
const AVEC_REPLI = new Set(["claude-sonnet-5-5", "claude-opus-5-5", "claude-opus-5", "claude-fable-5-1"]);
const DECISIONS = new Set(SCHEMA_REPONSE.properties.decision.enum);
// Pannes passagères : la demande n’est pas comptée au client, il peut réessayer ou valider.
export const PASSAGERES = new Set(["delai", "reseau", "surcharge", "panne"]);

/** systeme : invite de la langue de la chanson (invite.js inviteSysteme) ; par défaut l’invite française d’origine. */
export function construireRequete(env, message, systeme = INVITE_SYSTEME) {
  const model = env.MODELE_IA || MODELE_DEFAUT;
  const req = {
    model,
    max_tokens: Number(env.IA_MAX_TOKENS) || MAX_TOKENS_DEFAUT,
    system: systeme || INVITE_SYSTEME,
    messages: [{ role: "user", content: message }],
    output_config: { format: { type: "json_schema", schema: SCHEMA_REPONSE } },
  };
  if (!model.startsWith("claude-haiku")) req.output_config.effort = env.EFFORT_IA || "low";
  const repli = (env.REPLI_REFUS || "default") === "default" && AVEC_REPLI.has(model);
  return { req, repli };
}

/** Catégorie d’erreur (pour les journaux et la reprise à la main), sans jamais garder le contenu. */
export function categorieErreur(e) {
  if (e instanceof Anthropic.APIConnectionTimeoutError) return "delai";
  if (e instanceof Anthropic.APIConnectionError) return "reseau";
  if (e instanceof Anthropic.AuthenticationError || e instanceof Anthropic.PermissionDeniedError) return "cle";
  if (e instanceof Anthropic.RateLimitError) return "surcharge";
  if (e instanceof Anthropic.BadRequestError) return /usage limit/i.test(e.message || "") ? "plafond" : "requete";
  if (e instanceof Anthropic.InternalServerError) return e.type === "overloaded_error" || e.status === 529 ? "surcharge" : "panne";
  if (e instanceof Anthropic.APIError) return e.status >= 500 ? "panne" : `http_${e.status ?? "?"}`;
  return "inconnue";
}

// Un seul client par instance du Worker (moins de calcul à chaque requête). Pas de nouvel essai caché dans le SDK :
// le Worker décide lui-même, dans son budget de temps (index.js, travaillerIA).
let clientEnMemoire = null;
function client(env) {
  const cle = `${env.ANTHROPIC_API_KEY}|${env.ANTHROPIC_URL_BASE || ""}`;
  if (!clientEnMemoire || clientEnMemoire.cle !== cle) {
    clientEnMemoire = {
      cle,
      c: new Anthropic({ apiKey: env.ANTHROPIC_API_KEY, baseURL: env.ANTHROPIC_URL_BASE || undefined, maxRetries: 0 }),
    };
  }
  return clientEnMemoire.c;
}

/**
 * Un appel, dans le délai donné (ms). → { type: "reponse", donnees, usage, modele, facturable: true }
 *   | { type: "refus" | "invalide", …, facturable: true } | { type: "indisponible", categorie, facturable }
 * facturable : l’appel a pu coûter (réponse reçue, ou délai dépassé alors qu’Anthropic travaillait peut-être).
 */
export async function appelerIA(env, message, delaiMs, systeme = INVITE_SYSTEME) {
  if (!env.ANTHROPIC_API_KEY) return { type: "indisponible", categorie: "cle_absente", facturable: false };
  const { req, repli } = construireRequete(env, message, systeme);
  const options = { timeout: Math.max(1000, Number(delaiMs) || Number(env.IA_DELAI_MS) || 25000), maxRetries: 0 };
  let rep;
  try {
    const c = client(env);
    rep = repli
      ? await c.beta.messages.create({ ...req, betas: ["server-side-fallback-2026-07-01"], fallbacks: "default" }, options)
      : await c.messages.create(req, options);
  } catch (e) {
    const categorie = categorieErreur(e);
    return { type: "indisponible", categorie, facturable: categorie === "delai" };
  }
  const usage = { entree: rep.usage?.input_tokens || 0, sortie: rep.usage?.output_tokens || 0 };
  if (rep.stop_reason === "refusal") return { type: "refus", usage, categorie: rep.stop_details?.category || null, facturable: true };
  if (rep.stop_reason === "max_tokens") return { type: "invalide", raison: "max_tokens", usage, facturable: true };
  const texte = (rep.content || []).filter((b) => b.type === "text").map((b) => b.text).join("");
  let d;
  try {
    d = JSON.parse(texte);
  } catch {
    return { type: "invalide", raison: "json", usage, facturable: true };
  }
  const chaines = ["titre", "prenom_chante", "paroles", "resume", "message_client"];
  if (!d || typeof d !== "object" || !DECISIONS.has(d.decision) || chaines.some((k) => typeof d[k] !== "string")
    || !Array.isArray(d.ecarts_questionnaire) || d.ecarts_questionnaire.some((x) => typeof x !== "string")) {
    return { type: "invalide", raison: "schema", usage, facturable: true };
  }
  return { type: "reponse", donnees: d, usage, modele: rep.model || req.model, facturable: true };
}

/** Coût estimé en dollars (prix publics au 01/10/2026, par million de jetons : entrée / sortie). */
const PRIX = { "claude-sonnet-5-5": [2, 10], "claude-opus-5-5": [4, 20], "claude-haiku-4-5": [1, 5], "claude-haiku-4-5-20251001": [1, 5] };
export function coutEstime(modele, usage) {
  const [e, s] = PRIX[modele] || PRIX[MODELE_DEFAUT];
  return (usage.entree * e + usage.sortie * s) / 1e6;
}

// Préchauffage au chargement (portée globale, aucun appel réseau) : le code du SDK est compilé avant la 1re requête.
try {
  new Anthropic({ apiKey: "prechauffage", baseURL: "http://127.0.0.1:9", maxRetries: 0 });
  construireRequete({}, "x");
} catch { /* jamais bloquant */ }
