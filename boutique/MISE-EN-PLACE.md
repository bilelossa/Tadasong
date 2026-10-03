# Mise en place avant le 27/10/2026 : ce qui reste, dans l’ordre

> Pour qui : vous et Claude. Une seule liste (§1), puis le détail de ce que fait Claude (§2, chaque mutation annoncée puis lancée après votre « oui ») et de ce que vous faites vous-même (§3).
> Décisions appliquées (TADASONG.md §13) : plus de Proofer, Filemonk ni Mechanic (Mechanic = plan B documenté) ; emails = notifications Shopify + Resend gratuit ; validation **tacite** (12 h) ; « Livraison en 48 h » ; 2 passages par jour ; page privée par commande.
> État lu le 01/10/2026 (lecture seule) : aucune définition de métachamp `tadasong` ; domaine principal `https://tadasong.com` ; Resend en place le soir même (domaine `tadasong.com`, expéditeur `bonjour@tadasong.com`, 1er envoi réel de test à 19 h 33) ; fuseau de la boutique `Europe/Paris` ; les 6 produits sont **actifs** et publiés sur la boutique en ligne ; aucune commande ; page « Créer sa chanson » sans modèle ; thème en ligne = Horizon, thème sur mesure non publié (`gid://shopify/OnlineStoreTheme/210883576199`).
> **Relu le 01/10/2026 vers 21 h 30 (lecture seule, contrôle de complétude)** : les 16 définitions `tadasong` existent (11 de page, 5 de commande) ; le clip d’Adam est dans Fichiers (`gid://shopify/Video/77434974306695`, READY, 41 s) ; `templates/page.cadeau.json` est réglé sur ce clip et envoyé ; prix € / CHF et page cadeau sont sur le thème non publié ; devises proposées EUR et CHF ; marchés « Europe (EUR) » et « Suisse (CHF) » actifs ; langue `fr` ; seule politique remplie : « Politique de confidentialité » ; toujours aucune commande. Sur le thème non publié, **17 fichiers sont plus anciens que le dossier local** (questionnaire et textes, étapes 7 et 8) ; les 79 autres sont identiques. Les tests à faire avant l’ouverture, dans l’ordre : **`TESTS-LANCEMENT.md`**.
> Coût de tout ce qui suit : **0 €** (Resend gratuit, Flow et notifications inclus). Rien n’est acheté.

---

## 1. La liste, dans l’ordre

| # | Qui | Quoi | Où | Temps |
|---|---|---|---|---|
| 1 | Vous | ~~Choisir les 2 heures fixes des passages~~ **Fait** : 9 h et 19 h (TADASONG.md §13) | §3.1 | — |
| 2 | Vous | **Resend** : **fait** le 01/10/2026 au soir (compte, domaine `tadasong.com` vérifié, lignes DNS chez OVH, clé dans `~/.tadasong/resend.env`, 1er envoi réel de test). Boîte `bonjour@tadasong.com` (OVH, sur Mac et iPhone) : **faite**, la réponse au test est bien arrivée (TADASONG.md §13) | `RESEND.md` §3 et §9 | — |
| 3 | Vous + Claude | Contrôles de l’envoi réel qui restent : SPF / DKIM / DMARC « PASS » (Gmail → « Afficher l’original »), **envoi programmé** (offre gratuite), arrivée chez Gmail et Outlook ; `email_resend.py verifier`. Déjà vu : arrivée en boîte de réception (iCloud) et réponse reçue | `RESEND.md` §6 étapes 2 à 4, `TESTS-LANCEMENT.md` §2 | 15 min |
| 4 | Claude | ~~Définitions de métachamps~~ **Fait** (16 en place, relu le 01/10 vers 21 h 30) | §2.1 | — |
| 5 | Claude | ~~Clip complet d’Adam dans Contenu → Fichiers~~ **Fait** (`gid://shopify/Video/77434974306695`, READY) | §2.2 | — |
| 6 | Claude (ou vous) | ~~Vidéo de démo de la page cadeau~~ **Fait** (`page.cadeau.json` `7de9e676…`, même md5 sur le thème) | §2.3 | — |
| 7 | Claude | Thème non publié : nouvelle version du **questionnaire** (case « me remercier par email », correctif des prix déjà appliqué en local) : **prêt, pas encore envoyé** (4 fichiers) | `theme/CADEAU_PUSH.md` (zone quiz) | 5 min |
| 8 | Claude | Textes du site alignés sur la validation tacite et les délais : **prêts, pas encore envoyés** (15 fichiers, dont 2 copies hors zone) | `theme/TEXTES_PUSH.md` §2 à §4 | 5 min |
| 9 | Vous | **Flow** : workflow 1 (`a-ecrire`, `express`, alerte) et workflow « Avis J+3 » sur « Order fulfilled » ; désactiver d’anciens boutons 2 à 5 s’ils existent | `FLOW.md` | 20 min |
| 10 | Vous | **Notifications** : bloc « Et maintenant ? » dans la confirmation de commande, langue française, logo | `NOTIFICATIONS.md` §1 et §3 | 15 min |
| 11 | Vous | **Mode test des paiements** activé | §3.4 | 5 min |
| 12 | Vous + Claude | **Commande test complète** (pack Clip + envoi cadeau programmé), avec le test du « Ta-da ! » natif et les contrôles de la page | §3.5, `NOTIFICATIONS.md` §2 et **`TESTS-LANCEMENT.md`** (tous les tests, dans l’ordre) | 1 h 30 |
| 13 | Vous | **Publier le thème sur mesure** (après l’aperçu et `theme check` à 0 erreur) | §3.6 | 5 min |
| 14 | Vous (ou Claude) | **Modèle `creer`** pour la page « Créer sa chanson » | §3.7 (ou §2.4) | 2 min |
| 15 | Claude | Relire une page cadeau avec le thème publié (`VerifierPageCadeau` + coup d’œil) et le plan du site | `PAGE-CADEAU.md` §3 étape 8 et §5 | 10 min |
| 16 | Vous | Décider la **durée de conservation** des pages et fichiers (proposition : 6 mois) | `PAGE-CADEAU.md` §6 | 2 min |
| 17 | Vous | **Retirer le mot de passe** de la boutique (au plus tard le 27/10), puis lancer les 2 passages par jour | §3.8 | 2 min |

Ce qui n’est **plus** à faire : installer Proofer, Filemonk ou Mechanic ; demander l’autorisation d’envoi à Mechanic ; créer les boutons Flow 2 à 5 ; tester « Create from link » dans Filemonk.

**Ajouts du contrôle de complétude (01/10/2026, vers 21 h 30), à faire avant l’étape 17** (aucun ne coûte rien) :
- **A. Pied de page** (vous, éditeur du thème sur mesure → Pied de page, 5 min) : la note « Maquette « Lever de rideau » · enfants des démos fictifs · liens factices » s’affiche sur toutes les pages, et les liens Instagram, TikTok et Facebook valent `#`. Mettre les vraies adresses des comptes, ou vider le champ (le lien disparaît). Après un changement dans l’éditeur, Claude ne renvoie plus `sections/footer-group.json` sans le relire.
- **B. Pages liées au pied de page** (vous) : « Conditions générales de vente » (`/policies/terms-of-service`) et « Mentions légales » (`/policies/legal-notice`) mènent à des pages qui n’existent pas encore (Paramètres → Politiques : seule la confidentialité est remplie) ; la page « Contact » est vide (son modèle `contact` n’existe pas dans le thème sur mesure : elle affichera seulement son titre et son texte) ; la page « Cookies » a un texte provisoire. Les textes sont à votre charge (Claude ne les rédige pas) ; sinon, retirer les liens dans le pied de page.
- **C. Section des avis** (vous, 1 min) : elle affiche « Exemples d’avis — maquette. Textes d’illustration, pas de vrais clients. » À décider : la masquer dans l’éditeur jusqu’aux premiers vrais avis, ou la garder ainsi.
- **D. Textes encore à trancher** : FAQ 7 (`theme/TEXTES_PUSH.md` §6.1) ; « lien sécurisé » pour la photo du Premium (FAQ 4 et note du questionnaire), sans outil choisi ; date limite de Noël (§6.3).
- **E. Page « Créer sa chanson »** (vous, 1 min) : son texte « Le questionnaire de commande arrive très bientôt. » ne s’affiche plus avec le modèle `creer`, mais il sert de description par défaut dans Google. Le remplacer par une phrase de présentation (Pages → Créer sa chanson).
- **F. Espace paroles avec IA** (Claude, décision du 01/10 au soir, TADASONG.md §13) : en cours (`paroles-ia/`, et dans le thème `sections/lyrics-review.liquid`, `templates/page.paroles.json`, `assets/paroles.css`). Ces fichiers ne font partie d’aucune liste d’envoi actuelle : ils auront la leur. Le Worker Cloudflare et l’API Claude peuvent coûter de l’argent : Claude annonce le coût avant.

---

## 2. Claude : les opérations (mutations à confirmer)

Toutes les opérations ci-dessous ont été validées avec `validate_graphql_codeblocks` le 01/10/2026 (schéma Admin 2026-10). **Aucune n’a été exécutée.** Pour chacune : annonce en clair, votre « oui », exécution, puis contrôle des `userErrors` (vides) et de la lecture qui suit.

### 2.1 Les définitions de métachamps (étape 4)

- **Texte complet** : mutation `CreerDefinitionsCadeau` de `PAGE-CADEAU.md` §2.2 (16 définitions). Par rapport à la version précédente : `tadasong.fin_fenetre` ajouté (« Paroles – réponse attendue avant », texte, épinglé : l’heure limite de la fenêtre de 12 h s’affiche sur la commande) ; descriptions sans Mechanic ; `cadeau_envoi` et `cadeau_corrections` gardés pour le plan B, non épinglés (ils restent vides avec Resend).
- Annonce : « Je crée les 16 champs personnalisés des pages cadeau et des commandes (prénom, titre, fichiers, liens de la page, heure limite des paroles…). Rien d’autre ne change. D’accord ? »
- Contrôle (lecture) : requête `DefinitionsCadeau` (`PAGE-CADEAU.md` §2.1) → 11 définitions de page, 5 de commande. Une erreur `TAKEN` = déjà là, sans gravité.

### 2.2 Le clip complet d’Adam dans Contenu → Fichiers (étape 5)

Fichier : `assets/demos/Démo 3 - Premium dessin animé - Adam.mp4` (personnage fictif ; 29 135 067 octets ; 40,5 s ; 1080 × 1920 ; md5 `8bfd01838422618771aab32ff51f1f7d`). Dossier de travail : `commandes/_demo-adam/` (à créer ; aucune donnée de client).

1. Mutation **`PreparerEnvoi`** — annonce : « Je réserve un emplacement d’envoi chez Shopify pour le clip de démo d’Adam (29 Mo). D’accord ? »
```graphql
mutation PreparerEnvoi($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
    userErrors { field message }
  }
}
```
   Variables :
```json
{"input": [{"resource": "VIDEO", "filename": "tadasong-demo-adam.mp4", "mimeType": "video/mp4", "fileSize": "29135067", "httpMethod": "POST"}]}
```
   Réponse complète → `commandes/_demo-adam/cibles.json`.
2. Envoi du fichier (stockage Google, sans jeton Shopify ; le bac à sable peut demander l’autorisation réseau) :
```bash
python3 pipeline/staged_upload.py --cibles commandes/_demo-adam/cibles.json \
  "assets/demos/Démo 3 - Premium dessin animé - Adam.mp4" \
  --alt "Démo : clip d’Adam (personnage fictif)" --sortie commandes/_demo-adam/fichiers.json
```
   Le nom envoyé est `tadasong-demo-adam.mp4` (fin de la clé de la cible), jamais le nom local. Essayé le 01/10/2026 contre un faux stockage local : envoi complet, md5 identique.
3. Mutation **`EnregistrerFichiers`**, variables = `commandes/_demo-adam/fichiers.json` — annonce : « J’enregistre le clip de démo dans Contenu → Fichiers. D’accord ? »
```graphql
mutation EnregistrerFichiers($files: [FileCreateInput!]!) {
  fileCreate(files: $files) {
    files {
      id
      fileStatus
      alt
      ... on Video { filename }
      ... on GenericFile { url mimeType }
      ... on MediaImage { image { url } }
    }
    userErrors { field message code }
  }
}
```
   Si `userErrors` parle du nom ou de `duplicateResolutionMode` : relancer en retirant `duplicateResolutionMode` des variables.
4. Requête **`EtatFichiers`** (lecture) toutes les ~10 s avec `{"ids": ["gid://shopify/Video/…"]}` jusqu’à `READY` ; contrôler `duration` ≈ 40 500 ms et noter l’adresse de la source MP4 en 1080p ou moins.
```graphql
query EtatFichiers($ids: [ID!]!) {
  nodes(ids: $ids) {
    id
    ... on File { fileStatus fileErrors { code details message } }
    ... on Video {
      filename
      duration
      sources { format mimeType url width height }
      preview { image { url } }
    }
    ... on GenericFile { url mimeType originalFileSize }
    ... on MediaImage { image { url width height } }
  }
}
```
   Recommandé ensuite : une **page de démonstration** par le vrai chemin (`PAGE-CADEAU.md` §3 avec ce clip, aucune donnée de client), qui sert aussi au test du sitemap (`PAGE-CADEAU.md` §5).

### 2.3 La vidéo de démo de la page cadeau (étape 6)

> **Fait** (clip complet d’Adam en place). Depuis le 03/10/2026 le thème en ligne est `gid://shopify/OnlineStoreTheme/210991481223` : l’API refuse d’écrire sur le thème publié, donc toute nouvelle modification passe par une **copie** du thème (voir `theme/ENVOI-NOTES.md`).

Aujourd’hui la démo (`/pages/…?view=cadeau`) lit l’extrait de 30 s `adam-30s.mp4`. Deux façons de mettre le clip complet :
- **Vous, sans rien envoyer** (le plus simple) : éditeur du thème sur mesure → modèle de page « cadeau » → section Page cadeau → **« Vidéo de démo (Contenu > Fichiers) »** → choisir `tadasong-demo-adam` → Enregistrer.
- **Claude, par l’API** (seulement sur le thème non publié) :
  1. Lecture **`LireModeleCadeau`** : contenu actuel et `checksumMd5` de `templates/page.cadeau.json` (ne jamais renvoyer le fichier local sans relire celui du thème : un choix fait dans l’éditeur serait effacé, `theme/CADEAU_PUSH.md`).
```graphql
query LireModeleCadeau {
  theme(id: "gid://shopify/OnlineStoreTheme/210883576199") {
    id
    name
    role
    files(filenames: ["templates/page.cadeau.json"]) {
      nodes {
        filename
        checksumMd5
        body { ... on OnlineStoreThemeFileBodyText { content } }
      }
    }
  }
}
```
  2. Dans ce contenu, remplacer seulement `"video": "adam-30s.mp4"` par `"video": "<adresse MP4 notée au §2.2>"` (le réglage « Vidéo de secours » accepte une adresse complète : `snippets/file-url.liquid`). Garder `role` = `UNPUBLISHED`, sinon s’arrêter.
  3. Mutation **`ReglerVideoDemo`** — annonce : « Je change la vidéo de la démo de la page cadeau (thème non publié, un seul fichier). D’accord ? »
```graphql
mutation ReglerVideoDemo($files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: "gid://shopify/OnlineStoreTheme/210883576199", files: $files) {
    upsertedThemeFiles { filename }
    userErrors { field message code }
  }
}
```
     Variables : `{"files": [{"filename": "templates/page.cadeau.json", "body": {"type": "TEXT", "value": "<contenu modifié>"}}]}`. Puis relire avec `LireModeleCadeau` : le contenu doit contenir la nouvelle adresse.

### 2.4 Le modèle de la page « Créer sa chanson » (étape 14, si vous préférez que Claude le fasse)

Après la publication du thème sur mesure (le thème Horizon n’a pas le modèle `creer`) :
```graphql
mutation RattacherQuestionnaire {
  pageUpdate(id: "gid://shopify/Page/762727760263", page: { templateSuffix: "creer" }) {
    page { id handle templateSuffix isPublished }
    userErrors { field message code }
  }
}
```
Relire `templateSuffix` dans la réponse : il doit valoir `creer`.

### 2.5 Pendant la commande test (étape 12)

Claude suit la routine réelle (`.claude/skills/commandes/SKILL.md`), avec ses opérations validées : `CommandesParEtape` (lecture), `ParolesEnvoyees`, `ChangerEtape`, la chaîne de la page cadeau (`PAGE-CADEAU.md` §3), `CommandeAExecuter` (lecture) et `LivrerCommande` (une fois avec `notifyCustomer: true` pour le test du « Ta-da ! » natif, `NOTIFICATIONS.md` §2).

---

## 3. Vous : pas à pas

### 3.1 Les heures des passages (étape 1)
Deux heures fixes par jour, tous les jours, y compris le week-end, **espacées de 10 à 14 h** : c’est ce qui tient « Livraison en 48 h ». Exemples : 9 h et 19 h, ou 8 h et 20 h. Dites-les à Claude : il les note dans `TADASONG.md` §13.

Pire cas calculé (commande passée juste après un passage, 30 min d’écriture avant l’email des paroles, production : 1 h 30 pour une Chanson, 4 h pour un Clip ou un Premium) :

| Passages | Chanson | Clip / Premium | Express (24 h) |
|---|---|---|---|
| 9 h et 19 h | ≈ 39 h 30 (40 h 30 la semaine du 25/10) | ≈ 42 h (43 h) | ≈ 19 h |
| 8 h et 20 h | ≈ 37 h 30 | ≈ 40 h | ≈ 17 h |
| 8 h et 12 h (trop rapprochés) | ≈ 45 h 30 | 48 à 49 h : **promesse non tenue** | ≈ 25 h : **non tenue** |

Pourquoi : la fenêtre de 12 h commence à l’envoi des paroles ; si le passage suivant arrive avant sa fin, la production attend encore un passage. Avec des passages espacés de 10 à 14 h, le pire cas reste sous 43 h.

### 3.2 Resend (étapes 2 et 3)
Fait le 01/10/2026 au soir : compte, domaine `tadasong.com` (même expéditeur que Shopify : `bonjour@tadasong.com`, `RESEND.md` §3), lignes DNS chez OVH (**un seul** DMARC, partagé avec Shopify), clé rangée dans `~/.tadasong/resend.env`, 1er envoi réel de test. Il reste : la redirection gratuite OVH de `bonjour@tadasong.com` vers votre boîte habituelle (`RESEND.md` §9) et les contrôles de l’étape 3 (`RESEND.md` §6, étapes 2 à 4). Si vous changez un jour d’adresse d’expédition, dites-le à Claude : la phrase « ajoutez … à vos contacts » de `NOTIFICATIONS.md` §1 doit suivre.

### 3.3 Flow et notifications (étapes 9 et 10)
`FLOW.md` (20 min) puis `NOTIFICATIONS.md` §1 et §3 (15 min).

### 3.4 Mode test des paiements (étape 11)
Paramètres → **Paiements** → votre fournisseur → activer le **mode test** (ou la passerelle de test proposée par Shopify). Notez la carte de test indiquée par Shopify sur cette page. À désactiver avant le retrait du mot de passe.
Avec Shopify Payments (les devises EUR et CHF proposées montrent qu’il est actif) : Paramètres → Paiements → Shopify Payments → **Gérer** → « Mode test » → **Activer le mode test** → Enregistrer. Carte de test publiée par Shopify : Visa `4242 4242 4242 4242`, n’importe quelle date future, n’importe quels 3 chiffres (carte refusée : `4000 0000 0000 0341`). Détail pas à pas : `TESTS-LANCEMENT.md` §7.

### 3.5 La commande test complète (étape 12)
1. Sur la boutique (aperçu du thème sur mesure tant qu’il n’est pas publié), passez une commande **Clip illustré** avec **votre** email, un prénom fictif, et un **envoi au destinataire** vers une 2e adresse à vous, signé (pas « Anonyme »), case « me remercier par email » cochée. Date d’envoi : la **plus proche que le questionnaire propose** (il impose au moins 48 h après la commande, 24 h avec l’express : un envoi « dans 1 h » est impossible). Pour voir arriver le cadeau plus tôt, Claude pourra, une fois la chanson livrée et le cadeau programmé, le reprogrammer à « dans 1 h » avec `page_cadeau.py corriger-envoi --date …` puis `email_resend.py reschedule` (clé « gestion », sinon à la main dans resend.com) : cela teste aussi le changement de date.
2. Claude fait un passage : il lit la commande, écrit les paroles, lance le contrôle, vous montre l’email E2. Pour le test, il peut raccourcir la fenêtre à 30 minutes (`--limite`, `RESEND.md` §7).
3. Répondez à l’email des paroles en demandant un petit changement : vérifiez que votre réponse arrive bien sur `bonjour@tadasong.com` (redirection), puis transmettez-la à Claude → il envoie E2b.
4. Après la fenêtre : Claude « produit » avec les fichiers de démo d’Adam (aucune génération payante), crée la page cadeau, vous la montrez en aperçu (téléphone + ordinateur : vidéo jusqu’au bout, « Remercier »), puis E3, E4 et E5 programmés, puis `LivrerCommande` avec le test du « Ta-da ! » natif (`NOTIFICATIONS.md` §2).
5. Vérifiez : E1 (bloc « Et maintenant ? »), E2, E2b, E3, l’email cadeau à la 2e adresse à l’heure prévue, puis « le cadeau est parti » (E5) ; tous dans la boîte de réception (Gmail : « Afficher l’original » → SPF, DKIM, DMARC « PASS ») ; la commande « Traitée » dans votre espace client ; la page absente de `https://tadasong.com/sitemap.xml` (après publication).
6. Dans 3 jours : l’email d’avis J+3 (seulement si vous avez coché la newsletter au paiement).
7. Pour finir : remboursez ou archivez la commande test.

### 3.6 Publier le thème sur mesure (étape 13)
Boutique en ligne → **Thèmes** → thème sur mesure → **Publier**, une fois l’aperçu validé (accueil, questionnaire, prix en € et CHF, page cadeau). Le thème Horizon reste dans la bibliothèque : retour possible en 1 clic.

### 3.7 Le modèle « creer » (étape 14)
Boutique en ligne → **Pages** → « Créer sa chanson » → à droite, **Modèle** : `creer` → Enregistrer. Ouvrez `https://tadasong.com/pages/creer` : le questionnaire doit s’afficher (et non « Le questionnaire de commande arrive très bientôt »).

### 3.8 Retirer le mot de passe (étape 17)
Boutique en ligne → **Préférences** → **Protection par mot de passe** → décocher → Enregistrer. Avant : mode test des paiements désactivé, page « Confidentialité » en place (Paramètres → Politiques), commande test réussie. Ensuite, les 2 passages par jour commencent ; vente au prix normal dès le 28/10.

---

## 4. Versions des fichiers de la procédure (01/10/2026, fin de soirée)

Rien de cette liste ne s’envoie sur la boutique : ces fichiers restent sur le Mac (procédure, scripts, guides). Les md5 servent seulement à vérifier qu’on parle de la même version. Ce fichier-ci n’est pas dans la liste (son md5 changerait en s’y inscrivant) : il est donné dans le compte rendu de Claude.

| Fichier | md5 | État |
|---|---|---|
| `.claude/skills/commandes/SKILL.md` | `7f180c4a129ca331b70a09a40047cba6` | modifié (2e tour) |
| `boutique/NOTIFICATIONS.md` | `cbc2813de50130f2e2e3363a215d0624` | modifié (2e tour) |
| `boutique/RESEND.md` | `904a96eee0b0aff140a7957185944ab9` | modifié (2e tour) |
| `boutique/PAGE-CADEAU.md` | `d93b423a9d3a1a39b62caadc9ed74c38` | modifié (2e tour) |
| `boutique/FLOW.md` | `aa159ffb16f6a3eb28ab904f77194eff` | modifié (2e tour) |
| `boutique/EMAILS.md` | `3c80019d032d9c670bafc83d887112c9` | modifié (2e tour) |
| `boutique/GUIDE-APPLIS.md` | `59f593f5eb9e8caef4b53fdb3a1b8367` | inchangé au 2e tour |
| `boutique/MECHANIC-cadeau.md` | `786ca8c4c9b0c6432df0857fa3906042` | inchangé au 2e tour (plan B) |
| `commandes/README.md` | `9b5baf756c59be7686be0ff979ca4346` | modifié (2e tour) |
| `commandes/_exemple/brief.json` | `4643b4855b6a6d62138b68276adc4223` | modifié (2e tour) : tous les champs |
| `TADASONG.md` | `a5db17fd4400e927e9690c7eb5777930` | §6, §11, §13 modifiés (2e tour, `2970da4c…`) ; puis §13 complété par la session principale (20 h 55 : heures 9 h et 19 h, espace paroles) ; puis §0, §3, §11, §12 remis à jour au contrôle de complétude (21 h 30) |
| `pipeline/page_cadeau.py` | `adc24c6e2f02b5faf28568cd742c6a51` | modifié (2e tour) |
| `pipeline/paroles_pdf.py` | `8fab7eb54ea02633de165dffeae5d180` | inchangé au 2e tour |
| `pipeline/emails/config.json` | `e47d349e9e6c21dd1e2877fcbf156c86` | version de la personne (19 h 28), gardée telle quelle |

Contrôles relancés le 01/10/2026 au soir : emails 53 tests OK ; contrôle des paroles 39/39 ; page cadeau 68/68 ; simulation des correctifs 60/60 (faux Resend, Shopify simulé) ; 25 opérations GraphQL de la procédure validées (`validate_graphql_codeblocks`) ; blocs Liquid des notifications rendus sans erreur ; `theme check` : 0 erreur.
