/* Tadasong — espace paroles (section lyrics-review, modèle page.paroles).
   Le client relit ses paroles, les valide ou demande un changement réécrit par l'IA.
   - Contrat d'API : celui du Worker paroles-ia/ (src/index.js, vue « etat » de src/etat.js) ; résumé dans
     theme/PAROLES_PUSH.md. Routes : GET /v1/paroles, POST /v1/valider, /v1/modifier, /v1/revenir.
   - Aucune parole n'est dans le HTML : tout vient du Worker. Le jeton du lien est lu par le petit script de la
     section, SEULEMENT après # (#c=…), puis effacé de l'adresse ; il part uniquement dans l'en-tête Authorization.
     Un ancien lien « ?c=… » n'est jamais lu : pas de jeton → « Ce lien ne fonctionne pas », aucun appel au Worker.
   - Tout texte reçu est inséré avec textContent (jamais innerHTML).
   - Dans l'éditeur de thème : démonstration avec des paroles fictives, sans aucun appel réseau ; la section
     redémarre toute seule quand l'éditeur la recharge (changement d'un réglage). */
(function () {
  'use strict';

  // Le fichier peut être exécuté deux fois (éditeur de thème) : une seule copie du module.
  if (window.TadasongParoles) { window.TadasongParoles.scan(document); return; }

  // Jeton : lu une seule fois (petit script de la section), puis retiré de window (aucun autre script ne le lit là).
  var JETON_RE = /^[A-Za-z0-9_.\-]{16,600}$/;
  var JETON = '';
  try { JETON = String(window.__tadaParolesJeton || ''); } catch (e) { JETON = ''; }
  try { delete window.__tadaParolesJeton; } catch (e) { window.__tadaParolesJeton = undefined; }
  if (!JETON) { try { JETON = sessionStorage.getItem('tadasong-paroles') || ''; } catch (e) { JETON = ''; } }
  if (!JETON_RE.test(JETON)) JETON = '';

  function scan(scope) {
    Array.prototype.forEach.call((scope || document).querySelectorAll('[data-pl]'), function (root) {
      if (!root.__tadaParoles) root.__tadaParoles = createParoles(root) || { destroy: function () {} };
    });
  }
  function destroyIn(scope) {
    Array.prototype.forEach.call((scope || document).querySelectorAll('[data-pl]'), function (root) {
      if (root.__tadaParoles) root.__tadaParoles.destroy();
      root.__tadaParoles = null;
    });
  }
  window.TadasongParoles = { scan: scan };
  document.addEventListener('shopify:section:load', function (e) { scan(e.target); });
  document.addEventListener('shopify:section:unload', function (e) { destroyIn(e.target); });
  // 2e lien ouvert dans le même onglet (seul « #c=… » change, la page ne se recharge pas d'elle-même) :
  // on recharge ; le petit script de la section lit alors le nouveau jeton et l'efface de l'adresse.
  window.addEventListener('hashchange', function () {
    if (document.querySelector('[data-pl][data-pl-demo]')) return;
    if (/(?:^|[#&])c=[A-Za-z0-9_.\-]{16,600}/.test(location.hash)) location.reload();
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { scan(document); });
  else scan(document);

  function createParoles(root) {
    var $ = function (s) { return root.querySelector(s); };
    var cfgEl = $('[data-pl-config]');
    if (!cfgEl || !$('[data-pl-log]')) return null;
    var cfg = {};
    try { cfg = JSON.parse(cfgEl.textContent) || {}; } catch (e) { cfg = {}; }
    var T = cfg.t || {};
    // Textes : ceux de la section (réglages de l'éditeur) passent en premier ; les messages plus rares sont ici.
    var DEF = {
      title: 'Les paroles de la chanson de {prenom}', titleFallback: 'Les paroles de votre chanson',
      intro: 'Bonjour ! Voici les paroles de la chanson de {prenom}. Lisez-les à voix haute si vous pouvez : c’est ainsi qu’elles seront chantées.',
      questionsTitle: 'Une petite vérification avant de commencer',
      newVersion: 'Voici la version {n}. Les changements sont surlignés.',
      teamVersion: 'Notre équipe a préparé la version {n}. Les changements sont surlignés.',
      changes: 'Ce qui a changé :', legend: 'Surligné : ce qui a changé',
      revert: 'Revenir à la version précédente', pickOld: 'Reprendre cette version', oldSummary: 'Voir la version {n}',
      revertedAsk: 'Je préfère revenir à une version précédente.',
      reverted: 'C’est noté : la version {src} est de retour (elle devient la version {n}). Validez-la si tout vous plaît.',
      revertedNoSrc: 'C’est noté : ces paroles sont de nouveau celles retenues (version {n}).',
      lostDemande: 'Cette demande n’a pas abouti. Vous pouvez la renvoyer, ou nous écrire.',
      validatedMsg: 'C’est parfait ✅', thanks: 'Merci ! La création est lancée. Livraison prévue au plus tard le {date}.',
      thanksNoDate: 'Merci ! La création est lancée : votre chanson arrive dans le délai promis.',
      thanksSub: 'Vous recevrez un email « Ta-da ! » dès que la chanson sera prête.',
      locked: 'La création de votre chanson a commencé avec ces paroles. Une question ? Écrivez-nous.',
      lockedAfter: 'Les paroles ne peuvent plus être modifiées ici. Une remarque ? Répondez simplement à l’email des paroles.',
      lockedAfterExpress: 'Une erreur ? Répondez tout de suite à l’email des paroles : nous corrigeons avant la livraison.',
      human: 'Notre équipe reprend votre demande et vous écrit très vite par email.',
      revoirNote: 'Ces paroles vous conviennent finalement ? Validez-les telles quelles pour lancer la création.',
      working: 'Tadasong réécrit vos paroles…', workingSub: 'En général, moins de 30 secondes.',
      workingLong: 'C’est plus long que prévu. Votre demande est bien gardée : revenez sur cette page dans quelques minutes.',
      pollLost: 'Nous n’arrivons plus à joindre notre service. Votre demande est bien gardée : rechargez cette page dans quelques minutes.',
      counter: 'Retouches restantes : {n}', counterNone: 'Retouches automatiques utilisées',
      window: 'Sans réponse de votre part avant le {date}, nous lançons la création avec ces paroles.',
      windowGeneric: 'Sans réponse de votre part, la création démarre 12 h après l’envoi de vos paroles.',
      windowPast: 'Le délai de relecture est passé : la création démarre au prochain passage de notre studio.',
      express: 'Commande express : la création démarre tout de suite. Une erreur ? Dites-le-nous vite.', you: 'Vous',
      notSent: 'Non envoyée',
      tooLate: 'Votre demande n’a pas pu être envoyée ici : la création de votre chanson a déjà commencé. Recopiez-la dans une réponse à l’email des paroles : nous vous répondons vite.',
      tooLateTeam: 'Votre demande n’a pas pu être envoyée ici : notre équipe reprend déjà vos paroles à la main. Recopiez-la dans une réponse à l’email des paroles.',
      loaded: 'Vos paroles sont affichées.',
      errLinkTitle: 'Ce lien ne fonctionne pas',
      errLinkText: 'Il est incomplet ou n’est plus valable. Ouvrez le lien de l’email des paroles, ou écrivez-nous : nous vous répondons vite.',
      errExpiredTitle: 'Ce lien a expiré', errExpiredText: 'Pour toute question sur vos paroles, écrivez-nous : nous vous répondons vite.',
      errNetworkTitle: 'Connexion impossible', errNetworkText: 'Vérifiez votre connexion internet, puis réessayez.',
      errDownTitle: 'Service momentanément indisponible', errDownText: 'Réessayez dans quelques minutes, ou répondez simplement à l’email des paroles.',
      errCancelTitle: 'Cette commande est annulée', errCancelText: 'Ses paroles ne sont plus disponibles. Une question ? Écrivez-nous.',
      errShort: 'Écrivez votre demande : quelques mots suffisent.',
      errPlaceholder: 'Remplacez les mots entre crochets [ ] par votre idée.',
      errSendLost: 'La connexion a été coupée : votre demande n’est pas partie. Réessayez.',
      errSendOffline: 'Connexion perdue : votre demande n’est peut-être pas partie. Vérifiez votre connexion, puis renvoyez-la.',
      errSendUnknown: 'Notre service ne répond pas pour le moment : votre demande est gardée ci-dessous. Renvoyez-la dans quelques minutes, ou écrivez-nous.',
      errBusy: 'Encore un instant : attendez quelques secondes avant une nouvelle demande.',
      errStale: 'Vos paroles ont changé entre-temps (autre onglet ?) : voici la version à jour.',
      errAction: 'Cela n’a pas fonctionné. Réessayez dans un instant, ou écrivez-nous.',
      demoNote: 'Démo de l’éditeur de thème · paroles fictives, aucun appel au Worker',
      modified: 'Modifié :', sheetLabel: 'Paroles, version {n}', sameAsAbove: '(même texte que plus haut)',
      versionTag: 'Version {n}', linesChangedOne: '{n} vers modifié.', linesChangedOther: '{n} vers modifiés.'
    };
    // Textes des fichiers de langue (config « t ») : Shopify les échappe pour le HTML ; on les remet en texte brut
    // (ils sont insérés avec textContent). Sans effet sur les textes sans & < > " '.
    function brut(v) {
      return v.replace(/&#39;|&#x27;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
    }
    function t(k) { var v = T[k]; return (typeof v === 'string' && v.trim()) ? brut(v) : (DEF[k] || ''); }
    // Langue de la page (fr, en, es) : dates, typographie, élision et en-tête X-Tadasong-Langue envoyé au Worker
    var LANG = String(cfg.lang || document.documentElement.lang || 'fr').slice(0, 2).toLowerCase();
    if (LANG !== 'en' && LANG !== 'es') LANG = 'fr';
    var FR = LANG === 'fr';

    var demo = root.hasAttribute('data-pl-demo');
    var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    var worker = String(cfg.worker || '').trim().replace(/\/+$/, '');
    if (!/^(https:\/\/[^\s/?#]+|http:\/\/(localhost|127\.0\.0\.1)(:\d+)?)(\/[^\s?#]*)?$/.test(worker)) worker = '';
    var email = String(cfg.email || 'bonjour@tadasong.com');
    var jeton = demo ? 'demo-editeur-de-theme' : JETON;

    var API = { lire: '/v1/paroles', valider: '/v1/valider', modifier: '/v1/modifier', revenir: '/v1/revenir' };

    // ---------- Éléments ----------
    var titleEl = $('[data-pl-title]'), lead = $('[data-pl-lead]'), live = $('[data-pl-live]'), loading = $('[data-pl-loading]'), log = $('[data-pl-log]');
    var panel = $('[data-pl-panel]'), choice = $('[data-pl-choice]'), choiceErr = $('[data-pl-choice-error]');
    var btnValidate = $('[data-pl-validate]'), btnChange = $('[data-pl-change]');
    var form = $('[data-pl-form]'), textarea = $('[data-pl-text]'), count = $('[data-pl-count]'), formErr = $('[data-pl-form-error]');
    var formTeam = $('[data-pl-form-team]'), formNote = $('[data-pl-form-note]');
    var btnSend = $('[data-pl-send]'), btnCancel = $('[data-pl-cancel]'), examples = $('[data-pl-examples]');
    var counter = $('[data-pl-counter]'), windowNote = $('[data-pl-window]');
    var errBox = $('[data-pl-error]'), errTitle = $('[data-pl-error-title]'), errText = $('[data-pl-error-text]'), btnRetry = $('[data-pl-retry]');

    var state = null;       // vue de la chanson renvoyée par le Worker (normalisée)
    var busy = false;       // une requête est en cours (boutons désactivés)
    var openOld = {};       // anciennes versions dépliées par le client (gardées d'un rendu à l'autre)
    var pollTimer = null;
    var vivant = true;      // faux après « shopify:section:unload » (éditeur de thème) : plus rien ne s'affiche
    var ecouteurs = [];

    // ---------- Petits outils ----------
    function str(v, max) {
      if (typeof v !== 'string') return '';
      v = v.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').trim();
      return max ? v.slice(0, max) : v;
    }
    function el(tag, cls, txt) {
      var n = document.createElement(tag);
      if (cls) n.className = cls;
      if (txt != null && txt !== '') setText(n, txt);
      return n;
    }
    // Espaces insécables de la typographie française (« ? » ne part jamais seul à la ligne sur téléphone)
    function nb(txt) {
      if (!FR) return String(txt).replace(/'/g, '’'); // anglais, espagnol : apostrophe typographique seulement
      return String(txt).replace(/'/g, '’').replace(/ ([?!:;»])/g, ' $1').replace(/« /g, '« ');
    }
    // Texte avec émojis masqués aux lecteurs d'écran (« C’est parfait ✅ » se lit « C’est parfait »)
    var EMOJI;
    try { EMOJI = new RegExp('(\\p{Extended_Pictographic}\\uFE0F?)', 'u'); } catch (e) { EMOJI = /([☀-➿]️?|[\uD83C-\uDBFF][\uDC00-\uDFFF]️?)/; }
    function setText(n, txt) {
      var parts = nb(txt).split(EMOJI);
      for (var i = 0; i < parts.length; i++) {
        if (!parts[i]) continue;
        if (i % 2 === 1) { var s = document.createElement('span'); s.setAttribute('aria-hidden', 'true'); s.textContent = parts[i]; n.appendChild(s); }
        else n.appendChild(document.createTextNode(parts[i]));
      }
    }
    // Élision devant voyelle ou h (« d’Adam », « d’Hugo », « d’Yves ») ; « y » suivi d'une voyelle se prononce
    // comme une consonne : « de Yanis », « de Yasmine ».
    var VOYELLE = /^(?:[aàâäeéèêëiîïoôöuùûühœæ]|y(?![aàâäeéèêëiîïoôöuùûüy]))/i;
    function elision(tpl, prenom) {
      if (!FR || !prenom || !VOYELLE.test(prenom)) return tpl; // anglais, espagnol : jamais (« de Ana » reste « de Ana »)
      return tpl.replace(/(^|[\s(])(d|D)e \{prenom\}/g, '$1$2’{prenom}').replace(/(^|[\s(])(q|Q)ue \{prenom\}/g, '$1$2u’{prenom}');
    }
    // {prenom}, {n}, {src}, {date} ; « de Adam » → « d’Adam », « que Inès » → « qu’Inès »
    function fill(tpl, vars) {
      vars = vars || {};
      var prenom = state ? state.prenom : '';
      return elision(String(tpl || ''), prenom).replace(/\{prenom\}/g, prenom || '')
        .replace(/\{n\}/g, vars.n != null ? String(vars.n) : '')
        .replace(/\{src\}/g, vars.src != null ? String(vars.src) : '')
        .replace(/\{date\}/g, vars.date != null ? vars.date : '');
    }
    // Fuseau du navigateur (ex. Europe/Paris, America/New_York) ; vide si le navigateur ne le donne pas
    var FUSEAU = '';
    try { FUSEAU = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) { FUSEAU = ''; }
    // Même heure affichée qu'à Paris à cet instant (Paris, Bruxelles, Genève…) ?
    function commeParis(d) {
      if (!FUSEAU || FUSEAU === 'Europe/Paris') return true;
      try {
        var o = { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' };
        return new Intl.DateTimeFormat('en-US', Object.assign({ timeZone: 'Europe/Paris' }, o)).format(d) ===
          new Intl.DateTimeFormat('en-US', Object.assign({ timeZone: FUSEAU }, o)).format(d);
      } catch (e) { return true; }
    }
    // Locale du navigateur si elle est de la même langue que la page (en-GB, es-MX…), sinon la langue seule
    function localeDates() {
      var l = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || '']);
      for (var i = 0; i < l.length; i++) { if (String(l[i] || '').slice(0, 2).toLowerCase() === LANG) return l[i]; }
      return LANG;
    }
    // Français : « lundi 5 octobre à 14 h (heure de Paris) » quand le navigateur est à l'heure de Paris (rendu
    // d'origine) ; sinon heure locale du navigateur avec le nom de son fuseau (« … à 8 h (heure d’été de l’Est) »).
    // Anglais, espagnol : heure locale du navigateur, mise en forme par Intl avec le nom court du fuseau.
    function fmtDate(x) {
      if (x == null || x === '') return '';
      var d = new Date(x);
      if (isNaN(d.getTime())) return '';
      if (FR) {
        var paris = commeParis(d);
        try {
          var p = {};
          var opts = { timeZone: paris ? 'Europe/Paris' : FUSEAU, weekday: 'long', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit', hourCycle: 'h23' };
          if (!paris) opts.timeZoneName = 'long';
          new Intl.DateTimeFormat('fr-FR', opts)
            .formatToParts(d).forEach(function (y) { p[y.type] = y.value; });
          var jour = p.day === '1' ? '1er' : p.day;
          var h = String(parseInt(p.hour, 10) % 24);
          return p.weekday + ' ' + jour + ' ' + p.month + ' à ' + h + ' h' + (p.minute && p.minute !== '00' ? ' ' + p.minute : '') +
            ' (' + (paris ? 'heure de Paris' : (p.timeZoneName || FUSEAU)) + ')';
        } catch (e) { return d.toLocaleString('fr-FR'); }
      }
      try {
        return new Intl.DateTimeFormat(localeDates(), { weekday: 'long', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit', timeZoneName: 'short' }).format(d);
      } catch (e) { return d.toLocaleString(); }
    }
    function announce(msg) {
      if (!live || !msg) return;
      live.textContent = '';
      setTimeout(function () { if (vivant) live.textContent = nb(msg); }, 80);
    }
    function reveal(node) {
      if (!node || !node.scrollIntoView) return;
      try { node.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); } catch (e) { node.scrollIntoView(true); }
    }
    function focusOn(node, scrollNode) {
      if (!node) return;
      if (!node.hasAttribute('tabindex')) node.setAttribute('tabindex', '-1');
      try { node.focus({ preventScroll: true }); } catch (e) { node.focus(); }
      reveal(scrollNode || node);
    }
    // Hors ligne (le navigateur le sait) ou service qui ne répond pas (panne, délai, réponse refusée par le
    // navigateur faute d'en-tête CORS : 403 « origine_refusee », page d'erreur HTML de Cloudflare…)
    function horsLigne() { return typeof navigator !== 'undefined' && navigator.onLine === false; }
    function coupure() { return horsLigne() ? 'reseau' : 'panne'; }

    // ---------- Données reçues (vue « etat » du Worker) ----------
    // Tolérante aux petites variantes de noms : voir PAROLES_PUSH.md, « Contrat d'API ».
    var STATUTS = { en_attente: 'en_attente', modif_en_cours: 'modif_en_cours', ia_en_cours: 'modif_en_cours',
      validees: 'validee', validee: 'validee', a_revoir: 'a_revoir', fermee: 'fermee', en_creation: 'fermee', annulee: 'annulee' };
    var H12 = 12 * 3600 * 1000, H48 = 48 * 3600 * 1000;
    function ms(iso) { var x = typeof iso === 'string' && iso ? Date.parse(iso) : NaN; return isNaN(x) ? null : x; }
    function plafondQuart(m) { var s = Math.floor(m / 1000); return Math.ceil(s / 900) * 900 * 1000; }
    // SECOURS (Worker sans fin_effective) : fin de la fenêtre de 12 h = celle de l'email, repoussée par chaque nouvelle
    // version faite sur la page (IA, retour du client), arrondie au quart d'heure supérieur : même règle que
    // fin_effective() de pipeline/lien_paroles.py et finEffective() du Worker (« le délai repart de la nouvelle version »).
    function finEffective(finEmail, versions) {
      var fins = [];
      if (finEmail != null) fins.push(finEmail);
      versions.forEach(function (v) { if ((v.par === 'ia' || v.par === 'client') && v.le != null) fins.push(plafondQuart(v.le + H12)); });
      return fins.length ? Math.max.apply(null, fins) : null;
    }
    function vers(v) {
      if (!v || typeof v !== 'object') return null;
      var txt = str(v.t, 400);
      if (!txt) return null;
      var segs = Array.isArray(v.segments) ? v.segments.filter(function (s) { return s && typeof s.t === 'string'; })
        .map(function (s) { return { t: s.t.slice(0, 400), nouveau: s.nouveau === true }; }) : null;
      if (segs && !segs.length) segs = null;
      return { t: txt, i: v.italique === true, nouveau: v.nouveau === true, segs: segs };
    }
    function sections(list) {
      return (Array.isArray(list) ? list : []).slice(0, 40).map(function (s) {
        var vs = (Array.isArray(s && s.vers) ? s.vers : []).slice(0, 80).map(function (v) { return v === null ? null : vers(v); });
        var propre = [];
        vs.forEach(function (v) { if (v || (propre.length && propre[propre.length - 1] !== null)) propre.push(v); });
        while (propre.length && propre[propre.length - 1] === null) propre.pop();
        return { label: str(s && (s.titre || s.label), 40), refrain: !!(s && s.refrain), vers: propre };
      }).filter(function (s) { return s.vers.length; });
    }
    function norm(c) {
      if (!c || typeof c !== 'object') return null;
      var versions = (Array.isArray(c.versions) ? c.versions : []).filter(function (v) { return v && parseInt(v.n, 10) > 0; })
        .map(function (v) {
          return { n: parseInt(v.n, 10), par: str(v.par, 20) || 'tadasong', le: ms(v.le), titre: str(v.titre, 160), resume: str(v.resume, 600), secs: sections(v.sections) };
        }).filter(function (v) { return v.secs.length; }).sort(function (x, y) { return x.n - y.n; });
      if (!versions.length) return null;
      var last = versions[versions.length - 1].n, cur = parseInt(c.version_courante, 10) || last;
      if (!versions.some(function (v) { return v.n === cur; })) cur = last;
      var statut = STATUTS[str(c.statut, 30)] || 'fermee';
      var max = c.retouches_max == null ? 3 : Math.max(0, parseInt(c.retouches_max, 10) || 0);
      var rest = c.retouches_restantes != null ? Math.max(0, parseInt(c.retouches_restantes, 10) || 0)
        : Math.max(0, max - (parseInt(c.retouches_ia, 10) || 0));
      var ouvert = statut === 'en_attente';
      var a = c.actions && typeof c.actions === 'object' ? c.actions : null;
      var actions = {
        valider: a ? a.valider === true : ouvert,
        modifier: a ? a.modifier === true : ouvert,
        ia: a ? a.modifier_par_ia === true : ouvert && rest > 0,
        revenir: a ? a.revenir === true : ouvert && versions.length > 1
      };
      var fil = (Array.isArray(c.fil) ? c.fil : []).slice(-200).map(function (f) {
        return f && typeof f === 'object' ? { de: str(f.de, 20), type: str(f.type, 20), version: parseInt(f.version, 10) || null, texte: str(f.texte, 800) } : null;
      }).filter(function (f) { return f && f.de && f.type; });
      // Heure limite et date de livraison affichées : celles du Worker (fin_effective, livraison_effective : déjà
      // repoussées par les versions faites sur la page ; null = inconnue ou express). Seulement si le champ MANQUE
      // (ancien Worker) : même calcul ici, à partir de fin_fenetre et livraison_max (dates de l'email).
      var aLe = function (k) { return Object.prototype.hasOwnProperty.call(c, k); };
      var finEmail = ms(c.fin_fenetre);
      var fin = aLe('fin_effective') ? ms(c.fin_effective) : finEffective(finEmail, versions);
      var livraison;
      if (aLe('livraison_effective')) livraison = ms(c.livraison_effective);
      else {
        livraison = ms(c.livraison_max);
        // délai de livraison : « il repart de la nouvelle version » (heure limite + 48 h, comme pour l'email E2b)
        if (livraison != null && finEmail != null && fin != null && fin > finEmail) livraison = Math.max(livraison, fin + H48);
      }
      return {
        prenom: str(c.prenom, 60), statut: statut, versions: versions, cur: cur, retMax: max, restantes: rest, actions: actions, fil: fil,
        message: str(c.message, 600), attente: Math.min(300, Math.max(0, parseInt(c.attente_secondes, 10) || 0)),
        questions: (Array.isArray(c.questions) ? c.questions : []).map(function (q) { return str(q, 400); }).filter(Boolean).slice(0, 8),
        fin: fin, express: c.express === true, livraison: livraison
      };
    }
    function etatDe(data) {
      if (!data || typeof data !== 'object') return null;
      var e = data.etat || data.chanson;
      return norm(e && typeof e === 'object' ? e : null);
    }
    function version(n) {
      for (var i = 0; i < state.versions.length; i++) if (state.versions[i].n === n) return state.versions[i];
      return null;
    }
    function precedente(n) {
      var idx = -1;
      state.versions.forEach(function (v, i) { if (v.n === n) idx = i; });
      return idx > 0 ? state.versions[idx - 1] : null;
    }
    function textes(v) { return v.secs.map(function (s) { return s.vers.filter(Boolean).map(function (x) { return x.t; }).join('\n'); }).join('\n\n'); }
    // Version reprise par un « retour » du client : écrite dans le fil (« Retour à la version 1. »), sinon même texte
    function sourceDe(v, f) {
      var m = f && f.texte ? /versi[oó]n\s+(\d+)/i.exec(f.texte) : null; // « version 2 » (fr, en), « versión 2 » (es)
      var n = m ? parseInt(m[1], 10) : 0;
      if (n && n !== v.n && version(n)) return n;
      var ref = textes(v);
      for (var i = 0; i < state.versions.length; i++) {
        var w = state.versions[i];
        if (w.n < v.n && w.par !== 'client' && textes(w) === ref) return w.n;
      }
      return null;
    }
    // Fil de la conversation : celui du Worker, sinon reconstruit à partir des versions
    function filDe(c) {
      if (c.fil.length) return c.fil;
      return c.versions.map(function (v) {
        if (v.par === 'ia') return { de: 'ia', type: 'version', version: v.n, texte: v.resume };
        if (v.par === 'client') return { de: 'client', type: 'retour', version: v.n, texte: '' };
        return { de: 'tadasong', type: 'version', version: v.n, texte: '' };
      });
    }
    function signature(c) { return c.versions.length + '|' + c.fil.length + '|' + c.statut + '|' + c.cur; }

    // ---------- Construction de la conversation ----------
    function msgTada(tag) {
      var li = el('li', 'pl-msg pl-msg--tada');
      var av = el('span', 'pl-avatar');
      av.setAttribute('aria-hidden', 'true');
      av.innerHTML = '<svg viewBox="4 6 92 92"><use href="#sym"/></svg>'; // contenu fixe (logo), aucune donnée reçue
      var content = el('div', 'pl-content');
      var who = el('p', 'pl-who', 'Tadasong');
      if (tag) who.appendChild(el('span', 'pl-tag', tag));
      content.appendChild(who);
      li.appendChild(av); li.appendChild(content);
      return { li: li, who: who, content: content };
    }
    function msgClient(texte, tag) {
      var li = el('li', 'pl-msg pl-msg--client');
      var content = el('div', 'pl-content');
      var who = el('p', 'pl-who', t('you'));
      if (tag) who.appendChild(el('span', 'pl-tag', tag));
      content.appendChild(who);
      content.appendChild(el('p', 'pl-bubble' + (tag ? ' pl-bubble--brouillon' : ''), texte));
      li.appendChild(content);
      return { li: li, who: who, content: content };
    }
    function bulle(msg, texte, sous) {
      var b = el('div', 'pl-bubble');
      b.appendChild(el('p', '', texte));
      if (sous) b.appendChild(el('p', 'pl-sub', sous));
      msg.content.appendChild(b);
      return b;
    }
    function lienEmail(b) {
      var a = document.createElement('a');
      a.href = 'mailto:' + email;
      a.textContent = email;
      var p = el('p', 'pl-sub pl-mail');
      p.appendChild(a);
      b.appendChild(p);
      return p;
    }
    // Un vers, avec les mots nouveaux surlignés (segments du Worker ; l'espace entre deux mots nouveaux l'est aussi)
    function ligne(p, v) {
      var segs = v.segs || [{ t: v.t, nouveau: v.nouveau }];
      if (v.nouveau) p.appendChild(el('span', 'sr-only', t('modified') + ' '));
      var fusion = [];
      segs.forEach(function (s, i) {
        var blanc = !s.nouveau && !/\S/.test(s.t) && i > 0 && i < segs.length - 1 && segs[i - 1].nouveau && segs[i + 1].nouveau;
        var nouveau = s.nouveau || blanc;
        var d = fusion[fusion.length - 1];
        if (d && d.nouveau === nouveau) d.t += s.t; else fusion.push({ t: s.t, nouveau: nouveau });
      });
      fusion.forEach(function (s) {
        if (s.nouveau && /\S/.test(s.t)) {
          var lead0 = /^\s*/.exec(s.t)[0], trail = /\s*$/.exec(s.t)[0];
          if (lead0) p.appendChild(document.createTextNode(lead0));
          p.appendChild(el('mark', '', s.t.trim()));
          if (trail) p.appendChild(document.createTextNode(trail));
        } else p.appendChild(document.createTextNode(nb(s.t)));
      });
      if (v.i) p.classList.add('pl-verse--murmure');
    }
    function feuille(v) {
      var art = el('article', 'pl-sheet');
      art.setAttribute('aria-label', fill(t('sheetLabel'), { n: v.n }));
      var prec = precedente(v.n);
      var titreChange = !!(prec && v.titre && prec.titre && prec.titre !== v.titre);
      var nbChanges = 0;
      v.secs.forEach(function (s) { s.vers.forEach(function (x) { if (x && x.nouveau) nbChanges++; }); });
      if (v.titre) {
        var h = el('h3', 'pl-sheet-title');
        if (titreChange) h.appendChild(el('mark', '', v.titre)); else setText(h, v.titre);
        art.appendChild(h);
      }
      if (nbChanges || titreChange) {
        var meta = el('div', 'pl-sheet-meta');
        var leg = el('p', 'pl-legend');
        var carre = el('i', '');
        carre.setAttribute('aria-hidden', 'true');
        leg.appendChild(carre);
        leg.appendChild(document.createTextNode(t('legend')));
        meta.appendChild(leg);
        art.appendChild(meta);
      }
      // Un refrain identique à un précédent n'est montré qu'en rappel (1er vers + « … »), comme dans l'email E2
      var vus = {};
      v.secs.forEach(function (s) {
        var tx = s.vers.filter(Boolean).map(function (x) { return x.t; });
        var cle = (s.refrain ? 'R|' : 'S|') + tx.join('\n');
        var reprise = !!vus[cle] && tx.length > 1;
        vus[cle] = true;
        var bloc = el('div', 'pl-strophe' + (s.refrain ? ' pl-strophe--refrain' : ''));
        if (s.label) bloc.appendChild(el('p', 'pl-label', s.label));
        if (reprise) {
          var p = el('p', 'pl-rappel');
          ligne(p, s.vers.filter(Boolean)[0]);
          p.appendChild(document.createTextNode(' …'));
          p.appendChild(el('span', 'pl-sub', t('sameAsAbove')));
          bloc.appendChild(p);
        } else {
          var strophe = el('div', 'pl-stanza');
          s.vers.forEach(function (x) {
            if (!x) { if (strophe.childNodes.length) { bloc.appendChild(strophe); strophe = el('div', 'pl-stanza'); } return; }
            var pv = el('p', 'pl-verse');
            ligne(pv, x);
            strophe.appendChild(pv);
          });
          if (strophe.childNodes.length) bloc.appendChild(strophe);
        }
        art.appendChild(bloc);
      });
      return { el: art, nb: nbChanges + (titreChange ? 1 : 0) };
    }
    function boutonVersion(label, n) {
      var b = el('button', 'pl-link', label);
      b.type = 'button';
      b.setAttribute('data-pl-revert', String(n));
      return b;
    }
    function msgEcrit() {
      var m = msgTada();
      var b = el('div', 'pl-bubble pl-typing');
      var dots = el('span', 'pl-dots');
      dots.setAttribute('aria-hidden', 'true');
      dots.appendChild(el('span')); dots.appendChild(el('span')); dots.appendChild(el('span'));
      var txt = el('span', 'pl-typing-txt');
      txt.appendChild(el('span', '', t('working')));
      var sous = el('span', 'pl-sub', t('workingSub'));
      txt.appendChild(sous);
      b.appendChild(dots); b.appendChild(txt);
      m.content.appendChild(b);
      m.sous = sous;
      return m;
    }
    // Les paroles d'une version : en entier pour la version retenue, repliées pour les autres
    function paroles(m, v, out) {
      var c = state, f = feuille(v);
      if (v.n === c.cur) {
        m.content.appendChild(f.el);
        out.nbChanges = f.nb;
        var prec = precedente(v.n);
        if (c.actions.revenir && prec && !busy) {
          var act = el('div', 'pl-sheet-actions');
          act.appendChild(boutonVersion(t('revert'), prec.n));
          m.content.appendChild(act);
        }
        return;
      }
      var det = el('details', 'pl-old');
      if (openOld[v.n]) det.open = true;
      det.appendChild(el('summary', '', fill(t('oldSummary'), { n: v.n })));
      det.appendChild(f.el);
      if (c.actions.revenir && !busy) {
        var a2 = el('div', 'pl-sheet-actions');
        a2.appendChild(boutonVersion(t('pickOld'), v.n));
        det.appendChild(a2);
      }
      det.addEventListener('toggle', function () { openOld[v.n] = det.open; });
      m.content.appendChild(det);
    }
    // Remerciement après validation. « Vous : C'est parfait » seulement si le fil dit que le CLIENT a validé.
    function merci(out, parClient) {
      if (parClient) log.appendChild(msgClient(t('validatedMsg')).li);
      var mv = msgTada();
      var date = fmtDate(state.livraison);
      bulle(mv, date ? fill(t('thanks'), { date: date }) : t('thanksNoDate'), t('thanksSub')).classList.add('pl-bubble--merci');
      log.appendChild(mv.li);
      out.dernier = mv;
      out.merci = true;
    }
    function revenuTexte(v, f) {
      var src = sourceDe(v, f);
      return src ? fill(t('reverted'), { n: v.n, src: src }) : fill(t('revertedNoSrc'), { n: v.n });
    }

    // Reconstruit toute la conversation à partir de l'état ; renvoie les repères utiles (focus, annonces)
    function render() {
      var c = state, out = { dernier: null, nbChanges: 0, ecrit: null, merci: false, lancement: null };
      var premiere = c.versions[0].n, montree = {};
      log.textContent = '';
      if (demo && t('demoNote')) log.appendChild(el('li', 'pl-demo', t('demoNote')));
      setTitle();
      if (lead) lead.hidden = !(c.statut === 'en_attente' || c.statut === 'modif_en_cours');

      var fil = filDe(c);
      fil.forEach(function (f, i) {
        var v = f.version ? version(f.version) : null;
        out.lancement = null;
        if (f.type === 'version' && v && !montree[v.n]) {
          montree[v.n] = true;
          var m = msgTada(fill(t('versionTag'), { n: v.n }));
          if (v.n === premiere) {
            bulle(m, fill(t('intro')));
            if (c.questions.length) {
              var q = el('div', 'pl-questions');
              q.appendChild(el('p', 'pl-questions-title', t('questionsTitle')));
              var ul = el('ul');
              c.questions.forEach(function (x) { ul.appendChild(el('li', '', x)); });
              q.appendChild(ul);
              m.content.appendChild(q);
            }
          } else if (v.par === 'ia' || f.de === 'ia') {
            var resume = v.resume || f.texte;
            bulle(m, fill(t('newVersion'), { n: v.n }), resume ? t('changes') + ' ' + resume : '');
          } else {
            bulle(m, fill(t('teamVersion'), { n: v.n }), v.resume ? t('changes') + ' ' + v.resume : '');
          }
          paroles(m, v, out);
          log.appendChild(m.li);
          out.dernier = m;
        } else if (f.type === 'retour' && v && !montree[v.n]) {
          montree[v.n] = true;
          log.appendChild(msgClient(f.texte || t('revertedAsk')).li);
          var mr = msgTada(fill(t('versionTag'), { n: v.n }));
          bulle(mr, revenuTexte(v, f));
          paroles(mr, v, out);
          log.appendChild(mr.li);
          out.dernier = mr;
        } else if (f.type === 'demande' && f.de === 'client' && f.texte) {
          log.appendChild(msgClient(f.texte).li);
          if (i === fil.length - 1 && c.statut === 'en_attente') { // demande restée sans réponse (coupure côté serveur)
            var mp = msgTada();
            bulle(mp, t('lostDemande'));
            log.appendChild(mp.li);
            out.dernier = mp;
          }
        } else if (f.type === 'message' && f.texte) {
          var mm = msgTada();
          var b = bulle(mm, f.texte);
          var lien = f.de !== 'ia' ? lienEmail(b) : null;
          log.appendChild(mm.li);
          out.dernier = mm;
          // message de lancement de la création par l'équipe (sans réponse dans les 12 h, réponse par email,
          // express) : le Worker le date avec la version retenue
          if (f.de === 'tadasong' && f.version) out.lancement = { bulle: b, lien: lien };
        } else if (f.type === 'validation') {
          merci(out, f.de !== 'tadasong');
        }
      });
      // la version retenue doit toujours être visible, même absente du fil
      if (!montree[c.cur]) {
        var mc = msgTada(fill(t('versionTag'), { n: c.cur }));
        paroles(mc, version(c.cur), out);
        log.appendChild(mc.li);
        out.dernier = mc;
        out.lancement = null;
      }

      if (c.statut === 'modif_en_cours') {
        var me = msgEcrit();
        log.appendChild(me.li);
        out.dernier = me;
        out.ecrit = me;
      } else if (c.statut === 'a_revoir') {
        var dern = fil[fil.length - 1];
        if (!dern || dern.type !== 'message' || dern.de === 'ia') {
          var mh = msgTada();
          lienEmail(bulle(mh, c.message || t('human')));
          log.appendChild(mh.li);
          out.dernier = mh;
        }
      } else if (c.statut === 'validee' && !out.merci) {
        merci(out, false);
      } else if (c.statut === 'fermee') {
        if (out.lancement) { // un seul message : « la création a commencé avec la version N » + ce qu'il reste à faire
          var sous = el('p', 'pl-sub', c.express ? t('lockedAfterExpress') : t('lockedAfter'));
          out.lancement.bulle.insertBefore(sous, out.lancement.lien || null);
        } else {
          var ml = msgTada();
          lienEmail(bulle(ml, c.message || t('locked')));
          log.appendChild(ml.li);
          out.dernier = ml;
        }
      }

      loading.hidden = true;
      errBox.hidden = true;
      log.hidden = false;
      majPanneau();
      return out;
    }

    // Titre du bandeau : le prénom en or (élément <em>), jamais d'insertion HTML
    function setTitle() {
      if (!titleEl) return;
      var prenom = state && state.prenom;
      titleEl.textContent = '';
      if (!prenom) { titleEl.textContent = nb(t('titleFallback')); return; }
      elision(t('title'), prenom).split('{prenom}').forEach(function (p, i) {
        if (i) titleEl.appendChild(el('em', '', prenom));
        if (p) titleEl.appendChild(document.createTextNode(nb(fill(p))));
      });
    }

    function majPanneau() {
      var c = state, a = c.actions;
      // « à revoir » : l'équipe reprend la main, mais le client peut encore valider la version affichée
      var ouvert = !busy && (c.statut === 'en_attente' || c.statut === 'a_revoir') && (a.valider || a.modifier);
      panel.hidden = !ouvert;
      if (!ouvert) return;
      btnValidate.hidden = !a.valider;
      btnChange.hidden = !a.modifier;
      if (!a.modifier && !form.hidden) montrerChoix();
      var r = c.restantes;
      counter.hidden = !(a.modifier && c.retMax > 0);
      counter.textContent = nb(r > 0 ? fill(t('counter'), { n: r }) : t('counterNone'));
      var note;
      if (c.statut === 'a_revoir') note = a.valider ? t('revoirNote') : '';
      else if (c.express) note = t('express');
      else if (c.fin != null) note = c.fin > Date.now() ? fill(t('window'), { date: fmtDate(c.fin) }) : t('windowPast');
      else note = t('windowGeneric');
      windowNote.textContent = nb(note);
      windowNote.hidden = !note;
      // plus de retouche automatique : la demande part à l'équipe
      var ia = a.ia && r > 0;
      formTeam.hidden = ia;
      if (examples) examples.hidden = !ia;
      if (formNote) formNote.hidden = !ia;
      btnSend.textContent = nb(ia ? (btnSend.getAttribute('data-label') || 'Envoyer') : (btnSend.getAttribute('data-label-team') || 'Envoyer'));
      textarea.setAttribute('aria-describedby', (ia ? 'pl-demande-aide' : 'pl-demande-equipe pl-demande-aide') + ' pl-demande-compte');
    }

    function montrerChoix() {
      form.hidden = true;
      choice.hidden = false;
      btnChange.setAttribute('aria-expanded', 'false');
    }
    function montrerFormulaire(texte, erreur) {
      if (panel.hidden || btnChange.hidden) return;
      choice.hidden = true;
      form.hidden = false;
      btnChange.setAttribute('aria-expanded', 'true');
      if (texte != null) textarea.value = texte;
      majCompte();
      erreurForm(erreur || '');
      textarea.focus();
      try { var l = textarea.value.length; textarea.setSelectionRange(l, l); } catch (e) {}
    }
    function erreurForm(msg) {
      formErr.textContent = nb(msg || ''); formErr.hidden = !msg;
      if (msg) textarea.setAttribute('aria-invalid', 'true'); else textarea.removeAttribute('aria-invalid');
    }
    function erreurChoix(msg) { choiceErr.textContent = nb(msg || ''); choiceErr.hidden = !msg; }
    function majCompte() {
      var n = textarea.value.length;
      count.textContent = n + ' / 500';
      count.classList.toggle('is-near', n >= 450);
    }
    function occupe(on) {
      busy = on;
      [btnValidate, btnChange, btnSend, btnCancel].forEach(function (b) { if (b) b.disabled = on; });
      Array.prototype.forEach.call(log.querySelectorAll('[data-pl-revert]'), function (b) { b.disabled = on; });
    }

    function erreurPage(kind, focus, texte) {
      var map = {
        lien: ['errLinkTitle', 'errLinkText', false], expire: ['errExpiredTitle', 'errExpiredText', false],
        reseau: ['errNetworkTitle', 'errNetworkText', true], panne: ['errDownTitle', 'errDownText', true],
        annulee: ['errCancelTitle', 'errCancelText', false]
      };
      var k = map[kind] || map.panne;
      stopPoll();
      errTitle.textContent = nb(t(k[0]));
      errText.textContent = nb(texte || t(k[1]));
      btnRetry.hidden = !k[2];
      loading.hidden = true;
      log.hidden = true;
      panel.hidden = true;
      errBox.hidden = false;
      if (lead) lead.hidden = true;
      if (titleEl && !state) titleEl.textContent = nb(t('titleFallback'));
      if (focus) focusOn(errBox); else announce(errTitle.textContent + '. ' + errText.textContent);
    }

    // ---------- Appels au Worker (ne rejettent jamais : { status, data, coupe, delai }) ----------
    function appel(methode, chemin, corps, delaiMax) {
      if (demo) return demoAppel(chemin, corps);
      return new Promise(function (resolve0) {
        var resolve = function (x) { if (vivant) resolve0(x); };
        var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
        var fini = false;
        var minuteur = setTimeout(function () {
          if (fini) return;
          fini = true;
          if (ctrl) ctrl.abort();
          resolve({ status: 0, coupe: true, delai: true, data: {} });
        }, delaiMax || 15000);
        var opts = { method: methode, mode: 'cors', credentials: 'omit', cache: 'no-store', referrerPolicy: 'no-referrer',
          headers: { 'Authorization': 'Bearer ' + jeton, 'Accept': 'application/json' } };
        // Langue de la page pour le Worker (il garde d'abord celle de la commande). Envoyé hors français seulement :
        // sans cet en-tête le Worker prend « fr », et la page française reste exactement comme avant.
        if (!FR) opts.headers['X-Tadasong-Langue'] = LANG;
        if (corps) { opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(corps); }
        if (ctrl) opts.signal = ctrl.signal;
        fetch(worker + chemin, opts).then(function (r) {
          return r.text().then(function (txt) {
            var data = {};
            try { data = txt ? JSON.parse(txt) : {}; } catch (e) { data = {}; }
            if (fini) return;
            fini = true; clearTimeout(minuteur);
            resolve({ status: r.status, data: data && typeof data === 'object' ? data : {} });
          });
        }).catch(function () {
          if (fini) return;
          fini = true; clearTimeout(minuteur);
          resolve({ status: 0, coupe: true, data: {} });
        });
      });
    }
    function code(r) { var d = r && r.data; return d && typeof d.code === 'string' ? d.code : (d && typeof d.erreur === 'string' ? d.erreur : ''); }
    function message(r) { return r && r.data && typeof r.data.message === 'string' ? str(r.data.message, 400) : ''; }
    function accepte(r) {
      var c = r && etatDe(r.data);
      if (c) state = c;
      return !!c;
    }
    // Lien refusé, expiré, commande annulée ou introuvable : la page entière devient un message
    function horsService(r, focus) {
      var k = code(r);
      if (k === 'commande_annulee') { erreurPage('annulee', focus); return true; }
      if (k === 'lien_expire' || k === 'jeton_expire' || (r.status === 410 && !k)) { erreurPage('expire', focus); return true; }
      if (r.status === 401) { erreurPage('lien', focus); return true; }
      if (r.status === 404) { erreurPage('lien', focus, message(r)); return true; }
      if (r.status === 403) { erreurPage('panne', focus); return true; }
      return false;
    }

    // ---------- Chargement ----------
    function charger(parRetry) {
      stopPoll();
      if (!jeton) return erreurPage('lien', parRetry);
      if (!worker && !demo) return erreurPage('panne', parRetry);
      errBox.hidden = true;
      loading.hidden = false;
      appel('GET', API.lire, null, 15000).then(function (r) {
        if (r.status === 200 && accepte(r)) {
          if (state.statut === 'annulee') return erreurPage('annulee', parRetry);
          var rep = render();
          if (state.statut === 'modif_en_cours') suivre(rep.ecrit, null);
          if (parRetry) { // « Réessayer » a marché : le focus revient au début de la conversation
            var premier = log.querySelector('.pl-msg .pl-who');
            focusOn(premier, premier && premier.parentNode && premier.parentNode.parentNode);
            announce(t('loaded'));
          }
          return;
        }
        if (horsService(r, parRetry)) return;
        if (r.status === 200) return erreurPage('lien', parRetry);
        if (r.status === 429) return erreurPage('panne', parRetry, message(r));
        return erreurPage(r.status === 0 ? coupure() : 'panne', parRetry);
      });
    }

    // Pendant une réécriture (après un rechargement, une coupure ou un délai dépassé) : on relit l'état toutes les 3 s.
    // perdu = texte d'une demande dont la réponse n'est pas arrivée (coupure, délai, 5xx).
    function stopPoll() { if (pollTimer) { clearTimeout(pollTimer); pollTimer = null; } }
    function suivre(ecrit, perdu, sigAvant) {
      var essais = 0, echecs = 0, max = Math.ceil(Math.max(60, (state && state.attente) || 0) / 3) + 4;
      var nbAvant = state ? state.versions.length : 0;
      if (!sigAvant && state) sigAvant = signature(state);
      stopPoll();
      function tour() {
        essais++;
        appel('GET', API.lire, null, 12000).then(function (r) {
          pollTimer = null;
          var c = r.status === 200 ? etatDe(r.data) : null;
          if (c) {
            echecs = 0;
            if (c.statut === 'modif_en_cours' && essais < max) { pollTimer = setTimeout(tour, 3000); return; }
            state = c; occupe(false);
            if (perdu && c.statut === 'en_attente' && signature(c) === sigAvant) { // la demande n'est jamais arrivée
              render();
              montrerFormulaire(perdu, t('errSendLost'));
              return;
            }
            if (c.statut === 'annulee') return erreurPage('annulee', true);
            var rep = render();
            if (c.statut === 'modif_en_cours') { // toujours en cours après une minute : on le dit, sans bloquer
              if (rep.ecrit) rep.ecrit.sous.textContent = nb(t('workingLong'));
              announce(t('workingLong'));
              return;
            }
            apres(rep, nbAvant, '');
            return;
          }
          if (horsService(r, true)) { occupe(false); return; }
          echecs++;
          if (echecs < (perdu ? 3 : 6) && essais < max) { pollTimer = setTimeout(tour, 3000); return; }
          // Le service ne répond plus : la conversation (et la demande) restent à l'écran
          occupe(false);
          if (perdu && state) {
            render();
            montrerFormulaire(perdu, horsLigne() ? t('errSendOffline') : t('errSendUnknown'));
            return;
          }
          if (ecrit && ecrit.sous && document.body.contains(ecrit.sous)) {
            ecrit.sous.textContent = nb(t('pollLost'));
            announce(t('pollLost'));
            return;
          }
          erreurPage(coupure(), true);
        });
      }
      pollTimer = setTimeout(tour, perdu ? 1500 : 3000);
    }

    // Réponse perdue (coupure, délai, 5xx) après une validation ou un retour : le Worker a peut-être fini quand même.
    // On relit l'état avant d'afficher une erreur.
    function relire(nbAvant, sigAvant, echec) {
      occupe(true);
      appel('GET', API.lire, null, 12000).then(function (r) {
        occupe(false);
        var c = r.status === 200 ? etatDe(r.data) : null;
        if (c && signature(c) !== sigAvant) {
          state = c;
          if (c.statut === 'annulee') return erreurPage('annulee', true);
          var rep = render();
          if (c.statut === 'modif_en_cours') suivre(rep.ecrit, null);
          apres(rep, nbAvant, '');
          return;
        }
        if (!c && horsService(r, true)) return;
        if (c) { state = c; render(); }
        echec();
      });
    }

    // Après une réponse : focus sur le dernier message et annonce courte
    function apres(rep, nbAvant, msgWorker) {
      var c = state;
      if (!rep.dernier) return;
      focusOn(rep.dernier.who, rep.dernier.li);
      if (c.statut === 'validee') { var d = fmtDate(c.livraison); return announce(d ? fill(t('thanks'), { date: d }) : t('thanksNoDate')); }
      if (c.versions.length > nbAvant && c.statut === 'en_attente') {
        var v = c.versions[c.versions.length - 1];
        var fv = null;
        c.fil.forEach(function (f) { if (f.version === v.n && f.type === 'retour') fv = f; });
        return announce((v.par === 'client' ? revenuTexte(v, fv) : fill(v.par === 'ia' ? t('newVersion') : t('teamVersion'), { n: v.n })) + ' ' +
          (rep.nbChanges ? fill(t(rep.nbChanges > 1 ? 'linesChangedOther' : 'linesChangedOne'), { n: rep.nbChanges }) : '') +
          (c.restantes > 0 && c.actions.ia ? ' ' + fill(t('counter'), { n: c.restantes }) + '.' : ''));
      }
      var dern = c.fil[c.fil.length - 1];
      announce(msgWorker || (dern && dern.type === 'message' ? dern.texte : '') || (c.statut === 'a_revoir' ? t('human') : c.message));
    }

    // Demande écrite mais refusée parce que la page s'est fermée entre-temps (création lancée sans clic du client
    // pendant qu'il écrivait, reprise par l'équipe…) : on la laisse à l'écran pour qu'il puisse la recopier.
    function demandeNonEnvoyee(texte) {
      var mc = msgClient(texte, t('notSent'));
      log.appendChild(mc.li);
      var m = msgTada();
      lienEmail(bulle(m, state.statut === 'a_revoir' ? t('tooLateTeam') : t('tooLate')));
      log.appendChild(m.li);
      textarea.value = '';
      majCompte();
      montrerChoix();
      focusOn(m.who, mc.li);
      announce(state.statut === 'a_revoir' ? t('tooLateTeam') : t('tooLate'));
    }

    // ---------- Actions ----------
    function valider() {
      if (busy || !state) return;
      erreurChoix('');
      occupe(true);
      var nbAvant = state.versions.length, sigAvant = signature(state);
      appel('POST', API.valider, { version: state.cur }, 20000).then(function (r) {
        occupe(false);
        if ((r.status === 200 || r.status === 409) && accepte(r)) {
          var rep = render();
          if (r.status === 409 && state.statut === 'en_attente') erreurChoix(message(r) || t('errStale'));
          if (state.statut === 'modif_en_cours') suivre(rep.ecrit, null);
          apres(rep, nbAvant, r.status === 409 ? message(r) : '');
          return;
        }
        if (horsService(r, true)) return;
        if (r.status === 0 || r.status >= 500) {
          return relire(nbAvant, sigAvant, function () {
            erreurChoix(r.status === 0 && horsLigne() ? t('errNetworkText') : t('errDownText'));
            btnValidate.focus();
          });
        }
        erreurChoix(message(r) || t('errAction'));
        btnValidate.focus();
      });
    }

    function modifier(texte) {
      if (busy || !state) return;
      var nbAvant = state.versions.length, sigAvant = signature(state);
      erreurForm('');
      occupe(true);
      render();
      var mc = msgClient(texte);
      log.appendChild(mc.li);
      var me = msgEcrit();
      log.appendChild(me.li);
      focusOn(me.who, mc.li);
      announce(t('working') + ' ' + t('workingSub'));
      appel('POST', API.modifier, { version: state.cur, demande: texte }, 40000).then(function (r) {
        if (r.status === 200 && accepte(r)) {
          occupe(false);
          textarea.value = '';
          majCompte();
          montrerChoix();
          var rep = render();
          if (state.statut === 'modif_en_cours') { suivre(rep.ecrit, null); return; }
          apres(rep, nbAvant, code(r) === 'nouvelle_version' ? '' : message(r));
          return;
        }
        if (r.status === 0 || r.status >= 500) { // réponse perdue : l'IA a peut-être fini quand même → on relit
          suivre(me, texte, sigAvant);
          return;
        }
        occupe(false);
        if (horsService(r, true)) return;
        if (r.status === 409 && accepte(r)) {
          var rep2 = render();
          if (state.statut === 'en_attente' && state.actions.modifier) montrerFormulaire(texte, message(r) || t('errStale'));
          else if (state.statut === 'modif_en_cours') { apres(rep2, nbAvant, message(r)); suivre(rep2.ecrit, null); }
          else demandeNonEnvoyee(texte);
          return;
        }
        render();
        if (r.status === 429) return montrerFormulaire(texte, message(r) || t('errBusy'));
        if (r.status === 400 || r.status === 422) return montrerFormulaire(texte, message(r) || (code(r) === 'demande_vide' ? t('errShort') : t('errAction')));
        montrerFormulaire(texte, message(r) || t('errAction'));
      });
    }

    function revenir(n, bouton) {
      if (busy || !state || !version(n)) return;
      erreurChoix('');
      occupe(true);
      var nbAvant = state.versions.length, sigAvant = signature(state);
      appel('POST', API.revenir, { version: state.cur, vers: n }, 20000).then(function (r) {
        occupe(false);
        if ((r.status === 200 || r.status === 409) && accepte(r)) {
          var rep = render();
          if (r.status === 409 && state.statut === 'en_attente') erreurChoix(message(r) || t('errStale'));
          apres(rep, nbAvant, r.status === 409 ? message(r) : '');
          return;
        }
        if (horsService(r, true)) return;
        var echec = function () {
          erreurChoix(r.status === 0 ? (horsLigne() ? t('errNetworkText') : t('errDownText')) : (message(r) || t('errAction')));
          // Visible = dans la page, affiché, et pas dans une version repliée (<details> fermé : Chrome garde une boîte, offsetParent ne suffit pas)
          var vu = function (x) { return !!x && document.body.contains(x) && x.offsetParent !== null && !x.closest('details:not([open])'); };
          var b2 = vu(bouton) ? bouton : Array.prototype.filter.call(log.querySelectorAll('[data-pl-revert="' + n + '"]'), vu)[0];
          if (b2) b2.focus(); else if (!btnValidate.hidden) btnValidate.focus();
        };
        if (r.status === 0 || r.status >= 500) return relire(nbAvant, sigAvant, echec);
        echec();
      });
    }

    // ---------- Démonstration (éditeur de thème uniquement : paroles fictives, aucun appel réseau) ----------
    var demoEtat = null;
    function demoVersion(n, par, nouveau, resume) {
      var refrain = { titre: 'Refrain', refrain: true, vers: [{ t: 'Adam, Adam, capitaine de l’espace' }, { t: 'Rien ne t’arrête, t’as du courage et de l’audace' }] };
      var c2 = nouveau
        ? { t: 'Ils font la course aux comètes, Pompon le chat est du voyage', nouveau: true, segments: [{ t: 'Ils font la course aux comètes, ', nouveau: false }, { t: 'Pompon', nouveau: true }, { t: ' ', nouveau: false }, { t: 'le', nouveau: true }, { t: ' ', nouveau: false }, { t: 'chat est du voyage', nouveau: true }] }
        : { t: 'Ils font la course aux comètes et saluent la lune au passage' };
      return { n: n, par: par, titre: 'Adam, capitaine de l’espace', resume: resume || null, sections: [
        { titre: 'Couplet 1', vers: [{ t: 'Trois, deux, un, décollage ! Adam enfile son casque argenté' }, { t: 'Avec Pixel, son petit chien, il part explorer la voie lactée' }] },
        refrain,
        { titre: 'Couplet 2', vers: [c2, { t: 'Sept ans et déjà le héros du plus beau des voyages' }] },
        refrain,
        { titre: 'Final', vers: [{ t: 'Trois, deux, un… Adam !' }] }
      ] };
    }
    function demoAppel(chemin, corps) {
      if (!demoEtat) {
        demoEtat = { prenom: 'Adam', statut: 'en_attente', version_courante: 1, retouches_max: 3, retouches_restantes: 3,
          questions: ['Le prénom sera chanté « A-dam ». C’est bien ça ?'], versions: [demoVersion(1, 'tadasong')],
          fil: [{ de: 'tadasong', type: 'version', version: 1 }] };
      }
      var e = demoEtat, delai = 500;
      if (chemin === API.valider) { e.statut = 'validees'; e.fil.push({ de: 'client', type: 'validation', version: e.version_courante }); }
      else if (chemin === API.revenir) {
        var src = e.versions.filter(function (v) { return v.n === corps.vers; })[0];
        var nr = e.versions.length + 1;
        var copie = JSON.parse(JSON.stringify(src));
        copie.n = nr; copie.par = 'client';
        e.versions.push(copie);
        e.version_courante = nr;
        e.fil.push({ de: 'client', type: 'retour', version: nr, texte: 'Retour à la version ' + corps.vers + '.' });
      } else if (chemin === API.modifier) {
        delai = 1800;
        e.fil.push({ de: 'client', type: 'demande', texte: corps.demande });
        if (e.retouches_restantes <= 0) {
          e.statut = 'a_revoir';
          e.fil.push({ de: 'tadasong', type: 'message', texte: 'Vous avez utilisé vos retouches automatiques. Votre demande est transmise à notre équipe, qui vous répond par email très vite.' });
        } else {
          var n = e.versions.length + 1;
          e.versions.push(demoVersion(n, 'ia', true, 'démo : un vers du 2e couplet est réécrit (sur la vraie page, l’IA suit votre demande).'));
          e.version_courante = n;
          e.retouches_restantes--;
          e.fil.push({ de: 'ia', type: 'version', version: n, texte: e.versions[n - 1].resume });
        }
      }
      e.actions = { valider: e.statut === 'en_attente' || e.statut === 'a_revoir', modifier: e.statut === 'en_attente',
        modifier_par_ia: e.statut === 'en_attente' && e.retouches_restantes > 0, revenir: e.statut === 'en_attente' && e.versions.length > 1 };
      var copieEtat = JSON.parse(JSON.stringify(e));
      return new Promise(function (resolve) { setTimeout(function () { if (vivant) resolve({ status: 200, data: { ok: true, code: 'ok', etat: copieEtat } }); }, delai); });
    }

    // ---------- Exemples à compléter : « Ajouter [nom du doudou] dans le 2e couplet » ----------
    var CROCHETS = /\[[^\]\n]{1,60}\]/g;
    var gabarits = []; // mots entre crochets des exemples (lus après la mise en forme typographique, plus bas)
    function lireGabarits() {
      Array.prototype.forEach.call(root.querySelectorAll('[data-pl-example]'), function (b) {
        (b.textContent.match(CROCHETS) || []).forEach(function (g) { if (gabarits.indexOf(g) < 0) gabarits.push(g); });
      });
    }
    function selectionner(debut, m) {
      try { textarea.setSelectionRange(debut + m.index, debut + m.index + m[0].length); } catch (e) {}
    }

    // ---------- Événements ----------
    function sur(cible, type, fn) { cible.addEventListener(type, fn); ecouteurs.push([cible, type, fn]); }
    sur(btnValidate, 'click', valider);
    sur(btnChange, 'click', function () { erreurChoix(''); montrerFormulaire(null, ''); });
    sur(btnCancel, 'click', function () { erreurForm(''); montrerChoix(); btnChange.focus(); });
    sur(textarea, 'input', function () { majCompte(); if (!formErr.hidden && textarea.value.trim().length >= 3) erreurForm(''); });
    sur(form, 'submit', function (ev) {
      ev.preventDefault();
      if (busy) return;
      var texte = textarea.value.replace(/^\s+|\s+$/g, '');
      if (texte.replace(/\s/g, '').length < 3) { erreurForm(t('errShort')); textarea.focus(); return; }
      for (var i = 0; i < gabarits.length; i++) { // exemple inséré sans être complété
        var at = textarea.value.indexOf(gabarits[i]);
        if (at >= 0) { erreurForm(t('errPlaceholder')); textarea.focus(); selectionner(0, { index: at, 0: gabarits[i] }); return; }
      }
      modifier(texte.slice(0, 500));
    });
    sur(root, 'click', function (ev) {
      var ex = ev.target.closest && ev.target.closest('[data-pl-example]');
      if (ex) {
        var cur = textarea.value.replace(/\s+$/, '');
        var debut = cur ? cur.length + 1 : 0;
        textarea.value = ((cur ? cur + '\n' : '') + ex.textContent.trim()).slice(0, 500);
        majCompte();
        textarea.focus();
        var m = /\[[^\]\n]{1,60}\]/.exec(textarea.value.slice(debut));
        if (m) selectionner(debut, m); // le mot entre crochets est sélectionné : il suffit de taper
        return;
      }
      var rv = ev.target.closest && ev.target.closest('[data-pl-revert]');
      if (rv) revenir(parseInt(rv.getAttribute('data-pl-revert'), 10), rv);
    });
    sur(btnRetry, 'click', function () { charger(true); });
    sur(textarea, 'keydown', function (ev) {
      // Ctrl/Cmd + Entrée envoie ; Échap annule
      if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); if (form.requestSubmit) form.requestSubmit(); else btnSend.click(); }
      if (ev.key === 'Escape') { ev.preventDefault(); btnCancel.click(); }
    });

    // Textes fixes de la section (réglages) : mêmes espaces insécables
    (function () {
      var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n, liste = [];
      while ((n = w.nextNode())) { if (!n.parentNode.closest('script, style, textarea')) liste.push(n); }
      liste.forEach(function (x) { var v = nb(x.nodeValue); if (v !== x.nodeValue) x.nodeValue = v; });
    })();
    lireGabarits();
    majCompte();
    charger(false);

    return {
      destroy: function () {
        vivant = false;
        stopPoll();
        ecouteurs.forEach(function (x) { x[0].removeEventListener(x[1], x[2]); });
        ecouteurs = [];
      }
    };
  }
})();
