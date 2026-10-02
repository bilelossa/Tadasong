# Textes du site alignés sur le nouveau process (01/10/2026) : fichiers à envoyer

> **Remplacé le 01/10/2026 (soir) par `FINITIONS_PUSH.md`** : les textes passent de « vous relisez » à « vous validez en un clic » ; les md5 « à envoyer » ci-dessous sont **périmés**. Ne plus envoyer depuis ce fichier : `FINITIONS_PUSH.md` liste tout ce qui reste à envoyer (textes, questionnaire, contact, pied de page, avis), dans l’ordre.

Mis à jour le 01/10/2026 vers 21 h par l’agent de la zone « textes », après la vérification adverse (§8).
Destination : le thème **non publié** `tadasong-theme-rideau` (`gid://shopify/OnlineStoreTheme/210883576199`).
**Rien n’a été envoyé** : la boutique n’a pas été modifiée (lectures seulement). C’est la session principale qui envoie, avec l’accord de la personne.

Ce qui change : partout où le site disait « vous validez les paroles », « rien n’est créé sans votre accord », « livrée en 24 h après validation »,
« vous savez quand il l’ouvre » ou « Offrir par email », il dit maintenant ce que fait le nouveau process :
paroles envoyées par email pour relecture, 12 h pour demander un changement, création lancée sans réponse,
livraison en 48 h (express 24 h, sans attente), délai qui repart de la version relue en cas de changement (FAQ),
livraison par email sur une page privée, envoi cadeau à la date choisie (objet réel de l’email : « … t’a préparé une surprise »), bouton « Remercier ».
Aucune mise en page, aucun style, aucun réglage ajouté ou retiré : seulement des textes.

## 1. Juste avant l’envoi : vérifier que personne n’a modifié ces fichiers

Le 01/10 vers 21 h, les 15 fichiers avaient dans la boutique **le même md5 que la colonne « md5 boutique »** (lecture faite).
Relancer ce contrôle (lecture seule) juste avant l’envoi :

```graphql
query {
  theme(id: "gid://shopify/OnlineStoreTheme/210883576199") {
    files(first: 50, filenames: ["sections/hero.liquid", "sections/how-it-works.liquid", "sections/offers.liquid", "sections/gift.liquid", "sections/faq.liquid", "sections/finale.liquid", "sections/header.liquid", "sections/main-product.liquid", "snippets/act-visual-lyrics.liquid", "snippets/act-visual-deliver.liquid", "locales/fr.default.json", "config/settings_data.json", "templates/index.json", "sections/header-group.json", "config/settings_schema.json"]) {
      nodes { filename checksumMd5 updatedAt }
    }
  }
}
```

Si un md5 diffère de la colonne « md5 boutique », quelqu’un a changé le fichier dans l’éditeur : ne pas l’écraser sans regarder
la différence (surtout `templates/index.json`, `config/settings_data.json` et `sections/header-group.json`, qui gardent les choix faits dans l’éditeur).

## 2. Les 15 fichiers à envoyer

13 fichiers de la zone « textes » (déjà dans `theme/`) + 2 fichiers hors zone (copies prêtes, voir §4).

| Lot | Fichier (dans `theme/`) | md5 boutique (= avant, lu le 01/10 à 21 h) | md5 local à envoyer |
|---|---|---|---|
| 1 | `sections/hero.liquid` | `a262777dbfff08d97ee7f64bd794e325` | `178d80f05ce0c9bdf89e09fe43c0a91e` |
| 1 | `sections/how-it-works.liquid` | `5858a9f3513f36f469d8d182ee6d51b6` | `977671dad012c8008db7f63bca6327f2` |
| 1 | `sections/offers.liquid` | `f2cb2284eb207d05a32ae13085e0b4eb` | `ce278becfcf7fa313f4211fcbaeb70d7` |
| 1 | `sections/gift.liquid` | `5a3e9dfbb24955cba1d6ac7e468873a4` | `ae7c279977aaaf677a3b66b0cfd360c6` |
| 1 | `sections/faq.liquid` | `d0dd22dfc347133fe69625b16cf2a7e9` | `68357ccdd797c63783d76d76a45b9bee` |
| 1 | `sections/finale.liquid` | `f1bc4dbbe3622e00317a28a53cf4594c` | `331dacf6da011b166f7d85cf79bf242d` |
| 1 | `sections/header.liquid` | `da83db241e49703909af1c8404affd86` | `0dc4859b2ba8d31da76fabe97b5a619f` |
| 1 | `sections/main-product.liquid` | `23fc361dd0abc095f9c1ca9979b49d33` | `e38c1361d64dac979894fdae0cbc67c1` |
| 1 | `snippets/act-visual-lyrics.liquid` | `5ce938f2485e5606ca4b86da1f0e53f6` | `0a96712a1d2e7296d4dd7720fa577023` |
| 1 | `snippets/act-visual-deliver.liquid` | `3ab75fb0054e7a736bb4461e2cb0550c` | `b429d8b7020b62ad1d0cd507a8189923` |
| 1 | `locales/fr.default.json` | `49e83e0281b5dc43e31001444ae39222` | `2432c6f42dd416da266d1c61c5c38719` |
| 1 | `sections/header-group.json` (**hors zone**, copie §4) | `e651472e552a14fcbedf22f8fb993167` | `ba51e0f0a83bac19d00235cc2a7451b1` |
| 1 | `config/settings_schema.json` (**hors zone**, copie §4) | `82d9160c577fe29e791db4200cc3ef8e` | `aba7ea9585f507236931338c2cc46c23` |
| 2 | `config/settings_data.json` | `9780859687cf29a567c239a1055ae5fe` | `cb4f31b667f71327920abe2d5a8d215e` |
| 3 | `templates/index.json` | `8533da0ce807339187052c2ae72b6638` | `d84c149f3bc07d24aa25c77d8966f09f` |

Aucun réglage n’est ajouté ni retiré (mêmes identifiants, mêmes nombres de réglages) : seuls des textes et des valeurs par défaut changent.

**Ne pas envoyer avec ce lot** : les fichiers du questionnaire (`order-quiz.liquid`, `quiz.js`, `quiz.css`, `page.creer.json`) et de la page cadeau
(`gift-reveal.liquid`, `gift.js`, `gift.css`, `page.cadeau.json`, `layout/theme.liquid`) : ils relèvent d’autres zones.

## 3. Ordre d’envoi

1. **Lot 1** : les 11 fichiers `sections/…`, `snippets/…` et `locales/fr.default.json` de `theme/`, **plus** les 2 copies hors zone
   `sections/header-group.json` et `config/settings_schema.json` (§4). Un seul `themeFilesUpsert` suffit.
   Sans `header-group.json`, le menu mobile continue d’afficher « paroles validées avant la création » sur toutes les pages.
2. **Lot 2** : `config/settings_data.json` (description Google de l’accueil), seulement si son md5 boutique est toujours `9780859…`.
3. **Lot 3, en dernier** : `templates/index.json` (les textes réellement affichés sur l’accueil).

Après l’envoi, relire `checksumMd5` des 15 fichiers : il doit être égal à la colonne « md5 local à envoyer ».
L’ordre n’est pas obligatoire (aucun nouveau réglage), mais `templates/index.json` en dernier reste la règle des autres lots.

## 4. Les 2 fichiers hors zone (à envoyer par la session principale, lot 1)

Ces fichiers ne sont pas dans la liste autorisée de la zone : ils n’ont **pas** été modifiés dans `theme/`.
Copies corrigées (un seul texte changé dans chacune, JSON valide, faites à partir de la version actuelle = boutique) :
`/private/tmp/claude-501/-Users-bilelsayy-Library-Application-Support-Claude-scratch-workspaces-1827320e-e86f-49dc-ac19-e0d900116386-fea240bf-067e-4de9-9da0-029f9e2aafdd-scratch-2026-09-29-885d0e/5ad0a9ad-803b-4a51-8f87-99d858c8569c/scratchpad/textes-fix/hors-zone/`
(même contenu dans `…/scratchpad/textes-process/hors-zone/`). Les copier dans `theme/` (mêmes chemins) juste avant l’envoi, puis vérifier leur md5.

| Fichier | Pourquoi | Avant → après | md5 actuel (boutique = local) | md5 de la copie corrigée |
|---|---|---|---|---|
| `sections/header-group.json` | **Important** : c’est lui qui donne le texte réellement affiché sous le bouton du menu mobile, sur toutes les pages | « Livrée en 48 h · paroles validées avant la création » → « Livrée en 48 h · paroles à relire avant la création » | `e651472e552a14fcbedf22f8fb993167` | `ba51e0f0a83bac19d00235cc2a7451b1` |
| `config/settings_schema.json` | valeur par défaut de la description Google (n’est utilisée que si `settings_data.json` est vidé) | « … Paroles validées avant la création, livrée en 48 h. » → « … Paroles à relire avant la création, livrée en 48 h. » | `82d9160c577fe29e791db4200cc3ef8e` | `aba7ea9585f507236931338c2cc46c23` |

Le nouveau texte du menu est plus court (275 px au lieu de 283 px en 13 px) : il tient sur la même ligne.
Rendu vérifié avec les 2 copies : le menu affiche « paroles à relire avant la création » sur l’accueil, la fiche produit et le panier.

## 5. Avant / après de chaque texte

« Avant » = texte actuellement dans la boutique. Les espaces avant « : ? ! ; » et entre un nombre et son unité (« 12 h », « 48 h ») sont insécables, comme dans le reste du thème.

### Accueil (`templates/index.json` = ce qui s’affiche ; même changement dans la valeur par défaut de la section)

| Endroit | Avant | Après |
|---|---|---|
| Hero, sous-titre (`hero.liquid`) | … Vous validez les paroles avant la création, puis tout est livré en 48 h. | … Vous relisez les paroles avant la création, puis tout est livré en 48 h. |
| Hero, programme, étape II | Vous validez les paroles · avant création | Vous relisez les paroles · avant création |
| Comment ça marche, introduction | Vous racontez, nous écrivons, vous validez. Rien n’est composé tant que les paroles ne vous plaisent pas. | Vous racontez, nous écrivons, vous relisez. Un mot à changer ? Répondez à notre email dans les 12 h. |
| Acte II, titre | Validez les paroles | Relisez les paroles |
| Acte II, texte | Vous recevez les paroles par email avant toute composition. Un mot à changer, un surnom à ajouter ? Deux allers-retours sont inclus. Et si le prénom est mal prononcé à la fin, on corrige gratuitement. | Vous recevez les paroles par email avant toute composition. Un mot à changer, un surnom à ajouter ? Répondez sous 12 h, sinon on lance la création. Prénom mal prononcé à la fin ? On corrige gratuitement. |
| Acte II, point 1 | Rien n’est créé sans votre accord | 12 h pour faire changer un mot |
| Acte II, point 2 | 2 allers-retours inclus | inchangé (le process garde 2 allers-retours) |
| Acte IV, texte (début) | En 48 h, votre création arrive sur une page cadeau privée : lecture, paroles, … | En 48 h, un email vous mène à votre page cadeau privée : lecture, paroles, … (suite inchangée : « … le jour choisi. ») |
| Offres, introduction (et introduction pendant une promotion, `offers.liquid`) | … Dans chaque pack, paroles validées avant la création, livraison en 48 h et page cadeau. | … Dans chaque pack, paroles à relire avant la création, livraison en 48 h et page cadeau. |
| Offres, pack Chanson, 4e point | Paroles validées avant la création | Paroles à relire avant la création |
| Offres, option Express 24 h | Livrée en 24 h après validation | Livrée en 24 h après paiement (voir §6, point 5) |
| Offrir, introduction | … Le jour J, il reçoit « Mamie Jo t’a envoyé un cadeau », puis une page qui s’ouvre sur un lever de rideau. | … Le jour J, il reçoit « Mamie Jo t’a préparé une surprise », puis une page qui s’ouvre sur un lever de rideau. |
| Offrir, maquette d’email : objet et titre | Mamie Jo t’a envoyé un cadeau | Mamie Jo t’a préparé une surprise (= objet et titre réels de l’email cadeau envoyé par Resend, `pipeline/emails/modeles.json`) |
| Offrir, point 4, titre | Vous savez quand il l’ouvre | Il peut vous dire merci |
| Offrir, point 4, texte | Et il peut vous dire merci en un geste. | Un bouton lui permet de vous écrire. |
| Offrir, note confidentialité | Rien ne part avant que les paroles soient validées et le fichier prêt. Aucune publicité ni pistage dans l’email cadeau. | Rien ne part avant que la chanson soit prête et vérifiée par nous. Aucune publicité ni pistage dans l’email cadeau. |
| Offrir, pastille après l’ouverture (animation) | Adam vient d’ouvrir son cadeau | Adam vient de vous dire merci |
| FAQ 1 « En combien de temps… » (ouverte au chargement) | Vous recevez d’abord les paroles à valider. Une fois validées, la chanson (et le clip) arrive en **48 h**. Pressé ? L’option **express 24 h** est à +[prix_express]. Tout est numérique : vous pouvez commander jusqu’au 24 décembre. | Les paroles arrivent par email : **12 h** pour demander un changement, sinon on lance la création. Livraison en **48 h**, depuis la version relue en cas de changement. Pressé ? Express **24 h** à +[prix_express], sans attente. |
| FAQ 2 « … bien prononcé ? » (fermée) | … (« Maël = ma-èl »). Nous écoutons chaque chanson avant de la livrer. … | … (« Maël = ma-èl »). L’email des paroles vous dit comment il sera chanté : un doute, vous répondez. Nous écoutons chaque chanson avant de la livrer. … |
| Finale | Racontez-nous son histoire en quelques minutes. Vous validez les paroles, on s’occupe du reste : livrée en 48 h, à partir de [prix_chanson]. | Racontez-nous son histoire en quelques minutes. Vous relisez les paroles, on s’occupe du reste : livrée en 48 h, à partir de [prix_chanson]. |

Repères de prix : `[prix_express]` et `[prix_chanson]` sont gardés (rendus « +9,90 € », « +9,90 CHF », « +$11.90 » selon le pays).

### Illustrations des actes (dessins, masqués aux lecteurs d’écran)

| Fichier | Avant | Après |
|---|---|---|
| `snippets/act-visual-lyrics.liquid` (acte II) | badge « À valider » ; boutons « Demander une modification » et « ✓ Valider les paroles » | badge « À relire » ; boutons « Répondre pour les modifier » et « ✓ Création dans 12 h » |
| `snippets/act-visual-deliver.liquid` (acte IV) | bouton « Offrir par email » | bouton « Envoi le jour J » (l’envoi cadeau se règle à la commande ; il n’y a pas de bouton « Offrir par email » sur la page en V1) |

### Autres pages

| Fichier | Endroit | Avant | Après |
|---|---|---|---|
| `sections/main-product.liquid` (fiche produit, `product.json` utilise ces valeurs) | garanties 1 et 2 | Paroles validées avant la création · Livrée en 48 h après validation | Paroles à relire avant la création · Livrée en 48 h après la commande |
| `sections/header.liquid` | valeur par défaut de la note du menu mobile | Livrée en 48 h · paroles validées avant la création | Livrée en 48 h · paroles à relire avant la création (le texte affiché vient de `header-group.json`, voir §4) |
| `locales/fr.default.json` | `customer.login.text` (page de connexion, anciens comptes) | Retrouvez vos commandes, vos paroles à valider et vos créations. | Retrouvez vos commandes et suivez leur livraison. |
| `locales/fr.default.json` | `customer.register.text` (page de création de compte) | Pour suivre vos commandes et retrouver vos créations au même endroit. | Pour retrouver vos commandes et suivre leur livraison. (le compte montre les commandes et leur statut d’exécution, pas les créations) |
| `locales/fr.default.json` | `products.product.reassurance.*` (non utilisées par le thème, gardées cohérentes) | Paroles validées avant la création · Livrée en 48 h après validation | Paroles à relire avant la création · Livrée en 48 h après la commande |
| `config/settings_data.json` | description Google de l’accueil | … Paroles validées avant la création, livrée en 48 h. | … Paroles à relire avant la création, livrée en 48 h. |
| `sections/how-it-works.liquid` | libellé du choix d’illustration (éditeur) | Paroles à valider (acte II) | Paroles à relire (acte II) |

## 6. Points ouverts, à trancher par la personne (non modifiés)

1. **FAQ 7 « Et si je change d’avis après la commande ? »** (texte sur le droit de rétractation, **non réécrit**) :
   sa dernière phrase « En contrepartie, rien n’est composé avant que vous ayez validé les paroles, deux allers-retours sont inclus… »
   ne décrit plus le process (validation tacite ; en express, la création démarre tout de suite). Ce n’est pas un avis juridique, seulement un écart avec les faits.
   **À trancher avant la mise en ligne.** Formulation qui colle aux faits, si la personne la veut (question fermée au chargement : la page ne bouge pas) :
   « En contrepartie, les paroles vous sont envoyées par email et vous avez 12 h pour demander un changement avant la création (en express, elle démarre tout de suite), deux allers-retours sont inclus et une retouche après livraison est offerte. »
   À changer à 2 endroits : `templates/index.json` (`question_7`) et le modèle de `sections/faq.liquid`.
2. **FAQ 4 « Faut-il envoyer une photo pour le pack Premium ? »** : « vous recevez un lien sécurisé pour l’envoyer ». Aucun outil n’est défini
   pour ce lien (process-apres-achat.md §5, « à trancher ») ; la même phrase est dans le questionnaire (`premium_photo_note`). À réécrire quand le moyen d’envoi sera choisi.
3. **Date limite de Noël** : la FAQ 1 disait « Tout est numérique : vous pouvez commander jusqu’au 24 décembre ». La phrase est retirée
   (place, et elle ne collait plus au délai de 48 h). Avec la règle du questionnaire (envoi programmé au plus tôt 48 h après la commande, 24 h avec Express),
   un cadeau envoyé le 25 décembre à 8 h demande une commande **au plus tard le 23 décembre à 8 h**, ou **le 24 décembre à 8 h avec Express**.
   Si la personne veut une date limite, la remettre ailleurs (bandeau, FAQ dédiée) : dans la FAQ 1 elle ajoute une ligne.
4. **Case de renonciation du panier** (`main-cart.liquid`) : inchangée, elle ne contredit pas le process.
5. **Express : « après paiement » (offres) / « après la commande » (questionnaire, fiche produit, email E2 express)**. Même sens (le paiement se fait à la commande).
   « après la commande » ou « après commande » dans la carte Express ajoute une ligne (mesuré : 320 px en EUR et USD, 340 px en CHF) : le site garde donc « après paiement ».
   Pour un texte identique partout, c’est le questionnaire (autre zone, réglage `express_text` de `order-quiz.liquid`) qui peut passer à « Livrée en 24 h après paiement ».
6. **Fiche produit des options** (déjà présent avant ce lot) : les garanties de la fiche produit sont les mêmes pour tous les produits (« Livrée en 48 h après la commande »),
   y compris si quelqu’un ouvre l’option Express comme un produit. Le plus simple est de ne pas rendre les options visibles seules (réglage boutique, hors thème).

## 7. Vérifications faites (hors ligne, objets Shopify simulés, 01/10 vers 21 h)

- `theme check --fail-level error` : **0 erreur** ; 12 avertissements `RemoteAsset`, déjà présents avant.
- Schémas : mêmes identifiants qu’avant dans les 8 sections, 33 réglages au plus par section, aucun libellé de plus de 70 caractères ; JSON valides.
- Géométrie (20 largeurs de 1440 à 320 px, chaque page chargée à chaque largeur ; 21 pages : accueil EUR, CHF, USD, Black Friday EUR/CHF/USD, sans produits ;
  fiche produit EUR/CHF/USD/promo ; panier EUR et CHF promo ; compte ; commande ; connexion ; inscription ; activation ; mot de passe ; adresses ; recherche) :
  par rapport à la boutique actuelle, **aucune section ne grandit, nulle part** ; aucun débordement horizontal ; aucun texte coupé (objet de la maquette d’email compris : 199 px, pas de « … »).
  Seules différences : une ligne **en moins** par endroit : FAQ 1 (1200, 480, 320 px ; aussi 1024 et 360 px en CHF, 600 px en USD), offres (360 et 340 px ; 480 et 340 px en promo),
  Offrir (480 et 340 px), acte II (340 px), connexion (480 et 414 px), inscription (540, 480 et 320 px). À 1440 et 375 px (largeurs de la maquette), aucune hauteur ne change.
- Parité avec la maquette `mockups/rideau/` (1440 et 375 px) : **toutes les hauteurs de section identiques** ; en-tête, démos, avis **0 pixel d’écart** ;
  les sections dont le texte change gardent exactement leur taille (seuls les pixels des textes diffèrent, la maquette ayant encore les anciens textes) ;
  le pied de page diffère déjà avant ce lot (sélecteur de pays).
- Lisibilité (méthode d’`audit.py`, accueil EUR/CHF/USD/promo, fiche produit, panier, connexion, inscription, 375 et 1440 px) : **aucune nouvelle alerte** ;
  les 9 alertes restantes existaient déjà avant (avatars des avis, « e » en exposant, surtitre « Rappel », etc.).
- Typographie des nouvelles chaînes : apostrophes typographiques, espaces insécables avant « : ? ! » et dans « 12 h », « 48 h », « 24 h ».
- Recherche dans le texte rendu : plus aucun « valid… », « Proofer », « Filemonk », « vos créations », « avant de composer », « envoyé un cadeau », « d’un clic »,
  sauf la FAQ 7 (§6, point 1) et la note du menu mobile tant que `header-group.json` (§4) n’est pas envoyé. (« Valider » du sélecteur de pays
  et « Valider et payer » du questionnaire sont des boutons, sans rapport avec les paroles.)
- Boutique (lecture seule, 01/10 vers 21 h) : les 15 fichiers ont encore le md5 de la colonne « md5 boutique ». Rien n’a été envoyé.

Outils et rendus : `…/scratchpad/textes-fix/` (`apply_fix.py`, `renderall.sh`, `geo.py`, `grow.py`, `geocmp.py`, `parity.py`, `audit_all.py`, `schema_check.py`).

## 8. Corrections après la vérification adverse (01/10, vers 21 h)

| # | Défaut signalé | Suite donnée |
|---|---|---|
| 1 | Menu mobile « paroles validées » : `header-group.json` absent de l’ordre d’envoi | **Corrigé** : les 2 copies hors zone sont dans le lot 1 (§2, §3, §4). |
| 2 | FAQ 7 « rien n’est composé avant que vous ayez validé les paroles » | **Non réécrit** (texte juridique) : reste à trancher par la personne, proposition revue pour l’express (§6, point 1). |
| 3 | FAQ 1 : « depuis la nouvelle version » sous-estime le délai de 12 h | **Corrigé** : « depuis la version relue en cas de changement » (le script compte 48 h après la fin de la relecture de la nouvelle version). |
| 4 | Inscription : « retrouver vos créations au même endroit » | **Corrigé** : « Pour retrouver vos commandes et suivre leur livraison. » |
| 5 | Objet de l’email cadeau cité : celui de Mechanic (plan B) | **Corrigé côté site** : « Mamie Jo t’a préparé une surprise » (introduction, objet et titre de la maquette d’email) = email Resend réel. Le « +1 px » mesuré venait du cadre de l’email tourné de 4° (boîte englobante plus large), pas d’une ligne en plus. |
| 6 | « D’un clic, son merci arrive par email. » promet trop | **Corrigé** : « Un bouton lui permet de vous écrire. » |
| 7 | « paroles à relire avant de composer » (sujet ambigu, écart avec le reste) | **Corrigé** : « avant la création » (accueil ×2, valeurs par défaut des offres ×3). |
| 8 | Express « après paiement » / « après la commande » | **Gardé** : « après la commande » ou « après commande » ajoute une ligne dans la carte Express ; à aligner côté questionnaire (§6, point 5). |
| 9 | « sans relecture » ambigu (en express, les paroles arrivent quand même) | **Corrigé** : « sans attente » (plus court, aucune ligne en plus possible). |
| 10 | Acte IV : bouton « Envoi le jour J » absent de la vraie page | **Non modifié (faux défaut)** : dessin décoratif masqué aux lecteurs d’écran, qui dit un fait vrai (l’email cadeau part le jour choisi). « Copier le lien » ferait doublon avec le bouton WhatsApp et demanderait une autre icône (changement de dessin). |
| 11 | FAQ 2 plus longue une fois ouverte ; date de Noël du rapport ; fiche produit des options | FAQ 2 : sans effet au repos, texte exact (l’email demande « Le prénom sera chanté … C’est bien ça ? »), gardé. Date de Noël : **corrigée** dans ce fichier (§6, point 3). Fiche produit des options : déjà présent avant, noté (§6, point 6). |
