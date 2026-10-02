# Shopify ou tout faire nous-mêmes ?

## 1) Recommandation

Je recommande l'**option A : on fait tout nous-mêmes (Next.js + Stripe)**. Ce que Shopify « facilite », c'est-à-dire la relance panier automatique et les pixels pubs prêts à l'emploi, ne marche que sur une boutique Shopify classique : avec notre site sur mesure (option B), il faut les coder quand même. On paierait alors 2 à 3 fois plus cher par mois, avec plus de jours de travail et les mêmes frais de paiement.

## 2) Comparatif

|  | **A. Sur mesure + Stripe** | **B. Site sur mesure + Shopify en coulisses** | **C. Thème Shopify** |
|---|---|---|---|
| Design libre | Oui, y compris le formulaire de paiement intégré à tadasong.com (couleurs, polices) | Oui pour le site. La page de paiement reste celle de Shopify : notre logo, nos couleurs, des polices au choix dans une liste | Limité (thème Shopify). Même page de paiement qu'en B |
| Carte bancaire | Visa/Mastercard + réseau Cartes Bancaires | Visa/Mastercard (une carte CB passe par Visa ou Mastercard) | Comme B |
| Apple Pay / Google Pay | Oui | Oui, plus Shop Pay | Oui |
| PayPal | Pas en standard : option en test chez Stripe (frais inconnus), ou PayPal branché à part | Oui, environ 7,3 % de frais. Pas vérifié que ce soit ouvert aux acheteurs EUR/CHF | Comme B |
| Paiement en 3x/4x | Non | Non | Non |
| Bancontact | Oui | Oui | Oui |
| TWINT | Non | Non | Non |
| **Montant net reçu sur une commande de 54,90 €** (carte française) | **51,67 €** | **51,67 €** (environ 50,91 € via PayPal) | Comme B |
| Coût mensuel hors frais de paiement (0 / 100 / 500 commandes) | ~45 $ / 45–65 $ / ~66 $ | ~99 $ / 99–119 $ / ~120 $ | ~84 $ / 84–104 $ / ~105 $ |
| Commandes | Paiements et remboursements dans Stripe. Suivi de production à construire | Admin Shopify. Suivi de production à construire | Comme B |
| Promos Black Friday | Codes prêts dans Stripe. Prix barrés à coder (petit travail) | Prêt | Prêt |
| Relance panier abandonné | À construire | **À construire** (Shopify ne le fait pas dans ce montage) | Prête |
| Pixels Meta/TikTok | À construire | **À construire sur nos pages** | Prêts. Meta a son suivi côté serveur ; pour TikTok c'est inconnu |
| Avis clients | À construire | Judge.me à 15 $/mois | Judge.me gratuit |
| Jours de travail | 21–27 | 25–32 | 19–26 |
| Tenir le 27/10 (environ 22 jours de travail) | Oui, si on repousse les avis et l'espace client à une V1.1 avant le Black Friday | Retard probable | Oui, mais on n'a pas le design voulu |
| Risque | Moyen | Moyen à élevé | Élevé sur le design |

Si B demande le plan Grow au lieu de Basic (à vérifier, voir plus bas), son coût passe à environ 165–186 $/mois.

## 3) Option B : ce que Shopify apporte vraiment

**Ce que Shopify fournit :**
- Une page de paiement hébergée avec Apple Pay, Google Pay, Shop Pay et **PayPal**. PayPal est le seul vrai avantage côté paiement.
- Les promos : codes, réductions automatiques, prix barrés.
- L'admin des commandes, des remboursements et des litiges.
- Des prix fixes en EUR et en CHF.
- Les e-mails de confirmation de commande, plus 10 000 e-mails marketing gratuits par mois.
- Des outils de TVA (je le cite comme fonction du produit, pas comme conseil).

**Ce qu'on doit construire quand même :**
- Tout le cœur de Tadasong : le quiz, la validation des paroles, la page cadeau privée, l'envoi programmé, l'admin de production et les e-mails de livraison.
- La relance panier.
- Les pixels Meta et TikTok, et l'envoi des événements côté serveur, sur nos pages.
- L'espace client.
- La synchronisation des commandes entre Shopify et notre base.
- Deux limites du plan Basic :
  - L'accès de notre outil au nom et à l'e-mail des clients serait limité. La doc Shopify se contredit sur ce point, **à tester**.
  - Aucun compte staff en plus du nôtre.

## 4) Points d'attention

- **Shopify facilite surtout la version classique (C).** Dès que le design est sur mesure (B), la plupart des avantages disparaissent.
- **Mêmes frais de carte partout** : environ 5,4 % + 0,30 $. Avec une LLC américaine, **ni paiement en 3x ni TWINT**, quelle que soit l'option.
- **PayPal en A :** si tu le veux dès la V1, il faut l'intégrer à part. Le travail et les frais restent à chiffrer.
- **À lancer dès cette semaine, quelle que soit l'option :** la vérification du compte Stripe, la vérification du domaine chez Meta et la configuration e-mail du domaine. Ces délais ne dépendent pas du code.
- Les nombres de jours sont des estimations. Les prix Shopify sont facturés en dollars à une boutique américaine : Basic à 39 $/mois, ou 29 $/mois en paiement annuel.

**Sources clés :** shopify.com/pricing (page US du 30/09/2026) · help.shopify.com/en/manual/orders/abandoned-checkouts · help.shopify.com/en/manual/promoting-marketing/pixels/overview · shopify.dev/docs/apps/build/checkout/styling · web.archive.org/web/20260930195219/https://stripe.com/pricing · docs.stripe.com/payments/paypal · docs.stripe.com/payments/klarna