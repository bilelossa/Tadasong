# Mechanic : l’email cadeau programmé (tâche prête à coller)

> **PLAN B, archivé (décision du 01/10/2026, TADASONG.md §13).** L’email cadeau part par **Resend** (`RESEND.md`, `pipeline/email_resend.py`, réglage `"canal_cadeau": "resend"` dans `pipeline/emails/config.json`). **N’installez pas cette tâche** tant que ce réglage vaut `resend` : le destinataire recevrait l’email deux fois.
> Si un jour Resend ne convient pas (programmation refusée sur l’offre gratuite, emails en indésirables…) :
> 1. mettez `"canal_cadeau": "mechanic"` dans `pipeline/emails/config.json` (le script refuse alors `cadeau` et `cadeau-parti`) ;
> 2. installez la tâche ci-dessous (essai de 15 jours, puis 16 $/mois : **à décider avec vous avant**), avec l’autorisation d’envoi de l’équipe Mechanic (`GUIDE-APPLIS.md` §6.1) ;
> 3. ne basculez jamais une commande dont l’email cadeau est déjà programmé chez Resend (annulez-le d’abord : `email_resend.py cancel … cadeau --oui`).
>
> Ce qui a changé autour de la tâche depuis sa rédaction : plus de boutons Flow d’étape. L’étiquette `livre` et les liens de la page (`tadasong.pages_cadeau`, `tadasong.page_cadeau`) sont posés par Claude avec la mutation `LivrerCommande` (SKILL `commandes` §9.4) : la tâche réagit à cette étiquette comme avant. Les corrections d’envoi passent par `page_cadeau.py corriger-envoi … --commande-lue …` puis `CorrigerEnvoiCadeau` (`PAGE-CADEAU.md` §4.6, partie plan B). Les mentions de « 5 · → Livré », de Filemonk et des « 5 workflows Flow » ci-dessous datent de l’ancien process.

> Pour qui : le fondateur. Temps d’installation : 20 minutes, test compris.
> Prix : Mechanic coûte 16 $/mois sur le plan Basic (prix suggéré, 15 jours d’essai gratuits). Voir `GUIDE-APPLIS.md` §6.1 (plan B).
> Rien n’est envoyé tant que le **mode test** est coché (c’est le réglage de départ).

---

## 1. Ce que fait la tâche, en clair

1. **Repérer les commandes cadeau.** Quand une commande contient l’adresse « Cadeau – email » (remplie dans le questionnaire, sur la ligne de la chanson et dans les attributs), la tâche lui ajoute l’étiquette `cadeau`. Vous les retrouvez ainsi d’un coup d'œil dans la liste des commandes.
2. **Un cadeau par chanson.** Une commande peut contenir plusieurs chansons offertes à des personnes différentes (v2, octobre 2026) : chaque chanson garde ses infos « Cadeau – … » dans les propriétés de **sa** ligne, et part à **sa** date, vers **sa** page cadeau.
3. **Attendre le bon moment.** Toutes les 10 minutes, et à chaque modification d’une commande, elle vérifie pour chaque cadeau :
   - la commande a l’étiquette `livre` (vous avez cliqué sur « → Livré » dans Flow) ;
   - la date de « Cadeau – envoi le » est arrivée. Sans date, c’est-à-dire avec « Dès que c’est prêt », l’envoi part tout de suite ;
   - le lien de la page cadeau de **cette** chanson est sur la commande : métachamp « Pages cadeau » (une adresse par chanson, toujours rempli par Claude en créant les pages, `PAGE-CADEAU.md`). « Page cadeau » ne sert que de secours, et seulement si la commande ne contient qu’une chanson ;
   - la commande n’est ni annulée, ni remboursée, ni marquée `cadeau-annule`.
4. **Envoyer une seule fois.** La tâche « réserve » d’abord chaque envoi sur la commande (métachamp `tadasong.cadeau_envoi`, puis `cadeau_envoi_2`, `_3`… pour les chansons suivantes ; chacun ne peut être créé qu’une fois). Elle envoie ensuite l’email au destinataire. L’étiquette `cadeau-envoye` n’est posée que lorsque **tous** les envois de la commande sont **confirmés** : tout de suite si un seul cadeau partait, sinon au passage suivant (10 minutes au plus). Même si deux passages tombent en même temps, un seul email part par cadeau.
5. **Vous prévenir si ça coince.** Si un lien manque, si la date est illisible, si l’adresse est invalide, ou si un email réservé n’est toujours pas confirmé parti 30 minutes après (échec d’envoi), vous recevez un email « Cadeau bloqué » qui dit quoi faire, au maximum une fois toutes les 12 heures par cadeau. Elle n’envoie **jamais** la page d’une autre chanson à la place.
6. **Accepter les corrections.** Les infos de la ligne de la chanson ne sont pas modifiables dans Shopify. La tâche applique donc, par priorité : la correction écrite par Claude sur la commande (`tadasong.cadeau_corrections`, pour n’importe quelle chanson), puis les « Détails supplémentaires » de la commande (pour la chanson qu’ils décrivent), puis la ligne (§8).

**L’email cadeau :**
- **Objet :** « Mamie Jo t’a envoyé un cadeau ». S’il est anonyme : « Tu as reçu un cadeau ».
- **Contenu :** le prénom du destinataire, le message de l’acheteur et le bouton « Ouvrir mon cadeau ».
- **Mention en bas :** « Mamie Jo nous a donné votre adresse pour ce cadeau. » S’il est anonyme : « La personne qui vous offre ce cadeau nous a donné votre adresse pour ce cadeau. » Suivie du lien « Confidentialité ».
- **Ce qu’il ne contient pas :** aucune image, aucun lien de suivi, aucune publicité. L’email est 100 % texte et couleurs, aux couleurs Tadasong. Le texte lisible est dans le code de la tâche (§6) ; l’email Resend qui le remplace aujourd’hui est résumé dans `EMAILS.md` §2.

### Étiquettes et métachamps utilisés

| Nom | Qui le pose | Rôle |
|---|---|---|
| `livre` | vous, via Flow « 5 · → Livré » | autorise l’envoi |
| `cadeau` | Mechanic | « cette commande a un envoi cadeau » |
| `cadeau-envoye` | Mechanic | tous les emails cadeau de la commande sont partis (confirmés) |
| `cadeau-test-envoye` | Mechanic (mode test) | tous les emails de test sont partis |
| `cadeau-annule` | vous, à la main | bloque l’envoi (l’acheteur a annulé) |
| `page-cadeau` | Claude (`PAGE-CADEAU.md`) | la page cadeau est créée et son lien est sur la commande |
| `tadasong.pages_cadeau` (métachamp, JSON) | Claude, avant « → Livré » | le lien du bouton « Ouvrir mon cadeau » : `{"<_commande_id>": "https://…"}`, une adresse par chanson, même s’il n’y en a qu’une |
| `tadasong.page_cadeau` (métachamp, URL) | Claude, avant « → Livré » | lien de secours, utilisé seulement si la commande ne contient qu’une chanson (vous pouvez le remplir à la main) |
| `tadasong.cadeau_corrections` (métachamp, JSON) | Claude, après votre accord | corrections d’adresse, de date ou de mot, par chanson : prioritaires sur le questionnaire (§8) |
| `tadasong.cadeau_envoi` (métachamp, JSON) | Mechanic | suivi du 1er cadeau : `en_cours` puis `envoye` avec la date et l’heure. **Personne d’autre n’y écrit** : s’il existe, Mechanic croit le cadeau parti |
| `tadasong.cadeau_envoi_2`, `_3`… (JSON) | Mechanic | même chose pour les chansons-cadeaux suivantes de la commande |

---

## 2. Avant de coller la tâche (prérequis)

- [ ] **Mechanic installé** (`GUIDE-APPLIS.md` §6.1).
- [ ] **Envoi d’emails approuvé par l’équipe Mechanic.** C’est obligatoire : sans cette approbation, l’envoi échoue. Le message à leur envoyer est dans `GUIDE-APPLIS.md` §6.1.
- [ ] **« Read all orders » activé** dans Mechanic → Settings. Sans ce réglage, Mechanic ne voit que les commandes de moins de 60 jours, et un cadeau commandé en octobre pour Noël pourrait ne jamais partir.
- [ ] **Métachamps de commande créés** : « Page cadeau » (`tadasong.page_cadeau`, URL), « Pages cadeau (une par chanson) » (`tadasong.pages_cadeau`, JSON), « Cadeau – suivi d’envoi » (`tadasong.cadeau_envoi`, JSON) et « Cadeau – corrections d’envoi » (`tadasong.cadeau_corrections`, JSON). Claude les crée en une fois avec les définitions des pages cadeau (`PAGE-CADEAU.md` §2.2, après votre accord). À la main, c’est possible aussi : Paramètres → Données personnalisées (*Custom data*) → Commandes (*Orders*) → Ajouter une définition (*Add definition*).

  Le suivi d’envoi sert à voir sur la commande si le cadeau est parti et quand.
- [ ] **Flow actif** (`FLOW.md`) ; l’étiquette `livre` est posée par Claude avec `LivrerCommande` (SKILL `commandes` §9.4).

---

## 3. Installer la tâche

### Méthode A (la plus simple) : importer le fichier tout prêt

1. Ouvrez **Applications → Mechanic**.
2. Sur la page d’accueil de Mechanic, cliquez sur **Import tasks**.
3. Collez tout le contenu du fichier `boutique/mechanic/tadasong-cadeau.json`, puis suivez les étapes.
4. Ouvrez la tâche importée « Tadasong – Email cadeau programmé » et remplissez les **options** (§4).
5. Cliquez sur **Save**. Mechanic demande alors d’autoriser l’accès aux commandes (lecture et écriture) : acceptez.
6. Vérifiez que la tâche est **activée** : interrupteur *Enabled*.

### Méthode B : à la main

1. **Mechanic → Add task.** Choisissez de partir d’une tâche vide. Le libellé du bouton peut varier : « Start from scratch », « New task », etc.
2. **Nom :** `Tadasong – Email cadeau programmé`.
3. **Subscriptions :** collez le bloc du §5.
4. **Code :** effacez ce qui s’y trouve, puis collez le bloc du §6.
5. Les **options** apparaissent sous le code : remplissez-les (§4).
6. Cliquez sur **Save**, acceptez les autorisations, puis vérifiez que la tâche est **activée**.

> Le code de la méthode B est identique au fichier de la méthode A (`boutique/mechanic/tadasong-cadeau.liquid`).

---

## 4. Les options à remplir

| Option | Quoi mettre | Exemple |
|---|---|---|
| **Adresse du site** | l’adresse de la boutique, sans « / » à la fin. Elle sert au lien « Confidentialité ». | `https://tadasong.com` (avant l’achat du domaine : `https://eak722-v2.myshopify.com`) |
| **Email de réponse** | votre adresse de contact. Les réponses du destinataire et les alertes « Cadeau bloqué » y arrivent. En mode test, les emails cadeau y arrivent aussi. | `bonjour@tadasong.com` |
| **Nom expéditeur** | le nom affiché dans la boîte de réception | `Tadasong` |
| **Mode test** | **coché** pour commencer. Décochez seulement après le test du §7. | — |

> L’adresse d’expédition est gérée par Mechanic : par défaut, une adresse en `@mail.usemechanic.com` qui affiche « Tadasong ». Pour envoyer depuis `bonjour@tadasong.com`, voir `GUIDE-APPLIS.md` §6.1, point 5 (gratuit).

---

## 5. Abonnements (*Subscriptions*) à coller

```
shopify/orders/updated
mechanic/scheduler/10min
mechanic/user/trigger
mechanic/actions/perform
```

- `shopify/orders/updated` : réagit dès que vous cliquez sur « → Livré ». Ça sert pour les envois « Dès que c’est prêt ».
- `mechanic/scheduler/10min` : vérifie toutes les 10 minutes les cadeaux programmés (au plus 10 minutes de retard sur l’heure choisie). C’est gratuit : Mechanic ne facture pas au nombre de passages. Si vous préférez une vérification par heure, remplacez cette ligne par `mechanic/scheduler/hourly`.
- `mechanic/user/trigger` : ajoute le bouton **Run task**. Il lance une vérification immédiate et plus large, qui rattrape aussi les commandes sans l’étiquette `cadeau`.
- `mechanic/actions/perform` : nécessaire pour enchaîner les étapes « réserver → envoyer → étiqueter ».

---

## 6. Code à coller

```liquid
{% comment %}
  TADASONG – Email cadeau programmé (v2 – octobre 2026)

  Envoie l'email « {signature} t'a envoyé un cadeau » au destinataire choisi par l'acheteur,
  quand la commande porte l'étiquette « livre » et que la date « Cadeau – envoi le » est passée.
  v2 : une commande peut contenir PLUSIEURS chansons-cadeaux. Chaque chanson garde ses infos
  « Cadeau – … » dans les propriétés de SA ligne ; son lien est dans le métachamp JSON
  tadasong.pages_cadeau ({"<_commande_id>": "https://…"}), ou dans tadasong.page_cadeau
  quand la commande ne contient qu'une chanson. Sans propriétés de ligne (anciennes commandes) :
  attributs de la commande, comme en v1.
  Corrections (v2.1) : les propriétés de ligne ne sont pas modifiables dans Shopify. Pour la chanson
  nommée dans « Cadeau – commande », les attributs (Détails supplémentaires, modifiables) l'emportent ;
  pour toutes, le métachamp JSON tadasong.cadeau_corrections ({"<_commande_id>": {"Cadeau – email": …}})
  l'emporte sur tout. Voir MECHANIC-cadeau.md §8.
  Anti-doublon : chaque cadeau est d'abord « réservé » (métachamp tadasong.cadeau_envoi pour
  le 1er, cadeau_envoi_2, _3… pour les suivants, créé une seule fois), puis l'email part. L'étiquette
  « cadeau-envoye » n'est posée que lorsque TOUS les envois de la commande sont confirmés.
  Une réservation jamais confirmée après 30 minutes (email en échec) déclenche « Cadeau bloqué ».
  Modèle suivi : tâche officielle Mechanic « Add a gift message form… email recipients after fulfillment ».

  Ordre des options :
  {{ options.adresse_du_site__required }}
  {{ options.email_de_reponse__email_required }}
  {{ options.nom_expediteur__required }}
  {{ options.mode_test__boolean }}
{% endcomment %}

{% assign site = options.adresse_du_site__required | strip %}
{% assign dernier_caractere = site | slice: -1, 1 %}
{% if dernier_caractere == "/" %}
  {% assign longueur = site.size | minus: 1 %}
  {% assign site = site | slice: 0, longueur %}
{% endif %}
{% assign email_fondateur = options.email_de_reponse__email_required | strip %}
{% assign expediteur = options.nom_expediteur__required | strip | default: "Tadasong" %}

{% if options.mode_test__boolean %}
  {% assign cle_envoi = "cadeau_envoi_test" %}
  {% assign tag_envoye = "cadeau-test-envoye" %}
{% else %}
  {% assign cle_envoi = "cadeau_envoi" %}
  {% assign tag_envoye = "cadeau-envoye" %}
{% endif %}

{% if event.topic == "mechanic/actions/perform" %}
  {% comment %} ===== Étapes 2 et 3 : après la réservation → email ; après l'email → suivi (+ étiquette si c'était le dernier) ===== {% endcomment %}

  {% if event.preview %}
    {% assign etape_apercu = action.meta.etape | default: "reserver" %}
    {% if etape_apercu == "envoyer" %}
      {% assign type_apercu = "email" %}
    {% else %}
      {% assign type_apercu = "shopify" %}
    {% endif %}
    {% capture exemple_action %}
      {
        "type": {{ type_apercu | json }},
        "meta": {
          "etape": {{ etape_apercu | json }},
          "order_id": "gid://shopify/Order/1234567890",
          "commande": "#1001",
          "cle": {{ cle_envoi | json }},
          "etiquette": {{ tag_envoye | json }},
          "etiquette_finale": true,
          "marqueur": { "statut": "en_cours", "event_id": "apercu", "chanson": "TS-APERCU-1", "reserve_le": "2026-01-01T07:00:00Z" },
          "digest": "apercu-digest",
          "email": {
            "to": "destinataire@example.com",
            "subject": "Mamie Jo t’a envoyé un cadeau",
            "body": "<p>Aperçu de l’email cadeau</p>",
            "reply_to": "vous@example.com",
            "from_display_name": "Tadasong"
          }
        },
        "run": {
          "ok": true,
          "result": { "data": { "metafieldsSet": { "metafields": [ { "id": "gid://shopify/Metafield/1", "compareDigest": "apercu-digest" } ], "userErrors": [] } } }
        }
      }
    {% endcapture %}
    {% assign action = exemple_action | parse_json %}
  {% endif %}

  {% if action.meta.etape == "reserver" and action.type == "shopify" %}
    {% assign reservation = action.run.result.data.metafieldsSet.metafields.first %}
    {% if action.run.ok and reservation.id != blank and reservation.compareDigest != blank %}
      {% assign meta = action.meta %}
      {% assign meta["etape"] = "envoyer" %}
      {% assign meta["digest"] = reservation.compareDigest %}
      {% action "email", __meta: meta %}
        {{ action.meta.email | json }}
      {% endaction %}
    {% else %}
      {% log
        message: "Réservation refusée : ce cadeau a déjà été pris en charge par un autre passage (ou Shopify a refusé). Aucun email n’est parti depuis ce passage.",
        commande: action.meta.commande,
        reservation: action.meta.cle,
        resultat: action.run.result
      %}
    {% endif %}

  {% elsif action.meta.etape == "envoyer" and action.type == "email" %}
    {% if action.run.ok %}
      {% assign marqueur = action.meta.marqueur %}
      {% assign marqueur["statut"] = "envoye" %}
      {% assign marqueur["envoye_le"] = "now" | date: "%FT%TZ", tz: "UTC" %}
      {% action "shopify", __perform_event: false %}
        mutation {
          metafieldsSet(metafields: [{
            ownerId: {{ action.meta.order_id | json }}
            namespace: "tadasong"
            key: {{ action.meta.cle | json }}
            type: "json"
            value: {{ marqueur | json | json }}
            compareDigest: {{ action.meta.digest | json }}
          }]) {
            metafields { id }
            userErrors { field message code }
          }
          {% if action.meta.etiquette_finale %}
          tagsAdd(id: {{ action.meta.order_id | json }}, tags: [{{ action.meta.etiquette | json }}]) {
            userErrors { field message }
          }
          {% endif %}
        }
      {% endaction %}
    {% else %}
      {% error "L’email cadeau n’a pas pu partir. La réservation est gardée pour éviter tout envoi en double : regardez l’action email dans Mechanic avant de relancer (voir MECHANIC-cadeau.md, « Renvoyer un cadeau »)." %}
    {% endif %}
  {% endif %}

{% else %}
  {% comment %} ===== Étape 1 : trouver les cadeaux à envoyer et les réserver ===== {% endcomment %}

  {% assign maintenant = "now" | date: "%s" | plus: 0 %}
  {% assign candidats = array %}
  {% assign cadeau_tague_ici = false %}

  {% comment %}
    Coût GraphQL : Shopify refuse toute requête dont le coût prévu dépasse 1 000 points.
    Une commande ci-dessous ≈ 66 points (20 lignes, 20 métachamps) ; 10 commandes par page ≈ 662 points.
    Ne pas augmenter ces nombres sans refaire le calcul (connexion = 2 + first × coût d'un élément).
  {% endcomment %}
  {% capture champs %}
    id
    legacyResourceId
    name
    tags
    cancelledAt
    displayFinancialStatus
    customAttributes { key value }
    lineItems(first: 20) { nodes { id customAttributes { key value } } }
    metafields(namespace: "tadasong", first: 20) { nodes { key value } }
  {% endcapture %}

  {% if event.topic == "shopify/orders/updated" %}
    {% comment %} Tri rapide sur les données reçues : commande cadeau ? livrée ? {% endcomment %}
    {% assign tags_recus = order.tags | split: ", " %}
    {% assign email_recu = "" %}
    {% for attribut in order.note_attributes %}
      {% assign cle = attribut.name | downcase | replace: "–", "-" | replace: "—", "-" | remove: " " %}
      {% if cle == "cadeau-email" and attribut.value != blank %}
        {% assign email_recu = attribut.value | strip %}
      {% endif %}
    {% endfor %}
    {% for ligne in order.line_items %}
      {% for propriete in ligne.properties %}
        {% assign cle = propriete.name | downcase | replace: "–", "-" | replace: "—", "-" | remove: " " %}
        {% if cle == "cadeau-email" and propriete.value != blank %}
          {% assign email_recu = propriete.value | strip %}
        {% endif %}
      {% endfor %}
    {% endfor %}

    {% if email_recu != blank %}
      {% unless tags_recus contains "cadeau" %}
        {% action "shopify", __perform_event: false %}
          mutation {
            tagsAdd(id: {{ order.admin_graphql_api_id | json }}, tags: ["cadeau"]) {
              userErrors { field message }
            }
          }
        {% endaction %}
        {% assign cadeau_tague_ici = true %}
      {% endunless %}
    {% endif %}

    {% if tags_recus contains "livre" %}
      {% unless tags_recus contains tag_envoye or tags_recus contains "cadeau-annule" %}
        {% unless event.preview %}
          {% capture requete %}
            query {
              order(id: {{ order.admin_graphql_api_id | json }}) {
                {{ champs }}
              }
            }
          {% endcapture %}
          {% assign resultat = requete | shopify %}
          {% if resultat.data.order %}
            {% assign candidats = candidats | push: resultat.data.order %}
          {% endif %}
        {% endunless %}
      {% endunless %}
    {% endif %}

  {% elsif event.topic contains "mechanic/scheduler/" or event.topic == "mechanic/user/trigger" %}
    {% comment %}
      Toutes les 10 min : commandes livrées, marquées « cadeau », pas encore entièrement envoyées.
      Bouton « Run task » : recherche plus large (rattrape aussi les commandes sans l'étiquette « cadeau »),
      des plus récentes aux plus anciennes (200 commandes au plus par passage).
    {% endcomment %}
    {% if event.topic == "mechanic/user/trigger" %}
      {% assign recherche = "tag:'livre' AND tag_not:'" | append: tag_envoye | append: "' AND tag_not:'cadeau-annule'" %}
      {% assign recentes_d_abord = true %}
    {% else %}
      {% assign recherche = "tag:'livre' AND tag:'cadeau' AND tag_not:'" | append: tag_envoye | append: "' AND tag_not:'cadeau-annule'" %}
      {% assign recentes_d_abord = false %}
    {% endif %}

    {% unless event.preview %}
      {% assign curseur = nil %}
      {% for page in (1..20) %}
        {% capture requete %}
          query {
            orders(first: 10, after: {{ curseur | json }}, query: {{ recherche | json }}, sortKey: CREATED_AT, reverse: {{ recentes_d_abord | json }}) {
              pageInfo { hasNextPage endCursor }
              nodes {
                {{ champs }}
              }
            }
          }
        {% endcapture %}
        {% assign resultat = requete | shopify %}
        {% assign candidats = resultat.data.orders.nodes | default: array | concat: candidats %}
        {% if resultat.data.orders.pageInfo.hasNextPage %}
          {% assign curseur = resultat.data.orders.pageInfo.endCursor %}
        {% else %}
          {% break %}
        {% endif %}
      {% endfor %}
    {% endunless %}
  {% endif %}

  {% if event.preview %}
    {% capture exemple_commandes %}
      [
        {
          "id": "gid://shopify/Order/1234567890",
          "legacyResourceId": "1234567890",
          "name": "#1001",
          "tags": ["livre", "cadeau"],
          "cancelledAt": null,
          "displayFinancialStatus": "PAID",
          "customAttributes": [
            { "key": "Cadeau – destinataire", "value": "Léa" },
            { "key": "Cadeau – email", "value": "destinataire@example.com" },
            { "key": "Cadeau – envoi le", "value": "Jeudi 1 janvier 2026 à 08:00 (Europe/Paris) – 2026-01-01T08:00:00+01:00" },
            { "key": "Cadeau – signature", "value": "De la part de : Mamie Jo" },
            { "key": "Cadeau – commande", "value": "TS-APERCU-1" }
          ],
          "lineItems": { "nodes": [
            { "id": "gid://shopify/LineItem/1", "customAttributes": [
              { "key": "Prénom", "value": "Léa" },
              { "key": "Cadeau – destinataire", "value": "Léa" },
              { "key": "Cadeau – email", "value": "destinataire@example.com" },
              { "key": "Cadeau – message", "value": "Joyeux anniversaire ma puce !\nOn t’aime fort." },
              { "key": "Cadeau – envoi le", "value": "Jeudi 1 janvier 2026 à 08:00 (Europe/Paris) – 2026-01-01T08:00:00+01:00" },
              { "key": "Cadeau – signature", "value": "De la part de : Mamie Jo" },
              { "key": "_commande_id", "value": "TS-APERCU-1" }
            ] },
            { "id": "gid://shopify/LineItem/2", "customAttributes": [
              { "key": "Prénom", "value": "Tom" },
              { "key": "Cadeau – destinataire", "value": "Tom" },
              { "key": "Cadeau – email", "value": "parent.tom@example.com" },
              { "key": "Cadeau – envoi le", "value": "Dès que c’est prêt (après validation des paroles)" },
              { "key": "Cadeau – signature", "value": "Anonyme" },
              { "key": "_commande_id", "value": "TS-APERCU-2" }
            ] }
          ] },
          "metafields": { "nodes": [
            { "key": "pages_cadeau", "value": "{\"TS-APERCU-1\":\"https://tadasong.com/pages/cadeau-exemple1\",\"TS-APERCU-2\":\"https://tadasong.com/pages/cadeau-exemple2\"}" },
            { "key": "cadeau_corrections", "value": "{\"TS-APERCU-2\":{\"Cadeau – email\":\"parent.tom.corrige@example.com\"}}" }
          ] }
        }
      ]
    {% endcapture %}
    {% assign candidats = exemple_commandes | parse_json %}
  {% endif %}

  {% comment %} Infos d'un cadeau que l'on peut corriger (clés « Cadeau – … » normalisées) {% endcomment %}
  {% assign champs_cadeau = "cadeau-destinataire,cadeau-email,cadeau-message,cadeau-envoile,cadeau-signature" | split: "," %}

  {% for commande in candidats %}
    {% comment %} Métachamps « tadasong » de la commande : liens, corrections, réservations déjà faites {% endcomment %}
    {% assign mf = hash %}
    {% for noeud in commande.metafields.nodes %}
      {% assign cle_mf = noeud.key %}
      {% assign valeur_mf = noeud.value %}
      {% assign mf[cle_mf] = valeur_mf %}
    {% endfor %}
    {% assign pages = nil %}
    {% assign pages_texte = mf["pages_cadeau"] | default: "" | strip %}
    {% assign premier_caractere = pages_texte | slice: 0, 1 %}
    {% if premier_caractere == "{" %}
      {% assign pages = pages_texte | parse_json %}
    {% endif %}
    {% comment %}
      Corrections d'envoi (MECHANIC-cadeau.md §8), écrites par Claude après accord du fondateur :
      {"<_commande_id>": {"Cadeau – email": "…", "Cadeau – envoi le": "… – 2026-12-31T08:00:00+01:00", "Cadeau – message": "…"}}.
      Elles l'emportent sur tout le reste : les propriétés de ligne ne sont pas modifiables dans Shopify.
    {% endcomment %}
    {% assign corrections = nil %}
    {% assign corrections_texte = mf["cadeau_corrections"] | default: "" | strip %}
    {% assign premier_caractere = corrections_texte | slice: 0, 1 %}
    {% if premier_caractere == "{" %}
      {% assign corrections = corrections_texte | parse_json %}
    {% endif %}

    {% comment %} Attributs de la commande (carte « Détails supplémentaires »), clés normalisées {% endcomment %}
    {% assign attributs = hash %}
    {% for attribut in commande.customAttributes %}
      {% assign cle = attribut.key | downcase | replace: "–", "-" | replace: "—", "-" | remove: " " %}
      {% assign valeur = attribut.value | strip %}
      {% assign attributs[cle] = valeur %}
    {% endfor %}
    {% assign chanson_des_attributs = attributs["cadeau-commande"] | default: "" | strip %}

    {% comment %}
      Les cadeaux de la commande : un par ligne de chanson qui porte « Cadeau – email »
      (clés normalisées : « Cadeau – email » → « cadeau-email »). Si aucune ligne n'en porte
      (anciennes commandes), le cadeau décrit par les attributs de la commande.
      Pour la chanson nommée dans « Cadeau – commande », les attributs l'emportent sur sa ligne :
      identiques au départ, ils sont modifiables dans l'admin (Détails supplémentaires), la ligne non.
      Les attributs ne créent PAS de cadeau en plus : ils recopient toujours le cadeau d'une des lignes.
    {% endcomment %}
    {% assign cadeaux = array %}
    {% assign ids_vus = array %}
    {% assign ids_chansons = array %}
    {% for ligne in commande.lineItems.nodes %}
      {% assign infos = hash %}
      {% for attribut in ligne.customAttributes %}
        {% assign cle = attribut.key | downcase | replace: "–", "-" | replace: "—", "-" | remove: " " %}
        {% assign valeur = attribut.value | strip %}
        {% assign infos[cle] = valeur %}
      {% endfor %}
      {% assign id_ligne = infos["_commande_id"] | default: "" %}
      {% if id_ligne != blank %}
        {% unless ids_chansons contains id_ligne %}
          {% assign ids_chansons = ids_chansons | push: id_ligne %}
        {% endunless %}
      {% endif %}
      {% if infos["cadeau-email"] != blank %}
        {% assign id_chanson = infos["_commande_id"] | default: ligne.id %}
        {% unless ids_vus contains id_chanson %}
          {% if chanson_des_attributs != blank and chanson_des_attributs == id_chanson and attributs["cadeau-email"] != blank %}
            {% for champ in champs_cadeau %}
              {% assign infos[champ] = attributs[champ] %}
            {% endfor %}
          {% endif %}
          {% assign infos["id"] = id_chanson %}
          {% assign cadeaux = cadeaux | push: infos %}
          {% assign ids_vus = ids_vus | push: id_chanson %}
        {% endunless %}
      {% endif %}
    {% endfor %}
    {% if cadeaux.size == 0 and attributs["cadeau-email"] != blank %}
      {% assign infos = attributs %}
      {% assign infos["id"] = chanson_des_attributs | default: "commande" %}
      {% assign cadeaux = cadeaux | push: infos %}
    {% endif %}
    {% if cadeaux.size == 0 %}
      {% continue %}
    {% endif %}
    {% assign nb_cadeaux = cadeaux.size %}

    {% unless commande.tags contains "cadeau" or cadeau_tague_ici %}
      {% action "shopify", __perform_event: false %}
        mutation {
          tagsAdd(id: {{ commande.id | json }}, tags: ["cadeau"]) {
            userErrors { field message }
          }
        }
      {% endaction %}
    {% endunless %}

    {% if commande.cancelledAt != nil or commande.displayFinancialStatus == "REFUNDED" or commande.displayFinancialStatus == "VOIDED" %}
      {% log message: "Commande annulée ou remboursée : pas d’email cadeau.", commande: commande.name %}
      {% continue %}
    {% endif %}
    {% unless commande.tags contains "livre" %}
      {% continue %}
    {% endunless %}
    {% if commande.tags contains tag_envoye or commande.tags contains "cadeau-annule" %}
      {% continue %}
    {% endif %}

    {% assign restants = 0 %}
    {% assign deja_envoyes = 0 %}
    {% assign a_reserver = array %}

    {% for brut in cadeaux %}
      {% assign numero = forloop.index %}
      {% assign cadeau = brut %}
      {% if numero == 1 %}
        {% assign cle_cadeau = cle_envoi %}
      {% else %}
        {% assign cle_cadeau = cle_envoi | append: "_" | append: numero %}
      {% endif %}
      {% if nb_cadeaux > 1 %}
        {% assign libelle = "cadeau " | append: numero | append: " sur " | append: nb_cadeaux %}
      {% else %}
        {% assign libelle = "cadeau" %}
      {% endif %}

      {% comment %} Correction d'envoi de CETTE chanson (prioritaire) {% endcomment %}
      {% assign corrige = false %}
      {% if corrections %}
        {% assign correction = corrections[cadeau.id] %}
        {% if correction %}
          {% for paire in correction %}
            {% assign cle_corr = paire[0] | downcase | replace: "–", "-" | replace: "—", "-" | remove: " " %}
            {% if champs_cadeau contains cle_corr %}
              {% assign valeur_corr = paire[1] | strip %}
              {% assign cadeau[cle_corr] = valeur_corr %}
              {% assign corrige = true %}
            {% endif %}
          {% endfor %}
        {% endif %}
      {% endif %}

      {% assign probleme = "" %}
      {% assign conseil = "" %}
      {% assign deja = mf[cle_cadeau] | default: "" | strip %}
      {% if deja != blank %}
        {% if deja contains '"envoye"' %}
          {% assign deja_envoyes = deja_envoyes | plus: 1 %}
          {% log message: "Cadeau déjà envoyé : rien à faire.", commande: commande.name, cadeau: libelle, reservation: cle_cadeau, correction_ignoree: corrige %}
          {% continue %}
        {% endif %}
        {% comment %}
          Réservé mais pas (encore) confirmé envoyé : normal pendant quelques minutes (email en file d'attente).
          Au-delà de 30 minutes, l'email a échoué : rien ne repart tout seul (pas de doublon), on prévient.
          Tant qu'il reste ainsi, pas d'étiquette « envoyé ».
        {% endcomment %}
        {% assign reserve_s = 0 %}
        {% assign premier_caractere = deja | slice: 0, 1 %}
        {% if premier_caractere == "{" %}
          {% assign suivi = deja | parse_json %}
          {% if suivi.reserve_le != blank %}
            {% assign reserve_s = suivi.reserve_le | date: "%s" | plus: 0 %}
          {% endif %}
        {% endif %}
        {% assign age_reservation = maintenant | minus: reserve_s %}
        {% if age_reservation < 1800 %}
          {% assign restants = restants | plus: 1 %}
          {% log message: "Cadeau réservé, envoi en cours : rien à faire.", commande: commande.name, cadeau: libelle, reservation: cle_cadeau %}
          {% continue %}
        {% endif %}
        {% assign probleme = "l’email a été préparé mais n’a jamais été confirmé parti (échec d’envoi ?). Il ne repart pas tout seul, pour éviter un doublon" %}
        {% assign conseil = "Regardez l’action email de cette tâche dans Mechanic (Events), puis suivez « Renvoyer un cadeau » (MECHANIC-cadeau.md §8)." %}
      {% endif %}

      {% assign destinataire_email = cadeau["cadeau-email"] | default: "" | strip %}
      {% if probleme == blank %}
        {% comment %} Adresse du destinataire {% endcomment %}
        {% assign email_valide = destinataire_email | match: '\A[A-Za-z0-9.!#$%&\x27*+\-/=?^_`{|}~]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+\z' %}
        {% if email_valide == nil or destinataire_email.size > 254 %}
          {% assign probleme = "l’adresse email du destinataire n’est pas valide (" | append: destinataire_email | append: ")" %}
        {% endif %}

        {% comment %} Date d'envoi : la partie ISO après « – » (ex. 2026-12-24T08:00:00+01:00). Sans date = dès que c'est prêt. {% endcomment %}
        {% assign envoi_texte = cadeau["cadeau-envoile"] | default: "" | strip %}
        {% assign trouve_iso = envoi_texte | match: '\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})' %}
        {% capture date_iso %}{{ trouve_iso }}{% endcapture %}
        {% assign date_iso = date_iso | strip %}
        {% assign echeance = -1 %}
        {% if date_iso != blank %}
          {% assign secondes = date_iso | date: "%s" %}
          {% assign secondes_ok = secondes | match: '\A\d{9,11}\z' %}
          {% if secondes_ok %}
            {% assign echeance = secondes | plus: 0 %}
          {% endif %}
        {% elsif envoi_texte == blank or envoi_texte contains "Dès que" %}
          {% assign echeance = 0 %}
        {% endif %}
        {% if probleme == blank and echeance < 0 %}
          {% assign probleme = "la date d’envoi est illisible (« " | append: envoi_texte | append: " »)" %}
        {% endif %}
        {% if probleme != blank %}
          {% assign conseil = "Les infos du questionnaire ne sont pas modifiables dans Shopify : demandez à Claude une « correction d’envoi » pour ce cadeau (MECHANIC-cadeau.md §8)." %}
        {% endif %}

        {% if probleme == blank and echeance > maintenant %}
          {% assign restants = restants | plus: 1 %}
          {% log message: "Cadeau programmé plus tard : on attend.", commande: commande.name, cadeau: libelle, envoi_prevu: date_iso, corrige: corrige %}
          {% continue %}
        {% endif %}

        {% comment %}
          Lien de la page cadeau de CETTE chanson :
          - d'abord pages_cadeau[_commande_id] (Claude l'écrit toujours, même pour une seule chanson) ;
          - page_cadeau seulement si la commande ne contient qu'UNE chanson : avec plusieurs chansons,
            il pourrait être la page d'une autre chanson de la commande. Jamais de lien deviné.
        {% endcomment %}
        {% assign lien = "" %}
        {% if pages %}
          {% assign lien = pages[cadeau.id] | default: "" | strip %}
        {% endif %}
        {% if lien == blank and nb_cadeaux == 1 and ids_chansons.size <= 1 %}
          {% assign lien = mf["page_cadeau"] | default: "" | strip %}
        {% endif %}
        {% assign lien_valide = lien | match: '\Ahttps://[^\s"<>]+\z' %}
        {% if probleme == blank and lien_valide == nil %}
          {% if pages or ids_chansons.size > 1 or nb_cadeaux > 1 %}
            {% assign probleme = "le lien de la page cadeau de cette chanson manque : métachamp « Pages cadeau » (tadasong.pages_cadeau), clé « " | append: cadeau.id | append: " »" %}
          {% else %}
            {% assign probleme = "le lien de la page cadeau est vide ou invalide (métachamp « Page cadeau » de la commande)" %}
          {% endif %}
          {% assign conseil = "Demandez à Claude de créer la page cadeau de cette chanson et de la lier à la commande (PAGE-CADEAU.md, étape 10)." %}
        {% endif %}
      {% endif %}

      {% if probleme != blank %}
        {% assign restants = restants | plus: 1 %}
        {% assign cle_alerte = "tadasong_alerte_cadeau_" | append: commande.legacyResourceId | append: "_" | append: numero %}
        {% log message: "Cadeau bloqué", commande: commande.name, cadeau: libelle, probleme: probleme %}
        {% unless cache[cle_alerte] %}
          {% capture corps_alerte %}
            <p>Bonjour,</p>
            <p>L’email cadeau de la commande <strong>{{ commande.name | escape }}</strong>{% if nb_cadeaux > 1 %} ({{ libelle | escape }}, destinataire : {{ cadeau["cadeau-destinataire"] | escape }}){% endif %} n’est pas parti : {{ probleme | escape }}.</p>
            <p>{{ conseil | escape }}</p>
            <p>Ensuite, attendez le prochain passage (10 minutes) ou cliquez sur « Run task » dans Mechanic.</p>
            <p><a href="https://{{ shop.myshopify_domain }}/admin/orders/{{ commande.legacyResourceId }}">Ouvrir la commande</a></p>
            <p>Cet avertissement ne sera pas répété avant 12 heures.</p>
          {% endcapture %}
          {% action "email", __perform_event: false %}
            {
              "to": {{ email_fondateur | json }},
              "subject": {{ "Cadeau bloqué – commande " | append: commande.name | json }},
              "body": {{ corps_alerte | strip | json }},
              "from_display_name": "Mechanic · Tadasong"
            }
          {% endaction %}
          {% action "cache", __perform_event: false %}
            {
              "setex": {
                "key": {{ cle_alerte | json }},
                "value": true,
                "ttl": 43200
              }
            }
          {% endaction %}
        {% endunless %}
        {% continue %}
      {% endif %}

      {% comment %} ===== Préparer l'email ===== {% endcomment %}
      {% assign prenom = cadeau["cadeau-destinataire"] | default: "" | strip %}
      {% assign signature = cadeau["cadeau-signature"] | default: "" | strip | remove_first: "De la part de :" | remove_first: "De la part de" | strip %}
      {% assign signature_min = signature | downcase %}
      {% if signature_min == "anonyme" %}
        {% assign signature = "" %}
      {% endif %}
      {% assign message = cadeau["cadeau-message"] | default: "" | strip %}

      {% if signature != blank %}
        {% assign titre = signature | append: " t’a envoyé un cadeau" %}
        {% assign mention = signature | append: " nous a donné votre adresse pour ce cadeau." %}
      {% else %}
        {% assign titre = "Tu as reçu un cadeau" %}
        {% assign mention = "La personne qui vous offre ce cadeau nous a donné votre adresse pour ce cadeau." %}
      {% endif %}
      {% assign titre = titre | strip_newlines | truncate: 150, "" %}

      {% assign destinataire_final = destinataire_email %}
      {% assign sujet = titre %}
      {% if options.mode_test__boolean %}
        {% assign destinataire_final = email_fondateur %}
        {% assign sujet = "[TEST → " | append: destinataire_email | append: "] " | append: titre %}
      {% endif %}

      {% capture corps %}
<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{{ titre | escape }}</title>
</head>
<body style="margin:0;padding:0;background:#FBF5EC;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:#FBF5EC;">Une chanson rien que pour toi. Ouvre ton cadeau quand tu veux.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#FBF5EC;">
  <tr>
    <td align="center" style="padding:24px 12px;">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:560px;background:#FFFCF7;border:1px solid #EFEAFB;border-radius:18px;">
        <tr>
          <td align="center" style="background:#1B1640;border-radius:18px 18px 0 0;padding:28px 24px 22px;">
            <div style="font-size:26px;line-height:1;color:#EDB445;">&#9733;</div>
            <div style="padding-top:8px;font-family:'Bodoni Moda','Bodoni 72',Didot,Georgia,'Times New Roman',serif;font-size:24px;letter-spacing:0.5px;color:#FBF5EC;">Tadasong</div>
          </td>
        </tr>
        <tr>
          <td style="padding:32px 28px 8px;font-family:Figtree,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;color:#241330;">
            <h1 style="margin:0 0 16px;font-family:'Bodoni Moda','Bodoni 72',Didot,Georgia,'Times New Roman',serif;font-weight:600;font-size:28px;line-height:1.2;color:#45185A;">{{ titre | escape }}</h1>
            {% if prenom != blank %}<p style="margin:0 0 12px;font-size:16px;line-height:1.55;">Bonjour {{ prenom | escape }},</p>{% endif %}
            <p style="margin:0 0 20px;font-size:16px;line-height:1.55;">Une chanson a été créée rien que pour toi. Elle t’attend derrière le rideau : un clic, et le spectacle commence.</p>
            {% if message != blank %}
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#EFEAFB;border-radius:14px;">
              <tr>
                <td style="padding:18px 20px;font-size:16px;line-height:1.55;color:#241330;">
                  <em>« {{ message | escape | newline_to_br }} »</em>
                  {% if signature != blank %}<br><span style="font-weight:600;color:#45185A;">— {{ signature | escape }}</span>{% endif %}
                </td>
              </tr>
            </table>
            {% endif %}
            <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:28px auto 10px;">
              <tr>
                <td align="center" bgcolor="#45185A" style="border-radius:999px;">
                  <a href="{{ lien | escape }}" style="display:inline-block;padding:15px 32px;font-family:Figtree,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;font-size:17px;font-weight:700;color:#FFFCF7;text-decoration:none;border-radius:999px;">Ouvrir mon cadeau</a>
                </td>
              </tr>
            </table>
            <p style="margin:0 0 22px;text-align:center;font-size:13px;line-height:1.5;color:#6B5A78;">Rien à installer, aucun compte à créer.</p>
            <p style="margin:0 0 8px;font-size:13px;line-height:1.5;color:#6B5A78;">Le bouton ne s’ouvre pas ? Copiez ce lien dans votre navigateur :<br><a href="{{ lien | escape }}" style="color:#45185A;word-break:break-all;">{{ lien | escape }}</a></p>
          </td>
        </tr>
        <tr>
          <td style="padding:18px 28px 26px;border-top:1px solid #EFEAFB;font-family:Figtree,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;font-size:12px;line-height:1.5;color:#6B5A78;">
            {{ mention | escape }} Vous ne recevrez pas d’autre email de notre part.<br>
            <a href="{{ site | escape }}/policies/privacy-policy" style="color:#45185A;">Confidentialité</a> · Tadasong
          </td>
        </tr>
      </table>
    </td>
  </tr>
</table>
</body>
</html>
      {% endcapture %}

      {% assign options_email = hash %}
      {% assign options_email["to"] = destinataire_final %}
      {% assign options_email["subject"] = sujet %}
      {% assign options_email["body"] = corps | strip %}
      {% assign options_email["reply_to"] = email_fondateur %}
      {% assign options_email["from_display_name"] = expediteur %}

      {% assign marqueur = hash %}
      {% assign marqueur["statut"] = "en_cours" %}
      {% assign marqueur["event_id"] = event.id %}
      {% assign marqueur["chanson"] = cadeau.id %}
      {% assign marqueur["reserve_le"] = "now" | date: "%FT%TZ", tz: "UTC" %}

      {% assign meta = hash %}
      {% assign meta["etape"] = "reserver" %}
      {% assign meta["order_id"] = commande.id %}
      {% assign meta["commande"] = commande.name %}
      {% assign meta["cle"] = cle_cadeau %}
      {% assign meta["etiquette"] = tag_envoye %}
      {% assign meta["corrige"] = corrige %}
      {% assign meta["marqueur"] = marqueur %}
      {% assign meta["email"] = options_email %}
      {% assign a_reserver = a_reserver | push: meta %}
    {% endfor %}

    {% comment %}
      Étiquette « envoyé » posée avec l'email SEULEMENT s'il est le dernier cadeau de la commande ET le seul
      à partir dans ce passage (tous les autres déjà confirmés envoyés). Si plusieurs cadeaux partent
      ensemble, l'un d'eux peut échouer : l'étiquette est alors posée au passage suivant (10 min) par
      la vérification ci-dessous, une fois TOUS les envois confirmés.
    {% endcomment %}
    {% assign finale = false %}
    {% if restants == 0 and a_reserver.size == 1 %}
      {% assign finale = true %}
    {% endif %}

    {% if a_reserver.size == 0 and restants == 0 and deja_envoyes == nb_cadeaux %}
      {% comment %} Tous les cadeaux sont confirmés partis mais l'étiquette manque : on la pose. {% endcomment %}
      {% action "shopify", __perform_event: false %}
        mutation {
          tagsAdd(id: {{ commande.id | json }}, tags: [{{ tag_envoye | json }}]) {
            userErrors { field message }
          }
        }
      {% endaction %}
    {% endif %}

    {% for preparation in a_reserver %}
      {% assign meta = preparation %}
      {% assign meta["etiquette_finale"] = finale %}
      {% log message: "Cadeau prêt : réservation de l’envoi", commande: commande.name, reservation: meta.cle, corrige: meta.corrige, mode_test: options.mode_test__boolean %}

      {% action "shopify", __meta: meta %}
        mutation {
          metafieldsSet(metafields: [{
            ownerId: {{ meta.order_id | json }}
            namespace: "tadasong"
            key: {{ meta.cle | json }}
            type: "json"
            value: {{ meta.marqueur | json | json }}
            compareDigest: null
          }]) {
            metafields { id compareDigest }
            userErrors { field message code }
          }
        }
      {% endaction %}
    {% endfor %}
  {% endfor %}
{% endif %}
```

---

## 7. Procédure de test (à faire une fois, avant d’ouvrir la vente)

**Préparation**

1. Vérifiez la tâche : **mode test coché** et votre adresse dans « Email de réponse ».
2. Regardez l’aperçu sous le code (*Preview*). Il doit montrer une action **shopify** (`metafieldsSet`, la réservation) avec un exemple de commande #1001. Dans l’aperçu de l’étape suivante, il doit aussi montrer une action **email**. C’est un aperçu : rien n’est envoyé. L’exemple contient une correction d’envoi : la 2e réservation doit viser `parent.tom.corrige@example.com`. Si l’aperçu affiche une erreur ou l’ancienne adresse, copiez-la à Claude avant d’aller plus loin.
3. Activez le mode test des paiements. Avec Shopify Payments : Paramètres → Paiements → Shopify Payments → Gérer → **Activer le mode test**. Vous saisirez vous-même une carte de test Shopify au paiement.

**Commande de test**

4. Depuis l’aperçu du thème, passez une commande avec le questionnaire et activez « Envoyer directement au destinataire » :
   - **email du destinataire :** une deuxième adresse à vous ;
   - **message :** quelques lignes, avec un retour à la ligne ;
   - **date :** aujourd’hui, **dans 15 minutes** ;
   - **signature :** « Mamie Test ».
5. Dans Shopify → Commandes, ouvrez la commande et vérifiez trois choses :
   - la carte **Détails supplémentaires** affiche les lignes « Cadeau – … » et la ligne « Cadeau – envoi le » se termine par une date du type `2026-11-02T14:35:00+01:00` ;
   - après environ 5 minutes, l’étiquette `a-ecrire` apparaît (Flow) ;
   - l’étiquette `cadeau` apparaît (Mechanic).
6. Demandez à Claude de créer la page cadeau de cette commande de test (`PAGE-CADEAU.md`, avec un clip de démo) : il remplit **Pages cadeau** et **Page cadeau**. À défaut (commande à une seule chanson), dans la commande, section **Métachamps**, mettez dans **Page cadeau** une adresse https de test (par exemple `https://tadasong.com/pages/cadeau-test`), puis enregistrez.
7. Passez la commande en « livrée » : **Plus d’actions → Exécuter l’automatisation Flow** (*Run Flow automation*) → « 5 · → Livré ». L’étiquette `livre` apparaît.

**Vérifications**

8. Dans Mechanic, ouvrez la tâche et regardez **Events** (les événements récents) :
   - avant l’heure choisie, le journal dit « Cadeau programmé plus tard : on attend. » ;
   - au premier passage après l’heure choisie (10 minutes au plus), vous voyez la réservation, puis l’email, puis l’étiquette.
9. Dans **votre** boîte (l’adresse « Email de réponse »), l’email arrive avec l’objet `[TEST → votre-deuxieme@adresse] Mamie Test t'a envoyé un cadeau`. Contrôlez :
   - le prénom et le message, retours à la ligne compris ;
   - le bouton, qui doit ouvrir le lien ;
   - la mention « Mamie Test nous a donné votre adresse pour ce cadeau. » et le lien Confidentialité ;
   - l’affichage sur téléphone **et** sur ordinateur, y compris Gmail en mode sombre ;
   - l’étiquette `cadeau-test-envoye` sur la commande, et le métachamp de suivi avec `"statut":"envoye"`.
10. **Test anti-doublon :** cliquez sur **Run task**. Aucun nouvel email ne doit partir.
11. **Test d’alerte :** refaites une petite commande cadeau avec « Dès que c’est prêt », sans remplir « Page cadeau », puis lancez « → Livré ». Vous devez recevoir « Cadeau bloqué – commande #… ». Remplissez ensuite le lien et attendez 10 minutes : l’email de test part.
12. **Test d’annulation :** sur une troisième commande, ajoutez l’étiquette `cadeau-annule` avant « → Livré ». Rien ne doit partir.
12 bis. **Test à deux chansons-cadeaux :** une commande avec deux chansons, deux destinataires (vos deux adresses) et deux dates à 15 minutes d’écart. Claude crée les deux pages : « Pages cadeau » contient deux adresses. Après « → Livré » : un 1er email part à la 1re date vers la 1re page, **sans** l’étiquette `cadeau-test-envoye` ; le 2e part à la 2e date vers la 2e page, puis l’étiquette est posée.
12 ter. **Test de correction :** sur une commande de test pas encore envoyée (date dans 1 heure), demandez à Claude « corrige l’envoi cadeau de #… : date dans 20 minutes, adresse <votre 2e adresse> ». Après votre « oui », l’email de test part à la nouvelle heure, vers la nouvelle adresse (visible dans l’objet `[TEST → …]`).

**Passage en réel**

13. Ajoutez à la main l’étiquette `cadeau-envoye` à **toutes vos commandes de test**. Sinon, une fois le mode test décoché, elles enverraient un vrai email à l’adresse saisie.
14. Dans la tâche, **décochez Mode test** puis cliquez sur **Save**.
15. Désactivez le mode test des paiements.
16. Pendant la première semaine, jetez un œil aux **Events** de la tâche après chaque « → Livré ».

---

## 8. Cas particuliers

**L’acheteur veut changer la date, l’adresse ou le message (avant l’envoi)**

Les infos « Cadeau – … » de la **ligne de la chanson** ne sont pas modifiables dans Shopify. La tâche lit donc d’abord les corrections.
1. **Le plus simple, valable pour tous les cadeaux :** dites à Claude, par exemple, « corrige l’envoi cadeau de #1001 : date le 31/12 à 8 h, adresse lea@exemple.fr ». Il lit la commande, prépare la correction (`PAGE-CADEAU.md` §4.6), vous l’annonce, puis l’écrit sur la commande (métachamp « Cadeau – corrections d’envoi ») après votre « oui ». Mechanic l’applique au passage suivant (10 minutes au plus).
2. **À la main, seulement pour le cadeau décrit dans « Détails supplémentaires »** (la chanson nommée dans « Cadeau – commande » : pour une commande à un seul cadeau, c’est lui) : carte **Détails supplémentaires** → **Modifier** (icône crayon, si elle est proposée). Pour la date, ne changez que la partie après « – », au format exact `2026-12-24T08:00:00+01:00` (`+01:00` en hiver, `+02:00` de fin mars à fin octobre). Ces attributs l’emportent sur la ligne de cette chanson ; une correction écrite par Claude l’emporte sur les deux.
3. Le mot s’affiche aussi sur la page cadeau : Claude la corrige en même temps (`PAGE-CADEAU.md` §4.3).
4. Une correction ne change **pas** un cadeau déjà parti ou en cours d’envoi : voir « Renvoyer un cadeau ».

**L’acheteur annule l’envoi cadeau**
- Ajoutez l’étiquette `cadeau-annule`.

**Renvoyer un cadeau** (le destinataire ne l’a pas reçu, adresse mal tapée, email en échec)
1. Si l’adresse était fausse : faites-la corriger d’abord (ci-dessus, point 1).
2. Sur la commande, section Métachamps, videz « Cadeau – suivi d’envoi » puis enregistrez. Pour la 2e chanson-cadeau ou les suivantes (`cadeau_envoi_2`…, sans case dans l’admin), demandez à Claude : il supprime ce métachamp avec la mutation `RetirerChampsPage` de `PAGE-CADEAU.md` §4.3 (`ownerId` = la commande, clé `cadeau_envoi_2`), après votre accord.
3. Retirez l’étiquette `cadeau-envoye` si elle est là.
4. Dans Mechanic, cliquez sur **Run task**. Seul ce cadeau repart, une seule fois : les autres ont gardé leur suivi.

**L’email est parti en double**
- Normalement, c’est impossible : la réservation est unique. Si ça arrive, copiez les Events de la tâche et demandez à Claude de les analyser (ou écrivez à team@usemechanic.com).

**« Cadeau bloqué » reçu**
- L’email dit la raison et quoi faire :
  - adresse invalide ou date illisible → demandez à Claude une correction d’envoi (point 1 ci-dessus) ;
  - lien de la page manquant → demandez à Claude de créer la page de cette chanson et de la lier à la commande ;
  - email préparé mais jamais confirmé parti (plus de 30 minutes) → regardez l’action email dans les Events de la tâche, puis « Renvoyer un cadeau ».
- Ensuite, attendez 10 minutes ou cliquez sur **Run task**.

---

## 9. Limites connues (à garder en tête)

- **Précision :** l’email part au plus 10 minutes après l’heure choisie (passage toutes les 10 minutes).
- **Plusieurs chansons-cadeaux par commande : oui** (v2). Chaque chanson est lue sur sa ligne (au plus 20 lignes par commande), corrigée s’il le faut (§8), et son lien dans « Pages cadeau ». Les anciennes commandes sans propriétés de ligne restent gérées par les attributs (un seul cadeau).
- **Étiquette `cadeau-envoye` :** posée avec l’email quand il est le seul à partir et le dernier de la commande ; quand plusieurs cadeaux partent au même passage, elle arrive au passage suivant (10 minutes au plus), une fois tous les envois confirmés.
- **Coût des requêtes :** Shopify refuse toute requête de plus de 1 000 points. La tâche lit 10 commandes par requête (≈ 660 points) et 20 pages au plus par passage, soit 200 commandes ; « Run task » les prend des plus récentes aux plus anciennes.
- **Expéditeur :** tant que l’adresse personnalisée n’est pas validée, l’email part de `…@mail.usemechanic.com` en affichant « Tadasong ». Le destinataire peut quand même répondre : la réponse arrive à votre adresse grâce à « Email de réponse ».
- **Délivrabilité :** pensez à dire à l’acheteur, dans l’email de livraison, de prévenir le destinataire de surveiller ses spams.
- **Suivi d’ouverture :** la documentation de Mechanic ne mentionne aucun suivi d’ouverture, et nous n’ajoutons ni image ni lien de suivi. Pour savoir si le cadeau a été ouvert, il faut passer par la page cadeau elle-même : c’est prévu côté thème ou appli privée, pas dans cet email.
- **Si l’email échoue après la réservation** (rare : panne Mechanic ou Postmark), la tâche **ne renvoie pas** automatiquement, pour éviter un doublon. Elle affiche une erreur rouge dans Events et, 30 minutes plus tard, vous envoie « Cadeau bloqué » (si l’envoi d’emails remarche). Il faut alors suivre « Renvoyer un cadeau » (§8). Tant que ce cadeau n’est pas parti, la commande ne reçoit pas l’étiquette `cadeau-envoye`, même si ses autres cadeaux sont partis : c’est le signe qu’il reste quelque chose à faire.

---

## 10. Documentation utilisée (Mechanic et Shopify, consultée le 01/10/2026)

- Abonnements et délais : https://learn.mechanic.dev/core/tasks/subscriptions
- Liste des sujets d’événements, dont `mechanic/scheduler/10min`, `hourly` et `mechanic/user/trigger` : https://learn.mechanic.dev/platform/events/topics
- Action Email (`to`, `subject`, `body`, `reply_to`, `from_display_name` ; envoi transactionnel uniquement, via Postmark) : https://learn.mechanic.dev/core/actions/email
- Email : approbation obligatoire par l’équipe Mechanic : https://learn.mechanic.dev/platform/email · adresse personnalisée : https://learn.mechanic.dev/platform/email/custom-email-domain
- Action Shopify (mutations GraphQL) : https://learn.mechanic.dev/core/actions/shopify
- Balise `action` (formes de syntaxe, `__meta`, `__perform_event`) : https://learn.mechanic.dev/platform/liquid/tags/action
- Balise `log` : https://learn.mechanic.dev/platform/liquid/tags/log
- Filtres Mechanic (`match`, `date`, `parse_json`, `shopify`) : https://learn.mechanic.dev/platform/liquid/filters
- `hash` / `array` / `push` : https://learn.mechanic.dev/platform/liquid/keyword-literals
- Cache (action `setex`, lecture `cache[clé]`, indisponible en aperçu) : https://learn.mechanic.dev/core/actions/cache et https://learn.mechanic.dev/platform/liquid/objects/cache
- Options de tâche (`__required`, `__email`, `__boolean`) : https://learn.mechanic.dev/core/tasks/options
- Aperçus et données d’exemple (*stub data*) : https://learn.mechanic.dev/core/tasks/previews
- Analyse planifiée plutôt que webhooks (passage toutes les 10 minutes et bouton manuel) : https://learn.mechanic.dev/techniques/batch-processing-of-events
- « Read all orders » (60 jours par défaut) : https://learn.mechanic.dev/platform/shopify/read-all-orders
- Import et export de tâches : https://learn.mechanic.dev/core/tasks/import-and-export
- **Modèle anti-doublon** (réservation par `metafieldsSet` avec `compareDigest: null`, puis email via `mechanic/actions/perform`) repris de la tâche officielle « Add a gift message form to your Shopify theme and email recipients after fulfillment » : https://tasks.mechanic.dev/add-a-gift-message-form-to-your-shopify-theme-and-email-recipients-after-fulfillment (code : https://github.com/lightward/mechanic-tasks) et du tutoriel https://learn.mechanic.dev/resources/tutorials/add-a-gift-message-form-to-your-shopify-theme
- Recherche de commandes Shopify (`tag:`, `tag_not:`, `reverse`) : https://shopify.dev/docs/api/admin-graphql/latest/queries/orders. Les requêtes et mutations de la tâche (v2) ont été validées contre le schéma GraphQL Admin de Shopify (version 2026-10) le 01/10/2026.
- Coût des requêtes et limite de 1 000 points par requête : https://shopify.dev/docs/apps/build/apis/graphql-admin/rate-limits
