# Questionnaire `/pages/creer` : correctif prix multidevise (à appliquer par l'agent du questionnaire)

> **APPLIQUÉ le 01/10/2026 vers 18 h 45 par l'agent du questionnaire. Ne plus lancer le diff ci-dessous** :
> `patch -p1` sur les fichiers actuels répondrait « Reversed (or previously applied) patch detected » et risquerait d'annuler le correctif.
> - Appliqué tel quel (`patch -p1`, sans retouche) sur les versions locales `order-quiz.liquid` `2a5c5942…` et `quiz.js` `d4f650bd…`
>   (celles avec la case « me remercier par email ») : résultat `c9d7c3f4…` et `bd451cf9…`, comme prévu dans le tableau ci-dessous.
> - Les mêmes fichiers ont ensuite reçu les changements du nouveau process (textes de relecture tacite, case « remerciement »
>   pour tout cadeau non anonyme, date d'envoi minimale), puis les corrections de la vérification (vers 21 h). md5 à envoyer
>   et ordre d'envoi : `CADEAU_PUSH.md`, section `zone:quiz`.
> - Dépendances (lot 1 de `PRICE_PUSH.md`) **déjà sur le thème non publié** (lu le 01/10 vers 18 h 50) : `snippets/price.liquid`
>   `f4e0015c…` et `assets/style.css` `5a77c1cb…`, md5 identiques au local. `locales/fr.default.json` du thème (`49e83e02…`)
>   contient déjà « Prix habituel » / « Prix réduit », seules clés utiles au questionnaire ; le fichier local a changé depuis
>   (chantier « textes », 19 h 09 puis 20 h 55) : son envoi relève de ce chantier, le questionnaire n'en a pas besoin.
> - Vérifié hors ligne sur la version finale : EUR « 34,90 € », CHF « 34,90 CHF », USD « $40.90 » ; totaux sans « ,00 » ;
>   prix barrés des packs et des options ; prix de secours en CHF ; réactivation par `/products/<handle>.js` avec prix barré.

Rédigé le 01/10/2026 par l'agent « prix / marchés » (MARCHES-EUR.md §7, points 1 à 4).
**Mis à jour le 01/10/2026 vers 17 h 15** : les fichiers du questionnaire ont encore changé (16 h 04, puis 17 h 00 pour
`order-quiz.liquid`, autre agent). Le correctif ci-dessous a été **régénéré sur ces nouvelles versions** ; numéros de ligne et md5 à jour.
~~**Rien n'a été appliqué**~~ : appliqué depuis, voir l'encadré en tête de fichier.

## Versions sur lesquelles le correctif a été testé

| Fichier | Version | md5 avant correctif | md5 après correctif |
|---|---|---|---|
| `sections/order-quiz.liquid` | **locale de 17 h 00 (la plus récente)** | `2a5c5942a593caccf5c5d747b69cdd1a` | `c9d7c3f4010adfa3b00f435b96ef2bfc` |
| `sections/order-quiz.liquid` | locale de 16 h 04 | `2d254025006c494b5159e25847410091` | `ce22c411bc9cf29085e04d9665ffca21` |
| `sections/order-quiz.liquid` | boutique (thème non publié, envoyée vers 15 h 20) | `1d615c25b87c61035acf3577786f524e` | `31573486c6ed550ca853533e1b5d0010` |
| `assets/quiz.js` | **locale de 16 h 04 (la plus récente)** | `d4f650bd0f498d8707bb5cafd704d192` | `bd451cf9db501dc162875923ff199c07` |
| `assets/quiz.js` | boutique (envoyée vers 15 h 20) | `95250092f2c9607db735b95efa3a0567` | `111757f642956facbb007430651f1c1a` |

Le même diff s'applique à toutes ces versions (testé avec `patch -p1`) : la modification de 17 h 00 (case « me remercier par email »,
textes d'aide) se trouve après la ligne 560, loin des lignes corrigées. En pratique : l'appliquer sur la **version locale la plus récente**,
puis envoyer les deux fichiers corrigés. Si le md5 ne figure pas dans le tableau, le fichier a encore changé :
lancer d'abord `patch -p1 --dry-run` (voir plus bas). S'il passe, le correctif reste bon ; sinon, le régénérer.

Aucun changement nécessaire dans `assets/quiz.css`, `templates/page.creer.json` ni `snippets/act-visual-form.liquid`.

## Pourquoi

1. **Format « €34,90 »** : le questionnaire affiche les prix avec le filtre Liquid `money`. Dans une boutique en USD,
   le format de l'EUR et du CHF est celui de Shopify par défaut (réglable seulement pour l'USD) : risque de « €34,90 », « €99,00 ».
   Le thème a maintenant un snippet unique, `snippets/price.liquid` (« 34,90 € », « 34,90 CHF », « 99 € », espace insécable).
   `quiz.js` recopie le format de `data-money-sample` : il suffit de lui donner un exemple rendu par le snippet,
   et de supprimer « ,00 » sur les montants ronds (sinon le total afficherait « 99,00 € » sous une carte à « 99 € »).
2. **Prix barré du Black Friday** : les cartes de pack et d'option lisent `v.price` (déjà le prix du marché) mais pas
   `v.compare_at_price`. Le snippet l'affiche barré, avec « Prix habituel » / « Prix réduit » pour les lecteurs d'écran.
   Comme le prix est dans `#pack-<slug>-price` (référencé par `aria-labelledby`), le nom accessible du pack devient
   « Premium dessin animé 3D | Prix habituel : 99 € Prix réduit : 89 € ».
   Côté JS, `setAvailability()` réécrit le prix quand un produit est réactivé via `/products/<handle>.js` :
   il garde maintenant le prix barré (`compare_at_price`), avec le même balisage que le snippet.
3. **Prix de secours en CHF** : sans produit trouvé, le questionnaire prenait les prix USD pour toute devise autre que l'EUR
   (un visiteur suisse aurait vu « 40,90 CHF »). Les prix fixes CHF sont les mêmes montants que l'EUR.
4. **`/cart/add.js` en dur** (MARCHES-EUR §7.5) : **rien à corriger**. `quiz.js` n'écrit jamais `/cart/add.js` en dur
   (seulement dans le commentaire d'en-tête) : il lit `data-cart-add="{{ routes.cart_add_url }}"` (+ `.js`),
   `data-cart`, `data-cart-update` et `data-root="{{ routes.root_url }}"` (pour `/products/<handle>.js` et `/checkout`).
   Ces routes Liquid suivent déjà un éventuel sous-dossier (`/fr-ch/cart/add`), comme `window.Shopify.routes.root + 'cart/add.js'`.

## Dépendances (à envoyer AVANT ce correctif : lot 1 de `PRICE_PUSH.md`)

- `snippets/price.liquid` (nouveau)
- `locales/fr.default.json` (clés `products.product.regular_price` « Prix habituel », `sale_price` « Prix réduit »)
- `assets/style.css` (classes `.price-sale`, `.price-was` ; `.sr-only` existait déjà) : chargé sur toutes les pages, donc aussi sur `/pages/creer`.

Si `order-quiz.liquid` corrigé arrive dans la boutique avant `snippets/price.liquid`, la page affiche
« Liquid error: Could not find asset snippets/price.liquid » à la place des prix.

## Comment l'appliquer

Depuis le dossier `theme/` :

```sh
md5 -q sections/order-quiz.liquid assets/quiz.js   # comparer avec la colonne « avant correctif » du tableau
awk '/^```diff$/{f=1;next} /^```$/{f=0} f' QUIZ_PRIX_PATCH.md > /tmp/quiz-prix.patch
patch -p1 --dry-run < /tmp/quiz-prix.patch && patch -p1 < /tmp/quiz-prix.patch
md5 -q sections/order-quiz.liquid assets/quiz.js   # comparer avec la colonne « après correctif »
npx @shopify/cli theme check --fail-level error
```

Attention : à la ligne 1049 de `quiz.js`, l'espace dans `'+ '` est une **espace insécable (U+00A0)** ;
le correctif la remplace par la séquence `'+\u00a0'` (même rendu). Extraire le diff avec la commande `awk` ci-dessus,
sans le retaper à la main.

## Résumé ligne par ligne (numéros des versions locales de 16 h 04 et 17 h 00, identiques pour ces lignes)

| Fichier | Ligne(s) | Avant | Après |
|---|---|---|---|
| order-quiz.liquid | 17-18 | prix de secours EUR seulement | EUR **ou CHF** |
| order-quiz.liquid | après 39 | — | `capture money_sample` / `render 'price', amount: 123456` / `endcapture` |
| order-quiz.liquid | 50 | `data-money-sample="{{ 123456 \| money \| strip_html \| escape }}"` | `data-money-sample="{{ money_sample \| strip_html \| escape }}"` |
| order-quiz.liquid | 118 / 124 / 128 (packs) | — | `assign was_cents = 0` ; `assign was_cents = v.compare_at_price \| default: 0` ; `capture price_label` (snippet) |
| order-quiz.liquid | 144 | `data-price-label="{{ cents \| money \| strip_html \| escape }}"` | `data-price-label="{{ price_label \| strip_html \| escape }}"` |
| order-quiz.liquid | 179 | `{{ cents \| money }}` | `{% render 'price', amount: cents, compare_at: was_cents %}` |
| order-quiz.liquid | 470 / 476 / 480 (options) | — | idem packs |
| order-quiz.liquid | 491 | `data-price-label="{{ cents \| money \| strip_html \| escape }}"` | `data-price-label="{{ price_label \| strip_html \| escape }}"` |
| order-quiz.liquid | 495 | `+&nbsp;{{ cents \| money }}` | `{% render 'price', amount: cents, compare_at: was_cents, prefix: '+&nbsp;' %}` |
| quiz.js | 143 | décimales toujours affichées | « ,00 » supprimé sur un montant rond |
| quiz.js | après 1037 (fin de `packLabel`) | — | fonction `showPrice()` (prix + prix barré, DOM sûr via `textContent`) |
| quiz.js | 1049 | `priceEl.textContent = … + label` | `showPrice(priceEl, …, label, prix barré éventuel)` |

Par rapport à la première version de ce document, seul le décalage de 14 lignes dans `quiz.js` a changé
(1023 → 1037, 1035 → 1049) : le contenu des modifications est identique, ligne pour ligne.

## Le correctif exact (`diff -u`, chemins relatifs à `theme/`)

```diff
--- a/sections/order-quiz.liquid
+++ b/sections/order-quiz.liquid
@@ -14,8 +14,8 @@
   assign product_keys = 'pack_chanson,pack_clip,pack_premium,opt_express,opt_version2,opt_paroles' | split: ','
   assign fallback_ids = '67609403163015,67609403621767,67609403654535,67609403687303,67609403720071,67609403752839' | split: ','
   assign fallback_handles = 'chanson-personnalisee,clip-illustre-anime,premium-dessin-anime-3d,option-express-24-h,option-2e-version,option-paroles-illustrees' | split: ','
-  # prix de secours dans la devise affichée : prix visés en euros (TADASONG.md §4), sinon prix boutique en dollars (§12)
-  if cart.currency.iso_code == 'EUR'
+  # prix de secours dans la devise affichée : prix fixes en euros et en francs suisses (mêmes montants), sinon prix boutique en dollars (§12)
+  if cart.currency.iso_code == 'EUR' or cart.currency.iso_code == 'CHF'
     assign fallback_cents = '3490,5490,9900,990,990,490' | split: ','
   else
     assign fallback_cents = '4090,6390,11490,1190,1190,590' | split: ','
@@ -37,6 +37,10 @@
     endunless
   endfor
   assign pack_slugs = 'chanson,clip,premium' | split: ','
+  # exemple de prix au format du thème (snippets/price.liquid), recopié par quiz.js : « 1 234,56 € »
+  capture money_sample
+    render 'price', amount: 123456
+  endcapture
   assign total_steps = 7
 -%}
 <div class="quiz" data-quiz
@@ -47,7 +51,7 @@
   data-root="{{ routes.root_url }}"
   data-design-mode="{{ request.design_mode }}"
   data-currency="{{ cart.currency.iso_code }}"
-  data-money-sample="{{ 123456 | money | strip_html | escape }}">
+  data-money-sample="{{ money_sample | strip_html | escape }}">
 
   <section class="hero page-hero quiz-hero" aria-labelledby="quiz-title">
     <div class="hero-bg" aria-hidden="true">
@@ -116,16 +120,21 @@
                 assign vid = fallback_ids[i]
                 assign handle = fallback_handles[i]
                 assign cents = fallback_cents[i] | times: 1
+                assign was_cents = 0
                 assign available = false
                 assign resolved = false
                 if p != blank and p.selected_or_first_available_variant
                   assign v = p.selected_or_first_available_variant
                   assign vid = v.id
                   assign cents = v.price
+                  assign was_cents = v.compare_at_price | default: 0
                   assign available = v.available
                   assign resolved = true
                   assign handle = p.handle
                 endif
+                capture price_label
+                  render 'price', amount: cents
+                endcapture
                 assign blocked = true
                 if available or request.design_mode
                   assign blocked = false
@@ -141,7 +150,7 @@
                 <input class="q-input-hidden" type="radio" name="pack" value="{{ slug }}"{% if blocked %} disabled{% endif %}
                   aria-labelledby="{% if blocked %}{{ labelled_soon }}{% else %}{{ labelled_ok }}{% endif %}" data-labelledby-ok="{{ labelled_ok }}" data-labelledby-soon="{{ labelled_soon }}"
                   aria-describedby="pack-{{ slug }}-pitch pack-{{ slug }}-list"
-                  data-variant="{{ vid }}" data-price="{{ cents }}" data-price-label="{{ cents | money | strip_html | escape }}" data-label="{{ section.settings[name_key] | escape }}"
+                  data-variant="{{ vid }}" data-price="{{ cents }}" data-price-label="{{ price_label | strip_html | escape }}" data-label="{{ section.settings[name_key] | escape }}"
                   data-available="{{ available }}" data-resolved="{{ resolved }}" data-handle="{{ handle | escape }}">
                 <span class="pack-thumb arch" aria-hidden="true">
                   {%- assign img = section.settings[image_key] -%}
@@ -176,7 +185,7 @@
                   {%- endif %}
                   <span class="pack-top">
                     <span class="pack-name" id="pack-{{ slug }}-name">{{ section.settings[name_key] }}</span>
-                    <span class="pack-price" id="pack-{{ slug }}-price" data-price-text>{{ cents | money }}</span>
+                    <span class="pack-price" id="pack-{{ slug }}-price" data-price-text>{% render 'price', amount: cents, compare_at: was_cents %}</span>
                     <span class="q-soon" id="pack-{{ slug }}-soon">Bientôt disponible</span>
                   </span>
                   <span class="pack-pitch" id="pack-{{ slug }}-pitch">{{ section.settings[pitch_key] }}</span>
@@ -468,16 +477,21 @@
                 assign vid = fallback_ids[i]
                 assign handle = fallback_handles[i]
                 assign cents = fallback_cents[i] | times: 1
+                assign was_cents = 0
                 assign available = false
                 assign resolved = false
                 if p != blank and p.selected_or_first_available_variant
                   assign v = p.selected_or_first_available_variant
                   assign vid = v.id
                   assign cents = v.price
+                  assign was_cents = v.compare_at_price | default: 0
                   assign available = v.available
                   assign resolved = true
                   assign handle = p.handle
                 endif
+                capture price_label
+                  render 'price', amount: cents
+                endcapture
                 assign blocked = true
                 if available or request.design_mode
                   assign blocked = false
@@ -488,11 +502,11 @@
               -%}
               <label class="q-option{% if blocked %} is-unavailable{% endif %}">
                 <input type="checkbox" name="{{ oname }}" value="1" aria-describedby="opt-{{ oslug }}-desc"{% if blocked %} disabled{% endif %}
-                  data-variant="{{ vid }}" data-price="{{ cents }}" data-price-label="{{ cents | money | strip_html | escape }}" data-label="{{ section.settings[t_key] | strip_html | escape }}"
+                  data-variant="{{ vid }}" data-price="{{ cents }}" data-price-label="{{ price_label | strip_html | escape }}" data-label="{{ section.settings[t_key] | strip_html | escape }}"
                   data-available="{{ available }}" data-resolved="{{ resolved }}" data-handle="{{ handle | escape }}">
                 <span class="opt-ico" aria-hidden="true"><svg class="ico"><use href="#i-{{ opt_icons[forloop.index0] }}"/></svg></span>
                 <span class="q-option-txt"><span class="q-option-title">{{ section.settings[t_key] }}</span><span class="q-option-desc" id="opt-{{ oslug }}-desc">{{ section.settings[d_key] }}</span></span>
-                <span class="q-option-price" data-price-text>+&nbsp;{{ cents | money }}</span>
+                <span class="q-option-price" data-price-text>{% render 'price', amount: cents, compare_at: was_cents, prefix: '+&nbsp;' %}</span>
                 <span class="q-soon">Bientôt disponible</span>
                 <span class="q-tick" aria-hidden="true"><svg class="ico"><use href="#i-check"/></svg></span>
               </label>
--- a/assets/quiz.js
+++ b/assets/quiz.js
@@ -140,7 +140,8 @@
         cents = Math.round(Number(cents) || 0);
         var neg = cents < 0; cents = Math.abs(cents);
         var i, d = '';
-        if (decSep) { i = String(Math.floor(cents / 100)); d = decSep + ('0' + (cents % 100)).slice(-2); }
+        // montant rond sans décimales, comme snippets/price.liquid : « 99 € »
+        if (decSep) { i = String(Math.floor(cents / 100)); d = cents % 100 ? decSep + ('0' + (cents % 100)).slice(-2) : ''; }
         else i = String(Math.round(cents / 100));
         if (thouSep) i = i.replace(/\B(?=(\d{3})+(?!\d))/g, thouSep);
         return prefix + (neg ? '-' : '') + i + d + suffix;
@@ -1034,6 +1035,19 @@
     function packLabel(value) {
       var i = $('input[name="pack"][value="' + value + '"]', form);
       return i ? i.getAttribute('data-label') : value;
+    }
+
+    // prix affiché sur une carte, avec le prix habituel barré s'il y en a un (même balisage que snippets/price.liquid)
+    function showPrice(el, prefix, label, wasLabel) {
+      if (!wasLabel) { el.textContent = prefix + label; return; }
+      el.textContent = '';
+      var wrap = document.createElement('span'); wrap.className = 'price-sale';
+      var sr1 = document.createElement('span'); sr1.className = 'sr-only'; sr1.textContent = 'Prix habituel\u00a0: ';
+      var s = document.createElement('s'); s.className = 'price-was'; s.textContent = prefix + wasLabel;
+      var sr2 = document.createElement('span'); sr2.className = 'sr-only'; sr2.textContent = 'Prix réduit\u00a0: ';
+      wrap.appendChild(sr1); wrap.appendChild(s); wrap.appendChild(document.createTextNode(' ')); wrap.appendChild(sr2);
+      wrap.appendChild(document.createTextNode(prefix + label));
+      el.appendChild(wrap);
     }
 
     function setAvailability(input, ok, variant) {
@@ -1046,7 +1060,7 @@
           input.setAttribute('data-price', Math.round(Number(variant.price)));
           input.setAttribute('data-price-label', label);
           var priceEl = card && $('[data-price-text]', card);
-          if (priceEl) priceEl.textContent = (input.name === 'pack' ? '' : '+ ') + label;
+          if (priceEl) showPrice(priceEl, (input.name === 'pack' ? '' : '+\u00a0'), label, Number(variant.compare_at_price) > Number(variant.price) ? formatMoney(variant.compare_at_price) : '');
         }
       }
       input.disabled = !ok;
```

## Vérifié hors ligne (copie du thème, fichiers gelés intacts), 01/10 vers 17 h

- `patch -p1` sur des copies des trois versions du tableau : toutes passent. La copie corrigée passe `theme check` (0 erreur, 12 avertissements `RemoteAsset`
  déjà connus) et `node --check`.
- Rendu Liquid simulé (liquidjs, objets Shopify factices) avec le snippet de prix à jour, puis navigateur (Chromium, 375 et 1440 px) :
  - EUR : cartes « 34,90 € », « 54,90 € », « 99 € » ; options « + 9,90 € » ; `data-money-sample` « 1 234,56 € » ;
    Premium + Express : total « 108,90 € » ;
  - CHF : « 34,90 CHF », total « 108,90 CHF » ; USD : « $40.90 », total « $126.80 » (filtres money de Shopify) ;
  - Black Friday sur les packs : « ~~99 €~~ 89 € », total Premium + Express « 98,90 € » (CHF : « 98,90 CHF ») ;
    packs et options en promo : « ~~+ 9,90 CHF~~ + 7,90 CHF », total « 96,90 CHF » ;
  - produit réactivé par `/products/<handle>.js` avec `compare_at_price` : prix barré conservé (« ~~34,90 €~~ 29,90 € ») ;
  - aucune erreur JS, aucun débordement horizontal, aucun prix coupé.
