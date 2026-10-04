/* Tadasong — maquette « Lever de rideau » : interactions en JS natif, sans dépendance.
   Toute la page est lisible sans ce fichier ; il ajoute le lever de rideau, les lecteurs
   et les apparitions. prefers-reduced-motion : rideau déjà ouvert, aucune animation. */
(function () {
  'use strict';
  window.__tada = true;

  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var noAnim = function () { return reduce || root.classList.contains('no-anim'); };
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var hasIO = 'IntersectionObserver' in window;
  // Textes dans la langue de la page (window.TADA_T, rempli par layout/theme.liquid) ; le français reste en secours.
  // Shopify échappe les textes des fichiers de langue pour le HTML : on les remet en texte brut.
  var T = window.TADA_T || {};
  function tx(k, fr) {
    var v = T[k];
    if (typeof v !== 'string' || !v) return fr;
    return v.replace(/&#39;|&#x27;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
  }

  function playSafe(v) {
    try { var p = v.play(); if (p && p.catch) p.catch(function () {}); } catch (e) {}
  }

  var header = $('[data-header]');
  var hero = $('[data-hero]');
  var stage = $('[data-stage]');
  var loop = stage ? $('.stage-loop', stage) : null;

  /* ------------------------------------------------------------------
     1. Lever de rideau (accueil)
     fil d'or 0,5 s → pans 1,1 s cubic-bezier(.76,0,.24,1) → « Ta-da » +0,35 s
     → les mots sortent de la fente (26 px, 0,6 s, 70 ms d'écart) → « Ta-da » passe à l'or
     ------------------------------------------------------------------ */
  var openTimer = null;
  var doneTimer = null;

  function showHeader(delay) {
    if (!header) return;
    setTimeout(function () { header.classList.add('is-in'); }, delay || 0);
  }

  function openCurtain() {
    if (!hero || hero.classList.contains('is-open')) return;
    clearTimeout(openTimer);
    hero.classList.add('is-threading', 'is-open');
    if (loop && !noAnim() && !stage.classList.contains('loop-paused') && !stage.classList.contains('is-full')) {
      try { loop.currentTime = 0; } catch (e) {}
      playSafe(loop);
    }
    showHeader(noAnim() ? 0 : 650);
    clearTimeout(doneTimer);
    doneTimer = setTimeout(function () { hero.classList.add('intro-done'); }, noAnim() ? 0 : 3200);
  }

  function startIntro() {
    if (!hero) { showHeader(); return; }
    if (noAnim() || window.scrollY > 80) {
      hero.classList.add('intro-done');
      openCurtain();
      return;
    }
    hero.classList.add('is-threading');
    openTimer = setTimeout(openCurtain, 520);
  }

  function replayCurtain() {
    if (!hero || noAnim()) return;
    clearTimeout(openTimer); clearTimeout(doneTimer);
    // on remonte en haut pour voir la scène, puis on referme le rideau d'un coup (sans transition)
    if (window.scrollY > 0) window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
    hero.classList.add('is-snapping');
    hero.classList.remove('is-open', 'is-threading', 'intro-done');
    hero.style.setProperty('--p', '0');
    void hero.offsetWidth; // applique l'état fermé et relance les animations CSS
    requestAnimationFrame(function () {
      hero.classList.remove('is-snapping');
      requestAnimationFrame(function () {
        hero.classList.add('is-threading');
        openTimer = setTimeout(openCurtain, 520);
      });
    });
  }

  if (hero) {
    var curtain = $('[data-curtain]', hero);
    if (curtain) curtain.addEventListener('click', openCurtain);
    // un clic, une touche ou un défilement pendant l'intro l'accélère
    window.addEventListener('keydown', openCurtain, { once: true });
    window.addEventListener('wheel', openCurtain, { once: true, passive: true });
    window.addEventListener('touchmove', openCurtain, { once: true, passive: true });
    var replayBtn = $('[data-replay]', hero);
    if (replayBtn) replayBtn.addEventListener('click', replayCurtain);
  }

  // on attend les polices (au plus 0,9 s) pour que le titre ne change pas de forme pendant l'ouverture
  var fontsReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
  Promise.race([fontsReady, new Promise(function (r) { setTimeout(r, 900); })]).then(function () {
    requestAnimationFrame(startIntro);
  });

  /* ------------------------------------------------------------------
     2. Défilement : en-tête, pans qui s'effacent, actes empilés
     ------------------------------------------------------------------ */
  var acts = $$('.act');
  var darkZones = $$('.hero, .gift, .finale, .footer');
  var stackMQ = window.matchMedia('(min-width: 900px)');
  var ticking = false;

  function onScroll() {
    ticking = false;
    var y = window.scrollY;
    if (header) {
      header.classList.toggle('is-scrolled', y > 24);
      // la pilule prend la couleur de la scène qu'elle survole (milieu de la barre ≈ 42 px)
      var probe = 42, onDark = false;
      for (var d = 0; d < darkZones.length; d++) {
        var z = darkZones[d].getBoundingClientRect();
        if (z.top <= probe && z.bottom > probe) { onDark = true; break; }
      }
      header.classList.toggle('on-dark', onDark);
    }

    if (hero && !noAnim() && hero.classList.contains('intro-done')) {
      var p = Math.min(1, Math.max(0, y / (hero.offsetHeight * 0.55)));
      hero.style.setProperty('--p', p.toFixed(3));
    }

    if (stackMQ.matches && !noAnim()) {
      for (var i = 0; i < acts.length - 1; i++) {
        var a = acts[i].getBoundingClientRect();
        var n = acts[i + 1].getBoundingClientRect();
        acts[i].classList.toggle('is-covered', n.top - a.top < 120);
      }
    }
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  /* ------------------------------------------------------------------
     3. Menu mobile
     ------------------------------------------------------------------ */
  var toggle = $('[data-menu-toggle]');
  var menu = $('[data-menu]');
  function setMenu(open) {
    if (!toggle || !menu) return;
    toggle.setAttribute('aria-expanded', String(open));
    menu.hidden = !open;
    header.classList.toggle('menu-open', open);
    $('.sr-only', toggle).textContent = open ? tx('menuClose', 'Fermer le menu') : tx('menuOpen', 'Ouvrir le menu');
  }
  if (toggle && menu) {
    toggle.addEventListener('click', function () { setMenu(toggle.getAttribute('aria-expanded') !== 'true'); });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') { setMenu(false); toggle.focus(); }
    });
    window.matchMedia('(min-width: 1024px)').addEventListener('change', function (e) { if (e.matches) setMenu(false); });
  }

  /* ------------------------------------------------------------------
     4. Apparitions au défilement
     ------------------------------------------------------------------ */
  var revealables = $$('[data-reveal], [data-fan]');
  if (hasIO && !noAnim()) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0 });
    revealables.forEach(function (el) { io.observe(el); });
  } else {
    revealables.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ------------------------------------------------------------------
     5. Lecteurs : un seul son à la fois, lecture au clic (avec le son)
     ------------------------------------------------------------------ */
  var media = [];
  function pauseOthers(except) {
    media.forEach(function (m) { if (m !== except && !m.paused) m.pause(); });
  }

  $$('[data-player]').forEach(function (wrap) {
    var v = $('video', wrap);
    var btn = $('[data-play]', wrap);
    var bar = $('[data-progress]', wrap);
    if (!v || !btn) return;
    var labelPlay = btn.getAttribute('aria-label');
    v.removeAttribute('controls');
    media.push(v);

    function toggleVideo() {
      if (v.paused) { pauseOthers(v); v.muted = false; playSafe(v); }
      else v.pause();
    }
    btn.addEventListener('click', toggleVideo);
    v.addEventListener('click', toggleVideo);
    v.addEventListener('play', function () {
      wrap.classList.add('is-playing', 'has-played');
      btn.setAttribute('aria-label', tx('videoPause', 'Mettre en pause'));
    });
    v.addEventListener('pause', function () {
      wrap.classList.remove('is-playing');
      btn.setAttribute('aria-label', labelPlay);
    });
    v.addEventListener('timeupdate', function () {
      if (bar && v.duration) bar.style.transform = 'scaleX(' + (v.currentTime / v.duration) + ')';
    });
    v.addEventListener('ended', function () {
      wrap.classList.remove('is-playing', 'has-played');
      if (bar) bar.style.transform = 'scaleX(0)';
      v.load(); // revient à l'affiche
    });
  });

  /* La carte-scène du hero : boucle muette + démo complète avec le son */
  if (stage && loop) {
    var full = $('.stage-full', stage);
    var soundBtn = $('[data-stage-sound]', stage);
    var soundLabel = $('[data-label]', soundBtn);
    var soundLabelStart = soundLabel ? soundLabel.textContent : '';
    var pauseBtn = $('[data-stage-pause]', stage);
    var sbar = $('[data-stage-progress]', stage);
    var userPaused = false;
    media.push(full);

    function setLoopPaused(paused) {
      stage.classList.toggle('loop-paused', paused);
      pauseBtn.setAttribute('aria-label', paused ? tx('animPlay', 'Relancer l’animation') : tx('animPause', 'Mettre l’animation en pause'));
      if (paused) loop.pause(); else playSafe(loop);
    }
    if (noAnim()) { loop.removeAttribute('autoplay'); setLoopPaused(true); }

    pauseBtn.addEventListener('click', function () {
      userPaused = !stage.classList.contains('loop-paused');
      setLoopPaused(userPaused);
    });

    function playFull() {
      pauseOthers(full);
      loop.pause();
      full.hidden = false;
      stage.classList.add('is-full');
      full.muted = false;
      playSafe(full);
    }
    soundBtn.addEventListener('click', function () {
      if (!stage.classList.contains('is-full')) playFull();
      else if (full.paused) { pauseOthers(full); playSafe(full); }
      else full.pause();
    });
    full.addEventListener('play', function () { soundLabel.textContent = tx('demoPause', 'Pause'); });
    full.addEventListener('pause', function () { if (!full.ended) soundLabel.textContent = tx('demoResume', 'Reprendre'); });
    full.addEventListener('timeupdate', function () {
      if (full.duration) sbar.style.transform = 'scaleX(' + (full.currentTime / full.duration) + ')';
    });
    full.addEventListener('ended', function () {
      stage.classList.remove('is-full');
      // le libellé de départ (réglage de la section, traduit) revient
      soundLabel.textContent = soundLabelStart || 'Écouter la démo';
      sbar.style.transform = 'scaleX(0)';
      setTimeout(function () { full.hidden = true; full.load(); }, 400);
      if (!stage.classList.contains('loop-paused')) playSafe(loop);
    });

    // « Écouter une démo » : la démo se joue sur la scène, avec le son
    $$('[data-listen]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault();
        openCurtain();
        playFull();
        var r = stage.getBoundingClientRect();
        if (r.top < 70 || r.bottom > window.innerHeight) {
          stage.scrollIntoView({ behavior: noAnim() ? 'auto' : 'smooth', block: 'center' });
        }
      });
    });

    // la boucle ne tourne que visible
    if (hasIO) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (stage.classList.contains('is-full') || stage.classList.contains('loop-paused')) return;
          if (e.isIntersecting) playSafe(loop); else loop.pause();
        });
      }, { threshold: 0.05 }).observe(stage);
    }
  }

  /* ------------------------------------------------------------------
     6. Page cadeau (section Offrir) : le mini rideau s'ouvre au clic
     ------------------------------------------------------------------ */
  var gift = $('[data-gift]');
  if (gift) {
    var openBtn = $('[data-gift-open]', gift);
    var giftReplay = $('[data-gift-replay]');
    var autoTimer = null;
    function openGift() {
      clearTimeout(autoTimer);
      if (gift.classList.contains('is-open')) return;
      var hadFocus = document.activeElement === openBtn;
      gift.classList.add('is-open');
      if (hadFocus && giftReplay) giftReplay.focus();
    }
    openBtn.addEventListener('click', openGift);
    if (giftReplay) giftReplay.addEventListener('click', function () {
      gift.classList.remove('is-open');
      void gift.offsetWidth;
      setTimeout(openGift, 700);
    });
    // si personne ne clique, le cadeau s'ouvre seul après 3,5 s à l'écran
    if (hasIO) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          clearTimeout(autoTimer);
          if (e.isIntersecting) autoTimer = setTimeout(openGift, 3500);
        });
      }, { threshold: 0.6 }).observe(gift);
    }
  }

  /* ------------------------------------------------------------------
     7. Finale : le rideau se rouvre pour le rappel
     ------------------------------------------------------------------ */
  var finale = $('[data-finale]');
  if (finale) {
    if (hasIO && !noAnim()) {
      var fio = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { finale.classList.add('is-open'); fio.disconnect(); }
        });
      }, { threshold: 0.3 });
      fio.observe(finale);
    } else finale.classList.add('is-open');
  }

  /* ------------------------------------------------------------------
     8. Liens de maquette (commande pas encore construite)
     ------------------------------------------------------------------ */
  var toast = $('[data-toast]');
  var toastTimer = null;
  $$('[data-mock]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      e.preventDefault();
      if (!toast) return;
      toast.textContent = el.getAttribute('data-mock');
      toast.classList.add('is-on');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(function () { toast.classList.remove('is-on'); }, 3400);
    });
  });
})();
