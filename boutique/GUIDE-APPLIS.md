# Guide des applis Shopify : installation et réglages, clic par clic

> Boutique : `tadasong.com` (`eak722-v2.myshopify.com`, plan Basic). Prix vérifiés sur l’App Store Shopify le 01/10/2026.
> Repères : **[PAYANT]** = coûte de l’argent · **[GRATUIT]** = ne coûte rien.
> Règle du projet : **rien ne s’active en payant sans votre feu vert**.
> **Décision du 01/10/2026 (TADASONG.md §13) : on n’installe ni Proofer, ni Filemonk, ni Mechanic.** Il ne reste que **Flow**, **Shopify Messaging** et les **applis des pubs** (Facebook & Instagram, TikTok). Les emails de commande passent par les notifications Shopify et par Resend (gratuit, hors Shopify : `RESEND.md`).

---

## 0. Vue d’ensemble : ce que ça coûte

| Appli | À quoi elle sert | Prix |
|---|---|---|
| **Shopify Flow** (Shopify) | étiquette `a-ecrire` 5 min après le paiement, étiquette `express` + alerte, demande d’avis J+3 | **[GRATUIT]** |
| **Shopify Messaging** (ex-« Shopify Email ») | email d’avis J+3 (abonnés), campagne Black Friday | **[GRATUIT]** jusqu’à 10 000 emails/mois, puis **[PAYANT]** 1 $ les 1 000 |
| **Facebook & Instagram** (Meta) | pixel et suivi des ventes pour les pubs | **[GRATUIT]** (les pubs, **[PAYANT]**, se paient à part à Meta) |
| **TikTok** (TikTok) | pixel et suivi des ventes pour les pubs | **[GRATUIT]** (les pubs, **[PAYANT]**, se paient à part à TikTok) |

**Total fixe des applis : 0 $/mois** (au lieu de 26 à 76 $/mois avec Proofer, Filemonk et Mechanic, `recherche/process-apres-achat.md` §4). À ajouter : l’abonnement Shopify et les pubs.

**Qui fait quoi, sans appli**

| Besoin | Outil |
|---|---|
| Valider les paroles | email E2 par Resend, paroles dans le texte, 12 h pour répondre (validation tacite) |
| Livrer les fichiers | page privée par commande, fichiers dans Shopify Contenu → Fichiers (`PAGE-CADEAU.md`) + email E3 « Ta-da ! » |
| Email cadeau programmé | Resend, jusqu’à 30 jours à l’avance (`RESEND.md`) |
| Étapes de production | étiquettes posées par Claude pendant la routine (SKILL `commandes`) |

**Ordre conseillé :** tout de suite Flow (`FLOW.md`) et les pixels (§4 et §5) ; la liste complète avant le 27/10 est dans `MISE-EN-PLACE.md`.

---

## 1. Prérequis (5 minutes, une seule fois)

1. **Langue des emails Shopify.** Paramètres → **Langues** : le **français** doit être la langue par défaut. Sinon, les notifications partent en anglais.
2. **Métachamps des pages cadeau et des commandes.** Claude les crée en une seule fois, après votre accord (`PAGE-CADEAU.md` §2.2, `MISE-EN-PLACE.md` §2.1) : 11 champs sur les **pages** (prénom, signature, email pour remercier, titre, mot, clip, chanson, paroles PDF, pochette, paroles, n° de commande) et 5 sur les **commandes** :

   | Nom | Espace de noms et clé | Type | À quoi il sert |
   |---|---|---|---|
   | Pages cadeau (une par chanson) | `tadasong.pages_cadeau` | JSON | une adresse de page cadeau par chanson (rempli par Claude à la livraison) |
   | Page cadeau | `tadasong.page_cadeau` | URL | lien de la page (rempli par Claude à la livraison) |
   | Paroles – réponse attendue avant | `tadasong.fin_fenetre` | texte | fin de la fenêtre de 12 h après l’email des paroles, pour savoir d’un coup d’œil si une réponse arrive à temps (rempli par Claude) |
   | Cadeau – suivi d’envoi (plan B Mechanic) | `tadasong.cadeau_envoi` | JSON | plan B seulement, vide avec Resend (non épinglé) |
   | Cadeau – corrections (plan B Mechanic) | `tadasong.cadeau_corrections` | JSON | plan B seulement, vide avec Resend (non épinglé) |

3. **Newsletter au paiement.** Paramètres → **Paiement** (*Checkout*) → section **Options marketing** :
   - activez « Afficher une option d’inscription » pour l’email ;
   - laissez **décochée** la pré-sélection de la case (choix Tadasong : case newsletter non cochée).

---

## 2. Shopify Flow [GRATUIT]

→ Tout est dans **`FLOW.md`** : installation, les 2 automatisations (« À écrire » + express, « Avis J+3 »), les listes enregistrées et le test. Il n’y a plus de boutons manuels d’étape.

---

## 3. Shopify Messaging (ex-Shopify Email) et notifications [GRATUIT jusqu’à 10 000 emails/mois]

**Prix :** **[GRATUIT]** jusqu’à 10 000 emails/mois, puis **[PAYANT]** 1 $ les 1 000 emails. Les emails de relance de panier abandonné ne sont pas décomptés.
> « Shopify Email » s’appelle désormais **Shopify Messaging** (email, SMS, WhatsApp). Depuis le **24/03/2026**, les automatisations marketing se gèrent dans l’appli Shopify Messaging, et les automatisations personnalisées dans Flow. Messaging n’envoie que du **marketing aux abonnés** : ni paroles, ni cadeau.

### 3.1 Les notifications de commande
- Expéditeur `bonjour@tadasong.com` (domaine authentifié le 01/10/2026), apparence, bloc « Et maintenant ? » de la confirmation de commande, test du « Ta-da ! » natif : **`NOTIFICATIONS.md`**.

### 3.2 La demande d’avis J+3
→ Créée dans Flow (`FLOW.md` §3), texte dans `EMAILS.md` §5. Elle ne part qu’aux clients **abonnés** à la newsletter.

### 3.3 Plus tard
- La campagne Black Friday se fera dans **Applications → Shopify Messaging → Créer une campagne**. Le budget pub est à décider ensemble.

---

## 4. Facebook & Instagram (Meta) : le pixel [GRATUIT]

**Prix :** **[GRATUIT]** pour l’appli. **[PAYANT]** les pubs (à partir du 20/11) sont payées directement à Meta, avec un budget à décider.

### 4.1 Avant de commencer (vous)
- Une **Page Facebook** « Tadasong ».
- Le compte Instagram **@tadasong.fr**, passé en **compte professionnel** (Instagram → Paramètres → Type de compte).
- Un **portefeuille business Meta** (ex-Business Manager), créé pendant l’installation si besoin.

### 4.2 Installer
1. https://apps.shopify.com/facebook (éditeur **Meta**) → **Installer** → **Commencer la configuration**.
2. Connectez votre compte Facebook, puis choisissez :
   - le **portefeuille business** ;
   - la **Page** Tadasong ;
   - le **compte publicitaire** (créez-le en **EUR**, fuseau **Europe/Paris** : ces deux réglages ne se changent plus ensuite) ;
   - le compte **Instagram**.
3. **Partage de données :** choisissez **Maximum**. Le pixel est alors complété par l’envoi serveur des ventes (*Conversions API*), plus fiable que le pixel seul.
4. **Pixel :** créez « Tadasong ».
5. Acceptez les conditions de Meta (vous) → **Terminer**.
6. **N’activez pas** la boutique Facebook/Instagram ni la synchronisation du catalogue : on n’utilise l’appli que pour mesurer les pubs.

### 4.3 Cookies
- Paramètres → **Confidentialité des clients** (*Customer privacy*) → **Bannière de cookies** : activez-la pour les visiteurs européens.
- Les pixels Meta et TikTok de ces applis suivent automatiquement le choix du visiteur.

### 4.4 Vérifier
- Meta **Gestionnaire d’événements** → votre pixel → **Tester les événements**.
- Ouvrez le site : « PageView » doit apparaître.
- Pendant la commande test : « AddToCart », « InitiateCheckout », puis « Purchase ».

---

## 5. TikTok : le pixel [GRATUIT]

**Prix :** **[GRATUIT]** pour l’appli. **[PAYANT]** les pubs éventuelles, payées à TikTok.

### 5.1 Avant de commencer (vous)
- Le compte TikTok **@tadasong**, encore libre au 30/09.
- Un compte **TikTok For Business**, avec un compte publicitaire dans **Ads Manager** (gratuit à créer).

### 5.2 Installer
1. https://apps.shopify.com/tiktok (éditeur **TikTok**) → **Installer** → **Connecter**.
2. Connectez **TikTok For Business** → choisissez ou créez le **compte publicitaire** : pays **France**, devise **EUR**, fuseau **Europe/Paris**. Ces réglages ne se changent plus.
3. **Partage de données :** **Maximum** (pixel + *Events API*).
4. **Catalogue :** passez cette étape. **TikTok Shop :** inutile pour nous.
5. Acceptez les conditions (vous) → **Terminer**.

### 5.3 Vérifier
- TikTok Ads Manager → **Outils** → **Événements** → votre pixel → **Tester les événements** → ouvrez le site.

---

## 6. Les applis abandonnées (01/10/2026)

| Appli | Remplacée par | Ce qu’on garde |
|---|---|---|
| Proofer (validation des paroles) | email E2 par Resend, validation tacite en 12 h | rien |
| Filemonk Lite (un fichier par commande) | page privée par commande + fichiers dans Shopify Fichiers | rien |
| Mechanic (email cadeau programmé) | Resend, programmé jusqu’à 30 jours | **plan B** : tâche prête dans `MECHANIC-cadeau.md` et `mechanic/` (essai gratuit de 15 jours, puis 16 $/mois). Ne l’installer que si Resend ne convient pas, et alors mettre `canal_cadeau` à `mechanic` dans `pipeline/emails/config.json` (un seul canal pour l’email cadeau) |

Si l’une de ces applis a déjà été installée : Applications → l’appli → **Désinstaller** (vérifiez qu’aucun abonnement payant ne reste actif dans Paramètres → **Facturation**).

### 6.1 Plan B seulement : installer Mechanic [PAYANT]

À ne faire que si vous décidez de quitter Resend pour l’email cadeau (`MECHANIC-cadeau.md`, encadré du début).

**Prix :** **[PAYANT]** **16 $/mois** (prix suggéré pour le plan Basic, 15 jours d’essai, aucun frais à l’usage). L’éditeur pratique le « **pay what feels good** » : si le prix ne vous convient pas, vous pouvez proposer un autre montant à **team@usemechanic.com**.

1. **Installer** : https://apps.shopify.com/mechanic (éditeur **Lightward**) → **Installer** → vous acceptez l’abonnement.
2. **Autorisation d’envoyer des emails (obligatoire)** : sans cette approbation par l’équipe Mechanic, tous les envois échouent. Écrivez depuis votre messagerie à **team@usemechanic.com** (texte en anglais, l’équipe est anglophone), et comptez quelques jours :

   > **Subject:** Email sending approval – eak722-v2.myshopify.com
   >
   > Hello Mechanic team,
   > Could you please enable email sending for our store eak722-v2.myshopify.com (brand: Tadasong)?
   > Use case: one transactional email per order, sent to the gift recipient the buyer entered at checkout ("[Name] sent you a gift", with a link to their private gift page). No marketing, no newsletters, no bulk mail. Expected volume: under 300 emails per month.
   > Thank you!
   > [Votre prénom]

3. **Accès à toutes les commandes** : Mechanic → **Settings** → section **General** → activez **Read all orders**. Sans ce réglage, Mechanic ne voit que les 60 derniers jours, et un cadeau commandé longtemps à l’avance ne partirait pas.
4. **La tâche « email cadeau »** : `MECHANIC-cadeau.md` (import en 1 clic, options, test en mode test).
5. **Votre propre adresse d’envoi (facultatif, gratuit)** : Mechanic → **Settings → Email** → `bonjour@tadasong.com` ; écrivez à team@usemechanic.com pour la faire approuver ; ajoutez chez OVH les 2 enregistrements DNS qu’ils donnent (DKIM et Return-Path). Ne créez **pas** de 2e enregistrement DMARC : celui de `tadasong.com` existe déjà (`RESEND.md` §4).

---

## 7. Checklist « tout est prêt »

La liste complète et ordonnée avant le 27/10 est dans **`MISE-EN-PLACE.md`**. Côté applis :
- [ ] Flow : workflow « À écrire » et workflow « Avis J+3 » activés et testés (`FLOW.md` §7).
- [ ] Confirmation de commande : bloc « Et maintenant ? » collé, email de test reçu (`NOTIFICATIONS.md` §1).
- [ ] Code promo **`CADEAU10`** : déjà créé le 01/10/2026 (–10 %, une fois par client), utilisé par le bouton « Crée la tienne –10 % » de la page cadeau.
- [ ] Pixels Meta et TikTok : événements vus dans les outils de test.
- [ ] Aucune appli payante installée sans votre accord (Paramètres → Facturation).

---

## Sources (consultées le 01/10/2026)

- **Shopify Flow :** https://help.shopify.com/en/manual/shopify-flow
- **Shopify Messaging :**
  - fiche App Store : https://apps.shopify.com/shopify-messaging ;
  - changement du 24/03/2026 : https://changelog.shopify.com/posts/marketing-automations-are-moving-on-march-24
- **Variables des notifications Shopify** : https://help.shopify.com/en/manual/fulfillment/setup/notifications/email-variables
- **Facebook & Instagram :** https://apps.shopify.com/facebook
- **TikTok :** https://apps.shopify.com/tiktok
- **Mechanic (plan B) :** fiche App Store https://apps.shopify.com/mechanic ; politique de prix https://github.com/lightward/mechanic-docs/blob/main/platform/policies/pricing.md ; approbation email https://learn.mechanic.dev/platform/email ; adresse personnalisée https://learn.mechanic.dev/platform/email/custom-email-domain ; Read all orders https://learn.mechanic.dev/platform/shopify/read-all-orders
- Comparatif et coûts des applis abandonnées : `recherche/process-apres-achat.md` §4 et §6.
