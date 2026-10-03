# Parcours par pack, emails, Suno, durées, coûts et marges (02/10/2026)

> Réponses aux 5 questions de la personne du 02/10/2026. Synthèse de 4 recherches faites le même jour, plus une relecture des fichiers du projet.
> **Légende** : **[V]** = vérifié le 02/10/2026 (source officielle, fichier du projet, DNS, mesure ffprobe ou connecteur en lecture seule) · **[S]** = supposé (source tierce, calcul, ou à confirmer par un test) · **[T]** = à tester.
> **Rien n'a été dépensé, généré, acheté, envoyé ni modifié.** Seul ce fichier a été écrit. Higgsfield a seulement été lu (balance, transactions, plans, modèles) : solde inchangé, **87,75 crédits**.
> Pas de conseil juridique ni fiscal. Quand des conditions d'utilisation sont citées, c'est comme un fait (« le texte dit… »), sans interprétation.

---

## 0. En bref

1. **Parcours adapté au pack ?** Oui. La routine lit le pack sur la commande et change les paroles, le visuel, les crédits, la page cadeau et l'email de livraison. Le questionnaire, l'email des paroles et Suno sont les mêmes pour tous.
2. **Spam ?** La configuration technique est bonne [V] : Shopify et Resend sont authentifiés sur `tadasong.com` (SPF, DKIM, DMARC). Le vrai risque vient d'ailleurs : le domaine n'a qu'un jour (créé le 01/10/2026 [V]), et l'email cadeau E4 ressemble à une arnaque. Personne ne peut garantir 0 % de spam, mais il y a des secours.
3. **Automatiser Suno ?** Ce n'est pas possible dans les règles. Suno n'a pas d'API publique [V], et ses conditions interdisent les robots [V]. La meilleure piste automatisable et autorisée est **ElevenLabs Music** (API officielle, environ 0,70 € par chanson), à condition de réussir un test d'écoute et d'obtenir 2 confirmations écrites du support. Secours : Mureka.
4. **Durées ?** Le client ne choisit rien : c'est la même durée pour tout le monde. Chanson : 2 à 3 min (c'est écrit). Clip : toute la chanson (ce n'est écrit nulle part). Premium : la chanson entière, plus un **dessin animé d'environ 45 s seulement**. Ce n'est écrit nulle part, et une note du site laisse même croire le contraire.
5. **Marges** : entre 86 et 93 % selon le pack, frais de paiement compris. Le Premium coûte environ **80 crédits ≈ 4 €** (mesuré sur la démo d'Adam). Le premier frein est le **quota Suno de 20 téléchargements par mois**, pas Higgsfield.

---

## 1. Le parcours est-il adapté à chaque pack ?

**Oui.** Qui le fait : la **routine cloud** (Claude, à 9 h et 19 h, sans le Mac). Elle lit le pack de chaque commande dans Shopify et suit les règles prévues pour ce pack (`.claude/skills/commandes-cloud/SKILL.md` et `.claude/skills/commandes/SKILL.md` §4, §8 et §9) [V]. La routine est créée mais **désactivée** tant que les essais ne sont pas faits (TADASONG §13) [V].

| Étape | Chanson (34,90 €) | Clip illustré (54,90 €) | Premium 3D (99 €) |
|---|---|---|---|
| Questionnaire | commun | commun | commun + photo facultative envoyée après l'achat |
| Paroles | ≈ 28 à 32 vers, structure classique | pareil, mais chaque vers doit pouvoir devenir une image (12 à 15 scènes) | couplet 1 puis **refrain tout de suite** (le dessin animé couvre ce début), style `no intro, vocals start immediately` |
| Email des paroles (E2) et fenêtre de 12 h | commun | commun | commun |
| Suno (toi, sur l'iPhone) | 1 chanson | 1 chanson | 1 chanson |
| Visuel | pochette (0,25 crédit) | pochette + 1 image de référence + 12 à 15 scènes, **automatique** jusqu'à 6 crédits | avatar + 6 à 8 images + plans Kling, **≈ 66 à 110 crédits, jamais sans ton « Oui »** dans l'Atelier |
| Ce qui est livré | MP3 + pochette + PDF | MP3 + clip MP4 + PDF | MP3 + dessin animé MP4 + PDF |
| Page cadeau | lecteur audio sur la pochette | vidéo du clip | vidéo du dessin animé |
| Email « Ta-da ! » (E3) | cite « la chanson en MP3 » et le PDF | ajoute « le clip en MP4 » | ajoute « le dessin animé en MP4 » |
| Délai promis 48 h (pire cas calculé) | ≈ 39 h 30 | ≈ 42 h | ≈ 42 h **si ton Oui arrive à temps** |

Sources : SKILL commandes §4 (tableau « Longueur selon le pack »), §8 et §9.1 ; `pipeline/email_resend.py` (fonction `telechargements`) ; `pipeline/page_cadeau.py` ; TADASONG §13 [V].

**Options**
- **Express 24 h** : pas de fenêtre de 12 h. La création part dans le même passage.
- **Paroles illustrées** : PDF avec une image du clip ou la pochette.
- **2e version** : 2e création Suno. **Limite actuelle** : la page cadeau ne sait pas encore livrer deux MP3. La livraison passe donc en « attend le Mac » (SKILL cloud C10) [V].

**Deux trous à connaître**
- **Pochette des packs Chanson et Premium** : la ligne d'exception de `CLAUDE.md` autorise la dépense automatique pour le Clip, mais ne cite pas la pochette. Résultat : à chaque Chanson, la routine te demandera dans l'Atelier « Oui » pour 0,25 crédit (SKILL cloud §5) [V]. À trancher (§6).
- **Premium en express** : il dépend de ton « Oui » sur les crédits. Si tu ne réponds pas vite, les 24 h ne tiennent pas. La routine le signale (doute n° 14).

---

## 2. Les emails arrivent-ils en spam ?

### 2.1 Qui envoie quoi
- **Shopify** envoie seulement la confirmation de commande (E1) et le code de connexion à l'espace client.
- **Resend** envoie tout le reste : paroles (E2, E2b), « Ta-da ! » (E3), cadeau au destinataire (E4), « ton cadeau est parti » (E5) et ton récap.
- Les deux envoient au nom de `bonjour@tadasong.com` [V].
- Avoir Shopify ne protège donc pas les emails les plus importants : ce sont ceux de Resend.

### 2.2 État réel, vérifié dans le DNS le 02/10/2026 [V]

| Expéditeur | SPF | DKIM | DMARC |
|---|---|---|---|
| Shopify (via SendGrid) | `mailerla5.tadasong.com`, aligné | `la5` / `la52._domainkey`, signé `tadasong.com` | **passe** |
| Resend | `send.tadasong.com`, aligné | `resend._domainkey`, signé `tadasong.com` | **passe** |
| Tes réponses à la main (OVH) | `include:mx.ovh.com` | **pas de DKIM OVH trouvé** | passe probablement par SPF [S] |

- Il y a une seule ligne DMARC, `p=none` (c'est le minimum que demandent Gmail, Yahoo et Outlook [V]).
- La zone est signée DNSSEC.
- **Aucune erreur de configuration.**
- Premier envoi réel Resend le 01/10 vers iCloud : arrivé en **boîte de réception** [V, `commandes/_exemple/emails/journal.json`].
- Petit écart : TADASONG §13 parle de « 6 CNAME » Shopify, mais seulement 3 ont été retrouvés par leur nom. Ça marche avec ces 3. À regarder une fois dans Shopify → Paramètres → Domaines [T].

### 2.3 Les 3 vrais risques
1. **Domaine tout neuf** (whois : créé le 01/10/2026 à 10 h 16 UTC [V]). Gmail, Outlook et Orange ne le connaissent pas encore. Il reste 3 semaines pour l'habituer avant le 27/10.
2. **L'email cadeau E4.** Un inconnu reçoit « une surprise t'attend » avec un bouton : c'est le schéma des arnaques. **Correction gratuite** : un objet signé avec le mot « chanson », par exemple « Mamie Jo t'a fait une chanson » [S, bonne pratique].
3. **Le quota gratuit de Resend : 100 emails par jour** [V resend.com/pricing].
   - Une commande consomme 2 à 5 emails.
   - On atteint donc le plafond vers 20 à 30 commandes par jour (Black Friday possible).
   - Un email bloqué par le quota, c'est comme un email en spam.
   - La routine alerte à 90 emails dans la journée.

### 2.4 Ce que tu dois tester (3 gestes, avant le 27/10)
1. **Gmail** : reçois un email Resend et une confirmation Shopify. Menu ⋮ → « Afficher l'original » → il faut lire `SPF: PASS`, `DKIM: PASS` et `DMARC: PASS` [T].
2. **mail-tester.com** (gratuit) : envoie-y E2, E3 et **surtout E4**. Vise au moins 9/10 [T].
3. **Proches chez Outlook/Hotmail, Orange et Free** : envoie-leur quelques tests chaque jour d'ici le 27/10, et demande-leur d'ouvrir, de répondre, d'ajouter `bonjour@tadasong.com` aux contacts et de cliquer « pas spam » si besoin. C'est ce qui « chauffe » le domaine [S, pratique reconnue].

**Bonus gratuits**
- Activer le **DKIM OVH** : OVH → Web Cloud → MX Plan → tadasong.com → Informations générales → Diagnostic → badge DKIM → Valider [V doc OVH].
- Ajouter des **rapports DMARC** gratuits (dmarc.postmarkapp.com). Modifier la ligne `_dmarc` existante, sans jamais en ajouter une 2e.
- **Pas de `p=quarantine` avant décembre.**

### 2.5 Le filet de sécurité si un email n'arrive pas

| Email perdu | Ce qui rattrape |
|---|---|
| E1 (Shopify) | la page de remerciement s'affiche juste après le paiement |
| E2 paroles | la création démarre quand même après 12 h (validation tacite). Point faible : le client ne relit pas ses paroles |
| E3 « Ta-da ! » | lien de suivi = page cadeau, visible dans l'espace client Shopify et sur la page de statut de commande (bouton de l'E1) [V doc Shopify, à confirmer sur la commande test [T]] |
| E4 cadeau | E5 part à l'acheteur au même moment, avec le lien direct et « regarde ses indésirables ». L'E3 donne aussi le lien et propose de l'envoyer par WhatsApp ou SMS [V] |

À ajouter (gratuit) :
- dans la FAQ et la page contact : « Rien reçu sous 24 h ? Regardez vos indésirables, puis écrivez à bonjour@tadasong.com » ;
- un coup d'œil par jour dans resend.com → Emails, filtres « Bounced » et « Complained ». La routine ne voit pas ces états : « Delivered » veut seulement dire « accepté par le serveur », pas « arrivé en boîte de réception » [V].

---

## 3. Automatiser Suno

### 3.1 Verdict honnête
- **Pas d'API officielle utilisable.**
  - Le 01/07/2026, Suno a seulement annoncé « étudier » une API, avec un formulaire pour quelques partenaires choisis : ni prix, ni date, ni documentation [V Music Business Worldwide, 02/07/2026].
  - Au 02/10/2026, il n'existe ni clé publique ni offre entreprise ouverte [V par recherche].
- **Ce que disent les conditions de Suno** (révision du 10/08/2026, en vigueur le 03/09/2026) [V suno.com/terms] :
  - les robots et le scraping sont interdits ;
  - l'usage commercial ne vaut que pour un fichier téléchargé « through an approved channel » ;
  - Suno peut fermer un compte à sa seule discrétion ;
  - Suno peut marquer les fichiers d'une empreinte qui montre s'ils ont été téléchargés par la voie autorisée.
- **Les « API Suno » non officielles** (sunoapi et autres) réutilisent ton cookie de connexion ou pilotent un navigateur en contournant les protections [S]. D'après le texte des conditions, cela expose à deux choses :
  - la fermeture du compte Suno Pro, chansons comprises ;
  - des morceaux sans droit d'usage commercial.

  **Je ne la propose pas.**
- Suno peut rester en **plan B manuel**.
- Le formulaire partenaire est gratuit, sans garantie de réponse : c'est à toi de le remplir si tu veux.

### 3.2 Les alternatives officielles

| Solution | Français et tes paroles | Coût par chanson (2 essais de 2 min 30) | Automatisable | Point à vérifier |
|---|---|---|---|---|
| **Suno Pro (actuel)** | oui, la meilleure qualité connue du projet | ≈ 0,35 à 0,45 € | non (clic manuel) | 20 téléchargements par mois |
| **ElevenLabs Music v2/v2.5** | français annoncé dans la FAQ [V], paroles imposées section par section + mots horodatés [V] | ≈ 0,70 € (API 0,15 $/min [V]) ; formules Starter 6 $/mois (1 $ le 1er mois), Creator 22 $/mois [V] | oui (clé API, ou Cloudflare Workers AI sans compte ElevenLabs [V]) | **2 points à faire confirmer par écrit au support** (§3.3) |
| **Mureka API** | français dans la liste officielle [V], champ `lyrics` [V] | ≈ 0,08 € [S] ; 30 $ minimum au 1er rechargement [S] ; solde valable 12 mois [V] | oui | conditions générales non lues (page en JavaScript) : à lire avant de payer |
| Google Lyria 3.5 | oui, exemple officiel en français [V] | ≈ 0,14 € [V] | oui | les conditions de l'API Gemini excluent les services destinés aux moins de 18 ans [V]. Écarté par prudence commerciale |
| MiniMax Music 2.6 (via Cloudflare) | français moins régulier [S] | ≈ 0,26 € [V] | oui | conditions commerciales floues ; secours seulement |
| Udio, Stable Audio, Higgsfield | — | — | — | Udio n'a pas d'API publique [V] ; Stable Audio est instrumental [S] ; Higgsfield ne fait pas de chanson (sa musique est réservée aux jeux et sans paroles) [V models_explore] |

### 3.3 Les 2 points ElevenLabs à faire confirmer par écrit
Ce sont des questions sur le produit, à poser à leur support. Ce n'est pas une démarche juridique.
1. Les formules Starter, Creator et Pro portent la mention « For Individual Use Only ». Une petite société peut-elle les utiliser pour vendre des chansons, ou faut-il la formule Scale ? [V elevenlabs.io/music]
2. Leur règlement d'usage parle des services qui visent les moins de 13 ans [V elevenlabs.io/use-policy]. Une chanson commandée et payée par un adulte, offerte à un enfant, est-elle acceptée ?

Sans réponse claire et écrite, on reste sur Suno manuel.

### 3.4 Qualité attendue
- **Inconnue en français**, surtout pour les prénoms. Aucune source fiable ne compare ElevenLabs ou Mureka à Suno en chant français [S].
- Le test d'écoute à l'aveugle est donc le seul juge.
- Atout d'ElevenLabs : les mots horodatés aideraient le karaoké du clip.

### 3.5 Le plan de test (aucune dépense sans ton « oui »)
- **Étape 0 (0 €, toi, environ 10 min par service)**
  - Crée toi-même les comptes gratuits ElevenLabs (11 min par mois, usage personnel), Mureka et Gemini.
  - Colle les paroles d'Adam (`assets/demos/demos.json`, id `3-premium-adam`) une fois avec « A-dam », une fois avec « Adam », puis la chanson complète de Théo.
  - Grille d'écoute : prénom, « Pixel », « voie lactée », paroles mot à mot, voix agréable pour un enfant, durée, et comparaison avec `assets/demos/3-premium-adam/song.mp3` (Suno).
  - Ces essais ne seront jamais vendus.
- **Étape 1 (≈ 1 $, seulement après ton oui)**
  - ElevenLabs Starter pour le 1er mois.
  - J'écris `pipeline/musique_api.py` : Adam ×2 et Théo ×2 (≈ 6 min, compris dans le forfait).
  - Vérification automatique du prénom avec `pipeline/transcribe.py`.
  - Résilier avant le 2e mois si ce n'est pas retenu.
  - Mureka (30 $) seulement s'il gagne l'étape 0.
- **Critères pour adopter une solution** : prénom juste dans au moins 4 essais sur 5, paroles respectées, durée de 2 à 3 min, et résultat préféré ou jugé équivalent à Suno à l'aveugle.
- **Étape 2** :
  - brancher l'API dans la routine cloud (clé rangée comme « API credential » de l'environnement, `boutique/ROUTINE-CLOUD.md` §8.1) ;
  - la routine crée 2 versions, vérifie le prénom avec `transcribe.py` et garde la meilleure ;
  - un réglage « écouter avant livraison » reste actif les premières semaines ;
  - essai complet sur la commande test #1001.
- **Gain** : tu ne passes plus par Suno, et le **plafond de 20 chansons par mois disparaît**.

---

## 4. Les durées

### 4.1 Promis ou produit, pack par pack

| Pack | Écrit pour le client | Produit en réalité | Mesure des démos [V ffprobe] |
|---|---|---|---|
| Chanson | « 2 à 3 min » (offre, questionnaire, fiche Shopify, TADASONG §4) [V] | 2 min à 2 min 30 (≈ 28 à 32 vers, SKILL §4) | Théo : 2 min 02 |
| Clip illustré | **aucune durée** [V] | le clip couvre **toute la chanson** (contrôle : clip = MP3 à 1 s près) | Inès : 2 min 30 |
| Premium 3D | **aucune durée** (« clip 100 % animé ») [V] | chanson entière en MP3 (2 à 2 min 30) + **dessin animé du début jusqu'à la fin du 1er refrain, ≈ 40 à 50 s**, fondu de 1,5 s (`build_anime.py`) | Adam : 40,5 s (sa chanson de démo ne fait que 40,8 s) |

- **Le client ne choisit pas la durée**, le questionnaire n'a aucun champ pour ça [V `order-quiz.liquid`, `quiz.js`].
- Exception : en mode « J'écris mes paroles », la durée dépend de la longueur du texte. Il y a jusqu'à 600 caractères par partie et aucun minimum [V].

### 4.2 Incohérences relevées (rien n'a été corrigé)
1. **Forte.** La note des démos (`theme/templates/index.json`, réglage `note`, et valeur par défaut de `demos.liquid`) dit « les chansons complètes durent 2 à 3 minutes ». Le visiteur croit donc que le dessin animé d'Adam dure 2 à 3 min. Or il dure 40,5 s [V].
2. **Forte.** L'offre, le questionnaire et la fiche Shopify du Premium ne disent ni « ≈ 45 s » ni « seulement le début de la chanson ». La concurrente la plus proche, Ma Chanson Magique, affiche ses durées : 79 € pour 50 s à 1 min, 149 € pour 2 min 30 à 3 min (relevé du 30/09, `recherche/concurrents-verifies.json`).
3. **Moyenne.** Sur la page cadeau du Premium, la vidéo s'arrête en fondu alors que la page affiche les paroles en entier. L'enfant voit le dessin animé « couper » au milieu de la chanson.
4. **Moyenne, peut bloquer des livraisons.** Le skill cloud dit pour le Premium « contrôle qualité comme C4 », et C4 exige « clip = MP3 à 1 s près ». Appliquée à la lettre, cette règle fait échouer **tous** les Premium (doute n° 6 après 2 essais) [S, conséquence déduite]. À corriger : pour le Premium, clip = `end` de `shots.json`, à 1 s près.
5. **Moyenne, documentation interne.** TADASONG §8.1 dit « version courte ≈ 20-40 s, refrain en premier ». Le skill et le contrôle des paroles imposent couplet 1 puis refrain, sur la chanson complète. TADASONG §8.6 dit aussi « durée = chanson ».
6. **Coût.** Le dessin animé coûte environ **2 crédits par seconde de clip final**, plans refaits compris (Adam : 80,5 crédits pour 40,5 s [V]). Une berceuse lente (≈ 60 s jusqu'au refrain) coûterait ≈ 120 crédits. En mode « J'écris mes paroles », un long couplet 1 pourrait donner 1 min 30 à 2 min, soit ≈ 200 crédits [S]. Aucune règle ne fixe de maximum.
7. **Faible à moyenne.** Le contrôle du MP3 accepte de 1 à 6 min (`dossier_shopify.py`), alors que la promesse est de 2 à 3 min.
8. **Faible.** « Au bon format pour WhatsApp et les stories » : le format vertical est juste, mais un clip de 2 min 30 ne tient pas dans un seul statut WhatsApp (30 s, peut-être 60 s [S]) ni dans une seule story Instagram (découpée par tranches de 60 s [S]).
9. **Hors sujet, mais important.** Le point de départ du délai varie :
   - fiches Shopify : « 48 h après validation des paroles » ;
   - site : « Livrée en 24 h après paiement » (option express) et « 48 h » sans précision dans le hero [V].

### 4.3 Textes proposés (prêts, à envoyer seulement avec ton oui)
- **Chanson** : « Chanson originale d'environ 2 à 3 minutes (MP3) ».
- **Clip** : « Tout le pack Chanson » / « Clip de toute la chanson (2 à 3 min), façon livre de contes » / « Format vertical, parfait sur téléphone ».
- **Premium** : « Tout le pack Chanson (la chanson entière, 2 à 3 min) » / « Dessin animé 3D d'environ 45 secondes : le début de la chanson, jusqu'au refrain » / « Votre enfant en avatar, d'après une photo (facultative) ».
- **Note des démos** : « … Extraits de 30 secondes. Les chansons complètes durent 2 à 3 minutes ; le dessin animé du Premium, environ 45 secondes. »
- **Nouvelle question de FAQ**, « Combien de temps durent la chanson et le clip ? » : « La durée est la même pour tout le monde, vous n'avez rien à choisir. La chanson dure environ 2 à 3 minutes, dans tous les packs. Le clip illustré l'accompagne du début à la fin. Le dessin animé 3D du Premium dure environ 45 secondes (de 40 s à 1 min selon le rythme) : il met en scène le début de la chanson, jusqu'à la fin du premier refrain. Vous recevez aussi la chanson entière en MP3. Si vous écrivez vos propres paroles, la durée dépend de leur longueur. »
- **Questionnaire, mode « J'écris mes paroles »** :
  - « Pour une chanson de 2 à 3 minutes, comptez 4 à 8 lignes par couplet et 4 lignes de refrain. »
  - Si le pack Premium est choisi : « Le dessin animé met en scène le couplet 1 et le premier refrain. Idéal : 4 lignes chacun. »
- **Page cadeau du Premium** : « Le dessin animé de {prénom} » et « Télécharger la chanson entière (MP3) ».
- **Email E2 du Premium**, une ligne : « Le dessin animé mettra en scène le premier couplet et le refrain ; la chanson entière vous est livrée en MP3. »
- **Garde-fou à ajouter dans la routine** : si la fin du 1er refrain dépasse 55-60 s, demander ton accord avant tout crédit.

---

## 5. Prix, coûts, marges

### 5.1 Les coûts unitaires
- **Paiement (Shopify Payments, boutique US, carte européenne)** : 2,9 % + 0,30 $, plus 1 % de carte internationale, plus 1,5 % de conversion, soit **5,4 % + 0,30 $ (≈ 0,26 €)** [V, page tarifs US du 30/09 et help.shopify.com lu le 02/10].
  - C'est le même taux que celui noté pour Stripe dans `CLAUDE.md`.
  - PayPal : ≈ 6,49 % + 0,43 €. C'est l'hypothèse haute.
- **Suno Pro** : 8 $/mois affichés sur suno.com/pricing le 02/10 [V]. Le dossier et les sites tiers disent 10 $ [S] : vérifie ta facture.
  - 20 téléchargements par mois [V], soit **0,35 à 0,44 € par chanson**.
  - Chaque 2e version et chaque retouche compte un téléchargement de plus.
  - Les crédits d'abonnement non utilisés ne se reportent pas [V].
- **Higgsfield** : un crédit vaut **≈ 0,05 €** quel que soit le pack de recharge (500 crédits = 26 €, 1 000 = 49 €, 2 000 = 95 €, 4 000 = 190 € [V connecteur]).
  - Image `gpt_image_2_5` en qualité basse : **0,25 crédit** [V historique].
  - Kling 3.0 std sans son : **1,5 crédit/s** [V débits observés].
- **Le Premium mesuré** (démo d'Adam, `assets/demos/3-premium-adam/credits_log.json`) [V] :
  - 10 images = 2,5 crédits ;
  - 8 plans totalisant 45 s = 67,5 crédits ;
  - 1 plan raté refait = 10,5 crédits ;
  - **total 80,5 crédits pour 40,5 s ≈ 4,04 €**.
  - Fourchette : ≈ 66 crédits (3,23 €) à ≈ 110 crédits (5,72 €).
- **Le Clip** : 14 à 17 images = 3,5 à 4,25 crédits, 6 au maximum, soit **0,18 à 0,31 €**.
- **IA de l'espace paroles** : ≈ 0,04 $ mesuré sur la commande test #1001 ; 0,30 $ au pire ; plafond de 20 $/mois [V].

### 5.2 Marge brute par pack
Prix TTC payé par le client (les marchés EUR et CHF sont réglés en « prix TTC » [V API Shopify]). Ni TVA ni impôts déduits (règle du projet).
- **Hypothèse basse** : carte, 1 téléchargement Suno, crédits au minimum.
- **Hypothèse haute** : PayPal, 2 téléchargements, crédits au maximum, IA au pire.

| Pack | Prix | Frais de paiement | Suno + crédits + IA | **Marge brute** |
|---|---|---|---|---|
| Chanson | 34,90 € | 2,15 à 2,70 € | 0,36 à 1,15 € | **32,39 € (92,8 %) à 31,05 € (89,0 %)** |
| Clip illustré | 54,90 € | 3,23 à 3,99 € | 0,53 à 1,46 € | **51,14 € (93,1 %) à 49,45 € (90,1 %)** |
| Premium 3D | 99 € | 5,61 à 6,86 € | 3,59 à 6,86 € | **89,80 € (90,7 %) à 85,28 € (86,1 %)** |
| Chanson BF | 29,90 € | 1,88 à 2,37 € | 0,36 à 1,16 € | 27,66 € (92,5 %) à 26,37 € (88,2 %) |
| Clip BF | 49,90 € | 2,96 à 3,67 € | 0,53 à 1,46 € | 46,41 € (93,0 %) à 44,77 € (89,7 %) |
| Premium BF | 89 € | 5,07 à 6,21 € | 3,59 à 6,86 € | 80,34 € (90,3 %) à 75,93 € (85,3 %) |
| Option Express | 9,90 € | 0,53 à 0,64 € | 0 € | 9,37 à 9,26 € (≈ 94 %) |
| Option 2e version | 9,90 € | 0,53 à 0,64 € | 1 téléchargement Suno | 9,01 à 8,82 € (≈ 90 %) |
| Option paroles illustrées | 4,90 € | 0,26 à 0,32 € | ≈ 0 € | 4,64 à 4,57 € (≈ 94 %) |

- **Clients suisses** : 34,90 CHF ≈ 36,82 €, soit environ 5 % de plus.
- **Code CADEAU10** : −10 % sur le prix, coûts presque inchangés.

**Frais fixes par mois**
- Shopify Basic : 39 $ ≈ 34,35 € [V, 30/09]. Vérifie une éventuelle promo sur ta facture.
- Suno : 8 à 10 $.
- Domaines : ≈ 2 €.
- Resend, Cloudflare, GitHub : 0 €.
- Claude Max et Higgsfield Starter : selon tes factures (le prix du Starter n'est pas visible dans le connecteur, et la page officielle des prix n'a pas pu être lue).
- **Seuil de rentabilité** : ≈ 45 €/mois hors Claude et Higgsfield, soit **2 chansons**. Avec Claude et Higgsfield : ≈ 5 chansons ou 2 Premium.
- **La vraie dépense à surveiller sera la publicité**, pas la production.

### 5.3 Comment marche ton abonnement Higgsfield (Starter)
- C'est un paquet de crédits ajouté chaque mois. Historique lu le 02/10 [V] :
  - **+270 « Subscription Credits » le 29/09** ;
  - +10 non expliqués, ce qui colle avec les « 280 par mois » du dossier ;
  - prochain ajout attendu **vers le 29/10** [S].
- Chaque génération retire des crédits. Solde du 02/10 : **87,75**. Environ 192 crédits sont partis depuis le 29/09, tous pour les démos et les tests.
- **Crédits non utilisés à la fin du mois** : leur report **n'est pas vérifié** [S]. Par prudence, on les considère comme perdus.
- Un fait observé [V] : les 100 crédits d'essai ont été **retirés à la fin de l'essai** (−100 le 15/09). Donc **ne jamais résilier le Starter tant qu'il reste des crédits.**
- **Recharges ponctuelles** : valables **90 jours** [V connecteur].
  - On ne sait pas si elles marchent sans abonnement actif, ni quels crédits partent en premier [S].
  - C'est **toi** qui les achètes sur higgsfield.ai. **Claude n'achète jamais.**
- **Piège trouvé** : des images ont été débitées à 1,5 et 2,75 crédits au lieu de 0,25 les 01-02/10. Elles avaient été faites en qualité plus haute. Il faut imposer `quality: "low"` dans le skill, sinon un Clip peut coûter 20 crédits au lieu de 4.

### 5.4 Capacité par mois avec tes abonnements actuels
- **Suno Pro, c'est le 1er frein** : 20 téléchargements, soit **≈ 16 à 20 commandes par mois, tous packs confondus**.
- **Higgsfield Starter** : ≈ 250 crédits utilisables par mois (la routine s'arrête sous 30), soit ≈ 55 à 65 Clips **ou** 2 à 3 Premium. Exemple réaliste : 2 Premium + ≈ 19 Clips.
- **D'ici le ≈ 29/10** : 87,75 crédits, soit ≈ 13 Clips **ou un seul Premium** (il resterait ≈ 7 crédits). Une commande test Premium avant le 29/10 viderait le solde.

### 5.5 Plan pour le Black Friday
Hypothèse de répartition [S] : 55 % Chanson, 30 % Clip, 15 % Premium, soit ≈ 13,6 crédits par commande en moyenne (18,4 au pire).

| Commandes dans le mois | Crédits nécessaires | Achat le moins cher en plus du Starter | Suno (≈ 1,2 téléchargement par commande) |
|---|---|---|---|
| 50 | ≈ 680 à 920 | recharge 500 (26 €), ou 1 000 (49 €) au pire | ≈ 60 : **Suno Premier** (60 par mois, 24 $ affichés [V] ou 30 $ [S]) tout juste |
| 100 | ≈ 1 360 à 1 840 | 1 000 + 500 (75 €), ou 2 000 (95 €) | ≈ 120 : Premier + exports Studio (non plafonnés selon l'aide Suno [V], Studio peut-être réservé au Premier [S]), **ou l'API musicale du §3** |
| 200 | ≈ 2 730 à 3 690 | 2 000 + 500 (121 €), 4 000 (190 €), ou Ultra mensuel (129 € pour 3 000) | ≈ 240 : API musicale presque indispensable |

- **Conseil budget** : garder le Starter et acheter des **recharges de 500 au fur et à mesure**.
  - Le prix est presque identique aux grosses recharges (0,052 € contre 0,0475 € le crédit), et aucun crédit n'est perdu.
  - Une recharge achetée le 20/11 tient jusqu'à Noël et la Saint-Valentin (90 jours).
  - Pas d'abonnement annuel.
  - Les offres « illimitées » à acheter avant le 03/10 ne sont pas recommandées (web seulement, probablement inutiles pour la routine [S]).
- **Resend** : à partir de ≈ 20 commandes par jour, il faudra soit Resend Pro (20 $/mois, sans limite par jour [V]), soit couper l'email E5 au pic. Décision plus tard.

### 5.6 Les crédits qui expirent : ce que fait la routine
**Déjà prévu** [V, SKILL cloud §5 et §7, ROUTINE-CLOUD §4.5] :
- solde lu au début et à la fin de chaque passage, et affiché dans le récap ;
- `get_cost` avant chaque génération ;
- Clip automatique jusqu'à 6 crédits, 25 crédits au maximum par passage ;
- **sous 30 crédits : plus aucune dépense automatique**, et une question dans l'Atelier ;
- Premium seulement après ton Oui, avec une nouvelle demande si le coût dépasse l'accord de plus de 15 % ;
- compteur « Suno : x MP3 sur 20 » dans le récap.

**À ajouter** (gratuit, avec ton oui) :
1. **Dates** : renouvellement Higgsfield (déduit du dernier « Subscription Credits ») et fin de validité des recharges (achat + 90 jours), dans le récap. Exemple : « solde 87,75 · renouvellement ≈ 29/10 (+280) ».
2. **Prévision** : comparer les crédits dont ont besoin les commandes en cours (Clips en production, Premium en attente) avec le solde moins 30. S'il en manque : « il manque ≈ X crédits pour #… : achète la recharge de 500 (26 €) puis Oui ».
3. **Demande d'accord Premium** : si le solde après génération passe sous 30, la demande dit « recharge nécessaire d'abord » au lieu d'un simple Oui.
4. **Premium express sans assez de crédits** : alerte immédiate (doute n° 14).
5. **Vérifier le report** : au 1er passage après le 29/10, lire l'historique. Une ligne négative à côté du nouvel ajout prouverait que les crédits expirent. Noter alors le résultat dans TADASONG §4.
6. **Si l'expiration est confirmée** : 3 jours avant le renouvellement, signaler les crédits qui vont être perdus (à utiliser pour des démos ou des pubs, **seulement avec ton Oui**).
7. Imposer **`quality: "low"`** pour `gpt_image_2_5`.
8. **Compteur Suno** : il compte aujourd'hui à partir du 1er du mois, alors que le quota se renouvelle probablement à la date d'abonnement [S]. Il ne voit pas les téléchargements faits hors routine, et il ne prévient pas quand il reste moins de téléchargements que de chansons à faire.
9. **TADASONG §4 à mettre à jour** :
   - Shopify Payments à la place de Stripe (même taux) ;
   - prix Suno de 8 ou 10 $ ;
   - Premium mesuré à 80,5 crédits pour 40,5 s ;
   - durées (§4 de ce fichier).

---

## 6. Les décisions qui te reviennent

1. **Premium** : garder un dessin animé d'environ 45 s et **l'écrire partout** (textes du §4.3), avec un accord demandé au-delà de 55-60 s ? C'est le choix conseillé. Animer toute la chanson coûterait ≈ 250 à 300 crédits (12 à 15 €) par commande, plus que ton Starter entier.
2. **Suno** : faire le test gratuit de l'étape 0 (§3.5), puis autoriser ≈ 1 $ pour ElevenLabs Starter et écrire au support ? Ou rester sur Suno manuel jusqu'après Noël ?
3. **Petites corrections gratuites** : objet de l'email cadeau E4, `quality: "low"`, alertes de crédits et de dates, contrôle qualité du Premium, textes de durée, et pochette automatique ou non pour les packs Chanson et Premium. Je les fais d'un coup après ton oui.

---

## 7. Sources (toutes consultées le 02/10/2026 sauf mention contraire)

**Suno et alternatives**
- Suno, conditions d'utilisation (révision du 10/08/2026, en vigueur le 03/09/2026) : https://suno.com/terms
- Suno, prix : https://suno.com/pricing ; aide sur les téléchargements : https://help.suno.com/en/articles/13876865
- Music Business Worldwide, 02/07/2026, Suno et l'API : https://www.musicbusinessworldwide.com/suno-explores-developer-api-seeking-apps-that-unlock-experiences-generative-music-makes-possible-for-the-first-time/
- [S] Formulaire API cité par : https://tunova.ai/guides/is-there-an-official-suno-api ; API non officielles : https://github.com/api-evangelist/suno, https://aimlapi.com/blog/the-suno-api-reality
- ElevenLabs : https://elevenlabs.io/music, https://elevenlabs.io/eleven-music-api, https://elevenlabs.io/pricing/api, https://elevenlabs.io/docs/api-reference/music/compose, https://elevenlabs.io/eleven-music-model-specific-terms (26/05/2026), https://elevenlabs.io/use-policy
- Cloudflare Workers AI : https://developers.cloudflare.com/ai/models/elevenlabs/music-v2/, https://developers.cloudflare.com/ai/models/minimax/music-2.6/, https://developers.cloudflare.com/ai-gateway/features/unified-billing/
- Mureka : https://platform.mureka.ai/docs/en/faq.html, https://platform.mureka.ai/docs/en/quickstart.html ; [S] prix : https://apiframe.ai/blog/ai-music-api-pricing-2026
- Google : https://ai.google.dev/gemini-api/docs/music-generation (mise à jour le 01/10/2026), https://ai.google.dev/gemini-api/docs/pricing, https://ai.google.dev/gemini-api/terms (en vigueur le 23/03/2026), https://cloud.google.com/terms/service-terms (30/09/2026)
- MiniMax : https://platform.minimax.io/docs/guides/pricing-paygo ; [S] https://invideo.io/blog/ai-music-copyright-comparison/
- Udio : https://help.udio.com/en/articles/10756277-udio-public-api (page du 12/03/2025) ; [S] Stable Audio : https://github.com/api-evangelist/stability-audio
- Connecteur Higgsfield (lecture seule) : `models_explore`, `get_presets`, `apps_search`, `balance`, `transactions`, `show_plans_and_credits`, `list_workspaces`

**Coûts**
- Shopify, frais internationaux : https://help.shopify.com/en/manual/international/pricing/fees
- Tarifs Shopify US (Wayback, 30/09/2026) : `recherche/verification-shopify-vs-sur-mesure.md`
- API Shopify (`shop`, `markets`), lue le 02/10/2026
- [S] Prix Suno chez des tiers : https://lumimusic.ai/blog/suno-pricing, https://techjacksolutions.com/ai-tools/suno/suno-pricing/, https://hookgenius.app/learn/suno-free-vs-pro-comparison/
- Refusés par le contrôle des permissions, non contournés : la page higgsfield.ai/pricing et un `get_cost` sur l'image par défaut

**Emails**
- DNS : `dig` via 1.1.1.1 et dns111.ovh.net ; `whois tadasong.com`
- Shopify : https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/setup-your-email, https://shopify.dev/docs/apps/build/customer-accounts/order-status-page, https://shopify.dev/docs/api/admin-graphql/2026-07/objects/FulfillmentTrackingInfo, https://help.shopify.com/en/manual/customers/customer-accounts/new-customer-accounts
- Resend : https://resend.com/docs/dashboard/domains/dmarc, https://resend.com/docs/add-a-domain, https://resend.com/pricing ; alignement : https://dmarc.wiki/resend
- Google, règles pour les expéditeurs : https://support.google.com/a/answer/81126 ; Outlook : https://dmarcwise.io/blog/outlook-new-requirements-2025
- OVH, DKIM : https://docs.ovhcloud.com/en/guides/web-cloud/domains/dns-zone-dkim ; Postmark, rapports DMARC : https://dmarc.postmarkapp.com/

**Durées**
- [S] Aide WhatsApp citée par une recherche, non relue : https://faq.whatsapp.com/239536730601513/?locale=en_US ; stories Instagram : https://www.socialmediatoday.com/news/Instagram-Announces-Videos-Under-60-Seconds-Stories-No-Longer-Split-Segments/632598/, https://www.descript.com/blog/article/how-long-can-instagram-stories-be
- Mesures ffprobe : `assets/demos/1-chanson-theo/song.mp3` (122 s), `assets/demos/2-clip-ines/demo_ines_clip.mp4` (150 s), `assets/demos/Démo 3 - Premium dessin animé - Adam.mp4` (40,5 s), `assets/demos/3-premium-adam/song.mp3` (40,8 s)

**Fichiers du projet relus**
`TADASONG.md` (§4, §6, §8, §12, §13), `CLAUDE.md`, `.claude/skills/commandes/SKILL.md` (§4, §8, §9), `.claude/skills/commandes-cloud/SKILL.md` (§0, §2 C3 à C11, §4, §5, §7), `boutique/ROUTINE-CLOUD.md`, `boutique/RESEND.md`, `boutique/NOTIFICATIONS.md`, `pipeline/email_resend.py`, `pipeline/page_cadeau.py`, `pipeline/build_anime.py`, `pipeline/build_clip_v2.py`, `pipeline/controle_paroles.py`, `pipeline/dossier_shopify.py`, `pipeline/emails/`, `theme/templates/index.json`, `theme/sections/order-quiz.liquid`, `theme/sections/gift-reveal.liquid`, `theme/assets/quiz.js`, `assets/demos/3-premium-adam/credits_log.json`, `paroles-ia/README.md`, `recherche/concurrents-verifies.json`, `commandes/_exemple/emails/journal.json`.
