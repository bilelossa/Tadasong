/* Tadasong — questionnaire de commande (/pages/creer). JS natif, sans dépendance.
   - 7 étapes, une question par écran, validation en ligne (jamais d'alert()) ;
   - réponses gardées dans le navigateur (localStorage) : un rechargement ne perd rien ;
   - ?pack=chanson|clip|premium présélectionne le pack ; ?mode=paroles ouvre « J’écris mes paroles » ;
   - pack ou option pas en vente : désactivé (« Bientôt disponible ») ;
   - à la fin : /cart/add.js (pack + options, propriétés lisibles ; envoi cadeau recopié sur la
     ligne de la chanson) puis /cart/update.js (attributs : renonciation, cadeau), puis
     redirection vers /checkout. Le panier n'est jamais vidé : seules les lignes de CETTE
     commande (même _commande_id) sont remplacées ;
   - redémarre tout seul quand l'éditeur de thème recharge la section. */
(function () {
  'use strict';

  // Le fichier peut être exécuté deux fois (éditeur de thème) : une seule copie du module.
  if (window.TadasongQuiz) { window.TadasongQuiz.scan(document); return; }

  var STORE_KEY = 'tadasong:creer:v1';
  var MAX_AGE = 30 * 24 * 3600 * 1000; // réponses oubliées après 30 jours
  var TOTAL = 7;
  var MAX_CHIPS = 3;
  var LYRICS_MAX = 600;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* Démarrage, et redémarrage quand l'éditeur de thème recharge la section
     (sinon « Continuer » enverrait le formulaire tel quel). */
  function scan(scope) {
    $$('[data-quiz]', scope).forEach(function (root) {
      if (!root.__tadaQuiz) root.__tadaQuiz = createQuiz(root) || { destroy: function () {} };
    });
  }
  function destroyIn(scope) {
    $$('[data-quiz]', scope).forEach(function (root) {
      if (root.__tadaQuiz) root.__tadaQuiz.destroy();
      root.__tadaQuiz = null;
    });
  }
  window.TadasongQuiz = { scan: scan };
  document.addEventListener('shopify:section:load', function (e) { scan(e.target); });
  document.addEventListener('shopify:section:unload', function (e) { destroyIn(e.target); });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { scan(document); });
  else scan(document);

  function createQuiz(root) {
    var form = root.querySelector('[data-quiz-form]');
    if (!form) return null;

    var panels = {};
    $$('.quiz-step', form).forEach(function (p) { panels[p.getAttribute('data-step')] = p; });

    var ui = {
      count: $('[data-count]', form),
      stepName: $('[data-step-name]', form),
      bar: $('[data-progress]', form),
      segs: $$('.quiz-seg', form),
      back: $('[data-back]', form),
      next: $('[data-next]', form),
      nextLabel: $('[data-next-label]', form),
      nextShort: $('[data-next-short]', form),
      pay: $('[data-pay]', form),
      payLabel: $('[data-pay-label]', form),
      submitError: $('[data-submit-error]', form),
      recap: $('[data-recap]', form),
      restored: $('[data-restored]', form),
      live: $('[data-live]', form),
      counterLive: $('[data-counter-live]', form),
      program: $$('[data-goto]', root),
      lines: $('[data-lines]', root),
      resetBtn: $('[data-reset]', root),
      resetConfirm: $('[data-reset-confirm]', root),
      closed: $('[data-closed]', form),
      nav: $('[data-nav]', form)
    };
    var payDefault = ui.payLabel ? ui.payLabel.textContent : 'Valider et payer';
    var restoredTextEl = $('[data-restored-text]', form);
    var restoredDefault = restoredTextEl ? restoredTextEl.textContent : '';
    var designMode = root.getAttribute('data-design-mode') === 'true';

    var state = freshState();
    var editingFromRecap = false;
    var busy = false;
    var seen = {};          // écrans déjà affichés (pour ne pas montrer d'erreurs sur un écran jamais vu)
    var savedData = {};     // réponses retrouvées, pour réappliquer un pack redevenu disponible
    var pendingPack = '';   // ?pack= demandé alors que le pack n'était pas (encore) disponible

    function freshState() {
      return { v: 1, id: newId(), step: 1, furthest: 1, savedAt: 0, data: {}, custom: { passions: [], qualites: [] } };
    }

    function newId() {
      var a = '';
      try {
        var buf = new Uint8Array(4);
        window.crypto.getRandomValues(buf);
        for (var i = 0; i < buf.length; i++) a += ('0' + buf[i].toString(16)).slice(-2);
      } catch (e) { a = Math.random().toString(16).slice(2, 10); }
      return 'TS-' + Date.now().toString(36).toUpperCase() + '-' + a.toUpperCase();
    }

    /* ------------------------------------------------------------------
       Lecture des champs
       ------------------------------------------------------------------ */
    function q(name) { return '[name="' + name + '"]'; }
    function radioVal(name) { var c = $(q(name) + ':checked', form); return c ? c.value : ''; }
    function isChecked(name) { var c = $(q(name), form); return !!(c && c.checked); }
    function text(name) { var el = $(q(name), form); return el ? String(el.value || '').trim() : ''; }
    function multi(name) { return $$(q(name) + ':checked', form).map(function (i) { return i.value; }); }
    function mode() { return radioVal('mode') === 'b' ? 'b' : 'a'; }
    function packInput() { return $('input[name="pack"]:checked', form); }
    function optionInputs() { return $$('.q-option > input[type="checkbox"]', form); }
    function prenom() { return text('prenom'); }
    function who() { return prenom() || 'la star'; }
    function genderKey() { var g = radioVal('genre'); return g === 'il' ? 'm' : (g === 'elle' ? 'f' : 'n'); }

    /* ------------------------------------------------------------------
       Prix : même format que le filtre Liquid « money » de la boutique
       (on part d'un exemple rendu par Liquid : 123456 → « 1 234,56 € »)
       ------------------------------------------------------------------ */
    var formatMoney = (function () {
      var sample = root.getAttribute('data-money-sample') || '';
      var currency = root.getAttribute('data-currency') || 'EUR';
      var m = sample.match(/\d[\d.,'\s  ]*\d/);
      if (!m) {
        return function (cents) {
          try { return new Intl.NumberFormat('fr-FR', { style: 'currency', currency: currency }).format(cents / 100); }
          catch (e) { return (cents / 100).toFixed(2).replace('.', ',') + ' €'; }
        };
      }
      var num = m[0];
      var prefix = sample.slice(0, m.index);
      var suffix = sample.slice(m.index + num.length);
      var dec = num.match(/([.,])(\d{2})$/);
      var decSep = dec ? dec[1] : '';
      var intPart = dec ? num.slice(0, -3) : num;
      var thou = intPart.match(/\D/);
      var thouSep = thou ? thou[0] : '';
      return function (cents) {
        cents = Math.round(Number(cents) || 0);
        var neg = cents < 0; cents = Math.abs(cents);
        var i, d = '';
        // montant rond sans décimales, comme snippets/price.liquid : « 99 € »
        if (decSep) { i = String(Math.floor(cents / 100)); d = cents % 100 ? decSep + ('0' + (cents % 100)).slice(-2) : ''; }
        else i = String(Math.round(cents / 100));
        if (thouSep) i = i.replace(/\B(?=(\d{3})+(?!\d))/g, thouSep);
        return prefix + (neg ? '-' : '') + i + d + suffix;
      };
    })();

    function totalCents() {
      var t = 0, p = packInput();
      if (p) t += Number(p.getAttribute('data-price')) || 0;
      optionInputs().forEach(function (o) { if (o.checked) t += Number(o.getAttribute('data-price')) || 0; });
      return t;
    }

    function updateTotals() {
      var label = packInput() ? formatMoney(totalCents()) : '—';
      $$('[data-total]', root).forEach(function (el) { el.textContent = label; });
      renderLines();
      fitNav();
    }

    /* Barre du bas : quand « Retour », le total et le bouton ne tiennent pas dans la largeur (petit écran,
       total long comme « 123,70 CHF », « Revenir au récapitulatif »), on la resserre par paliers au lieu de déborder :
       is-tight (disposition mobile), is-tighter (espaces réduits, sans flèche), is-tightest (total sur sa propre ligne).
       « Ne tient pas » = le bouton déborde, ou mange plus de la moitié de la marge de droite. Si tout tient : aucune classe. */
    var NAV_LEVELS = ['is-tight', 'is-tighter', 'is-tightest'];
    function navOverflows(n) {
      var cs = window.getComputedStyle(n), r = n.getBoundingClientRect();
      if (!r.width) return false;
      var limit = r.right - (parseFloat(cs.paddingRight) || 0) / 2 - (parseFloat(cs.borderRightWidth) || 0) + 0.5;
      return Array.prototype.some.call(n.children, function (el) {
        return !el.hidden && el.getClientRects().length > 0 && el.getBoundingClientRect().right > limit;
      });
    }
    function fitNav() {
      var n = ui.nav;
      if (!n) return;
      NAV_LEVELS.forEach(function (c) { n.classList.remove(c); });
      for (var i = 0; i < NAV_LEVELS.length && navOverflows(n); i++) n.classList.add(NAV_LEVELS[i]);
    }
    var fitFrame = 0;
    function onResize() {
      if (fitFrame) return;
      fitFrame = requestAnimationFrame(function () { fitFrame = 0; fitNav(); });
    }

    function renderLines() {
      if (!ui.lines) return;
      ui.lines.textContent = '';
      var p = packInput();
      if (!p) return;
      addLine(p.getAttribute('data-label'), p.getAttribute('data-price-label'));
      optionInputs().forEach(function (o) {
        if (o.checked) addLine(o.getAttribute('data-label'), '+ ' + o.getAttribute('data-price-label'));
      });
      function addLine(name, price) {
        var row = document.createElement('p');
        row.className = 'quiz-line';
        var a = document.createElement('span'); a.textContent = name;
        var b = document.createElement('strong'); b.textContent = price;
        row.appendChild(a); row.appendChild(b);
        ui.lines.appendChild(row);
      }
    }

    /* ------------------------------------------------------------------
       Sauvegarde locale
       ------------------------------------------------------------------ */
    function collect() {
      var d = {};
      $$('input, textarea, select', form).forEach(function (el) {
        var n = el.name;
        if (!n || el.hasAttribute('data-nosave')) return;
        if (el.type === 'radio') {
          if (el.checked) d[n] = el.value;
          else if (!(n in d)) d[n] = '';
        } else if (el.type === 'checkbox') {
          if (el.hasAttribute('data-multi')) { d[n] = d[n] || []; if (el.checked) d[n].push(el.value); }
          else d[n] = el.checked;
        } else d[n] = el.value;
      });
      return d;
    }

    function applyData(d) {
      $$('input, textarea, select', form).forEach(function (el) {
        var n = el.name;
        if (!n || el.hasAttribute('data-nosave') || !(n in d)) return;
        if (el.disabled && (el.type === 'radio' || el.type === 'checkbox')) { el.checked = false; return; } // pack ou option indisponible
        var v = d[n];
        if (el.type === 'radio') el.checked = el.value === v;
        else if (el.type === 'checkbox') el.checked = el.hasAttribute('data-multi') ? (Array.isArray(v) && v.indexOf(el.value) > -1) : !!v;
        else el.value = typeof v === 'string' ? v : '';
      });
    }

    var saveTimer = null;
    function save() {
      clearTimeout(saveTimer);
      state.data = collect();
      state.savedAt = Date.now();
      try { window.localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) { /* stockage indisponible : tant pis */ }
    }
    function saveSoon() { clearTimeout(saveTimer); saveTimer = setTimeout(save, 250); }

    function load() {
      try {
        var raw = window.localStorage.getItem(STORE_KEY);
        if (!raw) return null;
        var s = JSON.parse(raw);
        if (!s || s.v !== 1 || !s.data || Date.now() - (s.savedAt || 0) > MAX_AGE) return null;
        return s;
      } catch (e) { return null; }
    }
    function forget() { try { window.localStorage.removeItem(STORE_KEY); } catch (e) {} }

    /* ------------------------------------------------------------------
       Puces : maximum 3, ajout libre, qualités accordées (il / elle / neutre)
       ------------------------------------------------------------------ */
    function chipLabel(input) {
      if (input.hasAttribute('data-n')) return input.getAttribute('data-' + genderKey()) || input.value;
      return input.value;
    }

    function updateGender() {
      $$('input[name="qualites"][data-n]', form).forEach(function (i) {
        var span = i.nextElementSibling;
        if (span) span.textContent = chipLabel(i);
      });
    }

    function updateMaxGroup(group) {
      var box = $('[data-max-group="' + group + '"]', form);
      if (!box) return;
      var n = multi(group).length;
      var counter = $('[data-max-count="' + group + '"]', form);
      if (counter) counter.textContent = n;
      var chips = $('[data-chips="' + group + '"]', form);
      if (chips) chips.classList.toggle('is-full', n >= MAX_CHIPS);
    }

    function maxMessage(group) {
      return group === 'passions'
        ? '3 passions maximum : retirez-en une pour en choisir une autre.'
        : '3 qualités maximum : retirez-en une pour en choisir une autre.';
    }

    function showGroupNote(group, msg) {
      var e = document.getElementById('err-' + group);
      if (!e) return;
      e.textContent = msg;
      e.hidden = !msg;
    }

    function addChip(group, label, check) {
      label = String(label || '').replace(/\s+/g, ' ').trim().slice(0, 40);
      if (!label) return null;
      var chips = $('[data-chips="' + group + '"]', form);
      if (!chips) return null;
      var low = label.toLowerCase();
      var existing = $$('input', chips).filter(function (i) {
        return i.value.toLowerCase() === low || chipLabel(i).toLowerCase() === low;
      })[0];
      var input = existing;
      if (!input) {
        var lab = document.createElement('label');
        lab.className = 'q-chip q-chip--custom';
        input = document.createElement('input');
        input.className = 'q-input-hidden';
        input.type = 'checkbox';
        input.name = group;
        input.value = label;
        input.setAttribute('data-multi', '');
        input.setAttribute('data-custom', '');
        var span = document.createElement('span');
        span.textContent = label;
        lab.appendChild(input); lab.appendChild(span);
        chips.appendChild(lab);
        if (state.custom[group].indexOf(label) < 0) state.custom[group].push(label);
      }
      if (check && !input.checked) {
        if (multi(group).length >= MAX_CHIPS) showGroupNote(group, maxMessage(group));
        else { input.checked = true; showGroupNote(group, ''); }
      }
      updateMaxGroup(group);
      clearError('histoire');
      return input;
    }

    function removeCustomChips() {
      $$('.q-chip--custom', form).forEach(function (c) { c.parentNode.removeChild(c); });
    }

    /* ------------------------------------------------------------------
       Affichages conditionnels, prénom, compteurs
       ------------------------------------------------------------------ */
    function updateConditionals() {
      $$('[data-show-when]', form).forEach(function (el) {
        var parts = el.getAttribute('data-show-when').split('=');
        var input = $(q(parts[0]), form);
        var cur = input && input.type === 'checkbox' ? (input.checked ? 'on' : '') : radioVal(parts[0]);
        el.hidden = cur !== parts[1];
      });
      // case « me remercier par email » : pour tout cadeau, sauf l'envoi direct signé « Anonyme »
      $$('[data-thanks]', form).forEach(function (el) { el.hidden = giftAnonymous(); });
    }

    function updatePrenom() {
      var p = prenom();
      $$('[data-prenom]', root).forEach(function (el) { el.textContent = p || el.getAttribute('data-fallback') || ''; });
      // case « me remercier par email » : prénom du destinataire de l'envoi direct, sinon celui de la star
      var g = (isChecked('gift') && text('gift_prenom')) || p;
      $$('[data-gift-prenom]', root).forEach(function (el) { el.textContent = g || el.getAttribute('data-fallback') || ''; });
    }

    var counterAnnounced = {};
    function updateCounter(ta, announce) {
      var c = $('[data-counter="' + ta.name + '"]', form);
      if (!c) return;
      var n = ta.value.length;
      var nEl = $('[data-n]', c);
      if (nEl) nEl.textContent = n;
      c.classList.toggle('is-near', n >= LYRICS_MAX - 60);
      if (announce && ui.counterLive) {
        if (n >= LYRICS_MAX && !counterAnnounced[ta.name]) {
          counterAnnounced[ta.name] = true;
          ui.counterLive.textContent = 'Limite de ' + LYRICS_MAX + ' caractères atteinte.';
        } else if (n < LYRICS_MAX) counterAnnounced[ta.name] = false;
      }
    }

    /* Date d'envoi du cadeau : la chanson est livrée en 48 h (24 h avec Express), donc pas d'envoi
       programmé avant maintenant + 48 h (ou + 24 h), arrondi à l'heure pile suivante (14 h 37 → 15 h). */
    var DELAY_H = 48, DELAY_EXPRESS_H = 24;
    function pad(n) { return ('0' + n).slice(-2); }
    function ymd(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
    function hm(d) { return pad(d.getHours()) + ':' + pad(d.getMinutes()); }
    function giftDelay() { return isChecked('opt_express') ? DELAY_EXPRESS_H : DELAY_H; }
    function giftMin() {
      var d = new Date(Date.now() + giftDelay() * 3600 * 1000);
      if (d.getMinutes() || d.getSeconds() || d.getMilliseconds()) { d.setMinutes(0, 0, 0); d.setHours(d.getHours() + 1); }
      return d;
    }
    // « jeudi 3 octobre à 15 h » (l'année seulement si ce n'est pas l'année en cours) ;
    // à 0 h pile, le jour seul (« samedi 3 octobre » : toute la journée convient), ni « à 0 h » ni « minuit », ambigu
    function humanMoment(d) {
      var o = { weekday: 'long', day: 'numeric', month: 'long' }, day;
      if (d.getFullYear() !== new Date().getFullYear()) o.year = 'numeric';
      try { day = d.toLocaleDateString('fr-FR', o).replace(/(^|\s)1(\s)/, '$11er$2'); } catch (e) { day = ymd(d); }
      if (!d.getHours() && !d.getMinutes()) return day;
      return day + ' à ' + d.getHours() + '\u00a0h' + (d.getMinutes() ? '\u00a0' + pad(d.getMinutes()) : '');
    }
    function giftDelayText() {
      return giftDelay() === DELAY_EXPRESS_H ? 'avec l’option Express, la chanson est livrée en 24\u00a0h' : 'la chanson est livrée en 48\u00a0h';
    }
    // calendrier (min) et texte d'aide sous la date
    function setDateMin() {
      var min = giftMin();
      var d = $(q('gift_date'), form);
      if (d) d.min = ymd(min);
      var help = $('[data-gift-min-help]', form);
      if (help) {
        var t = giftDelayText();
        help.textContent = t.charAt(0).toUpperCase() + t.slice(1) + '\u00a0: l’envoi peut être programmé à partir du ' + humanMoment(min) + '.';
      }
    }
    // date et heure choisies : message d'erreur, ou '' si le moment convient (ou s'il manque la date ou l'heure)
    function giftDateError() {
      var dt = text('gift_date'), tm = text('gift_time');
      if (!dt || !tm) return '';
      var when = new Date(dt + 'T' + tm);
      if (isNaN(when.getTime())) return 'Cette date n’est pas valide.';
      var min = giftMin();
      if (when.getTime() >= min.getTime()) return '';
      if (when.getTime() < Date.now()) return 'Ce moment est déjà passé : choisissez un envoi à partir du ' + humanMoment(min) + '.';
      return 'Trop tôt : ' + giftDelayText() + '. Choisissez un envoi à partir du ' + humanMoment(min) + '.';
    }
    // « À une date précise » avec date et heure vides : on propose le premier moment possible, entre 8 h et 21 h
    function proposeGiftDate() {
      var dEl = $(q('gift_date'), form), tEl = $(q('gift_time'), form);
      if (!dEl || !tEl || dEl.value || tEl.value) return;
      var d = giftMin();
      if (d.getHours() < 8) d.setHours(8, 0, 0, 0);
      else if (d.getHours() > 21) { d.setDate(d.getDate() + 1); d.setHours(8, 0, 0, 0); }
      dEl.value = ymd(d);
      tEl.value = hm(d);
    }
    // date et heure remplies : on dit tout de suite si le moment est trop tôt (ou on efface l'erreur)
    function liveGiftDate() {
      setDateMin();
      if (!isChecked('gift') || radioVal('gift_when') !== 'date' || !text('gift_date') || !text('gift_time')) return;
      var msg = giftDateError();
      var box = document.getElementById('err-gift_date');
      if (!box) return;
      if (!msg) { clearError('gift_date'); return; }
      if (box.hidden || box.textContent !== msg) announce(msg);
      box.textContent = msg; box.hidden = false;
      $$(q('gift_date'), form).forEach(function (f) { f.setAttribute('aria-invalid', 'true'); });
    }

    function refreshAll() {
      updateGender();
      updateMaxGroup('passions');
      updateMaxGroup('qualites');
      updateConditionals();
      updatePrenom();
      $$('textarea[data-counter], .q-lyrics', form).forEach(function (t) { updateCounter(t, false); });
      updateTotals();
      updateProgress();
    }

    /* ------------------------------------------------------------------
       Validation (messages en ligne, en français)
       ------------------------------------------------------------------ */
    var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

    function errorsFor(step) {
      var e = [];
      function need(name, msg) { if (!text(name)) e.push([name, msg]); }
      switch (step) {
        case 1:
          if (!packInput()) {
            e.push(['pack', $('input[name="pack"]:not(:disabled)', form)
              ? 'Choisissez un pack pour continuer.'
              : 'Les commandes ouvrent très bientôt : aucun pack n’est disponible pour le moment.']);
          }
          break;
        case 2:
          need('prenom', 'Indiquez son prénom : c’est la star de la chanson !');
          var age = text('age');
          if (age && !(/^\d{1,3}$/.test(age) && Number(age) <= 120)) e.push(['age', 'Indiquez un âge en chiffres (ou laissez vide).']);
          if (!radioVal('genre')) e.push(['genre', 'Choisissez « il », « elle » ou « neutre » : c’est pour accorder les paroles.']);
          break;
        case 3:
          if (!radioVal('mode')) e.push(['mode', 'Choisissez qui écrit les paroles.']);
          break;
        case 4:
          if (mode() === 'b') {
            need('couplet1', 'Écrivez le couplet 1.');
            need('refrain', 'Écrivez le refrain.');
            need('couplet2', 'Écrivez le couplet 2.');
            ['couplet1', 'refrain', 'couplet2', 'pont'].forEach(function (n) {
              if (text(n).length > LYRICS_MAX) e.push([n, LYRICS_MAX + ' caractères maximum.']);
            });
            if (!radioVal('chanter')) e.push(['chanter', 'Choisissez : chanter tel quel, ou adapter pour la rime.']);
            if (!isChecked('auteur')) e.push(['auteur', 'Cochez cette case pour confirmer que vous êtes l’auteur de ces paroles.']);
          } else if (!multi('passions').length && !multi('qualites').length && !text('entourage') && !text('anecdotes')) {
            e.push(['histoire', 'Dites-nous au moins une chose sur ' + who() + ' : une passion, une qualité, ses proches ou une anecdote.']);
          }
          break;
        case 5:
          if (!radioVal('style')) e.push(['style', 'Choisissez un style de musique.']);
          if (!radioVal('voix')) e.push(['voix', 'Choisissez une voix.']);
          if (!radioVal('ton')) e.push(['ton', 'Choisissez un ton.']);
          break;
        case 6:
          if (isChecked('gift')) {
            need('gift_prenom', 'Indiquez le prénom du destinataire.');
            var mail = text('gift_email');
            if (!mail) e.push(['gift_email', 'Indiquez l’adresse email du destinataire.']);
            else if (!EMAIL_RE.test(mail)) e.push(['gift_email', 'Cette adresse semble incomplète (exemple : prenom@exemple.fr).']);
            if (radioVal('gift_when') === 'date') {
              var dt = text('gift_date'), tm = text('gift_time');
              if (!dt) e.push(['gift_date', 'Choisissez la date d’envoi.']);
              if (!tm) e.push(['gift_time', 'Choisissez l’heure d’envoi.']);
              var dateErr = giftDateError(); // pas avant maintenant + 48 h (+ 24 h avec Express)
              if (dateErr) e.push(['gift_date', dateErr]);
            }
            if (radioVal('gift_sign') === 'nom' && !text('gift_sign_name')) e.push(['gift_sign_name', 'Indiquez qui signe le cadeau, ou choisissez « Anonyme ».']);
          }
          break;
        case 7:
          if (!isChecked('waiver')) e.push(['waiver', 'Cochez cette case pour valider la commande : elle est obligatoire pour un contenu numérique personnalisé.']);
          break;
      }
      return e;
    }

    function isValid(step) { return errorsFor(step).length === 0; }

    function focusTarget(key) {
      if (key === 'histoire') return $('input[name="passions"]', form);
      return $(q(key), form);
    }

    function clearError(key) {
      var box = document.getElementById('err-' + key);
      if (box && !box.hidden) { box.hidden = true; box.textContent = ''; }
      $$(q(key), form).forEach(function (f) { f.removeAttribute('aria-invalid'); });
    }

    function clearErrors(panel) {
      $$('.q-error', panel).forEach(function (b) {
        if (b.getAttribute('role') === 'status') return; // notes « 3 maximum »
        b.hidden = true; b.textContent = '';
      });
      $$('[aria-invalid]', panel).forEach(function (f) { f.removeAttribute('aria-invalid'); });
    }

    function validateStep(step, display) {
      if (step === 6) setDateMin();
      var errs = errorsFor(step);
      if (!display) return errs.length === 0;
      var panel = panelFor(step);
      clearErrors(panel);
      errs.forEach(function (er) {
        var box = document.getElementById('err-' + er[0]);
        if (box) { box.textContent = er[1]; box.hidden = false; }
        $$(q(er[0]), form).forEach(function (f) { f.setAttribute('aria-invalid', 'true'); });
      });
      if (errs.length) {
        announce(errs.length > 1 ? errs[0][1] + ' (' + errs.length + ' réponses à compléter)' : errs[0][1]);
        var t = focusTarget(errs[0][0]);
        if (t) {
          try { t.focus({ preventScroll: true }); } catch (e) { t.focus(); }
          var vis = t.closest('.q-field, .q-group, .pack, .q-choice, label') || t;
          var r = vis.getBoundingClientRect();
          if (r.top < 90 || r.bottom > window.innerHeight - 100) {
            vis.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
          }
        }
      }
      return errs.length === 0;
    }

    function announce(msg) {
      if (!ui.live) return;
      ui.live.textContent = '';
      setTimeout(function () { ui.live.textContent = msg; }, 60);
    }

    /* ------------------------------------------------------------------
       Navigation entre les étapes
       ------------------------------------------------------------------ */
    var STEP_NAMES = { 1: 'Le pack', 2: 'Pour qui', 3: 'Les paroles', 5: 'La musique', 6: 'Options et cadeau', 7: 'Récapitulatif' };
    function stepName(n) { return n === 4 ? (mode() === 'b' ? 'Vos paroles' : 'Son histoire') : STEP_NAMES[n]; }
    function panelFor(step) { return step === 4 ? panels[mode() === 'b' ? '4b' : '4a'] : panels[String(step)]; }

    function updateProgress() {
      var s = state.step;
      if (ui.count) ui.count.textContent = 'Étape ' + s + ' sur ' + TOTAL;
      if (ui.stepName) ui.stepName.textContent = stepName(s);
      if (ui.bar) {
        ui.bar.setAttribute('aria-valuenow', s);
        ui.bar.setAttribute('aria-valuetext', 'Étape ' + s + ' sur ' + TOTAL + ' : ' + stepName(s));
      }
      ui.segs.forEach(function (seg, i) {
        seg.classList.toggle('is-done', i + 1 < s);
        seg.classList.toggle('is-current', i + 1 === s);
      });
      ui.program.forEach(function (b) {
        var n = Number(b.getAttribute('data-goto'));
        b.disabled = n > state.furthest || n === s;
        b.classList.toggle('is-current', n === s);
        b.classList.toggle('is-done', n < s || (n <= state.furthest && n !== s && isValid(n)));
        if (n === s) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
        var nameEl = $('[data-program-name]', b);
        if (nameEl && n === 4) nameEl.textContent = stepName(4);
      });
      form.setAttribute('data-current', s);
      if (ui.back) ui.back.hidden = s === 1;
      if (ui.next) ui.next.hidden = s === TOTAL;
      var back = editingFromRecap && s < TOTAL;
      if (ui.nextLabel) ui.nextLabel.textContent = back ? 'Revenir au récapitulatif' : (s === TOTAL - 1 ? 'Voir le récapitulatif' : 'Continuer');
      if (ui.nextShort) ui.nextShort.textContent = back ? 'Récapitulatif' : 'Continuer';
      fitNav();
    }

    function panelKey(step) { return step === 4 ? (mode() === 'b' ? '4b' : '4a') : String(step); }

    // l'écran contient-il déjà une réponse de la personne ? (les choix cochés par défaut ne comptent pas)
    function panelHasInput(panel) {
      return $$('input, textarea', panel).some(function (el) {
        if (!el.name || el.hasAttribute('data-add-input')) return false;
        if (el.type === 'radio' || el.type === 'checkbox') return el.checked && !el.defaultChecked;
        return !!String(el.value || '').trim();
      });
    }

    // amène la personne sur une étape incomplète ; les erreurs ne s'affichent que si elle l'a déjà vue
    // ou commencée (sinon : un écran neuf, sans reproches, et le titre de l'étape annoncé)
    function revealInvalid(step, dir) {
      var display = step === state.step || !!seen[panelKey(step)] || panelHasInput(panelFor(step));
      if (step !== state.step) show(step, dir);
      if (display) validateStep(step, true);
    }

    function show(step, dir, opts) {
      opts = opts || {};
      step = Math.max(1, Math.min(TOTAL, step));
      Object.keys(panels).forEach(function (k) { panels[k].hidden = true; panels[k].classList.remove('is-in-fwd', 'is-in-back'); });
      state.step = step;
      if (step > state.furthest) state.furthest = step;
      if (step === TOTAL) renderRecap();
      if (step === 6) setDateMin();
      var panel = panelFor(step);
      seen[panelKey(step)] = true;
      panel.hidden = false;
      if (dir && !reduce) {
        void panel.offsetWidth;
        panel.classList.add(dir > 0 ? 'is-in-fwd' : 'is-in-back');
      }
      if (ui.restored && opts.focus !== false) ui.restored.hidden = true;
      updateProgress();
      save();
      if (opts.focus !== false) {
        var top = form.getBoundingClientRect().top + window.pageYOffset - 88;
        if (window.pageYOffset > top + 4 || form.getBoundingClientRect().top > window.innerHeight * 0.6) {
          window.scrollTo({ top: Math.max(0, top), behavior: reduce ? 'auto' : 'smooth' });
        }
        var h = $('.quiz-q', panel);
        if (h) { try { h.focus({ preventScroll: true }); } catch (e) { h.focus(); } }
      }
    }

    function firstInvalid(from, to) {
      for (var s = from; s <= to; s++) if (!isValid(s)) return s;
      return 0;
    }

    function goNext() {
      if (!validateStep(state.step, true)) return;
      if (editingFromRecap) {
        var bad = firstInvalid(state.step + 1, TOTAL - 1);
        if (bad) { revealInvalid(bad, 1); return; }
        editingFromRecap = false;
        show(TOTAL, 1);
        return;
      }
      show(state.step + 1, 1);
    }

    function goTo(target) {
      if (target === state.step) return;
      if (target < state.step) { show(target, -1); return; }
      var bad = firstInvalid(state.step, target - 1);
      if (bad) { revealInvalid(bad, bad > state.step ? 1 : -1); return; }
      show(target, 1);
    }

    /* ------------------------------------------------------------------
       Récapitulatif
       ------------------------------------------------------------------ */
    var GENRE = { il: 'Il', elle: 'Elle', neutre: 'Neutre' };

    function occasionLabel() {
      var o = radioVal('occasion');
      if (o === 'Autre' && text('occasion_autre')) return 'Autre : ' + text('occasion_autre');
      return o;
    }
    function qualitesLabels() {
      return $$('input[name="qualites"]:checked', form).map(chipLabel);
    }
    function chanterLabel() {
      var c = radioVal('chanter');
      return c === 'tel' ? 'Tel quel' : (c === 'rime' ? 'Adapter pour la rime' : '');
    }
    function giftWhenLabel(machine) {
      if (radioVal('gift_when') !== 'date') return 'Dès que c’est prêt';
      var dt = text('gift_date'), tm = text('gift_time');
      var d = new Date(dt + 'T' + tm);
      if (isNaN(d.getTime())) return dt + ' ' + tm;
      var human;
      try { human = d.toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }) + ' à ' + tm; }
      catch (e) { human = dt + ' à ' + tm; }
      if (!machine) return human.charAt(0).toUpperCase() + human.slice(1);
      var off = -d.getTimezoneOffset(), sign = off >= 0 ? '+' : '-';
      off = Math.abs(off);
      var iso = dt + 'T' + tm + ':00' + sign + pad(Math.floor(off / 60)) + ':' + pad(off % 60);
      var tz = '';
      try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
      return human + (tz ? ' (' + tz + ')' : '') + ' – ' + iso;
    }
    function giftSignLabel() {
      return radioVal('gift_sign') === 'anonyme' ? 'Anonyme' : 'De la part de : ' + text('gift_sign_name');
    }
    // envoi direct signé « Anonyme » (sans envoi direct, l'acheteur partage lui-même le lien : jamais anonyme)
    function giftAnonymous() { return isChecked('gift') && radioVal('gift_sign') === 'anonyme'; }
    // accord pour le bouton « Remercier » de la page cadeau : envoi direct ou lien partagé, jamais pour un cadeau anonyme
    function giftThanks() {
      return !giftAnonymous() && isChecked('gift_thanks');
    }
    function giftThanksLabel() {
      if (giftAnonymous()) return 'Non (cadeau anonyme)';
      return giftThanks() ? 'Oui : l’email de votre commande sera visible sur sa page cadeau' : 'Non';
    }

    function renderRecap() {
      var box = ui.recap;
      if (!box) return;
      box.textContent = '';
      var p = packInput();
      block('Le pack', 1, [['Pack', p ? p.getAttribute('data-label') + ' · ' + p.getAttribute('data-price-label') : '']]);
      block('Pour qui', 2, [
        ['Prénom', prenom() + (text('prononciation') ? ' (' + text('prononciation') + ')' : '')],
        ['Âge', text('age') ? text('age') + ' ans' : ''],
        ['On dit', GENRE[radioVal('genre')] || ''],
        ['C’est', radioVal('lien')],
        ['Occasion', occasionLabel()],
        ['De la part de', text('de_la_part')]
      ]);
      block('Les paroles', 3, [['Écrites par', mode() === 'b' ? 'Vous' : 'Tadasong, d’après vos réponses']]);
      if (mode() === 'b') {
        block('Vos paroles', 4, [
          ['Couplet 1', text('couplet1')], ['Refrain', text('refrain')], ['Couplet 2', text('couplet2')], ['Pont', text('pont')],
          ['Chant', chanterLabel()]
        ]);
      } else {
        block('Son histoire', 4, [
          ['Passions', multi('passions').join(', ')], ['Qualités', qualitesLabels().join(', ')],
          ['Proches', text('entourage')], ['Anecdotes', text('anecdotes')],
          ['Mot de la fin', text('message_fin')], ['À éviter', text('a_eviter')]
        ]);
      }
      block('La musique', 5, [['Style', radioVal('style')], ['Voix', radioVal('voix')], ['Ton', radioVal('ton')]]);
      var opts = optionInputs().filter(function (o) { return o.checked; }).map(function (o) {
        var l = o.getAttribute('data-label') + ' (+ ' + o.getAttribute('data-price-label') + ')';
        if (o.name === 'opt_version2' && text('opt_version2_detail')) l += ' : ' + text('opt_version2_detail');
        return l;
      });
      var giftRows = isChecked('gift')
        ? [['Envoi direct', 'À ' + text('gift_prenom') + ' (' + text('gift_email') + ')'], ['Quand', giftWhenLabel(false)], ['Signé', giftSignLabel()],
           ['Remerciement par email', giftThanksLabel()], ['Message', text('gift_message')]]
        : [['Envoi direct', 'Non : vous recevez la chanson et l’offrez vous-même'], ['Remerciement par email', giftThanksLabel()]];
      block('Options et cadeau', 6, [['Options', opts.length ? opts.join('\n') : 'Aucune']].concat(giftRows));

      function block(title, step, rows) {
        var b = document.createElement('div'); b.className = 'recap-block';
        var head = document.createElement('div'); head.className = 'recap-head';
        var h = document.createElement('h3'); h.className = 'recap-title'; h.textContent = title;
        var edit = document.createElement('button');
        edit.type = 'button'; edit.className = 'recap-edit'; edit.textContent = 'Modifier';
        edit.setAttribute('data-edit', step);
        edit.setAttribute('aria-label', 'Modifier : ' + title);
        head.appendChild(h); head.appendChild(edit);
        var dl = document.createElement('dl'); dl.className = 'recap-list';
        rows.forEach(function (r) {
          if (!r[1]) return;
          var row = document.createElement('div'); row.className = 'recap-row';
          var dt = document.createElement('dt'); dt.textContent = r[0];
          var dd = document.createElement('dd'); dd.textContent = r[1];
          row.appendChild(dt); row.appendChild(dd); dl.appendChild(row);
        });
        b.appendChild(head); b.appendChild(dl); box.appendChild(b);
      }
    }

    /* ------------------------------------------------------------------
       Commande : panier puis paiement
       ------------------------------------------------------------------ */
    function lineProperties() {
      var props = {};
      function add(k, v) { v = v == null ? '' : String(v).trim(); if (v) props[k] = v; }
      var pack = packInput();
      add('Prénom', prenom());
      add('Prononciation', text('prononciation'));
      add('Âge', text('age') ? text('age') + ' ans' : '');
      add('Pour', GENRE[radioVal('genre')]);
      add('Lien', radioVal('lien'));
      add('Occasion', occasionLabel());
      add('De la part de', text('de_la_part'));
      if (mode() === 'b') {
        add('Mode', 'J’écris mes paroles');
        add('Paroles – Couplet 1', text('couplet1'));
        add('Paroles – Refrain', text('refrain'));
        add('Paroles – Couplet 2', text('couplet2'));
        add('Paroles – Pont', text('pont'));
        add('Chanter', chanterLabel());
        add('Auteur des paroles', 'Oui (déclaré par le client)');
      } else {
        add('Mode', 'On écrit pour vous');
        add('Passions', multi('passions').join(', '));
        add('Qualités', qualitesLabels().join(', '));
        add('Entourage', text('entourage'));
        add('Anecdotes', text('anecdotes'));
        add('Message de fin', text('message_fin'));
        add('À éviter', text('a_eviter'));
      }
      add('Style', radioVal('style'));
      add('Voix', radioVal('voix'));
      add('Ton', radioVal('ton'));
      if (pack && pack.value === 'premium') add('Photo', 'Facultative, à envoyer en réponse à l’email des paroles');
      if (isChecked('opt_version2')) add('2e version – souhait', text('opt_version2_detail'));
      // L'envoi cadeau est aussi recopié sur la ligne de CETTE chanson : avec deux chansons dans le
      // même panier, les attributs du panier ne peuvent en décrire qu'une (la dernière validée).
      if (isChecked('gift')) {
        var g = giftFields();
        Object.keys(g).forEach(function (k) { add(k, g[k]); });
      } else {
        // lien partagé par l'acheteur : l'accord « Remercier » vaut aussi pour la page de cette chanson
        add('Cadeau – remerciement par email', giftThanks() ? 'Oui' : 'Non');
      }
      props._commande_id = state.id;
      if (pack) props._pack = pack.value;
      return props;
    }

    var GIFT_KEYS = ['Cadeau – destinataire', 'Cadeau – email', 'Cadeau – message', 'Cadeau – envoi le', 'Cadeau – signature', 'Cadeau – remerciement par email', 'Cadeau – commande'];

    function giftFields() {
      return {
        'Cadeau – destinataire': text('gift_prenom'),
        'Cadeau – email': text('gift_email'),
        'Cadeau – message': text('gift_message'),
        'Cadeau – envoi le': giftWhenLabel(true),
        'Cadeau – signature': giftSignLabel(),
        // « Oui » : Claude mettra l'email de la commande sur la page cadeau (bouton « Remercier »)
        'Cadeau – remerciement par email': giftThanks() ? 'Oui' : 'Non'
      };
    }

    function cartAttributes(cart) {
      var a = { 'Renonciation rétractation': 'Oui – ' + new Date().toISOString() };
      if (isChecked('gift')) {
        var g = giftFields();
        Object.keys(g).forEach(function (k) { a[k] = g[k]; });
        a['Cadeau – commande'] = state.id;
      } else {
        var attrs = (cart && cart.attributes) || {};
        var owner = attrs['Cadeau – commande'] || '';
        // la chanson nommée dans « Cadeau – commande » est-elle encore dans le panier ? (panier lu avant l'ajout)
        var otherInCart = !!owner && owner !== state.id && ((cart && cart.items) || []).some(function (it) {
          return (it.properties || {})._commande_id === owner;
        });
        if (!otherInCart) {
          // pas d'envoi direct (lien partagé par l'acheteur) : seul l'accord « remerciement » est noté.
          // Un ancien envoi direct de CETTE chanson, ou d'une chanson retirée du panier depuis, est effacé ;
          // celui d'une autre chanson encore dans le panier n'est jamais touché.
          if (GIFT_KEYS.some(function (k) { return attrs[k]; })) GIFT_KEYS.forEach(function (k) { a[k] = ''; });
          a['Cadeau – remerciement par email'] = giftThanks() ? 'Oui' : 'Non';
          a['Cadeau – commande'] = state.id;
        }
      }
      return a;
    }

    function endpoint(attr, suffix) {
      var base = root.getAttribute(attr) || '';
      return base.replace(/\.js$/, '') + (suffix || '.js');
    }

    function requestJSON(url, body) {
      var opts = { method: body ? 'POST' : 'GET', credentials: 'same-origin', headers: { Accept: 'application/json' } };
      if (body) { opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(body); }
      return fetch(url, opts).then(function (r) {
        return r.text().then(function (t) {
          var j = null;
          try { j = t ? JSON.parse(t) : {}; } catch (e) { j = {}; }
          if (!r.ok) { var err = new Error('HTTP ' + r.status); err.status = r.status; err.data = j; throw err; }
          return j;
        });
      });
    }

    function setBusy(on) {
      busy = on;
      if (!ui.pay) return;
      ui.pay.disabled = on;
      if (on) ui.pay.setAttribute('aria-busy', 'true'); else ui.pay.removeAttribute('aria-busy');
      if (ui.payLabel) ui.payLabel.textContent = on ? 'Préparation du paiement…' : payDefault;
    }

    function showSubmitError(err) {
      var box = ui.submitError;
      if (!box) return;
      var status = err && err.status;
      var detail = err && err.data && (err.data.description || err.data.message);
      detail = typeof detail === 'string' ? detail : '';
      // le détail renvoyé par Shopify est en anglais : il va dans la console (support), pas à l'écran
      if (status) { try { window.console && console.warn('[Tadasong] panier refusé', status, detail); } catch (e) {} }
      var unavailable = status === 404 || (status === 422 && /variant|not found|introuvable|sold out|épuisé|unavailable|indisponible|not available/i.test(detail));
      var msg;
      if (!status) msg = 'Impossible de joindre la boutique. Vérifiez votre connexion internet, puis réessayez : vos réponses sont gardées.';
      else if (unavailable) msg = 'Ce pack ou cette option n’est pas disponible à la vente pour le moment. Vos réponses sont gardées : réessayez un peu plus tard.';
      else if (status === 422) msg = 'Le panier a refusé cette commande. Vos réponses sont gardées : réessayez, et si cela recommence, écrivez-nous en indiquant le code ci-dessous.';
      else if (status === 429) msg = 'Trop de tentatives d’un coup. Patientez quelques secondes, puis réessayez.';
      else msg = 'Une erreur est survenue pendant la préparation de votre commande. Réessayez : vos réponses sont gardées.';
      box.textContent = '';
      var p = document.createElement('span'); p.textContent = msg; box.appendChild(p);
      if (status) {
        var s = document.createElement('small'); s.textContent = 'Code d’erreur : ' + status + ' · référence ' + state.id;
        box.appendChild(s);
      }
      box.hidden = false;
      box.setAttribute('tabindex', '-1');
      try { box.focus({ preventScroll: true }); } catch (e) {}
      box.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
    }

    function submitOrder() {
      if (busy) return;
      for (var s = 1; s <= TOTAL; s++) {
        if (!isValid(s)) { revealInvalid(s, -1); return; }
      }
      var pack = packInput();
      var items = [{ id: Number(pack.getAttribute('data-variant')), quantity: 1, properties: lineProperties() }];
      var forName = prenom();
      optionInputs().forEach(function (o) {
        if (!o.checked) return;
        var props = { _pour: state.id };
        if (forName) props['Pour la chanson de'] = forName;
        items.push({ id: Number(o.getAttribute('data-variant')), quantity: 1, properties: props });
      });

      if (ui.submitError) ui.submitError.hidden = true;
      setBusy(true);
      save();
      var cartJs = endpoint('data-cart', '.js');
      var addJs = endpoint('data-cart-add', '.js');
      var updateJs = endpoint('data-cart-update', '.js');
      var rootUrl = (root.getAttribute('data-root') || '/').replace(/\/$/, '');

      requestJSON(cartJs)
        .then(function (cart) {
          // si cette commande a déjà été envoyée au panier (retour arrière depuis le paiement), on remplace ses lignes
          var updates = {}, n = 0;
          (cart.items || []).forEach(function (it) {
            var p = it.properties || {};
            if (p._commande_id === state.id || p._pour === state.id) { updates[it.key] = 0; n++; }
          });
          return (n ? requestJSON(updateJs, { updates: updates }) : Promise.resolve()).then(function () { return cart; });
        })
        .then(function (cart) { return requestJSON(addJs, { items: items }).then(function () { return cart; }); })
        .then(function (cart) { return requestJSON(updateJs, { attributes: cartAttributes(cart) }); })
        .then(function () {
          state.submittedAt = Date.now();
          save();
          window.location.href = rootUrl + '/checkout';
        })
        .catch(function (err) {
          setBusy(false);
          showSubmitError(err);
        });
    }

    /* ------------------------------------------------------------------
       Recommencer
       ------------------------------------------------------------------ */
    function resetAll() {
      forget();
      form.reset();
      removeCustomChips();
      state = freshState();
      editingFromRecap = false;
      $$('.q-error', form).forEach(function (b) { b.hidden = true; b.textContent = ''; });
      $$('[aria-invalid]', form).forEach(function (f) { f.removeAttribute('aria-invalid'); });
      if (ui.submitError) ui.submitError.hidden = true;
      if (ui.restored) ui.restored.hidden = true;
      if (restoredTextEl) restoredTextEl.textContent = restoredDefault;
      savedData = {}; pendingPack = ''; seen = {};
      refreshAll();
      show(1, -1);
    }

    /* ------------------------------------------------------------------
       Événements
       ------------------------------------------------------------------ */
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      if (state.step < TOTAL) goNext(); else submitOrder();
    });

    // Entrée : passe à l'étape suivante depuis un champ texte ; coche une carte ou une puce
    form.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' || e.isComposing) return;
      var t = e.target;
      if (!t || t.tagName === 'TEXTAREA' || t.tagName === 'BUTTON' || t.tagName === 'A') return;
      if (t.hasAttribute('data-add-input')) {
        e.preventDefault();
        addChip(t.getAttribute('data-add-input'), t.value, true);
        t.value = '';
        saveSoon();
        return;
      }
      if (t.type === 'radio' || t.type === 'checkbox') {
        e.preventDefault();
        if (t.type === 'checkbox' || !t.checked) t.click();
        return;
      }
      if (t.tagName === 'INPUT') {
        e.preventDefault();
        form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true }));
      }
    });

    form.addEventListener('change', function (e) {
      var t = e.target, n = t && t.name;
      if (!n) return;
      var maxGroup = '';
      if (t.type === 'checkbox' && t.hasAttribute('data-multi')) {
        var box = t.closest('[data-max-group]');
        if (box) {
          maxGroup = box.getAttribute('data-max-group');
          if (t.checked && multi(maxGroup).length > MAX_CHIPS) {
            t.checked = false;
            showGroupNote(maxGroup, maxMessage(maxGroup));
          } else showGroupNote(maxGroup, '');
          updateMaxGroup(maxGroup);
        }
      }
      if (n === 'genre') updateGender();
      if (n === 'mode') { updateProgress(); }
      if (n === 'gift' && t.checked) {
        var sign = $(q('gift_sign_name'), form);
        if (sign && !sign.value) sign.value = text('de_la_part');
        setDateMin();
      }
      if (n === 'gift') updatePrenom();
      if (n === 'gift_when' && t.value === 'date') { setDateMin(); proposeGiftDate(); }
      if (n === 'pack' || /^opt_/.test(n)) updateTotals();
      if (n === 'passions' || n === 'qualites') clearError('histoire');
      // pour les puces « 3 maximum », err-passions / err-qualites porte la note qu'on vient d'afficher
      if (!maxGroup) clearError(n);
      // date d'envoi : contrôle immédiat (Express change le délai minimal)
      if (n === 'gift_date' || n === 'gift_time' || n === 'opt_express' || n === 'gift_when' || n === 'gift') liveGiftDate();
      updateConditionals();
      saveSoon();
    });

    // Zone de texte qui reçoit le focus : le navigateur ne fait défiler que la ligne du curseur
    // (scroll-padding-bottom de quiz.css) ; on remonte le champ entier au-dessus de la barre collante.
    form.addEventListener('focusin', function (e) {
      var t = e.target;
      if (!ui.nav || ui.nav.contains(t) || !(t.tagName === 'TEXTAREA' || (t.tagName === 'INPUT' && !/^(radio|checkbox|hidden)$/.test(t.type)))) return;
      if (window.getComputedStyle(ui.nav).position !== 'sticky') return;
      var r = t.getBoundingClientRect(), barTop = ui.nav.getBoundingClientRect().top;
      if (r.bottom > barTop - 8 && r.top > 0 && r.height < barTop - 120) {
        try { t.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' }); } catch (err) {}
      }
    });

    form.addEventListener('input', function (e) {
      var t = e.target, n = t && t.name;
      if (!n) return;
      if (n === 'prenom' || n === 'gift_prenom') updatePrenom();
      if (t.tagName === 'TEXTAREA' && t.maxLength > 0 && $('[data-counter="' + n + '"]', form)) updateCounter(t, true);
      if (n === 'entourage' || n === 'anecdotes') clearError('histoire');
      if (t.getAttribute('aria-invalid')) clearError(n);
      saveSoon();
    });

    form.addEventListener('click', function (e) {
      var add = e.target.closest('[data-add]');
      if (add) {
        var group = add.getAttribute('data-add');
        var input = $('[data-add-input="' + group + '"]', form);
        if (input) {
          if (!input.value.trim()) { input.focus(); return; }
          addChip(group, input.value, true);
          input.value = '';
          input.focus();
          saveSoon();
        }
        return;
      }
      var edit = e.target.closest('[data-edit]');
      if (edit) {
        editingFromRecap = true;
        show(Number(edit.getAttribute('data-edit')), -1);
        return;
      }
    });

    if (ui.back) ui.back.addEventListener('click', function () {
      if (state.step > 1) show(state.step - 1, -1);
    });

    ui.program.forEach(function (b) {
      b.addEventListener('click', function () { goTo(Number(b.getAttribute('data-goto'))); });
    });

    if (ui.resetBtn && ui.resetConfirm) {
      ui.resetBtn.addEventListener('click', function () {
        ui.resetBtn.hidden = true;
        ui.resetConfirm.hidden = false;
        var yes = $('[data-reset-yes]', ui.resetConfirm);
        if (yes) yes.focus();
      });
      $('[data-reset-no]', ui.resetConfirm).addEventListener('click', function () {
        ui.resetConfirm.hidden = true;
        ui.resetBtn.hidden = false;
        ui.resetBtn.focus();
      });
      $('[data-reset-yes]', ui.resetConfirm).addEventListener('click', function () {
        ui.resetConfirm.hidden = true;
        ui.resetBtn.hidden = false;
        resetAll();
      });
    }

    function onPageShow(e) { if (e.persisted) setBusy(false); }
    window.addEventListener('pagehide', save);
    // retour arrière depuis la page de paiement (cache du navigateur) : on réactive le bouton
    window.addEventListener('pageshow', onPageShow);
    window.addEventListener('resize', onResize);
    // les polices du thème arrivent après le premier affichage : on remesure la barre du bas
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { fitNav(); });

    /* ------------------------------------------------------------------
       Disponibilité des packs et options
       Liquid désactive déjà ce qui n'est pas en vente (sauf dans l'éditeur de thème).
       Un produit que Liquid n'a pas trouvé (data-resolved="false" : brouillon, non publié…)
       est vérifié auprès de la boutique : s'il est en vente, on le réactive avec son vrai prix.
       ------------------------------------------------------------------ */
    function packLabel(value) {
      var i = $('input[name="pack"][value="' + value + '"]', form);
      return i ? i.getAttribute('data-label') : value;
    }

    // prix affiché sur une carte, avec le prix habituel barré s'il y en a un (même balisage que snippets/price.liquid)
    function showPrice(el, prefix, label, wasLabel) {
      if (!wasLabel) { el.textContent = prefix + label; return; }
      el.textContent = '';
      var wrap = document.createElement('span'); wrap.className = 'price-sale';
      var sr1 = document.createElement('span'); sr1.className = 'sr-only'; sr1.textContent = 'Prix habituel\u00a0: ';
      var s = document.createElement('s'); s.className = 'price-was'; s.textContent = prefix + wasLabel;
      var sr2 = document.createElement('span'); sr2.className = 'sr-only'; sr2.textContent = 'Prix réduit\u00a0: ';
      wrap.appendChild(sr1); wrap.appendChild(s); wrap.appendChild(document.createTextNode(' ')); wrap.appendChild(sr2);
      wrap.appendChild(document.createTextNode(prefix + label));
      el.appendChild(wrap);
    }

    function setAvailability(input, ok, variant) {
      var card = input.closest('.pack, .q-option');
      var wasOk = !input.disabled;
      if (ok && variant && variant.id) {
        input.setAttribute('data-variant', variant.id);
        if (variant.price != null && !isNaN(Number(variant.price))) {
          var label = formatMoney(variant.price);
          input.setAttribute('data-price', Math.round(Number(variant.price)));
          input.setAttribute('data-price-label', label);
          var priceEl = card && $('[data-price-text]', card);
          if (priceEl) showPrice(priceEl, (input.name === 'pack' ? '' : '+\u00a0'), label, Number(variant.compare_at_price) > Number(variant.price) ? formatMoney(variant.compare_at_price) : '');
        }
      }
      input.disabled = !ok;
      input.setAttribute('data-available', ok ? 'true' : 'false');
      if (card) card.classList.toggle('is-unavailable', !ok);
      var lb = input.getAttribute(ok ? 'data-labelledby-ok' : 'data-labelledby-soon');
      if (lb) input.setAttribute('aria-labelledby', lb);
      if (!ok && input.checked) {
        input.checked = false;
        if (input.name === 'pack' && state.step > 1) {
          show(1, -1);
          var box = document.getElementById('err-pack');
          if (box) { box.textContent = 'Ce pack n’est plus disponible pour le moment : choisissez-en un autre.'; box.hidden = false; }
        }
      } else if (ok && !wasOk) {
        // redevenu disponible : on remet la réponse retrouvée ou demandée par le lien
        if (input.name === 'pack' && !packInput() && (pendingPack === input.value || savedData.pack === input.value)) input.checked = true;
        else if (input.type === 'checkbox' && savedData[input.name] === true) input.checked = true;
      }
    }

    function afterAvailability() {
      if (ui.closed) ui.closed.hidden = designMode || !!$('input[name="pack"]:not(:disabled)', form);
      refreshAll();
      if (state.step === TOTAL) renderRecap();
      save();
    }

    function checkAvailability() {
      if (designMode || !window.fetch) return;
      var base = (root.getAttribute('data-root') || '/').replace(/\/$/, '');
      $$('input[data-resolved="false"][data-handle]', form).forEach(function (input) {
        requestJSON(base + '/products/' + encodeURIComponent(input.getAttribute('data-handle')) + '.js').then(function (prod) {
          var vs = (prod && prod.variants) || [];
          var wantId = Number(input.getAttribute('data-variant'));
          var v = vs.filter(function (x) { return Number(x.id) === wantId; })[0] || vs.filter(function (x) { return x.available; })[0];
          setAvailability(input, !!(v && v.available), v);
          afterAvailability();
        }).catch(function (err) {
          if (err && err.status) { setAvailability(input, false); afterAvailability(); } // 404 : produit absent de la boutique en ligne
        });
      });
    }

    /* ------------------------------------------------------------------
       Démarrage
       ------------------------------------------------------------------ */
    var saved = load();
    var restored = false;
    if (saved) {
      savedData = saved.data || {};
      state.id = saved.id || state.id;
      state.submittedAt = saved.submittedAt || 0;
      state.custom = saved.custom && saved.custom.passions ? saved.custom : { passions: [], qualites: [] };
      state.custom.passions.slice().forEach(function (l) { addChip('passions', l, false); });
      (state.custom.qualites || []).slice().forEach(function (l) { addChip('qualites', l, false); });
      applyData(savedData);
      state.furthest = Math.max(1, Math.min(TOTAL, saved.furthest || 1));
      state.step = Math.max(1, Math.min(state.furthest, saved.step || 1));
      restored = state.furthest > 1 || !!savedData.prenom;
    }

    var params;
    try { params = new URLSearchParams(window.location.search); } catch (e) { params = null; }
    var wanted = params && params.get('pack');
    var packChangedFrom = '';
    if (wanted && /^(chanson|clip|premium)$/.test(wanted)) {
      var radio = $('input[name="pack"][value="' + wanted + '"]', form);
      if (radio && !radio.disabled) {
        // un lien « pack » ouvert sur une commande en cours : on applique le pack demandé, et on le dit
        if (restored && savedData.pack && savedData.pack !== wanted && packInput()) packChangedFrom = savedData.pack;
        radio.checked = true;
      } else if (radio) pendingPack = wanted;
    }
    // ?mode=paroles (lien « J’écris mes paroles » de l’accueil) : ouvre le mode paroles
    var wantedMode = params && params.get('mode');
    if (wantedMode === 'paroles') {
      var modeRadio = $('input[name="mode"][value="b"]', form);
      if (modeRadio) modeRadio.checked = true;
    }
    if (params && (params.has('pack') || params.has('mode'))) {
      try {
        params.delete('pack'); params.delete('mode');
        var qs = params.toString();
        window.history.replaceState(window.history.state, '', window.location.pathname + (qs ? '?' + qs : '') + window.location.hash);
      } catch (e) {}
    }

    // une étape enregistrée dont les précédentes ne sont plus valides : on revient à la première incomplète
    var firstBad = firstInvalid(1, state.step - 1);
    if (firstBad) state.step = firstBad;

    setDateMin();
    if (ui.closed) ui.closed.hidden = designMode || !!$('input[name="pack"]:not(:disabled)', form);
    refreshAll();
    show(state.step, 0, { focus: false });
    if (restored && ui.restored) {
      if (restoredTextEl && packChangedFrom) {
        restoredTextEl.textContent = 'Vos réponses ont été retrouvées. Pack choisi : « ' + packLabel(wanted) + ' » (au lieu de « ' + packLabel(packChangedFrom) + ' ») : vous pouvez le changer à l’étape 1.';
      }
      ui.restored.hidden = false;
    }
    checkAvailability();

    // Commande déjà envoyée au paiement et absente du panier (payée, ou panier vidé) :
    // on garde les réponses pour une éventuelle 2e chanson, mais avec un nouvel identifiant interne.
    if (saved && saved.submittedAt) {
      requestJSON(endpoint('data-cart', '.js')).then(function (cart) {
        var still = (cart.items || []).some(function (it) { return it.properties && it.properties._commande_id === state.id; });
        if (still) return;
        state.id = newId();
        state.submittedAt = 0;
        save();
        if (restoredTextEl && ui.restored) {
          restoredTextEl.textContent = 'Les réponses de votre dernière commande sont pré-remplies : modifiez-les pour une nouvelle chanson, ou effacez-les en bas de page.';
          ui.restored.hidden = false;
        }
      }).catch(function () {});
    }

    // l'éditeur de thème retire la section : on enregistre et on se débranche de la fenêtre
    return {
      destroy: function () {
        save();
        window.removeEventListener('pagehide', save);
        window.removeEventListener('pageshow', onPageShow);
        window.removeEventListener('resize', onResize);
        if (fitFrame) cancelAnimationFrame(fitFrame);
      }
    };
  }
})();
