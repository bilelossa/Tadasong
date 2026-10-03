# Tests avant d’ouvrir la boutique (au plus tard le 27/10/2026)

> **Pour qui** : vous. Les étapes marquées « Claude » se font avec Claude, qui annonce chaque action et attend votre « oui ».
> **Comment** : faites les tests **dans l’ordre**. Cochez la case quand le résultat est bien celui attendu.
> **Si ce n’est pas le cas** : capture d’écran, numéro du test, et dites-le à Claude. Ne passez pas aux tests qui en dépendent (indiqué « dépend de … »).
> **Durée** : environ 2 h 30 de votre temps, étalées sur 3 jours (l’email cadeau part au plus tôt 48 h après la commande, la demande d’avis 3 jours après la livraison).
> **Coût** : 0 €. Le paiement se fait en **mode test** : aucune vraie carte, aucun argent ne bouge.
> **Données** : uniquement des données inventées. Prénom de l’enfant : **Adam** (le personnage inventé des démos). Jamais le prénom, la photo ou la voix d’un vrai enfant.
> Écrit le 01/10/2026 (contrôle de complétude). Liste de ce qui reste à faire : `MISE-EN-PLACE.md`.

## Ce qu’il vous faut

- Un ordinateur et votre iPhone (et si possible un téléphone Android, même emprunté).
- Deux adresses email à vous :
  - **A** = l’acheteur. De préférence une Gmail : elle montre facilement les contrôles SPF / DKIM / DMARC.
  - **B** = le destinataire du cadeau (une autre adresse, par exemple votre iCloud).
- Le mot de passe de la boutique (Shopify → Boutique en ligne → Préférences → Protection par mot de passe) : il sert pour l’aperçu sur téléphone.

---

## 0. Avant de commencer

- [ ] **0.1 Claude** envoie les 19 fichiers du thème (questionnaire + textes du site) sur le thème non publié, puis relit leurs md5.
  **Attendu** : Claude vous dit « thème non publié à jour, aucune différence avec le dossier `theme/` » (hors espace paroles, encore en construction).
- [ ] **0.2 Vous** avez fait Flow (`FLOW.md` §2 et §3) et les notifications (`NOTIFICATIONS.md` §1 et §3).
- [ ] **0.3 Vous** avez décidé du pied de page, des pages légales, des avis d’exemple et de la FAQ 7 (`MISE-EN-PLACE.md`, ajouts A à D). Sinon, les tests 3.5 et 3.6 les montreront encore : c’est normal, notez-le.

## 1. Domaine et HTTPS (5 min, possible dès maintenant)

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 1.1 | Tapez `tadasong.com` dans le navigateur | L’adresse devient `https://tadasong.com`, avec le cadenas, et la page « mot de passe » Tadasong s’affiche (tant que la boutique est fermée) |
| [ ] | 1.2 | Tapez `http://tadasong.com` | Vous arrivez sur `https://tadasong.com` |
| [ ] | 1.3 | Tapez `www.tadasong.com` | Vous arrivez sur `https://tadasong.com` |
| [ ] | 1.4 | Tapez `tadasong.fr`, puis `www.tadasong.fr` | Les deux mènent à `https://tadasong.com` |
| [ ] | 1.5 | Refaites 1.1 sur l’iPhone en 4G (Wi-Fi coupé) | Pareil, avec le cadenas |

Contrôlé par Claude le 01/10/2026 vers 21 h 30 : les 4 adresses renvoient bien vers `https://tadasong.com`.

## 2. Les emails de base (15 min, possible dès maintenant)

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 2.1 | Depuis l’adresse A, écrivez à `bonjour@tadasong.com` | Le message arrive sur le Mac et l’iPhone en moins de 2 minutes |
| [ ] | 2.2 | **Claude** envoie l’email de test des paroles à A (`RESEND.md` §6, étape 2). Dans Gmail : menu « ⋮ » → **Afficher l’original** | Email dans la boîte de réception (pas dans les spams), expéditeur « Tadasong », objet qui commence par `[TEST]`. Dans l’original : **SPF : PASS**, **DKIM : PASS**, **DMARC : PASS** |
| [ ] | 2.3 | **Claude** programme le même email « dans 10 minutes » (`RESEND.md` §6, étape 3) | Sur resend.com → **Emails**, il apparaît « Scheduled », puis il arrive à l’heure prévue (à 2 minutes près). La programmation marche donc sur l’offre gratuite |
| [ ] | 2.4 | Si vous avez une adresse Outlook ou Hotmail : refaites 2.2 vers elle | Boîte de réception, pas les indésirables |

## 3. L’aperçu du thème sur ordinateur (25 min) — dépend de 0.1

**Ouvrir l’aperçu** : Shopify → Boutique en ligne → **Thèmes** → « tadasong-theme-rideau » → bouton **« … »** → **Aperçu**. Un bandeau d’aperçu s’affiche en bas : tant qu’il est là, vous voyez le thème sur mesure.

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 3.1 | Descendez l’accueil jusqu’en bas | Même rendu que la maquette : rideau, démos (les 3 vidéos se lancent), Comment ça marche, Offres, Offrir, Avis, FAQ, finale, pied de page. Rien ne dépasse sur le côté |
| [ ] | 3.2 | Lisez les textes du process | « Vous relisez les paroles avant la création » (haut de page) ; « Relisez les paroles » (acte II) ; FAQ 1 ouverte : « 12 h pour demander un changement », « Livraison en 48 h », « Express 24 h à +9,90 €, sans attente » ; Offrir : « Mamie Jo t’a offert une chanson ». Plus aucun « validez » ou « validées », sauf la FAQ 7 si elle n’est pas encore tranchée |
| [ ] | 3.3 | Regardez les prix (France) | Offres : 34,90 € / 54,90 € / 99 € ; options +9,90 € et +4,90 € ; finale « à partir de 34,90 € ». Jamais « €34,90 » ni « 99,00 € » |
| [ ] | 3.4 | Pied de page → choisissez **Suisse** | Vous restez sur la même page, et tous les prix passent en « 34,90 CHF », etc. Revenez ensuite sur **France** |
| [ ] | 3.5 | Cliquez chaque lien du menu et du pied de page | Chaque lien mène à la bonne section ou à une vraie page, jamais à une page « introuvable ». Connu le 01/10 : « Conditions générales de vente » et « Mentions légales » introuvables, « Contact » vide, « Cookies » provisoire, Instagram / TikTok / Facebook en `#` (`MISE-EN-PLACE.md`, ajouts A et B) |
| [ ] | 3.6 | Regardez le bas du pied de page et la section des avis | Plus de « Maquette « Lever de rideau » … liens factices ». Avis : comme vous l’avez décidé (ajout C) |
| [ ] | 3.7 | Ajoutez `/products/chanson-personnalisee` à l’adresse | Prix 34,90 € ; garanties « Paroles à relire avant la création » et « Livrée en 48 h après la commande » |
| [ ] | 3.8 | Ajoutez `/pages/contact?view=cadeau` à l’adresse (page cadeau de démonstration) | Le rideau se lève, « Ta-da ! », le clip complet d’Adam (41 s) joue jusqu’au bout, paroles lisibles, PDF téléchargeable, « Remercier » affiche une explication (c’est une démo), bouton WhatsApp, bouton « Crée la tienne –10 % » |

## 4. Le questionnaire en euros (20 min) — dépend de 0.1

**Adresse** (dans l’aperçu) : ajoutez `/pages/creer?view=creer`. Tant que le thème n’est pas publié, la page « Créer sa chanson » n’a pas encore son modèle : `?view=creer` l’affiche quand même.

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 4.1 | Étape 1 | Trois cartes : 34,90 € / 54,90 € / 99 €. Choisissez **Clip** |
| [ ] | 4.2 | Étapes 2 à 5, avec des données inventées (prénom **Adam**, 7 ans…). Essayez aussi « Continuer » avec un champ obligatoire vide | Un message rouge s’affiche sous le champ vide, et on ne passe pas à l’étape suivante |
| [ ] | 4.3 | Étape 6 : activez **Envoyer directement au destinataire** (prénom Adam, adresse B), puis « Quand l’envoyer ? » → **À une date précise** | Une date et une heure sont proposées d’office : au moins 48 h plus tard, entre 8 h et 21 h. Choisissez demain : un message dit que c’est trop tôt. Remettez la date proposée |
| [ ] | 4.4 | Cochez **Express 24 h**, puis décochez-le | Total : 64,80 € avec Express (54,90 + 9,90), et la date minimale descend à 24 h. Sans Express : 54,90 € et 48 h |
| [ ] | 4.5 | « De votre part » → « De la part de » : **Mamie Jo**. Puis essayez **Anonyme**, et revenez à « De votre part » | Avec un nom, la case « Permettre à … de me remercier par email » est visible et cochée. Avec « Anonyme », elle disparaît |
| [ ] | 4.6 | Étape 7 (récapitulatif) | Tout est juste. On lit : « Vous recevrez vos paroles par email : vous aurez 12 h pour nous demander un changement. Sans réponse, nous lançons la création. » Total 54,90 €. Sans la case obligatoire (renonciation), on ne peut pas payer |
| [ ] | 4.7 | Rechargez la page (Cmd + R) | Toutes les réponses sont encore là |
| [ ] | 4.8 | Cochez la case, puis **Valider et payer** | La page de paiement Shopify s’ouvre, en euros : Clip illustré animé 54,90 €. **Ne payez pas maintenant** (c’est le test 8). Fermez l’onglet |

## 5. Le questionnaire en francs suisses (10 min) — dépend de 4

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 5.1 | Pied de page → **Suisse**, puis `/pages/creer?view=creer` | Cartes : 34,90 CHF / 54,90 CHF / 99 CHF ; options +9,90 CHF |
| [ ] | 5.2 | Choisissez **Premium** + **Express** | Total 108,90 CHF ; la note sur la photo du Premium s’affiche |
| [ ] | 5.3 | Allez jusqu’à **Valider et payer** | Page de paiement en francs suisses (Shopify peut écrire « CHF 108.90 » : c’est normal). **Ne payez pas.** Revenez sur **France** |

## 6. Sur téléphone (20 min) — dépend de 0.1

**Ouvrir l’aperçu sur le téléphone** : Thèmes → « … » → **Partager l’aperçu** → copiez le lien et envoyez-le-vous (Notes ou email). Ouvrez-le sur l’iPhone et entrez le mot de passe de la boutique si on vous le demande.

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 6.1 | Accueil | La page ne glisse jamais sur le côté ; le menu ☰ s’ouvre et affiche « Livrée en 48 h · paroles à relire avant la création » ; les vidéos se lancent |
| [ ] | 6.2 | Questionnaire (`?view=creer`), jusqu’au récapitulatif | Le clavier ne cache pas le champ en cours. La barre du bas (total + « Continuer ») ne déborde jamais et le bouton n’est jamais coupé, même en CHF. La date et l’heure se choisissent avec les roulettes de l’iPhone |
| [ ] | 6.3 | Page cadeau de démo (`/pages/contact?view=cadeau`) | Rideau, son, vidéo en plein écran possible, boutons faciles à toucher |
| [ ] | 6.4 | Tournez le téléphone (paysage) sur l’accueil | Rien ne se casse |
| [ ] | 6.5 | Si possible : 6.1 à 6.3 sur un Android (Chrome) | Pareil |

## 7. Le mode test des paiements (5 min)

- [ ] **7.1** Shopify → **Paramètres** → **Paiements** → Shopify Payments → **Gérer** → section « Mode test » → **Activer le mode test** → **Enregistrer**.
  **Attendu** : Shopify indique que le mode test est actif.
- **Carte de test publiée par Shopify** (shopify.dev, « Test Shop Pay », liste des cartes de test de Shopify Payments) :
  - paiement accepté : Visa **4242 4242 4242 4242**, n’importe quelle date future (par ex. 12/30), n’importe quels 3 chiffres (par ex. 123), n’importe quel nom ;
  - paiement refusé : **4000 0000 0000 0341**.
- N’utilisez jamais votre vraie carte pendant ces tests.

## 8. Commande test n° 1 : Clip + cadeau (15 min) — dépend de 0.2, 4 et 7

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 8.1 | Refaites le questionnaire en **France** comme au test 4 : Clip, Adam, envoi direct à B, **À une date précise** = la date proposée (**notez-la**), « De la part de » Mamie Jo, case de remerciement cochée, **sans** Express. Au paiement : adresse A, et cochez la case des nouvelles par email (elle sert au test 13) | La page de paiement ne contient que le Clip (54,90 €). S’il y a d’autres articles : ouvrez `/cart`, retirez-les, recommencez |
| [ ] | 8.2 | Payez d’abord avec la carte refusée (0341), puis avec **4242 4242 4242 4242** | La 1re est refusée avec un message clair ; la 2e passe et la page « Merci » affiche le numéro de commande (#1001 en principe) |
| [ ] | 8.3 | Regardez la boîte A (5 min) | Email « Confirmation de commande » en français, de « Tadasong », avec le bloc « Et maintenant ? » : paroles par email sous 24 h maximum, 12 h pour répondre, livraison en 48 h ; et l’envoi à Adam (adresse B) à la date choisie |
| [ ] | 8.4 | Shopify → **Commandes** → #1001 | Commande marquée comme commande test. Sur la ligne : Prénom Adam, etc. Attributs : « Renonciation rétractation » et les champs « Cadeau – … » |
| [ ] | 8.5 | Attendez 5 minutes et rechargez la commande | Étiquette `a-ecrire` (posée par Flow) |

Puis dites à Claude : « commande test #1001 passée ».

### 8 bis. Commande test n° 2 (conseillée) : Suisse + Express (10 min)

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 8.6 | Pied de page → **Suisse**. Questionnaire : **Chanson** + **Express**, sans envoi au destinataire. Payez avec 4242 | Total 44,80 CHF (34,90 + 9,90). Email de confirmation en francs suisses |
| [ ] | 8.7 | Attendez 5 minutes | Étiquettes `a-ecrire` **et** `express` ; vous recevez l’email interne « Commande EXPRESS #1002 : à livrer sous 24 h » |

Dites à Claude : « #1002 est un test, ne la traite pas ». Revenez sur **France**.

## 9. L’email des paroles (1 h, Claude + vous) — dépend de 8

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 9.1 | Dites à Claude « traite les commandes ». Il écrit les paroles d’Adam, lance le contrôle, vous montre l’email et l’envoie après votre « oui ». Pour le test, la fenêtre est raccourcie à 30 minutes | La boîte A reçoit l’email des paroles : de « Tadasong », paroles dans le texte de l’email, heure limite de réponse, invitation à répondre « OK » ou à dire quoi changer. Sur la commande : étiquette `paroles-envoyees` et le champ « Paroles – réponse attendue avant » rempli |
| [ ] | 9.2 | Répondez depuis A en demandant un petit changement (par ex. remplacer un mot) | Votre réponse arrive dans `bonjour@tadasong.com` (Mac et iPhone). Transmettez-la à Claude |
| [ ] | 9.3 | **Claude** envoie la nouvelle version | La boîte A reçoit les paroles modifiées, avec le changement demandé et une nouvelle heure limite |
| [ ] | 9.4 | Ne répondez plus : laissez passer l’heure limite | Au passage suivant, Claude lance la création (validation tacite) |

## 10. La livraison et la page cadeau (30 min, Claude + vous) — dépend de 9

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 10.1 | **Claude** « produit » avec les fichiers de démo d’Adam (aucune génération payante), crée la page privée et vous donne son lien d’aperçu | Un lien en `https://tadasong.com/pages/cadeau-…` |
| [ ] | 10.2 | Ouvrez-le sur l’ordinateur, puis sur l’iPhone | Rideau, « Ta-da ! », « Mamie Jo t’a envoyé un cadeau », le titre, le clip complet jusqu’au bout, les paroles **modifiées** (9.3), le PDF, et « Remercier » ouvre un email adressé à A. **Aucune** date d’envoi ni l’adresse B sur la page. Dites « c’est bon » à Claude |
| [ ] | 10.3 | Boîte A : email « Ta-da ! » (Resend) | Le bouton ouvre la page ; la liste des fichiers et la date de l’envoi cadeau sont justes |
| [ ] | 10.4 | Test du « Ta-da ! » de Shopify (`NOTIFICATIONS.md` §2) | La boîte A reçoit aussi l’email Shopify « Ta-da ! Votre chanson est prête (#1001) » avec le bouton « Ouvrir la page de la chanson ». Comparez les deux et décidez (`NOTIFICATIONS.md` §2, étape C) |
| [ ] | 10.5 | Espace client : `tadasong.com` → compte, avec l’adresse A | La commande #1001 est traitée, avec le lien vers la page |
| [ ] | 10.6 | Shopify → Flow → exécutions récentes (*Recent runs*) | « Avis J+3 » est en attente (*Wait*), sans erreur rouge |
| [ ] | 10.7 | Shopify → Commandes → #1001 | Étiquette `livre` ; champ « Page cadeau » rempli |

## 11. L’email cadeau programmé, envoyé à vous-même (adresse B) — dépend de 10

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 11.1 | resend.com → **Emails** | L’email cadeau est « Scheduled » à la date notée en 8.1 |
| [ ] | 11.2 | À la date et à l’heure prévues, regardez la boîte B | « Mamie Jo t’a offert une chanson · Tadasong » arrive dans la boîte de réception (pas dans les indésirables) ; son bouton mène à la page. Tant que la boutique a son mot de passe, il faut l’entrer. Tant que le thème sur mesure n’est pas publié, ouvrez le lien dans le navigateur où l’aperçu est actif (ailleurs, vous verriez une page simple : c’est normal) |
| [ ] | 11.3 | Boîte A, quelques minutes après | Email « le cadeau est parti » |
| [ ] | 11.4 | Sur la page, cliquez « Remercier » et envoyez un mot depuis B | Le mot arrive dans la boîte A |
| [ ] | 11.5 | (Facultatif, pour ne pas attendre 48 h) Demandez à Claude d’avancer l’envoi à « dans 1 h » | Claude vous donne les étapes dans resend.com (la clé du Mac ne peut pas changer une date). L’email part à la nouvelle heure : cela teste aussi le changement de date |

## 12. Le code CADEAU10 (5 min)

- [ ] **12.1** Sur la page cadeau, cliquez « Crée la tienne –10 % », faites le questionnaire et allez jusqu’au paiement. Avant la publication du thème, ajoutez `?view=creer` à l’adresse si le questionnaire ne s’affiche pas.
  **Attendu** : au paiement, la réduction CADEAU10 (–10 %) est déjà appliquée. Ne payez pas.

## 13. La demande d’avis (3 jours après la livraison)

- [ ] **13.1** Boîte A.
  **Attendu** : un seul email de demande d’avis (seulement parce que la case des nouvelles a été cochée en 8.1). Dans Flow, aucune erreur rouge.

## 14. Ranger les tests

- [ ] **14.1** Shopify → Commandes → #1001, puis #1002 → **Rembourser** (montant total), puis **Archiver**. En mode test, aucun argent ne bouge.
- [ ] **14.2** **Claude** annule les emails encore programmés, puis garde ou supprime la page de test (`PAGE-CADEAU.md` §6), selon votre choix.
- [ ] **14.3** Dites à Claude « tests finis » : il note les résultats dans `MISE-EN-PLACE.md`.

## 15. Le jour de l’ouverture (au plus tard le 27/10), dans cet ordre

| ✓ | Test | Ce que vous faites | Résultat attendu |
|---|---|---|---|
| [ ] | 15.1 | Publiez le thème (`MISE-EN-PLACE.md` §3.6) | Dans Thèmes, « tadasong-theme-rideau » est le thème en ligne |
| [ ] | 15.2 | Donnez le modèle `creer` à la page « Créer sa chanson » (§3.7) | `https://tadasong.com/pages/creer` affiche le questionnaire (et non « Le questionnaire de commande arrive très bientôt ») |
| [ ] | 15.3 | Désactivez le mode test (Paramètres → Paiements → Shopify Payments → Gérer) | Plus aucune mention du mode test |
| [ ] | 15.4 | Retirez le mot de passe (§3.8) | `https://tadasong.com` s’ouvre sans mot de passe |
| [ ] | 15.5 | Sur l’iPhone en 4G, en navigation privée (sans être connecté à Shopify) : accueil, prix, questionnaire, liens du pied de page | Accueil Tadasong (pas Horizon), prix en €, questionnaire qui s’affiche, aucun lien vers une page introuvable |
| [ ] | 15.6 | Confidentialité de la page de test (`PAGE-CADEAU.md` §5) : ouvrez `https://tadasong.com/sitemap.xml` ; collez le lien de la page dans WhatsApp | Aucune adresse `cadeau-` dans le plan du site ; l’aperçu WhatsApp dit « Un cadeau t’attend », sans prénom |
| [ ] | 15.7 | Si le test 12 n’a pas été fait : faites-le maintenant | Réduction appliquée |
| [ ] | 15.8 | Lancez les 2 passages par jour (9 h et 19 h) | Prix normal dès le 28/10 |

**Facultatif, à votre choix** : une vraie commande de 34,90 € avec votre propre carte, puis un remboursement. Cela vérifie le vrai paiement, mais les frais de paiement (environ 2 €) ne sont pas rendus.

**Espace paroles avec IA** (en construction) : ses propres tests seront ajoutés ici quand il sera prêt.
