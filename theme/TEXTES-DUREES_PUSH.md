# Textes de durée et de délai (03/10/2026) : fichiers à envoyer

> Zone « textes », d’après les décisions de la personne du 02/10/2026 (TADASONG §13, « fin d’après-midi ») :
> **Chanson** = chanson complète d’environ 2 à 3 minutes · **Clip illustré** = toute la chanson en clip illustré animé ·
> **Premium** = toute la chanson en dessin animé 3D (l’enfant en avatar) · **délais** : livraison en 48 h, Express 24 h,
> **toujours comptés à partir du paiement** · FAQ : « Rien reçu sous 24 h ? Regardez vos indésirables ».
>
> **Version 2 (03/10, après contre-vérification)** : les défauts relevés sont corrigés (§8). Les md5 du §2 sont ceux de cette version.
>
> **Rien n’a été envoyé.** Aucune mutation Shopify, aucun email, aucune génération, aucun commit.
> Le thème `gid://shopify/OnlineStoreTheme/210883576199` a seulement été **lu** (md5), et les fiches produits aussi.

## 1. Attention : ce thème est maintenant PUBLIÉ

- Le 03/10, le thème `tadasong-theme-rideau` (ID ci-dessus) a le rôle **MAIN** (publié). La boutique est encore sous mot de passe.
- L’API de Shopify **n’écrit pas** sur le thème publié (TADASONG §12). Il faut donc choisir une des 3 façons ci-dessous.
  C’est la session principale qui envoie, **avec l’accord de la personne**.
- **Ne jamais envoyer `config/settings_data.json`** : en ligne, son md5 est `17e7edecb5c96235903d09848d0196de`
  (enregistré par l’éditeur le 01/10 à 22 h 44), différent du fichier local (`2c18cffe1a37b85f209e46d34f3aeb80`).
  L’envoyer effacerait les réglages faits dans l’éditeur. Toujours envoyer **fichier par fichier**.

| Façon | Comment | Pour | Contre |
|---|---|---|---|
| **A. Copie puis publication** (conseillée) | Admin → Boutique en ligne → Thèmes → « … » du thème publié → **Dupliquer**. Claude envoie les 9 fichiers sur la **copie** (non publiée) avec `themeFilesUpsert`, la personne regarde l’aperçu, puis clique **Publier** sur la copie. | Aperçu avant mise en ligne ; retour en arrière en 1 clic (republier l’ancien). | L’ID du thème change : mettre à jour les fichiers qui citent `210883576199` (CLAUDE.md, TADASONG §12, `*_PUSH.md`, `boutique/*.md`). Ne rien modifier dans l’éditeur du thème publié entre la copie et la publication (ce serait perdu). |
| **B. Shopify CLI sur le Mac** | Voir les 2 commandes ci-dessous (la personne se connecte dans le navigateur quand c’est demandé). | Même thème, même ID. | Pas d’aperçu avant : c’est en ligne tout de suite (sans risque tant que la boutique est sous mot de passe). |
| C. Éditeur de code | Admin → Thèmes → « … » → Modifier le code → coller chaque fichier. | Aucun outil. | 9 fichiers, dont `index.json` (25 Ko) : risque d’erreur de copier-coller. À éviter. |

**Façon B, en 2 envois** (dans le Terminal, depuis `~/Documents/Tadasong` ; `--path theme` est obligatoire, car les dossiers
`sections/`, `templates/`… sont dans `theme/` ; un `--only` par fichier, pour ne rien envoyer d’autre) :

```bash
# Envoi 1 : les 8 fichiers sans index.json
npx @shopify/cli theme push --store eak722-v2.myshopify.com --theme 210883576199 --allow-live --path theme \
  --only locales/fr.default.json --only sections/hero.liquid --only sections/demos.liquid --only sections/offers.liquid \
  --only sections/gift.liquid --only sections/faq.liquid --only sections/main-product.liquid --only sections/order-quiz.liquid
# Envoi 2 : index.json seul, en dernier
npx @shopify/cli theme push --store eak722-v2.myshopify.com --theme 210883576199 --allow-live --path theme \
  --only templates/index.json
```

## 2. Les 9 fichiers (ordre d’envoi)

Les md5 « thème (avant) » ont été lus **en lecture seule** sur le thème publié le 03/10/2026, deux fois (avant le travail et
après les corrections) : toujours identiques. Ce jour-là, les 27 fichiers de `sections/`, `snippets/`, `templates/` et
`locales/` du thème avaient **exactement** le même md5 que le dossier local (personne n’avait rien changé dans l’éditeur).
Les copies d’avant sont gardées dans le scratchpad de la session (`textes/avant/`).

| Ordre | Fichier (dans `theme/`) | md5 thème (avant, lu le 03/10) | md5 local à envoyer (v2) | Taille |
|---|---|---|---|---|
| 1 | `locales/fr.default.json` | `25a693742ae9fff62e65e384bd8f5d0d` | `137bbf2963a6ba71687c2c3ec4257afd` | 6 013 o |
| 2 | `sections/hero.liquid` | `8e7d3aad07452547ef0d61bb709a5c01` | `8708ee73ee4ed4f9ff949e66cb1c0beb` | 13 134 o |
| 3 | `sections/demos.liquid` | `8792b7e92215c279dc6ca6537cfc1b6b` | `292f57a414b2e9d7c26d1cbd1ca04c54` | 6 687 o |
| 4 | `sections/offers.liquid` | `49bc715bcf1239de82009f015b180bf9` | `5318c579467a7cbbefaba0c058fcf7ec` | 13 352 o |
| 5 | `sections/gift.liquid` | `ae7c279977aaaf677a3b66b0cfd360c6` | `99b1de0554b88caed546d00ad687f0cd` | 8 457 o |
| 6 | `sections/faq.liquid` | `68406e4e8770017fa39f933406264b16` | `b0735aff9b66ccbff668b1cb45f4bd3c` | 6 204 o |
| 7 | `sections/main-product.liquid` | `f867b5ecf249853b1c04b00c527e7121` | `1ca4b37270542f8a714c452e56c7ce74` | 5 677 o |
| 8 | `sections/order-quiz.liquid` | `c1c240a3d0f8f22ec33c245185ff6bea` | `07dbc4e625dfffee180c2ce5b9f418b9` | 52 009 o |
| 9 | `templates/index.json` (**en dernier**) | `d69d09a582d40879603f55c067298fce` | `7c6f415b427958872b370e0dfbb57598` | 25 522 o |

- Pourquoi cet ordre : d’abord les sections (leurs schémas sont lus par `index.json`), puis `index.json`, qui garde les textes
  réellement affichés sur l’accueil. Mêmes identifiants, mêmes types de réglages.
  `index.json` reçoit **2 blocs de FAQ en plus** (`question_duree`, `question_recu`, type `question` déjà existant).
  `main-product.liquid` reçoit **1 réglage en plus** (`point_2_express`, « Point 2 sur l’option express ») : `templates/product.json`
  ne règle rien, la valeur par défaut s’applique ; ce fichier n’est pas à envoyer (md5 en ligne = local, `7ab9cb86…`).
- **Non touchés** (consigne) : `config/settings_data.json`, `sections/lyrics-review.liquid`, `assets/paroles.*`, `templates/page.paroles.json`.
- Avec la façon A, la copie aura les mêmes md5 « avant » que le thème publié au moment de la duplication : refaire le contrôle du §3 **sur la copie**.

## 3. Juste avant l’envoi : contrôle en lecture seule

Remplacer l’ID par celui de la copie si on choisit la façon A.

```graphql
query {
  theme(id: "gid://shopify/OnlineStoreTheme/210883576199") {
    role
    files(first: 20, filenames: ["locales/fr.default.json", "sections/hero.liquid", "sections/demos.liquid", "sections/offers.liquid", "sections/gift.liquid", "sections/faq.liquid", "sections/main-product.liquid", "sections/order-quiz.liquid", "templates/index.json"]) {
      nodes { filename checksumMd5 updatedAt }
    }
  }
}
```

- Si un md5 diffère de la colonne « avant » : quelqu’un a modifié ce fichier dans l’éditeur. **Ne pas l’écraser** :
  relire la version en ligne, reporter dessus les seuls changements du §4, puis envoyer. C’est surtout vrai pour `templates/index.json`
  (l’éditeur du thème y enregistre les textes de l’accueil).
- Après l’envoi : relancer la même requête ; chaque md5 doit être égal à la colonne « local à envoyer (v2) ».
- Coup d’œil à faire ensuite (3 min) : accueil (hero, démos, packs, cadeau, FAQ et son lien email), `/pages/creer` (cartes des packs,
  étape « J’écris mes paroles »), la fiche `/products/chanson-personnalisee` (« Livrée en 48 h après paiement ») et la fiche
  `/products/option-express-24-h` (« Livrée en 24 h après paiement »).

## 4. Ce qui change (avant → après)

Seulement des textes, plus une petite condition sur la fiche produit (option express). Espaces insécables gardées ou ajoutées
(48 h, 2 à 3 min, 3D, « : », « ? »). « (déf.) » = valeur par défaut du schéma ; « (accueil) » = texte affiché (`index.json`).

| Où | Avant | Après |
|---|---|---|
| Hero, sous-titre (accueil + déf.) | … Vous validez les paroles avant la création, puis tout est livré en 48 h. | … Vous validez les paroles, puis tout est livré en 48 h après paiement. |
| Démos, note (accueil + déf.) | … Extraits de 30 secondes ; les chansons complètes durent 2 à 3 minutes. | … Extraits de 30 secondes ; chaque chanson livrée dure environ 2 à 3 min. |
| Démo d’Adam, format (accueil + preset) | Chanson + clip 100 % animé, l’enfant en avatar | Chanson en dessin animé 3D, l’enfant en avatar |
| Pack Chanson, ligne 1 (accueil + déf. + questionnaire) | Chanson originale de 2 à 3 min (MP3) | Chanson d’environ 2 à 3 min (MP3) |
| Pack Clip, lignes 2 à 4 (accueil + preset) | Clip vertical façon livre de contes / Profondeur, paillettes et paroles karaoké / Au bon format pour WhatsApp et les stories | Toute la chanson en clip illustré animé / Façon livre de contes, avec paillettes / Paroles karaoké, en format vertical |
| Pack Clip, questionnaire (déf. utilisée par `/pages/creer`) | Clip vertical façon livre de contes / Paroles karaoké, au format WhatsApp et stories | Toute la chanson en clip illustré / Façon livre de contes, paroles karaoké (le nom du pack, juste au-dessus, dit déjà « animé ») |
| Pack Premium, ligne 2 (accueil + preset + questionnaire) | Clip 100 % animé, façon film d’animation | Toute la chanson en dessin animé 3D |
| FAQ « En combien de temps… » (accueil + déf.) | Livraison en **48 h**. … (48 h depuis la version validée) … Express **24 h** sans attente : +[prix_express]. | Livraison en **48 h** après paiement. … (48 h depuis la version validée) … Express **24 h** après paiement, sans attente : +[prix_express]. |
| FAQ, **nouvelle** question n° 2 (accueil + preset) | — | **Combien de temps durent la chanson et le clip ?** Vous n’avez rien à choisir : la chanson dure environ **2 à 3 minutes**, quel que soit le pack. Le clip illustré et le dessin animé 3D du Premium l’accompagnent du début à la fin. Seule exception : si vous écrivez vos paroles, la durée dépend de leur longueur. |
| FAQ, **nouvelle** question n° 3 (accueil + preset) | — | **Je n’ai reçu aucun email : que faire ?** Rien reçu sous 24 h ? Regardez vos indésirables (ou écrivez-nous à bonjour@tadasong.com, **lien cliquable**). Ajoutez aussi cette adresse à vos contacts : nos emails arriveront plus sûrement. |
| Section « Offrir », introduction + objet + titre de l’email montré (accueil + déf.) | … il reçoit « Mamie Jo t’a préparé une surprise » … | … il reçoit « Mamie Jo t’a offert une chanson » … (même objet que l’email E4 de `pipeline/emails/modeles.json` : « {signature} t’a offert une chanson · Tadasong ») |
| Fiche produit, point 2 (déf. utilisée) + `locales` (clé non utilisée, alignée) | Livrée en 48 h après la commande | Livrée en 48 h après paiement |
| Fiche produit de l’**option express** (adresse contenant « express ») | Livrée en 48 h après la commande (faux) | Livrée en 24 h après paiement (nouveau réglage `point_2_express`) |
| Questionnaire, étape « J’écris mes paroles » | Écrivez simplement le texte, … on s’occupe de la mise en chant. | (même phrase) + « Pour 2 à 3 minutes : 4 à 8 lignes par couplet, 4 au refrain. » |
| Questionnaire, aide de la date du cadeau (sans JavaScript ; sinon `quiz.js` affiche la date exacte) | … au plus tôt 48 h après la commande. | … au plus tôt 48 h après le paiement. |

**Déjà conformes, laissés tels quels** : « Livraison en 48 h » (offres, questionnaire, en-tête, finale, acte IV « En 48 h »),
« Livrée en 24 h après paiement » (option Express, accueil et questionnaire), démo d’Inès « Chanson + clip façon livre de contes »,
« une vraie personne vous répond sous 24 h » (délai de réponse, pas de livraison), textes de `quiz.js` (déjà « après paiement »).

## 5. Vérifications faites (hors ligne, v2)

- `theme check` (Shopify CLI, `--fail-level error`) sur une copie de tout `theme/` : **0 erreur**, 12 avertissements `RemoteAsset` (les mêmes qu’avant).
- 9 fichiers : JSON et schémas valides ; **aucun libellé de schéma de plus de 70 caractères** (1 libellé ajouté, 29 caractères) ;
  apostrophes typographiques et espaces insécables vérifiées dans tous les textes modifiés.
- Plus aucune mention dans le thème de « 45 s », « 1er refrain », « 100 % animé », « WhatsApp et les stories »,
  « après validation », « après votre commande », « préparé une surprise » (seule « après la commande » restante : le titre de la FAQ légale).
- **Mise en page mesurée aux vraies largeurs** : Chrome sans écran ne descend pas sous 500 px de fenêtre, donc chaque page est
  chargée dans un cadre (iframe) de la largeur voulue. Accueil = maquette `mockups/rideau/` remplie avec les textes de `index.json` ;
  questionnaire = cartes et étape 4B avec le CSS réel du thème. Avant (thème en ligne) / après, à 320, 340, 360, 375, 390, 414, 480,
  560, 768, 1024, 1280, 1366 et 1440 px :
  - **aucune ligne en plus** dans le hero, la note et les formats des démos, les cartes des packs (accueil et questionnaire)
    et la section « Offrir » (hauteur identique à toutes les largeurs) ;
  - quelques cartes **raccourcissent** sur mobile, car les nouveaux points sont plus courts : Chanson −1 ligne à 360 px,
    Clip et Premium −1 ou −2 lignes entre 340 et 560 px (cartes empilées, la page raccourcit de 20 à 65 px) ;
    à 1280 px (accueil) et à 1024 px (questionnaire), la liste du Clip perd 1 ligne **sans changer la hauteur des cartes** (grille) ;
    l’objet de l’email montré mesure 1 px de moins à partir de 768 px (même ligne, section de même hauteur) ;
  - la FAQ s’allonge : 2 questions fermées en plus, et la réponse ouverte de la FAQ 1 prend +1 ligne (+2 à 320 px) :
    environ +160 à +185 px sur tablette et ordinateur, +210 à +235 px sur mobile ;
  - l’intro de l’étape « J’écris mes paroles » prend +1 ligne (+2 à 320, 390 et 414 px) ;
  - plus aucune coupure « 2 / à 3 » ni « animé / 3D » (espaces insécables).
- Scripts et journaux : scratchpad de la session, `corr/` (`mesurer.py`, `final.log`, `coupe_final.log`, `themecheck_final.log`).

## 6. Fiches produits Shopify (admin) : textes qui contredisent les règles (NON modifiés)

Lues le 03/10/2026 en lecture seule (`descriptionHtml`). Elles se modifient dans l’admin (Produits → la fiche → Description)
ou par `productUpdate`, **avec l’accord de la personne**, **au même moment que l’envoi du thème** : sinon la fiche affiche
à la fois le point du thème « Livrée en 48 h après paiement » et la description « 48 h après validation des paroles ».
Les fiches utilisent des apostrophes droites (') : les propositions passent aux apostrophes typographiques (’), comme le site.

| Fiche | Texte actuel qui pose problème | Pourquoi |
|---|---|---|
| Chanson personnalisée (`gid://shopify/Product/16603055489415`) | « Une chanson originale de 2 à 3 minutes » · « Paroles validées par vous avant la création » · « Livraison en 48 h après validation des paroles. » | durée sans « environ » ; validation présentée comme obligatoire (elle est tacite après 12 h) ; **point de départ du délai différent du site** |
| Clip illustré animé (`…/16603055915399`) | « Clip vertical façon livre de contes (illustrations originales) » · « Au bon format pour WhatsApp et les stories » · « Livraison en 48 h après validation des paroles. » | ne dit pas « toute la chanson » ; un clip de 2 à 3 min ne tient pas dans un seul statut WhatsApp ni une seule story ; point de départ du délai |
| Premium dessin animé 3D (`…/16603055948167`) | « Clip 100 % animé, style film d’animation 3D » · « Livraison en 48 h après validation des paroles. » | ne dit pas « toute la chanson » ; point de départ du délai |
| Option express 24 h (`…/16603055980935`) | « Votre chanson livrée en 24 h après validation des paroles, au lieu de 48 h. » | le site dit « 24 h après paiement » (et en Express, la création part sans attendre la validation) |
| Option 2e version, Option paroles illustrées | — | rien à changer |

**Textes proposés** (même structure, longueur proche) :

Chanson personnalisée :
```html
<p>Une chanson originale d’environ 2 à 3 minutes, écrite pour votre enfant (ou la personne de votre choix) à partir de ce que vous nous racontez.</p><ul>
<li>Chanson personnalisée en MP3</li>
<li>Pochette illustrée à son prénom</li>
<li>Écrite pour vous, ou avec vos propres paroles</li>
<li>Paroles à valider en un clic avant la création</li>
<li>Page cadeau privée et envoi programmé au destinataire</li>
</ul><p>Livraison en 48 h après paiement.</p>
```

Clip illustré animé :
```html
<p>Sa chanson personnalisée, et son histoire racontée en images : toute la chanson en clip illustré animé, façon livre de contes.</p><ul>
<li>Tout le pack Chanson</li>
<li>Toute la chanson en clip illustré animé (illustrations originales)</li>
<li>Profondeur, paillettes et paroles karaoké</li>
<li>Format vertical, parfait sur téléphone</li>
</ul><p>Livraison en 48 h après paiement.</p>
```

Premium dessin animé 3D :
```html
<p>Votre enfant devient le héros de son propre dessin animé : toute la chanson, animée en 3D façon film d’animation.</p><ul>
<li>Tout le pack Chanson</li>
<li>Toute la chanson en dessin animé 3D</li>
<li>Votre enfant en avatar, d’après une photo (facultative)</li>
<li>Photo supprimée 30 jours après la livraison</li>
</ul><p>Livraison en 48 h après paiement.</p>
```

Option express 24 h :
```html
<p>Votre commande livrée en 24 h après paiement, au lieu de 48 h : vos paroles vous sont envoyées par email et la création démarre tout de suite.</p>
```

## 7. Points ouverts (hors de cette zone : rien n’a été modifié)

1. **Premium et délais (décision de la personne)** : le Premium entier coûte ≈ 300 crédits (≈ 15 €), toujours sur son accord,
   souvent après une recharge qu’elle achète elle-même. Le site promet 48 h (et 24 h avec Express) pour tous les packs,
   Premium compris : ces délais ne tiennent que si l’accord et la recharge arrivent vite. **Premium + Express** est le cas le
   plus serré. Choix : garder la promesse et répondre vite, ou afficher un délai à part pour le Premium (texte à écrire ensuite).
2. **Validation des paroles présentée comme obligatoire** (textes légaux ou proches, à trancher par la personne) :
   FAQ « Et si je change d’avis après la commande ? » (« rien n’est composé avant que vous ayez validé les paroles »),
   « Paroles à valider avant la création » (pack Chanson, fiche produit), programme du hero « Vous validez les paroles · avant création ».
   Or la création démarre sans réponse sous 12 h, et tout de suite en Express.
3. **Documents à mettre à jour** (la session principale, après l’envoi) :
   - `boutique/TESTS-LANCEMENT.md` 3.2 (« Offrir » déjà à jour) : FAQ 1 « Livraison en 48 h après paiement »,
     « Express 24 h après paiement, sans attente » ; « FAQ 7 » devient **FAQ 9** (aussi en 0.3) ; ce test attend encore
     « Vous relisez » et « plus aucun validez », alors que le site dit « Vous validez les paroles » depuis l’espace paroles (déjà avant ce travail) ;
   - `boutique/TESTS-LANCEMENT.md` 3.7 : « Paroles à valider avant la création » et « Livrée en 48 h après paiement » ;
     ajouter la fiche `/products/option-express-24-h` : « Livrée en 24 h après paiement » ;
   - `boutique/MISE-EN-PLACE.md` ajout D : « FAQ 7 » devient **FAQ 9**, « FAQ 4 » devient **FAQ 6** (2 questions insérées en 2e et 3e place) ;
   - objet de l’email cadeau E4 encore ancien dans `TADASONG.md` §6.4 (« t’a envoyé un cadeau ») : c’est maintenant
     « {signature} t’a offert une chanson · Tadasong » (`EMAILS.md`, `RESEND.md` et `TESTS-LANCEMENT.md` 11.2 sont déjà à jour) ;
   - `pipeline/emails/paroles.txt` : « au plus tard 48 h après votre commande » → « après votre paiement » (zone « emails »).
4. **FAQ « aucun email »** : la phrase « Rien reçu sous 24 h ? » a été demandée telle quelle par la personne et gardée.
   À savoir : si l’email des paroles n’arrive pas, la fenêtre de 12 h pour les corriger est déjà passée au bout de 24 h.
5. **Page contact** : la recherche (§2.5) conseille aussi « Rien reçu sous 24 h ? » sur la page contact
   (réglage `delay_text` de `main-contact.liquid`). Non fait : la consigne visait la FAQ.
6. **Démos** : la chanson démo d’Adam ne dure que 41 s en entier. La note dit maintenant « chaque chanson livrée dure
   environ 2 à 3 min », ce qui reste vrai. Une démo complète de 2 à 3 min serait plus parlante (génération, donc coût).
7. **Recherche §4.3** : ses textes « dessin animé d’environ 45 secondes » sont **périmés** depuis la décision du 02/10 (toute la chanson).

## 8. Suite donnée à la contre-vérification du 03/10

| Point | Verdict | Ce qui a été fait |
|---|---|---|
| H1. Carte Chanson +1 ligne à 375–414 px, carte Clip +1 ligne à 360 px (questionnaire) ; mesures faites en réalité à 500 px | confirmé | « Chanson d’environ 2 à 3 min (MP3) » (accueil, déf., questionnaire) ; questionnaire : « Toute la chanson en clip illustré ». Mesures refaites aux vraies largeurs (iframe) : aucune ligne en plus |
| M1. Objet de l’email cadeau différent du vrai email | confirmé | « Mamie Jo t’a offert une chanson » (3 réglages, accueil + déf.) ; section de même hauteur qu’avant |
| M2. Façon B sans `--path theme` | confirmé | commandes corrigées (§1), en 2 envois, un `--only` par fichier, avertissement sur `settings_data.json` |
| M3. « livré 48 h après votre paiement » | confirmé | « livré en 48 h après paiement » ; même nombre de lignes partout |
| M4. Fiches produits et FAQ légale | confirmé, déjà avant | fiches : §6, à appliquer avec l’envoi ; FAQ légale : point ouvert n° 2 |
| M5. Promesse 48 h / 24 h pour le Premium | décision de la personne | point ouvert n° 1 |
| B1. Rapport trop optimiste (FAQ 1, étape 4B, aperçu de l’email jamais mesuré) | confirmé | FAQ 1 : parenthèse d’origine reprise ; étape 4B raccourcie ; §5 décrit les vrais écarts ; email mesuré |
| B2. FAQ durée qui se contredit | confirmé | texte du vérificateur repris (§4) |
| B3. Note des démos sans « environ », démo d’Adam de 41 s | confirmé | « chaque chanson livrée dure environ 2 à 3 min » ; point ouvert n° 6 |
| B4. Coupures « 2 / à 3 » | confirmé | espaces insécables dans « 2 à 3 min », « 2 à 3 minutes », « animé 3D » ; aucune ligne en plus |
| B5. Documents à mettre à jour | confirmé, hors zone | point ouvert n° 3 |
| B6. Programme du hero « 48 h » après « Vous validez » | ambiguïté faible, pas un défaut | laissé : « 48 h » y est la durée de l’étape, et le sous-titre juste au-dessus dit « en 48 h après paiement » |
| B6. Adresse non cliquable dans la FAQ « aucun email » | confirmé | lien `mailto:` ajouté |
| B6. « sous 24 h » après la fenêtre de 12 h | phrase imposée par la personne | gardée ; point ouvert n° 4 |
| B6. Fiche de l’option express affiche « 48 h » | confirmé, déjà avant | nouveau réglage `point_2_express` « Livrée en 24 h après paiement », utilisé si l’adresse du produit contient « express » |
