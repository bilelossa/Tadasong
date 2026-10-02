// Dépôt du MP3 venu de Suno (boutique/ROUTINE-CLOUD.md §3.3 écran 4, §3.4, §3.6).
//
//   POST /atelier/api/mp3/cible        { commande, chanson, version, taille }
//        → stagedUploadsCreate (FILE, nom anonyme tadasong-<12 car.>-chanson.mp3, audio/mpeg, POST, fileSize)
//        → { url, parametres, ticket } ; le navigateur envoie le fichier DIRECTEMENT au stockage de Shopify
//          (POST multipart, paramètres dans l’ordre reçu, fichier en dernier) : le Worker ne voit jamais le MP3.
//   POST /atelier/api/mp3/enregistrer  { ticket, duree_s, nom_ok, aucune_reponse, remplacer? }
//        → fileCreate, attente de READY (20 s au plus, sinon « en_cours » + nouveau ticket), puis écrit
//          tadasong.atelier → mp3[<_commande_id>] (ou <_commande_id>~2) et, si la case est cochée, aucune_reponse.
//   GET  /atelier/api/mp3/etat?ticket=… → en_cours / pret / echec (et écrit mp3[…] quand le fichier est prêt)
//
// Ticket = HMAC (clé dérivée d’ATELIER_CLE), 15 min : fixe commande, chanson, version, adresse de dépôt, nom et
// taille. Le nom d’origine du fichier n’est JAMAIS envoyé au Worker (la page compare seulement le nom au titre).
// « remplacer » (ajout facultatif au contrat §3.4) : sans lui, un 2e MP3 pour la même chanson est refusé ; avec
// lui (bouton « Remplacer » de la page), le nouveau est noté puis l’ancien fichier est supprimé (AtelierSupprimerMp3).
import { Arret, limiter, aleatoire, signerTicket, verifierTicket, heureParis, journaliser } from "./session.js";
import {
  graphql, lireCommandeAtelier, modifierAtelier, normaliserAtelier, chansonsDe, routineDe,
  M_ATELIER_CIBLE_MP3, M_ATELIER_ENREGISTRER_MP3, Q_ATELIER_ETAT_MP3, M_ATELIER_SUPPRIMER_MP3,
} from "./shopify_atelier.js";

// Réservation d’un passage de la routine sur la commande (routine.passage = { session, depuis }, §2.5, §4.8) :
// elle expire au bout de 3 h. Pendant ce temps, un MP3 déjà déposé ne peut PAS être remplacé (la routine
// est peut-être en train de s’en servir). Un 1er dépôt reste permis : le passage suivant le prendra.
export const RESERVATION_MS = 3 * 3600 * 1000;

export function passageEnCours(routine, maintenant = Date.now()) {
  const p = routine && typeof routine === "object" ? routine.passage : null;
  if (!p || typeof p !== "object") return false;
  const t = Date.parse(typeof p.depuis === "string" ? p.depuis : "");
  if (!Number.isFinite(t)) return false;
  return t <= maintenant + 10 * 60000 && maintenant - t < RESERVATION_MS;
}

/** Supprime un fichier que l’Atelier vient de créer mais ne notera pas (sinon il resterait orphelin). */
async function abandonnerFichier(env, commande, fichierId, action = "mp3_abandon") {
  try {
    const d = await graphql(env, M_ATELIER_SUPPRIMER_MP3, { fileIds: [fichierId] });
    return !d?.fileDelete?.userErrors?.length && (d?.fileDelete?.deletedFileIds || []).includes(fichierId);
  } catch (e) {
    journaliser({ niveau: "attention", action, commande, erreur: e.code || "erreur" });
    return false;
  }
}

export const MP3_MAX = 15 * 1024 * 1024; // 15 Mo
export const MP3_MIN = 100000;           // une chanson de 1 min en MP3 pèse bien plus
export const DUREE_MIN_S = 60;
export const DUREE_MAX_S = 360;
const A_FAIRE_MP3 = new Set(["suno", "doute"]); // « doute » : MP3 douteux à remplacer (§4.4 cas 5)
const GID_FICHIER = /^gid:\/\/shopify\/GenericFile\/\d{1,20}$/;

export const idCommande = (x) => (typeof x === "string" && /^\d{1,20}$/.test(x) ? x : null);
export const idChanson = (x) => (typeof x === "string" && /^[A-Za-z0-9_-]{1,64}$/.test(x) ? x : null);
export const cleMp3 = (chanson, version) => (version === 2 ? `${chanson}~2` : chanson);

function chansonAttendantMp3(cmd, chanson, version) {
  const ch = chansonsDe(cmd).find((x) => x.id === chanson);
  if (!ch) throw new Arret("chanson_inconnue");
  if (!A_FAIRE_MP3.has(ch.a_faire)) throw new Arret("mp3_pas_attendu");
  if (version === 2 && !(Number(ch.suno?.versions) >= 2 || ch.suno2)) throw new Arret("version_inconnue");
  return ch;
}

const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

// ------------------------------------------------------------------------------------------------ cible
export async function cible(env, corps) {
  const id = idCommande(corps.commande), chanson = idChanson(corps.chanson);
  const version = corps.version ?? 1;
  if (!id || !chanson) throw new Arret("requete_invalide");
  if (version !== 1 && version !== 2) throw new Arret("version_inconnue");
  if (!Number.isInteger(corps.taille) || corps.taille < MP3_MIN || corps.taille > MP3_MAX) throw new Arret("taille_invalide");
  const cmd = await lireCommandeAtelier(env, id);
  if (!cmd) throw new Arret("commande_introuvable");
  if (cmd.annulee) throw new Arret("commande_annulee");
  chansonAttendantMp3(cmd, chanson, version);
  const existant = normaliserAtelier(cmd.atelier).mp3[cleMp3(chanson, version)];
  if (existant?.fichier && passageEnCours(routineDe(cmd))) throw new Arret("passage_en_cours");
  await limiter(env, `cible:${id}:${chanson}:${version}`, Number(env.CIBLES_PAR_10_MIN) || 3, 600);
  const nom = `tadasong-${aleatoire(12)}-chanson.mp3`;
  const d = await graphql(env, M_ATELIER_CIBLE_MP3, {
    input: [{ resource: "FILE", filename: nom, mimeType: "audio/mpeg", httpMethod: "POST", fileSize: String(corps.taille) }],
  });
  const t = d?.stagedUploadsCreate?.stagedTargets?.[0];
  if (d?.stagedUploadsCreate?.userErrors?.length || !t?.url || !t?.resourceUrl) throw new Arret("shopify_refus");
  if (!/^https:\/\//.test(t.url) || !/^https:\/\//.test(t.resourceUrl)) throw new Arret("shopify_refus");
  const ticket = await signerTicket(env, { t: "mp3", o: id, c: chanson, n: version, r: t.resourceUrl, f: nom, s: corps.taille });
  return { ok: true, code: "cible_prete", url: t.url, parametres: (t.parameters || []).map((p) => ({ name: p.name, value: p.value })), ticket };
}

// ------------------------------------------------------------------------------------------------ enregistrer
/** Note le MP3 prêt dans tadasong.atelier (une seule fois par fichier), puis supprime l’ancien s’il est remplacé. */
async function noterMp3(env, tk, fichierId, node, ext) {
  if (Number(node.originalFileSize) !== tk.s) throw new Arret("taille_differente");
  if (typeof node.url !== "string" || !/^https:\/\//.test(node.url)) throw new Arret("shopify_refus");
  let ancien = null;
  const r = await modifierAtelier(env, tk.o, (cmd, at) => {
    const k = cleMp3(tk.c, tk.n);
    const e = at.mp3[k];
    if (e?.fichier === fichierId) return { rien: true }; // déjà noté (2e appel de « etat », double appui)
    // contrôles refaits sur la lecture faite JUSTE AVANT l’écriture (la routine a pu avancer entre-temps)
    chansonAttendantMp3(cmd, tk.c, tk.n);
    if (e?.fichier && !ext.x) throw new Arret("mp3_deja_depose");
    if (e?.fichier && passageEnCours(routineDe(cmd))) throw new Arret("passage_en_cours");
    ancien = e?.fichier && GID_FICHIER.test(e.fichier) ? e.fichier : null;
    const le = heureParis();
    at.mp3[k] = { fichier: fichierId, url: node.url, taille: tk.s, duree_s: Math.round(ext.d * 10) / 10, depose_le: le, nom_ok: ext.k };
    if (ext.a) at.aucune_reponse = { le };
    return {};
  });
  const rep = { ok: true, code: "mp3_recu", etat: "pret", etiquette: r.etiquette };
  if (ancien && !r.rien) rep.ancien_supprime = await abandonnerFichier(env, tk.o, ancien, "mp3_supprimer_ancien");
  return rep;
}

/**
 * noterMp3, et si l’Atelier REFUSE de noter le fichier (Arret : taille différente, MP3 déjà déposé, passage en
 * cours, chanson plus attendue…), supprime le fichier qu’il vient de créer. Pas de suppression sur une panne de
 * Shopify (on ne sait pas si l’écriture a eu lieu) ni, si le ticket resservira (« etat »), sur « occupe ».
 */
async function noterOuAbandonner(env, tk, fichierId, node, ext, garderSurOccupe) {
  try {
    return await noterMp3(env, tk, fichierId, node, ext);
  } catch (e) {
    if (e instanceof Arret && !(garderSurOccupe && e.code === "occupe")) await abandonnerFichier(env, tk.o, fichierId);
    throw e;
  }
}

async function attendrePret(env, fichierId, etatInitial) {
  const fin = Date.now() + (Number(env.MP3_ATTENTE_MS) || 20000);
  const pas = Number(env.MP3_INTERVALLE_MS) || 2000;
  let statut = etatInitial;
  while (true) {
    if (statut === "FAILED") return { etat: "echec" };
    if (Date.now() + pas > fin) return { etat: "en_cours" };
    await attendre(pas);
    const d = await graphql(env, Q_ATELIER_ETAT_MP3, { ids: [fichierId] });
    const node = d?.nodes?.[0];
    if (!node) return { etat: "echec" };
    statut = node.fileStatus;
    if (statut === "READY") return { etat: "pret", node };
  }
}

const dejaTraites = new Map(); // signature du ticket → promesse (double appui sur la même instance)

export function oublierDepots() {
  dejaTraites.clear();
}

export async function enregistrer(env, corps) {
  const v = await verifierTicket(env, corps.ticket);
  if (!v.ok) throw new Arret(v.code);
  const tk = v.ticket;
  if (tk.t !== "mp3" || tk.g !== undefined || !idCommande(tk.o) || !idChanson(tk.c)) throw new Arret("ticket_invalide");
  const d = corps.duree_s;
  if (typeof d !== "number" || !Number.isFinite(d) || d < DUREE_MIN_S || d > DUREE_MAX_S) throw new Arret("duree_invalide");
  if (typeof corps.nom_ok !== "boolean") throw new Arret("requete_invalide");
  const aucune = corps.aucune_reponse ?? false, remplacer = corps.remplacer ?? false;
  if (typeof aucune !== "boolean" || typeof remplacer !== "boolean") throw new Arret("requete_invalide");
  const ext = { d, k: corps.nom_ok, a: aucune, x: remplacer };

  const signature = corps.ticket.split(".")[1];
  if (dejaTraites.has(signature)) return dejaTraites.get(signature);
  if (dejaTraites.size > 200) dejaTraites.clear();
  const travail = (async () => {
    const cmd = await lireCommandeAtelier(env, tk.o);
    if (!cmd) throw new Arret("commande_introuvable");
    if (cmd.annulee) throw new Arret("commande_annulee");
    chansonAttendantMp3(cmd, tk.c, tk.n);
    const existant = normaliserAtelier(cmd.atelier).mp3[cleMp3(tk.c, tk.n)];
    if (existant?.fichier && !remplacer) throw new Arret("mp3_deja_depose");
    if (existant?.fichier && passageEnCours(routineDe(cmd))) throw new Arret("passage_en_cours");

    const r = await graphql(env, M_ATELIER_ENREGISTRER_MP3, { files: [{ originalSource: tk.r, contentType: "FILE", filename: tk.f }] });
    const f = r?.fileCreate?.files?.[0];
    if (r?.fileCreate?.userErrors?.length || !f || !GID_FICHIER.test(f.id || "")) throw new Arret("shopify_refus");
    const p = f.fileStatus === "READY" ? { etat: "pret", node: f } : await attendrePret(env, f.id, f.fileStatus);
    // un nouvel essai de « enregistrer » recrée un fichier : celui-ci peut donc être supprimé sur tout refus
    if (p.etat === "pret") return noterOuAbandonner(env, tk, f.id, p.node, ext, false);
    if (p.etat === "echec") {
      await abandonnerFichier(env, tk.o, f.id);
      throw new Arret("mp3_echec", { etat: "echec" });
    }
    const { v: _v, e: _e, ...reste } = tk;
    const suite = await signerTicket(env, { ...reste, g: f.id, d: ext.d, k: ext.k, a: ext.a, x: ext.x }, 30 * 60);
    return { ok: true, code: "mp3_en_cours", etat: "en_cours", ticket: suite };
  })();
  dejaTraites.set(signature, travail);
  // une erreur passagère (Shopify, conflit) ne doit pas bloquer un nouvel essai
  travail.catch(() => dejaTraites.delete(signature));
  return travail;
}

// ------------------------------------------------------------------------------------------------ etat
export async function etat(env, ticket) {
  const v = await verifierTicket(env, ticket);
  if (!v.ok) throw new Arret(v.code);
  const tk = v.ticket;
  if (tk.t !== "mp3" || typeof tk.g !== "string" || !GID_FICHIER.test(tk.g) || !idCommande(tk.o)) throw new Arret("ticket_invalide");
  const d = await graphql(env, Q_ATELIER_ETAT_MP3, { ids: [tk.g] });
  const node = d?.nodes?.[0];
  if (!node) throw new Arret("mp3_echec", { etat: "echec" });
  if (node.fileStatus === "FAILED") {
    await abandonnerFichier(env, tk.o, tk.g);
    throw new Arret("mp3_echec", { etat: "echec" });
  }
  if (node.fileStatus === "READY") return noterOuAbandonner(env, tk, tk.g, node, { d: tk.d, k: tk.k, a: tk.a, x: tk.x }, true);
  return { ok: true, code: "mp3_en_cours", etat: "en_cours" };
}
