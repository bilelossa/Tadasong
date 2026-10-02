# Mettre en place la routine cloud, pas à pas

> **Pour qui** : vous. Ce guide met en route la routine « traite les commandes » dans le cloud d'Anthropic, pour qu'elle tourne à 9 h et 19 h **sans le Mac** (architecture : `boutique/ROUTINE-CLOUD.md`, cité « RC »).
> **Durée** : ≈ 1 h 30, puis une demi-journée d'essais étalée sur 2 jours (`boutique/TESTS-ROUTINE-CLOUD.md`).
> **Coût fixe** : **0 €** (RC §6.2). Seuls les essais dépensent ≈ 4 crédits Higgsfield (≈ 0,20 €), après votre « oui ».
> **Règle d'or** : une clé ou un secret passe **de son écran d'origine à sa place**, jamais par le chat avec Claude, jamais dans un fichier du projet, jamais dans une capture d'écran.
> **Repères** : 📱 faisable sur l'iPhone · 💻 sur le Mac · 🤖 Claude le fait sur le Mac, **après votre « oui »**.
> **Numéros** : ceux de ce guide (cités par `TESTS-ROUTINE-CLOUD.md` et `ENVIRONNEMENT.md`). Par rapport au tableau RC §6.1 : l'Atelier sur l'iPhone est rangé à l'étape 4, les métachamps et les commandes en cours sont réunis à l'étape 6, l'étape 7 vérifie `CLAUDE.md`, l'étape 9 regroupe les essais.

---

## 0. Avant de commencer (5 min)

Cochez tout avant l'étape 1 :
- [ ] **Abonnement Claude Pro ou Max** (claude.ai → Settings → Billing). Sur Team ou Enterprise, les « API credentials » n'existent pas : arrêtez-vous et voyez-le avec Claude (RC §6.1).
- [ ] Les **3 chantiers** sont construits et leurs tests sont au vert (Claude vous le confirme : RC §7.4). Sinon, l'étape 4 n'a pas de Worker à déployer.
- [ ] Le **Mac** est allumé et branché pour les étapes 1, 4, 5 (secret des liens), 6 et 8.
- [ ] L'appli **Mots de passe** de l'iPhone est synchronisée avec le Mac (Réglages → votre nom → iCloud → Mots de passe et trousseau) : le lien secret de l'Atelier y sera rangé.
- [ ] Une heure calme **hors de 9 h – 10 h et 19 h – 20 h** (heures des passages).

Ordre à respecter : l'étape 1 d'abord. Aujourd'hui le code n'existe **que sur le Mac** : le dépôt GitHub est aussi sa sauvegarde.

---

## Étape 1 — Police libre et dépôt GitHub privé `Tadasong` (15 min)

**1a. 📱 Vous : créer le dépôt vide**
1. github.com → connectez-vous (compte `bilelossa`) → **+** en haut → **New repository**.
2. Repository name : `Tadasong`. Cochez **Private**.
3. **Ne cochez rien d'autre** (pas de README, pas de .gitignore, pas de licence) → **Create repository**.

**1a bis. 💻 Vous : la police libre des clips et des pochettes (5 min)**

La police du Mac (Arial Rounded Bold) n'existe pas dans le cloud et ne peut pas aller sur GitHub. Sans police libre dans le dépôt, la routine s'arrête net avant chaque pochette et chaque clip (« attend le Mac »). Téléchargement gratuit, à faire **par vous** :
1. Safari du Mac → `fonts.google.com/specimen/Nunito` → **Get font** → **Download all** : un fichier `Nunito.zip` arrive dans Téléchargements.
2. Ouvrez le zip (double-clic). Dans le dossier obtenu, copiez **deux fichiers** dans `~/Documents/Tadasong/pipeline/polices/` (Finder) :
   - `static/Nunito-Black.ttf` ;
   - `OFL.txt` (la licence libre : elle doit toujours accompagner la police).
3. Dites à Claude : « La police est en place (guide 1a bis) ». Il vérifie, sans réseau, que `verifier --sans-reseau` affiche « police des paroles : Nunito-Black.ttf » quand la police du Mac est écartée (`TADASONG_POLICE=pipeline/polices/Nunito-Black.ttf`), note la provenance (adresse, date, empreinte) dans `pipeline/polices/LISEZMOI.md`, puis fabrique un **clip test** sur la démo d'Adam pour que vous compariez avec le rendu du Mac (LISEZMOI, « Validation obligatoire »). Le rendu vous déplaît : dites-le, on essaie Varela Round.

**1b. 🤖 Claude sur le Mac (après votre « oui »)**

Dites à Claude : « Mets le projet sur GitHub (GUIDE-ROUTINE-CLOUD.md étape 1b) ». Il fait, dans cet ordre :
1. Le contrôle A.1 de `boutique/TESTS-ROUTINE-CLOUD.md` (liste de ce qui partirait, sans rien envoyer). Il vous montre :
   - le nombre de fichiers (≈ 450) et la taille (≈ 18 Mo) ; la police `pipeline/polices/Nunito-Black.ttf` et son `OFL.txt` y sont ;
   - `commandes/` = seulement `README.md` et `_exemple/` (sans `emails/`) ;
   - aucun `assets/` (donc rien de `assets/tests-lylia/`), aucun `mockups/`, `.zip`, `.env`, `node_modules` ;
   - « aucune clé ».
2. Après votre « oui » sur cette liste :
```bash
cd ~/Documents/Tadasong
git init -b main
git add -A
if git diff --cached --name-only | grep -E '^commandes/' | grep -vE '^commandes/(README\.md|_exemple/)' \
   || git diff --cached --name-only | grep -E '^commandes/_exemple/emails/|^(assets|mockups)/|\.zip$|(^|/)\.env$|\.dev\.vars$|node_modules/|settings\.local'; then
  git reset -q; echo "STOP : fichier interdit ci-dessus, rien n'est envoyé"
elif ! ls pipeline/polices/*.ttf >/dev/null 2>&1; then
  git reset -q; echo "STOP : police libre absente (étape 1a bis), rien n'est envoyé"
else
  git commit -q -m "Tadasong : code, modèles, skills et docs (sans données de clients)" \
  && git remote add origin https://github.com/bilelossa/Tadasong.git && git push -u origin main
fi
```
   - « STOP » = rien n'est enregistré ni envoyé (`git reset` retire la liste préparée) : Claude vous montre la ligne fautive.
3. Si `git push` demande de se connecter : c'est **vous** qui le faites, dans le Terminal : `gh auth login` → GitHub.com → HTTPS → « Login with a web browser » → collez le code affiché dans la page qui s'ouvre. Claude relance ensuite `git push`.

**1c. 📱 Vous : vérifier sur github.com**
- Le dépôt affiche **Private**.
- Le dossier `commandes` contient seulement `README.md` et `_exemple` ; il n'y a pas de dossier `assets` ni `mockups`.
- Si vous voyez un fichier qui ne devrait pas y être : laissez le dépôt en « Private » et dites-le à Claude **tout de suite** (il le retire du dépôt et de son historique, après votre « oui »).

**Ensuite, à chaque changement du code sur le Mac** (skill, scripts, modèles d'emails) : demandez « envoie les changements sur GitHub ». Claude refait le contrôle A.1, puis `git add -A`, `git commit`, `git push` après votre « oui ». La routine lit **la version de GitHub** à chaque passage : un changement non envoyé n'existe pas pour elle.

---

## Étape 2 — Donner à Claude l'accès au dépôt (📱, 3 min)

1. github.com/apps/claude → **Configure** → choisissez le compte `bilelossa`.
2. **Repository access** :
   - si « Only select repositories » est déjà choisi (par exemple avec `DabaApp`) : **ajoutez** `Tadasong` sans retirer les autres ;
   - sinon, choisissez **Only select repositories** et ajoutez `Tadasong`.
3. **Save**.
4. Vérification : claude.ai/code → nouvelle session → le sélecteur de dépôt propose `bilelossa/Tadasong`. Fermez la session sans rien lancer.

Si un jour GitHub est déconnecté, la routine saute ses passages pendant 72 h puis se coupe (RC §4.8) : vous ne recevez plus d'email récap. Refaites alors cette étape.

---

## Étape 3 — Appli Shopify « Tadasong – Atelier », avec la portée `write_files` (📱 ou 💻, 10 min)

C'est une **nouvelle** appli, à côté de « Tadasong – Espace paroles » (qui garde `write_orders` seul : n'y touchez pas). Elle permet à l'Atelier de lire vos commandes, d'écrire vos notes et de ranger le MP3 de Suno dans **Shopify Fichiers** (RC §3.7).

1. Admin Shopify → **Paramètres** → **Applications** → **Développer des applis** : le lien mène au Dev Dashboard (dev.shopify.com).
2. **Apps** → **Create app** → **Start from Dev Dashboard** → nom : `Tadasong – Atelier` → **Create**.
3. Onglet **Versions** → nouvelle version :
   - Webhooks API version : **2026-10** ;
   - Scopes, exactement ces trois :
     - `write_orders` (commandes, métachamps, étiquettes ; comprend la lecture) ;
     - `write_files` (dépôt du MP3 dans Shopify Fichiers ; comprend la lecture des fichiers) ;
     - `read_products` (demandé par Shopify pour lire la variante de chaque ligne) ;
   - **Release**.
4. **Install app** → boutique **eak722-v2** → **Install**. Lisez l'écran d'accord : il doit citer commandes, fichiers et produits, rien d'autre.
5. Admin Shopify → **Applications** : l'appli apparaît, **sans** demande d'accord en attente. S'il y en a une, acceptez-la.
6. Onglet **Settings** de l'appli : gardez la page ouverte. Le **Client ID** et le **Client secret** servent à l'étape 4.

À savoir :
- Ajouter une portée plus tard = nouvelle version, **Release**, puis vérifier le point 5.
- Une boutique **en période d'essai** refuse les MP3 dans Fichiers. La boutique est sur le plan Basic : le premier dépôt le confirmera (TESTS 3.7) [T].

---

## Étape 4 — Le Worker Atelier, ses clés, et l'Atelier sur l'iPhone (💻 vous, Terminal, 15 min)

Le détail et les messages d'erreur sont dans `paroles-ia/ATELIER.md`. Ces commandes se tapent **par vous** dans le Terminal : l'outil des clés refuse de marcher s'il est lancé par Claude (il ne peut donc pas voir vos clés).

```bash
cd ~/Documents/Tadasong/paroles-ia
npx wrangler whoami
npx wrangler deploy -c wrangler.atelier.toml
```
- `whoami` doit montrer le **même compte** que l'espace paroles (sous-domaine `serveur-traduction`).
- `deploy` affiche l'adresse `https://tadasong-atelier.serveur-traduction.workers.dev`. Une autre adresse : arrêtez-vous et dites-le à Claude (elle est écrite dans l'environnement cloud et le récap).

Puis les secrets, **une ligne à la fois** :
```bash
npx wrangler secret put SHOPIFY_CLIENT_ID -c wrangler.atelier.toml
npx wrangler secret put SHOPIFY_CLIENT_SECRET -c wrangler.atelier.toml
python3 outils/atelier_cles.py atelier --vers-wrangler | npx wrangler secret put ATELIER_CLE -c wrangler.atelier.toml
```
1. Les deux premières lignes : collez le **Client ID**, puis le **Client secret** de l'étape 3 quand c'est demandé.
2. La 3e ligne affiche **une seule fois** votre lien secret `…/atelier#k=atl1_…`. Rangez-le aussitôt dans l'appli **Mots de passe**, comme l'outil l'indique : nouveau mot de passe, site `tadasong-atelier.serveur-traduction.workers.dev`, identifiant `atelier`, **mot de passe = la partie après `#k=`** (elle commence par `atl1_`), et **le lien complet dans le champ Notes** (c'est lui que vous ouvrirez). Puis effacez l'écran (⌘K). Relancer cette ligne fabrique une **nouvelle** clé et déconnecte tous vos appareils.
3. La clé du pont (`rtn1_…`) ne se fabrique **pas** maintenant : elle se fait à l'étape 5d, juste au moment de la coller dans l'environnement cloud (sinon il faudrait garder le Terminal ouvert entre deux étapes).

Vérifications (Safari) :
- `https://tadasong-atelier.serveur-traduction.workers.dev/atelier/api/sante` → `{"ok":true}` ;
- `https://tadasong-atelier.serveur-traduction.workers.dev/routine/v1/sante` → refus 401 (normal : il faut la clé du pont, faite à l'étape 5d).

**L'Atelier sur l'iPhone (📱, 2 min)** : appli Mots de passe → `tadasong-atelier…` → copiez le lien des **Notes** → collez-le dans Safari. La page se connecte, puis efface la clé de l'adresse. **Partager** → **Sur l'écran d'accueil** → nom « Atelier ». La connexion dure 60 jours ; ensuite, rouvrez le lien depuis Mots de passe.

Clé perdue ou à changer, depuis l'iPhone : RC §3.2 (« Changer la clé depuis l'iPhone »). Couper l'Atelier en urgence : Cloudflare → Workers & Pages → tadasong-atelier → Settings → Variables and Secrets → `ATELIER_ACTIF` = `non`.

---

## Étape 5 — L'environnement cloud « Tadasong » (💻 conseillé, 15 min)

Tout ce qu'il faut coller est dans `.claude/skills/commandes-cloud/ENVIRONNEMENT.md` (ouvrez-le sur github.com, dépôt Tadasong, ou dans le Finder). Faites cette étape sur le **Mac** : le secret des liens se copie depuis le Terminal.

**5a. 📱 Nouvelle clé Resend, « envoi seulement »**
1. resend.com → **API Keys** → **Create API Key**.
2. Name : `tadasong-cloud-envoi` ; Permission : **Sending access** ; Domain : **tadasong.com** → **Add**.
3. La clé (`re_…`) s'affiche **une seule fois** : gardez l'onglet ouvert pour 5d. Ne touchez pas à la clé du Mac (`tadasong-mac-envoi`).

**5b. Créer l'environnement**
1. claude.ai/code → sélecteur d'environnement (icône nuage, sous la zone de texte) → **Add environment**.
2. Name : `Tadasong`.
3. Network access : **Custom**, case **« Also include default list of common package managers »** cochée, puis les domaines de `ENVIRONNEMENT.md` §2 (copier-coller du bloc, un par ligne).
4. Environment variables : collez le bloc de `ENVIRONNEMENT.md` §3 (11 lignes).

**5c. La seule ligne secrète : `PAROLES_HMAC_SECRET`**
1. Dans le Terminal du Mac (copie **sans afficher**) :
```bash
grep -E '^(export )?PAROLES_HMAC_SECRET=' ~/.tadasong/paroles.env | sed 's/^export //' | tr -d '\n' | pbcopy
```
2. Dans le champ Environment variables : nouvelle ligne à la fin → ⌘V. La ligne commence par `PAROLES_HMAC_SECRET=`.
3. Videz le presse-papiers : `pbcopy < /dev/null`.
4. **Ne recréez jamais ce secret** : tous les liens « Mes paroles » déjà envoyés aux clients cesseraient de marcher.

**5d. Script d'installation, puis les deux clés**
1. Setup script : collez le bloc de `ENVIRONNEMENT.md` §4 → **Create environment**.
2. Rouvrez l'environnement : **Edit** (crayon) → **API credentials** → **Add credential**, type **Bearer** : `Resend envoi`, hôte `api.resend.com`, en-tête `Authorization` préfixe `Bearer`, valeur = la clé `re_…` de 5a → **Connect**. Fermez l'onglet Resend.
3. 💻 La clé du pont, fabriquée **maintenant** (Terminal du Mac, une ligne à la fois) :
```bash
cd ~/Documents/Tadasong/paroles-ia
python3 outils/atelier_cles.py routine
```
   Elle crée `~/.tadasong/routine.env` (droits 600, pour le Mac de secours) et affiche **une seule fois** la clé `rtn1_…`. Sans fermer le Terminal : **Add credential**, type **Bearer**, `Pont Atelier`, hôte `tadasong-atelier.serveur-traduction.workers.dev`, en-tête `Authorization` préfixe `Bearer`, valeur = cette clé → **Connect**.
4. 💻 Puis envoyez la même clé au Worker (sans l'afficher) et vérifiez :
```bash
python3 outils/atelier_cles.py routine --vers-wrangler | npx wrangler secret put ROUTINE_CLE -c wrangler.atelier.toml
python3 outils/atelier_cles.py verifier
```
   `verifier` : fichier présent, droits 600, format correct (jamais la valeur). Maintenant seulement, effacez l'écran du Terminal (⌘K), comme l'outil le demande.

| Name | Allowed websites | Header | Value |
|---|---|---|---|
| `Resend envoi` | `api.resend.com` | `Authorization`, préfixe `Bearer` | la clé `re_…` de 5a |
| `Pont Atelier` | `tadasong-atelier.serveur-traduction.workers.dev` | `Authorization`, préfixe `Bearer` | la clé `rtn1_…` du point 3 |

Les clés ne se réaffichent jamais, et Claude ne les voit jamais : le proxy d'Anthropic les ajoute aux requêtes vers ces deux adresses seulement (RC §8.1). Clé du pont perdue avant d'être collée : `python3 outils/atelier_cles.py routine --remplacer`, puis refaites les points 3 et 4.

**5e. L'identifiant de l'environnement** : Claude en aura besoin à l'étape 8. Il le retrouve lui-même (`RemoteTrigger`, ou `/remote-env` dans le terminal de Claude Code). Il commence par `env_` : ce n'est pas un secret.

Pourquoi la clé Resend du cloud est « envoi seulement » : si elle fuyait, elle ne permettrait ni de lire vos emails ni de changer vos réglages. Conséquence : la routine ne peut pas **déplacer** ou **annuler** un cadeau déjà programmé ; elle vous demande de le faire dans resend.com (demande `resend_manuel` dans l'Atelier, RC §4.3).

---

## Étape 6 — Métachamps et commandes en cours (🤖 Claude sur le Mac, après votre « oui », 5 min)

Dites à Claude : « Étape 6 du guide routine cloud ». Il :
1. relit l'état des définitions (`DefinitionsCloud`, RC §2.11, lecture seule) et vous montre ce qui existe ;
2. après votre « oui », crée les 3 définitions `tadasong.dossier`, `tadasong.routine`, `tadasong.atelier` (`CreerDefinitionsCloud`, validée avant), invisibles de la boutique et de l'espace client ; puis relit (`DefinitionsCloud`) ;
3. lance `python3 pipeline/dossier_shopify.py verifier` (sur le Mac, avec `~/.tadasong/routine.env`) : pont joignable, clé acceptée ;
4. pour chaque commande **en cours** sur le Mac (aujourd'hui la commande test #1001), après votre « oui » :
```bash
python3 pipeline/dossier_shopify.py lire --requete "name:#1001" --ouvrir
python3 pipeline/dossier_shopify.py suivi commandes/1001 --a-faire <étape actuelle> --texte "<où elle en est>"
python3 pipeline/dossier_shopify.py ranger commandes/1001
python3 pipeline/dossier_shopify.py vitrine 1001 --ecrire
```
   La 1re ligne prépare la carte de la commande pour l'Atelier (`vitrine` la refuse sans elle). Elle ne touche pas au dossier du Mac tant que Shopify n'en a pas : elle répond « pas encore dans Shopify : … à ranger ».
5. vous demande d'ouvrir l'Atelier : #1001 doit apparaître avec son étape.

À partir de là, **Shopify est la mémoire** : les dossiers `commandes/<n°>/` du Mac ne sont plus que des copies de travail (skill Mac §0 bis).

---

## Étape 7 — Les règles du projet (2 min)

Le fichier `CLAUDE.md` du dépôt dit « demander avant toute dépense ». Pour la routine cloud, votre décision du 02/10/2026 le remplace pour deux choses : les emails clients après contrôles, et les crédits du Clip illustré. Sans cette exception écrite dans `CLAUDE.md`, la routine lirait deux règles contraires.

**État au 02/10/2026** : la ligne a déjà été ajoutée à `CLAUDE.md` (« Exception décidée par la personne le 02/10/2026 pour la routine cloud… »). À faire par vous :
- [ ] la relire et la valider ;
- [ ] décider pour la **pochette** des packs **Chanson** et **Premium** (≈ 0,25 crédit, ≈ 0,01 €). Celle du pack Clip fait partie du Clip illustré : automatique. Le skill cloud suit la ligne telle qu'elle est : **sans** le mot « pochette », il vous demande un « Oui » dans l'Atelier pour chaque pochette Chanson ou Premium ; **avec**, il la crée seul. Pour l'automatique, demandez à Claude d'ajouter « et la pochette (≈ 0,25 crédit) » à cette ligne ;
- [ ] `TADASONG.md` §13 : Claude y note « routine cloud en place » à la fin des essais, avec votre accord ;
- [ ] puis « envoie les changements sur GitHub » (étape 1, fin).

---

## Étape 8 — Créer la routine, **désactivée** (📱 + 🤖, 10 min)

L'horaire d'une routine est stocké en **heure UTC** (heure de Londres en hiver). Pour tomber à 9 h et 19 h à Paris toute l'année, la routine démarre **4 fois** par jour (7 h 05, 8 h 05, 17 h 05 et 18 h 05 UTC) et son texte arrête aussitôt les 2 démarrages « en trop » (RC §8.3). Résultat : **2 passages par jour, à 9 h 05 et 19 h 05**, sans rien changer le 25/10/2026 (heure d'hiver) ni le 28/03/2027 (heure d'été).

**Voie A (conseillée) — 📱 vous, dans l'interface**
1. claude.ai/code/routines → **New routine** → **Cloud**.
2. Name : `Tadasong – traite les commandes (9 h / 19 h)`.
3. Instructions : le texte du bloc de `.claude/skills/commandes-cloud/PROMPT.md` (copie exacte, de « Tu es la routine cloud… » à « …court en français. »).
4. Model : **Opus 5.5**. Repository : `bilelossa/Tadasong`. Environment : **Tadasong**.
5. Trigger : **Schedule**, quotidien, **9 h 05** (Claude corrigera l'horaire juste après).
6. **Connectors** : gardez **seulement Shopify et Higgsfield**. Retirez tous les autres (Clay, Claude Docs…) : une routine peut utiliser tous les outils d'un connecteur, sans demander.
7. **Create**, puis mettez l'interrupteur sur **off** (désactivée).

Puis dites à Claude, sur le Mac : « Étape 8 : règle l'horaire de la routine Tadasong ». Il :
- lit la routine (`RemoteTrigger list` puis `get`, lecture seule) et vous montre : désactivée, modèle, dépôt, environnement, connecteurs ;
- après votre « oui », change seulement l'horaire : `RemoteTrigger update` avec `{"cron_expression": "5 7,8,17,18 * * *"}` ;
- relit (`get`) : horaire, `enabled: false`, 2 connecteurs seulement. Il note l'adresse du connecteur Shopify pour mémoire.

**Voie B — 🤖 Claude crée tout (après votre « oui »)**
1. Claude fabrique le corps complet avec le script A.3 de `boutique/TESTS-ROUTINE-CLOUD.md` (texte exact de `PROMPT.md`, `enabled: false`, cron `5 7,8,17,18 * * *`, identifiant `env_…` de l'étape 5, UUID neuf). Le script refuse un corps incomplet. Le modèle du corps est au RC §8.3.
2. Il lui manque l'adresse du connecteur Shopify (inconnue au 02/10/2026) : c'est pourquoi la voie A est conseillée.
3. Après votre « oui » sur le corps affiché : `RemoteTrigger create`, puis `get` pour tout vérifier.

Dans les deux cas, la routine reste **désactivée** jusqu'à la fin de l'étape 9.

---

## Étape 9 — Les essais, puis l'activation (½ journée sur 2 jours)

Suivez `boutique/TESTS-ROUTINE-CLOUD.md` dans l'ordre :
1. **Bloc 1** (Claude, 2 min) : contrôles automatiques sur le Mac.
2. **Bloc 2** (15 min) : une session cloud ordinaire vérifie l'environnement : outils, réseau, clés ajoutées par le proxy. Un refus `403 host_not_allowed` = un domaine à ajouter (étape 5b, point 3), puis on refait le test.
3. **Bloc 3** : la commande test de bout en bout (Clip pour Adam, cadeau dans 10 jours). Chaque passage se lance à la main : claude.ai/code/routines → la routine → **Run now**, avec le texte **« maintenant »**. Sans texte, le garde-fou l'arrête hors de 9 h et 19 h. Votre « oui » est demandé avant ce bloc (≈ 4 crédits Higgsfield).
4. **Bloc 4** : doutes, Premium refusé, coupure, pont en panne, Mac puis cloud.
5. **Bloc 5** : si tous les critères sont cochés, **activez** l'interrupteur de la routine.

Après l'activation : les 3 premiers jours, lisez chaque email récap et ouvrez la session d'un passage sur deux (appli Claude → onglet Code). Le **25/10/2026**, vérifiez que les récaps arrivent toujours vers 9 h 30 et 19 h 30.

---

## Étape 10 — Facultatif : le bouton « Lancer la suite maintenant » (📱 + 💻, 5 min)

Sans ce bouton, la suite d'une commande attend le passage suivant (9 h ou 19 h). Avec lui, la livraison part dès que vous avez déposé le MP3 : c'est ce qui garde la promesse des 48 h dans le pire cas (RC §1.3).
1. 📱 claude.ai/code/routines → la routine → **Edit** → **Add another trigger** → **API** → copiez l'adresse (`…/routines/trig_…/fire`) → **Generate token** : le jeton s'affiche **une fois**.
2. 💻 Dans le Terminal (une ligne à la fois, collez quand c'est demandé) :
```bash
cd ~/Documents/Tadasong/paroles-ia
npx wrangler secret put ROUTINE_DECLENCHEUR_JETON -c wrangler.atelier.toml
```
3. 💻 Variable `ROUTINE_DECLENCHEUR_URL` = l'adresse copiée : Cloudflare → Workers & Pages → tadasong-atelier → Settings → Variables and Secrets → Add → type **Text** (ou dans `wrangler.atelier.toml`, puis `npx wrangler deploy -c wrangler.atelier.toml` : demandez à Claude). Détail : `paroles-ia/ATELIER.md`.
4. Essai : Atelier → **Lancer la suite maintenant** → un lien vers la session s'affiche. Un appui toutes les 10 minutes au plus ; 30 lancements par heure au plus pour la routine.

---

## Étape 11 — Facultatif : mettre à jour l'Atelier sans le Mac (10 min)

Cloudflare → Workers & Pages → tadasong-atelier → Settings → **Builds** → connecter le dépôt GitHub `bilelossa/Tadasong`, dossier `paroles-ia`, commande de déploiement `npx wrangler deploy -c wrangler.atelier.toml` [T]. Ensuite, un changement envoyé sur GitHub redéploie l'Atelier tout seul. Gratuit. À faire seulement si vous le souhaitez.

---

## Au quotidien, depuis l'iPhone

| Quand | Où | Ce que vous faites |
|---|---|---|
| Vers 9 h 30 et 19 h 30 | Mail (bonjour@tadasong.com) | lire l'**email récap** : « rien à faire », ou la liste des choses à faire |
| Quand un client répond | Mail, puis **Atelier** | recopier sa réponse : la commande → **Note pour Claude** → « Réponse du client ». Elle est lue au passage suivant (« lue par Claude ✓ ») |
| Fin d'une fenêtre de 12 h sans réponse | Atelier | bouton **« Le client n'a pas répondu »** (sans lui, pas de création tacite) |
| « À faire dans Suno » | Atelier → appli Suno | Copier titre, style, paroles → Suno (mode Custom) → Create → écouter les 2 versions et le prénom → télécharger le MP3 → Atelier → **Déposer le MP3** (case « pas de réponse de ce client » si c'est vrai) → **Lancer la suite** |
| Une demande (crédits Premium, doute, page à regarder) | Atelier | **Oui** ou **Non** ; ou une note « Consigne de ma part » si la question appelle une phrase |
| Pas de récap à l'heure habituelle | claude.ai/code/routines | le passage n'a pas eu lieu : **Run now** avec le texte « maintenant » ; voir ci-dessous |

Ce qui reste toujours à vous : Suno, répondre vous-même aux clients (3e changement, retouche, questions), l'argent, le juridique, les suppressions définitives, et les cadeaux à déplacer dans resend.com (RC §4.9).

---

## Couper, reprendre sur le Mac, dépanner

**Couper en urgence** (depuis l'iPhone) :
- la routine : claude.ai/code/routines → interrupteur sur **off** ;
- l'Atelier et le pont : Cloudflare → tadasong-atelier → `ATELIER_ACTIF` = `non` ;
- les emails du cloud : resend.com → API Keys → révoquer `tadasong-cloud-envoi`, **seulement** si aucun cadeau programmé par cette clé n'attend (RESEND.md §5).

**Reprendre sur le Mac** : routine sur **off** d'abord, puis « traite les commandes » sur le Mac (skill `commandes`, §0 bis) : il relit le même état dans Shopify. Jamais le Mac et le cloud en même temps. Pour rendre la main au cloud : finir le passage Mac (il range tout), puis routine sur **on**.

**Si quelque chose ne va pas**

| Ce que vous voyez | Cause probable | Que faire |
|---|---|---|
| Pas d'email récap | usage Claude épuisé, GitHub déconnecté, passage arrêté | claude.ai/code/routines → la routine → dernier passage ; GitHub : étape 2 ; sinon **Run now** « maintenant » ; le Mac en secours |
| Récap « ⚠️ … attend ton Mac » | une étape de production impossible dans le cloud (domaine refusé, détourage, PDF…) | lire la raison ; un domaine refusé s'ajoute à l'environnement (étape 5b), puis Run now ; sinon passage sur le Mac |
| Récap « Atelier et pont injoignables » | Worker coupé ou en panne | `ATELIER_ACTIF` = `oui` ? Cloudflare → tadasong-atelier → Logs |
| « Hors horaire : rien fait » | Run now **sans** texte en dehors de 9 h et 19 h | relancer avec le texte « maintenant » |
| L'Atelier redemande la clé | 60 jours passés, ou clé changée | rouvrir le lien depuis Mots de passe |
| Récap « outil absent : … » ou « police absente » | le script d'installation n'a pas tout installé, ou la police libre manque dans le dépôt | police : étape 1a bis puis « envoie les changements sur GitHub » ; outil : ouvrir la session du passage, lire `/opt/tadasong/*.log`, montrer à Claude. Les emails de paroles continuent ; la production attend |
| Doute « l'email … n'a peut-être pas pu partir » | Resend était injoignable pendant l'envoi | resend.com → **Emails** : cherchez l'email (destinataire, heure). Là = **Oui** ; absent = **Non** (la routine le renvoie) |

---

## Où vivent les clés (aucune valeur ici)

| Clé | Où elle est rangée | Qui la voit |
|---|---|---|
| Clé Resend `tadasong-cloud-envoi` (envoi seulement) | API credential « Resend envoi » de l'environnement cloud | personne (ajoutée par le proxy d'Anthropic) |
| Clé du pont `ROUTINE_CLE` | API credential « Pont Atelier » ; secret du Worker ; `~/.tadasong/routine.env` (Mac, 600) | personne dans le cloud ; le Mac de secours |
| Votre clé de l'Atelier `ATELIER_CLE` | secret du Worker ; votre lien dans Mots de passe | vous |
| Client ID et secret de l'appli « Tadasong – Atelier » | secrets du Worker | personne |
| Secret des liens `PAROLES_HMAC_SECRET` | variable de l'environnement cloud ; `~/.tadasong/paroles.env` (Mac) ; secret du Worker paroles | vous (le skill interdit à Claude de l'afficher, les scripts le masquent) |
| Jeton du bouton `ROUTINE_DECLENCHEUR_JETON` (facultatif) | secret du Worker | personne |

Aucune de ces clés n'est dans le dépôt GitHub, dans le texte de la routine, ni dans une conversation avec Claude.
