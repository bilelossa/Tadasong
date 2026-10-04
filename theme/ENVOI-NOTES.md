# Envoi de fichiers sur le thème non publié : pièges connus (01/10/2026)

- **Séquences `\uXXXX` littérales** (ex. ` ` écrit en toutes lettres dans un .js ou un « default » de schéma) : le connecteur Shopify les transforme en vrai caractère quand le contenu passe par `variables`. Pour ces fichiers, mettre le contenu en **chaîne GraphQL littérale dans la requête** (même mutation `themeFilesUpsert`). Toujours vérifier `checksumMd5` après envoi.
- **`config/settings_data.json`** : Shopify ajoute son en-tête « auto-generated » et calcule `checksumMd5` sur le JSON **minifié** ; la somme distante ne peut pas égaler le md5 local. Comparer le JSON minifié à la place.
- **Ne jamais envoyer le dossier `theme/` entier** : des chantiers en cours (espace paroles) y écrivent ; envoyer seulement les listes `*_PUSH.md`.
- Envoi du 01/10/2026 (soir) : 19 fichiers (questionnaire + textes) OK. `sections/header-group.json` et `config/settings_schema.json` : local ≠ distant (modifiés ensuite par le chantier « finitions ») → à renvoyer avec FINITIONS_PUSH.md.

## Depuis le 03/10/2026 : le thème sur mesure est publié

- Thème **en ligne** : « Tadasong – textes durées (03/10) », `gid://shopify/OnlineStoreTheme/210991481223` (rôle MAIN).
- Ancien thème `tadasong-theme-rideau` (`…/210883576199`) : **non publié**, gardé en secours. Les listes `*_PUSH.md` plus anciennes le citent : ce sont des archives, ne plus envoyer dessus.
- Le connecteur Shopify **refuse d’écrire sur le thème publié**. Pour toute modification : Admin → Boutique en ligne → Thèmes → « … » → **Dupliquer** (ou `themeDuplicate`), envoyer les fichiers sur la copie, la personne regarde l’aperçu (`https://tadasong.com/?preview_theme_id=<id de la copie>`) puis **publie** la copie.
- Avant chaque envoi : relire `checksumMd5` sur la copie (des réglages faits dans l’éditeur du thème en ligne y sont recopiés par la duplication ; ne jamais les écraser sans les avoir relus).
- **Gros fichiers avec `\uXXXX` littéraux (04/10/2026)** : la « chaîne GraphQL littérale » est refusée au-delà d'environ **16 384 caractères** (taille maximale du document GraphQL ; `assets/quiz.js` fait ≈ 63 Ko). Méthode qui marche, vérifiée par checksum : envoi par **variables**, en écrivant chaque séquence littérale `\u00a0` du fichier sous la forme `\\u005cu00a0` dans le JSON des variables (le connecteur rend la barre oblique inverse, le fichier reçoit le texte littéral). Les `\\uXXXX` déjà précédés d'une barre oblique ne sont pas touchés.

## Copie du 04/10/2026

- « Tadasong – corrections 04/10 », `gid://shopify/OnlineStoreTheme/211053478279` (non publiée tant que la personne ne l'a pas publiée) : MAIN 210991481223 + 4 fichiers (FAQ 7 alignée sur le process ; question « Il / Elle / Neutre » obligatoire : `assets/quiz.js`, `sections/order-quiz.liquid`, `sections/faq.liquid`, `templates/index.json`). md5 égaux au local, relecture adverse OK. Aperçu : `https://tadasong.com/?preview_theme_id=211053478279`.
- 04/10/2026 (suite) : sur la même copie, `sections/footer-group.json` → colonne « Légal » réduite à « Confidentialité » et « Cookies » (liens CGV et Mentions légales masqués tant que ces textes n'existent pas ; choix « 1b » de la personne). À remettre quand les textes seront créés dans Shopify.
- **Depuis le 04/10/2026 (soir), thème EN LIGNE = `gid://shopify/OnlineStoreTheme/211053478279`** « Tadasong – corrections 04/10 ». Les thèmes 210991481223 et 210883576199 sont des sauvegardes non publiées. Prochaine modification : nouvelle copie de 211053478279.
