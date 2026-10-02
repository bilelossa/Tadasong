# Pages cadeau : fichiers à envoyer sur le thème non publié

Thème : `tadasong-theme-rideau` (`gid://shopify/OnlineStoreTheme/210883576199`, non publié).
Une section par zone de travail, entre ses balises `<!-- zone:… -->`. Ne pas supprimer la section d’une autre zone.

> **01/10/2026 (soir)** : pour le questionnaire (`quiz.css`, `quiz.js`, `order-quiz.liquid`, `page.creer.json`) et pour `sections/gift-reveal.liquid` (accord au pluriel), les md5 de ce fichier sont **périmés** : utiliser `FINITIONS_PUSH.md` (liste complète et ordre d’envoi).

<!-- zone:quiz -->
## Zone quiz : questionnaire `/pages/creer` (prix multidevise + nouveau process du 01/10)

Mis à jour le 01/10/2026 (vers 21 h) par l’agent du questionnaire, après les corrections de la vérification.
Aucun envoi fait : c’est la session principale qui envoie, avec l’accord de la personne.

**Ce que ça change**
1. **Prix** (`QUIZ_PRIX_PATCH.md`, appliqué) : « 34,90 € » / « 34,90 CHF » via `snippets/price.liquid`, prix barré sur les cartes de pack
   et d’option, total sans « ,00 » quand le montant est rond, prix de secours en CHF pour la Suisse.
2. **Case « Permettre à … de me remercier par email »** : proposée pour **tout cadeau non anonyme**, avec ou sans « Envoyer directement »
   (sans envoi direct, l’acheteur partage lui-même le lien de la page). Elle est sortie du bloc « Envoyer directement », juste sous
   l’interrupteur ; elle n’est masquée que si l’envoi direct est signé « Anonyme ». Propriété « Cadeau – remerciement par email »
   (`Oui` / `Non`) sur la ligne de la chanson **dans tous les cas** ; en attribut du panier comme avant, et aussi sans envoi direct
   (alors seulement « Cadeau – remerciement par email » + « Cadeau – commande », jamais par-dessus l’envoi direct d’une autre chanson
   **encore dans le panier**).
3. **Relecture tacite** : plus aucune promesse « paroles validées par vous avant la création ». Note sous le titre et rappel à droite :
   « Vos paroles par email pour relecture » ; récapitulatif : « Vous recevrez vos paroles par email : vous aurez 12 h pour nous demander
   un changement. Sans réponse, nous lançons la création. » ; avec Express (nouveau réglage `lyrics_note_express`) : « création lancée
   tout de suite, répondez vite en cas d’erreur ». « Cadeau – envoi le » vaut maintenant « Dès que c’est prêt » (sans « (après validation des paroles) »).
4. **Date d’envoi du cadeau** : au plus tôt maintenant + 48 h (+ 24 h avec Express), à l’heure pile suivante ; date proposée d’office
   (premier moment possible entre 8 h et 21 h) ; aide sous la date ; message clair si c’est trop tôt ou déjà passé, mis à jour quand on coche ou décoche Express.
5. **Corrections de la vérification (vers 21 h)** :
   - attributs du panier : l’envoi direct d’une chanson **retirée du panier** n’y reste plus (avant : la confirmation de commande
     pouvait afficher « Envoi au destinataire : Xavier » pour une commande sans Xavier) ;
   - barre du bas : plus de débordement ni de bouton collé au bord (petit écran, total long en CHF, « Revenir au récapitulatif ») :
     elle se resserre par paliers, **seulement quand ça ne tient pas** (sinon rendu identique) ; sur mobile, le bouton « Continuer »
     a enfin un nom pour les lecteurs d’écran (= le libellé affiché) ;
   - date proposée à 8 h (au lieu de 9 h) quand le minimum tombe entre minuit et 8 h ; minimum à minuit pile : « à partir du
     samedi 3 octobre » (au lieu de « à 0 h ») ;
   - ordinateur : le champ « Heure » ne descend plus quand la date affiche un message d’erreur.

| Fichier (dans `theme/`) | Sur le thème non publié | md5 local à envoyer | md5 actuellement sur le thème (lu le 01/10, 18 h 50) |
|---|---|---|---|
| `assets/quiz.css` | modifié | `a78c89d7d29e3888f986a5252179f8e7` | `96714ad39af9844616fd7a58fb76c788` |
| `assets/quiz.js` | modifié | `18e6f1eeb4c438157f7eca5c8a2bb90b` | `95250092f2c9607db735b95efa3a0567` |
| `sections/order-quiz.liquid` | modifié | `9d46c5e8d94b0030c66df2dd01898754` | `1d615c25b87c61035acf3577786f524e` |
| `templates/page.creer.json` | modifié (note sous le titre) | `db55e1b5f3e4db061fdd52b68aca5d19` | `43444dc13a7dd2a8c9b135b5ff07e339` |

Les md5 de 19 h (`c7ff90c2…`, `3b8ab94f…`, `5f13c489…`) sont **périmés** : ne pas les envoyer.

**Déjà en ligne, rien à renvoyer pour le questionnaire** (dépendances, lu sur le thème le 01/10 vers 18 h 50) :
`snippets/price.liquid` `f4e0015c77142a31e8f2f5c29f23afb9`, `assets/style.css` `5a77c1cb645c83c189825f657e788b6a` (`.price-sale`, `.price-was`),
`snippets/icons-sprite.liquid` `981eb5e5ade10b6b8427d7f7aaf967ed` (icônes) : md5 du thème = md5 local (revérifié en local à 21 h).
`locales/fr.default.json` : la version du thème (`49e83e0281b5dc43e31001444ae39222`) contient déjà « Prix habituel » / « Prix réduit »,
seules clés utilisées ici. Le fichier local a changé depuis (chantier « textes », 19 h 09 puis 20 h 55) : son envoi relève de ce chantier,
il n’est pas nécessaire au questionnaire.

**Ordre d’envoi** (thème `gid://shopify/OnlineStoreTheme/210883576199`, non publié)
0. Snippets et fichiers de prix : déjà en ligne (voir ci-dessus).
1. Assets : `assets/quiz.css`, puis `assets/quiz.js`.
2. Section : `sections/order-quiz.liquid` (schéma : réglage `lyrics_note_express` ajouté ; 37 réglages avec identifiant, libellés ≤ 70 caractères).
3. Template : `templates/page.creer.json` **après** la section (seule la note sous le titre change).

Le plus simple est un seul `themeFilesUpsert` avec les 4 fichiers dans cet ordre. Les trois premiers vont **ensemble** : le JS attend
les repères `data-thanks` et `data-gift-min-help` de la section, et ajoute à la barre du bas les classes `is-tight`, `is-tighter`,
`is-tightest` définies dans le CSS. Après l’envoi, relire `checksumMd5` des 4 fichiers : il doit être égal à la colonne « md5 local ».

**Attention**
- `templates/page.creer.json` : avant de l’envoyer, relire son md5 sur le thème. S’il n’est plus `43444dc1…`, quelqu’un a réglé la page
  dans l’éditeur : fusionner (seule la clé `note` change) au lieu d’écraser.
- `QUIZ_PRIX_PATCH.md` est appliqué : ne plus lancer son diff.
- Vérifié hors ligne (copie du thème, liquidjs + Chromium 320 à 1440 px, horloge figée, données fictives) : `theme check` 0 erreur
  (12 avertissements `RemoteAsset` déjà connus) ; outils et résultats dans le dossier de travail `quiz-corrige/` de la session.
<!-- /zone:quiz -->

<!-- zone:theme -->
## Zone theme : page cadeau (une vraie page par commande, « Remercier », vidéo complète)

Mis à jour le 01/10/2026 (17 h 50) par l’agent de la zone thème. Aucun envoi fait : c’est la session principale qui envoie, avec l’accord de la personne.

**Ce que ça change** : la section `gift-reveal` lit les métachamps de page `tadasong.*` (une page par commande),
sans jamais mélanger avec la démo d’Adam ; le clip livré est lu en entier (meilleure source MP4 ≤ 1080p) ;
« Remercier » écrit à l’acheteur (`tadasong.email_remerciement`), et sur la démo le bouton affiche une explication
au lieu d’ouvrir un email vide ; téléchargement des paroles en PDF ; bouton « Remercier » qui s’agrandit avec une
longue signature ; titres de strophes reconnus seulement en début de strophe ; aperçu WhatsApp neutre (logo) sur les pages cadeau.

| Fichier (dans `theme/`) | Sur le thème non publié | md5 local à envoyer | md5 actuellement sur le thème (lu le 01/10, 17 h 45) |
|---|---|---|---|
| `assets/gift.css` | modifié | `be4aff15b7bc785586ef00b53021dc44` | `aaacc81f84f453a8a3a593e27e32a787` |
| `assets/gift.js` | modifié | `9ce8a3ff1dc777a9dcf3f58fb53448b7` | `7d36ed1ed1f7431cb86f4b447e879015` |
| `sections/gift-reveal.liquid` | modifié | `d1c5f75e9417b2c97e205179a2b5a166` | `35b98812819b38f35f2f677c66774659` |
| `layout/theme.liquid` | modifié | `09a23aebbe0104dac75c0a1b1424d4c6` | `bba44e3ad88aecc8c88d233f2735e912` |
| `templates/page.cadeau.json` | modifié | `4353406810bbbda9a73ef3e52d61ac50` | `2bb7ef6587cf898464c9025a4ff488a3` |

Utilisé sans changement (déjà sur le thème, même md5) : `assets/apple-touch-icon.png` (`64f23a0134035e71355525c8e3d0611e`),
image de l’aperçu WhatsApp des pages cadeau. `assets/adam-30s.mp4` reste la vidéo de secours de la démo.
Aucun autre fichier n’est touché par cette zone.

**Ordre d’envoi** (thème `gid://shopify/OnlineStoreTheme/210883576199`, non publié)
1. Assets : `assets/gift.css`, puis `assets/gift.js`.
2. Section : `sections/gift-reveal.liquid` (schéma : réglage `sender_email` retiré ; `video_file`, `thanks_demo_note`, `dl_pdf_label` ajoutés ; 40 réglages).
3. Layout : `layout/theme.liquid` (seulement `og:image` et `twitter:card` quand `template.suffix == 'cadeau'` ; le reste est identique).
4. Template : `templates/page.cadeau.json` **après** la section (il n’a plus `sender_email` et suppose le nouveau schéma).

Le plus simple est un seul `themeFilesUpsert` avec les 5 fichiers dans cet ordre. Après l’envoi, relire `checksumMd5`
des 5 fichiers sur le thème : il doit être égal à la colonne « md5 local ».

**Attention**
- `layout/theme.liquid` est commun à toutes les pages : si une autre zone l’a modifié entre-temps, fusionner au lieu d’écraser
  (le changement de cette zone tient en 4 lignes autour de `og:image`).
- `templates/page.cadeau.json` : si quelqu’un choisit la « Vidéo de démo » dans l’éditeur de thème **après** cet envoi,
  ne plus renvoyer le fichier local sans relire d’abord celui du thème : il effacerait ce choix.
- Vidéo de la démo (`?view=cadeau`) : elle reste l’extrait de 30 s (`adam-30s.mp4`) tant que le clip complet n’est pas
  dans Contenu → Fichiers. Ensuite, soit le choisir dans l’éditeur (Page cadeau → « Vidéo de démo (Contenu > Fichiers) »),
  soit coller l’adresse MP4 du fichier dans le réglage `video` de `page.cadeau.json` et renvoyer ce seul fichier.
  Les vraies pages par commande, elles, lisent toujours le clip livré en entier (métachamp `tadasong.video`).
- Les vraies pages ne s’afficheront avec ce modèle qu’une fois le thème sur mesure publié (le thème en ligne est Horizon).
<!-- /zone:theme -->

> **01/10/2026 (soir), session principale** : clip complet d'Adam importé dans Contenu → Fichiers (`gid://shopify/Video/77434974306695`, 41 s, READY). `templates/page.cadeau.json` : réglage `video` = source MP4 1080p de ce fichier ; envoyé sur le thème non publié, md5 distant = local = `7de9e676ff51de0b2ff5fb7d9a2ad22a`. Ne plus renvoyer l'ancienne version (`4353406…`).
