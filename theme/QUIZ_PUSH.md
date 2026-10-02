# Questionnaire de commande `/pages/creer` — fichiers à envoyer (01/10/2026)

> **Historique (contrôle du 01/10/2026 vers 21 h 30)** : la 1re version de ces 4 fichiers est sur le thème non publié depuis le 01/10 vers 15 h 30. Les 6 produits sont actifs et publiés sur la Boutique en ligne. Les **nouvelles** versions à envoyer (md5 et ordre) sont dans `CADEAU_PUSH.md`, section `zone:quiz` : ne pas utiliser ce fichier-ci pour l’envoi.

Fichiers du thème propres à cette fonctionnalité (chemins relatifs au dossier `theme/`).
Aucun des quatre n'était dans `tadasong-theme-rideau.zip` (export de 13 h 15) : ils sont tous **nouveaux**
pour le thème importé et doivent être envoyés sur le thème **non publié**.

| Fichier | État | Rôle |
|---|---|---|
| `templates/page.creer.json` | nouveau | modèle de page « creer » : une section `order-quiz`, produits réglés par handle |
| `sections/order-quiz.liquid` | nouveau | le questionnaire (7 étapes) + `{% schema %}` (6 produits, textes modifiables) |
| `assets/quiz.css` | nouveau | styles du questionnaire (chargé par la section seulement) |
| `assets/quiz.js` | nouveau | navigation, sauvegarde locale, validation, panier puis paiement (JS natif) |

Aucun autre fichier du thème n'est modifié par cette fonctionnalité. Elle s'appuie sur des fichiers
déjà présents dans le thème importé, sans les changer : `layout/theme.liquid`, `snippets/icons-sprite.liquid`
(icônes), `assets/style.css` et `assets/templates.css` (jetons, boutons, champs), et les images
`assets/theo-poster.jpg`, `assets/ines-poster.jpg`, `assets/adam-poster.jpg` (vignettes des packs, réduites par le CDN).

Les fichiers listés dans `PUSH-LIST.md` (page cadeau, lien de l'acte I) relèvent d'un autre chantier.
Le lien « J'écris mes paroles » de l'acte I (`/pages/creer?mode=paroles`) est pris en charge par `assets/quiz.js`.

## Après l'envoi

1. Boutique en ligne → Pages → Ajouter une page : titre « Créer sa chanson », poignée (handle) `creer`,
   modèle **`page.creer`**.
2. Mettre les 6 produits en **Actif** et les publier sur le canal **Boutique en ligne**. Tant qu'un produit
   est en brouillon, la boutique affiche son pack ou son option « Bientôt disponible » (non sélectionnable) ;
   si aucun pack n'est en vente, un message « Les commandes ouvrent très bientôt » s'affiche à l'étape 1.
   Dans l'éditeur de thème, tout reste sélectionnable et un bandeau (visible seulement dans l'éditeur)
   nomme les produits introuvables.
3. Vérifier dans l'éditeur de thème (Pages → Créer sa chanson) que les 6 produits sont bien choisis dans
   la section « Questionnaire de commande ».
4. Faire une commande test de bout en bout (Chanson + Express + envoi cadeau) et vérifier, dans la commande :
   les propriétés de ligne (Prénom, Prononciation… et `_commande_id`), les options liées (`_pour`),
   l'attribut « Renonciation rétractation » et les champs « Cadeau – … ».
