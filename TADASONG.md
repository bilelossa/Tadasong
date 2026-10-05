# TADASONG — Dossier de reprise du projet

> Ce fichier est la mémoire du projet. Il a été rédigé le **30/09/2026** à la fin de la première session de travail (recherche, tests, démos, choix du nom). Il contient toutes les décisions prises, ce qui a été testé, et tout ce qu'il faut pour continuer dans Claude Code. Lis-le en entier avant de commencer ; les détails chiffrés sont dans `recherche/`.

---

## 0. Comment reprendre

```bash
cd ~/Documents/Tadasong
claude
```

Claude Code charge automatiquement `CLAUDE.md` (résumé des règles), qui renvoie vers ce fichier.

**Prochaine étape : la liste de §11, détaillée dans `boutique/MISE-EN-PLACE.md` (envoi des dernières versions du thème, tests de `boutique/TESTS-LANCEMENT.md`, publication)** (mise à jour du 01/10/2026 au soir ; le thème sur mesure est installé, non publié, et le questionnaire construit). Décision du 01/10 : **Shopify + thème sur mesure** (`recherche/brief-shopify-faisabilite.md`).

---

## 1. La personne à l'origine du projet et les règles de travail (IMPORTANT)

- Répondre **en français**, de façon **concise et concrète**. Niveau débutant côté technique : expliquer simplement, donner des étapes « clique ici, colle ça ».
- **Budget très serré.** Toujours chercher l'option la moins chère, **demander avant de dépenser** de l'argent ou des crédits (Higgsfield, domaines, abonnements, pubs). Préférer les outils gratuits / locaux.
- Le projet passe par une **LLC aux USA**. Impôts, TVA, statut et juridique sont gérés directement par la personne, pas par Claude.
  - **Ne jamais** proposer de dépôt de marque, d'avocat, de conseil en propriété industrielle, de démarche fiscale ou juridique. C'est une demande explicite.
  - Ne pas inclure impôts/cotisations dans les calculs de rentabilité.
  - **Inclure** en revanche les frais de paiement/conversion : Stripe (compte US) sur carte européenne en euros ≈ **5,4 % + 0,30 $** par transaction.
- Noms / marques : **rien qui ressemble à un prénom** (« Chantoile » a été refusé parce que ça évoque « Chantal »).
- Objectif : un **site magnifique, sur mesure, niveau framer.com** — surtout pas un site Shopify générique « dropshipping ».
- Abonnements déjà pris : **Claude, Suno Pro, Higgsfield (Starter), TrendTrack (Starter)**. TrendTrack peut être résilié : la recherche produit est terminée.
- Claude ne crée pas de comptes et ne paie rien : c'est la personne qui achète (domaines, etc.). Ne jamais saisir ses mots de passe.

---

## 2. Le projet en bref

**Tadasong** vend des **chansons personnalisées créées par IA** (+ clips vidéo), offertes en cadeau — surtout **pour les enfants**, aussi pour les adultes (anniversaires, mamie, couple, naissance…).

- **Marchés** : phase 1 = **France, Belgique, Suisse romande** (en euros / CHF). Phase 2 (2027) = **US en anglais**.
- **Modèle** : 100 % numérique, aucun stock. Coût de production par commande très faible (voir §4).
- **Positionnement** : la chanson où l'enfant est le héros, avec un vrai clip (illustré ou dessin animé 3D), et un cadeau qu'on peut **envoyer directement au destinataire** avec une page qui « s'ouvre » (« Ta-da ! »).

### Calendrier (non négociable)

| Date | Étape |
|---|---|
| **d'ici le 27/10/2026** | **V1 du site en ligne** : pages, formulaire, paiement Stripe, validation des paroles, livraison par email |
| **à partir du 28/10/2026** | **Vendre au prix normal** (obligatoire : un prix barré doit être le prix le plus bas des 30 jours précédents — article L112-1-1 — pour afficher la promo Black Friday) |
| 28/10 → 14/11 | Espace client, envoi programmé du cadeau, page de déballage, finitions d'animation |
| 15/11 → 19/11 | Tests et correctifs (faire une vraie commande test de chaque pack) |
| 20/11 | Lancement des pubs Meta (+ TikTok si budget) |
| **27/11/2026** | **Black Friday** — puis Cyber Monday, puis Noël (vente « dernière minute » jusqu'au 24/12 car livraison numérique) |
| Janvier 2027 | Saint-Valentin, puis version US |

---

## 3. La marque

- **Nom : Tadasong** (« Ta-da ! » + song). Toujours **en un seul mot** : « tada song » en deux mots mène à du rap explicite sur Google.
- **Domaines achetés le 01/10/2026 par la personne** : **tadasong.com** (principal) + **tadasong.fr** (redirige vers le .com). Registraire : OVH (DNS chez OVH). Branchés à Shopify le 01/10/2026 : domaine principal `https://tadasong.com` ; `http://`, `www.tadasong.com`, `tadasong.fr` et `www.tadasong.fr` renvoient vers `https://tadasong.com` (contrôlé le 01/10/2026 vers 21 h 30).
- **Réseaux** : `@tadasong` est **déjà pris** sur Instagram, YouTube, Facebook et X (comptes tiers, vides). Utiliser **`@tadasong.fr`** (ou `@tadasongfr`). `@tadasong` est libre sur TikTok et Pinterest.
- **Écosystème « Tada » encombré** (TADAAA en Suisse, TaDaKids, TA-DAH MUSIC, TADABOOM!, Tadam Kids, **Tadaaz** = cadeaux personnalisés NL/BE très actif en pub). Ce n'est pas un blocage, mais : ne pas copier leurs codes visuels, éviter de viser la Suisse en priorité. **Aucune démarche juridique à proposer** (règle §1).
- **Idées d'identité** :
  - Concept : le moment du « **Ta-da !** » — un rideau de scène, une boîte cadeau ou une étoile qui s'ouvre et libère une note de musique.
  - Slogans possibles : « Ta-da ! Une chanson rien que pour toi. » / « La chanson où ton enfant devient le héros. »
  - Ton : magique, chaleureux, premium, jamais « cheap ». Palette pastel lumineuse (lilas, rose poudré, or, bleu nuit pour les scènes étoilées) cohérente avec les démos.
### Identité choisie (01/10/2026) : « Lever de rideau »
- Choix de la personne : piste **Lever de rideau** (fichiers : `brand/directions/rideau/`, spec complète dans `spec.json`, planche : https://claude.ai/artifact/7ABBdYA3mhpcpPPLmhLZT1).
- Symbole : rideau de scène prune dont l'ouverture dessine l'étoile dorée du « Ta-da ! ». Slogan : « Ta-da ! La star, c'est toi. »
- Palette : Prune velours `#45185A` (principal), Nuit de scène `#1B1640` (fonds sombres/hero), Or projecteur `#EDB445` (lumière, karaoké — jamais en texte sur fond clair), Crème `#FBF5EC`, Blanc lin `#FFFCF7`, Encre prune `#241330` (texte), Lilas `#D8CCF0`, Brume lilas `#EFEAFB`, Framboise `#B53A6E` (touches), Velours framboise `#8E2A58` (rideau animé).
- Typo de la maquette validée : **Bodoni Moda** (titres) + **Figtree** (texte/interface). Point à revoir : les traits d'union fins de la Bodoni disparaissent en très grand.
- Maquette de page d'accueil validée (base du vrai site) : `mockups/rideau/` — en ligne : https://claude.ai/artifact/TrgwxuFcGWNDM6R8G1tTwi. Pistes non retenues gardées dans `mockups/etoile`, `mockups/boite`.
- Aperçu local : le serveur lancé par l'outil de prévisualisation ne peut pas lire `~/Documents` (protection macOS) → lancer `python3 -m http.server` depuis le terminal dans `mockups/`, ou publier en Artifact privé.
- Historique de la recherche de nom (3 séries, ~130 noms) : `recherche/noms-de-marque.md`, `recherche/noms-verifications.json`. Surprisong a été écarté (lecture « sur prison », Google corrige en « surprising », concurrent néerlandais SongSurprise).

---

## 4. L'offre, les prix et les coûts

### Packs (prix recommandés d'après l'étude concurrentielle)

| Pack | Contenu | Prix normal | Prix Black Friday |
|---|---|---|---|
| **Chanson** | Chanson personnalisée d’environ 2 à 3 min (MP3) + pochette | **34,90 €** | 29,90 € |
| **Clip illustré animé** | Chanson + clip vertical de **toute la chanson** (2 à 3 min) style livre de contes (profondeur, paillettes, paroles karaoké) | **54,90 €** | 49,90 € |
| **Premium dessin animé 3D** | Chanson + **dessin animé 3D de toute la chanson** (2 à 3 min, décision du 02/10/2026), style film d'animation, l'enfant en avatar (à partir d'une photo, optionnel) | **99 €** | 89 € |

**Durées (les mêmes pour tout le monde, le client ne choisit rien)** : chanson ≈ 2 à 3 min dans les 3 packs ; le clip illustré et le dessin animé 3D durent **autant que la chanson** (contrôle `pipeline/controle_clip.py`, à 1 s près). En mode « J’écris mes paroles », la durée dépend de la longueur du texte. Délais inchangés : « Livraison en 48 h » (standard), Express « 24 h après paiement ».

**Options** : express 24 h **+9,90 €** · 2e version (autre style/voix) **+9,90 €** · paroles illustrées à imprimer **+4,90 €** · retouche au-delà de la 1re offerte **9,90 €**.
Ne pas descendre sous ~20 € (les chansons enfant IA bas de gamme sont à 2,99–19,99 €). Pas de faux prix barrés « ×2 » comme certains concurrents.

### Coûts de production par commande (mesurés)

| Poste | Coût |
|---|---|
| Paroles | 0 € (écrites par Claude) |
| Musique Suno | ~0,45 € (Suno Pro 10 $/mois ÷ 20 téléchargements) |
| Pochette (1 image `gpt_image_2_5` en qualité basse, automatique pour les 3 packs) | 0,25 crédit ≈ 0,01 € |
| Images clip illustré (12–15 images Higgsfield à 0,25 crédit, **qualité basse forcée**) | ~3–4 crédits ≈ 0,20 € |
| Dessin animé 3D de **toute la chanson** (Kling 3.0 std sans son, 1,5 crédit/s sur ≈ 150 s, ≈ 15 % de plans refaits, avatar + 1 image clé par plan) | **≈ 300 crédits ≈ 15 €** (estimation exacte avant accord : `build_anime.py --plan` ; ≈ 225 avec les refrains réutilisés) |
| Paiement Stripe (carte UE, conversion) | ~5,4 % + 0,30 $ → 2,14 € / 3,22 € / 5,61 € selon le pack |

Crédit Higgsfield ≈ 0,05 € (recharges : 500 = 26 €, 1 000 = 49 €, 2 000 = 95 €, valables 90 jours). Plan Starter ≈ **280 crédits/mois**, ajoutés vers le **29** (dernier ajout vu le 29/09 : prochain ≈ 29/10, **à confirmer** ; report des crédits non utilisés non vérifié). Solde au 02/10 : **87,75 crédits**. ⚠️ Les crédits sont **partagés avec un autre projet** de la personne (RayanKnows : 56 crédits les 01-02/10) : la routine signale ces dépenses dans le récap (`pipeline/credits_higgsfield.py`).
**Images : qualité basse forcée** (`quality: "low"`, `resolution: "1k"` → 0,25 crédit) : des images faites en qualité plus haute ont coûté 1,5 et 2,75 crédits les 01-02/10.

### Premium entier : capacité et recharges (décision du 02/10/2026)
- Un Premium ≈ **300 crédits ≈ 15 €**, toujours soumis à l’accord de la personne (Atelier dans le cloud, « oui » sur le Mac) avec le coût et le solde affichés. **L’abonnement Starter ne suffit pas** (≈ 250 crédits utilisables par mois, la routine gardant 30 en réserve) : il faut **une recharge** pour presque chaque Premium. C’est **la personne** qui l’achète sur higgsfield.ai (le plus simple : 500 crédits ≈ 26 €) ; Claude n’achète jamais.
- Avec le Starter seul : ≈ 55 à 65 Clips **ou** 0 Premium par mois. Avec une recharge de 500 : 1 Premium + ≈ 100 Clips, ou 2 Premium + ≈ 35 Clips. **Réserve** : ces capacités supposent que tout le compte sert à Tadasong ; or l’autre projet de la personne consomme les mêmes crédits (56 crédits les 01-02/10) : la routine le signale dans le récap, mais la capacité réelle est plus basse.
- Marge du Premium (99 €) : 99 − frais de paiement 5,61 à 6,86 − Suno 0,45 à 0,90 − crédits ≈ 15 à 16,50 − IA ≤ 0,30 ≈ **77,90 € (78,7 %) à 74,44 € (75,2 %)** ; au Black Friday (89 €) ≈ 68,44 € (76,9 %) à 65,09 € (73,1 %). Chanson longue de 3 min : ≈ 360 crédits ≈ 18 € → marge ≈ 72,94 € (73,7 %), au Black Friday ≈ 63,59 € (71,4 %) ; au-delà de 3 min 30 ou de 400 crédits, la routine demande avant tout (skill cloud C5.2).
- La demande d’accord part dès le lancement de la production (300 provisoires), pour pouvoir recharger pendant la création Suno ; le coût exact suit au dépôt du MP3 (nouvelle demande seulement s’il dépasse l’accord de plus de 15 %).

### ⚠️ Goulot : quota Suno

**Suno Pro = 20 téléchargements/mois** (limite depuis le 03/09/2026). Chaque chanson livrée **et** chaque correction livrée consomme un téléchargement. Au-delà de ~20 commandes/mois → passer à **Suno Premier** (60/mois, et exports via Suno Studio non plafonnés d'après plusieurs sources — à vérifier au moment voulu). D'où l'importance de **faire valider les paroles avant de composer**.

---

## 5. Marché et concurrence (résumé — détails dans `recherche/brief-concurrence.md`)

- Marché en explosion depuis 2026 (ère Suno). Leaders FR en pub : **MeCantara** (~200 pubs Meta actives) et **Votre Mélodie** (~375 k visites/mois). 60+ petites boutiques derrière.
- Prix courant d'une chanson : **29,90–39,95 €**, délai 48–72 h, express 24 h ≈ +9,90 €.
- **Les 3 trous du marché à exploiter** :
  1. **Les enfants sont quasi absents des pubs** (48 pubs sur 708 pour « chanson personnalisée »). Les leaders parlent couples/parents.
  2. **La vraie vidéo est rare** (22 pubs sur 708 parlent de clip ; en France la vidéo = karaoké à 3–25 €). Nos démos sont un différenciateur fort.
  3. **Noël n'a pas démarré** au 30/09 (6 pubs sur 708) alors que décembre fait 1,7 à 4,5× septembre/octobre pour ce type de cadeau.
- **Aucun concurrent n'a d'application mobile**, et **aucun concurrent français ne propose l'envoi direct au destinataire** avec date programmée → avantage Tadasong.
- Angles pub qui marchent chez les concurrents : réactions émotionnelles (« il a pleuré dès les 10 premières secondes »), prénom, livraison rapide, extrait gratuit avant paiement, avis clients.

---

## 6. Parcours client (spécifications)

### 6.1 Formulaire de commande (multi-étapes, façon « quiz », mobile d’abord)

**Champs communs** : pack · délai (standard / express) · occasion · **prénom** + aide à la prononciation (« Maël = ma-èl ») · âge · il/elle · style musical (berceuse, comptine, pop, pop-rock, rap enfant, variété…) · voix (femme/homme/enfant) · ton (tendre, rigolo, épique) · « de la part de ».

**Mode A — « On écrit pour vous »** (par défaut) : 3 passions max · 3 qualités · entourage à citer (frère, cousine « jumelle », doudou, animal) · 1–2 anecdotes · message de fin · ce qu’il faut éviter.

**Mode B — « J’écris mes paroles »** (rare en France = plus) : zones pré-découpées Couplet / Refrain avec compteur de caractères · choix « chanter tel quel » ou « adapter pour la rime » · case « Je suis l’auteur de ces paroles ».

**Personnages de dessins animés** (ex. « elle adore Raiponce ») — texte à afficher :
> « Nous ne citons ni personnages de dessins animés ni marques. Dites-nous ce que votre enfant aime chez eux : nous l’évoquerons à notre façon, par exemple "une princesse aux cheveux d’or si longs qu’ils touchent les nuages". »
Même règle pour les visuels (jamais de ressemblance avec un personnage de studio) et les pubs. Suno bloque d’ailleurs souvent ces noms.

**Photo (Premium uniquement, optionnelle)** : envoyée après achat via un lien sécurisé. Cases : « Je suis titulaire de l’autorité parentale » + « J’accepte que la photo soit traitée par l’IA uniquement pour ce clip ». Photo supprimée automatiquement 30 jours après livraison. Jamais d’usage pub sans accord séparé.

**Case obligatoire au paiement** : « Je demande la fourniture immédiate de ce contenu numérique personnalisé et reconnais perdre mon droit de rétractation » (recopiée dans l’email de confirmation).

### 6.2 Validation des paroles (tacite, décision du 01/10/2026, §13)
- Au 1er passage après le paiement (sous 24 h maximum), le client reçoit ses paroles **dans le texte d’un email** (E2, Resend), avec en tête les questions de vérification (prononciation du prénom « Té-o », surnom deviné…).
- Il a **12 h pour répondre** s’il veut un changement ; **sans réponse, la création démarre** (validation tacite). Une réponse « c’est parfait » lance la création tout de suite.
- **2 allers-retours inclus** (version 2 = email E2b, nouvelle fenêtre de 12 h) ; **le délai de livraison repart de la nouvelle version**.
- **Express 24 h** : pas de fenêtre, la chanson est créée dans le même passage ; une erreur signalée avant Suno est corrigée (Claude redemande s’il y a une réponse juste avant Suno, puis avant l’email « Ta-da ! »).
- Mode « J’écris mes paroles » (tel quel ou adapté) : même email, même fenêtre de 12 h.
- Avant l’email, Claude passe le contrôle automatique `pipeline/controle_paroles.py` (code 0 obligatoire, §8.1).
- Retouches après livraison : erreur de notre part ou prénom mal prononcé = toujours gratuit ; 1 retouche offerte ; ensuite 9,90 €.

### 6.3 Livraison — email ET espace client
- **Email « Ta-da ! »** (E3, par Resend ; la notification Shopify « Confirmation d’expédition » seulement si son test réussit, `boutique/NOTIFICATIONS.md` §2) avec le lien vers une **page privée par chanson** (`/pages/cadeau-<12 caractères>`, fichiers dans Shopify Fichiers) : lecteur audio/vidéo, paroles, téléchargement MP3/MP4/PDF, bouton partager (WhatsApp), « Remercier » si l’acheteur l’a accepté.
- **Espace client Shopify** (connexion par code, sans mot de passe) : la commande passe « Traitée » et garde le lien de la page (lien de suivi de l’exécution, à vérifier sur la commande test). Statut détaillé (paroles envoyées → en création → prêt), bouton « Ma chanson » et « Offrir par email » : après le lancement (petite appli privée gratuite, §13).
- Liens secrets, non indexés (`seo.hidden` + `noindex`).

### 6.4 Envoyer le cadeau au destinataire (fonctionnalité phare)
1. À la dernière étape de commande : option **« Envoyer directement au destinataire »** — prénom, **email** (celui d’un parent si enfant), **message**, **date et heure d’envoi** (défaut : dès que prêt), expéditeur nommé ou anonyme.
2. Bouton « Offrir par email » dans l’espace client : après le lancement (en V1, l’acheteur partage le lien de la page, ou répond à l’email « Ta-da ! »).
3. L’envoi part **une fois la chanson livrée** (page créée), à la date choisie : Resend le programme dès la livraison si la date est à 30 jours ou moins ; au-delà, il est programmé lors d’un passage ultérieur (étiquette `cadeau-a-programmer`). L’acheteur peut modifier ou annuler en répondant à l’email « Ta-da ! » (`page_cadeau.py corriger-envoi`, `email_resend.py reschedule` / `cancel`).
4. **Email cadeau** : « {Prénom} t’a envoyé un cadeau », bouton « Ouvrir mon cadeau ». **Aucune pub dans cet email, aucun pixel de suivi**, mention « {Prénom} nous a donné votre adresse pour ce cadeau » + lien confidentialité.
5. **Page de déballage** : animation (boîte/rideau qui s’ouvre, « Ta-da ! »), puis clip + paroles + téléchargement + partage WhatsApp + « Remercier {prénom} ».
6. Plus bas sur la page (pas dans l’email) : **« Crée la tienne –10 % »** + case newsletter **non cochée**.
7. L’acheteur est prévenu quand l’email cadeau **part** (E5, facultatif). Être prévenu quand le cadeau est **ouvert** demande un serveur : reporté. Invitation à partager la vidéo de réaction ; **parrainage** gagnant-gagnant (plus tard).
8. Email du destinataire effacé 30–90 jours après livraison.

---

## 7. Le site — décisions techniques

> ⚠️ **MISE À JOUR 01/10/2026 : on part finalement sur Shopify (plan Basic) avec un thème 100 % sur mesure** (voir §12). La stack Next.js/Stripe ci-dessous reste une alternative documentée, non retenue pour le lancement.

**Ancienne décision (30/09) : site 100 % sur mesure, pas Shopify, pas d'application mobile avant le Black Friday.**
- Pourquoi pas d'app : aucun concurrent n'en a ; Apple imposerait probablement son paiement (EU : 15–26 %, Suisse : 30 % obligatoire) ; acquisition pub bien plus chère ; délais de validation. → Faire une **PWA** (site installable sur l'écran d'accueil + notifications « paroles à valider », « ta chanson est prête »). Vraie app éventuelle en 2027 si usage récurrent.
- Pourquoi pas Framer seul : pas de paiement, pas d'espace client, pas de livraison de fichiers par commande.

### Stack

| Brique | Choix | Notes |
|---|---|---|
| Front + back | **Next.js** (App Router, TypeScript) | Mobile-first, SEO |
| Animations | **Motion** (ex-Framer Motion), **GSAP**, **Lottie** | Gratuits, usage commercial OK. Viser le niveau framer.com : scroll, transitions, déballage du cadeau |
| Hébergement | **Vercel Pro** (20 $/mois dès l'ouverture de la vente — l'offre gratuite interdit l'usage commercial) | Alternative : Cloudflare |
| Paiement | **Stripe Checkout**, compte de la LLC US | Cartes, Apple Pay, Google Pay, Bancontact. **Pas** de Klarna ni TWINT sur compte US ; PayPal = intégration séparée |
| Base de données + comptes | **Supabase** (Postgres, auth par lien magique, stockage) | Offre gratuite au début |
| Emails | **Resend** (transactionnels + envoi programmé) | Gratuit jusqu'à 3 000 emails/mois |
| Fichiers MP3/MP4 | **Cloudflare R2** (pas de frais de téléchargement), liens signés | Suppression automatique des photos |

Coût fixe estimé : ~0 € avant lancement, ~56 €/mois vers 100 commandes (hors frais Stripe).

### Pages / écrans V1
1. **Accueil** (très soignée, animée) : promesse, les **3 démos** (avec leur description), comment ça marche, packs et prix, avis, FAQ, CTA.
2. **Commande** (quiz multi-étapes, §6.1) → Stripe Checkout.
3. **Confirmation** + email.
4. **Validation des paroles** (lien privé).
5. **Page cadeau / livraison** (lien privé, déballage animé).
6. **Espace client** (lien magique).
7. Pages légales : CGV (clause fourniture immédiate), confidentialité, mentions, contact.
8. **Back-office** simple (protégé) : liste des commandes par statut (payée → paroles à écrire → paroles envoyées → validées → en production → livrée), fiche commande avec les réponses du formulaire, zone pour déposer les fichiers finaux (upload vers R2), bouton « livrer » (déclenche email + envoi cadeau programmé).

### Démos à intégrer (déjà prêtes — `assets/demos/`)

| Démo | Pack | Description à afficher |
|---|---|---|
| `Démo 1 - Chanson - Théo.mp4` (+ `1-chanson-theo/cover_titled.png`) | Chanson | « Théo, 6 ans, fan de dinosaures et de foot, fête son anniversaire. Il a une grande sœur, Margot. » |
| `Démo 2 - Clip illustré - Inès.mp4` | Clip illustré animé | « Inès, 4 ans, adore les licornes et sa petite sœur Lina. » |
| `Démo 3 - Premium dessin animé - Adam.mp4` | Premium dessin animé 3D | « Adam, 7 ans, rêve d'être astronaute avec son chien Pixel. » |

Toutes les infos (titre, occasion, centres d'intérêt, paroles, style Suno) : `assets/demos/demos.json` et `description.txt` dans chaque dossier. Les enfants des démos sont **fictifs** (aucune vraie photo).
Les vidéos sont lourdes (19–56 Mo) : les réencoder en versions web légères (720p, ~2–4 Mo par 30 s, + poster image) pour le site.

---

## 8. Chaîne de production d’une commande (testée et validée)

### 8.1 Paroles (Claude)
- Structure Suno avec balises **entre crochets** (non chantées) : `[Verse 1] [Pre-Chorus] [Chorus] [Bridge] [Final Chorus] [Outro]`.
- **Jamais de parenthèses** (Suno les chante comme des chœurs). Pour un murmure : balise `[Whispered]`.
- **Prénoms : les écrire avec un tiret** pour la prononciation française : `Li-lia`, `Té-o`, `I-nès`, `A-dam`. « Nathan » était prononcé à l’anglaise → prénom changé ; en cas de souci, tester sans tiret ou passer à une voix féminine.
- Ajouter au style : **`native French pronunciation`** (règle, comme le skill `commandes` §5). `clear French pronunciation` n’est que toléré : le contrôle l’accepte avec un avertissement « à vérifier », et on le remplace.
- **Contrôle automatique avant l’email des paroles** : `python3 pipeline/controle_paroles.py commandes/<n°>` doit finir au **code 0** (prénom, entourage, « À éviter », marques, nombres en lettres, parenthèses, accords, âge, occasion, message de fin, longueur, style). Ses questions et informations (`email_e2`) vont en tête de l’email E2. Tests : `python3 pipeline/tests_controle/lancer_tests.py`.
- Chanson complète ≈ 2–2 min 30, **même structure pour les 3 packs** (Premium compris depuis le 02/10/2026 : le dessin animé couvre toute la chanson ; plus de version courte, plus de « couplet 1 puis refrain tout de suite », `no intro, vocals start immediately` n’est plus exigé). Pour un Premium, éviter les couplets à rallonge et les Outros interminables : chaque seconde animée coûte ≈ 2 crédits.
- Exemples de styles utilisés (voir `demos.json`) : `French children's pop, magical fairytale, bright and bubbly, cute sweet young female vocal, glockenspiel, sparkly synths…`

### 8.2 Musique (Suno — manuel)
- **L’automatisation de Suno est bloquée** (clics simulés refusés, protections anti-robot à ne pas contourner). Workflow : Claude prépare paroles + style + titre → **la personne colle dans suno.com (mode Advanced) et clique Create** → écoute les 2 versions → télécharge la meilleure en MP3.
- Mode gratuit = usage non commercial ; **Suno Pro** requis pour vendre (déjà pris).

### 8.3 Transcription / calage des paroles
`pipeline/transcribe.py <dossier> "<prénoms, mots clés>"` → `transcript.json` (faster-whisper small, mots horodatés). Le prompt initial avec les prénoms aide la reconnaissance.

### 8.4 Clip illustré animé (pack 2)
1. Images Higgsfield : modèle **`gpt_image_2_5`**, 9:16, **`quality: "low"`, `resolution: "1k"` (qualité basse forcée) → 0,25 crédit/image** (`get_cost` le vérifie avant chaque génération). Générer d’abord **1 image de référence du personnage**, puis chaque scène avec cette référence (`image_references`) pour garder le même visage. Style « soft 2D storybook watercolor ». Demander « no text » et **garder le tiers bas calme** (paroles). Max ~6 générations en parallèle (sinon erreur 429).
2. Détourage : `rembg` modèle **`isnet-anime`** (+ `post_process_mask=True`) → `layers/<nom>_fg.png` ; décor : `cv2.inpaint` (masque dilaté 31 px, Telea 12) + flou 1,2 → `layers/<nom>_bg.png` (voir `assets/demos/2-clip-ines/make_layers.py`). Mettre `"parallax": false` pour les scènes au détourage raté.
3. `scenes.json` = `[{ "image": "images/x.png", "from_line": <index ligne>, "parallax": true }]` ; `config.json` = `{ "title": "…" }` (+ options `title_window`, `line_spans`, `line_words` pour corriger un timing).
4. Rendu : depuis le dossier du clip, `python ../pipeline/build_clip_v2.py` (effet de profondeur, paillettes, transitions « poussière d’étoiles », karaoké doré mot à mot) → `clip_v2.mp4`, ~2 min 30 de calcul.

### 8.5 Dessin animé 3D (pack Premium) : TOUTE la chanson (décision du 02/10/2026)
1. **Plan de plans + estimation (gratuit, avant l’accord)** : `python pipeline/build_anime.py --plan <dossier_du_clip>` (lit `song.mp3`, `lyrics.txt` avec ses balises, `transcript.json`) → `shots.json` v2 : un plan par segment de 8 à 12 s, **de 0 s jusqu’à la fin du MP3** (intro, ponts et fin instrumentale compris ; ≈ 15 à 20 plans pour 2 min 30), la durée Kling de chaque vidéo (`duree_kling`, 3 à 15 s), et l’estimation des crédits (≈ 300 pour 2 min 30 ; `--refrains-reutilises` : les refrains identiques reprennent les plans du 1er refrain en miroir, ≈ 225). Mesuré sur la chanson de la démo Inès (150 s) : 17 plans, 298 crédits.
2. **Accord** de la personne avec coût, solde, date de renouvellement et recharge éventuelle (`pipeline/credits_higgsfield.py demande-premium`). Solde − coût < 30 → recharge d’abord (achetée par la personne).
3. Avatar : `gpt_image_2_5` (qualité basse) avec la/les photo(s) en `image_references` (upload via `media_upload` + PUT + `media_confirm`), style « high-end 3D animated feature film, stylized CGI… Original character design, not resembling any existing studio character ».
4. **1 image clé par vidéo** de `shots.json` (qualité basse), avatar en référence.
5. Animation : **`kling3_0`**, **`mode: "std"`** (le mode `pro` est refusé sur le plan Starter), **`sound: "off"`** (divise le coût par 2), 9:16, **`duration` = `duree_kling` du plan**, image clé en `start_image`. **1,5 crédit/s**. Refaire ~1 plan sur 6-8 (grimace, déformation) : compté dans l’estimation (≈ 15 %). Jobs notés avant d’attendre : après une coupure ou un manque de crédits, on reprend seulement les vidéos manquantes.
6. Montage : `python pipeline/build_anime.py <dossier_du_clip>` → `clip_anime.mp4` (fondus, karaoké, paillettes aux débuts de section, fondu final ; rendu en parallèle, `TADASONG_PROCESSUS`). Il refuse un plan trop court (ralenti > 15 %) et un clip plus court que la chanson (`--extrait` : démos seulement). Démo d’Adam : chanson courte de 40,8 s entièrement animée, 80,5 crédits.
7. **Pas de synchronisation des lèvres** (choix fait : on s’en passe). Si besoin un jour : Sync Lipsync 3 dans Higgsfield (3,6 crédits/s) sur les plans chantés face caméra, ou Kling Lip Sync via fal.ai (~0,30 $ pour 3 plans).
8. Refusé / bloqué sur Starter : Kling `pro`, Seedance 2.5.

### 8.6 Contrôle qualité avant livraison
Extraire ~10 images (ffmpeg) et vérifier : même visage d’un plan à l’autre, aucun texte parasite dans les images, pas de bande noire, paroles au bon moment, rien qui ressemble à un personnage de studio. **Règle pour le Clip ET le Premium : durée du clip = durée de la chanson** (à 1 s près), son présent, 1080 × 1920 : `python3 pipeline/controle_clip.py <clip.mp4> <song.mp3>` → « ok » (code 0). Tests : `python3 -m unittest discover -s pipeline/tests_anime`.

### 8.7 Références Higgsfield
- Workspace : `952690e2-67cd-4cf1-9822-e096b1b8b3e5` · dossier projet : `050f0ab4-c4e0-4a4e-9c61-6165781c6546`.
- Connexion MCP dans Claude Code : `claude mcp add --transport http higgsfield https://mcp.higgsfield.ai/mcp` puis `/mcp` pour se connecter.
- Toujours faire un `get_cost: true` avant une génération coûteuse et annoncer le coût avant de lancer. Images `gpt_image_2_5` : toujours `quality: "low"` (0,25 crédit).

---

## 9. Environnement technique local

```bash
cd ~/Documents/Tadasong
python3 -m venv .venv
.venv/bin/pip install -r pipeline/requirements.txt
# ffmpeg est installé via Homebrew (/opt/homebrew/bin/ffmpeg) — il n'a PAS drawtext/subtitles : le texte est dessiné avec Pillow
```
- Police utilisée pour les paroles : `/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf`.
- Mac Apple Silicon, 10 cœurs : les rendus sont parallélisés (multiprocessing).
- TrendTrack (plan Starter) : pas de connecteur MCP (réservé au plan Pro) ; utilisable via le navigateur (la recherche interne `POST /api/v1/explorer/websites/search?workspaceId=f3f5dca7-4261-479f-b7c9-b6a4e1a9c5b0` fonctionne depuis une page connectée). Probablement à résilier.

---

## 10. Inventaire du dossier

```
Tadasong/
├── TADASONG.md              ← ce fichier
├── CLAUDE.md                ← règles courtes chargées automatiquement par Claude Code
├── pipeline/                ← scripts de production réutilisables (testés)
│   ├── build_clip.py        ← fonctions communes (normalisation, lecture des paroles)
│   ├── build_clip_v2.py     ← clip illustré animé (profondeur, paillettes, karaoké)
│   ├── build_anime.py       ← montage du dessin animé 3D (plans Kling + karaoké)
│   ├── transcribe.py        ← transcription horodatée (faster-whisper)
│   ├── make_audio_demo.py   ← vidéo « lecteur audio » du pack Chanson
│   ├── make_cover.py        ← pochette titrée
│   ├── make_layers.py       ← détourage + décors pour la profondeur
│   └── requirements.txt
├── assets/
│   ├── demos/               ← les 3 démos finales + tous leurs fichiers sources
│   │   ├── demos.json       ← descriptions, paroles, styles (pour le site)
│   │   ├── 1-chanson-theo/  2-clip-ines/  3-premium-adam/
│   │   └── Démo 1/2/3 ….mp4 ← versions prêtes à partager
│   └── tests-lylia/         ← premiers tests perso (cousine, mineure :
│                              usage privé uniquement, jamais sur le site ni en pub)
└── recherche/
    ├── brief-concurrence.md        ← concurrence, prix, formulaire, trous du marché
    ├── concurrents-verifies.json   ← 59 concurrents vérifiés (prix, packs, trafic)
    ├── brief-app-site-cadeau.md    ← app vs site, envoi cadeau, stack technique
    ├── noms-de-marque.md / noms-verifications.json / verification-3-noms.json
    └── shopify-livraison-legal.json ← ANCIEN (quand Shopify était envisagé) — ignoré
```

Les scripts dans `assets/demos/*/` sont des copies historiques (chemins de l'ancienne session) : **utiliser ceux de `pipeline/`**.

---

## 11. Prochaines étapes (dans l’ordre)

> Mise à jour du 01/10/2026 : on est sur **Shopify** (§12), plus sur Next.js. La liste détaillée et ordonnée de tout ce qui reste avant le 27/10 (qui fait quoi, opérations Shopify validées) est dans **`boutique/MISE-EN-PLACE.md`**.

- [x] **Toi** : acheter **tadasong.com** + **tadasong.fr** (fait le 01/10/2026, chez OVH) et brancher tadasong.com à Shopify (fait : domaine principal en https ; tadasong.fr redirige ; expéditeur `bonjour@tadasong.com` authentifié, DMARC `p=none`).
- [x] **Claude** : identité visuelle « Lever de rideau », maquette, thème sur mesure (non publié), prix en € et CHF, code CADEAU10, page cadeau, scripts du process après achat (`pipeline/email_resend.py`, `controle_paroles.py`, `page_cadeau.py`), skill `commandes` réécrit.
- [x] **Toi** : choisir les 2 heures fixes des passages « traite les commandes » : **9 h et 19 h** (§13).
- [x] **Toi** : compte **Resend** gratuit + domaine `tadasong.com` (expéditeur `bonjour@tadasong.com`, le même que Shopify) + DNS OVH + clé sur le Mac + 1er envoi réel de test (fait le 01/10/2026 au soir, `boutique/RESEND.md` §3).
- [ ] **Toi** : contrôles de l’envoi réel qui restent (SPF/DKIM/DMARC « PASS », envoi programmé sur l’offre gratuite, Gmail/Outlook) : `boutique/MISE-EN-PLACE.md` étape 3. Boîte `bonjour@tadasong.com` et réponse : faites (§13).
- [x] **Claude** : métachamps (16), clip de démo d’Adam dans Fichiers, vidéo de démo de la page cadeau, prix en € et CHF et page cadeau sur le thème non publié (vérifié par l’API le 01/10/2026 vers 21 h 30).
- [ ] **Claude** (avec ton « oui ») : envoyer les dernières versions du thème : questionnaire (`theme/CADEAU_PUSH.md`, zone quiz) et textes du site (`theme/TEXTES_PUSH.md`), 19 fichiers.
- [ ] **Claude** : espace paroles avec IA (décision du 01/10 au soir, §13), en cours dans `paroles-ia/` et le thème.
- [ ] **Toi** : Flow (`boutique/FLOW.md`), notifications (`boutique/NOTIFICATIONS.md`), mode test des paiements.
- [ ] **Toi + Claude** : commande test complète (paroles, réponse, page cadeau, « Ta-da ! », cadeau programmé, avis J+3) : liste des tests dans l’ordre dans `boutique/TESTS-LANCEMENT.md`.
- [ ] **Toi** : publier le thème, modèle `creer` de la page « Créer sa chanson », retirer le mot de passe **au plus tard le 27/10** ; vente au prix normal **dès le 28/10**.
- [ ] **Toi** : créer **@tadasong.fr** sur Instagram et TikTok (+ `@tadasong` sur TikTok/Pinterest s’il est encore libre) ; résilier le renouvellement TrendTrack.
- [ ] Contenu organique TikTok/Reels dès la mise en ligne (démos, coulisses) ; pubs Meta le 20/11. Le budget pub reste à définir ensemble.
- [ ] Après le lancement : petite appli privée d’espace client (« Ma chanson », avancement, « Je valide », « Offrir par email »).

## 12. Boutique Shopify (décision du 01/10/2026 : thème sur mesure sur Shopify)

- Boutique : `eak722-v2.myshopify.com` (plan **Basic**, pays de l'entreprise **États-Unis**, devise boutique USD — prix en euros et CHF via Shopify Markets, fait). Nom de la boutique : « Tadasong » ; domaine principal `https://tadasong.com`. Connecteur Shopify branché dans Claude.
- Pourquoi Shopify : même design (thème codé sur mesure depuis `mockups/rideau/`), + paiement/PayPal, espace client, promos BF, relance panier, pixels, appli mobile avec notifications. Détails : `recherche/brief-shopify-faisabilite.md`.
- Applis : **remplacé par §13** (décision du 01/10/2026) : ni Proofer, ni Filemonk, ni Mechanic (Mechanic = plan B documenté). Restent Flow, Facebook & Instagram, TikTok. Petite appli privée plus tard pour l’espace client.
- Produits numériques (sans livraison), **actifs et publiés sur la Boutique en ligne** (vérifié le 01/10/2026). Prix de base en USD (≈ prix € visés) ; prix fixes en € et CHF ci-dessous :

| Produit | Product ID | Variant ID | Prix USD | Prix € visé |
|---|---|---|---|---|
| Chanson personnalisée | gid://shopify/Product/16603055489415 | gid://shopify/ProductVariant/67609403163015 | 40.90 | 34,90 |
| Clip illustré animé | gid://shopify/Product/16603055915399 | gid://shopify/ProductVariant/67609403621767 | 63.90 | 54,90 |
| Premium dessin animé 3D | gid://shopify/Product/16603055948167 | gid://shopify/ProductVariant/67609403654535 | 114.90 | 99,00 |
| Option express 24 h | gid://shopify/Product/16603055980935 | gid://shopify/ProductVariant/67609403687303 | 11.90 | 9,90 |
| Option 2e version | gid://shopify/Product/16603056013703 | gid://shopify/ProductVariant/67609403720071 | 11.90 | 9,90 |
| Option paroles illustrées | gid://shopify/Product/16603056046471 | gid://shopify/ProductVariant/67609403752839 | 5.90 | 4,90 |

- Thème : `theme/` (OS 2.0) → zip `tadasong-theme-rideau.zip` à importer (Boutique en ligne → Thèmes → Ajouter un thème → Importer un fichier zip). L'API autorise l'écriture de fichiers de thème uniquement sur un thème NON publié.
- **Prix par pays (fait le 01/10/2026)** : marché Europe (FR, BE, LU, MC) en EUR et marché Suisse (CH, LI) en CHF, avec prix fixes (34,90 / 54,90 / 99 / 9,90 / 9,90 / 4,90) et catalogues actifs. Vérifié par l'API. Le reste du monde voit les prix USD. Identifiants dans `boutique/MARCHES-EUR.md` §8.
- **Code CADEAU10** (01/10/2026) : –10 % sur tout, une fois par client, sans date de fin, non cumulable. Utilisé par le bouton « Crée la tienne » de la page cadeau.

## 13. Process après achat — décisions du 01/10/2026 (voir `recherche/process-apres-achat.md`)

- **Plus de Proofer, Filemonk ni Mechanic** (0 $/mois d’applis). Emails : notifications Shopify natives + **Resend gratuit** (3 000/mois, envoi programmable jusqu’à 30 jours) lancé par Claude pendant la routine ; Brevo gratuit en secours. Mechanic reste un **plan B** documenté (`boutique/MECHANIC-cadeau.md`, réglage `canal_cadeau` = `mechanic`).
- **Validation des paroles TACITE** (choix de la personne) : paroles envoyées dans le corps d’un email (avec question de prononciation si doute) ; le client a **12 h** pour demander un changement ; sans réponse, la création démarre. Express 24 h : pas de fenêtre, création dans le même passage.
- **Promesse « Livraison en 48 h » conservée** (choix de la personne) → **2 passages « traite les commandes » par jour, à heures fixes, sans exception**. Paroles au 1er passage après la commande ; production au 1er passage après la fin de la fenêtre de 12 h. Passages **espacés de 10 à 14 h** (ex. 9 h et 19 h) : pire cas ≈ 40 h pour une Chanson, ≈ 42 h pour un Clip ou un Premium (+1 h la semaine du changement d’heure), ≈ 19 h en express ; des passages rapprochés (ex. 8 h et 12 h) feraient dépasser 48 h (`boutique/MISE-EN-PLACE.md` §3.1). En cas de demande de modification, le délai repart de la validation de la nouvelle version (à dire dans la FAQ).
- **Livraison** : page privée par commande (fichiers dans Shopify Files) + email « Ta-da ! ». **Cadeau** : email au destinataire programmé via Resend (≤ 30 jours ; au-delà, programmé lors d’un passage ultérieur).
- **Domaines tadasong.com / tadasong.fr achetés chez OVH** : DNS géré chez OVH (brancher à Shopify, authentifier l’expéditeur Shopify, ajouter les enregistrements Resend).
- Espace perso (« Ma chanson », « Je valide ») : après le lancement, appli privée gratuite.

**Mise en œuvre (01/10/2026)**
- **Routine** : `.claude/skills/commandes/SKILL.md` (« traite les commandes », 6 temps par passage : réponses des clients → nouvelles paroles + E2 → production → livraison → cadeaux → modifications E2b). Étiquettes : `a-ecrire` → `paroles-envoyees` → `en-production` → `livre` ; `valide` supprimée (la validation est notée dans `brief.json`) ; repères `express`, `cadeau`, `page-cadeau`, `cadeau-a-programmer`, `cadeau-programme`, `cadeau-envoye`, `cadeau-annule`, `avis-demande`. Les étiquettes cadeau résument toutes les chansons de la commande (`cadeau-envoye` seulement quand plus aucun cadeau n’attend) ; l’état de chaque chanson est dans son `brief.json` (`cadeau_etat`). Commande à plusieurs chansons : étape de la commande = la chanson la moins avancée, fin de fenêtre = la plus tardive. Retouche après livraison : SKILL §9.6.
- **Heure limite** : dans `brief.json` (`fin_fenetre`, recopiée de `paroles_limite` écrit par `email_resend.py`) et sur la commande (métachamp `tadasong.fin_fenetre`, « Paroles – réponse attendue avant »).
- **Scripts** : `pipeline/controle_paroles.py` (code 0 avant E2), `pipeline/email_resend.py` (E2, E2b, E3, E4, E5 ; `--etiquettes`), `pipeline/page_cadeau.py` (page privée ; `corriger-envoi` donne les commandes Resend), `pipeline/paroles_pdf.py` (PDF livré, plus une épreuve).
- **Réglages** : `pipeline/emails/config.json` → `expediteur` = `Tadasong <bonjour@tadasong.com>` (domaine `tadasong.com` vérifié chez Resend le 01/10/2026 au soir), `canal_cadeau` = `resend`, `canal_tada` = `resend` (E3 par Resend, exécution Shopify sans notification ; `shopify` seulement après le test de `boutique/NOTIFICATIONS.md` §2).
- **Livraison dans Shopify** : mutation `LivrerCommande` (liens de la page + `fulfillmentCreate` + `livre`) ; Flow envoie l’avis J+3 sur « Order fulfilled » (`boutique/FLOW.md`).
- **Guides** : `boutique/MISE-EN-PLACE.md` (ce qui reste avant le 27/10), `NOTIFICATIONS.md`, `RESEND.md`, `PAGE-CADEAU.md`, `FLOW.md`, `EMAILS.md`, `GUIDE-APPLIS.md` (plus que Flow, Messaging et les applis pub).
- **Simulation** du 01/10/2026 (4 commandes fictives, faux serveur Resend, réponses Shopify simulées) : Chanson standard, Clip + cadeau à J+10 + remerciement, Premium express, Chanson avec demande de modification → toutes livrées dans les délais. Vérification adverse puis correctifs le soir même : deux chansons-cadeaux dans une commande (le 2e cadeau était bloqué par `cadeau-envoye`), express relu avant Suno, retouche après livraison, cadeau anonyme, « Remercier » sans nom, cadeau déplacé à plus de 30 jours.
- **Emails opérationnels (01/10/2026)** : boîte `bonjour@tadasong.com` (OVH, sur Mac + iPhone) ; expéditeur Shopify authentifié (6 CNAME + DMARC `p=none` chez OVH) ; Resend : team « Tadasong », domaine **tadasong.com** (racine, région Irlande) **Verified**, expéditeur `Tadasong <bonjour@tadasong.com>` (pipeline/emails/config.json), clé « Sending access » dans `~/.tadasong/resend.env` (600). Test réel E2 envoyé à l'iCloud de la personne : arrivé en boîte de réception, réponse bien reçue sur bonjour@. RayanKnows utilisera une autre team Resend.
- **Heures des 2 passages « traite les commandes » : 9 h et 19 h** (heure de Paris), tous les jours (choix de la personne, 01/10/2026). Pire cas ≈ 39 h 30 (Chanson), ≈ 42 h (Clip/Premium), ≈ 19 h (Express).
- **Décision du 01/10/2026 (soir)** : on **encourage le client à répondre** (« Répondez OK pour lancer la création tout de suite, ou dites-nous quoi changer ») ; dès qu'il valide, production au passage suivant. Sans réponse sous 12 h : on lance quand même (mention discrète). **Espace paroles avec IA à construire dès maintenant (avant le 27/10)** : page privée par commande (lien dans l'email E2, sans compte) façon tchat, boutons « C'est parfait » / « Changer quelque chose », IA (API Claude) qui réécrit selon nos règles, 3 retouches IA max puis la personne reprend la main ; backend Cloudflare Worker ; la personne a déjà des comptes Cloudflare et Anthropic (autre business) → clés/espace dédiés à Tadasong.
- **Conservation (choix de la personne, 01/10/2026)** : pages cadeau/livraison et fichiers livrés (vidéo, MP3, PDF) supprimés **6 mois** après la livraison (à dire dans l'email « Ta-da ! ») — `PAGE-CADEAU.md` §6.
- **Avis et chiffres (02/10/2026)** : réaffichés avec étiquettes puis RETIRÉS à la demande de la personne (section Avis masquée, preuve sociale du hero vide) ; à remettre avec de vrais avis. Historique : réaffichés, **avec leurs étiquettes « Exemple » / « chiffres d'exemple »** (envoyé sur le thème non publié, index.json md5 9c8d96ee…). Claude ne retire pas ces étiquettes tant que les avis/chiffres sont fictifs ; à remplacer par de vrais avis clients (avec accord) dès que possible — piste : 5 à 10 chansons offertes à l'entourage en octobre contre un avis honnête.
- **Reste à faire (02/10/2026)** : mettre en ligne l'espace paroles (accès Anthropic workspace « Tadasong » + plafond, appli Shopify Dev Dashboard `write_orders`, compte Cloudflare séparé → `paroles-ia/README.md` §2), créer la page « Mes paroles » (PAROLES_PUSH.md), Flow, notifications (NOTIFICATIONS.md), commande test (TESTS-LANCEMENT.md), textes légaux (personne), publication du thème + modèle `creer` + retrait du mot de passe le jour J.
- **Espace paroles, mise en place (02/10/2026)** : tests Worker 138/138 ; secret des liens créé (`~/.tadasong/paroles.env`, 600) — NE PLUS LE RECRÉER ; métachamps de commande `tadasong.paroles` et `tadasong.paroles_journal` créés ; page « Mes paroles » créée (`gid://shopify/Page/762766066055`, handle `mes-paroles`, modèle `paroles`, seo.hidden = 1). Reste : accès Shopify Dev Dashboard, compte Cloudflare + `wrangler login`, workspace/clé Anthropic, `wrangler deploy` + secrets, adresse du Worker dans la section, Flow « 3 · Espace paroles : alerte », essai complet.
- **Espace paroles EN LIGNE (02/10/2026)** : Worker `https://tadasong-paroles.serveur-traduction.workers.dev` (compte Cloudflare de la personne, sous-domaine `serveur-traduction`), 4 secrets rangés par la personne (Shopify client credentials de l'appli Dev Dashboard « Tadasong – Espace paroles » installée, clé Anthropic du workspace « Tadasong », secret des liens). Testé : santé OK, 401 sans jeton, CORS limité à tadasong.com, accès Shopify OK (commande inventée → `commande_introuvable`). `page.paroles.json` pointe sur le Worker (md5 4989dfac…, envoyé). `pipeline/emails/config.json` → `espace_paroles` reste à `false` jusqu'à la commande test complète. Scripts : `paroles-ia/outils/mise-en-ligne.sh` et `mise-en-ligne-suite.sh`. `src/shopify.js` journalise maintenant la raison d'un refus de jeton (ex. app_not_installed).
- **Test espace paroles réussi (02/10/2026, commande test #1001)** : E2 envoyé, client (la personne) a posé une question vague → l'IA a demandé des précisions → « refrain plus rigolo » → version 2 → validée ; étiquettes `paroles-validees` + `alerte-paroles` posées par le Worker ; coût IA ≈ 0,04 $. Test arrêté avant production (choix de la personne). Thème sur mesure PUBLIÉ par la personne (boutique toujours sous mot de passe). `pipeline/emails/config.json` → `espace_paroles` = true.
- **Décision (02/10/2026)** : la routine doit tourner SANS le Mac → routine cloud Anthropic 9 h / 19 h (chantier en cours, `boutique/ROUTINE-CLOUD.md`). Emails clients envoyés automatiquement après contrôles (doute = demander) ; crédits Higgsfield : Clip automatique, Premium sur accord ; Suno sur iPhone + dépôt du MP3 via une page « Atelier » privée ; notes pour Claude (réponses clients) dans l'Atelier.
- **Routine cloud créée (02/10/2026)** : `trig_01VtuswsUzQBYus5kXCHNiCS` « Tadasong – traite les commandes (9 h / 19 h) », **désactivée** (essais à faire, `boutique/TESTS-ROUTINE-CLOUD.md`), cron UTC `5 7,8,17,18 * * *` (2 passages réels 9 h 05 / 19 h 05 Paris, garde-fou), Opus 5.5, dépôt privé `bilelossa/Tadasong`, connecteurs Shopify + Higgsfield seulement, environnement `env_01U7JcbCVefdGnJPotoKANWR` (renommé « tadasong » par la personne ; c'était l'environnement de la routine Daba, aujourd'hui désactivée : si Daba est réactivée, lui créer son propre environnement). Atelier en ligne : `https://tadasong-atelier.serveur-traduction.workers.dev/atelier` (4 secrets rangés), métachamps `tadasong.dossier/routine/atelier` créés, #1001 rangée dans Shopify.
- **Décisions du 02/10/2026 (fin d'après-midi)** : (1) **Premium = TOUTE la chanson animée en 3D** (≈ 300 crédits Higgsfield ≈ 15 € par Premium, toujours sur accord de la personne ; l'abonnement Starter ne suffit pas : une recharge par Premium) ; (2) **Suno reste manuel** (pas d'API officielle ; ElevenLabs écarté pour l'instant) ; (3) corrections : textes de durée, objet de l'email cadeau + FAQ « indésirables », images en qualité basse forcée + alertes de crédits et de renouvellement, pochette automatique (0,25 crédit). Constat : les crédits Higgsfield sont PARTAGÉS avec le projet RayanKnows (56 crédits dépensés par RayanKnows les 01-02/10) ; solde 87,75 au 02/10, renouvellement ≈ 29/10.
- **03/10/2026** : délai du Premium **maintenu à 48 h** (choix de la personne : répondre vite aux demandes d'accord, garder des crédits d'avance) ; descriptions des fiches produits Chanson, Clip, Premium et option Express alignées (`productUpdate`, « Livraison en 48 h après paiement », Express « 24 h après paiement », « toute la chanson » pour Clip et Premium). Le thème en ligne étant publié, les nouveaux textes vont sur une **copie** `gid://shopify/OnlineStoreTheme/210991481223` « Tadasong – textes durées (03/10) », à publier par la personne après aperçu.
- **03/10/2026** : la personne a **publié** la copie « Tadasong – textes durées (03/10) » (`gid://shopify/OnlineStoreTheme/210991481223`, rôle MAIN vérifié par l’API). L’ancien thème `210883576199` reste non publié, en secours. Les prochaines modifications du thème passent par une nouvelle copie (`theme/ENVOI-NOTES.md`).
- **03/10/2026** : commande test **#1001** mise de côté avec l'étiquette `livre` (la routine lit les commandes payées sans `livre`) ; à retirer pour la reprendre. Higgsfield lu le 03/10 : **928,02 crédits, formule « plus »** (toujours partagés avec RayanKnows). Routine d'essai `trig_01EJKqyQqQqCyzWaAP6gvzd8` « vérification de l'environnement (essai, à supprimer) » créée pour le bloc 2 des tests (désactivée, Shopify en lecture seule `get-shop-info`) : à supprimer à la main dans claude.ai/code/routines (l'API ne supprime pas).
- **03/10/2026 (soir)** : la routine pointait sur l'environnement « Default » (`env_01U7JcbCVefdGnJPotoKANWR`, celui de Daba, **vide** : ni script, ni variables, ni domaines) → vérification du bloc 2 en échec. Corrigé par Claude : la routine `trig_01VtuswsUzQBYus5kXCHNiCS` et la routine d'essai utilisent maintenant l'environnement **« tadasong » `env_013P69R6omnAV587jdGHv4AW`** (celui que la personne a rempli). L'interface avait ajouté une branche de résultat `claude/awesome-lovelace` : retirée par l'API (outcomes vides, aucun envoi sur GitHub). Horaire, connecteurs (Shopify + Higgsfield), Opus 5.5 et état « en pause » inchangés.
- **03/10/2026** : Higgsfield passé au **plan Plus** (1 200 crédits/mois, ajoutés le 03/10 à 14 h 47 UTC, renouvellement ≈ 03/11 ; les 87,75 crédits Starter restants remis à zéro). Le même jour, l'autre projet a dépensé ≈ 890 crédits (Seedance 2.5, Veo 3.1, Sync Lipsync 3, voix) : solde **312,38** au soir. `credits_higgsfield.py` → `MENSUEL = 1200`.
- **03/10/2026 (soir)** : **Atelier bloqué sur « Chargement… »** : esbuild de wrangler (option keep_names) ajoutait 127 appels `__name(…)` au script de la page (servi par `.toString()`), inconnus du navigateur. Corrigé : `keep_names = false` dans `wrangler.atelier.toml` + définition de secours dans `PAGE_JS` ; aussi le mot « null » affiché dans l'écran « Note » (nouvelle fonction `remplacer()`). Nouveau test `paroles-ia/tests/bundle.test.js` (vérifie le script tel que mis en ligne) ; 246/246. Outil de contrôle visuel : `node paroles-ia/outils/atelier-local.mjs` (faux Shopify, données fictives, config « atelier-local » de `.claude/launch.json`). Atelier redéployé (version 8fc4ddd5).
- **04/10/2026 (passage au concret)** : audit d'ouverture fait (technique prêt ; restent : textes légaux CGV / mentions légales absents, mode test des paiements, mot de passe, bloc « Et maintenant ? » de la confirmation de commande, Flow non installé). **Routine cloud ACTIVÉE** le 04/10 à 16 h 22 (1er passage 19 h 05). #1001 et #1002 archivées (étiquettes `livre` + `test-range`). Test d'envoi programmé Resend vers bonjour@ à 16 h 35 (id 01a1074b…). Copie de thème « Tadasong – corrections 04/10 » `211053478279` prête (FAQ 7, genre obligatoire), à publier par la personne. Higgsfield : 81 crédits (autre projet) → Premium impossible sans recharge.
- **04/10/2026 (choix de la personne)** : 1b → liens « CGV » et « Mentions légales » masqués du pied de page (copie 211053478279) jusqu'à ce que ces textes existent ; 2 oui → adresse de contact de la politique de confidentialité à remplacer par bonjour@tadasong.com (modification refusée côté Claude par le garde-fou : faite par la personne) ; 3 non → le **Premium reste en vente**, la personne rechargera Higgsfield au besoin (la routine demande l'accord et signale le manque de crédits avant toute dépense Premium).
- **🎉 04/10/2026 vers 18 h 45 : BOUTIQUE OUVERTE** (la personne a publié la copie, corrigé le contact de la confidentialité, coupé le mode test, retiré le mot de passe). Vérifié par Claude : thème MAIN `gid://shopify/OnlineStoreTheme/211053478279` « Tadasong – corrections 04/10 » ; mot de passe désactivé (API) ; tadasong.com, www et tadasong.fr → 200 sur tadasong.com ; pied de page « Légal » = Confidentialité + Cookies ; contact confidentialité = bonjour@tadasong.com ; aucune page `cadeau-` dans le plan du site ; questionnaire public : la question Il/Elle/Neutre bloque l'étape 2 tant qu'elle est vide, puis passe, aucune erreur JavaScript. Mode test des paiements : non lisible par l'API (la 1re vraie commande le confirmera). Routine active (1er passage 19 h 05). Restent : CGV et mentions légales (puis remettre les liens), page Cookies, bloc « Et maintenant ? » de la confirmation, Flow, recharge Higgsfield avant un Premium, supprimer la routine d'essai.
- **04/10/2026** : **envoi programmé Resend vérifié sur l'offre gratuite** : email « [TEST] » programmé à 16 h 34 pour 16 h 35 (id 01a1074b…), bien reçu en boîte de réception sur bonjour@tadasong.com (confirmé par la personne). Les emails cadeau programmés (E4/E5) peuvent donc partir à la date choisie.
- **04/10/2026 (soir) — DÉCISION : Tadasong en anglais et en espagnol dès maintenant.** Pays : États-Unis (en + es, USD), Royaume-Uni (GBP), Canada (en + fr, CAD), Australie (AUD), Irlande et Espagne (EUR, prix français). **Mexique et Amérique latine exclus pour le moment.** Prix : décidés par la personne dans la session « Pricing » → `boutique/PRIX-INTERNATIONAUX.md` (source de vérité ; la session principale les applique aux nouveaux marchés). Démos EN/ES : Claude prépare tout (paroles, styles, vidéos avec les images existantes, 0 crédit Higgsfield) ; seuls les « Create » dans Suno restent à la personne (Suno non automatisable). Textes légaux : Claude traduit fidèlement les textes français existants (validité par pays : à la personne). Traductions publiées avec la relecture de Claude (pas de relecteur natif). Meta : portefeuille Tadasong séparé de RayanKnows (page, Instagram, compte pub EUR « Tadasong Ads », pixel via l'appli Shopify « Facebook & Instagram ») en cours de création par la personne. Repérage : `recherche/international-reperage-2026-10-04.json` ; construction en cours (workflow).
- **04/10/2026 (nuit) — PRIX (session « Pricing », validés par la personne)** : France/BE/LU/MC/IE 29,90 / 44,90 / 79 € ; Suisse 29,90 / 44,90 / 79 CHF ; options inchangées ; prix de base 35 / 52 / 90 / 15 / 12 / 6 $ (reste du monde). 6 nouveaux marchés en **BROUILLON** avec prix fixes : États-Unis, Royaume-Uni, Canada, Australie, Europe Sud et Est (dont l'Espagne), Europe Nord. Grille complète et gid : `boutique/PRIX-INTERNATIONAUX.md` (relue par l'API par la session principale). Restent à la session principale : présences web/sous-dossiers, langues, passage en ACTIVE, `[prix_retouche]` par devise et prix de secours du thème. Affichage des taxes des nouveaux marchés : décision de la personne avant activation.
- **05/10/2026 — ORDRE DE MISE EN LIGNE OBLIGATOIRE de l'anglais et de l'espagnol** (sinon l'espace paroles EN/ES affiche « service indisponible » : l'ancien Worker refuse l'en-tête `X-Tadasong-Langue` envoyé par la page en /en et /es, et répondrait en français ; et l'ancien pipeline de la routine cloud ne trouve « aucune ligne de chanson » dans une commande EN/ES) : **1)** pousser sur GitHub le pipeline (`lire_commande.py`, `langues.py`, `langues_emails.py`, `pipeline/emails/fr|en|es/`, `config.json`), les skills `commandes` et `commandes-cloud` et `boutique/ROUTINE-CLOUD.md` (la routine cloud travaille sur le clone GitHub) ; **2)** déployer le Worker `tadasong-paroles` (`paroles-ia/`, `wrangler deploy`, avec l'accord de la personne) et vérifier qu'une requête OPTIONS avec l'en-tête `X-Tadasong-Langue` est acceptée (`access-control-allow-headers` le contient) ; **3)** seulement ensuite, publier la copie du thème avec les langues en/es (et activer les langues dans Shopify). Tant que 2) n'est pas fait, aucune page /en ou /es ne doit être publiée. Fiche produit : en français, rendu et bouton « Ajouter au panier » inchangés ; en anglais et en espagnol, le bouton mène au questionnaire (`/en/pages/creer?pack=…`), une chanson ne s'achetant pas sans ses réponses.
- **05/10/2026 — Shopify en 3 langues (rien de visible au public)** : copie de thème « Tadasong – 3 langues (05/10) » `gid://shopify/OnlineStoreTheme/211083428231` (41 fichiers, md5 = git) ; langues en et es activées NON publiées, rattachées à tadasong.com en langues alternatives (/en et /es répondent 404 au public) ; 462 traductions enregistrées sur la copie (accueil, en-tête, pied de page, référencement, page créer, 6 produits, 4 pages, menus, politique de confidentialité). Aperçu : `https://tadasong.com/?preview_theme_id=211083428231` puis /en et /es (le cookie d'aperçu montre aussi les langues non publiées). **Présences web des 6 nouveaux marchés impossibles avant la publication de en/es** (Shopify : UNPUBLISHED_LANGUAGE). Ordre de lancement : 1) la personne regarde l'aperçu ; 2) elle publie la copie ; 3) publier en et es ; 4) créer les présences web (/en-us, /en-gb, /en-ca, /en-au, Europe Nord, Europe Sud et Est) ; 5) commande test EN/ES ; 6) passer les marchés en ACTIVE (feu vert de la personne + affichage des taxes décidé). Workers paroles et atelier redéployés le 05/10 (en-tête X-Tadasong-Langue accepté).
- **05/10/2026 (matin)** : la personne a **publié la copie « Tadasong – 3 langues (05/10) »** (MAIN = `211083428231`) et **publié l'anglais et l'espagnol** (tadasong.com/en et /es en ligne, vérifié : 200, bonne langue, aucune traduction manquante). Taxes : **comprises** sur les 6 nouveaux marchés (choix de la personne). Présences web créées et rattachées (marchés toujours en DRAFT) : US `/en-us` `/es-us` (86930653575), Royaume-Uni `/en-gb` (86930686343), Canada `/en-ca` `/fr-ca` (86930719111), Australie `/en-au` (86930751879), Europe Nord `/en-eu` `/fr-eu` `/es-eu` (86930784647), Europe Sud et Est `/es-es` `/en-es` `/fr-es` (86930817415). **Test de bout en bout EN/ES réussi** par la routine cloud (passage de 6 h 05) : commandes internes #1003 (Emma, Clip, anglais) et #1004 (Lucía, Chanson, espagnol), créées par brouillon « payé » sans argent, étiquette `test-interne`, client bonjour@tadasong.com : paroles écrites, contrôle code 0, espace paroles publié en /en et /es, emails E2 envoyés en anglais et en espagnol, 0 crédit. À ranger avant le passage de 19 h 05 (sinon production tacite).
- **🌍 05/10/2026 (matin) — 6 NOUVEAUX PAYS OUVERTS** (feu vert de la personne, marchés passés en ACTIVE par Claude) : États-Unis ($35/$52/$90, /en-us et /es-us), Royaume-Uni (£26/£39/£69, /en-gb), Canada (47/69/119 CAD, /en-ca et /fr-ca), Australie (47/69/119 AUD, /en-au), Europe Nord (31,90/46,90/83 €, /en-eu et /fr-eu), Europe Sud et Est (25,90/38,90/69 €, /es-es et /en-es). Vérifié en public : 200, bonne langue, bons prix, 0 traduction manquante sur chaque adresse. Commandes test #1003/#1004 : à ranger après que la personne a regardé les emails (la routine ne lance rien sans son bouton « Le client n'a pas répondu »). Restent : Meta (en cours par la personne), démos EN/ES (kit Suno), CGV et mentions légales (toutes langues), page Cookies, bloc « Et maintenant ? » de la confirmation (FR/EN/ES, sur ordinateur), Flow.
- **05/10/2026** : commandes test #1003 et #1004 rangées (étiquettes `livre` + `test-range`, archivées). L'annulation est refusée par le connecteur Shopify (règle de sécurité « financial ») : si la personne veut des statistiques de ventes propres, elle les annule elle-même dans l'admin (Commandes → Archivées → #1003 / #1004 → Plus d'actions → Annuler, sans prévenir le client).
