/* Tadasong — sélecteur de pays et de langue du pied de page ({% form 'localization' %} de sections/footer.liquid).
   Sans JavaScript : liste(s) + bouton « Valider » (envoi classique du formulaire).
   Avec JavaScript : le bouton se cache et le pays (ou la langue) change dès qu'on le choisit à la souris ou au doigt.
   Au clavier, parcourir une liste ne recharge pas la page : « Entrée » valide, ou le bouton réapparaît.
   L'aide sous la liste prévient alors que la page se met à jour (phrase [data-country-auto]).
   Les deux listes (country_code, language_code) partent dans le même formulaire. */
(function () {
  function enhance(form) {
    if (form.getAttribute('data-country-ready')) return;
    var selects = Array.prototype.slice.call(form.querySelectorAll('select[name="country_code"], select[name="language_code"]'));
    var button = form.querySelector('[data-country-submit]');
    if (!selects.length || !button) return;
    form.setAttribute('data-country-ready', 'true');

    var initial = selects.map(function (sel) { return sel.value; });
    var byKeyboard = false;
    var sent = false;
    function changed() { return selects.some(function (sel, i) { return sel.value !== initial[i]; }); }

    form.classList.add('is-enhanced');
    // l'aide annonce que la page se recharge au choix d'un pays ou d'une langue (sans JS, c'est le bouton qui valide)
    Array.prototype.forEach.call(form.querySelectorAll('[data-country-auto]'), function (auto) { auto.hidden = false; });

    function send() {
      if (sent || !changed()) return;
      sent = true;
      form.classList.add('is-busy');
      selects.forEach(function (sel) { sel.setAttribute('aria-busy', 'true'); });
      if (typeof form.requestSubmit === 'function') form.requestSubmit();
      else form.submit();
    }

    selects.forEach(function (select) {
      select.addEventListener('pointerdown', function () { byKeyboard = false; });
      select.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') {
          // Entrée valide le choix ; sans changement, on évite un rechargement inutile
          e.preventDefault();
          send();
          return;
        }
        if (e.key === 'Tab' || e.key === 'Shift' || e.key === 'Escape') return;
        byKeyboard = true;
      });
      select.addEventListener('change', function () {
        var c = changed();
        if (byKeyboard) {
          form.classList.toggle('needs-confirm', c);
          return;
        }
        if (c) send();
      });
    });
    // retour arrière depuis la page suivante (cache du navigateur) : on remet le formulaire à zéro
    window.addEventListener('pageshow', function (e) {
      if (!e.persisted) return;
      sent = false;
      selects.forEach(function (sel, i) { sel.value = initial[i]; sel.removeAttribute('aria-busy'); });
      form.classList.remove('is-busy', 'needs-confirm');
    });
  }

  function init() {
    var forms = document.querySelectorAll('form[data-country-form]');
    for (var i = 0; i < forms.length; i++) enhance(forms[i]);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
  // éditeur de thème : la section peut être rechargée
  document.addEventListener('shopify:section:load', init);
})();
