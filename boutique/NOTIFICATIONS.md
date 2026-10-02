# Notifications Shopify : « Et maintenant ? » et le test du « Ta-da ! » natif

> Pour qui : vous (copier-coller dans l’admin Shopify, environ 15 min) et Claude (test du « Ta-da ! » pendant la commande test).
> Coût : **0 €** (notifications incluses dans le plan Basic).
> Décisions appliquées (TADASONG.md §13) : validation des paroles **en un clic ou par « OK »** (création tacite après 12 h, en secours), promesse « Livraison en 48 h » (express : 24 h), 2 passages par jour, emails par Resend (`boutique/RESEND.md`).

**Légende**
- **[V]** : vérifié le 01/10/2026 dans la documentation Shopify (help.shopify.com, page des variables des notifications ; shopify.dev, objets Liquid `order`, `line_item`, `fulfillment` ; recherche `search_docs_chunks`).
- **[T]** : à tester (aperçu du modèle, puis commande test).

**Ce qui part, et par qui**

| Email | Envoyé par | Quand |
|---|---|---|
| E1 « Confirmation de commande » + bloc « Et maintenant ? » | Shopify (notification native, §1) | au paiement |
| E2 « Les paroles de la chanson de … sont prêtes » | Resend, lancé par Claude | 1er passage après la commande |
| E3 « Ta-da ! » (lien de la page) | **Resend** (réglage actuel, `canal_tada` = `resend`) ; la notification Shopify « Confirmation d’expédition » seulement si le test du §2 la valide | livraison |

---

## 1. Confirmation de commande : bloc « Et maintenant ? »

**Où :**
1. Shopify → **Paramètres** → **Notifications** → **Notifications client** → **Confirmation de commande** → **Modifier le code**.
2. Dans le code (Cmd + F), cherchez `{{ email_body }}`. Collez le bloc ci-dessous **sur la ligne juste après** la ligne qui contient `{{ email_body }}`.
3. Si un ancien bloc « TADASONG · bloc « Et maintenant ? » » est déjà là, supprimez-le d’abord, du commentaire de début jusqu’au commentaire « fin du bloc TADASONG ».
4. **Enregistrer**, puis **Aperçu** et **Envoyer un email de test** à vous-même.

Ce que fait le bloc :
- il explique la suite en 3 étapes : paroles par email **sous 24 h maximum**, **validation en un clic ou réponse « OK »** (12 h en secours), livraison **en 48 h** (24 h si la commande contient l’option express) ;
- il demande d’ajouter `bonjour@tadasong.com` aux contacts : c’est l’expéditeur de **tous** nos emails (Shopify et Resend : paroles, « Ta-da ! », cadeau) et l’adresse des réponses. Réglage du 01/10/2026 au soir : `pipeline/emails/config.json` → `expediteur` = `Tadasong <bonjour@tadasong.com>`, domaine `tadasong.com` vérifié chez Resend (`RESEND.md` §3). Si cet expéditeur change un jour, changez aussi cette phrase ;
- il montre **chaque** envoi au destinataire de la commande (prénom, adresse, date), lu sur la ligne de chaque chanson : avec deux chansons-cadeaux, les deux apparaissent (les attributs de la commande ne décrivent que la dernière ; ils ne servent plus que de secours, pour une commande passée avec l’ancien questionnaire) ;
- il garde la phrase Premium sur la photo et la case cochée au paiement, comme avant.

Variables utilisées, toutes listées dans la documentation des notifications [V] : `line_items`, `line.title` (titre du produit et de la variante), `line.properties` (propriétés de la ligne, parcourues comme dans le panier du thème : `property.first` = nom, `property.last` = valeur ; rendu à vérifier dans l’aperçu [T]), `attributes['…']` (attributs de la commande), aucune date calculée (la date et l’heure exactes de livraison sont dans l’email E2, calculées par `pipeline/email_resend.py`).

```liquid
{%- comment -%} ===== TADASONG · bloc « Et maintenant ? » (boutique/NOTIFICATIONS.md §1, 01/10/2026) ===== {%- endcomment -%}
{%- assign tds_premium = false -%}
{%- assign tds_express = false -%}
{%- for tds_line in line_items -%}
  {%- assign tds_titre = tds_line.title | downcase -%}
  {%- if tds_titre contains 'premium' -%}{%- assign tds_premium = true -%}{%- endif -%}
  {%- if tds_titre contains 'express' -%}{%- assign tds_express = true -%}{%- endif -%}
{%- endfor -%}
{%- assign tds_cadeau_email = attributes['Cadeau – email'] -%}
{%- assign tds_renonciation = attributes['Renonciation rétractation'] | default: attributes['Fourniture immédiate et renonciation au droit de rétractation'] -%}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:24px 0 16px;background:#EFEAFB;border-radius:14px;">
  <tr>
    <td style="padding:20px 22px;color:#241330;font-size:16px;line-height:1.6;font-weight:500;">
      <p style="margin:0 0 12px;font-size:20px;font-weight:700;color:#45185A;">Et maintenant ?</p>
      {%- if tds_express %}
      <p style="margin:0 0 10px;"><strong>1. Vos paroles arrivent par email en priorité</strong>, et la création de la chanson démarre aussitôt, pour tenir l’option express.</p>
      <p style="margin:0 0 10px;"><strong>2. Une erreur dans un prénom ou un détail ?</strong> Répondez à cet email des paroles au plus vite : nous corrigeons avant la livraison.</p>
      <p style="margin:0 0 10px;"><strong>3. Ta-da ! Livraison sous 24 h</strong> après votre commande : un email avec le lien de votre page privée (écouter, lire les paroles, télécharger).</p>
      {%- else %}
      <p style="margin:0 0 10px;"><strong>1. Vos paroles arrivent par email sous 24 h maximum.</strong> Elles sont écrites dans l’email, lisibles sur téléphone.</p>
      <p style="margin:0 0 10px;"><strong>2. Validez-les en un clic</strong> (ou répondez « OK ») pour lancer la création tout de suite, ou demandez une retouche. Sans nouvelles de vous sous 12 h, nous lançons la création pour tenir le délai. Une retouche fait repartir le délai de la nouvelle version.</p>
      <p style="margin:0 0 10px;"><strong>3. Ta-da ! Livraison en 48 h</strong> après votre commande : un email avec le lien de votre page privée (écouter, lire les paroles, télécharger). L’email des paroles vous donne la date exacte.</p>
      {%- endif %}
      <p style="margin:0;">Pour ne rien manquer, ajoutez <strong>bonjour@tadasong.com</strong> à vos contacts.</p>
      {%- if tds_premium %}
      <p style="margin:12px 0 0;">Vous avez choisi le Premium : pour ajouter une photo pour l’avatar (c’est facultatif), envoyez-la en répondant à l’email de vos paroles.</p>
      {%- endif %}
      {%- assign tds_nb_envois = 0 -%}
      {%- for tds_line in line_items -%}
        {%- assign tds_dest = '' -%}
        {%- assign tds_mail = '' -%}
        {%- assign tds_quand = '' -%}
        {%- for tds_prop in tds_line.properties -%}
          {%- if tds_prop.first == 'Cadeau – destinataire' -%}{%- assign tds_dest = tds_prop.last -%}{%- endif -%}
          {%- if tds_prop.first == 'Cadeau – email' -%}{%- assign tds_mail = tds_prop.last -%}{%- endif -%}
          {%- if tds_prop.first == 'Cadeau – envoi le' -%}{%- assign tds_quand = tds_prop.last -%}{%- endif -%}
        {%- endfor -%}
        {%- if tds_mail != blank %}
          {%- assign tds_nb_envois = tds_nb_envois | plus: 1 %}
      <p style="margin:12px 0 0;"><strong>Envoi au destinataire</strong> : {{ tds_dest | escape }} ({{ tds_mail | escape }}).<br>Date d’envoi : {{ tds_quand | split: ' – ' | first | escape }}.</p>
        {%- endif -%}
      {%- endfor -%}
      {%- if tds_nb_envois == 0 and tds_cadeau_email != blank %}
        {%- assign tds_nb_envois = 1 %}
      <p style="margin:12px 0 0;"><strong>Envoi au destinataire</strong> : {{ attributes['Cadeau – destinataire'] | escape }} ({{ tds_cadeau_email | escape }}).<br>Date d’envoi : {{ attributes['Cadeau – envoi le'] | split: ' – ' | first | escape }}.</p>
      {%- endif %}
      {%- if tds_nb_envois > 0 %}
      <p style="margin:8px 0 0;">{% if tds_nb_envois > 1 %}Chaque cadeau part à sa date{% else %}Le cadeau part à cette date{% endif %}, une fois la chanson prête. Pour modifier ou annuler un envoi, répondez simplement à cet email.</p>
      {%- endif %}
    </td>
  </tr>
</table>
{%- if tds_renonciation != blank %}
<p style="margin:0 0 16px;font-size:13px;line-height:1.5;font-weight:500;color:#6B5A78;">Au moment du paiement, vous avez coché : « Je demande la fourniture immédiate de ce contenu numérique personnalisé et reconnais perdre mon droit de rétractation ».</p>
{%- endif %}
{%- comment -%} ===== fin du bloc TADASONG ===== {%- endcomment -%}
```

**À vérifier dans l’aperçu puis sur la commande test [T]**
- [ ] Le bloc s’affiche sous le message habituel, en français, lisible sur téléphone.
- [ ] Commande avec l’option express : la version « en priorité / sous 24 h » s’affiche (le test repose sur le mot « express » dans le titre de la ligne « Option express 24 h »).
- [ ] Commande avec envoi direct : prénom, adresse et date du destinataire corrects (une ligne par chanson-cadeau ; l’aperçu de Shopify n’a pas de propriétés de ligne : seule la commande test le montre).
- [ ] La phrase sur la case cochée apparaît (elle recopie le texte de la case, inchangé).
- [ ] Langue : Paramètres → **Langues** → le français est la langue par défaut (sinon les notifications partent en anglais).

> Décidé le 01/10/2026 : la photo du Premium est envoyée en réponse à l’email des paroles (pas d’outil en plus).

---

## 2. Tester le « Ta-da ! » natif (Confirmation d’expédition)

**Le réglage actuel : E3 part par Resend** (`pipeline/emails/config.json` → `canal_tada` = `resend`) et Claude exécute la commande dans Shopify **sans** notification (`notifyCustomer: false`, SKILL `commandes` §9.4). Il marche déjà : il donne la vraie date du cadeau (même si l’acheteur l’a changée), la liste des fichiers et les conseils.

La notification Shopify « Confirmation d’expédition » pourrait le remplacer. Les sources se contredisent sur un point : part-elle pour un produit numérique ? [T] On le vérifie sur la commande test, sans rien changer au reste.

**Ce que dit la documentation [V]**
- `fulfillmentCreate` accepte `notifyCustomer` et `trackingInfo` (`number`, `url`, `company`) ; le lien de suivi s’affiche dans l’admin, dans l’email de confirmation d’expédition et, avec les comptes clients, dans l’historique de commande du client.
- Dans le modèle de notification : `fulfillment.tracking_urls` (liste des liens de suivi), `fulfillment.tracking_numbers`, `fulfillment.tracking_company`, `fulfillment.fulfillment_line_items`, `name` (n° de commande), `attributes`.
- L’objet Liquid `fulfillment` renvoie un lien de suivi vide s’il n’y a pas de numéro de suivi : Claude envoie donc toujours un numéro (`TADA-1001`) avec le lien.

**Étape A : préparer le modèle (vous, 5 min)**
1. Paramètres → Notifications → Notifications client → **Confirmation d’expédition** → **Modifier le code**.
2. **Objet de l’email** : remplacez par
   `{% if fulfillment.tracking_urls.first contains '/pages/cadeau-' %}Ta-da ! Votre chanson est prête ({{ name }}){% else %}Votre commande {{ name }} est prête{% endif %}`
3. Collez ce bloc sur la ligne juste après celle qui contient `{{ email_body }}` :

```liquid
{%- comment -%} ===== TADASONG · bloc « Ta-da ! » (boutique/NOTIFICATIONS.md §2) ===== {%- endcomment -%}
{%- assign tds_lien = fulfillment.tracking_urls.first -%}
{%- if tds_lien contains '/pages/cadeau-' -%}
{%- assign tds_nb_pages = 0 -%}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:24px 0 16px;background:#EFEAFB;border-radius:14px;">
  <tr>
    <td style="padding:20px 22px;color:#241330;font-size:16px;line-height:1.6;font-weight:500;">
      <p style="margin:0 0 12px;font-size:20px;font-weight:700;color:#45185A;">Ta-da ! Votre chanson est prête.</p>
      <p style="margin:0 0 16px;">Elle vous attend sur sa page privée : écouter, lire les paroles, télécharger vos fichiers.</p>
      {%- for tds_url in fulfillment.tracking_urls %}
        {%- if tds_url contains '/pages/cadeau-' %}
          {%- assign tds_nb_pages = tds_nb_pages | plus: 1 %}
      <p style="margin:0 0 12px;"><a href="{{ tds_url }}" style="display:inline-block;background:#45185A;color:#FFFCF7;font-weight:700;text-decoration:none;padding:14px 24px;border-radius:999px;">Ouvrir la page de la chanson{% if fulfillment.tracking_urls.size > 1 %} {{ tds_nb_pages }}{% endif %}</a></p>
        {%- endif %}
      {%- endfor %}
      <p style="margin:0 0 10px;">Téléchargez vos fichiers dès maintenant pour en garder une copie chez vous.</p>
      {%- if attributes['Cadeau – email'] != blank %}
      <p style="margin:0 0 10px;">Vous avez programmé un envoi au destinataire : c’est la même page que la sienne. Pour garder la surprise, ne partagez pas ce lien avant. Pour changer la date ou annuler l’envoi, répondez à cet email.</p>
      {%- endif %}
      <p style="margin:0;">Un prénom mal prononcé ? Répondez à cet email : nous corrigeons gratuitement.</p>
    </td>
  </tr>
</table>
{%- endif -%}
{%- comment -%} ===== fin du bloc TADASONG ===== {%- endcomment -%}
```
4. **Enregistrer**. Le reste du modèle (n° de suivi, adresse…) reste celui de Shopify : c’est un test.

**Étape B : la commande test (vous + Claude, pendant la commande test de `MISE-EN-PLACE.md`)**
1. Vous passez la commande test en mode test, avec **votre** adresse email.
2. Claude fait la livraison normale (page de test, E3 par Resend), **puis**, pour ce seul test, lance `LivrerCommande` avec `"notifyCustomer": true` et `trackingInfo` = `{"company": "Tadasong", "number": "TADA-<n°>", "url": "<lien de la page>"}` (mutation annoncée, après votre « oui »).
3. Vous regardez votre boîte (et les indésirables) dans les 15 minutes :
   - [ ] l’email « Ta-da ! Votre chanson est prête (#…) » est arrivé ;
   - [ ] le bouton ouvre bien la page (aperçu tant que le thème n’est pas publié) ;
   - [ ] dans votre espace client, la commande est « Traitée » et le lien de suivi mène à la page.
   Pendant ce test, vous recevez aussi E3 par Resend : c’est normal, comparez les deux.

**Étape C : décider**
- **L’email n’arrive pas, ou le lien manque** : on garde Resend (rien à changer). Retirez le bloc et l’objet modifiés, pour ne pas surprendre un client.
- **Il arrive et vous le préférez** : dites-le à Claude. Il met `canal_tada` à `shopify` dans `pipeline/emails/config.json` ; à partir de là, il ne lance plus `send … tada` et met `notifyCustomer: true`. Limites à connaître : l’email ne donne pas la date du cadeau (celle du questionnaire peut avoir changé), ni la liste des fichiers. Commande à plusieurs chansons : un bouton par page (« Ouvrir la page de la chanson 1 », « … 2 »), dans l’ordre des liens de suivi (`numbers` / `urls` de `LivrerCommande`, SKILL `commandes` §9.4).
- **Un seul des deux à la fois** : sinon l’acheteur reçoit deux emails « Ta-da ! ».

---

## 3. Les autres réglages des notifications (une fois)

- **Expéditeur** : Paramètres → Notifications → **Email de l’expéditeur** = `bonjour@tadasong.com` (domaine authentifié, DMARC `p=none`, fait le 01/10/2026). Ne créez pas de 2e enregistrement DMARC pour Resend (`RESEND.md` §4).
- **Apparence** : Paramètres → Notifications → **Personnaliser les modèles d’email** : logo (`theme/assets/logo-horizontal.svg` exporté en PNG), couleur d’accent `#45185A`.
- **Notifications à laisser telles quelles** : les autres (annulation, remboursement…) restent celles de Shopify.

---

## 4. Sources (consultées le 01/10/2026)

- Variables des notifications (`created_at`, `line_items`, `line.title`, `line.properties`, `attributes`, `name`, `fulfillment.tracking_urls`, `fulfillment.tracking_numbers`, `fulfillment.tracking_company`, `fulfillment.fulfillment_line_items`, `tags`, `metafields`) : https://help.shopify.com/en/manual/fulfillment/setup/notifications/email-variables
- Objets Liquid `order` (`attributes`, `created_at`), `line_item` (`properties`), `fulfillment` (`tracking_url`, `tracking_numbers`) : https://shopify.dev/docs/api/liquid/objects/order · https://shopify.dev/docs/api/liquid/objects/line_item · https://shopify.dev/docs/api/liquid/objects/fulfillment
- `FulfillmentInput` (`notifyCustomer`, `trackingInfo`) et `FulfillmentTrackingInfo` (lien affiché dans l’email d’expédition et l’historique du client) : https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/FulfillmentInput · https://shopify.dev/docs/api/admin-graphql/2026-07/objects/FulfillmentTrackingInfo
- Fuseau de la boutique : `Europe/Paris` (requête `shop { ianaTimezone }`, 01/10/2026).
