# Prix internationaux — Tadasong

> **Grille validée par la personne le 04/10/2026** (session « Pricing »). C'est la **source de vérité** des prix de tous les marchés (TADASONG.md §12, décision du 04/10 au soir).
> Avant la grille : 2 marchés actifs (Europe EUR et Suisse CHF), prix 34,90 / 54,90 / 99 / 9,90 / 9,90 / 4,90 (lu le 04/10/2026).

## 0. État dans Shopify (04/10/2026, après le « GO » de la personne)

**Fait par la session « Pricing » et relu par l'API :**

| Quoi | Avant | Après (relu) |
|---|---|---|
| Liste de prix Europe EUR `gid://shopify/PriceList/53902213511` | 34,90 / 54,90 / 99 € | **29,90 / 44,90 / 79 €** (options 9,90 / 9,90 / 4,90 inchangées) |
| Liste de prix Suisse CHF `gid://shopify/PriceList/53902246279` | 34,90 / 54,90 / 99 CHF | **29,90 / 44,90 / 79 CHF** (options 9,90 / 9,90 / 4,90 inchangées) |
| Prix de base des 6 produits (USD, reste du monde) | 40,90 / 63,90 / 114,90 / 11,90 / 11,90 / 5,90 $ | **35 / 52 / 90 / 15 / 12 / 6 $** |
| Marché Europe (EUR) `gid://shopify/Market/123879719303` (ACTIVE) | FR, BE, LU, MC | **+ IE** (Irlande ajoutée) |

Ces changements sont **visibles tout de suite** par les clients (boutique ouverte).

**Nouveaux marchés créés en BROUILLON (« GO marchés » de la personne, 04/10/2026), relus par l'API.** Chacun a un catalogue ACTIF (sans publication : tous les produits de la Boutique en ligne restent visibles, comme pour Europe et Suisse) et une liste de prix avec les 6 prix fixes de §2 (sans ajustement en %, prix barrés en devise annulés : `compareAtMode: NULLIFY`) :

| Marché (DRAFT) | Pays | Market | Catalogue | Liste de prix |
|---|---|---|---|---|
| États-Unis (USD), `us` | US | `gid://shopify/Market/124016918919` | `gid://shopify/MarketCatalog/210423611783` | `gid://shopify/PriceList/53904408967` |
| Royaume-Uni (GBP), `gb` | GB, JE, GG, IM | `gid://shopify/Market/124016951687` | `gid://shopify/MarketCatalog/210423644551` | `gid://shopify/PriceList/53904441735` |
| Canada (CAD), `ca` | CA | `gid://shopify/Market/124016984455` | `gid://shopify/MarketCatalog/210423677319` | `gid://shopify/PriceList/53904474503` |
| Australie (AUD), `au` | AU | `gid://shopify/Market/124017017223` | `gid://shopify/MarketCatalog/210423710087` | `gid://shopify/PriceList/53904507271` |
| Europe Sud et Est (EUR), `europe-sud-est` | ES, IT, PT, GR, MT, CY, PL, CZ, SK, SI, HR, HU, RO, BG, EE, LV, LT | `gid://shopify/Market/124017049991` | `gid://shopify/MarketCatalog/210423742855` | `gid://shopify/PriceList/53904540039` |
| Europe Nord (EUR), `europe-nord` | DE, NL, AT, DK, SE, FI, NO, IS | `gid://shopify/Market/124017082759` | `gid://shopify/MarketCatalog/210423775623` | `gid://shopify/PriceList/53904572807` |

Réglages : devise unique par marché (`localCurrencies: false`), arrondi activé (sans effet sur les prix fixes). **Affichage des taxes (`priceInclusions`) non réglé** sur ces 6 marchés (réglage par défaut de la boutique) ; le marché Suisse avait été créé avec `INCLUDES_TAXES_IN_PRICE` (`boutique/MARCHES-EUR.md`). C'est à la personne de le régler avant d'activer ces marchés.
Tant que ces marchés restent en brouillon, leurs visiteurs sont dans le « reste du monde » : prix de base en USD (35 / 52 / 90 $).

**Partage du travail convenu avec la session principale (04/10)** : elle s'occupe des présences web et sous-dossiers, des langues, du **passage des marchés en ACTIVE** (une fois le thème en 3 langues vérifié) et des prix écrits dans le thème (`[prix_retouche]` par devise, prix de secours). La session « Pricing » n'y touche pas.

## 1. En bref

- **Baisse des prix décidée par la personne le 04/10/2026** (« on est chers », « c'est vraiment cher ») : la France passe de 34,90 / 54,90 / 99 € à **29,90 / 44,90 / 79 €**. Les options ne changent pas (Express 9,90 €, 2e version 9,90 €, paroles illustrées 4,90 €, retouche 9,90 €).
- **Écarts avec la France choisis par la personne** : Espagne moins chère ; Suisse, Royaume-Uni et États-Unis un peu plus chers ; Canada et Australie un peu moins chers que l'étude ; Europe du Nord +5 % ; Europe du Sud et de l'Est au prix de l'Espagne ; tous les autres pays au prix américain. Express à **15 $** aux États-Unis (choix de la personne).
- **Pas de prix réduit hors d'Europe** (Asie, Afrique, Amérique latine) : quota Suno de 20 chansons par mois (une vente bon marché prend la place d'une vente mieux payée), fraude élevée selon `recherche/international-reperage-2026-10-04.json`, et Mexique / Amérique latine exclus pour le moment (décision de la personne).
- **Marges** (avant publicité, sans impôts ni taxes) : Chanson et Clip **91 à 94 %** partout ; Premium **71 à 77 %** (environ 3 € de moins si la chanson dure 3 min).

## 2. Vue d'ensemble

| Marché | Pays | Chanson | Clip | Premium | Express | 2e version | Paroles ill. | Retouche | Écart avec la France |
|---|---|---|---|---|---|---|---|---|---|
| Europe (EUR) | FR, BE, LU, MC, IE | 29,90 € | 44,90 € | 79 € | 9,90 € | 9,90 € | 4,90 € | 9,90 € | Repère (France) |
| Europe Sud et Est (EUR) | ES, IT, PT, GR, MT, CY, PL, CZ, SK, SI, HR, HU, RO, BG, EE, LV, LT | 25,90 € | 38,90 € | 69 € | 8,90 € | 8,90 € | 3,90 € | 8,90 € | −13 % (packs), −10 % (options) |
| Europe Nord (EUR) | DE, NL, AT, DK, SE, FI, NO, IS | 31,90 € | 46,90 € | 83 € | 9,90 € | 9,90 € | 4,90 € | 9,90 € | +5 % (packs), options = France |
| Suisse (CHF) | CH, LI | 29,90 CHF | 44,90 CHF | 79 CHF | 9,90 CHF | 9,90 CHF | 4,90 CHF | 9,90 CHF | +8 % (mêmes chiffres qu'en France, le franc vaut plus que l'euro) |
| Royaume-Uni (GBP) | GB (+ JE, GG, IM) | 26 £ | 39 £ | 69 £ | 9 £ | 9 £ | 4 £ | 9 £ | +2 à +3 % (packs) |
| États-Unis (USD) | US | 35 $ | 52 $ | 90 $ | 15 $ | 12 $ | 6 $ | 12 $ | +2 à +4 % (packs), Express 15 $ |
| Canada (CAD) | CA | 47 $ CA | 69 $ CA | 119 $ CA | 15 $ CA | 15 $ CA | 7 $ CA | 15 $ CA | −2 à −6 % (packs) |
| Australie (AUD) | AU | 47 $ AU | 69 $ AU | 119 $ AU | 15 $ AU | 15 $ AU | 7 $ AU | 15 $ AU | −3 à −7 % (packs) |
| Reste du monde (USD) | — | 35 $ | 52 $ | 90 $ | 15 $ | 12 $ | 6 $ | 12 $ | = États-Unis |

## 3. Hypothèses de calcul

- **Taux de change BCE du 02/10/2026** : 1 € = 1,1225 USD = 0,85033 GBP = 1,5984 CAD = 1,6176 AUD = 0,9279 CHF. Les marges sont données en euros.
- **Frais de carte (Shopify Payments, boutique US)** : 2,9 % + 0,30 $ pour une carte américaine payée en USD ; **5,4 % + 0,30 $** pour une carte non américaine payée dans une autre devise (2,9 % + 1 % carte étrangère + 1,5 % conversion ; peut monter à 5,9 % selon Shopify, soit environ 0,15 € de moins sur une Chanson) ; 3,9 % + 0,30 $ pour une carte étrangère payée en USD (reste du monde). PayPal : conversion plus chère (3 %).
- Les 0,30 $ fixes sont comptés **une fois par commande** (sur le pack) ; une option ajoutée au même panier ne paie que le pourcentage. La retouche payante est une commande à part : elle paie les 0,30 $.
- **Coûts de production (TADASONG.md §4)** : Suno 0,45 € par chanson téléchargée ; pochette 0,01 € ; IA 0,30 € par commande (prudent : l'espace paroles coûte environ 0,04 $) ; images du Clip 0,20 € ; Premium environ 300 crédits Higgsfield = **15 €** pour une chanson de 2 min 30, environ 360 crédits = **18 €** pour 3 min (1 crédit ≈ 0,05 €). 2e version = 1 téléchargement Suno de plus (0,45 €). Paroles illustrées = 0 € (image déjà faite). Retouche = 1 téléchargement Suno (0,45 €) + IA (0,05 €).
- **Non comptés (règle du projet)** : impôts, taxes, cotisations. Non comptés non plus : la publicité, les abonnements (Shopify, Suno, Higgsfield…) et les litiges (15 $ chacun aux États-Unis).

## 4. Détail par marché (prix, marge)

### Europe (EUR)

- Pays : France, Belgique, Luxembourg, Monaco + **Irlande** (à ajouter) (`FR, BE, LU, MC, IE`)
- Shopify : **Existe** : `gid://shopify/Market/123879719303`, liste de prix `PriceList/53902213511` → **prix à changer** ; **ajouter l'Irlande (IE)**
- Frais de carte comptés : 5,4 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **29,90 €** | 29,90 € | 1,88 € | 0,76 € | **27,26 €** | 91,2 % |
| Clip illustré animé | **44,90 €** | 44,90 € | 2,69 € | 0,96 € | **41,25 €** | 91,9 % |
| Premium dessin animé 3D | **79 €** | 79,00 € | 4,53 € | 15,76 € | **58,71 €** | 74,3 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 79 € | 79,00 € | 4,53 € | 18,76 € | **55,71 €** | 70,5 % |
| Option Express 24 h | **9,90 €** | 9,90 € | 0,53 € | 0,00 € | **9,37 €** | 94,6 % |
| Option 2e version | **9,90 €** | 9,90 € | 0,53 € | 0,45 € | **8,92 €** | 90,1 % |
| Option paroles illustrées | **4,90 €** | 4,90 € | 0,26 € | 0,00 € | **4,64 €** | 94,6 % |
| Retouche (au-delà de la 1re offerte) | **9,90 €** | 9,90 € | 0,80 € | 0,50 € | **8,60 €** | 86,8 % |

### Europe Sud et Est (EUR)

- Pays : Espagne, Italie, Portugal, Grèce, Malte, Chypre, Pologne, Tchéquie, Slovaquie, Slovénie, Croatie, Hongrie, Roumanie, Bulgarie, Estonie, Lettonie, Lituanie (`ES, IT, PT, GR, MT, CY, PL, CZ, SK, SI, HR, HU, RO, BG, EE, LV, LT`)
- Shopify : **À créer**
- Frais de carte comptés : 5,4 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **25,90 €** | 25,90 € | 1,67 € | 0,76 € | **23,47 €** | 90,6 % |
| Clip illustré animé | **38,90 €** | 38,90 € | 2,37 € | 0,96 € | **35,57 €** | 91,4 % |
| Premium dessin animé 3D | **69 €** | 69,00 € | 3,99 € | 15,76 € | **49,25 €** | 71,4 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 69 € | 69,00 € | 3,99 € | 18,76 € | **46,25 €** | 67,0 % |
| Option Express 24 h | **8,90 €** | 8,90 € | 0,48 € | 0,00 € | **8,42 €** | 94,6 % |
| Option 2e version | **8,90 €** | 8,90 € | 0,48 € | 0,45 € | **7,97 €** | 89,5 % |
| Option paroles illustrées | **3,90 €** | 3,90 € | 0,21 € | 0,00 € | **3,69 €** | 94,6 % |
| Retouche (au-delà de la 1re offerte) | **8,90 €** | 8,90 € | 0,75 € | 0,50 € | **7,65 €** | 86,0 % |

### Europe Nord (EUR)

- Pays : Allemagne, Pays-Bas, Autriche, Danemark, Suède, Finlande, Norvège, Islande (`DE, NL, AT, DK, SE, FI, NO, IS`)
- Shopify : **À créer** (paiement en euros, y compris pour les pays à couronne)
- Frais de carte comptés : 5,4 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **31,90 €** | 31,90 € | 1,99 € | 0,76 € | **29,15 €** | 91,4 % |
| Clip illustré animé | **46,90 €** | 46,90 € | 2,80 € | 0,96 € | **43,14 €** | 92,0 % |
| Premium dessin animé 3D | **83 €** | 83,00 € | 4,75 € | 15,76 € | **62,49 €** | 75,3 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 83 € | 83,00 € | 4,75 € | 18,76 € | **59,49 €** | 71,7 % |
| Option Express 24 h | **9,90 €** | 9,90 € | 0,53 € | 0,00 € | **9,37 €** | 94,6 % |
| Option 2e version | **9,90 €** | 9,90 € | 0,53 € | 0,45 € | **8,92 €** | 90,1 % |
| Option paroles illustrées | **4,90 €** | 4,90 € | 0,26 € | 0,00 € | **4,64 €** | 94,6 % |
| Retouche (au-delà de la 1re offerte) | **9,90 €** | 9,90 € | 0,80 € | 0,50 € | **8,60 €** | 86,8 % |

### Suisse (CHF)

- Pays : Suisse, Liechtenstein (`CH, LI`)
- Shopify : **Existe** : `gid://shopify/Market/123885388167`, liste de prix `PriceList/53902246279` → **prix à changer**
- Frais de carte comptés : 5,4 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **29,90 CHF** | 32,22 € | 2,01 € | 0,76 € | **29,46 €** | 91,4 % |
| Clip illustré animé | **44,90 CHF** | 48,39 € | 2,88 € | 0,96 € | **44,55 €** | 92,1 % |
| Premium dessin animé 3D | **79 CHF** | 85,14 € | 4,86 € | 15,76 € | **64,51 €** | 75,8 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 79 CHF | 85,14 € | 4,86 € | 18,76 € | **61,51 €** | 72,3 % |
| Option Express 24 h | **9,90 CHF** | 10,67 € | 0,58 € | 0,00 € | **10,09 €** | 94,6 % |
| Option 2e version | **9,90 CHF** | 10,67 € | 0,58 € | 0,45 € | **9,64 €** | 90,4 % |
| Option paroles illustrées | **4,90 CHF** | 5,28 € | 0,29 € | 0,00 € | **5,00 €** | 94,6 % |
| Retouche (au-delà de la 1re offerte) | **9,90 CHF** | 10,67 € | 0,84 € | 0,50 € | **9,33 €** | 87,4 % |

### Royaume-Uni (GBP)

- Pays : Royaume-Uni (+ Jersey, Guernesey, île de Man si la session principale les ajoute) (`GB (+ JE, GG, IM)`)
- Shopify : **À créer**
- Frais de carte comptés : 5,4 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **26 £** | 30,58 € | 1,92 € | 0,76 € | **27,90 €** | 91,2 % |
| Clip illustré animé | **39 £** | 45,86 € | 2,74 € | 0,96 € | **42,16 €** | 91,9 % |
| Premium dessin animé 3D | **69 £** | 81,14 € | 4,65 € | 15,76 € | **60,74 €** | 74,8 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 69 £ | 81,14 € | 4,65 € | 18,76 € | **57,74 €** | 71,2 % |
| Option Express 24 h | **9 £** | 10,58 € | 0,57 € | 0,00 € | **10,01 €** | 94,6 % |
| Option 2e version | **9 £** | 10,58 € | 0,57 € | 0,45 € | **9,56 €** | 90,3 % |
| Option paroles illustrées | **4 £** | 4,70 € | 0,25 € | 0,00 € | **4,45 €** | 94,6 % |
| Retouche (au-delà de la 1re offerte) | **9 £** | 10,58 € | 0,84 € | 0,50 € | **9,25 €** | 87,4 % |

### États-Unis (USD)

- Pays : États-Unis (anglais + espagnol) (`US`)
- Shopify : **À créer**
- Frais de carte comptés : 2,9 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **35 $** | 31,18 € | 1,17 € | 0,76 € | **29,25 €** | 93,8 % |
| Clip illustré animé | **52 $** | 46,33 € | 1,61 € | 0,96 € | **43,75 €** | 94,5 % |
| Premium dessin animé 3D | **90 $** | 80,18 € | 2,59 € | 15,76 € | **61,83 €** | 77,1 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 90 $ | 80,18 € | 2,59 € | 18,76 € | **58,83 €** | 73,4 % |
| Option Express 24 h | **15 $** | 13,36 € | 0,39 € | 0,00 € | **12,98 €** | 97,1 % |
| Option 2e version | **12 $** | 10,69 € | 0,31 € | 0,45 € | **9,93 €** | 92,9 % |
| Option paroles illustrées | **6 $** | 5,35 € | 0,16 € | 0,00 € | **5,19 €** | 97,1 % |
| Retouche (au-delà de la 1re offerte) | **12 $** | 10,69 € | 0,58 € | 0,50 € | **9,61 €** | 89,9 % |

### Canada (CAD)

- Pays : Canada (anglais + français) (`CA`)
- Shopify : **À créer**
- Frais de carte comptés : 5,4 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **47 $ CA** | 29,40 € | 1,86 € | 0,76 € | **26,79 €** | 91,1 % |
| Clip illustré animé | **69 $ CA** | 43,17 € | 2,60 € | 0,96 € | **39,61 €** | 91,8 % |
| Premium dessin animé 3D | **119 $ CA** | 74,45 € | 4,29 € | 15,76 € | **54,40 €** | 73,1 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 119 $ CA | 74,45 € | 4,29 € | 18,76 € | **51,40 €** | 69,0 % |
| Option Express 24 h | **15 $ CA** | 9,38 € | 0,51 € | 0,00 € | **8,88 €** | 94,6 % |
| Option 2e version | **15 $ CA** | 9,38 € | 0,51 € | 0,45 € | **8,43 €** | 89,8 % |
| Option paroles illustrées | **7 $ CA** | 4,38 € | 0,24 € | 0,00 € | **4,14 €** | 94,6 % |
| Retouche (au-delà de la 1re offerte) | **15 $ CA** | 9,38 € | 0,77 € | 0,50 € | **8,11 €** | 86,4 % |

### Australie (AUD)

- Pays : Australie (`AU`)
- Shopify : **À créer**
- Frais de carte comptés : 5,4 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **47 $ AU** | 29,06 € | 1,84 € | 0,76 € | **26,46 €** | 91,1 % |
| Clip illustré animé | **69 $ AU** | 42,66 € | 2,57 € | 0,96 € | **39,13 €** | 91,7 % |
| Premium dessin animé 3D | **119 $ AU** | 73,57 € | 4,24 € | 15,76 € | **53,57 €** | 72,8 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 119 $ AU | 73,57 € | 4,24 € | 18,76 € | **50,57 €** | 68,7 % |
| Option Express 24 h | **15 $ AU** | 9,27 € | 0,50 € | 0,00 € | **8,77 €** | 94,6 % |
| Option 2e version | **15 $ AU** | 9,27 € | 0,50 € | 0,45 € | **8,32 €** | 89,7 % |
| Option paroles illustrées | **7 $ AU** | 4,33 € | 0,23 € | 0,00 € | **4,09 €** | 94,6 % |
| Retouche (au-delà de la 1re offerte) | **15 $ AU** | 9,27 € | 0,77 € | 0,50 € | **8,00 €** | 86,3 % |

### Reste du monde (USD)

- Pays : Tous les autres pays (dont le Mexique et l'Amérique latine : exclus de la pub, pas de prix réduit) (`—`)
- Shopify : **Pas de marché** : ce sont les **prix de base des produits** (aujourd'hui 40,90 / 63,90 / 114,90 / 11,90 / 11,90 / 5,90 $) → **à changer**
- Frais de carte comptés : 3,9 % + 0,30 $

| Produit | Prix | ≈ en € | Frais de carte | Coûts | **Marge** | Marge % |
|---|---|---|---|---|---|---|
| Chanson | **35 $** | 31,18 € | 1,48 € | 0,76 € | **28,94 €** | 92,8 % |
| Clip illustré animé | **52 $** | 46,33 € | 2,07 € | 0,96 € | **43,29 €** | 93,5 % |
| Premium dessin animé 3D | **90 $** | 80,18 € | 3,39 € | 15,76 € | **61,02 €** | 76,1 % |
| ↳ Premium d'une chanson de 3 min (≈ 360 crédits) | 90 $ | 80,18 € | 3,39 € | 18,76 € | **58,02 €** | 72,4 % |
| Option Express 24 h | **15 $** | 13,36 € | 0,52 € | 0,00 € | **12,84 €** | 96,1 % |
| Option 2e version | **12 $** | 10,69 € | 0,42 € | 0,45 € | **9,82 €** | 91,9 % |
| Option paroles illustrées | **6 $** | 5,35 € | 0,21 € | 0,00 € | **5,14 €** | 96,1 % |
| Retouche (au-delà de la 1re offerte) | **12 $** | 10,69 € | 0,68 € | 0,50 € | **9,51 €** | 88,9 % |

## 5. Black Friday

- **Prix Black Friday : à décider plus tard** (choix de la personne le 04/10/2026).
- Les prix BF notés jusqu'ici (29,90 / 49,90 / 89 €, TADASONG.md §4 et `recherche/brief-concurrence.md` §B) **ne sont plus valables** : ils ne sont pas en dessous des nouveaux prix normaux.
- Rappel factuel de la règle notée dans TADASONG.md (France) : un prix barré doit être le prix le plus bas des 30 jours précédant la promo. Les nouveaux prix normaux doivent donc être en ligne **au plus tard le 28/10/2026**, et ne pas remonter avant le Black Friday (27/11).
- Plancher du projet : ne pas descendre sous environ 20 € pour une Chanson (TADASONG.md §4), y compris au Black Friday (à surveiller pour l'Europe du Sud et de l'Est, à 25,90 €).

## 6. Mise en œuvre (points 1 à 4 FAITS le 04/10/2026 par la session « Pricing », voir §0 ; le reste revient à la session principale)

1. ✅ FAIT — **Europe (EUR)** existant : liste de prix `PriceList/53902213511` → Chanson 29,90, Clip 44,90, Premium 79 (options inchangées) ; ajouter **IE** au marché.
2. ✅ FAIT — **Suisse (CHF)** existant : liste de prix `PriceList/53902246279` → Chanson 29,90, Clip 44,90, Premium 79 CHF (options inchangées).
3. ✅ FAIT — **Créer** les marchés Europe Sud et Est (EUR), Europe Nord (EUR), Royaume-Uni (GBP), États-Unis (USD), Canada (CAD), Australie (AUD), chacun avec un catalogue et une liste de prix fixes (§2). **L'Espagne ne va pas dans le marché Europe** : son prix est différent, elle va dans « Europe Sud et Est ». Le plan Basic n'a pas de limite de marchés par pays (help.shopify.com, « Market types », lu le 04/10/2026).
4. ✅ FAIT — **Prix de base des produits** (reste du monde, USD) : 35 / 52 / 90 / 15 / 12 / 6 $ au lieu de 40,90 / 63,90 / 114,90 / 11,90 / 11,90 / 5,90 $. Les marchés à prix fixes ne sont pas touchés par ce changement.
5. **Retouche** : ce n'est pas un produit (commande brouillon « Retouche des paroles », `boutique/EMAILS.md` §3). Prix par devise : 9,90 € (Europe, Europe Nord), 8,90 € (Sud et Est), 9,90 CHF, 9 £, 12 $ (États-Unis et reste du monde), 15 $ CA, 15 $ AU. ⚠️ Le repère `[prix_retouche]` de `theme/snippets/price-text.liquid` affiche toujours « 9,90 » dans la devise du visiteur : à adapter pour les autres devises (le thème est hors du périmètre de la session Pricing).
6. **Textes de secours du thème** qui citent encore les anciens prix (affichés seulement si le produit est introuvable) : `theme/templates/index.json` (`foot_price` 34,90 € et 54,90 €, `price_amount` 34,90 et 54,90), valeurs par défaut de `theme/sections/demos.liquid` et `offers.liquid`, `fallback_cents` de `theme/sections/order-quiz.liquid` (3490, 5490, 9900…) et `price_fallbacks` de `theme/snippets/price-text.liquid`.
7. **Documents à mettre à jour** : TADASONG.md §4 (packs, Black Friday, marges) et §12 (tableau des prix), `recherche/brief-concurrence.md` §B, `boutique/MARCHES-EUR.md`.

Variantes Shopify (TADASONG.md §12) :

| Produit | Variant ID |
|---|---|
| Chanson personnalisée | `gid://shopify/ProductVariant/67609403163015` |
| Clip illustré animé | `gid://shopify/ProductVariant/67609403621767` |
| Premium dessin animé 3D | `gid://shopify/ProductVariant/67609403654535` |
| Option express 24 h | `gid://shopify/ProductVariant/67609403687303` |
| Option 2e version | `gid://shopify/ProductVariant/67609403720071` |
| Option paroles illustrées | `gid://shopify/ProductVariant/67609403752839` |

## 7. Sources

- Pouvoir d'achat (consommation réelle par habitant) : Eurostat 2024, UE = 100 (France 106, Espagne 91, Irlande 100, Suisse 116, Allemagne 119, Pays-Bas 120, Autriche 114, Norvège 121, Italie 98, Portugal 86, Pologne 85, Grèce 79), repris par SCB (statistiques suédoises) ; CSO Irlande 2020 (Royaume-Uni 110, France 109, États-Unis 156) ; OCDE 2021 en dollars PPA (États-Unis 52 654, Canada 33 594, Australie 33 235, France 30 520).
- Concurrents français : `recherche/brief-concurrence.md` (Chanson 29,90 à 39,95 € ; chanson + vidéo 50,98 à 69,99 € ; dessin animé 49,90 à 149 €).
- Concurrents étrangers, frais de paiement, coût des pubs : `recherche/international-reperage-2026-10-04.json` (6e élément).
- Shopify : https://help.shopify.com/en/manual/markets/getting-started/market-types (marchés par pays illimités sur tous les forfaits).

Calculs refaits le 04/10/2026 par la session « Pricing ».
