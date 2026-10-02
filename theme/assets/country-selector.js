/* Tadasong — sélecteur de pays du pied de page ({% form 'localization' %} de sections/footer.liquid).
   Sans JavaScript : liste + bouton « Valider » (envoi classique du formulaire).
   Avec JavaScript : le bouton se cache et le pays change dès qu'on le choisit à la souris ou au doigt.
   Au clavier, parcourir la liste ne recharge pas la page : « Entrée » valide, ou le bouton réapparaît.
   L'aide sous la liste prévient alors que la page se met à jour (phrase [data-country-auto]). */
(function () {
  function enhance(form) {
    if (form.getAttribute('data-country-ready')) return;
    var select = form.querySelector('select[name="country_code"]');
    var button = form.querySelector('[data-country-submit]');
    if (!select || !button) return;
    form.setAttribute('data-country-ready', 'true');

    var initial = select.value;
    var byKeyboard = false;
    var sent = false;

    form.classList.add('is-enhanced');
    // l'aide annonce que la page se recharge au choix d'un pays (sans JS, c'est le bouton qui valide)
    var auto = form.querySelector('[data-country-auto]');
    if (auto) auto.hidden = false;

    function send() {
      if (sent || select.value === initial) return;
      sent = true;
      form.classList.add('is-busy');
      select.setAttribute('aria-busy', 'true');
      if (typeof form.requestSubmit === 'function') form.requestSubmit();
      else form.submit();
    }

    select.addEventListener('pointerdown', function () { byKeyboard = false; });
    select.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        // Entrée valide le pays choisi ; sans changement, on évite un rechargement inutile
        e.preventDefault();
        send();
        return;
      }
      if (e.key === 'Tab' || e.key === 'Shift' || e.key === 'Escape') return;
      byKeyboard = true;
    });
    select.addEventListener('change', function () {
      var changed = select.value !== initial;
      if (byKeyboard) {
        form.classList.toggle('needs-confirm', changed);
        return;
      }
      if (changed) send();
    });
    // retour arrière depuis la page suivante (cache du navigateur) : on remet le formulaire à zéro
    window.addEventListener('pageshow', function (e) {
      if (!e.persisted) return;
      sent = false;
      select.value = initial;
      select.removeAttribute('aria-busy');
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
