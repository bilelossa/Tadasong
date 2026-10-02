# Prix en euros et en francs suisses — plan « Marchés » Shopify

> Rédigé le 01/10/2026 pour la boutique `eak722-v2.myshopify.com` (plan **Basic**, LLC US, devise boutique **USD**).
> Sources : help.shopify.com et shopify.dev, consultés le 01/10/2026 (liste en fin de fichier).
> **Aucune modification n'a été faite dans la boutique** : seules des lectures ont été lancées. Toutes les opérations GraphQL ci-dessous ont été **validées contre le schéma Admin API** (outil `validate_graphql_codeblocks` du connecteur Shopify), mais **aucune n'a été exécutée**.

---

## En bref

1. **C'est possible sur le plan Basic.** Les **prix fixes par marché** (catalogues + listes de prix) sont proposés sur **tous les forfaits**, y compris Basic. On n'a donc **pas besoin** de la conversion automatique : le client paie exactement **34,90 €** (ou **34.90 CHF**).
2. **Condition indispensable : activer Shopify Payments.** Sans lui, tout le monde paie en USD. Aujourd'hui la boutique n'accepte que l'USD (`enabledPresentmentCurrencies: ["USD"]`) : **Shopify Payments n'est donc pas encore actif**. C'est à toi de l'activer (compte de la LLC, banque) ; Claude ne peut pas le faire.
3. **Configuration recommandée : 2 marchés.**
   - **Europe (EUR)** = le marché « France » qui existe déjà, auquel on ajoute la **Belgique, le Luxembourg et Monaco**.
   - **Suisse (CHF)** = nouveau marché.
   - Chacun reçoit un **catalogue** et une **liste de prix fixes**.
4. **Prix barrés du Black Friday : possibles par marché** (champ « prix barré » de la liste de prix). La méthode conseillée : préparer dès maintenant un **catalogue « Black Friday » en brouillon** pour chaque marché, puis **programmer son activation** du 27/11 au 30/11 avec un « Rollout » (déploiement programmé), également disponible sur Basic. Rien à faire à minuit.
5. **Frais :** ≈ 2,9 % + 0,30 $ (carte) + 1 % (carte non américaine) + 1,5 % (conversion vers l'USD) ≈ **5,4 % + 0,30 $**. Ce sont les chiffres déjà utilisés dans TADASONG §4 (2,14 € / 3,22 € / 5,61 € selon le pack). Avec des prix fixes, les 1,5 % de conversion sont **prélevés sur ton versement** : ils ne sont **pas ajoutés** au prix payé par le client. Markets est gratuit.
6. **4 choses à prévoir dans le thème** (§7) : un sélecteur de pays, des prix « Offres » qui ne soient plus tapés en dur, l'affichage du prix barré et un contrôle du format « 34,90 € ».

---

## 1. État actuel de la boutique (lu le 01/10/2026)

| Élément | Valeur constatée |
|---|---|
| Forfait | Basic |
| Devise de la boutique | USD |
| Devises proposées aux clients | **USD uniquement**, donc Shopify Payments / multidevise pas encore actif |
| Marchés | **1 seul** : « France » — `gid://shopify/Market/123879719303`, identifiant `fr`, ACTIF, type Région, **sans devise propre, sans catalogue** |
| Région de secours (*backup region*) | France |
| Fuseau horaire | Europe/Paris |
| Langue | fr (principale, publiée) |
| Listes de prix / catalogues | aucun |
| Produits | 6 variantes en BROUILLON, prix USD (40.90 / 63.90 / 114.90 / 11.90 / 11.90 / 5.90), sans prix barré |
| Prix vu par un client FR ou CH aujourd'hui | 40,90 **USD** (Chanson), 5,90 **USD** (Paroles) |

---

## 2. Les règles Shopify à connaître (2026)

| Sujet | Règle | Conséquence pour Tadasong |
|---|---|---|
| Marchés par pays/région | Disponibles sur tous les forfaits, sans limite de nombre. | OK sur Basic. |
| Catalogues (prix fixes, ajustement en %) | Disponibles sur tous les forfaits. Shopify : *« setting product prices and percentage price adjustments for each market, are available to all subscription plans »*. La limite de 3 catalogues ne concerne que le B2B. | **Prix fixes EUR et CHF possibles.** |
| Paiement en devise locale | Uniquement avec **Shopify Payments** (ou Adyen). Les taux manuels l'exigent aussi. | Activer Shopify Payments avant tout. |
| Prix fixe | « Foreign exchange and rounding aren't applicable to fixed price list prices. » Pas de conversion, pas d'arrondi. | 34,90 € reste 34,90 €. |
| Marché à plusieurs pays | Les prix fixes sont dans la devise de base du marché. Si un pays a une autre devise, ils sont reconvertis. | FR, BE, LU et MC sont tous en EUR : aucune reconversion. |
| Plusieurs catalogues actifs sur un même marché | C'est **le prix le plus bas** qui s'applique. | Base de la méthode Black Friday. |
| Prix barré par marché | Champ `compareAtPrice` de chaque prix fixe (ou colonne « Compare At » dans l'import CSV / l'admin). | Prix barré en € et en CHF indépendant de l'USD. |
| Arrondi | Ne s'applique qu'aux prix **convertis**, selon des règles par défaut non modifiables. | Activé seulement comme filet de sécurité pour un futur produit sans prix fixe. |
| Rollouts (activation programmée de catalogue) | Disponibles « on the Basic plan or higher ». | Black Friday programmable. |
| Détection automatique du pays (IP) sur un domaine unique | shopify.dev la présente comme une fonction **Shopify Plus**. Shopify demande en plus un sélecteur de pays dès qu'on vend en devise locale. | **Sélecteur de pays obligatoire dans le thème** (§7). |
| Codes promo | Les montants fixes sont créés **en USD** puis convertis. Les **pourcentages** s'appliquent tels quels. | « Crée la tienne –10 % » : OK en %. Éviter les réductions « –5 € ». |
| Cartes cadeaux, rapports | En USD uniquement (boutique en USD). | Normal : les rapports affichent des USD. |
| Moyens de paiement | Carte, Shop Pay, Klarna et Bancontact : prise en charge complète. Apple Pay, Google Pay et PayPal : pris en charge. Le PayPal de Shopify Payments applique **3 %** de conversion au lieu de 1,5 %. | PayPal coûte un peu plus cher. |
| Produits numériques | « A customer can choose to pay for digital goods in any currency » : la devise n'est pas imposée par l'adresse. | Un client suisse resté en EUR paie en EUR (sa banque convertit). D'où l'intérêt du sélecteur. |

**Si les prix fixes n'avaient pas été autorisés** (ce n'est pas le cas), il aurait fallu : marché en EUR + conversion automatique (les prix varient chaque jour, frais de 1,5 % intégrés au prix) + arrondi activé. On aurait aussi pu utiliser un taux manuel par marché, mais un seul taux ne peut pas donner pile 34,90 / 54,90 / 99 à partir des prix USD actuels. **Les prix fixes sont donc la bonne solution.**

---

## 3. Configuration recommandée

| Marché | Pays | Devise | Catalogue | Chanson | Clip | Premium | Express | 2e version | Paroles |
|---|---|---|---|---|---|---|---|---|---|
| **Europe (EUR)** — marché « France » existant, renommé | FR, BE, LU, MC | EUR (devises locales **désactivées**) | Catalogue Europe (EUR) | 34,90 € | 54,90 € | 99 € | 9,90 € | 9,90 € | 4,90 € |
| **Suisse (CHF)** — nouveau | CH | CHF | Catalogue Suisse (CHF) | 34.90 | 54.90 | 99.00 | 9.90 | 9.90 | 4.90 |

Réglages communs :
- **Arrondi activé** (filet de sécurité, sans effet sur les prix fixes).
- **Prix affichés « taxes incluses »** (`INCLUDES_TAXES_IN_PRICE`). C'est **uniquement un réglage d'affichage** : il garantit que le prix affiché reste le prix payé. Il ne décide pas si des taxes sont collectées, ce choix reste le tien.
- **Région de secours = France** (déjà en place). Un visiteur hors marché voit donc les prix en euros.
- Les **prix USD des produits ne bougent pas** : ce sont les prix de base, que personne ne voit tant qu'il n'existe pas de marché en USD. Ils serviront pour la phase 2 (US).
- CHF : mêmes chiffres qu'en euros (le franc suisse est proche de l'euro, à quelques % près). Une grille suisse un peu plus haute (36.90 / 57.90 / 104) est possible plus tard en relançant seulement l'étape 2b.

**Options conseillées** (opération plus bas, §4 « Options ») :
- Ajouter les **DOM** à l'Europe (Guadeloupe GP, Martinique MQ, Guyane GF, La Réunion RE, Mayotte YT). Ils paient en euros, mais Shopify les traite comme des pays à part : **sans eux, un client de La Réunion ne pourra pas payer.**
- Ajouter le **Liechtenstein (LI)** à la Suisse (il paie en CHF).

---

## 4. Pas à pas

L'ordre est important : 0 → 1 → 2 → 3, puis vérification (§6). Chaque étape renvoie des identifiants (`id`) à reporter dans l'étape suivante.
Pour l'exécution : Claude lance ces opérations avec l'outil `graphql_mutation` du connecteur Shopify, **après ton feu vert explicite**. L'équivalent « en clics » est donné à la fin de cette section.

### Étape 0 — Prérequis (à faire par toi)

1. Admin Shopify → **Réglages → Paiements → activer Shopify Payments** pour la LLC (informations de l'entreprise, compte bancaire US). Claude ne saisit ni identifiants ni coordonnées bancaires.
2. Dire à Claude « Shopify Payments est actif ». Il relancera la lecture ci-dessous : `enabledPresentmentCurrencies` doit alors contenir `EUR` et `CHF`. Sans cela, l'étape 1 risque d'être refusée (devise non prise en charge).

```graphql
query EtatMarches {
  shop {
    name
    currencyCode
    enabledPresentmentCurrencies
    plan { publicDisplayName partnerDevelopment shopifyPlus }
    currencySettings(first: 20) { nodes { currencyCode enabled manualRate } }
  }
  backupRegion { id name ... on MarketRegionCountry { code } }
  markets(first: 20) {
    nodes {
      id
      name
      handle
      status
      type
      conditions {
        regionsCondition { regions(first: 50) { nodes { name ... on MarketRegionCountry { code currency { currencyCode } } } } }
      }
      currencySettings { baseCurrency { currencyCode } localCurrencies roundingEnabled }
      priceInclusions { inclusiveTaxPricingStrategy inclusiveDutiesPricingStrategy }
      catalogs(first: 5) { nodes { id title status priceList { id name currency } } }
      webPresences(first: 5) { nodes { id domain { host } subfolderSuffix } }
    }
  }
  priceLists(first: 20) { nodes { id name currency catalog { id title } } }
}
```

### Étape 1a — Transformer « France » en marché « Europe (EUR) »

On **modifie** le marché existant au lieu d'en créer un nouveau. Ainsi, pas de doublon pour la France, et la région de secours (France) reste valide.

```graphql
mutation ConfigurerMarcheEurope($marketId: ID!) {
  marketUpdate(
    id: $marketId
    input: {
      name: "Europe (EUR)"
      status: ACTIVE
      conditions: {
        conditionsToAdd: {
          regionsCondition: {
            regions: [{ countryCode: BE }, { countryCode: LU }, { countryCode: MC }]
          }
        }
      }
      currencySettings: { baseCurrency: EUR, localCurrencies: false, roundingEnabled: true }
      priceInclusions: { taxPricingStrategy: INCLUDES_TAXES_IN_PRICE }
    }
  ) {
    market {
      id
      name
      handle
      status
      conditions {
        regionsCondition {
          regions(first: 10) { nodes { name ... on MarketRegionCountry { code } } }
        }
      }
      currencySettings { baseCurrency { currencyCode } localCurrencies roundingEnabled }
      priceInclusions { inclusiveTaxPricingStrategy }
    }
    userErrors { field message code }
  }
}
```

Variables :
```json
{ "marketId": "gid://shopify/Market/123879719303" }
```
Résultat attendu : `userErrors: []`, 4 pays (France, Belgique, Luxembourg, Monaco), `baseCurrency: EUR`, `localCurrencies: false`.

<details>
<summary>Variante, seulement si le marché « France » a été supprimé entre-temps : créer l'Europe de zéro</summary>

```graphql
mutation CreerMarcheEurope {
  marketCreate(
    input: {
      name: "Europe (EUR)"
      handle: "europe"
      status: ACTIVE
      conditions: {
        regionsCondition: {
          regions: [{ countryCode: FR }, { countryCode: BE }, { countryCode: LU }, { countryCode: MC }]
        }
      }
      currencySettings: { baseCurrency: EUR, localCurrencies: false, roundingEnabled: true }
      priceInclusions: { taxPricingStrategy: INCLUDES_TAXES_IN_PRICE }
    }
  ) {
    market { id name handle status currencySettings { baseCurrency { currencyCode } localCurrencies } }
    userErrors { field message code }
  }
}
```
Penser ensuite à remettre la région de secours sur la France : Réglages → Général → Région de secours.
</details>

### Étape 1b — Créer le marché « Suisse (CHF) »

```graphql
mutation CreerMarcheSuisse {
  marketCreate(
    input: {
      name: "Suisse (CHF)"
      handle: "ch"
      status: ACTIVE
      conditions: { regionsCondition: { regions: [{ countryCode: CH }] } }
      currencySettings: { baseCurrency: CHF, localCurrencies: false, roundingEnabled: true }
      priceInclusions: { taxPricingStrategy: INCLUDES_TAXES_IN_PRICE }
    }
  ) {
    market {
      id
      name
      handle
      status
      currencySettings { baseCurrency { currencyCode } localCurrencies roundingEnabled }
    }
    userErrors { field message code }
  }
}
```
**À noter :** l'`id` renvoyé (`gid://shopify/Market/…`) → `SUISSE_MARKET_ID`.

### Étape 2a — Créer les deux listes de prix

`value: 0` signifie « aucun ajustement en % ». `NULLIFY` empêche qu'un éventuel prix barré USD soit converti : seuls les prix barrés écrits en € ou en CHF s'affichent.

```graphql
mutation CreerListesDePrix {
  eur: priceListCreate(
    input: {
      name: "Tadasong - Europe EUR"
      currency: EUR
      parent: {
        adjustment: { type: PERCENTAGE_DECREASE, value: 0 }
        settings: { compareAtMode: NULLIFY }
      }
    }
  ) {
    priceList { id name currency }
    userErrors { field message code }
  }
  chf: priceListCreate(
    input: {
      name: "Tadasong - Suisse CHF"
      currency: CHF
      parent: {
        adjustment: { type: PERCENTAGE_DECREASE, value: 0 }
        settings: { compareAtMode: NULLIFY }
      }
    }
  ) {
    priceList { id name currency }
    userErrors { field message code }
  }
}
```
**À noter :** `eur.priceList.id` → `EUR_PRICELIST_ID` ; `chf.priceList.id` → `CHF_PRICELIST_ID`.

### Étape 2b — Saisir les prix fixes

Euros :
```graphql
mutation PrixFixesEUR($priceListId: ID!) {
  priceListFixedPricesAdd(
    priceListId: $priceListId
    prices: [
      { variantId: "gid://shopify/ProductVariant/67609403163015", price: { amount: "34.90", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403621767", price: { amount: "54.90", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403654535", price: { amount: "99.00", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403687303", price: { amount: "9.90", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403720071", price: { amount: "9.90", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403752839", price: { amount: "4.90", currencyCode: EUR } }
    ]
  ) {
    prices {
      variant { id displayName }
      price { amount currencyCode }
      compareAtPrice { amount currencyCode }
    }
    userErrors { field message code }
  }
}
```
Variables : `{ "priceListId": "EUR_PRICELIST_ID" }`

Francs suisses :
```graphql
mutation PrixFixesCHF($priceListId: ID!) {
  priceListFixedPricesAdd(
    priceListId: $priceListId
    prices: [
      { variantId: "gid://shopify/ProductVariant/67609403163015", price: { amount: "34.90", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403621767", price: { amount: "54.90", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403654535", price: { amount: "99.00", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403687303", price: { amount: "9.90", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403720071", price: { amount: "9.90", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403752839", price: { amount: "4.90", currencyCode: CHF } }
    ]
  ) {
    prices {
      variant { id displayName }
      price { amount currencyCode }
      compareAtPrice { amount currencyCode }
    }
    userErrors { field message code }
  }
}
```
Variables : `{ "priceListId": "CHF_PRICELIST_ID" }`

Correspondance des variantes (TADASONG §12) : `…163015` Chanson · `…621767` Clip illustré · `…654535` Premium 3D · `…687303` Express 24 h · `…720071` 2e version · `…752839` Paroles illustrées.

### Étape 3 — Créer les catalogues et les rattacher aux marchés

Les prix sont déjà saisis : au moment où le catalogue devient ACTIF, ils s'appliquent tout de suite. Sans « publication », tous les produits publiés sur la boutique en ligne restent visibles.

```graphql
mutation CreerCatalogues($europeMarketId: ID!, $suisseMarketId: ID!, $eurPriceListId: ID!, $chfPriceListId: ID!) {
  eur: catalogCreate(
    input: {
      title: "Catalogue Europe (EUR)"
      status: ACTIVE
      context: { marketIds: [$europeMarketId] }
      priceListId: $eurPriceListId
    }
  ) {
    catalog {
      id
      title
      status
      priceList { id name currency }
      ... on MarketCatalog { markets(first: 5) { nodes { id name } } }
    }
    userErrors { field message code }
  }
  chf: catalogCreate(
    input: {
      title: "Catalogue Suisse (CHF)"
      status: ACTIVE
      context: { marketIds: [$suisseMarketId] }
      priceListId: $chfPriceListId
    }
  ) {
    catalog {
      id
      title
      status
      priceList { id name currency }
      ... on MarketCatalog { markets(first: 5) { nodes { id name } } }
    }
    userErrors { field message code }
  }
}
```
Variables :
```json
{
  "europeMarketId": "gid://shopify/Market/123879719303",
  "suisseMarketId": "SUISSE_MARKET_ID",
  "eurPriceListId": "EUR_PRICELIST_ID",
  "chfPriceListId": "CHF_PRICELIST_ID"
}
```

### Options — DOM et Liechtenstein (conseillé)

```graphql
mutation AjouterDomEtLiechtenstein($europeMarketId: ID!, $suisseMarketId: ID!) {
  europe: marketUpdate(
    id: $europeMarketId
    input: {
      conditions: {
        conditionsToAdd: {
          regionsCondition: {
            regions: [{ countryCode: GP }, { countryCode: MQ }, { countryCode: GF }, { countryCode: RE }, { countryCode: YT }]
          }
        }
      }
    }
  ) {
    market { id name }
    userErrors { field message code }
  }
  suisse: marketUpdate(
    id: $suisseMarketId
    input: { conditions: { conditionsToAdd: { regionsCondition: { regions: [{ countryCode: LI }] } } } }
  ) {
    market { id name }
    userErrors { field message code }
  }
}
```

### Équivalent en clics (sans code)

1. **Marchés** → « France » → renommer en « Europe (EUR) » → ajouter Belgique, Luxembourg, Monaco → **Devise** : EUR, désactiver « Devises locales », activer l'arrondi → Enregistrer.
2. **Marchés → Créer un marché** → Suisse → Devise CHF → Enregistrer.
3. **Marchés → Catalogues → Créer un catalogue** → « Catalogue Europe (EUR) » → Actif → ajouter le marché Europe → *Définir les prix en* EUR → dans « Produits », saisir le **Prix** de chaque produit → Enregistrer. Même chose pour la Suisse en CHF.
4. Pour aller plus vite : **Marchés → Catalogues → Importer** un CSV avec les colonnes `Catalog Title, Handle, Fixed Price, Compare At, Published`.

---

## 5. Black Friday : prix barrés par marché

**Prix visés :** Chanson **29,90 €** (au lieu de 34,90), Clip **49,90 €** (au lieu de 54,90), Premium **89 €** (au lieu de 99). Les options gardent leur prix. Même logique en CHF.
Rappel calendrier (TADASONG §2) : vente au prix normal **dès le 28/10**, Black Friday le **27/11**.

### Méthode A (recommandée) : catalogue « Black Friday » en brouillon + activation programmée

Principe : on prépare un 2e catalogue par marché, en **brouillon**, qui contient les prix BF et les prix barrés. Quand il est actif, Shopify applique **le prix le plus bas** des catalogues du marché, donc le prix BF. Quand il repasse en brouillon, les prix normaux reviennent. Les options sont incluses **à leur prix normal**, pour éviter qu'un prix converti depuis l'USD ne vienne les concurrencer.

**A1. Listes de prix BF** (à créer avant le 20/11) :
```graphql
mutation CreerListesBlackFriday {
  eur: priceListCreate(
    input: {
      name: "Tadasong - Black Friday EUR"
      currency: EUR
      parent: {
        adjustment: { type: PERCENTAGE_DECREASE, value: 0 }
        settings: { compareAtMode: NULLIFY }
      }
    }
  ) {
    priceList { id name currency }
    userErrors { field message code }
  }
  chf: priceListCreate(
    input: {
      name: "Tadasong - Black Friday CHF"
      currency: CHF
      parent: {
        adjustment: { type: PERCENTAGE_DECREASE, value: 0 }
        settings: { compareAtMode: NULLIFY }
      }
    }
  ) {
    priceList { id name currency }
    userErrors { field message code }
  }
}
```

**A2. Prix BF + prix barrés** (variables : `{ "priceListId": "BF_EUR_PRICELIST_ID" }` puis `BF_CHF_PRICELIST_ID`) :
```graphql
mutation PrixBlackFridayEUR($priceListId: ID!) {
  priceListFixedPricesAdd(
    priceListId: $priceListId
    prices: [
      { variantId: "gid://shopify/ProductVariant/67609403163015", price: { amount: "29.90", currencyCode: EUR }, compareAtPrice: { amount: "34.90", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403621767", price: { amount: "49.90", currencyCode: EUR }, compareAtPrice: { amount: "54.90", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403654535", price: { amount: "89.00", currencyCode: EUR }, compareAtPrice: { amount: "99.00", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403687303", price: { amount: "9.90", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403720071", price: { amount: "9.90", currencyCode: EUR } }
      { variantId: "gid://shopify/ProductVariant/67609403752839", price: { amount: "4.90", currencyCode: EUR } }
    ]
  ) {
    prices { variant { id displayName } price { amount currencyCode } compareAtPrice { amount currencyCode } }
    userErrors { field message code }
  }
}
```
```graphql
mutation PrixBlackFridayCHF($priceListId: ID!) {
  priceListFixedPricesAdd(
    priceListId: $priceListId
    prices: [
      { variantId: "gid://shopify/ProductVariant/67609403163015", price: { amount: "29.90", currencyCode: CHF }, compareAtPrice: { amount: "34.90", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403621767", price: { amount: "49.90", currencyCode: CHF }, compareAtPrice: { amount: "54.90", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403654535", price: { amount: "89.00", currencyCode: CHF }, compareAtPrice: { amount: "99.00", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403687303", price: { amount: "9.90", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403720071", price: { amount: "9.90", currencyCode: CHF } }
      { variantId: "gid://shopify/ProductVariant/67609403752839", price: { amount: "4.90", currencyCode: CHF } }
    ]
  ) {
    prices { variant { id displayName } price { amount currencyCode } compareAtPrice { amount currencyCode } }
    userErrors { field message code }
  }
}
```

**A3. Catalogues BF en BROUILLON :**
```graphql
mutation CreerCataloguesBlackFriday($europeMarketId: ID!, $suisseMarketId: ID!, $bfEurPriceListId: ID!, $bfChfPriceListId: ID!) {
  eur: catalogCreate(
    input: {
      title: "Black Friday Europe (EUR)"
      status: DRAFT
      context: { marketIds: [$europeMarketId] }
      priceListId: $bfEurPriceListId
    }
  ) {
    catalog { id title status priceList { id currency } }
    userErrors { field message code }
  }
  chf: catalogCreate(
    input: {
      title: "Black Friday Suisse (CHF)"
      status: DRAFT
      context: { marketIds: [$suisseMarketId] }
      priceListId: $bfChfPriceListId
    }
  ) {
    catalog { id title status priceList { id currency } }
    userErrors { field message code }
  }
}
```

**A4. Programmer l'activation (admin, toi ou Claude dans le navigateur avec ton accord) :** **Marchés → Rollouts** (« Déploiements ») → créer un **événement** qui passe « Black Friday Europe (EUR) » et « Black Friday Suisse (CHF) » en **Actif** du **vendredi 27/11/2026 à 00:00** au **lundi 30/11/2026 à 23:59** (Cyber Monday inclus ; fuseau de la boutique : Europe/Paris). À la fin de l'événement, les catalogues repassent automatiquement en brouillon.

**A5. Bascule manuelle (secours, ou pour un test) :** même opération pour activer (`ACTIVE`) et désactiver (`DRAFT`).
```graphql
mutation BasculerBlackFriday($bfEurCatalogId: ID!, $bfChfCatalogId: ID!, $status: CatalogStatus!) {
  eur: catalogUpdate(id: $bfEurCatalogId, input: { status: $status }) {
    catalog { id title status }
    userErrors { field message code }
  }
  chf: catalogUpdate(id: $bfChfCatalogId, input: { status: $status }) {
    catalog { id title status }
    userErrors { field message code }
  }
}
```
Variables : `{ "bfEurCatalogId": "…", "bfChfCatalogId": "…", "status": "ACTIVE" }` (puis `"DRAFT"`). Cette mutation peut aussi être programmée dans **Shopify Flow** (gratuit) : déclencheur « heure planifiée » + action « Send Admin API request ».

**Test à faire AVANT l'ouverture du 27/10** (boutique encore protégée par mot de passe) : passer les catalogues BF en `ACTIVE`, lancer la requête de vérification `VerifierPrixParPays` (§6), qui doit afficher 29,90 € avec un prix barré de 34,90 €, puis les remettre en `DRAFT`. On confirme ainsi que c'est bien le prix barré du catalogue BF qui s'affiche.

### Méthode B (plus simple, mais manuelle) : modifier la liste de prix principale

- Le 27/11 à 00:00 : relancer `PrixFixesEUR` / `PrixFixesCHF` (§4, étape 2b) avec les prix BF et `compareAtPrice` (mêmes lignes que A2), sur `EUR_PRICELIST_ID` / `CHF_PRICELIST_ID`.
- Le 01/12 : relancer `PrixFixesEUR` / `PrixFixesCHF` d'origine. `priceListFixedPricesAdd` **remplace** l'entrée de chaque variante, donc le prix barré doit disparaître. À contrôler avec `VerifierListesDePrix` (`compareAtPrice: null`).

### Codes promo pendant le BF
Préférer les **pourcentages** : ils s'appliquent tels quels en € et en CHF. Un montant fixe est créé en USD puis converti au taux du jour : un code « –5 $ » donnerait une remise en euros avec des centimes imprévisibles.

---

## 6. Comment vérifier

### 6.1 Par l'API (lecture seule, Claude peut le faire à tout moment)

1. `EtatMarches` (étape 0) : 2 marchés actifs ; Europe = FR/BE/LU/MC en EUR ; Suisse = CH en CHF ; chacun avec 1 catalogue ACTIF et sa liste de prix.
2. Prix enregistrés dans chaque liste :
```graphql
query VerifierListesDePrix {
  priceLists(first: 10) {
    nodes {
      id
      name
      currency
      fixedPricesCount
      catalog { id title status }
      prices(first: 10, originType: FIXED) {
        nodes {
          variant { id displayName }
          price { amount currencyCode }
          compareAtPrice { amount currencyCode }
        }
      }
    }
  }
}
```
Attendu : `fixedPricesCount: 6` pour chaque liste.

3. **Prix réellement vus par pays** (le test qui compte) :
```graphql
query VerifierPrixParPays {
  nodes(ids: [
    "gid://shopify/ProductVariant/67609403163015"
    "gid://shopify/ProductVariant/67609403621767"
    "gid://shopify/ProductVariant/67609403654535"
    "gid://shopify/ProductVariant/67609403687303"
    "gid://shopify/ProductVariant/67609403720071"
    "gid://shopify/ProductVariant/67609403752839"
  ]) {
    ... on ProductVariant {
      displayName
      fr: contextualPricing(context: { country: FR }) { price { amount currencyCode } compareAtPrice { amount currencyCode } }
      be: contextualPricing(context: { country: BE }) { price { amount currencyCode } compareAtPrice { amount currencyCode } }
      lu: contextualPricing(context: { country: LU }) { price { amount currencyCode } compareAtPrice { amount currencyCode } }
      mc: contextualPricing(context: { country: MC }) { price { amount currencyCode } compareAtPrice { amount currencyCode } }
      ch: contextualPricing(context: { country: CH }) { price { amount currencyCode } compareAtPrice { amount currencyCode } }
    }
  }
}
```

| Variante | Aujourd'hui (01/10) | Attendu FR / BE / LU / MC | Attendu CH | Attendu pendant le BF (FR) |
|---|---|---|---|---|
| Chanson | 40.9 USD | 34.9 EUR | 34.9 CHF | 29.9 EUR, barré 34.9 |
| Clip illustré | 63.9 USD | 54.9 EUR | 54.9 CHF | 49.9 EUR, barré 54.9 |
| Premium 3D | 114.9 USD | 99.0 EUR | 99.0 CHF | 89.0 EUR, barré 99.0 |
| Express 24 h | 11.9 USD | 9.9 EUR | 9.9 CHF | 9.9 EUR, sans prix barré |
| 2e version | 11.9 USD | 9.9 EUR | 9.9 CHF | 9.9 EUR, sans prix barré |
| Paroles illustrées | 5.9 USD | 4.9 EUR | 4.9 CHF | 4.9 EUR, sans prix barré |

### 6.2 Dans l'admin (toi)
- **Produits → « Afficher en tant que » (View as)** → choisir « Europe (EUR) » puis « Suisse (CHF) » : la liste affiche les prix dans la devise du marché. Cliquer sur un prix montre comment il est calculé (il doit indiquer « prix fixe »).
- **Marchés → (marché) → Plus d'actions → Voir la boutique en ligne** : aperçu de la boutique telle que la voit ce marché.

### 6.3 Sur la boutique (après l'ajout du sélecteur de pays, §7)
- Choisir **France** : page d'accueil, questionnaire, panier et paiement en **34,90 €** (Chanson seule) ; avec l'option Express : **44,80 €**.
- Choisir **Suisse** : mêmes montants en **CHF**, panier et paiement compris.
- **Commande test** : Réglages → Paiements → Shopify Payments → activer le **mode test**, payer avec la carte de test publiée par Shopify (4242 4242 4242 4242, date future, CVC quelconque). Vérifier que la commande affiche **EUR** (ou CHF) et que le versement est calculé en USD. Désactiver ensuite le mode test.
- Vérifier aussi les e-mails (confirmation de commande) : montants en € ou en CHF.

---

## 7. À faire dans le thème (pour l'agent thème — **ne pas toucher** aux fichiers du questionnaire)

Constats faits en lisant `theme/` le 01/10 :

1. **Sélecteur de pays : il n'y en a pas.** Aucun `{% form 'localization' %}` dans le thème. Sur Basic, la détection automatique du pays n'est pas garantie (fonction présentée comme Plus), et Shopify exige un sélecteur dès qu'on vend en devise locale. → Ajouter dans `sections/footer.liquid` un petit sélecteur (France, Belgique, Luxembourg, Monaco, Suisse) basé sur `localization.available_countries` et `{% form 'localization' %}` avec un champ `country_code`. Option : un bandeau « Vous êtes en Suisse ? Voir les prix en CHF » alimenté par `/browsing_context_suggestions.json` (Ajax, tous forfaits).
2. **`sections/offers.liquid` affiche des prix tapés à la main** (`price_amount` + `price_currency` « € »). Un visiteur suisse y verrait des € et le Black Friday ne s'y afficherait pas. → Relier chaque bloc à un produit (réglage `product`) et afficher `{{ product.price | money }}`, plus le prix barré.
3. **Prix barré non affiché** dans `sections/main-product.liquid`, `snippets/product-card.liquid` et `offers.liquid`. → Afficher `compare_at_price` barré lorsqu'il est supérieur au prix. **Pour l'agent du questionnaire** (`sections/order-quiz.liquid`, qu'on ne modifie pas ici) : les cartes de pack lisent `v.price` (bon point : c'est déjà le prix du marché, en € ou en CHF), mais pas `v.compare_at_price` ; à ajouter pour le BF.
4. **Format « 34,90 € » :** les réglages de format de Shopify ne s'appliquent qu'à la devise de la boutique (USD). L'EUR et le CHF utilisent donc le format par défaut de Shopify, qui pourrait donner « €34,90 ». → Vérifier à l'aperçu. Si besoin, créer un snippet de prix qui affiche `{{ prix | money_without_currency }}&nbsp;€` (ou `CHF`) selon `cart.currency.iso_code`. Le questionnaire recopie déjà le format renvoyé par Liquid (`data-money-sample`) : il suivra.
5. Uniquement si l'on ajoute plus tard un sous-dossier `/fr-ch` pour la Suisse : ne pas écrire `/cart/add.js` en dur, mais `window.Shopify.routes.root + 'cart/add.js'` (point à signaler à l'agent du questionnaire).

---

## 8. Récapitulatif des identifiants

| Quoi | ID |
|---|---|
| Marché Europe (ex-« France ») | `gid://shopify/Market/123879719303` |
| Marché Suisse (CH, LI) | `gid://shopify/Market/123885388167` |
| Listes de prix EUR / CHF | `gid://shopify/PriceList/53902213511` / `gid://shopify/PriceList/53902246279` (6 prix fixes chacune, saisis le 01/10/2026) |
| Catalogues Europe / Suisse | `gid://shopify/MarketCatalog/209898799495` / `gid://shopify/MarketCatalog/209898832263` (ACTIFS) |
| Listes et catalogues Black Friday | renvoyés par A1 / A3 |
| Variantes | voir TADASONG §12 |

Vérifié le 01/10/2026 par `contextualPricing` : FR/BE/LU/MC = 34,9 / 54,9 / 99 / 9,9 / 9,9 / 4,9 EUR ; CH = mêmes montants en CHF ; US = prix USD inchangés.

---

## Sources (consultées le 01/10/2026)

- Catalogues pour les marchés (création, prix fixes, prix barrés, CSV, « le prix le plus bas l'emporte ») : https://help.shopify.com/en/manual/markets/customizations/catalogs
- Disponibilité des fonctions Markets selon le forfait : https://help.shopify.com/en/manual/markets/getting-started/requirements-and-considerations
- Limites de la vente en devise locale (prix fixes sur tous les forfaits, Shopify Payments requis) : https://help.shopify.com/en/manual/international/pricing/limitations
- Devises par marché, taux auto/manuels, arrondi, frais de 1,5 % (US) : https://help.shopify.com/en/manual/markets/customizations/local-currencies
- Frais et conversion (PayPal 3 %) : https://help.shopify.com/en/manual/international/pricing/fees
- Arrondi : https://help.shopify.com/en/manual/international/pricing/rounding
- Restrictions au paiement (produits numériques) : https://help.shopify.com/en/manual/international/pricing/checkout-restrictions
- Moyens de paiement compatibles : https://help.shopify.com/en/manual/international/pricing/primary-gateway-support
- Rollouts (Basic et plus) : https://help.shopify.com/en/manual/markets/rollouts/requirements-and-considerations
- Réductions et cartes cadeaux en multidevise : https://help.shopify.com/en/manual/markets/discounts-and-gift-cards
- Région de secours : https://help.shopify.com/en/manual/markets/backup-region
- Types de marchés (un pays / plusieurs pays) : https://help.shopify.com/en/manual/markets/getting-started/market-types
- Moteur de prix (prix fixe sans conversion ni arrondi, prix le plus bas entre catalogues) : https://shopify.dev/docs/apps/build/markets/catalogs-different-markets
- Thème et Markets (détection auto = Plus, sélecteur `localization`) : https://shopify.dev/docs/storefronts/themes/markets et https://shopify.dev/docs/storefronts/themes/markets/multiple-currencies-languages
- API : `marketCreate`, `marketUpdate`, `priceListCreate`, `priceListFixedPricesAdd`, `catalogCreate`, `catalogUpdate` — https://shopify.dev/docs/api/admin-graphql (validées sur le schéma actuel ; `marketCurrencySettingsUpdate` n'existe plus, la devise se règle via `currencySettings` de `marketCreate`/`marketUpdate`)
- Tarifs Shopify Payments US (2,9 % + 30 ¢, +1 % carte internationale) : https://www.shopify.com/pricing et https://www.shopify.com/international/pricing
