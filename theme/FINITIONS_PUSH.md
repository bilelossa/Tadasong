# Finitions du 01/10/2026 (soir) : fichiers à envoyer sur le thème non publié

Thème : `tadasong-theme-rideau` (`gid://shopify/OnlineStoreTheme/210883576199`, **non publié**).
**Rien n’a été envoyé** : aucune mutation Shopify. Les « md5 boutique » ci-dessous ont été **relus dans la boutique à 23 h 50** (lecture seule, tous les fichiers du thème). C’est la session principale qui envoie, avec l’accord de la personne.

Ce fichier **remplace**, pour l’envoi, `TEXTES_PUSH.md` et la zone quiz de `CADEAU_PUSH.md` (périmés) : il liste **tout ce qui reste à envoyer**, sauf l’espace paroles en construction (`sections/lyrics-review.liquid`, `templates/page.paroles.json`, `assets/paroles.*`), qui aura sa propre liste. Ne pas utiliser non plus les fichiers préparés dans `…/scratchpad/completude/envoi/` : ils sont antérieurs à ces finitions.

**Attention, la boutique a bougé depuis 21 h 20** : les lots « textes » et « questionnaire » (anciens textes « paroles à relire ») ont été envoyés entre 21 h 40 et 22 h 05. Conséquence : `snippets/act-visual-lyrics.liquid` et `sections/finale.liquid` sont **maintenant différents** de la boutique (elle affiche « À relire / Création dans 12 h » et « Vous relisez les paroles ») et **doivent être envoyés** ; à l’inverse, `assets/quiz.css`, `snippets/act-visual-deliver.liquid` et `sections/gift.liquid` sont déjà identiques et sortent de la liste.

## Ce qui change (décisions de la personne, 01/10 au soir)

1. **Message principal partout** : le client reçoit ses paroles par email et les **valide en un clic** (ou demande une retouche). La règle des 12 h reste, en 2e phrase : « Sans nouvelles sous 12 h, nous lançons la création » (« on lance » dans l’acte II, où « nous lançons » ajoute une ligne à 320 px). Express : création lancée tout de suite, répondre vite en cas d’erreur (texte déjà en place dans le questionnaire). La fin « pour tenir le délai de 48 h » ne tient nulle part sans ajouter une ligne (mesuré : acte II, FAQ 1, questionnaire).
2. **Express** : « Livrée en 24 h après paiement » dans le questionnaire comme sur l’accueil.
3. **Photo du Premium** : plus de « lien sécurisé » ; la photo s’envoie en réponse à l’email des paroles.
4. **Avis d’exemple** : la section « Avis » est masquée (nouvelle case « Afficher la section », décochée par défaut) ; la mention « Exemples d’avis — maquette » est retirée. **4 bis (ajout, à confirmer par la personne)** : la preuve sociale d’exemple du haut de l’accueil (« 4,9/5 · plus de 1 200 chansons offertes », étiquette « chiffres d’exemple ») est masquée elle aussi (texte vidé ; à remplir plus tard avec de vrais chiffres : Hero → Preuve sociale).
5. **Pied de page** : note « Maquette « Lever de rideau » · … liens factices » retirée ; Instagram, TikTok et Facebook ne s’affichent qu’avec une vraie adresse web (`https://…` ou `http://…` ; « instagram.com/… » est complété en `https://`) : jamais `#`, `javascript:`, `data:`… ; `@tadasong.fr` seulement à côté d’au moins un lien.
6. **Page Contact** : nouveau modèle `templates/page.contact.json` + section `sections/main-contact.liquid` (formulaire Shopify natif, adresse `bonjour@tadasong.com` en clair, réponse sous 24 h). La page Shopify « contact » utilise déjà le suffixe `contact` : elle prendra ce modèle dès l’envoi.
7. **Page cadeau** : accord avec la signature (« Mamie & Papi t’ont envoyé un cadeau », « Nous t’avons envoyé un cadeau ») ; voir §4.
8. **CGV / Mentions légales** : liens laissés tels quels ; aucun texte juridique écrit ; FAQ 7 non modifiée (contradictions listées au §6).

## 1. Juste avant l’envoi : relire les md5 de la boutique (lecture seule)

```graphql
query {
  theme(id: "gid://shopify/OnlineStoreTheme/210883576199") {
    files(first: 50, filenames: ["assets/quiz.js", "assets/templates.css", "snippets/act-visual-lyrics.liquid", "sections/faq.liquid", "sections/finale.liquid", "sections/footer.liquid", "sections/gift-reveal.liquid", "sections/header.liquid", "sections/hero.liquid", "sections/how-it-works.liquid", "sections/main-contact.liquid", "sections/main-product.liquid", "sections/offers.liquid", "sections/order-quiz.liquid", "sections/reviews.liquid", "locales/fr.default.json", "config/settings_schema.json", "sections/header-group.json", "sections/footer-group.json", "config/settings_data.json", "templates/index.json", "templates/page.creer.json", "templates/page.contact.json"]) {
      nodes { filename checksumMd5 updatedAt }
    }
  }
}
```

Si un md5 diffère de la colonne « md5 boutique (23 h 50) », quelqu’un a changé le fichier depuis (éditeur de thème ou autre envoi) : regarder la différence avant d’écraser. **Surtout** `sections/footer-group.json`, `sections/header-group.json`, `config/settings_data.json` et les `templates/*.json`, qui gardent les choix faits dans l’éditeur.

**Cas particulier de `config/settings_data.json`** : Shopify ajoute son commentaire « auto-generated » en tête de ce fichier et calcule son propre md5. Le md5 lu (`203c4eac…`) ne correspond donc à aucun fichier local, alors que le contenu (commentaire retiré) est **exactement** le fichier local `cb4f31b6…` (vérifié à 23 h 50). Après l’envoi, comparer le **contenu** de ce fichier, pas son md5.

## 2. Les fichiers, dans l’ordre d’envoi (23 fichiers)

« Origine » : F = finitions de ce soir (dont les corrections de 23 h 30, §2 bis) ; T = textes « valider » qui remplacent les textes « relire » envoyés à 21 h 50 ; Q = questionnaire.

| Lot | Fichier | Origine | md5 boutique (23 h 50) | **md5 à envoyer** |
|---|---|---|---|---|
| 1 | `assets/quiz.js` | Q + F | `18e6f1eeb4c438157f7eca5c8a2bb90b` | `ac344777a9920390ba063962f3c8e0be` |
| 1 | `assets/templates.css` | F | `ec99b4864e64e6403985e95ad3f41182` | `931f85ac52b2a80399f1bf6d8851d5a0` |
| 2 | `snippets/act-visual-lyrics.liquid` | T (**à envoyer**, la boutique a « À relire ») | `0a96712a1d2e7296d4dd7720fa577023` | `5ce938f2485e5606ca4b86da1f0e53f6` |
| 3 | `sections/faq.liquid` | T + F | `68357ccdd797c63783d76d76a45b9bee` | `68406e4e8770017fa39f933406264b16` |
| 3 | `sections/finale.liquid` | T (**à envoyer**, la boutique a « Vous relisez ») | `331dacf6da011b166f7d85cf79bf242d` | `f1bc4dbbe3622e00317a28a53cf4594c` |
| 3 | `sections/footer.liquid` | F | `25dd0027918805ddca79c217578c981a` | `b9cf484d1793fc377c3799e95330fa57` |
| 3 | `sections/gift-reveal.liquid` | F | `d1c5f75e9417b2c97e205179a2b5a166` | `16829db4b89138314320dcf6e0fb06d8` |
| 3 | `sections/header.liquid` | T + F | `0dc4859b2ba8d31da76fabe97b5a619f` | `c6ff72f843b7e34964e453cd3db8ccc0` |
| 3 | `sections/hero.liquid` | T + F | `178d80f05ce0c9bdf89e09fe43c0a91e` | `8e7d3aad07452547ef0d61bb709a5c01` |
| 3 | `sections/how-it-works.liquid` | T + F | `977671dad012c8008db7f63bca6327f2` | `fac9fd553c187051f63c0e243d5224f0` |
| 3 | `sections/main-contact.liquid` | F (**nouveau**) | absent | `f85934f7bb6e2a83efb6afecfc37c7f4` |
| 3 | `sections/main-product.liquid` | T + F | `e38c1361d64dac979894fdae0cbc67c1` | `f867b5ecf249853b1c04b00c527e7121` |
| 3 | `sections/offers.liquid` | T + F | `ce278becfcf7fa313f4211fcbaeb70d7` | `49bc715bcf1239de82009f015b180bf9` |
| 3 | `sections/order-quiz.liquid` | Q + F | `9d46c5e8d94b0030c66df2dd01898754` | `c1c240a3d0f8f22ec33c245185ff6bea` |
| 3 | `sections/reviews.liquid` | F | `e0cba613d42f53f4ec6a97abf951ab90` | `74071ba35f051cb8ad3c3800f1310056` |
| 3 | `locales/fr.default.json` | T + F | `2432c6f42dd416da266d1c61c5c38719` | `25a693742ae9fff62e65e384bd8f5d0d` |
| 3 | `config/settings_schema.json` | T + F | `aba7ea9585f507236931338c2cc46c23` | `21a1bc23d4ee37a535d47add43ea0c6c` |
| 4 | `sections/header-group.json` | T (seul `menu_note` change : « à relire » → « à valider ») | `ba51e0f0a83bac19d00235cc2a7451b1` | `af5ae2e8d5ca25383f8f3950d2dca840` |
| 4 | `sections/footer-group.json` | F | `9e3bdca1321bb7129f66b613520477e9` | `89c255d8bfb3a9fe81520d1df4a534d3` |
| 5 | `config/settings_data.json` (**hors zone**, copie §3) | T | `203c4eacbf704bc09a0ada4d55f69af9` (= contenu local `cb4f31b6…`) | `2c18cffe1a37b85f209e46d34f3aeb80` |
| 6 | `templates/index.json` | T + F | `d84c149f3bc07d24aa25c77d8966f09f` | `d69d09a582d40879603f55c067298fce` |
| 6 | `templates/page.creer.json` | Q + F | `db55e1b5f3e4db061fdd52b68aca5d19` | `0a87eb063cf19a486f45c18f3f2aaa5c` |
| 6 | `templates/page.contact.json` | F (**nouveau**) | absent | `e296969a42383710456eb7b792b8a4cf` |

**Ne plus envoyer** (déjà identiques à la boutique à 23 h 50) : `assets/quiz.css` (`a78c89d7…`), `snippets/act-visual-deliver.liquid` (`b429d8b7…`), `sections/gift.liquid` (`ae7c2799…`). Tous les autres fichiers du thème (96 dans la boutique) sont identiques au dossier local, hors espace paroles.

**Ordre** : lot 1 (assets) → lot 2 (snippets) → lot 3 (sections, locales, schéma des réglages) → lot 4 (groupes de sections) → lot 5 (`settings_data.json`) → lot 6 (templates) **en dernier**. Un seul `themeFilesUpsert` par lot, ou un seul pour tout dans cet ordre.
Raisons : `quiz.js` attend les repères de `order-quiz.liquid` ; `index.json` contient le réglage `show` de la section Avis (lot 3) ; `page.contact.json` appelle la section `main-contact` (lot 3).
Après l’envoi, relire `checksumMd5` : il doit être égal à la colonne « md5 à envoyer » (sauf `settings_data.json`, voir §1).

## 2 bis. Corrections après la vérification (01/10, 23 h 30)

| Point du vérificateur | Verdict | Ce qui a été fait |
|---|---|---|
| M1 : FAQ 4 ouverte, une ligne de plus à 1280/1440/414 px | confirmé | « Après l’achat, envoyez-la **en réponse à l’email des paroles**, en confirmant… » (`index.json` `question_4` + défaut de `faq.liquid`). Même nombre de lignes que la maquette sur 11 largeurs (320 → 1440). |
| M2 : FAQ 1, « Express sans attente » disparu | confirmé | « Livraison en **48 h**. Paroles par email : validez-les en un clic ou demandez une retouche (48 h depuis la version validée). Sans nouvelles sous 12 h, nous lançons la création. Express **24 h** sans attente : +[prix_express]. » La section FAQ retrouve exactement la hauteur d’avant les finitions à 340/390/600 px (où la version de 22 h perdait une ligne) ; ailleurs, rien ne bouge. |
| M3 : accord de la page cadeau | confirmé | Nouvelle règle (§4, page cadeau), testée sur 46 signatures. L’email cadeau (`pipeline/email_resend.py`) est **hors zone** : non modifié ; règle identique prête dans `…/scratchpad/finitions-fix/hors-zone/accord_email_propose.py` (0 écart avec la page sur 43 signatures). |
| M4 : emails pas alignés | confirmé, **hors zone** | Listé au §6. |
| B1 : phrase des 12 h pas « discrète » | en partie faux positif | Elle est en 2e phrase, après la validation en un clic, sans gras. « nous lançons » mis dans la FAQ 1 (comme le questionnaire et l’email) ; l’acte II garde « on lance » (sinon une ligne de plus à 320 px). « pour tenir le délai de 48 h » ne tient nulle part sans ajouter de ligne. |
| B2 : « Un cadeau de Les parents de Léo » | confirmé | Corrigé (§4, page cadeau) : « des parents de Léo », « de tes cousins », « du club de foot », « de l’équipe… ». |
| B3 : contact, focus et n° de commande | confirmé | Le message (réussite ou erreurs) reçoit le focus après le chargement (testé : focus sur le message, visible à l’écran à 375 et 1440 px, avec ou sans `#ContactForm`) ; le n° de commande est gardé après une erreur (mémoire de l’onglet, effacée après réussite). Pas de contour de focus sur le message (non cliquable). |
| B4 : « après paiement » / « après votre commande » | confirmé, **hors zone** | Listé au §6. |
| B5 : « en un clic » dépend de l’espace paroles | point ouvert | §6. |
| B6 : acte II « avant toute composition » faux avec Express | en partie faux positif | Les paroles partent toujours **avant** la composition, Express compris (Express lance la création sans attendre la validation, mais après l’envoi des paroles). La vraie contradiction est la FAQ 7 « rien n’est composé avant que vous ayez validé » : ajoutée au §6. Texte de l’acte II inchangé (= maquette). |
| B7 : réseaux sociaux acceptent `javascript:` | confirmé | Filtre dans `footer.liquid` (le type de réglage reste « texte » : passer en « url » aurait pu faire refuser l’envoi tant que la boutique garde `#` dans `footer-group.json`). |
| Ajout 4 bis (preuve sociale du hero masquée) | à confirmer par la personne | Gardé. |

## 3. Le fichier hors zone : `config/settings_data.json`

Non modifié dans `theme/` (hors zone). Copie corrigée (un seul texte changé, JSON valide, faite à partir du fichier local `cb4f31b6…`, dont le contenu est celui de la boutique à 23 h 50) :
`/private/tmp/claude-501/-Users-bilelsayy-Library-Application-Support-Claude-scratch-workspaces-1827320e-e86f-49dc-ac19-e0d900116386-fea240bf-067e-4de9-9da0-029f9e2aafdd-scratch-2026-09-29-885d0e/5ad0a9ad-803b-4a51-8f87-99d858c8569c/scratchpad/finitions/hors-zone/config/settings_data.json` (md5 `2c18cffe1a37b85f209e46d34f3aeb80`).
Description Google de l’accueil (et de toutes les pages sans description) : « … Paroles à relire avant la création, livrée en 48 h. » → « … Paroles **à valider** avant la création, livrée en 48 h. »
La copier dans `theme/config/` juste avant l’envoi. Si le contenu de la boutique a changé d’ici là (éditeur), fusionner : seule la clé `home_description` change.

## 4. Avant / après de chaque texte

Espaces insécables avant « : ? ! » et dans « 12 h », « 48 h », « 24 h », « 30 jours » ; apostrophes typographiques. « Avant » = textes « relire » (ceux qui sont dans la boutique depuis 21 h 50) ; entre parenthèses, la maquette quand le nouveau texte la retrouve.

### Accueil (`templates/index.json` = ce qui s’affiche ; même texte dans la valeur par défaut de la section)

| Endroit | Avant | Après |
|---|---|---|
| Hero, sous-titre | … Vous relisez les paroles avant la création, puis tout est livré en 48 h. | … Vous **validez** les paroles avant la création, puis tout est livré en 48 h. (= maquette) |
| Hero, programme, étape II | Vous relisez les paroles · avant création | Vous validez les paroles · avant création (= maquette) |
| Hero, preuve sociale (4 bis) | ★★★★★ 4,9/5 · plus de 1 200 chansons offertes · « chiffres d’exemple » | masquée (texte et étiquette vidés) |
| Comment ça marche, introduction | Vous racontez, nous écrivons, vous relisez. Un mot à changer ? Répondez à notre email dans les 12 h. | Vous racontez, nous écrivons, vous validez en un clic. Un mot à changer ? Demandez une retouche. |
| Acte II, titre | Relisez les paroles | Validez les paroles (= maquette) |
| Acte II, texte | Vous recevez les paroles par email avant toute composition. Un mot à changer, un surnom à ajouter ? Répondez sous 12 h, sinon on lance la création. Prénom mal prononcé à la fin ? On corrige gratuitement. | Vous recevez les paroles par email avant toute composition : validez-les en un clic, ou demandez une retouche. Sans nouvelles sous 12 h, on lance la création. Prénom mal prononcé ? On corrige gratuitement. |
| Acte II, point 1 | 12 h pour faire changer un mot | Un clic pour valider vos paroles |
| Acte II, illustration (`act-visual-lyrics`) | badge « À relire » ; boutons « Répondre pour les modifier » / « ✓ Création dans 12 h » | « À valider » ; « Demander une modification » / « ✓ Valider les paroles » (= maquette) |
| Offres, introduction (et pendant une promotion) | … paroles à relire avant la création … | … paroles **à valider** avant la création … |
| Pack Chanson, 4e point | Paroles à relire avant la création | Paroles à valider avant la création |
| Option Express | Livrée en 24 h après paiement | inchangé (même texte que le questionnaire désormais) |
| Avis (section) | « Exemples d’avis — maquette… » + 3 avis d’exemple | **section masquée** (`show: false`) ; les 3 avis restent dans l’éditeur, chacun avec son étiquette « Exemple » |
| FAQ 1 (ouverte au chargement) | Les paroles arrivent par email : **12 h** pour demander un changement, sinon on lance la création. Livraison en **48 h**, depuis la version relue en cas de changement. Pressé ? Express **24 h** à +[prix_express], sans attente. | Livraison en **48 h**. Paroles par email : validez-les en un clic ou demandez une retouche (48 h depuis la version validée). Sans nouvelles sous 12 h, nous lançons la création. Express **24 h** sans attente : +[prix_express]. |
| FAQ 4 (photo Premium) | C’est facultatif. Après l’achat, vous recevez un lien sécurisé pour l’envoyer, en confirmant… | C’est facultatif. Après l’achat, envoyez-la en réponse à l’email des paroles, en confirmant… (suite inchangée) |
| FAQ 7 | — | **non modifiée** (texte juridique, voir §6) |
| Finale | Racontez-nous son histoire en quelques minutes. Vous relisez les paroles, on s’occupe du reste : … | … Vous **validez** les paroles, on s’occupe du reste : … (= maquette) |

### Autres pages et réglages

| Fichier | Endroit | Avant | Après |
|---|---|---|---|
| `sections/header-group.json` (+ défaut de `header.liquid`) | note sous le bouton du menu mobile (toutes les pages) | Livrée en 48 h · paroles à relire avant la création | Livrée en 48 h · paroles à valider avant la création |
| `sections/main-product.liquid`, `locales/fr.default.json` | fiche produit, garantie 1 | Paroles à relire avant la création | Paroles à valider avant la création |
| `config/settings_schema.json` | description Google par défaut | … Paroles à relire avant la création … | … Paroles à valider avant la création … |
| `config/settings_data.json` (hors zone, §3) | description Google réelle | … Paroles à relire avant la création … | … Paroles à valider avant la création … |
| `sections/how-it-works.liquid` | libellé d’éditeur de l’illustration | Paroles à relire (acte II) | Paroles à valider (acte II) |
| `sections/footer-group.json` | bas de page | Maquette « Lever de rideau » · enfants des démos fictifs · liens factices | (vide : masquée) |
| `sections/footer-group.json` | Instagram, TikTok, Facebook | `#` (liens factices affichés) | vides : la ligne « Instagram TikTok Facebook @tadasong.fr » disparaît tant qu’aucune adresse n’est renseignée |
| `sections/footer.liquid` | logique | lien affiché dès que le champ n’est pas vide | lien affiché seulement avec `https://…` ou `http://…` (« instagram.com/… » complété en `https://`) ; `#`, `/…`, `javascript:`, `data:`, « @tadasong » seul : masqué ; `@…` seulement avec au moins un lien |
| `sections/reviews.liquid` | schéma | avertissement « Exemples d’avis — maquette… » | case « Afficher la section (seulement avec de vrais avis clients) », **décochée par défaut** ; dans l’éditeur, un encadré rappelle que la section est masquée |
| `sections/hero.liquid` | schéma « Preuve sociale » | défauts « 4,9/5 · … » et « chiffres d’exemple » | pas de défaut ; note « N’y mettez que de vrais chiffres » |

### Questionnaire (`sections/order-quiz.liquid`, `templates/page.creer.json`, `assets/quiz.js`) : inchangé depuis 22 h 40

| Endroit | Avant | Après |
|---|---|---|
| Note sous le titre | Vos paroles par email pour relecture · Livraison en 48 h | Vos paroles à valider en un clic · Livraison en 48 h |
| Étape 1, introduction | Chaque pack comprend vos paroles par email pour relecture et une page cadeau. | Chaque pack comprend vos paroles à valider en un clic et une page cadeau. |
| Étape 1, note photo du Premium | Photo facultative : vous l’envoyez après l’achat, via un lien sécurisé. … | Photo facultative : envoyez-la en réponse à l’email de vos paroles. … |
| Étape 3, introduction | Dans les deux cas, vos paroles vous sont envoyées par email pour relecture. | Dans les deux cas, vous recevez vos paroles par email, à valider en un clic. |
| Étape 4, personnages et marques (typographie) | … nous l'évoquerons … "une princesse …" | … nous l’évoquerons … « une princesse … » |
| Étape 6, option Express | Livrée en 24 h après la commande | Livrée en 24 h après paiement |
| Étape 7, note (sans Express) | Vous recevrez vos paroles par email : vous aurez 12 h pour nous demander un changement. Sans réponse, nous lançons la création. | Vos paroles arrivent par email : validez-les en un clic, ou demandez une retouche. Sans nouvelles sous 12 h, nous lançons la création. |
| Étape 7, note (avec Express) | Express : … la création est lancée tout de suite. En cas d’erreur, répondez vite à cet email. | inchangée (espace insécable avant « : » seulement) |
| Colonne de droite, point 1 | Vos paroles par email pour relecture | Vos paroles à valider en un clic |
| Ligne de commande « Photo » (Premium, panier et commande) | Facultative, à envoyer après l’achat via un lien sécurisé | Facultative, à envoyer en réponse à l’email des paroles |

### Page cadeau (`sections/gift-reveal.liquid`)

Règle de l’accord (le verbe après la signature) : **pluriel** si la signature commence par Les, Tes, Mes, Nos, Vos, Ses, Leurs, Tous ou Toutes ; contient « et », « & », « + » ou « / » ; a une virgule suivie d’un nom (« Léa, Tom ») ; ou contient deux mots de famille différents (« Papi Mamie »). Une virgule devant ton, ta, son, sa, mon, ma, votre, notre, leur, le, la, l’, qui décrit la même personne (« Marc, ton parrain » : singulier). « Nous… » : « t’avons ». Sur une vraie page, le métachamp `tadasong.signature_pluriel` (true / false), s’il existe, force le choix.
Autres corrections liées à la signature (B2) : au milieu d’une phrase, l’article de tête passe en minuscule et « de les / de le » devient « des / du » ; dans les textes écrits au nom de l’enfant (message WhatsApp, email de remerciement), « ta / ton / tes » devient « ma / mon / mes ». En tête de texte (étiquette), première lettre en majuscule.

| Signature | Avant (boutique) | Après |
|---|---|---|
| Mamie Jo, Tata Inès, Émilie, Hugo, Bernadette, anonyme… (24 cas sur 46) | — | **page identique octet pour octet** |
| Mamie & Papi, Papa et Maman, Léa, Tom et Zoé, Mamie+Papi, Papa / Maman | « t’a envoyé », « que … m’a offerte » | « **t’ont** envoyé », « que … **m’ont** offerte » |
| Papi Mamie, Papa Maman, Tous tes copains | « t’a » | « t’ont » |
| Marc, ton parrain / Mamie, qui t’aime / Mamie Jo, ta mamie | « t’ont » (à tort, à 22 h) | « t’a » |
| Les parents de Léo | « Un cadeau de Les parents de Léo », « Le mot de Les parents… », « Remercier Les parents… » | « Un cadeau **des** parents de Léo », « Le mot des parents de Léo », « Remercier les parents de Léo », « Merci les parents de Léo ! » |
| Tes cousins / Ta marraine | « Un cadeau de Tes cousins », WhatsApp « que Tes cousins m’ont offerte », email « Merci Tes cousins ! » | « Un cadeau de tes cousins », WhatsApp « que **mes** cousins m’ont offerte », email « Merci **mes** cousins ! » |
| Le club de foot / La famille Martin / L’équipe des Lutins / Un ami | « Un cadeau de Le club… », « d’Un ami » | « Un cadeau **du** club de foot », « de la famille Martin », « de l’équipe des Lutins », « d’un ami » |
| toute la classe des Hiboux (tapé en minuscule) | étiquette « toute la classe… t’a envoyé » | « **Toute** la classe des Hiboux t’a envoyé un cadeau » |
| Nous / Nous deux / Nous, tes parents | « Nous t’a envoyé », « Un cadeau de Nous », « Remercier Nous », « que Nous m’a offerte » | « Nous **t’avons** envoyé un cadeau » (« Nous, tes parents, t’avons… »), surtitre « Un cadeau pour Zoé-Lou », titre « Un petit mot pour toi », bouton « Remercier », email « Merci ! … », WhatsApp « qu’on m’a offerte » |
| Toute la bande, Toute la classe des Hiboux | singulier | singulier (nom collectif) |

L’étiquette garde son texte « {de} t’a envoyé un cadeau » (l’email cadeau dit « t’a préparé une surprise » : pour aligner, changer le réglage « Étiquette : phrase » dans l’éditeur). Démo (réglages de la section) : identique pour « Mamie Jo », « Mamie & Papi », vide, « Adam ».

### Page Contact (`sections/main-contact.liquid`, `templates/page.contact.json`)

Bandeau « Une question ? / Contact / Une idée, une question, un souci avec une commande : écrivez-nous. » ; texte de la page Shopify au-dessus du formulaire s’il y en a un ; champs « Votre prénom et nom », « Votre adresse email * », « Numéro de commande (facultatif) » (aide : « Par exemple #1001 : il figure dans l’email de confirmation. »), « Votre message * » ; « * Champs obligatoires. Votre adresse sert uniquement à vous répondre. » ; bouton « Envoyer le message ».
Après l’envoi : « Merci, votre message est bien parti. Nous vous répondons par email sous 24 h. » ; en cas d’erreur : « Le message n’est pas parti. Vérifiez ces champs : » + la liste de Shopify, champs en erreur marqués (`aria-invalid`). **Le message reçoit le focus** (lu tout de suite par un lecteur d’écran) et le n° de commande tapé est **gardé** après une erreur.
Sous le formulaire : « Vous préférez l’email ? Écrivez-nous à bonjour@tadasong.com » ; « Une vraie personne vous répond sous 24 h. » ; « Une question sur vos paroles ? Répondez simplement à l’email qui vous les a envoyées. » Tous les textes se modifient dans l’éditeur (15 réglages).
À vérifier par la personne : les messages partent à l’**adresse de contact de la boutique** (Paramètres → Coordonnées de la boutique) : elle doit être `bonjour@tadasong.com`.

## 5. Vérifications faites (hors ligne, objets Shopify simulés, polices réelles)

- **theme check** sur `theme/` : **0 erreur**, 12 avertissements `RemoteAsset` (les mêmes qu’avant). Schémas : aucun libellé > 70 caractères ; tous les JSON valides.
- **Accueil** (EUR, CHF, Black Friday ; 11 largeurs de 320 à 1440 px, FAQ fermées et toutes ouvertes), par rapport au dossier de 22 h 40 : seuls changent les textes de la FAQ 1 et de la FAQ 4. La section FAQ retrouve **exactement** la hauteur d’avant les finitions à 340, 390 et 600 px (EUR) ; FAQ 4 ouverte = nombre de lignes de la maquette sur toutes les largeurs. Aucun débordement, aucun texte coupé.
- **Parité avec la maquette** (320, 375, 1440 px) : en-tête, démos, actes, offres, offrir, FAQ, finale à la même hauteur que la maquette (FAQ à 320 px : une ligne de moins, comme avant) ; écarts = éléments retirés (avis, preuve sociale du hero sur mobile, pied de page).
- **Fiche produit, panier, questionnaire, page simple** : rendus **identiques octet pour octet** à 22 h 40 (le questionnaire n’a pas été retouché ; tests de 22 h 40 toujours valables : parcours a à e, clavier, Express + cadeau EUR/CHF/USD, 0 échec).
- **Contact** : faux serveur (POST, redirection `?contact_posted=true#ContactForm`) : ordre au clavier nom → email → n° → message → bouton ; réussite : focus sur le message (`role="status"`), visible ; erreur serveur : focus sur le message (`role="alert"`), `aria-invalid` sur email et message, **n° « #1001 » gardé** ; message vide bloqué par le navigateur ; aucun débordement à 320, 375 et 1440 px ; lisibilité : 0 alerte dans la carte contact.
- **Lisibilité** (méthode `audit.py`, accueil et contact, 320/375/1440 px) : alertes **identiques** à 22 h 40 (déjà connues, hors de ces finitions).
- **Page cadeau** : 46 signatures rendues avant/après (vraie page) + 5 démos ; 24 pages identiques octet pour octet ; étiquette sur 2 lignes au plus à 320 px, sans débordement ; métachamp `signature_pluriel` testé (true, false, "true", "false").
- **Pied de page** : `#`, ` # `, vide, `javascript:`, `JavaScript:`, `data:`, `/pages/x`, « @tadasong », « # x » → ligne masquée ; `instagram.com/…` → `https://instagram.com/…` ; `https://…`, `HTTP://…` → affichés ; guillemets échappés.
- Outils et résultats : `/private/tmp/claude-501/-Users-bilelsayy-Library-Application-Support-Claude-scratch-workspaces-1827320e-e86f-49dc-ac19-e0d900116386-fea240bf-067e-4de9-9da0-029f9e2aafdd-scratch-2026-09-29-885d0e/5ad0a9ad-803b-4a51-8f87-99d858c8569c/scratchpad/finitions-fix/` (`variants.py` et `v_*.json` : mesures des textes ; `geo.py`, `cmp2.py`, `geo-repos.json`, `geo-ouvert.json`, `geo-pre.json`, `parity.py` : mise en page ; `contact.py` : contact ; `cad/` : page cadeau ; `foot/` : pied de page ; `audit-avant.txt`, `audit-apres.txt` ; `tc-final.json` ; `boutique/md5-boutique.txt` : md5 lus à 23 h 50).

## 6. Points ouverts

### FAQ 7 (non modifiée, texte juridique) : ce qui la contredit

Texte actuel : « La chanson est un contenu numérique personnalisé, créé dès votre commande : au paiement, vous demandez sa fourniture immédiate et renoncez au droit de rétractation (case à cocher, rappelée dans l’email de confirmation). En contrepartie, rien n’est composé avant que vous ayez validé les paroles, deux allers-retours sont inclus et une retouche après livraison est offerte. »

1. « **rien n’est composé avant que vous ayez validé les paroles** » : faux dans deux cas : sans nouvelles sous 12 h, la création est lancée sans validation (accueil acte II, FAQ 1, questionnaire étape 7) ; avec Express, la création est lancée tout de suite, sans attendre la validation (FAQ 1 « sans attente », questionnaire étape 7).
2. « **créé dès votre commande** » : la composition ne commence qu’après la validation des paroles (ou les 12 h, ou tout de suite avec Express) ; la phrase se contredit avec la suivante.
3. « **rappelée dans l’email de confirmation** » : vrai seulement une fois le bloc « Et maintenant ? » ajouté à la confirmation de commande (`boutique/NOTIFICATIONS.md`, MISE-EN-PLACE étape 10).
« deux allers-retours sont inclus » et « une retouche après livraison est offerte » restent cohérents.
Le texte est à revoir par la personne (rien n’a été rédigé). Il est à 2 endroits : `templates/index.json` (`question_7`) et la valeur par défaut de `sections/faq.liquid`.

### Hors thème, encore contraires au site (non modifiés, hors zone)

- `boutique/NOTIFICATIONS.md` (confirmation de commande, à coller par la personne) : « Vous avez 12 h pour nous répondre … Sans réponse, nous créons la chanson » en message principal ; « nous vous enverrons un lien sécurisé » pour la photo du Premium ; Express « sous 24 h après votre commande » (le site dit « après paiement »).
- `pipeline/emails/paroles.txt` et `paroles.html` (email des paroles) : aucune ligne sur la **photo du Premium**, alors que le site dit maintenant « envoyez-la en réponse à l’email des paroles » ; Express « dans les 24 h qui suivent votre commande ». Cas Premium + Express : la création est déjà lancée quand cet email arrive, la photo doit donc être demandée tout de suite.
- `pipeline/email_resend.py` (email cadeau) : règle d’accord différente de la page. Écarts : « Mamie+Papi », « Papa / Maman », « Papi Mamie », « Papa Maman », « Mes parents », « Tous tes copains » (email : singulier ; page : pluriel) ; « Marc, ton parrain », « Mamie, qui t’aime », « Toute la bande » (email : pluriel ; page : singulier). Règle identique à la page prête : `…/scratchpad/finitions-fix/hors-zone/accord_email_propose.py`. Le skill `commandes` devrait aussi écrire le métachamp de page `tadasong.signature_pluriel` quand `cadeau.signature_pluriel` est réglé à la main.
- `recherche/process-apres-achat.md` §5 et MISE-EN-PLACE §1 D : « lien sécurisé » encore « à trancher » (c’est tranché : réponse à l’email des paroles).

### À vérifier au lancement

- « **en un clic** » (accueil, FAQ 1, questionnaire) n’est vrai que si l’espace paroles (bouton « Lire et valider mes paroles ») est en ligne au 27/10. Sinon, revenir à « répondez OK à l’email » dans ces textes.
- Ajout 4 bis (preuve sociale masquée) : à confirmer par la personne.

## 7. Après l’envoi : à faire par la personne (éditeur ou admin, 0 €)

- **Pied de page** : quand les comptes existeront, coller les adresses complètes d’Instagram, TikTok, Facebook (Pied de page → Réseaux sociaux) ; la ligne réapparaît avec `@tadasong.fr`.
- **Avis** : quand il y aura de vrais avis (avec l’accord des clients), remplacer les 3 avis, vider leur étiquette « Exemple », cocher « Afficher la section ».
- **Preuve sociale du hero** : la remplir seulement avec de vrais chiffres (Hero → Preuve sociale → Texte).
- **Page Contact** : vérifier l’adresse de contact de la boutique (`bonjour@tadasong.com`) ; la page Shopify « Contact » peut rester sans texte.
- **CGV, Mentions légales, Cookies** : pages à remplir par la personne (liens laissés tels quels).

> **Envoyé le 02/10/2026 (nuit)** sur le thème non publié avec `layout/theme.liquid` (jeton lu avant `content_for_header`) : 28 fichiers, md5 distants = locaux. md5 finaux : paroles.js `98a13a6f1adb196494b2306cae02bc0a`, lyrics-review.liquid `58ebf36f0b6df5f1b33106dfdc2c498c`, theme.liquid `593f8ac651583e7e97ecabdcb6ed0d50`. Les md5 plus haut dans ce fichier sont périmés.
