// Pont de la routine cloud (boutique/ROUTINE-CLOUD.md §3.5, contrat figé).
//
//   GET  /routine/v1/sante   → { ok: true, v: 1 } ; 401 sans clé valide
//   POST /routine/v1/lire    { requete, apres, leger } → réponse BRUTE de Shopify (RoutineLire, 10 par page, ou
//                             RoutineLireLeger, 50 par page), avec shop.id, relayée sans être lue
//   POST /routine/v1/ecrire  { metafields: [MetafieldsSetInput, …] } (5 au plus, 400 000 octets au plus)
//                             → réponse BRUTE de RoutineEcrire, après contrôle de la liste blanche
//
// Authentification : « Authorization: Bearer <ROUTINE_CLE> ». Dans le cloud, cet en-tête est AJOUTÉ par le proxy
// d’Anthropic (API credential « Pont Atelier ») : Claude ne voit jamais la clé. Pas de cookie, pas de CORS.
// Jamais d’étiquettes, de fichiers, de pages ni d’exécution de commande par le pont (ça reste au connecteur).
import { Arret, repondre, limiter, lireCorps, cleAcceptee, cleSolide, MOTIF_ROUTINE } from "./session.js";
import { relayer, Q_ROUTINE_LIRE, Q_ROUTINE_LIRE_LEGER, M_ROUTINE_ECRIRE } from "./shopify_atelier.js";

export const PONT_MAX_OCTETS = 400000;
export const PONT_MAX_METACHAMPS = 5;
export const PONT_REQUETES_PAR_MINUTE = 120;

// Liste blanche figée (§3.5) : clé → [type, compareDigest obligatoire, plafond en octets (§2.3)]
const DOSSIERS = ["dossier", ...Array.from({ length: 8 }, (_, i) => `dossier_${i + 2}`)];
export const CLES_COMMANDE = {
  ...Object.fromEntries(DOSSIERS.map((k) => [k, ["json", true, 120000]])),
  routine: ["json", true, 16000],
  paroles: ["json", true, 120000],
  paroles_journal: ["multi_line_text_field", true, 64000],
  fin_fenetre: ["single_line_text_field", false, 100],
};
export const CLES_BOUTIQUE = { passage: ["json", false, 16000] };
const CHAMPS = new Set(["ownerId", "namespace", "key", "type", "value", "compareDigest"]);
const ENC = new TextEncoder();

/** Contrôle une écriture ; → la liste nettoyée (seulement les champs permis), ou Arret. */
export function controlerEcriture(metafields) {
  if (!Array.isArray(metafields) || metafields.length < 1 || metafields.length > PONT_MAX_METACHAMPS) throw new Arret("requete_invalide", { detail: "metafields : 1 à 5 éléments" });
  return metafields.map((m, i) => {
    if (!m || typeof m !== "object" || Array.isArray(m)) throw new Arret("requete_invalide", { detail: `metafields[${i}]` });
    for (const k of Object.keys(m)) if (!CHAMPS.has(k)) throw new Arret("requete_invalide", { detail: `metafields[${i}].${k.slice(0, 30)} non permis` });
    const { ownerId, namespace, key, type, value } = m;
    let regle;
    if (typeof ownerId === "string" && /^gid:\/\/shopify\/Order\/\d{1,20}$/.test(ownerId)) regle = Object.hasOwn(CLES_COMMANDE, key) ? CLES_COMMANDE[key] : null;
    else if (typeof ownerId === "string" && /^gid:\/\/shopify\/Shop\/\d{1,20}$/.test(ownerId)) regle = Object.hasOwn(CLES_BOUTIQUE, key) ? CLES_BOUTIQUE[key] : null;
    else throw new Arret("cle_interdite", { detail: `metafields[${i}].ownerId` });
    if (namespace !== "tadasong") throw new Arret("cle_interdite", { detail: `metafields[${i}].namespace` });
    if (!regle) throw new Arret("cle_interdite", { detail: `metafields[${i}].key` });
    const [typeAttendu, digestObligatoire, plafond] = regle;
    if (type !== typeAttendu) throw new Arret("cle_interdite", { detail: `metafields[${i}].type (attendu : ${typeAttendu})` });
    if (typeof value !== "string") throw new Arret("requete_invalide", { detail: `metafields[${i}].value` });
    const aDigest = Object.hasOwn(m, "compareDigest");
    if (digestObligatoire && !aDigest) throw new Arret("requete_invalide", { detail: `metafields[${i}].compareDigest obligatoire (null pour une création)` });
    if (aDigest && m.compareDigest !== null && (typeof m.compareDigest !== "string" || m.compareDigest.length > 200)) throw new Arret("requete_invalide", { detail: `metafields[${i}].compareDigest` });
    if (value.length > plafond || ENC.encode(value).length > plafond) throw new Arret("trop_grand", { detail: `metafields[${i}] : ${key} dépasse ${plafond} octets` });
    const propre = { ownerId, namespace, key, type, value };
    if (aDigest) propre.compareDigest = m.compareDigest;
    return propre;
  });
}

function relais(texte) {
  return repondre(200, texte);
}

export async function pont(request, env, url, contexte) {
  const auth = request.headers.get("Authorization") || "";
  const m = /^Bearer\s+(\S+)$/.exec(auth);
  if (!m) throw new Arret("cle_absente");
  if (!(await cleAcceptee(m[1], env.ROUTINE_CLE, MOTIF_ROUTINE))) {
    if (!cleSolide(env.ROUTINE_CLE, MOTIF_ROUTINE)) contexte.alerte = "routine_cle_non_configuree";
    throw new Arret("cle_invalide");
  }
  await limiter(env, "pont", Number(env.PONT_REQUETES_PAR_MINUTE) || PONT_REQUETES_PAR_MINUTE, 60);

  const chemin = url.pathname;
  if (chemin === "/routine/v1/sante") {
    if (request.method !== "GET") throw new Arret("methode_non_autorisee");
    return repondre(200, { ok: true, v: 1 });
  }
  if (chemin === "/routine/v1/lire") {
    if (request.method !== "POST") throw new Arret("methode_non_autorisee");
    const c = await lireCorps(request, 4096);
    const { requete, apres = null, leger = false } = c;
    if (typeof requete !== "string" || !requete.trim() || requete.length > 1000 || /[\u0000-\u001f]/.test(requete)) throw new Arret("requete_invalide", { detail: "requete" });
    if (apres !== null && (typeof apres !== "string" || apres.length > 1000 || !/^[A-Za-z0-9+/=_-]+$/.test(apres))) throw new Arret("requete_invalide", { detail: "apres" });
    if (typeof leger !== "boolean") throw new Arret("requete_invalide", { detail: "leger" });
    contexte.action = leger ? "lire_leger" : "lire";
    return relais(await relayer(env, leger ? Q_ROUTINE_LIRE_LEGER : Q_ROUTINE_LIRE, { q: requete, after: apres }));
  }
  if (chemin === "/routine/v1/ecrire") {
    if (request.method !== "POST") throw new Arret("methode_non_autorisee");
    const c = await lireCorps(request, PONT_MAX_OCTETS, "trop_grand");
    const metafields = controlerEcriture(c.metafields);
    contexte.action = "ecrire";
    contexte.metachamps = metafields.length;
    contexte.commande = [...new Set(metafields.filter((x) => x.ownerId.includes("/Order/")).map((x) => x.ownerId.split("/").pop()))].join(",") || undefined;
    return relais(await relayer(env, M_ROUTINE_ECRIRE, { metafields }));
  }
  throw new Arret("route_inconnue");
}

