# Espace paroles : page « Mes paroles » (thème)

> Écrit le 01/10/2026 (soir) par l’agent de la zone « page », **corrigé le même soir après la vérification adverse**
> (§9), **puis après la vérification croisée page ↔ Worker ↔ routine** (§10 : jeton lu seulement après `#`, dates
> effectives envoyées par le Worker, `creation_lancee`). **Aucun envoi fait** : c’est la session principale qui envoie
> les fichiers et crée la page, chaque mutation annoncée puis lancée après un « oui » de la personne.
> Décision de la personne (TADASONG.md §13, dernière ligne) : le client est encouragé à répondre ; il valide ou fait
> modifier ses paroles sur une page privée façon tchat, l’IA réécrit (3 retouches maximum), puis l’équipe reprend la main.
> Le Worker (dossier `paroles-ia/`) est un autre chantier : cette page suit **son** contrat (§5).

---

## 0. En bref

```
email E2 (lien https://tadasong.com/pages/mes-paroles#c=<jeton>, fabriqué par pipeline/lien_paroles.py lien
          ou paroles-ia/outils/espace_paroles.py lien : même format, même secret)
  └─ page « Mes paroles » (modèle page.paroles) : aucune parole dans le HTML
       └─ le script de la section lit le jeton (SEULEMENT après #), l’efface de l’adresse ;
          paroles.js appelle le Worker (en-tête Authorization)
            └─ GET /v1/paroles · POST /v1/valider · POST /v1/modifier · POST /v1/revenir
```

Ce que voit le client (téléphone d’abord) :
1. un court bandeau de scène : « Les paroles de la chanson d’**Adam** » (prénom en or ; « d’ » devant voyelle ou h,
   mais « de Yanis ») ; le texte « Tout vous plaît ? Validez… » n’apparaît que tant que la relecture est ouverte ;
2. une conversation : message de Tadasong + paroles (titres de strophes, refrains sur fond lilas, refrain répété en
   rappel comme dans l’email E2), questions de prononciation de l’email E2 ;
3. deux boutons : **« C’est parfait ✅ — lancer la création »** et **« Je voudrais changer quelque chose ✏️ »**,
   le compteur « Retouches restantes : 3 » et la mention discrète « Sans réponse de votre part avant le vendredi
   2 octobre à 21 h 15, nous lançons la création avec ces paroles » (heure `fin_effective` envoyée par le Worker :
   celle de l’email, repoussée de 12 h par chaque nouvelle version faite sur la page, exactement celle de la routine) ;
4. un champ de demande (500 caractères, compteur, exemples **à compléter** : « Ajouter [le nom du doudou] dans le
   2e couplet » ; le mot entre crochets est sélectionné, une demande qui le contient encore n’est pas envoyée) ;
5. « Tadasong réécrit vos paroles… » (moins de 30 s, annoncé aux lecteurs d’écran), puis la nouvelle version
   **avec les changements surlignés**, « Ce qui a changé : … », « Revenir à la version précédente », les anciennes
   versions repliées (« Voir la version 1 », « Reprendre cette version ») ; un retour dit « la version 1 est de retour
   (elle devient la version 4) » ;
6. après validation : « Merci ! La création est lancée. Livraison prévue au plus tard le dimanche 4 octobre à 11 h »
   (`livraison_effective` envoyée par le Worker : date de l’email, ou heure limite + 48 h si une version faite sur la
   page l’a repoussée) ;
7. limite atteinte, demande hors sujet, refus ou panne de l’IA : le message du Worker (« Notre équipe reprend votre
   demande… ») + l’adresse bonjour@tadasong.com ; **le client peut encore valider** la version affichée ;
8. création lancée par l’équipe (sans réponse sous 12 h, « OK » par email, express) : **une seule** bulle « la création
   a commencé avec la version N » + « Une remarque ? Répondez à l’email des paroles » ; jamais un faux « Vous : C’est parfait » ;
9. demande écrite au moment où la création démarre : la demande reste affichée (« Non envoyée ») avec « Recopiez-la
   dans une réponse à l’email des paroles » ;
10. erreurs : lien invalide ou expiré, commande annulée, paroles introuvables, hors ligne (« Connexion impossible »),
    service indisponible (avec « Réessayer ») ; lien de secours « Répondre par email » partout. Un ancien lien
    `?c=…` affiche « Ce lien ne fonctionne pas… Ouvrez le lien de l’email des paroles » **sans aucun appel au Worker**.

---

## 1. Fichiers

Tous **nouveaux** (rien d’existant n’est modifié). Thème : `tadasong-theme-rideau` (`gid://shopify/OnlineStoreTheme/210883576199`, non publié).

| Fichier (dans `theme/`) | Rôle | md5 local à envoyer (final, après le §10) |
|---|---|---|
| `assets/paroles.css` | styles de la page (jetons de `style.css`, boutons `.btn-prune` / `.btn-ghost`, `.card`, `.badge`, `.textarea` de `templates.css`) | `c3b968637c7b96b700cbfd82a375b0be` |
| `assets/paroles.js` | conversation, appels au Worker, surlignage, démo de l’éditeur | `17e3274ab33108a7e93096b3e4810a57` |
| `sections/lyrics-review.liquid` | section « Espace paroles » (40 réglages, libellés ≤ 42 caractères) | `6090928aecb9870f3e40cc7c87bb1853` |
| `templates/page.paroles.json` | modèle `page.paroles` (adresse du Worker vide pour l’instant) | `a122efd39a02fae899400a87d320e0ce` |

Utilisés sans changement (déjà sur le thème) : `assets/style.css`, `assets/templates.css` (chargé hors accueil par
`layout/theme.liquid`), `snippets/icons-sprite.liquid` (`#sym`, `#beam-path`, `#i-info`, `#i-mail`), `assets/main.js`.

---

## 2. Envoi sur le thème non publié

**Ordre** : 1. `assets/paroles.css`, 2. `assets/paroles.js`, 3. `sections/lyrics-review.liquid`, 4. `templates/page.paroles.json`
(le modèle **après** la section : il utilise son schéma). Le plus simple : un seul `themeFilesUpsert` avec les 4 fichiers dans cet ordre.

Opérations écrites en entier et **validées** avec `validate_graphql_codeblocks` (01/10/2026, relancé après les
corrections : 5 sur 5 valides ; aucune exécutée) :

```graphql
mutation EnvoyerEspaceParoles($files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: "gid://shopify/OnlineStoreTheme/210883576199", files: $files) {
    upsertedThemeFiles { filename }
    job { id done }
    userErrors { field message code filename }
  }
}
```
Variables : `{"files": [{"filename": "assets/paroles.css", "body": {"type": "TEXT", "value": "<contenu>"}}, … ]}` (mêmes 4 fichiers, même ordre).

Contrôle après envoi (lecture) : chaque `checksumMd5` doit être égal à la colonne « md5 local ».
```graphql
query FichiersParoles {
  theme(id: "gid://shopify/OnlineStoreTheme/210883576199") {
    id
    name
    role
    files(filenames: ["assets/paroles.css", "assets/paroles.js", "sections/lyrics-review.liquid", "templates/page.paroles.json"], first: 10) {
      nodes { filename checksumMd5 size updatedAt }
      userErrors { code filename }
    }
  }
}
```

**Attention** : si quelqu’un règle la page dans l’éditeur de thème après l’envoi (ex. adresse du Worker), relire le md5
de `templates/page.paroles.json` avant de le renvoyer : sinon le réglage serait écrasé.

---

## 3. Créer la page « Mes paroles » (une seule fois)

Une seule page pour toutes les commandes : le jeton du lien dit quelle chanson afficher. Coût : 0 $.

1. **Lecture** : vérifier qu’elle n’existe pas déjà (et relire le domaine principal).
```graphql
query PageMesParoles {
  pages(first: 5, query: "handle:mes-paroles") {
    nodes {
      id
      handle
      title
      templateSuffix
      isPublished
      seoHidden: metafield(namespace: "seo", key: "hidden") { value type }
    }
  }
  shop { primaryDomain { url } }
}
```
2. **Création** (après « oui ») : modèle `paroles`, cachée des moteurs (`seo.hidden` = 1 : Shopify ajoute
   `noindex, nofollow` et la retire du plan du site et de la recherche de la boutique — documentation Shopify
   « Optimize storefront SEO », vérifiée le 01/10/2026), titre d’onglet neutre « Vos paroles ».
```graphql
mutation CreerPageMesParoles {
  pageCreate(page: {
    title: "Mes paroles"
    handle: "mes-paroles"
    templateSuffix: "paroles"
    isPublished: true
    body: ""
    metafields: [
      { namespace: "seo", key: "hidden", type: "number_integer", value: "1" }
      { namespace: "global", key: "title_tag", type: "single_line_text_field", value: "Vos paroles" }
      { namespace: "global", key: "description_tag", type: "single_line_text_field", value: "Relisez et validez les paroles de votre chanson Tadasong." }
    ]
  }) {
    page {
      id
      handle
      title
      templateSuffix
      isPublished
      seoHidden: metafield(namespace: "seo", key: "hidden") { value type }
    }
    userErrors { field message code }
  }
}
```
3. Relire `templateSuffix` et `seoHidden` dans la réponse. Si `templateSuffix` n’est pas `paroles` (le thème publié,
   Horizon, n’a pas ce modèle), refaire juste après la publication du thème sur mesure :
```graphql
mutation RattacherModeleParoles($id: ID!) {
  pageUpdate(id: $id, page: { templateSuffix: "paroles" }) {
    page { id handle templateSuffix isPublished }
    userErrors { field message code }
  }
}
```
Portées : `read_content`/`write_content` et `read_online_store_pages`/`write_online_store_pages` (connecteur Shopify).
Le handle `mes-paroles` est celui des liens fabriqués par `pipeline/lien_paroles.py` et `paroles-ia/outils/espace_paroles.py` : ne pas le changer.

---

## 4. Brancher le Worker (après son déploiement)

1. Le Worker déployé a une adresse `https://tadasong-paroles.<sous-domaine>.workers.dev` (README du Worker).
2. Éditeur de thème → Pages → modèle « paroles » → section **Espace paroles** → **Adresse du Worker** → coller
   l’adresse (avec `https://`, sans `/` final), Enregistrer. Ou : mettre `worker_url` dans `templates/page.paroles.json`
   et renvoyer ce seul fichier. Vide ou sans `https://` : la page affiche « Service momentanément indisponible ».
   (`http://localhost:8787` est accepté seulement pour les essais avec `npx wrangler dev`.)
3. Côté Worker, `ORIGINES` (wrangler.toml) doit contenir l’origine exacte de la page : `https://tadasong.com`,
   `https://www.tadasong.com`, `https://eak722-v2.myshopify.com` (aperçu du thème ouvert depuis l’admin). C’est déjà le cas.
   Un lien d’aperçu **partagé** (`https://<…>.shopifypreview.com`) n’y est pas : ajouter `https://*.shopifypreview.com`
   le temps des essais seulement (le Worker accepte ce joker), puis le retirer.
4. **Si la page affiche « Service momentanément indisponible » pendant les essais** : ouvrir la console du navigateur.
   Une erreur « blocked by CORS policy » = l’adresse de la page manque dans `ORIGINES` (le navigateur cache alors la
   réponse 403 à la page, qui ne peut pas faire mieux que ce message).
5. Essai de bout en bout (sans client) : `lien_paroles.py publier` sur une commande test, puis le lien, ouvrir le lien
   sur téléphone **et** ordinateur. Dans l’éditeur de thème, la section montre une **démo fictive** (Adam) sans aucun
   appel au Worker, pour régler les textes (elle redémarre seule après chaque changement de réglage).

---

## 5. Contrat d’API (page ↔ Worker)

Référence : `paroles-ia/src/index.js` (routes, codes d’erreur) et `paroles-ia/src/etat.js` (`vueClient`, `finEffective`,
`livraisonEffective`), état **après la vérification croisée du 01/10 (soir)**, et `paroles-ia/README.md` §5. Toute
évolution du Worker doit garder ces noms, ou mettre à jour `paroles.js` (fonctions `norm`, `etatDe`, `horsService`, `render`).

**Lien et jeton**
- Lien de l’email : `https://tadasong.com/pages/mes-paroles#c=<jeton>` (format v1 : `base64url(JSON {v,o,c,e}).base64url(HMAC-SHA256)`,
  secret `PAROLES_HMAC_SECRET`, même format dans `pipeline/lien_paroles.py`, `paroles-ia/outils/espace_paroles.py` et `paroles-ia/src/jeton.js`).
  Les deux outils ne fabriquent que cette forme (`lien_paroles.py` refuse un autre modèle de lien).
- Le petit script en tête de la section lit le jeton **seulement dans le fragment** (`#c=…`, jamais envoyé à Shopify),
  le garde pour l’onglet (`sessionStorage`, rechargement possible) et l’**efface de l’adresse** (`history.replaceState`)
  avant le chargement de `paroles.js`, qui le retire ensuite de `window`.
- **Ancien lien `?c=<jeton>`** : jamais lu. Le script retire `c=` de l’adresse (les autres paramètres, ex.
  `preview_theme_id`, restent), vide le jeton gardé pour l’onglet, et la page affiche la carte « Ce lien ne fonctionne
  pas » (« Ouvrez le lien de l’email des paroles… ») **sans aucun appel au Worker**. Si `#c=` et `?c=` sont tous les
  deux là, seul le fragment compte.
- 2e lien ouvert dans le même onglet (seul `#c=` change) : la page se recharge et affiche la bonne chanson.
- Chaque appel : `Authorization: Bearer <jeton>`, `Accept: application/json` (+ `Content-Type: application/json` pour les POST),
  `credentials: omit`, `cache: no-store`, `referrerPolicy: no-referrer`. Le jeton n’est **jamais** dans une adresse.

**Routes**

| Méthode | Adresse | Corps envoyé | Réponse 200 |
|---|---|---|---|
| GET | `/v1/paroles` | — | `{ ok, code: "ok", etat }` |
| POST | `/v1/valider` | `{ version }` (version affichée) | `{ ok, code: "validees", message, etat }` (aussi en `a_revoir` : message `validees_apres_demande`) |
| POST | `/v1/modifier` | `{ version, demande }` (demande ≤ 500 caractères) | `{ ok, code, message, etat }` ; `code` = `nouvelle_version`, `question`, `aucun_changement`, `limite_atteinte`, `hors_sujet`, `reprise_humaine`, `reprise_a_la_main`, `ia_indisponible` (statut `a_revoir`, ou `en_attente` si panne passagère non comptée), `creation_lancee` |
| POST | `/v1/revenir` | `{ version, vers }` (version affichée, version voulue) | `{ ok, code: "version_restauree", message, etat }` (le Worker crée une nouvelle version, copie de `vers` ; 5 retours au plus : `retours_max`) |

**`etat` (vue client)** — champs lus par la page :
- `prenom` (titre et premier message), `statut` : `en_attente` | `modif_en_cours` | `validees` (validées **par le client**) |
  `a_revoir` | `fermee` (production lancée, ou création lancée par l’équipe : tacite, email, express) ;
- `message` (texte du Worker : sert pour `fermee`, dont la variante express, et `a_revoir`) ;
- `version_courante`, `versions[]` : `{ n, par: tadasong | ia | humain | client, le, titre, resume, sections[] }` ;
  `sections[]` : `{ titre, refrain, vers[] }`, `vers[]` : `{ t, italique, nouveau?, segments?: [{ t, nouveau }] }` ou `null` (saut de strophe).
  Le Worker fait déjà la mise au propre (libellés français, prénoms sans tiret, typographie) et le **surlignage** ;
- `fil[]` : `{ de: tadasong | ia | client, type: version | demande | message | retour | validation, version?, texte }`
  (ordre chronologique). Un `message` de Tadasong **avec** `version` = lancement de la création par l’équipe (la page y
  ajoute « Une remarque ? Répondez à l’email » au lieu d’une 2e bulle). Un `retour` dit « Retour à la version N. » :
  la page en tire le numéro d’origine ;
- `retouches_max`, `retouches_restantes`, `actions: { valider, modifier, modifier_par_ia, revenir }`, `attente_secondes` ;
- `questions[]`, `express` : écrits par la routine (`lien_paroles.py publier`) ;
- **`fin_effective`, `livraison_effective`** (ISO ou `null`) : heure limite et date de livraison **à afficher**,
  calculées par le Worker ;
- `fin_fenetre`, `livraison_max` (ISO) : dates de l’email telles quelles, utilisées **seulement en secours** (ci-dessous).
- Ignorés : `commande`, `chanson`, `vers_changes`, `valide_le`, `valide_version`.

**Heure limite et date de livraison affichées** : celles du Worker, telles quelles.
- `fin_effective` = la plus tardive entre `fin_fenetre` (email) et, pour chaque version `par` = `ia` ou `client`,
  `le` + 12 h arrondi au quart d’heure supérieur (calcul en secondes UTC) : **même règle que `fin_effective()` de
  `pipeline/lien_paroles.py`**, donc exactement l’heure à laquelle la routine lancera une création tacite (un test
  Python compare les deux) ; `null` en express ou sans date ;
- `livraison_effective` = `livraison_max`, ou, si une version faite sur la page a repoussé l’heure limite, heure
  limite + 48 h (jamais plus tôt que `livraison_max` ; « le délai repart de la nouvelle version », comme l’email E2b) ;
  `null` si l’email ne donnait pas de date (« dans le délai promis »).
- **Secours** : si le champ **manque** (ancien Worker), la page refait ce calcul à partir de `fin_fenetre`,
  `livraison_max` et des versions. Un champ présent mais `null` n’est jamais recalculé.

**Erreurs** `{ ok: false, code, message, etat? }` et ce que fait la page :

| HTTP | `code` | Page |
|---|---|---|
| 401 | `lien_absent`, `lien_invalide` | carte « Ce lien ne fonctionne pas » |
| 410 | `lien_expire` | carte « Ce lien a expiré » |
| 410 | `commande_annulee` | carte « Cette commande est annulée » |
| 404 | `commande_introuvable`, `paroles_introuvables` | carte « Ce lien ne fonctionne pas » + texte du Worker |
| 409 + `etat` | `version_perimee`, `verrou_perdu`, `occupe`, `retours_max` | affiche l’état reçu ; message du Worker sous les boutons (ou dans le formulaire, demande gardée) |
| 409 + `etat` | `deja_valide`, `creation_lancee`, `a_revoir` **pendant une demande** | affiche l’état ; la demande reste à l’écran (« Non envoyée ») + « Recopiez-la dans une réponse à l’email des paroles » |
| 409 + `etat` | `creation_lancee` (valider, modifier, revenir) | création commencée ou lancée par l’équipe (étiquette `en-production` / `livre`, `production_le`, ou validation `tacite` / `email` / `express`) : l’état reçu (`fermee`) montre « la création a commencé » ; plus de boutons |
| 409 + `etat` | `deja_valide` | **seulement** quand le client a lui-même cliqué « C’est parfait » et que la création n’a pas commencé (un 2e clic sur la même version répond 200 `validees`) |
| 409 + `etat` | `modif_en_cours` | affiche « Tadasong réécrit… » et relit l’état toutes les 3 s |
| 400 | `demande_vide`, `demande_trop_longue`, `requete_invalide`, `version_inconnue` | message du Worker, demande gardée |
| 429 | `trop_rapide`, `trop_de_requetes` | message du Worker, demande gardée |
| 403 | `origine_refusee` | le navigateur **ne montre pas** cette réponse à la page (pas d’en-tête CORS) : elle la voit comme une coupure → « Service momentanément indisponible » (voir §4, point 4) |
| 5xx / coupure / délai | `service_indisponible`, `erreur_interne` | hors ligne (`navigator.onLine` faux) : « Connexion impossible » ; sinon « Service momentanément indisponible ». Lecture : carte + « Réessayer ». Validation ou retour : la page **relit l’état** (le Worker a pu finir) avant d’afficher une erreur sous les boutons. Demande de modification : relit l’état ; si la demande n’est jamais arrivée, formulaire + « votre demande n’est pas partie » ; après 3 relectures en échec, formulaire + « Notre service ne répond pas… » (texte gardé) |

**Délais** : lecture 15 s, validation 20 s, modification 40 s (le Worker coupe l’IA à 25 s) ; ensuite la page relit
l’état toutes les 3 s pendant au moins 1 minute, puis affiche « C’est plus long que prévu… ». Si le service ne répond
plus du tout pendant une réécriture, la conversation reste à l’écran avec « rechargez cette page dans quelques minutes ».

---

## 6. Ce qui a été vérifié dans la page (et pourquoi)

- **Aucune parole dans le HTML de Shopify** : la section ne contient que des textes fixes ; tout vient du Worker.
  Les textes reçus sont insérés avec `textContent` (jamais `innerHTML`) : une demande ou une réponse de l’IA ne peut
  pas injecter de code.
- **Confidentialité** : jeton effacé de l’adresse, retiré de `window` après lecture, jamais dans une adresse ni un
  Referer ; aucune donnée de commande (email, adresse, n° de commande) affichée ; la page ne lit que la vue client du Worker.
- **Accessibilité** : vrais boutons et lien email, libellé du champ, aide et compteur reliés au champ (`aria-invalid`
  en cas d’erreur), focus déplacé sur le nouveau message après chaque réponse (et après « Réessayer »), annonces
  courtes dans une zone `role="status"`, vers modifiés précédés de « Modifié : », émojis masqués aux lecteurs d’écran,
  Échap ferme le formulaire, Ctrl/Cmd + Entrée l’envoie.
- **Mouvement réduit** : les points « Tadasong écrit » ne bougent plus, défilement sans animation.
- **Lisibilité** (règles du 01/10) : Bodoni seulement ≥ 24 px en 600 (titre, titre de la chanson, titre d’erreur),
  rien sous 13 px, Figtree 500 ou plus sous 16 px, contraste ≥ 4,5 mesuré (nouvelle étiquette « Non envoyée » : 6,0).
- **Typographie** : espaces insécables avant ? ! : ; » et après «, apostrophes courbes (y compris dans les textes du Worker).
- **Éditeur de thème** : la section redémarre après `shopify:section:load` (comme `quiz.js`) et s’arrête proprement
  sur `shopify:section:unload`.
- **Thème** : 40 réglages (seuil d’alerte de theme check), aucun fichier existant modifié.

---

## 7. Tests faits (hors ligne, données fictives)

Outils : dossier de travail de la session, `scratchpad/paroles-fix/` (`build.sh`, `tout.sh`, `worker.mjs` = **vrai code**
de `paroles-ia/src/` branché sur le faux Shopify et la fausse IA de `paroles-ia/tests/`, `brut.mjs` = faux Worker pour
les erreurs HTTP, `t_defauts.py`, `tests_auteur.py`, `t_etats.py`, `t_brut.py`, `t_fonc.py`, `t_editeur.py`, captures
dans `shots/`). Aucun appel réel, aucun email, aucune mutation.

- **Un contrôle par défaut de la vérification** (`t_defauts.py`) : **75 réussis sur 75** (voir §9).
- **États × 3 largeurs (320, 375, 1440 px)** : 44 états du jeu de l’auteur (132 captures) + 29 états du jeu du
  vérificateur (87 captures) : aucun débordement horizontal, jeton absent de l’adresse, **0 erreur JavaScript**.
- **Audit de lisibilité** (pixels réels sous chaque texte, `<details>` fermés exclus) : **0 signalement** sur les 219 captures.
- **25 contrôles du jeu de l’auteur** : 25 réussis (jeton, clavier, focus, annonces, mouvement réduit, démo sans réseau).
- **Erreurs HTTP rejouées** (`t_brut.py`, 29 cas : 4xx, 5xx, HTML d’erreur, JSON cassé, lenteurs, CORS absent) : comportements conformes au tableau du §5.
- **Parcours du vérificateur** (`t_fonc.py`, 25 scénarios) : double clic (1 seul envoi), retour arrière, 2 chansons
  (2 onglets et même onglet), confidentialité, liens falsifiés ou expirés, création tacite / par email, champs de la
  routine, prénoms (Élodie, Yanis, Hugo, Yves, Théo), paroles très longues, injection de code, demande interrompue,
  deux onglets concurrents, panne passagère de l’IA, limite puis équipe, IA lente (45 s : version 2 affichée à 47,6 s),
  clavier, ARIA, mouvement réduit, express.
- **Vérification croisée (§10)**, `t_corrections.py` : **31 contrôles sur 31** (lien `?c=` sans appel au Worker, dates
  du Worker affichées telles quelles, secours seulement si le champ manque, `creation_lancee` du vrai Worker). Toute la
  série ci-dessus relancée après ces corrections (`tout.sh`) : 75/75, 132 captures (0 signalement, 0 erreur), 25/25,
  87 états (0 signalement), 29 cas HTTP (0 erreur JavaScript), démo de l’éditeur OK.
- **theme check** (Shopify CLI 4.8.3, thème du projet, relancé après le §10, `--fail-level error`) : **0 erreur** ; aucun avertissement sur les 4 fichiers (les 12
  avertissements `RemoteAsset` concernent d’autres fichiers).
- **GraphQL** : `EnvoyerEspaceParoles`, `FichiersParoles`, `PageMesParoles`, `CreerPageMesParoles`, `RattacherModeleParoles`
  validées avec `validate_graphql_codeblocks` (schéma Admin), aucune exécutée.

---

## 8. Points ouverts

1. ~~Worker à aligner (heure limite de l’email au lieu de l’heure repoussée ; `deja_valide` après une création lancée
   par l’équipe)~~ **corrigé le 01/10 (soir)** : `fin_effective` / `livraison_effective` envoyés par le Worker et
   affichés par la page ; `creation_lancee` (§10).
2. **Textes du Worker affichés tels quels** : messages de reprise à la main, de limite, de lancement (tacite, email,
   express), question de l’IA, « Retour à la version 1. ». À relire par la personne (ils parlent par ex. du
   « prochain passage de notre équipe »).
3. **noindex** : assuré par `seo.hidden` (Shopify). En plus, facultatif, dans `layout/theme.liquid` (hors de cette zone, non modifié) :
   `{%- if template.suffix == 'cadeau' or template.suffix == 'paroles' %}` pour la balise `robots`.
4. **Pixels et statistiques** : le jeton est effacé de l’adresse dès le début du contenu de la page. Un pixel chargé plus tôt
   (dans `content_for_header`) pourrait encore lire l’adresse complète : non vérifiable hors ligne. Facultatif, plus sûr : déplacer
   le petit script de lecture du jeton dans `<head>`, avant `{{ content_for_header }}`, pour le seul modèle `paroles` (layout, autre zone).
5. **À vérifier après l’envoi, sur l’aperçu du thème** (téléphone et ordinateur) : qu’aucune règle de sécurité de la boutique ne
   bloque l’appel au Worker, et que l’origine de l’aperçu figure dans `ORIGINES` du Worker (§4).
6. **Thème publié** : pour les vrais clients, la page ne fonctionne qu’une fois le thème sur mesure publié (le thème en ligne est Horizon).
7. **Email E2** : le lien `…/pages/mes-paroles#c=…` et le texte « Validez vos paroles (ou répondez OK)… » relèvent de
   `pipeline/email_resend.py` et `pipeline/lien_paroles.py` (hors de cette zone).
8. **Démo de l’éditeur** : paroles fictives d’Adam écrites dans `paroles.js` (jamais de données de client) ; elles ne s’affichent
   que dans l’éditeur de thème. Les exemples à compléter y bloquent l’envoi tant que le mot entre crochets n’est pas remplacé (normal).
9. **Validation très lente** (Worker > 20 s, puis relecture trop tôt) : la page peut afficher « Réessayez dans quelques
   minutes » alors que la validation finit juste après ; un 2e clic est sans risque (le Worker répond « validées »).
10. **Captures pleine page** : l’en-tête fixe apparaît au milieu des captures longues (artefact de la capture, pas un défaut de la page).
11. ~~`boutique/ESPACE-PAROLES.md` décrivait d’anciennes routes (`/v1/paroles/valider`…) et un objet `chanson`~~
    **corrigé** : §6 et §8 suivent le code (`/v1/valider`…, objet `etat`, `fin_effective`, `creation_lancee`).
12. **Liens déjà partis en `?c=`** : aucun (rien n’est en ligne, la routine n’a jamais fabriqué cette forme). Si un client
    en signale un : `python3 pipeline/lien_paroles.py verifier-lien "<lien>"` le dit (code 1), lui renvoyer le lien
    `#c=` de `brief.json` → `espace_paroles.lien`.

---

## 9. Corrections après la vérification adverse (01/10/2026, soir)

| # | Défaut signalé | Correction (paroles.js sauf mention) |
|---|---|---|
| 1 | « à revoir » : bouton « C’est parfait » caché alors que le Worker accepte la validation | panneau ouvert en `a_revoir` si `actions.valider` ; « Je voudrais changer » et le compteur cachés ; mention « Validez-les telles quelles » |
| 2 | heure limite des 12 h fausse après une nouvelle version | heure limite et livraison recalculées comme `fin_effective()` de `lien_paroles.py` (§5) |
| 3 | demande perdue si la création démarre pendant que le client écrit | demande gardée à l’écran (« Non envoyée ») + message « Recopiez-la dans une réponse à l’email des paroles » (aussi pour `a_revoir`) |
| 4 | 2e lien dans le même onglet : 1re chanson affichée, 2e jeton visible | rechargement sur `hashchange` ; le script de la section relit et efface le jeton |
| 5 | éditeur de thème : « Chargement… » sans fin après un réglage | module qui redémarre sur `shopify:section:load` et s’arrête sur `shopify:section:unload` |
| 6 | « la chanson d’Yanis » | « y » suivi d’une voyelle ne s’élide pas : « de Yanis », mais « d’Yves » |
| 7 | « Tout vous plaît ? Validez… » affiché sur une commande annulée, un lien expiré… | texte masqué hors relecture (`data-pl-lead`, section) |
| 8 | deux bulles « la création a commencé » | une seule bulle : le message du Worker + la suite (« Une remarque ? Répondez à l’email ») |
| 9 | faux « Vérifiez votre connexion » sur 403, 5xx HTML ou délai | `navigator.onLine` choisit entre « Connexion impossible » et « Service momentanément indisponible » ; §4 et §5 corrigés |
| 10 | validation lente mais réussie → erreur | relecture de l’état avant toute erreur (validation et retour) |
| 11 | panne prolongée pendant une demande : 71 s puis carte plein écran | arrêt après 3 relectures en échec (≈ 8 s), conversation et demande gardées, message dans le formulaire ; pendant une réécriture affichée, message dans la bulle |
| 12 | « Retour à la version 1 » puis « (version 4) » | « C’est noté : la version 1 est de retour (elle devient la version 4) » (texte et annonce) |
| 13 | « Réessayer » réussi : focus perdu, rien d’annoncé | focus sur le 1er message + « Vos paroles sont affichées. » |
| 14 | exemples envoyés sans être adaptés | exemples à compléter `[…]` (section) : mot sélectionné à l’insertion, envoi refusé tant qu’il reste |
| 15 | jeton lisible dans `window.__tadaParolesJeton` | supprimé de `window` dès la lecture |
| doc | §5 désynchronisé | §5 réécrit sur le Worker de 22 h 25 (`retours_max`, `ia_indisponible` en attente, validation en `a_revoir`, `validees_apres_demande`, `fermee` après création tacite, champs de la routine) |

Aucun faux positif : les 15 défauts ont été reproduits puis corrigés. Le faux « Vous : C’est parfait » après une création
tacite, déjà corrigé côté Worker, est aussi évité côté page (le remerciement de secours ne fait plus parler le client).

---

## 10. Corrections après la vérification croisée page ↔ Worker ↔ routine (01/10/2026, soir)

| # | Divergence | Correction |
|---|---|---|
| 1 | la page lisait aussi le jeton dans `?c=…` (forme qui passe par les serveurs de Shopify) | section : jeton lu **seulement** dans `#c=…` ; un lien `?c=…` est effacé de l’adresse (autres paramètres gardés), le jeton gardé pour l’onglet est vidé, carte « Ce lien ne fonctionne pas… Ouvrez le lien de l’email des paroles », **aucun appel au Worker**. `lien_paroles.py` et `espace_paroles.py lien` ne fabriquent que `#c=` (testé) ; `email_resend.py` refuse un lien sans `#c=` ; `verifier-lien` signale un lien `?c=` (code 1) |
| 2 | le Worker envoyait l’heure limite de l’email, pas l’heure repoussée par une version faite sur la page | Worker (`etat.js`) : `fin_effective` (règle de `fin_effective()` de `lien_paroles.py`, comparée par un test Python) et `livraison_effective` ; `paroles.js` les affiche, et ne refait le calcul qu’en secours si le champ manque |
| 3 | `deja_valide` quand l’équipe avait lancé la création (tacite, email, express) | Worker (`index.js`) : `creation_lancee` pour valider, modifier et revenir dès que la création est commencée ou lancée par l’équipe (étiquette, `production_le`, validation ≠ client) ; `deja_valide` seulement après un clic du client, création pas commencée |
| 4 | documentation en retard | `boutique/ESPACE-PAROLES.md` (§1, §6, §8, §9), `paroles-ia/README.md` (§1, §4 réécrit sur `lien_paroles.py`, §5, §9), ce document (§0, §1, §5, §7, §8) |

Tests relancés après ces corrections : `npm test` (paroles-ia) **138/138** ; `python3 -m unittest discover -s
pipeline/emails/tests` **100 OK** ; simulation de bout en bout contre le vrai Worker **283/283** ; `tout.sh` (ci-dessus,
§7) ; theme check **0 erreur**. Aucun envoi, aucune mutation Shopify, aucun appel réel à l’IA ni à Resend.

> **Envoyé le 02/10/2026 (nuit)** sur le thème non publié avec `layout/theme.liquid` (jeton lu avant `content_for_header`) : 28 fichiers, md5 distants = locaux. md5 finaux : paroles.js `98a13a6f1adb196494b2306cae02bc0a`, lyrics-review.liquid `58ebf36f0b6df5f1b33106dfdc2c498c`, theme.liquid `593f8ac651583e7e97ecabdcb6ed0d50`. Les md5 plus haut dans ce fichier sont périmés.
