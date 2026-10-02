// Bouton « Lancer la suite maintenant » (boutique/ROUTINE-CLOUD.md §1.3, §3.4) : appelle l’API « /fire » de la
// routine cloud (https://code.claude.com/docs/en/routines, « Trigger a routine », lu le 02/10/2026).
//
//   POST <ROUTINE_DECLENCHEUR_URL>      (https://api.anthropic.com/v1/claude_code/routines/trig_…/fire)
//   Authorization: Bearer <ROUTINE_DECLENCHEUR_JETON>   (secret du Worker, jeton propre à cette routine)
//   anthropic-beta: experimental-cc-routine-2026-04-01 ; anthropic-version: 2023-06-01
//   { "text": "Passage demandé depuis l’Atelier" }
//   → { "type": "routine_fire", "claude_code_session_id": "…", "claude_code_session_url": "https://claude.ai/code/…" }
//
// Le texte arrive dans la routine entouré d’un bloc <routine-fire-payload> (donnée, jamais consigne) : le prompt de
// la routine s’en sert seulement pour savoir que le passage est voulu (garde-fou horaire, §8.2).
// Un appel par 10 minutes au plus (mémoire de l’instance ; la routine se protège aussi elle-même : réservations §4.8).
import { Arret } from "./session.js";

export const TEXTE_PASSAGE = "Passage demandé depuis l’Atelier";
export const BETA_DEFAUT = "experimental-cc-routine-2026-04-01";
const INTERVALLE_MS = 10 * 60 * 1000;
// Le jeton ne part QUE vers l’API des routines d’Anthropic (une variable mal saisie ne peut pas l’envoyer
// ailleurs). 127.0.0.1 : faux serveur des tests seulement (injoignable depuis Cloudflare).
const ADRESSE = /^(?:https:\/\/api\.anthropic\.com|http:\/\/127\.0\.0\.1:\d{1,5})\/v1\/claude_code\/routines\/trig_[A-Za-z0-9]{1,64}\/fire$/;

let dernierAppel = 0;

export function oublierDernierAppel() {
  dernierAppel = 0;
}

export async function lancerPassage(env) {
  const url = String(env.ROUTINE_DECLENCHEUR_URL || "");
  const jeton = String(env.ROUTINE_DECLENCHEUR_JETON || "");
  if (!url || !jeton || !ADRESSE.test(url) || /\s/.test(jeton)) throw new Arret("non_configure");
  const t = Date.now();
  if (t - dernierAppel < INTERVALLE_MS) {
    throw new Arret("trop_tot", { attendre_min: Math.ceil((INTERVALLE_MS - (t - dernierAppel)) / 60000) });
  }
  dernierAppel = t; // posé AVANT l’appel : deux appuis rapprochés ne lancent pas deux passages
  let rep;
  try {
    rep = await fetch(url, {
      method: "POST",
      headers: {
        authorization: `Bearer ${jeton}`,
        "anthropic-beta": env.ROUTINE_DECLENCHEUR_BETA || BETA_DEFAUT,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
      },
      body: JSON.stringify({ text: TEXTE_PASSAGE }),
      signal: AbortSignal.timeout(15000),
    });
  } catch (e) {
    dernierAppel = 0;
    throw new Arret("declencheur_indisponible");
  }
  if (rep.status === 429) throw new Arret("trop_tot");
  if (rep.status === 401 || rep.status === 403 || rep.status === 404) { dernierAppel = 0; throw new Arret("declencheur_refuse", { statut: rep.status }); }
  if (!rep.ok) { dernierAppel = 0; throw new Arret("declencheur_indisponible", { statut: rep.status }); }
  const d = await rep.json().catch(() => ({}));
  const session = typeof d.claude_code_session_url === "string" && /^https:\/\/claude\.ai\/[A-Za-z0-9_/?=&.-]{1,300}$/.test(d.claude_code_session_url)
    ? d.claude_code_session_url : null;
  return { ok: true, code: "passage_lance", session_url: session };
}
