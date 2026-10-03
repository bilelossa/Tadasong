# Page cadeau privée : une page Shopify par chanson livrée

> Pour qui : Claude (session principale, connecteur Shopify) et le fondateur (confirmations, contrôle à l'œil).
> Coût : **0 $**. Les fichiers vont dans Shopify **Contenu → Fichiers** (inclus dans le plan Basic). Aucune appli.
> Règle : chaque mutation est **annoncée en clair, puis lancée seulement après un « oui »** du fondateur.
> Opérations GraphQL : toutes écrites en entier ci-dessous et **validées** avec `validate_graphql_codeblocks` le 01/10/2026 (schéma Admin 2026-10). Aucune n’a encore été exécutée.
> Process du 01/10/2026 (TADASONG.md §13) : plus de Filemonk ni de Mechanic. Après la page : emails par Resend (`RESEND.md`), puis la mutation `LivrerCommande` (SKILL `commandes` §9.4) qui pose les liens, exécute la commande et met `livre`. Mechanic reste un plan B documenté (`MECHANIC-cadeau.md`).
> Scripts : `pipeline/page_cadeau.py` (prépare les variables, contrôle les réponses), `pipeline/staged_upload.py` (envoie les fichiers), `pipeline/handle_cadeau.py` (adresse secrète). Aucun ne parle à Shopify.

## À faire avant la première vraie page

**La session principale (Claude), une seule fois, chaque mutation annoncée puis lancée après un « oui »** (ordre complet : `MISE-EN-PLACE.md`) :
1. Requête **`DefinitionsCadeau`** (§2.1, lecture) : vérifier qu’aucune définition n’existe encore et relire le domaine principal.
2. Mutation **`CreerDefinitionsCadeau`** (§2.2) : les **16 définitions** de métachamps (11 sur les pages, 5 sur les commandes : `page_cadeau`, `pages_cadeau`, `fin_fenetre`, et `cadeau_envoi`, `cadeau_corrections` gardés pour le plan B). Une erreur `TAKEN` = déjà là, sans gravité. Relancer `DefinitionsCadeau` pour contrôler.
3. Hors page cadeau : mutation **`RattacherQuestionnaire`** (§2.4), qui donne le modèle `creer` à la page « Créer sa chanson » (après la publication du thème sur mesure ; la personne peut aussi le faire dans l’admin).
4. Recommandé : le clip complet d’Adam dans Fichiers (`MISE-EN-PLACE.md` §2.2), puis une **page de démonstration** par le vrai chemin (§3, aucune donnée de client) pour tester l’envoi des fichiers, la page et le bouton « Remercier » avant la 1re commande. Coût : 0 $.

**La personne, elle-même :**
1. Répondre « oui » (ou non) à chaque mutation annoncée par Claude.
2. Pour chaque page : regarder l’aperçu sur téléphone **et** ordinateur, connectée à l’admin (§3, étape 9) et dire « c’est bon ».
3. ~~Décider la durée de conservation~~ **Décidé le 01/10/2026 : 6 mois** après la livraison (§6).
4. Au lancement : publier le thème sur mesure et retirer le mot de passe **avant** d’envoyer le moindre vrai lien (§2.3).

---

## 0. En bref

```
livraison/ prête (SKILL §9)
  └─ page_cadeau.py preparer ─► PreparerEnvoi ─► staged_upload.py ─► EnregistrerFichiers ─► page_cadeau.py enregistres
       └─ EtatFichiers (READY) ─► page_cadeau.py completer ─► CreerPageCadeau ─► page_cadeau.py lier ─► VerifierPageCadeau
            └─ page_cadeau.py verifier ─► contrôle à l'œil ─► emails E4/E5/E3 (email_resend.py) ─► LivrerCommande (SKILL §9)
```

Une chanson = **une page**. Une commande avec deux chansons a donc deux pages (et deux liens, voir §4.1).
Après la livraison, l’adresse, la date ou le mot de l’envoi cadeau se corrigent avec `corriger-envoi` (§4.6).

---

## 1. Les choix, et pourquoi

| Sujet | Choix | Pourquoi |
|---|---|---|
| Support | Une **page Shopify** (modèle `cadeau`) par chanson | Exclue du plan du site et de la recherche par `seo.hidden` (documenté) ; pas de liste parcourable en Liquid, contrairement aux métaobjets. |
| Adresse | `/pages/cadeau-<12 caractères aléatoires>` (ex. `cadeau-k7m2q9x4w8ra`), **sans prénom** | Le lien passe dans WhatsApp, l’historique, les journaux. 36¹² ≈ 4,7 × 10¹⁸ possibilités : impossible à deviner. `handle_cadeau.py --avec-prenom` existe mais est déconseillé. |
| Moteurs | `seo.hidden = 1` + `noindex` du thème (`template.suffix == 'cadeau'`) | `seo.hidden` retire la page du sitemap et de la recherche de la boutique, et ajoute noindex/nofollow. |
| Onglet / aperçu WhatsApp | `global.title_tag` = « Un cadeau t’attend », `global.description_tag` neutre | Le titre interne « Cadeau #1001 » et le prénom n’apparaissent jamais dans l’aperçu. |
| Données | Métachamps de page `tadasong.*` (§2) | Le thème (`sections/gift-reveal.liquid`) les lit. Dès qu’un seul existe, **rien** de la démo d’Adam n’est repris. |
| Fichiers | Contenu → Fichiers, noms anonymes `tadasong-<code>-clip.mp4`, `-chanson.mp3`, `-paroles.pdf`, `-pochette.png` | Même domaine que la boutique : le bouton « Télécharger » fonctionne. Filemonk exige une connexion client : inutilisable pour le destinataire. |
| Vidéo | Clip livré **entier** ; contrôle de durée local / Shopify à 1 s près | Corrige le retour « la vidéo s’arrête avant la fin ». |
| « Remercier » | Email de l’acheteur sur la page **seulement** si « Cadeau – remerciement par email » = Oui **et** cadeau non anonyme (l’envoi direct signé « Anonyme » est le seul cas anonyme ; un lien partagé par l’acheteur ne l’est jamais) **et** un nom qui offre (signature, sinon « De la part de ») **et** email valide | Sinon pas de bouton email : le thème écrit « Remercier {de} » et masque le bouton sans nom. Accord « Oui » sans nom : Claude demande le nom avec les paroles (SKILL `commandes` §4). L’email est visible par toute personne qui a le lien : l’acheteur l’a accepté dans le questionnaire. |
| Lien sur la commande | `tadasong.pages_cadeau` (JSON, une adresse par `_commande_id`) **toujours**, et `tadasong.page_cadeau` (URL), posés par `LivrerCommande` | Le lien se retrouve depuis la commande dans l’admin. Le lien de suivi de l’exécution (`trackingInfo.url`) le montre aussi à l’acheteur dans son espace client. En plan B, Mechanic lit d’abord `pages_cadeau` et n’utilise `page_cadeau` que si la commande ne contient **qu’une** chanson. |
| Corrections d’envoi | `brief.json` mis à jour par `corriger-envoi`, puis `email_resend.py` (reprogrammer, ou annuler et reprogrammer) ; plan B : `tadasong.cadeau_corrections` (JSON) | Les propriétés de ligne ne sont pas modifiables dans Shopify (§4.6). |
| `tadasong.cadeau_envoi` | **Jamais écrit par Claude** (vide avec Resend) | Plan B seulement : c’est la « réservation » anti-doublon de Mechanic. S’il existe, Mechanic croit le cadeau parti et **n’envoie rien** ; `email_resend.py` refuse aussi l’envoi si `brief.json` contient `cadeau_envoi`. |

**Données d’enfant : le minimum.** Sur la page : prénom, titre, paroles, clip, mot de la personne qui offre. Rien d’autre (pas d’âge, pas de nom de famille, pas d’email du destinataire). Jamais de fichier de `assets/tests-lylia/`.

---

## 2. Mise en place (une seule fois)

### 2.1 Vérifier l’existant (lecture) — validée

```graphql
query DefinitionsCadeau {
  page: metafieldDefinitions(first: 30, ownerType: PAGE, namespace: "tadasong") {
    nodes { id key name type { name } validations { name value } pinnedPosition }
  }
  commande: metafieldDefinitions(first: 30, ownerType: ORDER, namespace: "tadasong") {
    nodes { id key name type { name } pinnedPosition }
  }
  shop { primaryDomain { url } }
}
```
Lu le 01/10/2026 (fin de journée) : **aucune définition** (ni page, ni commande) ; domaine principal `https://tadasong.com`, SSL actif (le matin, c’était encore `https://eak722-v2.myshopify.com`). `page_cadeau.py` utilise `https://tadasong.com` par défaut : si la requête renvoie un autre domaine, passer `--domaine <url>` à `preparer`.

### 2.2 Créer les définitions (16 d’un coup) — validée

11 sur les **pages**, 5 sur les **commandes**. `storefront: NONE` : le thème Liquid lit quand même les valeurs ; seule l’API Storefront est fermée. `pin: true` : les champs apparaissent dans la fiche de la page et de la commande. Une erreur `TAKEN` sur une ligne veut dire « existe déjà » : sans gravité. Version du 01/10/2026 (validée le jour même) : `fin_fenetre` ajouté (heure limite de la fenêtre de 12 h, écrite par Claude après E2/E2b, SKILL §2) ; descriptions sans Mechanic ; `cadeau_envoi` et `cadeau_corrections` gardés pour le plan B, **non épinglés** (vides avec Resend).

```graphql
mutation CreerDefinitionsCadeau {
  destinataire: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "destinataire", name: "Cadeau – prénom affiché",
    description: "Prénom de l’enfant (ou de la personne) qui reçoit la chanson.", type: "single_line_text_field",
    validations: [{ name: "max", value: "60" }], access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  deLaPart: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "de_la_part", name: "Cadeau – de la part de",
    description: "Personne qui offre, sans « De la part de : ». Vide = cadeau anonyme.", type: "single_line_text_field",
    validations: [{ name: "max", value: "80" }], access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  emailRemerciement: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "email_remerciement", name: "Cadeau – email pour remercier",
    description: "Email de l’acheteur, seulement s’il a coché l’accord. Vide = pas de bouton email.", type: "single_line_text_field",
    validations: [{ name: "regex", value: "^[A-Za-z0-9._+'-]+@[A-Za-z0-9-]+(\\.[A-Za-z0-9-]+)*\\.[A-Za-z]{2,}$" }, { name: "max", value: "254" }],
    access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  titre: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "titre", name: "Cadeau – titre de la chanson",
    type: "single_line_text_field", validations: [{ name: "max", value: "120" }], access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  message: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "message", name: "Cadeau – mot de la personne qui offre",
    type: "multi_line_text_field", validations: [{ name: "max", value: "1000" }], access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  video: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "video", name: "Cadeau – clip vidéo",
    description: "Vidéo de Contenu > Fichiers (MP4), lue en entier sur la page.", type: "file_reference",
    validations: [{ name: "file_type_options", value: "[\"Video\"]" }], access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  audio: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "audio", name: "Cadeau – chanson MP3",
    description: "Fichier MP3 de Contenu > Fichiers.", type: "file_reference",
    access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  pdfParoles: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "pdf_paroles", name: "Cadeau – paroles PDF",
    description: "PDF de Contenu > Fichiers (bouton « Télécharger les paroles »).", type: "file_reference",
    access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  poster: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "poster", name: "Cadeau – pochette",
    description: "Image du lecteur (pack Chanson surtout).", type: "file_reference",
    validations: [{ name: "file_type_options", value: "[\"Image\"]" }], access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  paroles: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "paroles", name: "Cadeau – paroles",
    description: "Une strophe par paragraphe (ligne vide entre deux), titre de strophe sur sa première ligne.", type: "multi_line_text_field",
    access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  commande: metafieldDefinitionCreate(definition: {
    ownerType: PAGE, namespace: "tadasong", key: "commande", name: "Cadeau – n° de commande",
    type: "single_line_text_field", access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  pageCadeau: metafieldDefinitionCreate(definition: {
    ownerType: ORDER, namespace: "tadasong", key: "page_cadeau", name: "Page cadeau",
    description: "Lien https de la page cadeau privée. Rempli par Claude à la livraison.", type: "url",
    access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  pagesCadeau: metafieldDefinitionCreate(definition: {
    ownerType: ORDER, namespace: "tadasong", key: "pages_cadeau", name: "Pages cadeau (une par chanson)",
    description: "Une adresse par chanson : {\"<_commande_id>\": \"https://…\"}. Rempli par Claude à la livraison.", type: "json",
    access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  finFenetre: metafieldDefinitionCreate(definition: {
    ownerType: ORDER, namespace: "tadasong", key: "fin_fenetre", name: "Paroles – réponse attendue avant",
    description: "Fin de la fenêtre de 12 h après l’email des paroles (heure de Paris). Écrit par Claude.", type: "single_line_text_field",
    access: { storefront: NONE }, pin: true
  }) { createdDefinition { id key } userErrors { field message code } }
  suiviEnvoi: metafieldDefinitionCreate(definition: {
    ownerType: ORDER, namespace: "tadasong", key: "cadeau_envoi", name: "Cadeau – suivi d’envoi (plan B Mechanic)",
    description: "Plan B seulement : rempli par Mechanic. Reste vide avec Resend (réglage actuel). Ne pas modifier.", type: "json",
    access: { storefront: NONE }
  }) { createdDefinition { id key } userErrors { field message code } }
  correctionsEnvoi: metafieldDefinitionCreate(definition: {
    ownerType: ORDER, namespace: "tadasong", key: "cadeau_corrections", name: "Cadeau – corrections (plan B Mechanic)",
    description: "Plan B seulement : nouvelle adresse, date ou mot d’un cadeau, lu par Mechanic. Inutile avec Resend.", type: "json",
    access: { storefront: NONE }
  }) { createdDefinition { id key } userErrors { field message code } }
}
```

Remarques :
- `de_la_part` accepte **80** caractères, comme les champs « De la part de » du questionnaire (`maxlength="80"`). La note de recherche proposait 60 : une signature longue aurait été refusée.
- La regex de `email_remerciement` est la même que celle de `page_cadeau.py` (testée : accepte `bilel+tada@gmail.com`, `o'brien@exemple.fr`, les sous-domaines ; refuse espaces, `?`, `&`, `a@b`).
- Ces définitions remplacent la création à la main décrite dans `GUIDE-APPLIS.md` §1 et `MECHANIC-cadeau.md` §2.

### 2.3 Conditions côté thème (à vérifier avant la 1re vraie page)

> **Mis à jour le 03/10/2026** : le thème sur mesure est **publié** (copie « Tadasong – textes durées (03/10) », `gid://shopify/OnlineStoreTheme/210991481223`, rôle MAIN). Les points ci-dessous sur l’aperçu et Horizon ne s’appliquent plus : le lien de la page s’ouvre directement (la boutique reste sous mot de passe jusqu’au lancement).

- Le thème sur mesure (`gid://shopify/OnlineStoreTheme/210883576199`) contient `templates/page.cadeau.json` et une section `gift-reveal` qui lit `page.metafields.tadasong.*`. **Le thème publié aujourd’hui (Horizon) ne les a pas** : une page `cadeau` y serait affichée avec le modèle de page par défaut.
- Donc : **aucun vrai lien envoyé avant la publication du thème sur mesure** (la boutique est de toute façon protégée par mot de passe jusqu’au lancement). En attendant, la page se regarde en aperçu, connecté à l’admin : `https://tadasong.com/pages/<handle>?preview_theme_id=210883576199`.
- Point inconnu : Shopify accepte-t-il `templateSuffix: "cadeau"` alors que le thème publié n’a pas ce modèle ? `page_cadeau.py lier` **enregistre d’abord la page** (pour ne jamais en créer une 2e), puis relit la réponse et **s’arrête** si le suffixe n’est pas `cadeau` (ou si `seo.hidden` manque) : il affiche alors les variables de `CompleterPageCadeau` (`{"id": …, "page": {"templateSuffix": "cadeau"}}`). Dans ce cas : publier d’abord le thème sur mesure, lancer `CompleterPageCadeau` avec ces variables, puis reprendre avec `page_cadeau.py lier commandes/1001 --page-id gid://shopify/Page/… --handle cadeau-…` (commande affichée par le script).

### 2.4 Rattacher le questionnaire à son modèle (hors page cadeau) — validée

Constat du 01/10/2026 : la page « Créer sa chanson » (`creer`) n’a pas de modèle (`templateSuffix` vide) et affiche « Le questionnaire de commande arrive très bientôt. ». Avant la publication du thème sur mesure, l’aperçu se fait avec `/pages/creer?view=creer`.
```graphql
mutation RattacherQuestionnaire {
  pageUpdate(id: "gid://shopify/Page/762727760263", page: { templateSuffix: "creer" }) {
    page { id handle templateSuffix isPublished }
    userErrors { field message code }
  }
}
```
Relire `templateSuffix` dans la réponse : s’il n’est pas `creer` (thème publié sans ce modèle), refaire l’appel juste après la publication du thème sur mesure.

---

## 3. Pour chaque chanson livrée (pas à pas)

**Avant de commencer**
- `commandes/<n°>/livraison/` est prêt (SKILL §9.1) : clip MP4 (packs Clip/Premium), MP3, PDF des paroles, pochette (pack Chanson).
- `brief.json` contient : `prenom`, `titre`, `pack`, `commande` (« #1001 »), `commande_gid` (`gid://shopify/Order/…` : `preparer` refuse de commencer sans lui, pour que la page puisse toujours être liée à sa commande), `commande_id_quiz` (le `_commande_id` de la ligne : c’est la clé de `pages_cadeau`), `client.email` (= `email` de la commande), `de_la_part_de`, et `cadeau` (`signature`, `message`, `remerciement_email` = « Oui »/« Non »…) lus sur **la ligne de cette chanson** (SKILL §3).
- `paroles.txt` (format Suno) : le script en tire les paroles de la page (balises → « Couplet 1 », « Refrain »… ; prénoms sans tiret grâce à `prenom_suno` et `remplacements_pdf`).

### Étape 1 — Préparer (local)

```bash
python3 pipeline/page_cadeau.py preparer commandes/1001
```
Crée `commandes/1001/page_cadeau.json` : code et adresse secrète, textes de la page, liste des fichiers (taille, durée de la vidéo via ffprobe), variables de `PreparerEnvoi`. Le résumé affiche « bouton Remercier : oui/non (raison) » et l’email **masqué** (`j***@exemple.fr`).
Options : `--video/--audio/--pdf/--affiche <fichier>` s’il y a plusieurs candidats, `--sans-audio` (pas de MP3 sur la page d’un pack vidéo), `--domaine https://tadasong.com` une fois le domaine branché. Relancer `preparer` garde la même adresse.

Ce qui part sur la page :

| Métachamp | Type | Valeur |
|---|---|---|
| `tadasong.destinataire` | une ligne | `brief.prenom` (le héros de la chanson) |
| `tadasong.de_la_part` | une ligne | `cadeau.signature` sans « De la part de : » ; sinon `de_la_part_de` (étape 2 du questionnaire) ; vide si « Anonyme » |
| `tadasong.email_remerciement` | une ligne | `client.email`, seulement si accord « Oui » + pas anonyme + un nom qui offre + email valide |
| `tadasong.titre` | une ligne | `brief.titre` (apostrophes typographiques) |
| `tadasong.message` | multiligne | `cadeau.message` (absent s’il est vide) |
| `tadasong.paroles` | multiligne | strophes séparées par une ligne vide, titre de strophe en 1re ligne |
| `tadasong.video` / `audio` / `pdf_paroles` / `poster` | fichier | identifiants des fichiers de l’étape 4 |
| `tadasong.commande` | une ligne | « #1001 » (non affiché) |
| `seo.hidden` | entier | `1` |
| `global.title_tag` / `global.description_tag` | une ligne | « Un cadeau t’attend » / « Une chanson créée rien que pour toi. Ouvre ton cadeau ! » |

Un champ vide n’est **pas envoyé** (Shopify refuse les valeurs vides) : la page l’affiche alors vide, sans reprendre la démo.

### Étape 2 — Cibles d’envoi — mutation validée

Annoncer : « Je réserve 3 emplacements d’envoi chez Shopify pour les fichiers de #1001 (clip 29 Mo, MP3, PDF). D’accord ? » Variables : `page_cadeau.json` → `variables.PreparerEnvoi`.

```graphql
mutation PreparerEnvoi($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
    userErrors { field message }
  }
}
```
Enregistrer la réponse complète dans `commandes/1001/page_cadeau_cibles.json`. Les cibles sont dans **le même ordre** que `input`. Elles expirent (date dans la « policy ») : envoyer les fichiers dans la foulée.

### Étape 3 — Envoyer les fichiers (local → stockage Google, sans jeton Shopify)

```bash
python3 pipeline/staged_upload.py --cibles commandes/1001/page_cadeau_cibles.json --etat commandes/1001/page_cadeau.json
```
POST multipart, paramètres dans l’ordre reçu, fichier **en dernier**, lu par morceaux (29 à 60 Mo sans souci), 3 essais en cas de coupure. Il refuse **avant** d’envoyer : taille différente de celle annoncée, cible expirée, adresse non https. Le nom de fichier transmis est le nom anonyme `tadasong-<code>-…`, jamais le nom local (qui contient le prénom). Il range les variables de `EnregistrerFichiers` dans `page_cadeau.json`.
Réseau : la commande appelle `storage.googleapis.com` ; le bac à sable peut demander une autorisation.

### Étape 4 — Enregistrer dans Contenu → Fichiers — mutation validée

Variables : `page_cadeau.json` → `variables.EnregistrerFichiers` (noms anonymes, `alt`, `duplicateResolutionMode: APPEND_UUID`). Réponse complète à enregistrer dans `commandes/1001/page_cadeau_enregistres.json`, puis :
```bash
python3 pipeline/page_cadeau.py enregistres commandes/1001 --reponse commandes/1001/page_cadeau_enregistres.json
```
Il note les identifiants Shopify de chaque fichier (même si la suite échoue : rien ne reste orphelin, §4.5) et affiche les variables de l’étape 5.
Si Shopify refuse le **nom imposé** (`MISMATCHED_FILENAME_AND_ORIGINAL_SOURCE`, `INVALID_DUPLICATE_MODE_FOR_TYPE`, `INVALID_FILENAME`… : point non vérifiable sans essai réel, surtout pour la vidéo), `enregistres` réécrit `variables.EnregistrerFichiers` **sans** `filename` ni `duplicateResolutionMode` pour le fichier refusé (et sans les fichiers déjà créés) : relancer `EnregistrerFichiers` avec ces variables, puis `enregistres` avec la nouvelle réponse. Le nom vient alors de la cible d’envoi, déjà anonyme.

```graphql
mutation EnregistrerFichiers($files: [FileCreateInput!]!) {
  fileCreate(files: $files) {
    files {
      id
      fileStatus
      alt
      ... on Video { filename }
      ... on GenericFile { url mimeType }
      ... on MediaImage { image { url } }
    }
    userErrors { field message code }
  }
}
```

### Étape 5 — Attendre READY — requête validée (lecture)

Toutes les 10 secondes environ (une vidéo met souvent 1 à 3 minutes), avec les variables affichées par `enregistres` (`page_cadeau.json` → `variables.EtatFichiers`, `{"ids": [...]}`) :

```graphql
query EtatFichiers($ids: [ID!]!) {
  nodes(ids: $ids) {
    id
    ... on File { fileStatus fileErrors { code details message } }
    ... on Video {
      filename
      duration
      sources { format mimeType url width height }
      preview { image { url } }
    }
    ... on GenericFile { url mimeType originalFileSize }
    ... on MediaImage { image { url width height } }
  }
}
```
Quand tout est `READY`, enregistrer la réponse dans `commandes/1001/page_cadeau_fichiers.json`. `FAILED` : lire `fileErrors` (ex. `VIDEO_MAX_DURATION_ERROR`).

### Étape 6 — Contrôler et préparer la page (local)

```bash
python3 pipeline/page_cadeau.py completer commandes/1001 --etat-fichiers commandes/1001/page_cadeau_fichiers.json
```
Refuse si un fichier n’est pas READY, si une taille diffère, si la vidéo chez Shopify n’a **pas la même durée** que le clip local (à 1 s près), ou s’il n’y a aucune source MP4. Refuse aussi si `page_cadeau_creee.json` contient déjà une page non enregistrée (lancer `lier` d’abord) : jamais de 2e page. Affiche les variables de `CreerPageCadeau`.

### Étape 7 — Créer la page — mutation validée

Annoncer : « Je crée la page cadeau privée de #1001 (Adam) à l’adresse …/pages/cadeau-k7m2q9x4w8ra, masquée des moteurs. D’accord ? »

```graphql
mutation CreerPageCadeau($page: PageCreateInput!) {
  pageCreate(page: $page) {
    page {
      id
      handle
      title
      templateSuffix
      isPublished
      publishedAt
      seoHidden: metafield(namespace: "seo", key: "hidden") { value type }
      donnees: metafields(namespace: "tadasong", first: 20) { nodes { key type value } }
    }
    userErrors { field message code }
  }
}
```
Exemple de `$page` (produit par le script) :
```json
{"title": "Cadeau #1001", "handle": "cadeau-k7m2q9x4w8ra", "templateSuffix": "cadeau", "isPublished": true, "body": "",
 "metafields": [
  {"namespace": "seo", "key": "hidden", "type": "number_integer", "value": "1"},
  {"namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": "Un cadeau t’attend"},
  {"namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": "Une chanson créée rien que pour toi. Ouvre ton cadeau !"},
  {"namespace": "tadasong", "key": "destinataire", "type": "single_line_text_field", "value": "Adam"},
  {"namespace": "tadasong", "key": "de_la_part", "type": "single_line_text_field", "value": "Mamie Jo"},
  {"namespace": "tadasong", "key": "email_remerciement", "type": "single_line_text_field", "value": "acheteur@exemple.fr"},
  {"namespace": "tadasong", "key": "titre", "type": "single_line_text_field", "value": "Adam, capitaine de l’espace"},
  {"namespace": "tadasong", "key": "message", "type": "multi_line_text_field", "value": "Joyeux anniversaire !\nOn t’aime."},
  {"namespace": "tadasong", "key": "paroles", "type": "multi_line_text_field", "value": "Couplet 1\nTrois, deux, un…\n\nRefrain\nAdam, Adam…"},
  {"namespace": "tadasong", "key": "commande", "type": "single_line_text_field", "value": "#1001"},
  {"namespace": "tadasong", "key": "video", "type": "file_reference", "value": "gid://shopify/Video/…"},
  {"namespace": "tadasong", "key": "audio", "type": "file_reference", "value": "gid://shopify/GenericFile/…"},
  {"namespace": "tadasong", "key": "pdf_paroles", "type": "file_reference", "value": "gid://shopify/GenericFile/…"}]}
```
Enregistrer la réponse dans `commandes/1001/page_cadeau_creee.json`.

### Étape 8 — Contrôler la page créée (local + lecture)

```bash
python3 pipeline/page_cadeau.py lier commandes/1001 --page commandes/1001/page_cadeau_creee.json
```
Enregistre **d’abord** la page (`page_cadeau.json` et `brief.json` : `page_cadeau {id, handle, url}`), **puis** contrôle : `userErrors`, modèle `cadeau`, `seo.hidden`, `commande_gid` (relu dans `brief.json`). En cas de problème, il s’arrête avec la marche à suivre (variables de `CompleterPageCadeau` prêtes si la page est à corriger) et la commande de reprise `lier commandes/1001 --page-id … --handle …`. Sinon il prépare `LierPageACommande`. Puis, avec `{"id": "<id de la page>"}` — requête validée :

```graphql
query VerifierPageCadeau($id: ID!) {
  page(id: $id) {
    id
    handle
    templateSuffix
    isPublished
    seoHidden: metafield(namespace: "seo", key: "hidden") { value type }
    titreSeo: metafield(namespace: "global", key: "title_tag") { value }
    metafields(namespace: "tadasong", first: 20) {
      nodes {
        key
        type
        value
        reference {
          ... on Video { fileStatus duration sources { format mimeType url width height } }
          ... on GenericFile { fileStatus url mimeType }
          ... on MediaImage { fileStatus image { url } }
        }
      }
    }
  }
}
```
Réponse dans `commandes/1001/page_cadeau_verif.json`, puis :
```bash
python3 pipeline/page_cadeau.py verifier commandes/1001 --verif commandes/1001/page_cadeau_verif.json
```

### Étape 9 — Contrôle à l'œil (fondateur, connecté à l’admin)

Adresse de la page affichée par `verifier` (thème sur mesure publié depuis le 03/10/2026). Sur téléphone **et** ordinateur :
1. Le rideau s’ouvre, « Ta-da ! », le bon prénom.
2. **La vidéo (ou la chanson) se lit jusqu’à la fin** : durée affichée par le script.
3. « Remercier » ouvre un email **adressé à l’acheteur**, objet et texte lisibles (espaces, accents, apostrophes). Pas d’accord, cadeau anonyme ou aucun nom qui offre : pas de bouton email.
4. Le mot, la signature (ou rien si anonyme), les paroles, les boutons de téléchargement (clip, chanson, paroles PDF) qui téléchargent bien.
5. L’onglet affiche « Un cadeau t’attend », jamais le prénom.
Claude peut aussi prendre une capture (navigateur intégré) et la regarder, mais l’accès à l’aperçu demande la session admin du fondateur.

### Étape 10 — Lien sur la commande — mutation validée

**Cas normal : rien à faire ici.** Les variables affichées par `verifier` (`id` et `metafields`) servent à la mutation `LivrerCommande` (SKILL `commandes` §9.4), qui pose ces liens, exécute la commande et met `livre` et `page-cadeau` en **une seule** confirmation, après les emails.
`LierPageACommande` (ci-dessous) reste utile seule : corriger un lien sur une commande déjà livrée, ou poser les liens d’une commande à plusieurs chansons avant la livraison complète.

Annoncer : « J’ajoute le lien de la page cadeau à la commande #1001 et l’étiquette `page-cadeau`. D’accord ? » Variables : celles affichées par `verifier` (`page_cadeau.json` → `variables.LierPageACommande`, `{"id": <commande>, "metafields": [...]}`), **recalculées** à chaque `verifier` à partir de toutes les chansons de la commande.

```graphql
mutation LierPageACommande($id: ID!, $metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) {
    metafields { id key value }
    userErrors { field message code }
  }
  tagsAdd(id: $id, tags: ["page-cadeau"]) {
    node { id }
    userErrors { field message }
  }
}
```
- `pages_cadeau` = `{"<_commande_id>": "<lien>", …}`, **toujours**, même pour une seule chanson (en plan B, c’est ce que Mechanic lit en premier).
- `page_cadeau` = `https://tadasong.com/pages/cadeau-…` (domaine principal, `https://`) : lien de secours (en plan B, Mechanic ne l’utilise que si la commande ne contient qu’une chanson).
- Plusieurs chansons : `verifier` prévient tant qu’une chanson n’a pas sa page ; lancer la mutation après la page de la **dernière** (§4.1).
- **Ne jamais** mettre `cadeau_envoi` dans ces variables.

Contrôle (lecture, validée) :
```graphql
query LienCadeauCommande($id: ID!) {
  order(id: $id) {
    id
    name
    email
    tags
    metafields(namespace: "tadasong", first: 20) { nodes { key type value } }
  }
}
```

### Étape 11 — Suite de la livraison (SKILL §9)

Emails (`email_resend.py`, toujours `--dry-run` d’abord) : cadeau E4 (envoi immédiat ou programmé, + E5) s’il y a un envoi direct, puis E3 « Ta-da ! » à l’acheteur avec ce lien. Puis `CommandeAExecuter` (lecture) et `LivrerCommande`. Détail et tableau des cas : SKILL `commandes` §9.3 et §9.4.

---

## 4. Cas particuliers

### 4.1 Plusieurs chansons dans la même commande
- Un dossier par chanson (`1005/`, `1005-2/`), une page par chanson. Titre interne « Cadeau #1005 (2) ».
- `lier` et `verifier` regardent les dossiers frères (même `commande_gid`) : `page_cadeau` = 1re page créée, `pages_cadeau` = une entrée par chanson qui a sa page, clé = `_commande_id` (`commande_id_quiz` dans `brief.json`). Tant qu’une chanson n’a pas sa page, ils le disent (« Attendre sa page avant LivrerCommande »). Une fois la **dernière** page vérifiée, `verifier` donne les variables complètes : lancer `LivrerCommande` à ce moment-là (une seule pour la commande).
- Avec Resend, chaque chanson-cadeau a son dossier, donc son propre E4 vers **sa** page (`brief.json` → `page_cadeau.url`). En plan B, Mechanic (v2.1) lit pour chaque chanson-cadeau ses propriétés de ligne « Cadeau – … » et **son** lien dans `pages_cadeau` ; s’il manque, il bloque ce cadeau (« Cadeau bloqué »).

### 4.2 Pas d’envoi direct
La page est créée quand même (chaque pack a sa page). Le lien arrive à l’acheteur par l’email « Ta-da ! » (E3, `RESEND.md` §7) et reste dans son espace client (lien de suivi de l’exécution). C’est l’acheteur qui partage le lien : le cadeau n’est donc **jamais anonyme**. Le nouveau questionnaire lui demande quand même la case « me remercier par email » (propriété « Cadeau – remerciement par email » sur la ligne) : « Oui » + un nom « De la part de » → bouton email ; « Oui » sans nom → Claude demande le nom avec les paroles ; pas d’accord (ou ancien questionnaire, sans la case) → pas de bouton email.

### 4.3 Corriger une page déjà créée — mutations validées
Texte faux (prénom, mot, accord retiré…) : corriger `brief.json`, puis
```bash
python3 pipeline/page_cadeau.py preparer commandes/1001 --refaire      # même adresse ; les fichiers en ligne sont mémorisés
python3 pipeline/page_cadeau.py completer commandes/1001 --memes-fichiers   # pas de nouvel envoi de fichiers
```
Le script affiche les variables de :
```graphql
mutation CompleterPageCadeau($id: ID!, $page: PageUpdateInput!) {
  pageUpdate(id: $id, page: $page) {
    page {
      id
      handle
      templateSuffix
      isPublished
      metafields(namespace: "tadasong", first: 20) { nodes { key value } }
    }
    userErrors { field message code }
  }
}
```
`pageUpdate` remplace les champs envoyés mais **n’efface pas** ceux qu’on n’envoie plus. Quand un champ est devenu vide (ex. l’acheteur retire son accord : plus d’email sur la page), `completer` le signale et prépare `variables.RetirerChampsPage` pour :
```graphql
mutation RetirerChampsPage($champs: [MetafieldIdentifierInput!]!) {
  metafieldsDelete(metafields: $champs) {
    deletedMetafields { ownerId namespace key }
    userErrors { field message }
  }
}
```
Variables : `{"champs": [{"ownerId": "gid://shopify/Page/…", "namespace": "tadasong", "key": "email_remerciement"}]}`.

Puis `VerifierPageCadeau` + `verifier` (étape 8) et un coup d'œil (étape 9). `preparer --refaire` garde les variables liées à la page (`VerifierPageCadeau`, `LierPageACommande`) ; `verifier` recalcule de toute façon les liens de la commande.

### 4.4 Nouveau clip (retouche, prénom mal prononcé)
Marche complète d’une retouche (paroles, Suno, page, email, sans nouvelle exécution de commande) : SKILL `commandes` §9.6. Pour la page : mettre le nouveau fichier dans `livraison/`, puis `preparer --refaire` (même adresse) et les étapes 2 à 6 : tous les fichiers sont renvoyés (le MP3 et le PDF sont légers, c’est plus simple et plus sûr). `completer` affiche alors `CompleterPageCadeau` à la place de `CreerPageCadeau`. Le lien déjà envoyé reste valable.
Une fois la page vérifiée, les fichiers remplacés ne servent plus : `nettoyer commandes/1001 --anciens-seulement` donne leurs identifiants pour (accord du fondateur, suppression définitive) :
```graphql
mutation SupprimerFichiers($fileIds: [ID!]!) {
  fileDelete(fileIds: $fileIds) {
    deletedFileIds
    userErrors { field message code }
  }
}
```

### 4.5 Fichier en échec ou trop gros
- Vidéo : ≤ 1 Go, ≤ 10 min, ≤ 4K (3840×2160, ou 2160×3840 en vertical). Image : ≤ 20 Mo et ≤ 20 mégapixels. `preparer` vérifie tout cela avant tout envoi.
- `FAILED` : `completer` le dit (avec `fileErrors`) et garde la trace de tous les fichiers de cet envoi. Refaire les étapes 2 à 5 (`preparer --refaire`, ou `preparer` si la page n’existe pas encore) : les fichiers du 1er envoi passent dans `anciens_fichiers` (marqués non réutilisables : `completer --memes-fichiers` ne les reprend jamais). Une fois la page vérifiée, `nettoyer --anciens-seulement` (même sans page) donne leurs identifiants pour `SupprimerFichiers` (§4.4), après accord du fondateur.

### 4.6 Corriger l’envoi cadeau (adresse, date, mot)

Les propriétés de la ligne de la chanson **ne sont pas modifiables** dans Shopify (l’édition de commande ne touche pas aux propriétés). La correction passe donc par `brief.json`, que lisent `email_resend.py` et la page.

**Canal Resend (réglage actuel, `pipeline/emails/config.json` → `canal_cadeau` = `resend`)** — aucune mutation Shopify :
1. Préparer (heure de Paris ; `\n` pour un retour à la ligne dans le mot) :
```bash
python3 pipeline/page_cadeau.py corriger-envoi commandes/1001 --date "2026-12-31 08:00"
python3 pipeline/page_cadeau.py corriger-envoi commandes/1001 --email nouvelle@exemple.fr --message "Bonne année !\nOn t’aime."
```
   Autres options : `--des-que-pret`, `--sans-message`, `--destinataire <prénom>`. Le script vérifie l’adresse et la date, met à jour `brief.json` (trace dans `corrections_envoi`), lit le journal des emails de la chanson et **affiche les commandes à lancer** :
   - chanson pas encore livrée : rien chez Resend, la livraison utilisera les nouvelles valeurs ;
   - chanson livrée, E4 pas encore programmé (`cadeau-a-programmer`) : rien si la nouvelle date est encore à plus de 30 jours (date à partir de laquelle le programmer affichée) ; sinon `schedule` E4 et E5 tout de suite ;
   - seule la date change, à 30 jours ou moins : `email_resend.py reschedule commandes/1001 cadeau --le auto` (E5 suit ; clé « gestion » nécessaire, sinon le script donne la marche à suivre dans resend.com) ;
   - seule la date change, à **plus de 30 jours** : Resend ne reprogramme pas si loin. `cancel … cadeau --oui` (annule aussi E5), étiquette `cadeau-a-programmer`, puis lors d’un passage à partir de la date affichée : `schedule … cadeau --le auto --version N` et `schedule … cadeau-parti --le auto --version M` ;
   - adresse, mot, prénom ou « dès que prêt » : `cancel … cadeau --oui` (annule aussi E5), puis `schedule … cadeau --le auto --version N` et `schedule … cadeau-parti --le auto --version M` (ou `send … cadeau --version N`) : un email programmé ne peut changer que de date ;
   - E4 déjà parti : rien n’est renvoyé automatiquement ; s’il a rebondi, le script donne le `send … cadeau --version N` à lancer après accord.
2. Annoncer, puis lancer ces commandes (`--dry-run` d’abord pour les envois, avec `--etiquettes`). Étiquettes cadeau de la commande : règle du SKILL `commandes` §1 (`cadeau-envoye` seulement quand plus aucun cadeau de la commande n’attend).
3. Chanson déjà livrée : l’acheteur a l’ancienne date dans E3 ; la personne lui confirme le changement en répondant à son email.
4. Si le mot a changé et que la page existe : la corriger aussi (§4.3).

Testé le 01/10/2026 sur des commandes fictives (faux serveur Resend) : changement de date (reprogrammation d’E4 et E5), changement d’adresse (annulation puis version 2), « dès que prêt », nouvelle date à plus de 30 jours (annulation, puis programmation en version 2 le moment venu), chanson livrée encore « à programmer ».

**Plan B Mechanic (`canal_cadeau` = `mechanic`)** — mutation validée. Mechanic lit, par ordre de priorité : `tadasong.cadeau_corrections` (pour **toute** chanson), puis les « Détails supplémentaires » de la commande (seulement pour la chanson nommée dans « Cadeau – commande »), puis la ligne.
1. Lire la commande (`LienCadeauCommande`, étape 10, lecture) → `commandes/1001/commande_lue.json`. Si un `cadeau_envoi…` existe, le cadeau est déjà parti ou en cours : la correction ne le renverra pas (voir `MECHANIC-cadeau.md` §8 « Renvoyer un cadeau »).
2. `python3 pipeline/page_cadeau.py corriger-envoi commandes/1001 --commande-lue commandes/1001/commande_lue.json --date "2026-12-31 08:00"` (obligatoire avec ce canal) : garde les corrections déjà présentes pour les autres chansons, met à jour `brief.json` et affiche les variables.
3. Annoncer : « Je corrige l’envoi cadeau de #1001 (Léa) : nouvelle date 31/12 à 8 h. D’accord ? », puis :
```graphql
mutation CorrigerEnvoiCadeau($id: ID!, $corrections: String!) {
  metafieldsSet(metafields: [{ ownerId: $id, namespace: "tadasong", key: "cadeau_corrections", type: "json", value: $corrections }]) {
    metafields { key value updatedAt }
    userErrors { field message code }
  }
}
```
4. Mechanic applique la correction au passage suivant (10 min au plus). Si le mot a changé et que la page existe : la corriger aussi (§4.3).

### 4.7 Reprendre après une interruption
- Page créée (réponse de `CreerPageCadeau` reçue) mais `lier` en échec ou pas lancé : `lier commandes/1001 --page commandes/1001/page_cadeau_creee.json`, ou, si cette réponse est perdue, `lier commandes/1001 --page-id gid://shopify/Page/… --handle cadeau-…` (identifiant et adresse lus dans l’admin ou avec `PagesCadeauAnciennes`, §6). Ne jamais relancer `CreerPageCadeau` : `completer` refuse de toute façon tant qu’une réponse de page non enregistrée existe.
- `commande_gid` manquant ou faux : `preparer` refuse dès le départ ; s’il a été abîmé ensuite, corriger `brief.json` puis relancer `lier` avec `--page-id … --handle …`.

---

## 5. Confidentialité : à vérifier après la 1re vraie page

- [ ] `https://<domaine>/sitemap.xml` (et les sous-plans « pages ») ne contient pas `cadeau-`.
- [ ] `/search?q=<prénom>&type=page` et la recherche instantanée du thème ne montrent pas la page.
- [ ] Le code source de la page contient `noindex` (thème + `seo.hidden`).
- [ ] L’aperçu WhatsApp du lien affiche « Un cadeau t’attend », sans prénom.
- [ ] Les liens de téléchargement sont sur le domaine de la boutique (`/cdn/shop/…`), sans prénom dans le nom du fichier.

---

## 6. Conservation et suppression

`TADASONG.md` ne fixe pas encore de durée pour la page et ses fichiers (seulement : photo supprimée 30 jours après la livraison, email du destinataire 30 à 90 jours). **Décidé par le fondateur le 01/10/2026 : 6 mois après la livraison**, en prévenant l’acheteur dans l’email de livraison (« votre page reste en ligne 6 mois : pensez à télécharger vos fichiers »).

La suppression est **définitive** : elle se fait seulement sur instruction écrite du fondateur, commande par commande.
1. `python3 pipeline/page_cadeau.py nettoyer commandes/1001` affiche les identifiants (page + fichiers).
2. Soit le fondateur supprime à la main (Boutique en ligne → Pages → la page → Supprimer ; Contenu → Fichiers → les fichiers `tadasong-<code>-…` → Supprimer), soit il demande à Claude de lancer, après confirmation (les identifiants comprennent aussi les fichiers remplacés qui resteraient) :
```graphql
mutation SupprimerPageCadeau($pageId: ID!, $fileIds: [ID!]!) {
  pageDelete(id: $pageId) {
    deletedPageId
    userErrors { field message code }
  }
  fileDelete(fileIds: $fileIds) {
    deletedFileIds
    userErrors { field message code }
  }
}
```
Pour retrouver les pages anciennes (lecture, validée), avec par exemple `{"q": "created_at:<2026-05-01"}` :
```graphql
query PagesCadeauAnciennes($q: String!) {
  pages(first: 50, query: $q, sortKey: UPDATED_AT) {
    nodes {
      id
      handle
      createdAt
      templateSuffix
      commande: metafield(namespace: "tadasong", key: "commande") { value }
      fichiers: metafields(namespace: "tadasong", first: 20) { nodes { key type value } }
    }
  }
}
```
Ne garder que celles dont `templateSuffix` = `cadeau`.

---

## 7. Fichiers d’une commande (dans `commandes/<n°>/`, privés)

| Fichier | Contenu |
|---|---|
| `page_cadeau.json` | état de la page : code, adresse, textes, fichiers (en ligne, `envoyes`, `anciens_fichiers`), variables de chaque opération, journal |
| `page_cadeau_cibles.json` | réponse de `PreparerEnvoi` (cibles signées, expirent vite) |
| `page_cadeau_enregistres.json` | réponse de `EnregistrerFichiers` (lue par `enregistres`) |
| `commande_lue.json` | réponse de `LienCadeauCommande` (lue par `corriger-envoi`) |
| `page_cadeau_fichiers.json` | réponse de `EtatFichiers` (READY) |
| `page_cadeau_creee.json` | réponse de `CreerPageCadeau` |
| `page_cadeau_verif.json` | réponse de `VerifierPageCadeau` |

---

## 8. Documentation utilisée (shopify.dev, consultée le 01/10/2026)

- `seo.hidden` (sitemap, recherche, noindex) et `global.title_tag` : https://shopify.dev/docs/apps/build/marketing/optimize-storefront-seo
- Définitions, types et validations de métachamps : https://shopify.dev/docs/apps/build/custom-data/metafields/list-of-data-types et https://shopify.dev/docs/apps/build/custom-data/metafields/list-of-validation-options ; limites : https://shopify.dev/docs/apps/build/custom-data/metafields/metafield-limits
- Accès Liquid indépendant de `access.storefront` : https://shopify.dev/docs/apps/build/metaobjects/data-modeling-with-metafields-and-metaobjects
- Envoi de fichiers (`stagedUploadsCreate`, `fileCreate`, statuts) : https://shopify.dev/docs/apps/build/online-store/product-media (gérer les médias) et https://shopify.dev/docs/api/admin-graphql/latest/mutations/fileCreate
- Objets Liquid `video`, `video_source`, `generic_file`, `metafield` : https://shopify.dev/docs/api/liquid/objects
- Coût des requêtes (1 000 points au plus par requête) : https://shopify.dev/docs/apps/build/apis/graphql-admin/rate-limits
