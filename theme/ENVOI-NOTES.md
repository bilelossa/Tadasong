# Envoi de fichiers sur le thème non publié : pièges connus (01/10/2026)

- **Séquences `\uXXXX` littérales** (ex. ` ` écrit en toutes lettres dans un .js ou un « default » de schéma) : le connecteur Shopify les transforme en vrai caractère quand le contenu passe par `variables`. Pour ces fichiers, mettre le contenu en **chaîne GraphQL littérale dans la requête** (même mutation `themeFilesUpsert`). Toujours vérifier `checksumMd5` après envoi.
- **`config/settings_data.json`** : Shopify ajoute son en-tête « auto-generated » et calcule `checksumMd5` sur le JSON **minifié** ; la somme distante ne peut pas égaler le md5 local. Comparer le JSON minifié à la place.
- **Ne jamais envoyer le dossier `theme/` entier** : des chantiers en cours (espace paroles) y écrivent ; envoyer seulement les listes `*_PUSH.md`.
- Envoi du 01/10/2026 (soir) : 19 fichiers (questionnaire + textes) OK. `sections/header-group.json` et `config/settings_schema.json` : local ≠ distant (modifiés ensuite par le chantier « finitions ») → à renvoyer avec FINITIONS_PUSH.md.
