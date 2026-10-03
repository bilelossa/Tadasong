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
