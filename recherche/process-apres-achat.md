# Process après achat : recommandation finale (01/10/2026)

> **Correction du 01/10/2026 (session principale) :** les domaines tadasong.com et tadasong.fr sont **déjà achetés** par la personne. Il n'y a rien à acheter : l'étape 2 consiste seulement à les **brancher à Shopify** et à authentifier l'expéditeur. La décision « où acheter le domaine » (§7, n° 3) est sans objet.


Ce document répond à la question : « As-tu fait les bons choix pour la validation des paroles ? Faut-il tout faire dans l'espace perso, ou que Claude valide lui-même ? Peut-on réduire les frais ? Y a-t-il des emails gratuits ? Brevo fait seulement l'envoi de code ? »

Il rassemble 4 recherches, 3 propositions et 2 avis critiques du 01/10/2026, ainsi qu'une relecture des fichiers du projet.

**Légende**
- **[V]** : vérifié le 01/10/2026 dans la source citée (liste en fin de fichier).
- **[P]** : lu dans un fichier du projet le 01/10/2026, pas revérifié ailleurs.
- **[S]** : supposé ou déduit, rien ne le documente.
- **[T]** : à tester sur une commande test avant le lancement.
- **[E]** : vu seulement dans un extrait de moteur de recherche.

Rien n'a été acheté, aucun compte n'a été créé et aucune modification n'a été faite dans Shopify. Les seules opérations ont été des lectures.

---

## 1. En bref

1. **On n'installe ni Proofer, ni Filemonk, ni Mechanic.** Les applis coûtent alors **0 $/mois**, au lieu de **26 à 76 $/mois** (23 à 67 €) selon le nombre de commandes. L'économie est de **312 à 912 $ par an (276 à 807 €)**.
2. **Paroles :** Claude les écrit, les relit avec une liste de contrôle et les envoie **directement dans le texte d'un email**. Le client a **24 h pour répondre** s'il veut un changement. Sans réponse, la création démarre : c'est une validation tacite. L'express n'a pas de fenêtre de relecture, pour tenir les 24 h.
3. **Emails gratuits :** les notifications Shopify (confirmation de commande, et peut-être « Ta-da ! ») plus **Resend gratuit** (3 000 emails/mois). Resend envoie les paroles et l'email cadeau, programmable jusqu'à 30 jours à l'avance. C'est Claude qui lance ces envois pendant la routine.
4. **La page privée par commande reste la page de livraison et la page cadeau.** Elle est créée au moment de la livraison, comme le prévoit déjà le code.
5. **L'espace perso Shopify vient après le lancement**, avec une petite appli privée gratuite. Avant le 27/10 : environ **4 jours de travail pour Claude** et **2 à 3 h pour vous**. Les domaines sont déjà achetés : il reste à les brancher à Shopify.

---

## 2. Le process recommandé, étape par étape

**Rythme de base :** vous lancez la routine « traite les commandes » **2 fois par jour**, à heures fixes (par exemple 9 h et 19 h, à vous de choisir). Tous les délais ci-dessous en découlent [S].

### Étape 0 : la commande (jour J)

- **Client :**
  - il remplit le questionnaire, coche la case de renonciation (déjà en place) et paie ;
  - s'il choisit l'envoi cadeau, la date choisie ne peut pas tomber avant la date de livraison garantie + 1 jour. Ce contrôle est à ajouter au questionnaire.
- **Automatique (Shopify) :** l'email **E1 « Confirmation de commande »** part. C'est une notification Shopify native, gratuite et modifiable en Liquid [V].
  - Le bloc « Et maintenant ? » est réécrit : « Vos paroles arrivent par email au plus tard le {date}. Vous aurez 24 h pour nous répondre si vous voulez un changement. Livraison au plus tard le {date}. Ajoutez {adresse d'envoi} à vos contacts. »
  - Le calcul des dates en Liquid est à vérifier dans l'aperçu [T].
- **Automatique (Flow, workflow 1 inchangé) :** l'étiquette `a-ecrire` est posée 5 minutes après le paiement. Si l'option express est prise, Flow ajoute aussi `express` et vous envoie une alerte interne [P FLOW.md §2].

### Étape 1 : les paroles (au plus tard au 2e passage après la commande, donc ≤ 24 h)

1. **Vous :** vous lancez la routine.
2. **Claude** lit la commande et écrit `paroles.txt` et `style.txt`, comme aujourd'hui [P SKILL §3–5].
3. **Claude** lance un nouveau script de contrôle, `pipeline/controle_paroles.py`, qui compare le brief et les paroles [S]. Il vérifie que :
   - chaque personne de l'entourage est citée ;
   - le prénom est écrit exactement comme saisi ;
   - aucun mot de « À éviter » n'apparaît, ni marque, ni personnage ;
   - les nombres sont écrits en lettres (chez Votre Mélodie, une date a été chantée avec le zéro [V]) ;
   - il n'y a aucune parenthèse ;
   - les accords respectent le champ « Pour » ;
   - l'âge, l'occasion et le message de fin sont présents.

   En cas de doute, Claude **pose la question dans l'email** au lieu de deviner, par exemple : « Nous avons écrit "Papy Jo" : est-ce bien ainsi que Théo l'appelle ? »
4. **Vous :** vous relisez en une minute et vous dites « envoie ». C'est conseillé au lancement, facultatif ensuite.
5. **Claude** envoie l'email **E2 « Les paroles de la chanson de Théo sont prêtes »** par **Resend**, avec un petit script et votre clé enregistrée en local. Claude ne saisit jamais la clé.
   - Les paroles sont **dans le texte de l'email**, lisibles sur téléphone, sans clic ni connexion.
   - Le prénom est écrit normalement. Le tiret (« Té-o ») est réservé à Suno.
   - Une ligne dédiée : « Le prénom sera chanté : « Té-o ». C'est bien ça ? » C'est le seul contrôle de prononciation possible **avant** Suno.
   - L'heure limite : « Tout vous plaît ? Rien à faire, on lance la création le {jour} à {heure}. Un changement ? Répondez simplement à cet email. »
   - La date de livraison garantie.
   - Les réponses arrivent dans votre boîte grâce au paramètre `reply_to` de Resend [V].
6. **Claude** programme en même temps l'email **E3 « Plus que 6 h pour relire »**, qui précise « si vous avez déjà répondu, ignorez ce message » [V : programmation Resend].
7. **Claude** passe l'étiquette à `paroles-envoyees` et note l'heure limite dans `brief.json`. Les modifications Shopify d'un passage sont groupées, pour n'avoir qu'une seule confirmation [P SKILL §2].

**Cas du mode « J'écris mes paroles » :**
- **« chanter tel quel »** : pas de fenêtre de relecture, puisque le texte vient du client. On passe directement à `valide`.
- **« adapter pour la rime »** : fenêtre normale. Claude signale dans l'email ce qu'il a changé.

### Étape 2 : la fenêtre de relecture (24 h en standard, aucune en express)

- **Le client répond** (cas rare, puisque sans réponse on lance) :
  1. L'email arrive dans votre boîte. Vous le collez à Claude, par exemple : « #1001 : il faut "Mamie Jo" ».
  2. Claude annule le rappel E3, corrige les paroles et envoie une **version 2**. Une nouvelle fenêtre de 12 h s'ouvre.
  3. **2 allers-retours sont inclus**, comme le site le promet déjà. Chaque tour peut décaler la livraison d'un jour au maximum, et c'est écrit dans l'email.
- **Le client ne répond pas :** au premier passage après l'heure limite, Claude vous demande « Aucune réponse reçue pour #1001 ? ». Vous vérifiez votre boîte, puis Claude passe l'étiquette à `valide`.
- **Pourquoi ne pas automatiser cette bascule avec Flow :**
  - Flow n'a aucun déclencheur « étiquette ajoutée » ni « métachamp modifié » [V] ;
  - de toute façon, rien ne se crée sans vous, puisque Suno se lance à la main.

### Étape 3 : la production (≤ 48 h après la fin de la relecture)

- **Vous :**
  1. Vous collez les textes dans Suno et cliquez « Create », comme aujourd'hui [P].
  2. Vous écoutez les 2 versions et **écoutez obligatoirement le prénom**.
- **Claude :**
  - Il transcrit le MP3 avec `pipeline/transcribe.py` **sans lui donner le prénom en indice**, puis compare le résultat aux paroles. La fiabilité sur une voix chantée en français reste à mesurer [T].
  - Si besoin, la correction se fait de façon ciblée avec « Replace Section » de Suno [E].
  - Pour un Clip ou un Premium, Claude annonce le coût Higgsfield, attend votre « oui », génère, puis fait le contrôle qualité, comme aujourd'hui [P TADASONG §8].
  - Il passe l'étiquette à `en-production`.
- **Client :** il ne reçoit rien à cette étape.

### Étape 4 : la livraison (Claude)

1. Claude lance `pipeline/page_cadeau.py`, dans l'ordre `preparer` → `completer` → `lier` → `verifier`, ce qui est déjà codé [P]. Le script :
   - met les fichiers dans Shopify Contenu → Fichiers, avec des noms neutres ;
   - crée la page `cadeau-` + 12 caractères aléatoires ;
   - remplit le métachamp de commande `tadasong.page_cadeau`, ainsi que `tadasong.pages_cadeau` s'il y a plusieurs chansons.
2. Claude marque la commande « exécutée » avec la mutation `fulfillmentCreate`. Deux voies possibles :
   - **Voie A, à tester en premier [T] :** l'option `notifyCustomer: true`, avec le lien de la page comme « adresse de suivi » (`trackingInfo.url`) [V doc API]. Shopify envoie alors sa notification « Confirmation d'expédition », réécrite en **E4 « Ta-da ! La chanson de Théo est prête »**. Le modèle lit le lien dans `fulfillment.tracking_urls` [V].
     - Les sources se contredisent sur ce point : une source tierce dit que cet email ne part pas pour un produit numérique.
   - **Voie B, si la voie A échoue :** exécution créée sans notification, et E4 envoyé par Resend.
3. E4 contient :
   - le bouton vers la page ;
   - le conseil « pensez à télécharger vos fichiers » ;
   - s'il y a un cadeau : « Le cadeau partira le {date} à {heure} vers {prénom}. Répondez pour modifier ou annuler. »

   **Ces informations restent dans l'email, jamais sur la page**, puisque le destinataire ouvrira la même page.
4. L'étiquette passe à `livre`.
5. **Automatique (Flow) :** le workflow 5 se déclenche désormais sur « Order fulfilled » (ce déclencheur existe [V]), attend 3 jours, puis envoie la demande d'avis par Shopify Messaging, **aux abonnés seulement** [V]. Que l'action actuelle du workflow 5 fonctionne avec ce déclencheur est [S].
6. **Ce que voit le client :**
   - l'email E4 et la page (lecteur, paroles, téléchargement MP3/MP4, WhatsApp, « Copier le lien ») ;
   - dans son espace client Shopify, la commande passe « Traitée » [V].

### Étape 5 : le cadeau programmé (voir §2.3)

### Étape 6 : après la livraison

- **Retouches :** la règle actuelle ne change pas [P TADASONG §6.2] :
  - erreur de notre part ou prénom mal prononcé : toujours gratuit ;
  - 1 retouche offerte ;
  - ensuite 9,90 €.

  Le client demande en répondant à l'email. La page garde la même adresse, et seuls les fichiers sont remplacés.
- **Ménage, toujours avec votre accord :**
  - supprimer les anciens MP4 de Fichiers, car le plan Basic est limité à 250 vidéos [V] ;
  - effacer l'email du destinataire 30 à 90 jours après la livraison [P TADASONG §6.4.8], dans Shopify et chez Resend.

### 2.1 La validation des paroles en un tableau

| | Standard | Express (option vendue « 24 h ») |
|---|---|---|
| Paroles envoyées | au plus tard au 2e passage (≤ 24 h) | pas de fenêtre : les paroles sont écrites, relues par Claude puis par vous, et la chanson est créée **dans le même passage** |
| Fenêtre de relecture | 24 h, avec un rappel 6 h avant la fin | aucune. Songfinch saute aussi cette étape pour les commandes urgentes [V] |
| Modifications avant création | 2 allers-retours, 12 h chacun | aucune avant création. Retouche gratuite si l'erreur vient de nous (règle actuelle) |
| Sans réponse | création après votre « rien reçu » | sans objet |
| Livraison affichée | une **date concrète**, « au plus tard le … » = J+4 (souvent J+3) | ≤ 24 h **après la commande** |

**Pourquoi la validation tacite, et pas les deux autres options :**
- **Le client doit valider (process actuel avec Proofer) :**
  - aucun délai maximum : si le client oublie de valider, la commande reste bloquée et le cadeau programmé risque de ne pas partir ;
  - Proofer est en anglais et passe à 9,99 $/mois dès la 11e commande [V].
- **Claude valide seul :**
  - c'est le modèle des deux leaders français (MeCantara, Votre Mélodie) [V] ;
  - mais Claude ne peut pas deviner un surnom, un lien de parenté ambigu ou un sujet sensible ;
  - une erreur découverte après Suno coûte un téléchargement sur le quota de 20/mois et change la mélodie [P TADASONG §4] ;
  - les retouches mal faites après livraison sont la 1re cause des avis négatifs de MeCantara : 9 avis sur 16 [V].
- **Validation tacite :** c'est le modèle de Songfinch (24 h) et de Songlorious (8 à 20 h, date de livraison fixe) [V].
  - Les clients attentifs corrigent avant la création.
  - Les autres ne bloquent rien.
  - La date de livraison est fixe, ce qui protège le cadeau programmé.

**Ce que la relecture du texte ne couvre pas : la prononciation.** C'est pour cela qu'on ajoute la ligne « Le prénom sera chanté : Té-o » dans l'email, l'écoute du prénom par vous et la transcription sans indice.

### 2.2 La livraison : où sont les fichiers

- **Sur la page privée de la commande :** modèle `page.cadeau`, adresse impossible à deviner, balise `noindex` déjà dans `theme/layout/theme.liquid` l.29–31 [P].
  - Point à tester **en premier** [T] : la page apparaît-elle dans `/sitemap.xml` ? Un fil de forum dit que `seo.hidden` ne serait pas pris en charge sur les pages.
- **Les fichiers sont dans Shopify Contenu → Fichiers, inclus dans le plan Basic** [V]. Limites :
  - MP3 ou PDF : 20 Mo maximum ;
  - vidéo : 1 Go maximum ;
  - 250 vidéos par boutique ;
  - 100 Go au total.
- **Fait produit à garder en tête :** Shopify demande de n'y déposer que des fichiers « intended for public access », sans informations personnelles sur les clients [V].
  - Ce qui est déjà en place : des noms de fichiers neutres et une page créée seulement à la livraison.
  - Ce qu'on ajoute : jamais la photo d'origine du Premium dans Fichiers, et un ménage régulier.
- **Pourquoi ni Filemonk ni Digital Downloads :**
  - Filemonk fait doublon : ses liens demandent une connexion, donc la page cadeau doit de toute façon héberger les fichiers dans Shopify [P PUSH-LIST l.17] ;
  - l'appli gratuite Digital Downloads attache les fichiers à la variante du produit, pas à la commande [V].

### 2.3 Le cadeau programmé

1. **À la livraison**, pour **chaque** chanson-cadeau (une commande peut en contenir plusieurs), Claude regarde la date choisie :
   - **« Dès que c'est prêt »** : envoi immédiat par Resend.
   - **Date dans les 30 jours** : envoi programmé avec `scheduled_at` [V] et une clé anti-doublon valable 24 h [V].
     - Claude note l'identifiant Resend dans le métachamp `tadasong.cadeau_envoi`, puis `cadeau_envoi_2`, etc., comme le prévoyait déjà le code Mechanic. Il pose l'étiquette `cadeau-programme`.
     - Il programme aussi, à la même heure, l'email **« Votre cadeau vient de partir »** pour l'acheteur.
   - **Date à plus de 30 jours** : étiquette `cadeau-a-programmer`. À chaque passage, la routine affiche ces commandes et programme l'envoi dès que la date entre dans les 30 jours. N'importe quel passage pendant ces 30 jours suffit.
2. **Resend envoie lui-même** à l'heure choisie : le Mac peut être éteint [V].
3. **Modifier la date ou annuler :** l'acheteur répond à l'email E4.
   - Pour changer la date, Claude **modifie** l'envoi (`update`).
   - Il ne l'annule que si le cadeau est vraiment annulé : **un email annulé ne peut plus être reprogrammé** [V].
4. **Après l'envoi :** Claude vérifie l'état de l'email chez Resend et pose l'étiquette `cadeau-envoye`. La lecture de cet état par l'API est [S].
5. **Contenu de l'email :** le texte de `boutique/EMAILS.md` §5 [P].
   - Aucun pixel : le suivi des ouvertures et des clics est désactivé par défaut chez Resend [V].
   - Le texte doit rester clair, car la politique d'usage de Resend interdit les messages non sollicités [V].
6. **Solutions de repli, dans l'ordre :**
   - Brevo gratuit, mais il ne programme qu'à 72 h [V] ;
   - le bouton WhatsApp ou « Copier le lien » de la page, pour que l'acheteur envoie lui-même ;
   - Mechanic (essai de 15 jours, code déjà écrit) ;
   - plus tard, un Cloudflare Worker gratuit pour une automatisation totale [V].
7. **Pas faisable sans serveur :** prévenir l'acheteur quand le cadeau est ouvert (TADASONG §6.4.7). Reporté.

### 2.4 Les emails : qui les envoie et comment c'est gratuit

| # | Email | Envoyé par | Quand | Pourquoi c'est gratuit |
|---|---|---|---|---|
| E1 | Confirmation de commande + « Et maintenant ? » | Notification Shopify | Paiement (automatique) | Incluse dans le plan (aucun tarif affiché [S]) |
| E2 | Paroles prêtes (+ version 2 si besoin) | Resend, script lancé par Claude | Étape 1 | Resend Free : 3 000/mois, 100/jour [V] |
| E3 | Rappel « plus que 6 h » | Resend, programmé en même temps qu'E2 | Heure limite − 6 h (annulé si le client répond) | Idem |
| E4 | « Ta-da ! » avec le lien de la page | Notification Shopify « Confirmation d'expédition » réécrite (voie A [T]), sinon Resend (voie B) | Livraison | Incluse, ou Resend Free |
| E5 | Cadeau au destinataire | Resend, programmé | Date choisie | Resend Free |
| E6 | « Votre cadeau vient de partir » (acheteur) | Resend, programmé | Même heure qu'E5 | Resend Free |
| E7 | Demande d'avis J+3 | Shopify Messaging via Flow | Order fulfilled + 3 jours, abonnés seulement | 10 000/mois gratuits [V] |
| Interne | Alerte express | Flow « Send internal email » | Automatique | Gratuit [V] |

Cela fait 3 à 5 emails Resend par commande, donc environ 20 à 30 commandes par jour avant la limite de 100 emails/jour. Le quota Suno (20 téléchargements/mois sur Pro [P]) bloquera bien avant.

### 2.5 Vos gestes, commande par commande

**Aujourd'hui, avec le process prévu :** environ 10 gestes répartis sur 5 outils (Shopify, Proofer, Flow, Filemonk, Mechanic).

**Avec le process recommandé :**
- lancer la routine 2 fois par jour (un seul lancement pour toutes les commandes) ;
- approuver une modification groupée par passage ;
- relire les paroles en une minute ;
- faire Suno et écouter le prénom ;
- dire « oui » au coût Higgsfield (Clip et Premium) ;
- relayer les rares réponses des clients ;
- confirmer « rien reçu » avant une validation tacite.

### 2.6 Et l'espace perso ?

- **Aujourd'hui :** l'espace client Shopify (connexion par un code à 6 chiffres, ou par Shop, Google ou Facebook) affiche la liste des commandes et leur statut d'exécution. Il n'affiche ni les paroles, ni nos étapes, ni un bouton « Je valide » [V].
- **Pour y ajouter ces éléments, il faut une petite appli privée** [V] :
  - gratuite, hébergée par Shopify, sans serveur et sans revue Shopify ;
  - elle peut ajouter un bouton « Ma chanson » dans le menu de chaque commande, avec un lien direct vers la page ;
  - elle peut afficher un bloc d'avancement sur la page de statut ;
  - elle permet un vrai « Je valide », qui écrit un métachamp de commande.
- **Ses limites :**
  - le client doit se connecter pour utiliser un bouton d'action [V] ;
  - les extensions de l'espace client n'ont pas de lecteur audio ou vidéo [V, vérification antérieure] ;
  - comptez 1 à 3 jours de code [S]. De votre côté : créer un compte développeur (gratuit [S]) et installer l'appli par un lien.
- **Recommandation :** après le lancement (vers le 10/11 si la V1 tourne bien, sinon en janvier). Avec la validation tacite, elle n'est pas nécessaire pour lancer.

---

## 3. « Brevo fait seulement l'envoi de code ? » et « y a-t-il des emails gratuits ? »

**Brevo : non, il ne sert pas qu'aux codes.**
- Son offre gratuite envoie **300 emails par jour, newsletters ET emails liés à une commande** (paroles, livraison, cadeau), par API ou SMTP. Le texte exact : « Daily email volume (campaigns & transactional) : 300 emails/day » [V brevo.com/pricing, 01/10/2026].
- Le compte doit d'abord être approuvé par Brevo avant de pouvoir envoyer [V, même page].
- **Sa limite pour nous :** un envoi ne se programme que **72 h à l'avance au maximum** [V developers.brevo.com, 01/10/2026]. Il ne convient donc pas pour un cadeau prévu plusieurs semaines plus tard.
- Le logo « Sent with Brevo » sur les emails transactionnels gratuits : rien d'officiel ne tranche [T].
- L'appli Shopify officielle de Brevo est « not currently available » [V apps.shopify.com/sendinblue, 01/10/2026].
- **Rôle chez nous :** solution de secours.

**Oui, il y a des emails gratuits, et ils suffisent pour Tadasong :**

| Service | Gratuit | Envoi programmé | Pour nous |
|---|---|---|---|
| **Notifications Shopify** | inclus dans le plan [S : aucun tarif affiché] | non | Confirmation de commande et, si le test passe, « Ta-da ! ». Uniquement vers l'acheteur [V help.shopify.com, 01/10/2026] |
| **Resend** | **3 000/mois, 100/jour**, 3 domaines [V resend.com/pricing, 01/10/2026] | **jusqu'à 30 jours**, modifiable et annulable, **par l'API seulement** (pas en SMTP) [V resend.com/docs, 01/10/2026] | **Le service principal :** paroles, rappel, cadeau, « Ta-da ! » de secours. Il exige un domaine vérifié [V]. `reply_to` existe [V]. Aucun suivi par défaut [V]. Réception d'emails incluse [V] |
| **Brevo** | 300/jour [V] | 72 h [V] | Secours |
| **Shopify Messaging** | 10 000/mois [V] | campagnes | **Marketing seulement, aux abonnés** [V]. Ni paroles, ni cadeau. Garder pour l'avis J+3 et le Black Friday |
| MailerSend | 500/mois [V] | 72 h [V] | Non |
| Mailjet | 6 000/mois, 200/jour [V] | aucune programmation trouvée [S] | Non |
| Postmark / SMTP2GO | 100/mois / 1 000/mois [V] | non mentionnée | Non |

**Ce que Shopify ne sait pas faire seul sur le plan Basic** (vérifié le 01/10/2026) :
- Flow ne peut pas appeler Resend ou Brevo : l'action « Send HTTP request » est réservée aux plans Grow, Advanced et Plus [V] ;
- l'email interne de Flow ne va qu'au personnel de la boutique [V] ;
- le « Wait » de Flow ne sait pas attendre jusqu'à une date précise [V].

C'est pour cela que Claude déclenche les envois pendant la routine.

**Recevoir les emails sur `@tadasong.com`** (les réponses des clients) :
- si le domaine est **géré par Shopify**, Shopify propose des adresses qui transfèrent vers Gmail, en nombre illimité [V help.shopify.com/…/email-forwarding, 01/10/2026]. Cette page ne dit pas si c'est gratuit [S] ;
- dans tous les cas, les réponses aux emails Resend peuvent aller directement vers votre Gmail grâce à `reply_to` [V].

---

## 4. Les coûts : prévu aujourd'hui vs recommandé

Taux BCE du 01/10/2026 : **1 € = 1,1298 $**. Les prix des applis sont en dollars sur la facture Shopify [V fiches App Store, 01/10/2026].

| Outil | Rôle | Prévu ($/mois) | Prévu (€/mois) | Recommandé ($/mois) | Recommandé (€/mois) |
|---|---|---|---|---|---|
| Proofer | validation des paroles | 0 (≤ 10 commandes) / 9,99 (≤ 50) / 29,99 (≤ 100) / 49,99 (≤ 300) | 0 / 8,84 / 26,54 / 44,25 | **0** (non installé) | **0** |
| Filemonk Lite | un fichier par commande | 10,00 | 8,85 | **0** (non installé) | **0** |
| Mechanic | email cadeau programmé | 16,00 | 14,16 | **0** (gardé en plan B) | **0** |
| Resend Free | paroles, rappel, cadeau, « Ta-da ! » de secours | — | — | 0 (Pro à 20 $ = 17,70 € seulement au-delà de 100 emails/jour) | 0 |
| Brevo Free | secours | — | — | 0 | 0 |
| Shopify Flow | `a-ecrire`, alerte express, avis J+3 | 0 | 0 | 0 | 0 |
| Shopify Messaging | avis J+3, Black Friday | 0 (≤ 10 000/mois) | 0 | 0 | 0 |
| Notifications Shopify | confirmation (+ « Ta-da ! ») | 0 [S] | 0 | 0 [S] | 0 |
| Shopify Fichiers | MP3 / MP4 | 0 (inclus) | 0 | 0 | 0 |
| Facebook & Instagram, TikTok | pixels (pubs payées à part) | 0 | 0 | 0 | 0 |
| Appli privée d'espace client | après le lancement | — | — | 0 [V : aucun frais documenté] | 0 |
| **Sous-total applis** | | **26,00 / 35,99 / 55,99 / 75,99** | **23,01 / 31,86 / 49,56 / 67,26** | **0** | **0** |
| Shopify Basic | la boutique | 39 [S], ou 29 en annuel [S] | 36 € affichés, ou 27 € en annuel [V shopify.com/pricing] | identique | identique |
| Domaine .com + .fr | indispensable dans les deux cas (Resend exige un domaine vérifié [V]) | ≈ 1,9–2,4 | ≈ 1,7–2,1 (20–25 €/an [P]) | identique | identique |

**Totaux mensuels, avec Shopify Basic à 39 $ [S] et sans le domaine :**

| Commandes par mois | Prévu | Recommandé |
|---|---|---|
| ≤ 10 | 65,00 $ (57,53 €) | **39 $ (34,52 €)** |
| 11 à 50 | 74,99 $ (66,37 €) | **39 $ (34,52 €)** |
| 51 à 100 (Black Friday, Noël) | 94,99 $ (84,08 €) | **39 $ (34,52 €)** |
| 101 à 300 | 114,99 $ (101,78 €) | **39 $ (34,52 €)** |

**Économie : 26 à 76 $/mois, soit 312 à 912 $/an (276 à 807 €).**

Le process lui-même ne coûte rien par commande. Restent les coûts de production habituels, d'après TADASONG §4 [P] :
- frais de paiement d'environ 5,4 % + 0,30 $ (calculés pour Stripe ; le taux Shopify Payments n'est pas vérifié) ;
- Suno : environ 0,45 € par chanson ;
- Higgsfield : environ 0,20 € pour un Clip, 3 à 4 € pour un Premium.

---

## 5. Ce qu'il faut construire avant le 27/10 (dans l'ordre)

| # | Tâche | Qui | Effort [S] |
|---|---|---|---|
| 1 | Trancher les 3 décisions du §7 | Vous | 10 min |
| 2 | Brancher le domaine déjà acheté à Shopify et authentifier l'expéditeur Shopify : enregistrements CNAME + **un seul** DMARC [V]. **C'est sur le chemin critique** : sans domaine, ni Resend, ni authentification | Vous, guidé par Claude | 30 min |
| 3 | **Test n°1 :** une page `cadeau-` de test apparaît-elle dans `/sitemap.xml` ? (`seo.hidden` sur une page [T]) | Claude + vous | 15 min |
| 4 | Créer le compte Resend gratuit, ajouter le sous-domaine d'envoi (ex. `mail.tadasong.com`, recommandé par Resend [V]) et ses enregistrements DKIM/SPF/DMARC, puis enregistrer la clé dans un fichier local | Vous | 30 min |
| 5 | `pipeline/emails_resend.py` : envoyer, programmer, modifier, annuler, lire l'état ; clé anti-doublon ; `reply_to` ; aucun suivi. Modèles en français aux couleurs « Lever de rideau » : paroles, version 2, rappel, « Ta-da ! » de secours, cadeau, « cadeau parti » | Claude | 1 j |
| 6 | `pipeline/controle_paroles.py` : liste de contrôle stricte + questions au client en cas de doute | Claude | 0,5 j |
| 7 | Notifications Shopify : « Et maintenant ? » avec les dates dans la confirmation ; « Confirmation d'expédition » réécrite en « Ta-da ! » | Claude écrit, vous collez | 0,5 j |
| 8 | Réécrire le skill `commandes` : §1 étapes, §6 PDF (devenu facultatif), §7 validation tacite et heures limites, §9 livraison avec exécution + Resend, §10 récapitulatif. Plus la liste « cadeaux à programmer » | Claude | 0,5 j |
| 9 | Textes du site + date minimale du cadeau dans le questionnaire (liste complète ci-dessous) | Claude | 0,5 j |
| 10 | Flow : garder le workflow 1 ; ne pas créer les workflows 2 à 4 ; passer le workflow 5 sur « Order fulfilled » + attente de 3 jours | Vous, guidé par Claude | 15 min |
| 11 | Mettre à jour la documentation (§6 ci-dessous) | Claude | 0,5 j |
| 12 | Commande test et tests (liste au §8) | Vous + Claude | 0,5 j pour Claude, 1–2 h pour vous |
| — | Page privée par commande lisant ses métachamps de page | Claude | déjà en cours, non compté |

**Total : environ 4 jours pour Claude et 2 à 3 h pour vous.** Il reste 26 jours avant le 27/10.

**Textes du site à rendre cohérents avec le nouveau process** (lus le 01/10/2026) :
- `theme/templates/index.json` l.11, 46, 222, 247, 252–253, 296, 313, 363 (« Livrée en 24 h après validation »), 404 (« Rien ne part avant que les paroles soient validées »), 526, 574 et 594 ;
- `theme/sections/header.liquid` l.46 (« Livrée en 48 h · paroles validées avant la création ») ;
- `theme/sections/how-it-works.liquid` l.72, 87 (« Paroles à valider (acte II) »), 127 (« Rien n'est créé sans votre accord ») et 128 (« En 48 h ») ;
- `theme/sections/faq.liquid` l.37 et l.52.
- **Point de cohérence, pas un avis juridique :** la FAQ (faq.liquid l.52, index.json l.574) présente « rien n'est composé avant que vous ayez validé les paroles » comme la contrepartie de la case de renonciation. Avec la validation tacite et l'express sans fenêtre, ce texte ne décrit plus le process. Claude proposera une formulation qui colle aux faits (par exemple « vous pouvez relire et corriger les paroles avant la création »), et c'est vous qui décidez du texte.

**Point à régler aussi avant le 27/10 : la photo du Premium.**
- Le site promet « un lien sécurisé » pour l'envoyer après l'achat (index.json l.550), mais aucun outil n'est défini, ni avant ni après ce changement [P SKILL l.266].
- La piste la plus simple [S] : les deux cases à cocher dans le questionnaire (en propriétés de ligne, comme le reste), et la photo envoyée en réponse à l'email des paroles. Elle arrive alors dans votre boîte, ne va jamais dans Shopify Fichiers et est supprimée 30 jours après la livraison.
- Ce n'est pas un vrai « lien sécurisé » : le texte du site serait à ajuster. À trancher avec Claude, environ 0,25 j.

**Ce qui peut attendre (après le lancement, idéalement avant le Black Friday) :**
- l'appli privée d'espace client (bouton « Ma chanson », bloc d'avancement, vrai « Je valide », « Modifier l'envoi du cadeau ») : 1 à 3 jours ;
- une page « Mes chansons » dans le thème, en lecture seule, qui dépend de `customer.orders` avec les nouveaux comptes clients [T] ;
- la lecture des réponses par Claude via la réception Resend, pour supprimer votre relais. La réception est incluse [V], le moyen de lecture est [S] ;
- Shopify Forms enregistré en métaobjets, avec Flow « Metaobject entry created » [T] ;
- un Cloudflare Worker pour les cadeaux à plus de 30 jours sans routine ;
- la notification « cadeau ouvert », le parrainage et le bouton « Offrir par email » après la livraison (en V1, l'acheteur répond à l'email).

---

## 6. Ce qu'on abandonne, et ce qui reste valable

### On abandonne (sans rien supprimer : archive ou réécriture)

- **Proofer** :
  - `boutique/GUIDE-APPLIS.md` §2 ;
  - `boutique/EMAILS.md` §2, 2-bis et 2-ter (envoi par Proofer). Leurs textes servent de base aux emails E2 et E3 ;
  - `.claude/skills/commandes/SKILL.md` §7 ;
  - le PDF comme épreuve à valider. `paroles_pdf.py` reste utile pour l'option « paroles illustrées » et comme fichier livré.
- **Filemonk Lite** :
  - `GUIDE-APPLIS.md` §3 ;
  - `EMAILS.md` §4, version Filemonk (le texte est réutilisé pour E4) ;
  - `SKILL.md` §9, étape 2.
- **Mechanic** :
  - `GUIDE-APPLIS.md` §4, y compris la demande d'autorisation d'envoi, devenue inutile ;
  - `boutique/MECHANIC-cadeau.md` et `boutique/mechanic/tadasong-cadeau.liquid` sont **gardés en archive, comme plan B** (essai de 15 jours, code prêt) ;
  - la description du métachamp `tadasong.cadeau_envoi`, « rempli par Mechanic (ne pas modifier) » (GUIDE-APPLIS l.41), est à changer.
- **Flow** :
  - les boutons manuels 2 à 4 (`boutique/FLOW.md` §4 à §6) ;
  - le bouton 5, qui devient automatique sur « Order fulfilled » (§7) ;
  - la routine du §11 est à réécrire.
- **Autres** :
  - `EMAILS.md` §3 « Paroles validées » : supprimé, plus d'email à l'étape de production ;
  - l'« Ordre conseillé » de `GUIDE-APPLIS.md` §0 (installer Proofer, Filemonk et Mechanic vers le 13–15/10) : obsolète.
- **Mentions à corriger** :
  - `CLAUDE.md` l.9 (« Applis prévues : Proofer, Filemonk Lite, Mechanic ») ;
  - `TADASONG.md` §6.2, §6.3, §6.4 et §12 ;
  - `theme/PUSH-LIST.md` l.17 (« lu par Mechanic ») ;
  - `pipeline/page_cadeau.py` l.21 et l.623 (« lien lu par Mechanic », « 5 · → Livré ») ;
  - `pipeline/paroles_pdf.py` l.3 (« Proofer »).

### Ce qui reste valable

- **Le questionnaire, le paiement et la case de renonciation.**
- **Toute la page privée par commande en cours de construction**, sans changement de fond :
  - l'adresse `cadeau-` + 12 caractères aléatoires (`pipeline/handle_cadeau.py`) ;
  - le `noindex` conditionnel (`theme/layout/theme.liquid` l.29–31) ;
  - `pipeline/page_cadeau.py` (`preparer`, `completer`, `lier`, `verifier`, `nettoyer`) et `staged_upload.py` ;
  - les fichiers dans Shopify Fichiers avec des noms neutres ;
  - les métachamps de commande `tadasong.page_cadeau` et `tadasong.pages_cadeau` (plusieurs chansons) ;
  - la lecture des métachamps de page par la section `gift-reveal` (travail en cours, PUSH-LIST l.17) ;
  - le code CADEAU10.
- **Trois ajustements seulement :**
  1. la page est toujours créée **à la livraison** (pas plus tôt) : la surprise est préservée et les données restent en ligne moins longtemps ;
  2. elle n'affiche **aucune information réservée à l'acheteur**, comme la date d'envoi ou l'email du destinataire ;
  3. le lien n'est plus lu par Mechanic, mais par le script Resend et la notification « Ta-da ! ».
- **Flow workflow 1, Shopify Messaging et les pixels Meta et TikTok.**
- **Les étiquettes actuelles :** `a-ecrire` → `paroles-envoyees` → `valide` → `en-production` → `livre`, et `cadeau-envoye`. On ajoute `cadeau-programme` et `cadeau-a-programmer`.
- **Les textes de `EMAILS.md`** §1, §4, §5 et §6, à adapter.

---

## 7. Les décisions qui vous reviennent

> **Décisions de la personne (01/10/2026)** : 1) validation **tacite** ; 2) on **garde « Livraison en 48 h »** → fenêtre de **12 h** (et non 24 h) et 2 passages par jour sans exception ; 3) domaines achetés chez **OVH** (DNS chez OVH). Voir TADASONG.md §13.

1. **Comment valider les paroles ?**
   - **Ma recommandation : validation tacite**, avec 24 h pour répondre en standard, et un express sans fenêtre (la chanson est créée dans le même passage).
   - Alternatives :
     - garder une validation obligatoire par le client : délai sans maximum, cadeau qui peut rester bloqué ;
     - ne rien faire valider, comme MeCantara et Votre Mélodie : plus rapide, mais les erreurs sont découvertes après Suno.
2. **Quels délais afficher, et combien de passages par jour ?**
   - **Ma recommandation :** 2 passages par jour à heures fixes.
     - En standard : une date concrète, « livrée au plus tard le … », soit J+4, souvent J+3.
     - En express : « livrée en 24 h après la commande ». Le nom de l'option reste exact.
   - Si vous ne pouvez faire qu'un passage par jour : afficher J+5 et suspendre l'express.
   - Dans les deux cas, Claude réécrit les textes du site listés au §5.
3. **Où acheter le domaine ?** C'est une dépense d'environ 20 à 25 €/an pour .com + .fr [P], nécessaire dans tous les cas.
   - **Ma recommandation : comparer le prix le jour de l'achat.**
     - Si Shopify n'est pas plus cher que de quelques euros, l'acheter via Shopify : le DNS se gère dans l'admin, les emails Shopify sont authentifiés automatiquement [V], et le transfert d'adresses `@tadasong.com` vers Gmail est possible [V, gratuité non confirmée].
     - Sinon, prendre le moins cher. Les réponses aux emails Resend iront quand même vers Gmail grâce à `reply_to` [V].

---

## 8. Ce qui n'est pas encore vérifié

**À tester sur une commande test, dans cet ordre :**
1. La page `cadeau-` apparaît-elle dans `/sitemap.xml` ? (`seo.hidden` sur une page) [T]
2. La notification « Confirmation d'expédition » part-elle pour un produit numérique, avec `fulfillmentCreate` + `notifyCustomer` ? Les sources se contredisent [T]. Le lien de suivi s'affiche-t-il dans l'espace client ? [S]
3. La programmation Resend fonctionne-t-elle sur l'offre gratuite ? La documentation ne mentionne aucune restriction, mais le bloc « Free » de la page tarifs n'en parle pas [T].
4. Les emails Resend et Shopify arrivent-ils dans Gmail et Outlook, hors spam ? [T]
5. Les dates calculées en Liquid s'affichent-elles correctement dans la confirmation de commande ? [T]
6. Que vaut la transcription `transcribe.py` sans indice sur 2 ou 3 démos de `assets/demos/` ? [T]

**Supposé, ou sources contradictoires :**
- La lecture des métachamps de commande dans les notifications Shopify est contradictoire (doc des variables : oui ; employé Shopify, 25/11/2024 : non). On ne s'appuie pas dessus : le lien passe par l'adresse de suivi.
  - Si un jour on passe par les attributs de commande : `customAttributes` **écrase** tous les attributs existants [V].
- Le déclencheur « Order fulfilled » se lance-t-il quand Claude crée l'exécution par l'API ? L'action « avis » du workflow 5 marche-t-elle avec ce déclencheur ? [S]
- Lecture de l'état d'un email programmé par l'API Resend [S].
- Prix de Shopify Basic en dollars (39 $, ou 29 $ en annuel) [S] ; taux de frais Shopify Payments [S].
- Gratuité du transfert d'emails Shopify [S] et du compte développeur Shopify [S].
- Logo Brevo sur les emails transactionnels gratuits [T].
- Notifications Shopify non facturées [S] ; aucune limite de volume documentée.
- Nombre maximum de pages par boutique : seules des sources tierces en parlent.
- « Replace Section » de Suno [E].
- Faisabilité d'un Premium (3D) en express 24 h [S] : à surveiller, et à réserver si besoin aux packs Chanson et Clip.
- Toutes les durées de travail (jours de Claude, heures pour vous) sont des estimations [S].

---

## Sources (toutes consultées le 01/10/2026)

**Shopify : emails et notifications**
- https://help.shopify.com/en/manual/fulfillment/setup/notifications/customer-notifications
- https://help.shopify.com/en/manual/fulfillment/setup/notifications/email-variables
- https://help.shopify.com/en/manual/fulfillment/setup/notifications/customizing-notification-template
- https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/setup-your-email
- https://help.shopify.com/en/manual/domains/managing-domains/edit-dns-settings
- https://help.shopify.com/en/manual/domains/managing-domains/email-forwarding
- https://community.shopify.dev/t/are-order-metafields-accessible-in-email-notifications/2920 (message d'un employé Shopify du 25/11/2024)

**Shopify : API**
- https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/FulfillmentV2Input
- https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/OrderInput
- https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderInvoiceSend
- https://help.courses-plus.com/en/article/how-to-fulfill-digital-products-and-courses-in-shopify-1pd2r21/ (source tierce du 27/05/2025)

**Shopify Flow**
- https://help.shopify.com/en/manual/shopify-flow
- https://help.shopify.com/en/manual/shopify-flow/reference/triggers
- https://help.shopify.com/en/manual/shopify-flow/reference/triggers/scheduled-time
- https://help.shopify.com/en/manual/shopify-flow/reference/actions/wait
- https://help.shopify.com/en/manual/shopify-flow/reference/actions/send-http-request
- https://help.shopify.com/en/manual/shopify-flow/reference/actions/send-email
- https://help.shopify.com/en/manual/shopify-flow/reference/actions/send-order-invoice
- https://help.shopify.com/en/manual/shopify-flow/reference/actions/fulfillment-order-mark-as-fulfilled

**Shopify Messaging**
- https://apps.shopify.com/shopify-messaging
- https://help.shopify.com/en/manual/promoting-marketing/create-marketing/shopify-messaging/email/email-delivery
- https://help.shopify.com/en/manual/promoting-marketing/create-marketing/shopify-messaging/email/pricing

**Espace client et appli privée**
- https://help.shopify.com/en/manual/customers/customer-accounts
- https://shopify.dev/docs/apps/build/customer-accounts
- https://shopify.dev/docs/api/customer-account-ui-extensions/2026-10-rc/targets/order-actions
- https://shopify.dev/docs/apps/build/customer-accounts/metafields
- https://shopify.dev/docs/apps/build/customer-accounts/order-status-page
- https://shopify.dev/docs/apps/launch/distribution/select-distribution-method
- https://shopify.dev/docs/apps/build/app-extensions/build-extension-only-app

**Thème, formulaires et référencement**
- https://shopify.dev/docs/api/liquid/objects/order
- https://shopify.dev/docs/api/liquid/objects/customer
- https://shopify.dev/docs/storefronts/themes/customer-engagement/add-contact-form
- https://shopify.dev/docs/apps/build/marketing/optimize-storefront-seo
- https://changelog.shopify.com/posts/shopify-forms-submissions-stored-in-metaobjects

**Fichiers et téléchargements**
- https://help.shopify.com/en/manual/shopify-admin/productivity-tools/file-uploads
- https://apps.shopify.com/digital-downloads

**Applis et prix**
- https://apps.shopify.com/proofer
- https://apps.shopify.com/filemonk
- https://apps.shopify.com/mechanic
- https://lightward.inc/pricing
- https://apps.shopify.com/approvepro
- https://apps.shopify.com/sendinblue
- https://www.shopify.com/pricing

**Resend**
- https://resend.com/pricing
- https://resend.com/docs/dashboard/emails/schedule-email
- https://resend.com/docs/api-reference/emails/send-email (paramètres `reply_to` et `scheduled_at`)
- https://resend.com/docs/knowledge-base/account-quotas-and-limits
- https://resend.com/docs/dashboard/domains/introduction
- https://resend.com/docs/dashboard/domains/tracking
- https://resend.com/docs/dashboard/emails/idempotency-keys
- https://resend.com/legal/acceptable-use

**Brevo**
- https://www.brevo.com/pricing/
- https://www.brevo.com/free-smtp-server/
- https://developers.brevo.com/docs/schedule-batch-sendings
- https://developers.brevo.com/docs/send-a-transactional-email

**Autres services d'emails et planificateurs**
- https://www.mailersend.com/pricing
- https://www.mailjet.com/pricing/
- https://www.smtp2go.com/pricing/
- https://postmarkapp.com/pricing
- https://developers.cloudflare.com/workers/platform/limits/

**Concurrents et avis clients**
- https://support.songfinch.com/hc/en-us/articles/40898921951003
- https://support.songfinch.com/hc/en-us/articles/17016012257563
- https://www.songlorious.com/faq
- https://votremelodie.com/
- https://fr.trustpilot.com/review/votremelodie.com (avis 1 à 3★)
- https://mecantara.com/
- https://fr.trustpilot.com/review/mecantara.com (avis 1 à 3★)
- https://help.suno.com/en/articles/3271873 [E]

**Taux de change :** BCE, 1 € = 1,1298 $ (01/10/2026).

**Fichiers du projet relus [P] :**
- `TADASONG.md`, `CLAUDE.md`
- `boutique/GUIDE-APPLIS.md`, `EMAILS.md`, `FLOW.md`, `MECHANIC-cadeau.md`
- `.claude/skills/commandes/SKILL.md`
- `pipeline/page_cadeau.py`, `handle_cadeau.py`
- `theme/PUSH-LIST.md`, `theme/layout/theme.liquid`, `theme/templates/index.json`
- `theme/sections/header.liquid`, `how-it-works.liquid`, `faq.liquid`
- `recherche/verification-shopify-faisabilite.md`, `verification-app-site-cadeau.md`
