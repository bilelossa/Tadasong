# Shopify Flow : l’étiquette « à écrire », l’alerte express, l’avis J+3 et l’alerte de l’espace paroles

> **Gratuit** (Shopify Flow est inclus dans le plan Basic). Temps d’installation : 20 minutes environ.
> Process du 01/10/2026 (TADASONG.md §13) : **plus de boutons manuels d’étape.** Claude change les étiquettes lui-même pendant la routine « traite les commandes » (mutations annoncées, puis lancées après votre « oui », SKILL `commandes` §2) et marque la commande exécutée à la livraison. Flow garde **3 automatisations** : l’étiquette `a-ecrire` (+ `express` et l’alerte), la demande d’avis J+3 et, depuis le 01/10/2026 (soir), l’alerte de l’espace paroles (§3 bis : le client a validé ses paroles en ligne, ou une demande est à reprendre à la main).

---

## 0. Ce qu’il faut savoir avant de commencer

### Les étiquettes (balises) utilisées

Toujours en minuscules, sans accent ni espace. **Une seule étiquette d’étape à la fois.**

| Étiquette | Signification | Posée par |
|---|---|---|
| `a-ecrire` | payée, paroles à écrire | Flow (automatique, 5 minutes après le paiement) |
| `paroles-envoyees` | email des paroles parti ; fenêtre de 12 h pour répondre (heure limite dans le champ « Paroles – réponse attendue avant » de la commande) | Claude |
| `en-production` | paroles validées (sans réponse après 12 h, validées par le client, ou express) ; Suno, images ou clip en cours | Claude |
| `livre` | page cadeau créée, email « Ta-da ! » envoyé, commande exécutée (« Traitée ») | Claude (mutation `LivrerCommande`) |
| `express` | contient l’option express 24 h | Flow (automatique) |
| `cadeau` | envoi direct au destinataire prévu | Claude |
| `page-cadeau` | la page cadeau existe et son lien est sur la commande | Claude |
| `cadeau-a-programmer` / `cadeau-programme` | au moins un email cadeau de la commande : à programmer plus tard (date à plus de 30 jours) / programmé chez Resend | Claude |
| `cadeau-envoye` | **tous** les emails cadeau de la commande sont partis (ou annulés), aucun n’attend | Claude |
| `cadeau-annule` | **tous** les envois cadeau de la commande sont annulés par l’acheteur | Claude |
| `avis-demande` | l’email d’avis J+3 est parti | Flow |
| `paroles-validees` | espace paroles : **toutes** les chansons de la commande sont validées par le client sur la page | le Worker de l’espace paroles (retirée par Claude au lancement) |
| `paroles-a-revoir` | espace paroles : au moins une chanson est à reprendre à la main (3 retouches IA atteintes, demande hors sujet, IA en panne…) | le Worker (retirée par Claude une fois traitée) |
| `alerte-paroles` | repère temporaire : « prévenir la personne » | le Worker ; retirée par Flow (§3 bis) ou par Claude |

`valide` n’est plus utilisée : la validation tacite n’a pas d’étiquette propre (elle est notée dans le dossier de la commande).

### Libellés
- L’éditeur Flow est souvent en anglais, même quand l’admin est en français. Les termes anglais sont indiqués *en italique*.
- Les libellés exacts peuvent changer un peu selon les mises à jour de Shopify.

---

## 1. Installer Flow

1. Shopify admin → **Applications** (*Apps*) → **Boutique d’applications Shopify** → cherchez « **Shopify Flow** » (éditeur : Shopify) → **Installer**.
2. Ouvrez **Applications → Flow**.

---

## 2. Workflow 1 : « 1 · Payée → À écrire (auto) »

1. Flow → **Créer un workflow** (*Create workflow*).
2. **Déclencheur** (*Select a trigger*) : cherchez « **Order paid** » (Commande payée) et cliquez dessus.
3. Cliquez sur le **+** sous le déclencheur → **Action** → cherchez « **Wait** » → *How long to wait* : `5` **minutes**.
4. **+** sous Wait → **Action** → « **Add order tags** » (Ajouter des balises de commande) → *Tags* : `a-ecrire`.
5. Les express (conseillé) :
   - **+** sous « Add order tags » → **Condition** → *Add criteria*.
   - Choisissez **Order → Line items → Title** (titre de l’article) avec « **At least one of** » (*au moins un*), puis « **Contains** » (*contient*) → `express`.
   - Sous **Then** (Alors) → **Action** « **Add order tags** » → `express`.
   - Puis **+** → **Action** « **Send internal email** » (email interne) :
     - *To* : votre adresse ;
     - *Subject* : `Commande EXPRESS {{order.name}} : à livrer sous 24 h` ;
     - *Message* : `Commande express reçue : {{order.name}}. Paroles et création au prochain passage, sans fenêtre de 12 h.`
   - Laissez **Otherwise** (Sinon) vide.
6. En haut à gauche, renommez « Untitled workflow » en **1 · Payée → À écrire (auto)**.
7. Cliquez sur **Turn on workflow** (Activer).

---

## 3. Workflow 2 : « Avis J+3 (auto) »

Il se déclenche tout seul quand Claude marque la commande exécutée (mutation `LivrerCommande`, SKILL `commandes` §9.4). Que le déclencheur « Order fulfilled » réagisse à une exécution créée par l’API est à vérifier sur la commande test [T].

1. **Créer un workflow** → déclencheur « **Order fulfilled** » (Commande traitée).
2. **+** → **Action** **Wait** → `3` **days**.
3. **+** → **Condition**, avec **trois critères reliés par OR** :
   - **Order → Tags** : « **None of** » (*aucune*) « Equal to » `cadeau` ;
   - **Order → Tags** : « **At least one of** » « Equal to » `cadeau-envoye` ;
   - **Order → Tags** : « **At least one of** » « Equal to » `cadeau-annule`.

   Ce test évite de demander un avis tant qu’un cadeau programmé n’est pas parti. Claude ne pose `cadeau-envoye` que lorsque **tous** les cadeaux de la commande sont partis (SKILL `commandes` §1) : avec deux chansons-cadeaux, l’avis attend le second.
4. Ajoutez un **quatrième critère relié par AND** (les trois premiers forment un groupe OR) : **Order → Tags** « **None of** » « Equal to » `avis-demande` (pas de double envoi).
5. Sous **Then** :
   - Action « **Send marketing email** » (Shopify Messaging) → créez l’email avec le texte de `EMAILS.md` §5 ;
   - puis Action **Add order tags** → `avis-demande`.
6. Nom : « **2 · Avis J+3 (auto)** » → activer.

> **Bon à savoir sur l’email d’avis :**
> - Cette action n’envoie qu’aux clients **abonnés au marketing** (case newsletter cochée au paiement). Les autres ne reçoivent rien, et c’est voulu par Shopify.
> - Un cadeau programmé **plus de 3 jours** après la livraison ne recevra pas de demande d’avis (Flow ne sait pas attendre jusqu’à une date). C’est accepté.
> - Si l’action « Send marketing email » n’apparaît pas dans Flow : utilisez **Shopify Messaging → Automatisations** → modèle « remercier après un achat » (*thank customers after purchase*), avec une attente de **5 jours après la commande** (≈ J+3 après la livraison).
> - Coût : compris dans les 10 000 emails gratuits par mois de Shopify Messaging.

---

## 3 bis. Workflow 3 : « 3 · Espace paroles : alerte »

Vous prévient par email quand un client **a validé ses paroles** sur la page « Mes paroles », ou quand une chanson est **à reprendre à la main**. Mode d’emploi de l’espace paroles : `boutique/ESPACE-PAROLES.md`.

**Pourquoi une alerte « programmée » ?** Flow n’a **pas** de déclencheur « étiquette de commande ajoutée » : sa liste officielle n’a que « Customer tags added / removed » pour les étiquettes (vérifié le 01/10/2026). On ne peut donc pas écrire « quand `paroles-validees` ou `paroles-a-revoir` est ajoutée → email ». À la place : le Worker de l’espace paroles pose, en même temps que `paroles-validees` ou `paroles-a-revoir`, le repère `alerte-paroles` ; Flow regarde toutes les 15 minutes s’il y en a, vous écrit, puis retire le repère. Délai : **15 minutes au plus**. Le plan Basic n’a pas l’action « Send HTTP request » (plans Grow et plus) [V].

1. Flow → **Créer un workflow** → déclencheur « **Scheduled time** » (*Heure programmée*) → *Repeat* : toutes les **15 minutes** (10 minutes au minimum) [V].
2. **+** → **Action** « **Get order data** » (*Obtenir les données de commande*) → requête (*Query*) : `tag:alerte-paroles` ; nombre maximum : `50`.
3. **+** → **Condition** : au moins un élément de *GetOrderData* (*At least one of*) dont **Name** n’est pas vide. [T : libellé exact du critère de liste dans l’éditeur]
4. Sous **Then** → **Action** « **Send internal email** » :
   - *To* : `bonjour@tadasong.com` (ou votre adresse personnelle) ;
   - *Subject* : `Espace paroles : à traiter` ;
   - *Message* :
   ```
   {% for single_order in GetOrderData %}
   - {{ single_order.name }} : {% if single_order.tags contains "paroles-a-revoir" %}À REPRENDRE À LA MAIN{% elsif single_order.tags contains "paroles-validees" %}paroles validées par le client{% else %}une chanson validée par le client (une autre attend encore){% endif %}
   {% endfor %}
   Rien à faire tout de suite : Claude les traite au prochain passage (9 h / 19 h). Le détail est dans chaque commande, champ « Paroles – historique ».
   ```
5. Toujours sous **Then**, après l’email : **For each** (*Pour chaque*) élément de *GetOrderData* → **Action** « **Remove order tags** » → `alerte-paroles`. Sans cette étape, le même email repartirait tous les quarts d’heure.
6. Nom : « **3 · Espace paroles : alerte** » → **Turn on workflow**.

**Si l’étape 5 n’est pas possible** (« For each » introuvable sous la condition) [T] : supprimez-la et filtrez plutôt sur les commandes modifiées pendant le dernier quart d’heure, requête de l’étape 2 : `tag:alerte-paroles AND updated_at:>'{{ scheduledAt | date_minus: "15 minutes" }}'` (syntaxe de l’exemple officiel). Quelques emails en double restent possibles ; Claude retire de toute façon `alerte-paroles` quand il traite la commande.

**Ce que dit l’email** : « paroles validées par le client » = production au prochain passage ; « une chanson validée… » = commande à 2 chansons, la 1re part en production, l’autre attend ; « À REPRENDRE À LA MAIN » = au prochain passage, Claude vous montre la demande du client et vous décidez ensemble (`ESPACE-PAROLES.md` §4). Vous n’avez rien à faire dans l’admin. Quand Claude lance la création (ou traite la demande) avant le passage de Flow, il retire lui-même `paroles-validees`, `paroles-a-revoir` et `alerte-paroles` (avec l’étiquette `en-production`) : pas d’alerte pour une commande déjà traitée.

Pour une commande à 2 chansons, `paroles-validees` n’apparaît que lorsque **les deux** sont validées ; l’alerte part pourtant dès la première (la routine lit le détail chanson par chanson).

---

## 4. Vous aviez déjà créé les anciens boutons (2 à 5) ?

Les workflows manuels « 2 · → Paroles envoyées », « 3 · → Validé », « 4 · → En production » et « 5 · → Livré » ne servent plus : Claude pose les étiquettes lui-même, et un clic sur « 3 · → Validé » remettrait l’étiquette `valide`, qui n’existe plus.
- Flow → liste des workflows → ouvrez chacun → **Turn off** (Désactiver). Vous pouvez les supprimer ensuite.
- Le workflow 1 reste tel quel.

---

## 5. Les listes enregistrées

1. Shopify admin → **Commandes**.
2. Cliquez sur l’icône **filtre** → **Ajouter un filtre** → **Avec la balise** (*Tagged with*) → tapez l’étiquette → validez.
3. **Enregistrer sous** (*Save as*) avec le nom ci-dessous.

| Liste | Filtre |
|---|---|
| À écrire | balise `a-ecrire` |
| Paroles envoyées (fenêtre de 12 h) | balise `paroles-envoyees` |
| En production | balise `en-production` |
| Express en cours | balise `express`, et **sans** la balise `livre` (*Not tagged with*) |
| Cadeaux à programmer | balise `cadeau-a-programmer` |
| Cadeaux programmés | balise `cadeau-programme`, et **sans** la balise `cadeau-envoye` |
| Paroles validées en ligne | balise `paroles-validees` |
| Paroles à reprendre à la main | balise `paroles-a-revoir` |

Les listes apparaissent sous forme d’onglets en haut de la page Commandes. Elles servent à jeter un œil ; la routine, elle, est menée par Claude.

---

## 6. La routine au quotidien

2 passages « traite les commandes » par jour, à heures fixes. Le détail est dans `.claude/skills/commandes/SKILL.md` §0. En bref :

| Moment | Ce qui se passe | Vous |
|---|---|---|
| Nouvelle commande | Flow pose `a-ecrire` après 5 minutes (+ `express` et l’alerte) | rien |
| Passage : paroles | Claude écrit, contrôle, vous montre, envoie l’email des paroles → `paroles-envoyees` | relire en 1 minute, dire « envoie », confirmer la mise à jour Shopify |
| Le client valide ou fait changer ses paroles en ligne | le Worker pose `paroles-validees` ou `paroles-a-revoir` (+ `alerte-paroles`) ; Flow vous écrit dans les 15 min | rien |
| Passage : réponses | Claude liste d’abord l’espace paroles (validées, à reprendre, fenêtres finies), puis vous demande les réponses reçues sur `bonjour@tadasong.com` | les coller, ou dire « aucune réponse » |
| Passage : production | fenêtre de 12 h finie sans réponse → `en-production` | Suno, écouter le prénom ; « oui » au coût Higgsfield |
| Passage : livraison | page cadeau, email « Ta-da ! », email cadeau programmé, commande exécutée → `livre` | regarder l’aperçu de la page, confirmer |
| 3 jours après | Flow envoie la demande d’avis (abonnés) | rien |

---

## 7. Tester (10 minutes, pendant la commande test de `MISE-EN-PLACE.md`)

1. Passez la commande test (mode test des paiements, `MISE-EN-PLACE.md` §3.4).
2. **Après 5 minutes**, l’étiquette `a-ecrire` est là. Si la commande contient l’option express : `express` aussi, et vous avez reçu l’email interne.
3. Quand Claude a livré la commande (mutation `LivrerCommande`) : dans Flow → **Recent runs** (exécutions récentes), le workflow « 2 · Avis J+3 » doit apparaître « en attente » (*Wait*). S’il n’apparaît pas, dites-le à Claude : le déclencheur ne réagit pas à l’exécution par l’API, et on passera par Shopify Messaging (§3, encadré).
4. Dans 3 jours : un seul email d’avis, seulement si le client test était abonné au marketing.
5. Espace paroles (pendant l’essai de `ESPACE-PAROLES.md` §3.1) : validez des paroles sur la page → dans les 15 minutes, un email « Espace paroles : à traiter » avec le n° de la commande, puis l’étiquette `alerte-paroles` a disparu de la commande (et aucun 2e email au quart d’heure suivant).
6. Vérifiez qu’il n’y a **aucune erreur rouge** dans *Recent runs*.

---

## Sources (consultées le 01/10/2026)

- Déclencheur « Order paid » : https://help.shopify.com/en/manual/shopify-flow/reference/triggers/order-paid
- Liste des déclencheurs (dont « Order fulfilled » ; pour les étiquettes, seulement « Customer tags added / removed ») : https://help.shopify.com/en/manual/shopify-flow/reference/triggers
- Déclencheur « Scheduled time » (10 minutes minimum, fuseau de la boutique) : https://help.shopify.com/en/manual/shopify-flow/reference/triggers/scheduled-time
- Action « Get order data » (100 résultats au plus, boucle `{% for single_order in GetOrderData %}`) : https://help.shopify.com/en/manual/shopify-flow/reference/actions/get-order-data
- Action « Remove order tags » : https://help.shopify.com/en/manual/shopify-flow/reference/actions/remove-order-tags
- Action « Add order tags » (sensible à la casse ; Shopify conseille un « Wait » quand d’autres applis modifient les étiquettes en même temps) : https://help.shopify.com/en/manual/shopify-flow/reference/actions/add-order-tags
- Action « Wait » (90 jours max ; pas d’attente jusqu’à une date précise) : https://help.shopify.com/en/manual/shopify-flow/reference/actions/wait
- Action « Send internal email » (personnel de la boutique seulement) : https://help.shopify.com/en/manual/shopify-flow/reference/actions/send-email
- Conditions (« At least one of », « None of », AND / OR) : https://help.shopify.com/en/manual/shopify-flow/getting-started/understanding-conditions
- Automatisations marketing déplacées dans Shopify Messaging le 24/03/2026 : https://changelog.shopify.com/posts/marketing-automations-are-moving-on-march-24
