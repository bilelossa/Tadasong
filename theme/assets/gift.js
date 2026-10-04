/* Tadasong — page cadeau privée : lever de rideau, lecture, partage. JS natif, sans dépendance.
   Même chorégraphie que l'accueil (main.js) : fil d'or 0,5 s → pans 1,1 s → « Ta-da » → les mots montent.
   Sans ce fichier, ou avec prefers-reduced-motion : rideau déjà ouvert, tout est lisible et utilisable. */
(function () {
  'use strict';
  window.__tadaGift = true;

  var root = document.documentElement;
  var scene = document.querySelector('[data-gr]');
  if (!scene) return;

  var $ = function (s, c) { return (c || scene).querySelector(s); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var noAnim = function () { return reduce || root.classList.contains('no-anim'); };

  var inner = $('[data-gr-inner]');
  var openBtn = $('[data-gr-open]');
  var curtain = $('[data-gr-curtain]');
  var title = $('[data-gr-title]');
  var media = $('[data-gr-media]');
  var replayBtn = $('[data-gr-replay]');
  var copyBtn = $('[data-gr-copy]');
  var timers = [];
  var unlocked = false;
  var wantPlay = false;

  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function clearTimers() { timers.forEach(clearTimeout); timers = []; }
  function setInert(on) { if (inner) { inner.inert = on; if (on) inner.setAttribute('inert', ''); else inner.removeAttribute('inert'); } }

  /* ------------------------------------------------------------------
     Lecture : le clic sur « Ouvrir mon cadeau » autorise le son (iPhone compris) ;
     le clip démarre une fois le rideau ouvert. Si le navigateur refuse, le lecteur reste prêt.
     ------------------------------------------------------------------ */
  function unlock() {
    if (!media || unlocked) return;
    unlocked = true;
    try {
      media.muted = true;
      var p = media.play();
      var settle = function () {
        if (!wantPlay) { media.pause(); try { media.currentTime = 0; } catch (e) {} }
        media.muted = false;
      };
      if (p && p.then) p.then(settle, function () { media.muted = false; });
      else settle();
    } catch (e) { media.muted = false; }
  }

  function playMedia() {
    if (!media) return;
    wantPlay = true;
    try { media.currentTime = 0; } catch (e) {}
    media.muted = false;
    try { var p = media.play(); if (p && p.catch) p.catch(function () {}); } catch (e) {}
  }

  /* ------------------------------------------------------------------
     Lever de rideau
     ------------------------------------------------------------------ */
  function reveal() {
    scene.classList.add('is-threading');
    later(function () { scene.classList.add('is-open'); }, 520);
    later(function () { scene.classList.remove('is-replaying'); }, 1200);
    later(playMedia, 1450);
  }

  function open() {
    if (scene.classList.contains('is-open') || scene.classList.contains('is-threading')) return;
    unlock();
    clearTimers();
    setInert(false);
    // le focus passe sur le titre « Ta-da ! » : le bouton disparaît, rien ne se perd au clavier
    if (title) { try { title.focus({ preventScroll: true }); } catch (e) { title.focus(); } }
    reveal();
  }

  function finish() {
    clearTimers();
    setInert(false);
    scene.classList.remove('is-threading', 'is-replaying');
    scene.classList.add('is-open');
    if (replayBtn) replayBtn.hidden = true;
  }

  function replay() {
    if (noAnim()) return;
    clearTimers();
    wantPlay = false;
    if (media && !media.paused) media.pause();
    if (window.scrollY > 0) window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
    // le rideau se referme d'un coup (sans transition), puis se rouvre
    scene.classList.add('is-snapping', 'is-replaying');
    scene.classList.remove('is-open', 'is-threading');
    void scene.offsetWidth;
    requestAnimationFrame(function () {
      scene.classList.remove('is-snapping');
      requestAnimationFrame(reveal);
    });
  }

  if (noAnim()) {
    finish();
  } else {
    setInert(true);
    if (openBtn) openBtn.addEventListener('click', open);
    if (curtain) curtain.addEventListener('click', open);
    if (replayBtn) {
      replayBtn.hidden = false;
      replayBtn.addEventListener('click', replay);
    }
    // filet de sécurité de theme.liquid : si les animations sont coupées en cours de route, tout s'affiche
    if ('MutationObserver' in window) {
      new MutationObserver(function () {
        if (root.classList.contains('no-anim')) finish();
      }).observe(root, { attributes: true, attributeFilter: ['class'] });
    }
  }

  /* ------------------------------------------------------------------
     Partage : le lien privé réellement ouvert (avec son code) remplace l'adresse générique
     ------------------------------------------------------------------ */
  var pageUrl = window.location.href.split('#')[0];
  Array.prototype.forEach.call(scene.querySelectorAll('[data-gr-share]'), function (a) {
    var text = a.getAttribute('data-gr-share') || '';
    a.href = 'https://wa.me/?text=' + encodeURIComponent((text ? text + ' ' : '') + pageUrl);
  });

  var toast = document.querySelector('[data-toast]');
  var toastTimer = null;
  function say(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('is-on'); }, 2600);
  }

  if (copyBtn && navigator.clipboard && window.isSecureContext) {
    copyBtn.hidden = false;
    copyBtn.addEventListener('click', function () {
      navigator.clipboard.writeText(pageUrl).then(function () {
        say(copyBtn.getAttribute('data-done') || (window.TADA_T && window.TADA_T.copyDone) || 'Lien copié');
      }, function () {});
    });
  }

  /* ------------------------------------------------------------------
     « Remercier » sur la démo : jamais d'email vide, une courte explication à la place.
     La zone (role="status") s'affiche d'abord, puis reçoit son texte : les lecteurs d'écran l'annoncent.
     ------------------------------------------------------------------ */
  var thanksBtn = $('[data-gr-thanks-demo]');
  var thanksNote = thanksBtn ? document.getElementById(thanksBtn.getAttribute('aria-controls')) : null;
  if (thanksBtn && thanksNote) {
    var noteTimer = null;
    thanksBtn.addEventListener('click', function () {
      var on = thanksBtn.getAttribute('aria-expanded') !== 'true';
      thanksBtn.setAttribute('aria-expanded', on ? 'true' : 'false');
      clearTimeout(noteTimer);
      if (on) {
        thanksNote.hidden = false;
        noteTimer = setTimeout(function () { thanksNote.textContent = thanksNote.getAttribute('data-text') || ''; }, 60);
      } else {
        thanksNote.textContent = '';
        thanksNote.hidden = true;
      }
    });
  }
})();
