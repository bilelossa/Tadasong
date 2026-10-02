/* Tadasong — aide pour l'éditeur de thème Shopify. Chargé UNIQUEMENT dans l'éditeur
   (request.design_mode) : la boutique en ligne n'utilise que main.js, identique à la maquette.

   main.js s'exécute une seule fois au chargement. Quand l'éditeur recharge une section
   (texte modifié, bloc ajouté…), le nouveau HTML n'a pas ses classes d'animation : sans
   cette aide, le rideau du hero resterait fermé. On passe donc la page dans son état final
   (comme avec « réduire les animations ») et on rebranche les lecteurs vidéo de la section. */
(function () {
  'use strict';
  if (!window.Shopify || !window.Shopify.designMode) return;

  var root = document.documentElement;
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  function playSafe(v) {
    try { var p = v.play(); if (p && p.catch) p.catch(function () {}); } catch (e) {}
  }

  function bindPlayers(scope) {
    $$('[data-player]', scope).forEach(function (wrap) {
      var v = wrap.querySelector('video');
      var btn = wrap.querySelector('[data-play]');
      var bar = wrap.querySelector('[data-progress]');
      if (!v || !btn || v.__tadaBound) return;
      v.__tadaBound = true;
      v.removeAttribute('controls');
      var toggle = function () { if (v.paused) { v.muted = false; playSafe(v); } else v.pause(); };
      btn.addEventListener('click', toggle);
      v.addEventListener('click', toggle);
      v.addEventListener('play', function () { wrap.classList.add('is-playing', 'has-played'); });
      v.addEventListener('pause', function () { wrap.classList.remove('is-playing'); });
      v.addEventListener('timeupdate', function () {
        if (bar && v.duration) bar.style.transform = 'scaleX(' + (v.currentTime / v.duration) + ')';
      });
    });

    $$('[data-stage]', scope).forEach(function (stage) {
      var loop = stage.querySelector('.stage-loop');
      var full = stage.querySelector('.stage-full');
      var sound = stage.querySelector('[data-stage-sound]');
      var pause = stage.querySelector('[data-stage-pause]');
      if (!loop || !full || stage.__tadaBound) return;
      stage.__tadaBound = true;
      if (sound) sound.addEventListener('click', function () {
        loop.pause(); full.hidden = false; stage.classList.add('is-full'); full.muted = false;
        if (full.paused) playSafe(full); else full.pause();
      });
      if (pause) pause.addEventListener('click', function () {
        var paused = !stage.classList.contains('loop-paused');
        stage.classList.toggle('loop-paused', paused);
        if (paused) loop.pause(); else playSafe(loop);
      });
    });
  }

  function settle(scope) {
    root.classList.add('no-anim');
    $$('[data-reveal], [data-fan]', scope).forEach(function (el) { el.classList.add('is-in'); });
    $$('[data-hero]', scope).forEach(function (el) { el.classList.add('is-threading', 'is-open', 'intro-done'); });
    $$('[data-finale], [data-gift]', scope).forEach(function (el) { el.classList.add('is-open'); });
    $$('[data-header]', scope).forEach(function (el) { el.classList.add('is-in'); });
    bindPlayers(scope);
  }

  document.addEventListener('shopify:section:load', function (e) { settle(e.target); });

  document.addEventListener('shopify:block:select', function (e) {
    var qa = e.target.closest && e.target.closest('details.qa');
    if (qa) qa.open = true;
  });

  document.addEventListener('shopify:section:select', function (e) {
    var gift = e.target.querySelector && e.target.querySelector('[data-gift]');
    if (gift) gift.classList.add('is-open');
  });
})();
