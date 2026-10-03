# Atelier Tadasong (Worker Cloudflare « tadasong-atelier »)

> **Pour qui** : vous. L’Atelier est votre page privée sur l’iPhone pour piloter les commandes quand la routine tourne dans le cloud (boutique/ROUTINE-CLOUD.md §3).
> **État au 02/10/2026** : code et tests prêts, **rien n’est déployé**, aucune clé n’existe encore.
> **Coût** : 0 € (offre gratuite de Cloudflare, partagée avec l’espace paroles).

Le même Worker sert deux choses :
- **la page Atelier** (`…/atelier`), protégée par votre lien secret ;
- **le pont de la routine** (`…/routine/v1/…`), par lequel la routine cloud lit et écrit ses métachamps Shopify. Il a sa propre clé, ajoutée par le cloud d’Anthropic : ni vous ni Claude ne la tapez.

L’espace paroles des clients (`tadasong-paroles`, `wrangler.toml`) n’est **pas touché**.

---

## 1. Ce qu’il y a dans ce dossier (pour l’Atelier)

| Fichier | Rôle |
|---|---|
| `wrangler.atelier.toml` | réglages du Worker `tadasong-atelier` (variables, journaux). **Toujours** `-c wrangler.atelier.toml` dans les commandes `wrangler`, sinon c’est l’espace paroles qui est visé |
| `src/atelier/index.js` | aiguillage des adresses, notes, accords, « aucune réponse » |
| `src/atelier/session.js` | votre clé, le cookie de connexion (60 jours), les tickets du MP3, les limites, les messages d’erreur |
| `src/atelier/pont.js` | le pont de la routine (liste blanche des métachamps) |
| `src/atelier/shopify_atelier.js` | les opérations Shopify (ROUTINE-CLOUD.md §2.11) |
| `src/atelier/mp3.js` | le dépôt du MP3 venu de Suno |
| `src/atelier/declencheur.js` | le bouton « Lancer la suite maintenant » |
| `src/atelier/page.js` | la page elle-même (HTML, CSS, JavaScript), aux couleurs « Lever de rideau » |
| `outils/atelier_cles.py` | fabrique vos deux clés **sans que Claude les voie** |
| `tests/atelier.test.js`, `tests/pont.test.js`, `tests/faux-shopify-atelier.js` | tests avec un faux Shopify (données fictives) |

---

## 2. Mise en place pas à pas (à faire par vous, ≈ 35 min)

Faites-la **après** l’étape 1 de ROUTINE-CLOUD.md §6.1 (code sur GitHub). Tout se tape dans le Terminal du Mac, depuis ce dossier :
```bash
cd ~/Documents/Tadasong/paroles-ia
```

### Étape 1 — Installer (déjà fait pour l’espace paroles)
```bash
npm install
npm test        # tout doit être vert (« fail 0 »)
```

### Étape 2 — Appli Shopify « Tadasong – Atelier » (Dev Dashboard)

Même démarche que l’espace paroles (README.md, étape 3), avec **une appli à part** : l’espace des clients garde ainsi un accès minimal.

1. dev.shopify.com → **Apps** → **Create app** → **Start from Dev Dashboard** → nom : `Tadasong – Atelier` → **Create**.
2. Onglet **Versions** : Webhooks API version **2026-10** ; Scopes : **`write_orders`**, **`write_files`**, **`read_products`** ; puis **Release**.
3. **Install app** → boutique **eak722-v2** → **Install**.
4. Admin Shopify → Applis : vérifiez qu’aucune demande d’accord n’attend.
5. Onglet **Settings** : gardez la page ouverte (Client ID et Client secret, étape 4).

### Étape 3 — Déployer le Worker
```bash
npx wrangler whoami                  # le bon compte Cloudflare ? (sinon : README.md, étape 4)
npm run deploy:atelier               # = npx wrangler deploy -c wrangler.atelier.toml
```
L’adresse affichée doit être `https://tadasong-atelier.serveur-traduction.workers.dev`. Si elle est différente, notez-la : elle sert aux étapes 6 à 9 (et à `TADASONG_PONT` dans l’environnement cloud).

À ce stade la page répond, mais **personne ne peut entrer** : aucune clé n’existe encore.

### Étape 4 — Secrets Shopify

Chaque commande demande la valeur : collez-la depuis l’onglet **Settings** de l’appli (étape 2), puis Entrée.
```bash
npx wrangler secret put SHOPIFY_CLIENT_ID -c wrangler.atelier.toml
npx wrangler secret put SHOPIFY_CLIENT_SECRET -c wrangler.atelier.toml
```

### Étape 5 — Votre clé et votre lien secret
```bash
python3 outils/atelier_cles.py atelier --vers-wrangler | npx wrangler secret put ATELIER_CLE -c wrangler.atelier.toml
```
- L’outil fabrique une clé `atl1_…` (32 octets au hasard), l’envoie **directement** au Worker par le tube, et affiche **une seule fois** votre lien : `https://tadasong-atelier.serveur-traduction.workers.dev/atelier#k=atl1_…`.
- Rangez-le **tout de suite** dans l’appli **Mots de passe** (iPhone ou Mac) : nouveau mot de passe, site `tadasong-atelier.serveur-traduction.workers.dev`, identifiant `atelier`, mot de passe = la partie après `#k=`, et le lien complet dans les notes.
- Puis effacez l’écran du Terminal (**Cmd + K**).
- Si `wrangler` affiche une erreur juste en dessous, la clé n’est **pas** enregistrée : relancez la commande (une nouvelle clé sera fabriquée).
- L’outil refuse de marcher s’il n’est pas tapé par vous dans un vrai Terminal : Claude ne peut donc pas voir la clé en le lançant à votre place.

Si votre adresse n’est pas celle par défaut (étape 3) : ajoutez `--adresse https://<votre-adresse>/atelier` après `--vers-wrangler`.

### Étape 6 — Clé du pont de la routine
```bash
python3 outils/atelier_cles.py routine
```
- Crée `~/.tadasong/routine.env` (droits 600, lu par `pipeline/dossier_shopify.py` sur le Mac) et affiche **une fois** la clé `rtn1_…`.
- Collez-la **une fois** dans claude.ai/code → environnement « Tadasong » → **Edit** → **API credentials** → **« Pont Atelier »** (site autorisé : `tadasong-atelier.serveur-traduction.workers.dev`, en-tête `Authorization`, type **Bearer**). Voir ROUTINE-CLOUD.md §8.1.
- Puis envoyez-la au Worker (rien ne s’affiche) :
```bash
python3 outils/atelier_cles.py routine --vers-wrangler | npx wrangler secret put ROUTINE_CLE -c wrangler.atelier.toml
python3 outils/atelier_cles.py verifier       # « présent, droits 600, clé au bon format »
```
- Effacez l’écran du Terminal (**Cmd + K**).

### Étape 7 — Vérifier (sans rien écrire)
```bash
A=https://tadasong-atelier.serveur-traduction.workers.dev
curl -s $A/atelier/api/sante                                   # {"ok":true}
curl -s -o /dev/null -w "%{http_code}\n" $A/routine/v1/sante   # 401 : le pont refuse sans clé (c’est voulu)
```
Puis ouvrez votre lien secret dans Safari : la page doit afficher « Dernier passage de Claude : pas encore noté » et vos commandes en cours (sans état tant que la routine n’est pas passée).

Si la page dit « Shopify ne répond pas » : Cloudflare → Workers & Pages → `tadasong-atelier` → **Logs** (§5), et regardez le champ `erreur` (ex. `jeton_http_400_invalid_client` = mauvais identifiant ; `jeton_http_400_app_not_installed` = appli pas installée, étape 2).

### Étape 8 — Facultatif : bouton « Lancer la suite maintenant »

Sans ce réglage, le bouton répond « pas encore réglé » et la routine passe quand même à 9 h et 19 h.
1. claude.ai/code/routines → la routine « Tadasong – traite les commandes » → **Edit** → **Add another trigger** → **API** → **Generate token**. Copiez l’adresse `…/fire` et le jeton (affiché une seule fois).
2. Le jeton (secret) :
```bash
npx wrangler secret put ROUTINE_DECLENCHEUR_JETON -c wrangler.atelier.toml
```
3. L’adresse (pas un secret) : dans `wrangler.atelier.toml`, enlevez le `#` devant `ROUTINE_DECLENCHEUR_URL` et collez l’adresse entre les guillemets, puis `npm run deploy:atelier`. Ou, depuis l’iPhone : Cloudflare → `tadasong-atelier` → **Settings** → **Variables and Secrets** → **Add** → type **Text**, nom `ROUTINE_DECLENCHEUR_URL` (gardée aux déploiements suivants grâce à `keep_vars`).

Un appui lance un passage ; un 2e appui dans les 10 minutes est refusé. La routine se protège aussi elle-même contre deux passages en même temps (ROUTINE-CLOUD.md §4.8).

### Étape 9 — Sur l’iPhone
1. Ouvrez le lien rangé dans Mots de passe (Safari). La clé disparaît aussitôt de l’adresse ; l’iPhone reste connecté **60 jours** (cookie posé par le Worker, que Safari n’efface pas au bout de 7 jours).
2. Safari → **Partager** → **Sur l’écran d’accueil** : l’Atelier s’ouvre alors comme une appli.
3. Au bout de 60 jours (ou après un changement de clé), la page affiche un champ « Clé » : touchez-le, l’iPhone propose la clé rangée dans Mots de passe.

---

## 3. Utiliser l’Atelier (iPhone)

| Écran | Ce que vous y faites |
|---|---|
| **Accueil** | « Dernier passage de Claude » (heure, résumé, lien vers la session), bouton **Lancer la suite maintenant**. Puis trois blocs : **À faire** (express d’abord), **En cours**, **Livrées (10 jours)** |
| **À faire → Suno** | **Textes Suno** : Titre, Style, Paroles, chacun avec **Copier** ; rappel « Mode Custom · le prénom doit être chanté « I-nès » » ; **Ouvrir Suno** |
| **Déposer le MP3** | **Choisir le MP3** (Fichiers → Téléchargements). La page vérifie : extension, contenu MP3, taille (15 Mo au plus), durée (1 à 6 min), et vous laisse réécouter. Si le nom du fichier ne ressemble pas au titre, elle demande de confirmer (le nom n’est **jamais** envoyé). Cochez **« J’ai relu bonjour@ : pas de réponse de ce client »** si c’est le cas, puis **Envoyer le MP3** → « MP3 reçu ✓ » → **Lancer la suite maintenant** |
| **Accord** (crédits Premium) | le texte de Claude et le coût (« ≈ 72 crédits ») ; **Oui, lancer** demande un 2e appui de confirmation ; **Non** |
| **Question de Claude** (doute) | **Oui** / **Non**, ou « Écrire une note « consigne » » pour expliquer |
| **Le client a-t-il répondu ?** | après la fenêtre de 12 h : **Le client n’a pas répondu** (2 appuis), ou **Il a répondu : écrire la note** |
| **Carte d’une commande** | étape, ce que Claude a fait, vos notes (« lue par Claude ✓ » ou « pas encore lue »), **Note pour Claude**, **Ouvrir dans Shopify** |
| **Note pour Claude** | « Réponse du client » (recopiée telle quelle depuis bonjour@) ou « Consigne de ma part », 2 000 signes au plus, chanson concernée. Le brouillon reste dans l’iPhone si vous quittez l’écran |
| **Réglages** (roue dentée) | **Déconnecter cet appareil** (efface aussi les brouillons de notes et les envois de MP3 en attente gardés sur l’iPhone) |

À retenir :
- Une note est une **donnée** pour Claude, jamais un accord de dépense : les crédits Premium ne partent qu’avec le bouton **Oui** de la demande, pour **ce** coût. Si Claude change le coût, la page demande de recharger.
- Un MP3 déjà déposé ne se remplace qu’avec **Remplacer ce MP3** (carte de la commande) ; l’ancien fichier est alors **supprimé définitivement** de Shopify Fichiers.
- Si Shopify met du temps à ranger le MP3, la page le dit et vérifie toute seule à la prochaine ouverture (30 min au plus).
- Toute action pose l’étiquette `atelier-note` sur la commande : la routine sait ainsi qu’il y a du nouveau, même sur une commande déjà livrée.

---

## 4. Changer une clé, couper l’Atelier

**Lien perdu, volé, ou iPhone perdu** — depuis l’iPhone, sans Mac :
1. Appli **Mots de passe** → bouton **+** → **Créer un mot de passe fort** deux fois ; collez les deux à la suite dans une note, précédés de `atl1_` (forme : `atl1_` puis le 1er mot de passe puis le 2e, sans espace). Seuls les lettres, chiffres, `-` et `_` sont acceptés, 36 caractères au moins après `atl1_`, dont 12 différents au moins : une clé trop simple (par exemple faite de `x` et de tirets) est refusée et l’Atelier reste fermé.
2. dash.cloudflare.com → **Workers & Pages** → `tadasong-atelier` → **Settings** → **Variables and Secrets** → `ATELIER_CLE` → **Edit** → collez la nouvelle valeur → **Deploy**.
3. Rangez le nouveau lien `https://tadasong-atelier.serveur-traduction.workers.dev/atelier#k=atl1_…` dans Mots de passe (à la place de l’ancien) et ouvrez-le.

Tous les appareils sont déconnectés, et les dépôts de MP3 en cours doivent être recommencés. Depuis le Mac, l’étape 5 fait la même chose plus simplement.

**Clé du pont** (si `~/.tadasong/routine.env` a fuité) : `python3 outils/atelier_cles.py routine --remplacer`, puis la nouvelle valeur dans l’API credential « Pont Atelier » **et** `… routine --vers-wrangler | npx wrangler secret put ROUTINE_CLE -c wrangler.atelier.toml`. Tant que les deux ne sont pas à jour, la routine passe ses commandes en « attend le Mac ».

**Couper l’Atelier en urgence** (page **et** pont) : Cloudflare → `tadasong-atelier` → **Settings** → **Variables and Secrets** → `ATELIER_ACTIF` → `non` → **Deploy**. La page affiche « L’Atelier est coupé » et la routine ne peut plus lire ni écrire ses métachamps (elle s’arrête proprement et vous prévient). Pour rallumer : `oui`. Un `npm run deploy:atelier` remet aussi `oui` (valeur du fichier).

---

## 5. Journaux et limites

**Où** : Cloudflare → Workers & Pages → `tadasong-atelier` → **Logs** (ou `npx wrangler tail -c wrangler.atelier.toml` sur le Mac).

**Ce qui est écrit** : une ligne par action, par exemple `{"route":"/atelier/api/note","code":"ok","ms":412,"commande":"6123456789"}`. Jamais de clé, de cookie, de ticket, de prénom, de paroles, de note, de nom de fichier, d’adresse de dépôt ni d’adresse IP. Les erreurs Shopify sont réduites à un code court (`erreur`). Les journaux automatiques de Cloudflare (adresse complète, en-têtes) sont coupés (`invocation_logs = false`).

**Temps de calcul** (offre gratuite : 10 ms par requête) : les listes de commandes et les lectures du pont sont relayées **sans être lues**. À surveiller dans Logs (colonne CPU, erreur **1102**). En cas de dépassements répétés : offre payante à 5 $/mois, **à décider par vous**.

**Limites** (par instance du Worker) : connexion 5 échecs par minute et par adresse ; API 120 appels par minute et par appareil ; notes 20 par minute ; cibles de MP3 3 toutes les 10 min par chanson ; pont 120 appels par minute ; bouton « Lancer la suite » 1 toutes les 10 min. Le limiteur de Cloudflare (`[[ratelimits]]` dans `wrangler.atelier.toml`) s’ajoute s’il est disponible sur l’offre gratuite [à tester].

---

## 6. Sécurité (résumé)

- **Lien secret** : la clé est après `#`, donc jamais envoyée à un serveur ni gardée dans les journaux ; la page l’envoie une fois (`POST /atelier/api/connexion`), puis l’efface de l’adresse.
- **Cookie** `atl_s` : `HttpOnly; Secure; SameSite=Strict; Path=/atelier`, 60 jours, signé par une clé **dérivée** d’`ATELIER_CLE`. Changer la clé déconnecte tout.
- **Comparaisons à temps constant** (SHA-256 puis `timingSafeEqual`).
- **Requêtes forgées** : chaque appel de l’API exige l’en-tête `X-Atelier: 1`, et chaque `POST` du JSON et une `Origin` égale à l’adresse du Worker.
- **Page** : aucune donnée dans le HTML, aucun script en ligne, aucune ressource externe ; en-têtes `Content-Security-Policy` (ROUTINE-CLOUD.md §3.8), `X-Robots-Tag: noindex`, `Cache-Control: no-store`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`.
- **MP3** : envoyé par l’iPhone **directement** au stockage de Shopify (le Worker ne le voit pas), sous un nom anonyme `tadasong-<12 caractères>-chanson.mp3`. Le ticket signé (15 min) fixe la commande, la chanson, la version et la taille : un ticket modifié ou trop vieux est refusé, et la taille reçue par Shopify doit être celle annoncée.
- **Pont** : clé `rtn1_…` à part (la clé de l’Atelier ne l’ouvre pas), liste blanche figée (ROUTINE-CLOUD.md §3.5) : la routine ne peut écrire **que** ses métachamps (`dossier*`, `routine`, `paroles`, `paroles_journal`, `fin_fenetre`, et `passage` sur la boutique), jamais `atelier`, ni étiquettes, ni fichiers, ni livraison.
- **Un seul auteur par métachamp** : l’Atelier n’écrit que `tadasong.atelier` (et l’étiquette `atelier-note`) ; chaque écriture porte l’empreinte lue juste avant (`compareDigest`), avec 3 essais : une note ne se perd jamais et n’écrase rien.
- **Option** : Cloudflare Access (code par email) devant `/atelier` seulement, avec une règle « Bypass » sur `/routine/*` pour ne pas couper le pont. Une carte bancaire est peut-être demandée : **à décider par vous**.

---

## 7. Tests (sur le Mac, rien n’est envoyé)
```bash
npm test                          # espace paroles (138) + pont (19) + Atelier (60) : « fail 0 »
npm run verifier-bundle-atelier   # le Worker se construit (wrangler deploy --dry-run), rien n’est envoyé
```
Les tests utilisent un faux Shopify et une fausse routine sur la machine (`tests/faux-shopify-atelier.js`), avec des données fictives (Inès, Adam, Théo). Ils couvrent : connexion (bonne et mauvaise clé, cookie modifié, expiré, clé changée, 5 échecs), `X-Atelier` et `Origin`, en-têtes de la page, notes (3 essais sur conflit, 2 000 signes, 40 notes), accords (demande inconnue, coût différent), « aucune réponse », MP3 (ticket falsifié ou expiré, taille différente, `READY` tardif, échec, double appui, remplacement), pont (clé, liste blanche, types, propriétaires, `compareDigest`, tailles, relais brut), `ATELIER_ACTIF = non`, journaux sans donnée, bouton « Lancer la suite » (appel `/fire`, 1 par 10 min), mise en forme de la page, et l’outil des clés.

---

## 8. Écarts au contrat (ROUTINE-CLOUD.md §3.4), à reporter dans le document

- `POST /atelier/api/mp3/enregistrer` accepte en plus `"remplacer": true|false` (bouton « Remplacer ce MP3 ») : sans lui, un 2e MP3 pour la même chanson est refusé (`mp3_deja_depose`) ; avec lui, le nouveau est noté puis l’ancien supprimé (`AtelierSupprimerMp3`, `ancien_supprime` dans la réponse).
- Quand Shopify n’a pas fini en 20 s, la réponse `en_cours` contient un **nouveau ticket** (30 min) à passer à `GET /atelier/api/mp3/etat` ; c’est cet appel qui note le MP3 quand il est prêt.
- Une chanson dont `a_faire` vaut `doute` accepte aussi un MP3 (cas « ce MP3 ne correspond pas », à remplacer).
- Codes en plus : `texte_vide`, `texte_trop_long`, `trop_de_notes`, `chanson_inconnue`, `commande_introuvable`, `commande_annulee`, `format_inconnu`, `occupe`, `deja_repondu` (autre réponse à une demande déjà répondue : écrire une note « consigne »), `mp3_pas_attendu`, `version_inconnue`, `taille_invalide`, `duree_invalide`, `ticket_invalide`, `ticket_expire`, `taille_differente`, `mp3_deja_depose`, `mp3_echec`, `shopify_refus`, `declencheur_refuse`, `declencheur_indisponible`.
- `GET /atelier/api/commandes` renvoie aussi `boutique` (pour le lien « Ouvrir dans Shopify ») et `maintenant`.
- `RoutineLire` et `RoutineLireLeger` du pont demandent `shop { id }` en tête (le §3.5 dit « plus le champ `shop.id` ») ; `RoutineLire` lit par pages de **10** (le §2.11 écrit 25, le §3.5 et le §3.8 disent 10).
- `passage_demande` (§2.6) n’est pas écrit : le bouton « Lancer la suite » n’est lié à aucune commande et appelle directement la routine.

Ajouts du 02/10/2026 (corrections après la vérification adverse) :
- **`AtelierCommandes` (§2.11) a changé** : `($q: String!, $inverse: Boolean!, $apres: String)`, `orders` **avant** `shop`, avec `pageInfo { hasNextPage endCursor }` en tête (validée par `validate_graphql_codeblocks`). Commandes en cours : les plus **anciennes** d’abord ; livrées : les plus récentes d’abord. Le texte du §2.11 est à remplacer par celui de `src/atelier/shopify_atelier.js`.
- `GET /atelier/api/commandes` renvoie aussi **`actives_suite`** : la 2e page des commandes en cours (51 à 100), relayée telle quelle, ou `null`. Au-delà de 100, la page affiche un bandeau (les commandes restent traitées par la routine, qui lit toutes les pages par le pont).
- Nouveau code **`passage_en_cours`** (409) : remplacer un MP3 **déjà déposé** est refusé tant que `routine.passage` est posé depuis moins de 3 h (même durée que la réservation du §4.8). Un 1er dépôt reste permis pendant un passage.
- Un MP3 que l’Atelier crée dans Fichiers mais **refuse de noter** (taille différente, MP3 déjà déposé, passage en cours, chanson qui n’attend plus de MP3, fichier `FAILED`) est **supprimé** aussitôt (`AtelierSupprimerMp3`). Il est gardé seulement si Shopify tombe en panne au moment de noter (on ne sait pas si l’écriture a eu lieu).
- L’étiquette `atelier-note` est renvoyée (`tagsAdd`) après **chaque** écriture, même si la lecture la montrait déjà.
- Numéro d’une note : toujours plus grand que `notes_lues_jusqua` (même si `tadasong.atelier` a été vidé).
- Texte d’une note : tous les caractères invisibles sont retirés (catégories Unicode Cc sauf retour à la ligne et tabulation, Cf, Co, Cs, sélecteurs de variation, remplissages Hangul, braille vide) ; U+2028, U+2029 et U+0085 deviennent des retours à la ligne.
- Clés `ATELIER_CLE` et `ROUTINE_CLE` : en plus du format, **12 caractères différents au moins** après le préfixe (une clé trop simple ferme l’Atelier ou le pont). L’outil `atelier_cles.py` applique la même règle.
- `ROUTINE_DECLENCHEUR_URL` doit être exactement `https://api.anthropic.com/v1/claude_code/routines/trig_<lettres et chiffres>/fire`, sinon `non_configure` (le jeton ne part jamais ailleurs).
- Le corps des requêtes est lu par morceaux et coupé au plafond, même sans `content-length`.

---

## 9. À tester à la mise en place

- Envoi réel du MP3 depuis Safari sur l’iPhone vers le stockage de Shopify (CORS accepté d’après la recherche B, jamais essayé depuis l’iPhone). Secours si refus : relais par le Worker (pas encore écrit).
- `stagedUploadsCreate` et `fileCreate` avec `write_files` sur la boutique (plan Basic) : premier dépôt.
- `read_products` vraiment nécessaire pour `variant { id }` (sinon le retirer de l’appli).
- Le jeton « client credentials » de la nouvelle appli (même démarche que l’espace paroles).
- Le temps de calcul réel (10 ms) sur `/atelier/api/commandes` avec 50 commandes, et que la vraie réponse de Shopify commence bien par `{"data":{"orders":{"pageInfo":…` (sinon la 2e page n’est pas demandée et la page affiche le bandeau « plus de 50 commandes en cours » dès 51).
- Le limiteur de Cloudflare sur l’offre gratuite.
- La copie dans le presse-papiers et la lecture de la durée du MP3 par Safari iOS (`<audio>`).
- `keep_vars` : qu’une variable ajoutée depuis le tableau de bord reste bien après un `deploy:atelier`.

## Regarder l’Atelier en local (sans Shopify ni Cloudflare)

`node paroles-ia/outils/atelier-local.mjs` puis ouvrir `http://localhost:8799/atelier` : le Worker tourne avec le faux Shopify des tests (commandes fictives Inès, Adam, Théo, Noé, Léa). Clé : `CLE_ATELIER` de `tests/faux-shopify-atelier.js`. À faire après chaque changement de `src/atelier/page.js` : les tests Node ne remplacent pas un vrai navigateur (bug « Chargement… » du 03/10/2026).
