# Prix en € et en CHF (MARCHES-EUR.md §7, points 1 à 4) : fichiers à envoyer

> **Envoyé (contrôle du 01/10/2026 vers 21 h 30)** : les 18 fichiers ci-dessous sont sur le thème non publié avec le md5 de la colonne « md5 local (à envoyer) ». Ne plus les renvoyer depuis ce fichier : 6 d’entre eux ont changé depuis en local, par la zone « textes » (`sections/offers.liquid`, `faq.liquid`, `finale.liquid`, `main-product.liquid`, `locales/fr.default.json`, `templates/index.json` → `TEXTES_PUSH.md`). Le questionnaire (§3, point 4) : `CADEAU_PUSH.md`, zone quiz.

Mis à jour le 01/10/2026 vers 17 h, après correction des défauts relevés par les deux vérifications.
Destination : le thème **non publié** `tadasong-theme-rideau` (`gid://shopify/OnlineStoreTheme/210883576199`).
**Rien n'a été envoyé** : la boutique n'a pas été modifiée (lectures seulement).

## 1. Juste avant l'envoi : vérifier que personne n'a modifié ces fichiers dans l'éditeur

Le 01/10 vers 16 h 55, les 15 fichiers « modifiés » ci-dessous avaient dans la boutique **le même md5 que dans le zip de 13 h 15**
(colonne « md5 zip »), et les 3 fichiers « nouveaux » n'y existaient pas encore. Relancer ce contrôle (lecture seule) juste avant l'envoi :

```graphql
query {
  theme(id: "gid://shopify/OnlineStoreTheme/210883576199") {
    files(first: 50, filenames: ["snippets/price.liquid", "snippets/price-text.liquid", "assets/country-selector.js", "assets/style.css", "assets/templates.css", "locales/fr.default.json", "snippets/product-card.liquid", "sections/offers.liquid", "sections/demos.liquid", "sections/faq.liquid", "sections/finale.liquid", "sections/footer.liquid", "sections/main-product.liquid", "sections/main-search.liquid", "sections/main-cart.liquid", "templates/customers/order.liquid", "templates/customers/account.liquid", "templates/index.json"]) {
      nodes { filename checksumMd5 updatedAt }
    }
  }
}
```

Si un fichier a un md5 différent de la colonne « md5 zip », quelqu'un l'a changé dans l'éditeur : ne pas l'écraser sans regarder
la différence (surtout `templates/index.json`, qui contient les textes modifiables de l'accueil).

## 2. Les 18 fichiers à envoyer

| Lot | Fichier | Nouveau ou modifié | Dans le zip de 13 h 15 | md5 local (à envoyer) | md5 zip (= boutique le 01/10 à 16 h 55) |
|---|---|---|---|---|---|
| 1 | `snippets/price.liquid` | nouveau | non | `f4e0015c77142a31e8f2f5c29f23afb9` | — |
| 1 | `snippets/price-text.liquid` | nouveau | non | `e314e2c944992dd80f0584b6c9dfd9e7` | — |
| 1 | `assets/country-selector.js` | nouveau | non | `76ee3a8b085533d79b988ce050fbbbe1` | — |
| 1 | `assets/style.css` | modifié (ajouts en fin de fichier) | oui | `5a77c1cb645c83c189825f657e788b6a` | `cae5a6ae574cef94f1e3cb71fcf50ac6` |
| 1 | `assets/templates.css` | modifié (ajouts) | oui | `ec99b4864e64e6403985e95ad3f41182` | `54ccd9216a433296d4720c50c7733bf2` |
| 1 | `locales/fr.default.json` | modifié (3 clés ajoutées) | oui | `49e83e0281b5dc43e31001444ae39222` | `5f4caeb6fc397adbaa9a71c4a763b30f` |
| 2 | `snippets/product-card.liquid` | modifié | oui | `56eab517e538f6e223b7a832a536fc4c` | `bdbfc1c32cba40b4ac6b5b09f7a1e915` |
| 2 | `sections/offers.liquid` | modifié | oui | `f2cb2284eb207d05a32ae13085e0b4eb` | `025622b4dd13196f4557894c97ae25b8` |
| 2 | `sections/demos.liquid` | modifié | oui | `8792b7e92215c279dc6ca6537cfc1b6b` | `dc242e504bf6de00233215df62c2fbdd` |
| 2 | `sections/faq.liquid` | modifié | oui | `d0dd22dfc347133fe69625b16cf2a7e9` | `cfaabf0b80cb32a9c28f6d935f4a2631` |
| 2 | `sections/finale.liquid` | modifié | oui | `f1bc4dbbe3622e00317a28a53cf4594c` | `fe0a9bcdcd3dbf4eff777e5fb9241a5c` |
| 2 | `sections/footer.liquid` | modifié | oui | `25dd0027918805ddca79c217578c981a` | `57d6ab06a8cca3ad6c801c62dd11c788` |
| 2 | `sections/main-product.liquid` | modifié | oui | `23fc361dd0abc095f9c1ca9979b49d33` | `92003e9980810925829c3a44cc5a73b4` |
| 2 | `sections/main-search.liquid` | modifié | oui | `233b9451b3d04db4a20e60e6bb982bf5` | `fb152e265963c72dddfe7e0e3f146b1e` |
| 2 | `sections/main-cart.liquid` | modifié | oui | `8c20161a34f7eb6a7fdfa7d7ac13f95e` | `1c67563a9341a699073ad3192c253811` |
| 2 | `templates/customers/order.liquid` | modifié — **facultatif** | oui | `d0a76cfc0c0b10666cac28ef70edbfa2` | `95b42ebf27fd4d1e1f38f3a0909b2c96` |
| 2 | `templates/customers/account.liquid` | modifié — **facultatif** | oui | `74f55015399eb4ea16515aec8432db90` | `88736e27ae391c10dd66bf9ba9c6d6e8` |
| 3 | `templates/index.json` | modifié | oui | `8533da0ce807339187052c2ae72b6638` | `3b38a1917c3feb2eb3669d98d5ef0d88` |

Les deux modèles `customers/*` sont **facultatifs** : la boutique utilise les nouveaux comptes clients (`NEW_CUSTOMER_ACCOUNTS`,
vérifié le 01/10), qui n'utilisent pas ces modèles. Les envoyer ne gêne pas ; ils gardent juste le thème de la boutique identique au dossier local.

**À ne pas envoyer avec ce lot** : les 10 fichiers du questionnaire et de la page cadeau (autres agents, voir `QUIZ_PUSH.md`
et `PUSH-LIST.md`), les fichiers `.md`, `sections/footer-group.json` et `config/settings_data.json` (inchangés : les nouveaux
réglages du pied de page et des offres prennent leur valeur par défaut).

## 3. Ordre d'envoi (assets, snippets et sections avant le modèle)

1. **Lot 1** : `snippets/price.liquid`, `snippets/price-text.liquid`, `assets/country-selector.js`, `assets/style.css`,
   `assets/templates.css`, `locales/fr.default.json`. Ils ne dépendent de rien.
2. **Lot 2** : les 11 fichiers `.liquid` modifiés (sections, `snippets/product-card.liquid`, modèles `customers/*`).
   Ils appellent `render 'price'` / `render 'price-text'` : envoyés avant le lot 1, ils afficheraient
   « Liquid error: Could not find asset snippets/price.liquid ».
3. **Lot 3, en dernier** : `templates/index.json`. Il remplit le nouveau réglage « Produit » des sections Offres et Démos ;
   envoyé avant `sections/offers.liquid` et `sections/demos.liquid`, il risque d'être refusé (réglage inconnu).
4. **Ensuite** (agent du questionnaire) : appliquer `QUIZ_PRIX_PATCH.md` puis envoyer `sections/order-quiz.liquid` et
   `assets/quiz.js` corrigés. Le lot 1 doit déjà être dans la boutique.

## 4. Après l'envoi : à vérifier sur l'aperçu du thème

**Prérequis** : publier les 6 produits sur le canal **Boutique en ligne**. Ils sont actifs mais pas publiés (pas d'adresse en ligne
le 01/10). Tant qu'ils ne le sont pas :
- les offres et les démos affichent leurs textes de secours, en « € », y compris pour un visiteur suisse ;
- la note des offres, la FAQ et la finale affichent les prix de base (34,90 / 9,90) dans la devise du visiteur.

1. **France (EUR)** : l'accueil doit rester identique à la maquette.
   - Offres : « 34,90 € », « 54,90 € », « 99 € » ; options « +9,90 € » et « +4,90 € ».
   - Démos : « Pack Chanson 34,90 € » ; note « les suivantes à 9,90 € » ; FAQ « +9,90 € » ; finale « à partir de 34,90 € ».
   - Format exact : pas de « €34,90 », pas de « 99,00 € ».
2. **Changer de pays** dans le pied de page (Suisse) :
   - on revient sur la même page ;
   - tous ces prix passent en « … CHF » ;
   - la phrase « La page se met à jour dès que vous choisissez un pays. » est visible sous la liste.
   Revenir en France ensuite.
3. **Bouton « Valider »** : avec la souris, il doit rester caché. Il ne doit apparaître qu'après un choix au clavier.
   S'il est visible tout le temps, le script n'a pas trouvé le formulaire : tout fonctionne quand même, mais le signaler.
4. **Depuis `/pages/creer?pack=premium`**, changer de pays : noter si `?pack=premium` est conservé dans l'adresse.
   - Shopify renvoie probablement vers le chemin seul, sans `?pack=`.
   - C'est sans gravité : le questionnaire garde ses réponses dans le navigateur.
5. **Format suisse au paiement** : le thème écrit « 34,90 CHF ». Le paiement et les e-mails de Shopify écriront
   probablement « CHF 34.90 ». Comparer les deux et dire si l'écart gêne.
6. **Fiche produit, panier, recherche** (en France puis en Suisse) : prix au même format ; dans le panier, le total suit la devise.
7. **Black Friday**, quand le catalogue en brouillon sera prêt (prix barrés dans la liste de prix) : vérifier sur l'aperçu
   avant le 27/11.
   - Introduction des offres : « Un prix clair, payé une fois : pas d'abonnement. Le prix barré est notre prix habituel. … »
     (réglage « Introduction pendant une promotion », modifiable).
   - Prix barrés dans les offres, les démos, la fiche produit et le panier.
   - Finale : « à partir de 29,90 € ».
8. **Questionnaire** (après `QUIZ_PRIX_PATCH.md`) : cartes « 34,90 € » / « 99 € », total « 108,90 € » pour Premium + Express ;
   en Suisse « 34,90 CHF ».

## 5. Ce qui a été vérifié ici (hors ligne, objets Shopify simulés)

- `theme check` : 0 erreur ; 12 avertissements `RemoteAsset`, déjà présents avant.
- 56 rendus : 6 pages × EUR/CHF/USD × (prix normaux, Black Friday sur les packs, promo partout), plus l'accueil sans produits.
  En EUR et en CHF, le filtre `money` n'est jamais appelé.
- Accueil en EUR sans prix barré :
  - code rendu identique à celui d'avant ces corrections, sauf le formulaire de pays ;
  - 0 pixel d'écart avec la maquette sur les 9 sections, à 1440 et à 375 px ;
  - pied de page : haut, colonnes et bas identiques à la maquette ; seule sa hauteur augmente avec le sélecteur.
- Aucun débordement horizontal de page (56 rendus × 2 tailles). Aucune nouvelle alerte de lisibilité (méthode d'`audit.py`, 34 passages, 6 443 textes).
- Sélecteur de pays : sans JavaScript, bouton « Valider » ; avec JavaScript, envoi au choix à la souris et phrase d'aide visible ;
  au clavier, rien ne part avant « Valider » ou Entrée ; liste en 16 px.
