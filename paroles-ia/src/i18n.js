// Langues de l’espace paroles : textes montrés au CLIENT (erreurs, messages, lancement, fil, libellés de sections).
// Le français est la langue principale : ses textes sont EXACTEMENT ceux d’avant (non-régression). Anglais : UNE
// version neutre (orthographe américaine, mots valables US/UK/CA/AU/IE). Espagnol : UNE version neutre, en tutoyant
// (« tú », jamais « vosotros » ni « ustedes »). Le journal (lu par la personne et par Claude) et tout ce qui part vers
// l’IA restent en français : ils ne passent pas par ce module.
//
// Langue du client (messages) : chanson.langue_client du métachamp, sinon brief_ia.langue, sinon l’en-tête
// « X-Tadasong-Langue » envoyé par la page, sinon « fr ». Langue des paroles (IA, contrôle, typographie) :
// brief_ia.langue (ou regles.langue), sinon chanson.langue_client, sinon « fr » (les commandes d’avant sont françaises).

export const LANGUES = ["fr", "en", "es"];
export const NOMS_LANGUES = { fr: "français", en: "anglais", es: "espagnol" };

/** « fr », « EN », « en-US », « es_MX » → code à 2 lettres s’il est pris en charge, sinon null. */
export function langueOuNull(x) {
  const t = String(x ?? "").trim().toLowerCase();
  if (!t) return null;
  const l = t.split(/[-_\s]/)[0].slice(0, 2);
  return LANGUES.includes(l) ? l : null;
}

export const normaliserLangue = (x, defaut = "fr") => langueOuNull(x) || defaut;

/** Langue des messages au client pour cette chanson (voir en tête). */
export function langueClient(ch, entete = null) {
  return langueOuNull(ch?.langue_client) || langueOuNull(ch?.brief_ia?.langue) || langueOuNull(entete) || "fr";
}

/** Langue des paroles de cette chanson (IA, contrôle, typographie). */
export function langueParoles(ch) {
  const b = ch?.brief_ia;
  return langueOuNull(b?.langue) || langueOuNull(b?.regles?.langue) || langueOuNull(ch?.langue_client) || "fr";
}

/** En-tête « X-Tadasong-Langue » de la page (fr | en | es), ou null. */
export function langueEntete(request) {
  try { return langueOuNull(request?.headers?.get("X-Tadasong-Langue")); } catch { return null; }
}

// Pluriels : Intl.PluralRules (« one » en français pour 0 et 1, en anglais et en espagnol pour 1 seulement).
const REGLES_PLURIEL = new Map();
export function pluriel(langue, n) {
  const l = normaliserLangue(langue);
  if (!REGLES_PLURIEL.has(l)) REGLES_PLURIEL.set(l, new Intl.PluralRules(l));
  return REGLES_PLURIEL.get(l).select(n);
}
const un = (langue, n) => pluriel(langue, n) === "one";

// Libellés des sections montrés sur la page (mêmes motifs que etat.js SECTIONS, même ordre que pipeline/langues.py
// LIBELLES_SECTIONS) : pré-refrain, post-refrain, dernier refrain, refrain, couplet, pont, final, intro.
export const LIBELLES_SECTIONS = {
  fr: ["Pré-refrain", "Refrain", "Dernier refrain", "Refrain", "Couplet", "Pont", "Final", "Intro"],
  en: ["Pre-Chorus", "Chorus", "Final Chorus", "Chorus", "Verse", "Bridge", "Outro", "Intro"],
  es: ["Pre-estribillo", "Estribillo", "Estribillo final", "Estribillo", "Estrofa", "Puente", "Final", "Intro"],
};

// Codes HTTP des erreurs (les textes sont plus bas, par langue).
export const STATUTS_ERREUR = {
  lien_absent: 401, lien_invalide: 401, lien_expire: 410, commande_introuvable: 404, paroles_introuvables: 404,
  commande_annulee: 410, creation_lancee: 409, deja_valide: 409, version_perimee: 409, modif_en_cours: 409,
  a_revoir: 409, verrou_perdu: 409, occupe: 409, demande_vide: 400, demande_trop_longue: 400, requete_invalide: 400,
  version_inconnue: 400, trop_rapide: 429, trop_de_requetes: 429, retours_max: 409, service_indisponible: 503,
  origine_refusee: 403, methode_non_autorisee: 405, route_inconnue: 404, erreur_interne: 500,
};

const TEXTES = { fr: {}, en: {}, es: {} };

/** Texte au client : texte(langue, "erreurs.lien_absent") ou texte(langue, "messages.version", 2). Repli : français. */
export function texte(langue, chemin, ...args) {
  const [groupe, cle] = chemin.split(".");
  const l = normaliserLangue(langue);
  let v = TEXTES[l]?.[groupe]?.[cle];
  if (v === undefined) v = TEXTES.fr[groupe]?.[cle];
  return typeof v === "function" ? v(...args) : v;
}

/** [statut, message] d’une erreur dans la langue donnée (erreur_interne si le code est inconnu). */
export function erreurTexte(code, langue = "fr") {
  const c = Object.hasOwn(STATUTS_ERREUR, code) ? code : "erreur_interne";
  return [STATUTS_ERREUR[c], texte(langue, `erreurs.${c}`)];
}

/** Tous les textes d’une langue (tests : mêmes clés dans les 3 langues). */
export const textesDe = (langue) => TEXTES[normaliserLangue(langue)];

export { TEXTES, un as estSingulier };

// ------------------------------------------------------------------------------------------------ français
// EXACTEMENT les textes d’avant (src/index.js ERREURS / MESSAGES, src/etat.js MESSAGES / LANCEMENT / fil).
TEXTES.fr = {
  erreurs: {
    lien_absent: "Ce lien est incomplet. Ouvrez le lien reçu dans l’email des paroles, ou répondez simplement à cet email : nous vous aidons.",
    lien_invalide: "Ce lien n’est pas valide. Ouvrez le lien reçu dans l’email des paroles, ou répondez simplement à cet email : nous vous aidons.",
    lien_expire: "Ce lien a expiré. Répondez simplement à l’email des paroles : nous vous répondons rapidement.",
    commande_introuvable: "Nous ne retrouvons pas cette commande. Répondez à l’email des paroles : nous vous aidons.",
    paroles_introuvables: "Vos paroles ne sont pas encore disponibles ici. Elles arrivent par email : répondez-y si besoin.",
    commande_annulee: "Cette commande a été annulée.",
    creation_lancee: "La création de votre chanson a déjà commencé : les paroles ne peuvent plus être modifiées ici. Une remarque ? Répondez simplement à l’email des paroles.",
    deja_valide: "Ces paroles sont déjà validées : la création de votre chanson est prévue. Une remarque ? Répondez à l’email des paroles.",
    version_perimee: "Une nouvelle version de vos paroles vient d’arriver : la page affiche maintenant la dernière version.",
    modif_en_cours: "Votre demande précédente est en cours : la nouvelle version arrive dans quelques secondes.",
    a_revoir: "Notre équipe reprend vos paroles à la main : vous recevrez la nouvelle version par email très vite.",
    verrou_perdu: "Votre demande a pris trop de temps. Rechargez la page et renvoyez-la si besoin.",
    occupe: "Plusieurs actions ont eu lieu en même temps. Rechargez la page, puis réessayez.",
    demande_vide: "Écrivez ce que vous souhaitez changer (une phrase suffit).",
    demande_trop_longue: "Votre message est trop long : 500 caractères maximum. Vous pouvez aussi répondre à l’email des paroles.",
    requete_invalide: "Requête incomplète. Rechargez la page, puis réessayez.",
    version_inconnue: "Cette version n’existe pas. Rechargez la page.",
    trop_rapide: "Une demande à la fois : attendez quelques secondes avant d’en envoyer une nouvelle.",
    trop_de_requetes: "Trop de requêtes en peu de temps. Attendez une minute, puis rechargez la page.",
    retours_max: "Vous êtes déjà revenu plusieurs fois à une version précédente : validez la version qui vous plaît, ou dites-nous ce qu’il faut changer.",
    service_indisponible: "Le service est momentanément indisponible. Réessayez dans quelques minutes ; si cela continue, répondez simplement à l’email des paroles.",
    origine_refusee: "Accès refusé.",
    methode_non_autorisee: "Méthode non autorisée.",
    route_inconnue: "Adresse inconnue.",
    erreur_interne: "Une erreur est survenue de notre côté. Réessayez dans quelques minutes, ou répondez à l’email des paroles.",
  },
  messages: {
    version: (n) => `Voici la nouvelle version : les changements sont surlignés. Si tout vous plaît, validez-la ; sinon, dites-nous ce qu’il faut encore changer${n > 0 ? ` (encore ${n} retouche${un("fr", n) ? "" : "s"} automatique${un("fr", n) ? "" : "s"})` : " (notre équipe prendra le relais pour la suite)"}.`,
    aucun_changement: "Si tout vous plaît, cliquez sur « C’est parfait » pour lancer la création de votre chanson.",
    question_defaut: "Pouvez-vous préciser ce que vous souhaitez changer (le vers, le mot, ce qu’il faut dire à la place) ?",
    hors_sujet: "Nous ne pouvons pas traiter cette demande automatiquement. Notre équipe la lit et vous répond par email très vite.",
    reprise_humaine: "Cette demande doit être traitée par notre équipe : elle lui est transmise, et nous vous répondons par email très vite.",
    ia_indisponible: "Notre assistant d’écriture est momentanément indisponible. Pas d’inquiétude : votre demande est bien enregistrée et notre équipe s’en occupe à la main. Vous recevrez vos nouvelles paroles par email.",
    ia_temporaire: "Notre assistant d’écriture ne répond pas pour le moment. Pas d’inquiétude : cette demande n’est pas comptée. Réessayez dans quelques minutes, ou validez vos paroles si elles vous conviennent.",
    taille: "Votre demande est transmise à notre équipe, qui reprend vos paroles à la main et vous répond par email très vite.",
    controle: "Votre demande mérite un peu plus de soin : notre équipe reprend vos paroles à la main et vous envoie la nouvelle version par email très vite.",
    limite: "Vous avez utilisé vos retouches automatiques. Votre demande est transmise à notre équipe, qui vous répond par email très vite.",
    validees: "Merci ! Vos paroles sont validées : la création de votre chanson démarre au prochain passage de notre équipe.",
    validees_apres_demande: "Merci ! Vos paroles sont validées telles quelles : la création de votre chanson démarre au prochain passage de notre équipe, qui a aussi reçu votre demande.",
    revenir: (n) => `C’est noté : la version ${n} est de retour. Validez-la si tout vous plaît.`,
    resume_defaut: "Voici la nouvelle version de vos paroles.",
  },
  vue: {
    en_attente: "Lisez vos paroles. Si tout vous plaît, validez-les : la création de la chanson démarre au prochain passage de notre équipe. Sinon, dites-nous quoi changer.",
    modif_en_cours: "Nous réécrivons vos paroles… cela prend quelques secondes.",
    validees: "Merci ! Vos paroles sont validées : la création de votre chanson démarre au prochain passage de notre équipe (9 h ou 19 h).",
    a_revoir: "Votre demande a bien été transmise à notre équipe. Nous reprenons vos paroles à la main et vous écrivons par email très vite.",
    fermee: "La création de votre chanson a commencé : les paroles ne peuvent plus être modifiées ici. Une remarque ? Répondez simplement à l’email des paroles.",
    ferme: "La création de votre chanson a commencé : les paroles ne peuvent plus être modifiées ici. Une remarque ? Répondez simplement à l’email des paroles.",
    ferme_express: "Commande express : la création de votre chanson est déjà lancée. Une erreur ? Répondez tout de suite à l’email des paroles : nous corrigeons avant la livraison.",
  },
  lancement: {
    tacite: (n) => `Sans nouvelles de votre part, la création de votre chanson a commencé avec la version ${n}, comme annoncé dans l’email.`,
    email: (n) => `Merci pour votre réponse par email : la création de votre chanson a commencé avec la version ${n}.`,
    express: (n) => `Commande express : la création de votre chanson a commencé avec la version ${n}.`,
  },
  fil: {
    tadasong: "Voici les paroles de votre chanson.",
    humain: "Notre équipe a préparé une nouvelle version de vos paroles.",
    retour: (src) => `Retour à la version ${src}.`,
    ia_defaut: "Voici la nouvelle version.",
    interrompue: "Cette demande a été interrompue. Vous pouvez la renvoyer.",
    validation: (v) => `Paroles validées (version ${v}).`,
  },
};

// ------------------------------------------------------------------------------------------------ anglais (neutre)
// Orthographe américaine, mots valables aux États-Unis, au Royaume-Uni, au Canada, en Australie et en Irlande.
// « au prochain passage de notre équipe (9 h ou 19 h) » → « at our studio’s next session » (pas d’heure de Paris).
TEXTES.en = {
  erreurs: {
    lien_absent: "This link is incomplete. Open the link in your lyrics email, or simply reply to that email: we’re here to help.",
    lien_invalide: "This link isn’t valid. Open the link in your lyrics email, or simply reply to that email: we’re here to help.",
    lien_expire: "This link has expired. Simply reply to your lyrics email: we’ll get back to you quickly.",
    commande_introuvable: "We can’t find this order. Reply to your lyrics email: we’re here to help.",
    paroles_introuvables: "Your lyrics aren’t available here yet. They’re on their way by email: reply to it if you need anything.",
    commande_annulee: "This order has been canceled.",
    creation_lancee: "We’ve already started creating your song, so the lyrics can no longer be changed here. A comment? Simply reply to your lyrics email.",
    deja_valide: "These lyrics are already approved: your song is scheduled for creation. A comment? Reply to your lyrics email.",
    version_perimee: "A new version of your lyrics just arrived: the page now shows the latest version.",
    modif_en_cours: "Your previous request is in progress: the new version will arrive in a few seconds.",
    a_revoir: "Our team is reworking your lyrics by hand: you’ll receive the new version by email very soon.",
    verrou_perdu: "Your request took too long. Reload the page and send it again if needed.",
    occupe: "Several actions happened at the same time. Reload the page, then try again.",
    demande_vide: "Write what you’d like to change (one sentence is enough).",
    demande_trop_longue: "Your message is too long: 500 characters maximum. You can also reply to your lyrics email.",
    requete_invalide: "Incomplete request. Reload the page, then try again.",
    version_inconnue: "This version doesn’t exist. Reload the page.",
    trop_rapide: "One request at a time: wait a few seconds before sending a new one.",
    trop_de_requetes: "Too many requests in a short time. Wait a minute, then reload the page.",
    retours_max: "You’ve already gone back to a previous version several times: approve the version you like, or tell us what to change.",
    service_indisponible: "The service is temporarily unavailable. Try again in a few minutes; if it keeps happening, simply reply to your lyrics email.",
    origine_refusee: "Access denied.",
    methode_non_autorisee: "Method not allowed.",
    route_inconnue: "Unknown address.",
    erreur_interne: "Something went wrong on our side. Try again in a few minutes, or reply to your lyrics email.",
  },
  messages: {
    version: (n) => `Here’s the new version: the changes are highlighted. If you’re happy with everything, approve it; if not, tell us what still needs changing${n > 0 ? ` (${n} automatic edit${un("en", n) ? "" : "s"} left)` : " (our team will take it from here)"}.`,
    aucun_changement: "If you’re happy with everything, choose “It’s perfect” to start creating your song.",
    question_defaut: "Could you tell us exactly what you’d like to change (the line, the word, what to say instead)?",
    hors_sujet: "We can’t handle this request automatically. Our team will read it and reply by email very soon.",
    reprise_humaine: "This request needs our team: we’ve passed it on, and we’ll reply by email very soon.",
    ia_indisponible: "Our writing assistant is temporarily unavailable. Don’t worry: your request is saved and our team will handle it by hand. You’ll receive your new lyrics by email.",
    ia_temporaire: "Our writing assistant isn’t responding right now. Don’t worry: this request doesn’t count. Try again in a few minutes, or approve your lyrics if you’re happy with them.",
    taille: "Your request has been passed on to our team, who will rework your lyrics by hand and reply by email very soon.",
    controle: "Your request deserves a little extra care: our team will rework your lyrics by hand and email you the new version very soon.",
    limite: "You’ve used your automatic edits. Your request has been passed on to our team, who will reply by email very soon.",
    validees: "Thank you! Your lyrics are approved: we’ll start creating your song at our team’s next session.",
    validees_apres_demande: "Thank you! Your lyrics are approved as they are: we’ll start creating your song at our team’s next session, and the team has also received your request.",
    revenir: (n) => `Got it: version ${n} is back. Approve it if you’re happy with everything.`,
    resume_defaut: "Here’s the new version of your lyrics.",
  },
  vue: {
    en_attente: "Read your lyrics. If you’re happy with everything, approve them: we’ll start creating the song at our team’s next session. If not, tell us what to change.",
    modif_en_cours: "We’re rewriting your lyrics… this takes a few seconds.",
    validees: "Thank you! Your lyrics are approved: we’ll start creating your song at our studio’s next session.",
    a_revoir: "Your request has been passed on to our team. We’re reworking your lyrics by hand and will email you very soon.",
    fermee: "We’ve started creating your song: the lyrics can no longer be changed here. A comment? Simply reply to your lyrics email.",
    ferme: "We’ve started creating your song: the lyrics can no longer be changed here. A comment? Simply reply to your lyrics email.",
    ferme_express: "Express order: we’ve already started creating your song. Spotted a mistake? Reply to your lyrics email right away: we’ll fix it before delivery.",
  },
  lancement: {
    tacite: (n) => `We didn’t hear back from you, so we started creating your song with version ${n}, as mentioned in the email.`,
    email: (n) => `Thank you for your email reply: we’ve started creating your song with version ${n}.`,
    express: (n) => `Express order: we’ve started creating your song with version ${n}.`,
  },
  fil: {
    tadasong: "Here are the lyrics for your song.",
    humain: "Our team has prepared a new version of your lyrics.",
    retour: (src) => `Back to version ${src}.`,
    ia_defaut: "Here’s the new version.",
    interrompue: "This request was interrupted. You can send it again.",
    validation: (v) => `Lyrics approved (version ${v}).`,
  },
};

// ------------------------------------------------------------------------------------------------ espagnol (neutre)
// Tutoiement « tú » (jamais « vosotros » ni « ustedes »), « pedido » pour la commande, ni « coger » ni « ordenar ».
// Même vocabulaire que la page (theme-i18n/paroles.es.json) : letra, correo de la letra, petición, retoques, validar.
TEXTES.es = {
  erreurs: {
    lien_absent: "Este enlace está incompleto. Abre el enlace del correo de la letra o simplemente responde a ese correo: te ayudamos.",
    lien_invalide: "Este enlace no es válido. Abre el enlace del correo de la letra o simplemente responde a ese correo: te ayudamos.",
    lien_expire: "Este enlace ha expirado. Simplemente responde al correo de la letra: te contestamos rápido.",
    commande_introuvable: "No encontramos este pedido. Responde al correo de la letra: te ayudamos.",
    paroles_introuvables: "Tu letra todavía no está disponible aquí. Te llega por correo: responde a ese correo si lo necesitas.",
    commande_annulee: "Este pedido se ha cancelado.",
    creation_lancee: "Ya empezamos a crear tu canción: la letra ya no se puede modificar aquí. ¿Algún comentario? Simplemente responde al correo de la letra.",
    deja_valide: "Esta letra ya está validada: la creación de tu canción está prevista. ¿Algún comentario? Responde al correo de la letra.",
    version_perimee: "Acaba de llegar una nueva versión de tu letra: la página ya muestra la última versión.",
    modif_en_cours: "Tu petición anterior está en curso: la nueva versión llega en unos segundos.",
    a_revoir: "Nuestro equipo está revisando tu letra a mano: recibirás la nueva versión por correo muy pronto.",
    verrou_perdu: "Tu petición tardó demasiado. Recarga la página y vuelve a enviarla si hace falta.",
    occupe: "Se hicieron varias acciones al mismo tiempo. Recarga la página y vuelve a intentarlo.",
    demande_vide: "Escribe lo que te gustaría cambiar (basta con una frase).",
    demande_trop_longue: "Tu mensaje es demasiado largo: 500 caracteres como máximo. También puedes responder al correo de la letra.",
    requete_invalide: "Petición incompleta. Recarga la página y vuelve a intentarlo.",
    version_inconnue: "Esta versión no existe. Recarga la página.",
    trop_rapide: "Una petición a la vez: espera unos segundos antes de enviar otra.",
    trop_de_requetes: "Demasiadas peticiones en poco tiempo. Espera un minuto y recarga la página.",
    retours_max: "Ya volviste varias veces a una versión anterior: valida la versión que te guste o dinos qué hay que cambiar.",
    service_indisponible: "El servicio no está disponible por el momento. Vuelve a intentarlo en unos minutos; si sigue pasando, simplemente responde al correo de la letra.",
    origine_refusee: "Acceso denegado.",
    methode_non_autorisee: "Método no permitido.",
    route_inconnue: "Dirección desconocida.",
    erreur_interne: "Algo salió mal de nuestro lado. Vuelve a intentarlo en unos minutos o responde al correo de la letra.",
  },
  messages: {
    version: (n) => `Aquí tienes la nueva versión: los cambios están resaltados. Si todo te gusta, valídala; si no, dinos qué hay que cambiar todavía${n > 0 ? ` (te ${un("es", n) ? "queda" : "quedan"} ${n} retoque${un("es", n) ? "" : "s"} automático${un("es", n) ? "" : "s"})` : " (nuestro equipo se encargará de lo que siga)"}.`,
    aucun_changement: "Si todo te gusta, elige “Está perfecta” para empezar a crear tu canción.",
    question_defaut: "¿Puedes precisar qué te gustaría cambiar (el verso, la palabra, qué decir en su lugar)?",
    hors_sujet: "No podemos atender esta petición automáticamente. Nuestro equipo la leerá y te responderá por correo muy pronto.",
    reprise_humaine: "Esta petición la tiene que atender nuestro equipo: ya se la pasamos y te responderemos por correo muy pronto.",
    ia_indisponible: "Nuestro asistente de escritura no está disponible por el momento. No te preocupes: tu petición está guardada y nuestro equipo se encarga a mano. Recibirás tu nueva letra por correo.",
    ia_temporaire: "Nuestro asistente de escritura no responde en este momento. No te preocupes: esta petición no cuenta. Vuelve a intentarlo en unos minutos o valida tu letra si te gusta.",
    taille: "Tu petición se pasó a nuestro equipo, que revisará tu letra a mano y te responderá por correo muy pronto.",
    controle: "Tu petición merece un poco más de cuidado: nuestro equipo revisará tu letra a mano y te enviará la nueva versión por correo muy pronto.",
    limite: "Ya usaste tus retoques automáticos. Tu petición se pasó a nuestro equipo, que te responderá por correo muy pronto.",
    validees: "¡Gracias! Tu letra está validada: la creación de tu canción empieza en el próximo turno de nuestro equipo.",
    validees_apres_demande: "¡Gracias! Tu letra está validada tal cual: la creación de tu canción empieza en el próximo turno de nuestro equipo, que también recibió tu petición.",
    revenir: (n) => `Anotado: la versión ${n} ha vuelto. Valídala si todo te gusta.`,
    resume_defaut: "Aquí tienes la nueva versión de tu letra.",
  },
  vue: {
    en_attente: "Lee tu letra. Si todo te gusta, valídala: la creación de la canción empieza en el próximo turno de nuestro equipo. Si no, dinos qué cambiar.",
    modif_en_cours: "Estamos reescribiendo tu letra… tarda unos segundos.",
    validees: "¡Gracias! Tu letra está validada: la creación de tu canción empieza en el próximo turno de nuestro estudio.",
    a_revoir: "Tu petición se pasó a nuestro equipo. Revisamos tu letra a mano y te escribimos por correo muy pronto.",
    fermee: "Ya empezamos a crear tu canción: la letra ya no se puede modificar aquí. ¿Algún comentario? Simplemente responde al correo de la letra.",
    ferme: "Ya empezamos a crear tu canción: la letra ya no se puede modificar aquí. ¿Algún comentario? Simplemente responde al correo de la letra.",
    ferme_express: "Pedido exprés: ya empezamos a crear tu canción. ¿Un error? Responde enseguida al correo de la letra: lo corregimos antes de la entrega.",
  },
  lancement: {
    tacite: (n) => `Como no tuvimos noticias tuyas, empezamos a crear tu canción con la versión ${n}, tal como se anunció en el correo.`,
    email: (n) => `Gracias por tu respuesta por correo: empezamos a crear tu canción con la versión ${n}.`,
    express: (n) => `Pedido exprés: empezamos a crear tu canción con la versión ${n}.`,
  },
  fil: {
    tadasong: "Aquí tienes la letra de tu canción.",
    humain: "Nuestro equipo ha preparado una nueva versión de tu letra.",
    retour: (src) => `Vuelta a la versión ${src}.`,
    ia_defaut: "Aquí tienes la nueva versión.",
    interrompue: "Esta petición se interrumpió. Puedes enviarla de nuevo.",
    validation: (v) => `Letra validada (versión ${v}).`,
  },
};
