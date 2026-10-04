# Resend : les emails de Tadasong (paroles, « Ta-da ! », cadeau)

> Pour qui : vous (mise en place, une seule fois, environ 45 min) et Claude (envois pendant la routine « traite les commandes »).
> Coût : **0 €**. Offre gratuite de Resend : 3 000 emails/mois, 100/jour. Aucun achat, aucune appli Shopify.
> Script : `pipeline/email_resend.py` (Python du Mac, rien à installer). Modèles : `pipeline/emails/`. Tests : `pipeline/emails/tests/`.
> Décisions appliquées (TADASONG.md §13) : validation **tacite** des paroles avec une fenêtre de **12 h**, promesse « Livraison en 48 h », 2 passages par jour, domaines chez **OVH**.

> ⚠️ **Un seul canal pour l’email cadeau.** Décision du 01/10 (TADASONG.md §13) : c’est **Resend** (ce script) qui envoie l’email cadeau. La tâche Mechanic (`boutique/MECHANIC-cadeau.md`, gardée en plan B) envoie **elle aussi** cet email dès que la commande porte l’étiquette `livre`. Si elle est installée et active, le destinataire le recevrait **deux fois**. Donc :
> - **Resend (réglage actuel)** : `"canal_cadeau": "resend"` dans `pipeline/emails/config.json`. N’installez pas la tâche Mechanic, ou laissez-la en **mode test**.
> - **Mechanic (plan B)** : mettez `"canal_cadeau": "mechanic"`. Le script refuse alors `cadeau` et `cadeau-parti` (code 1).
> - Garde-fou : Claude passe les étiquettes Shopify de la commande avec `--etiquettes "…"` (ou `brief.json` → `etiquettes`). `cadeau-envoye` (posée par **Claude** quand tous les cadeaux de la commande sont partis, SKILL `commandes` §1 ; par Mechanic en plan B) ou `cadeau-test-envoye` (Mechanic) bloquent l’envoi (code 7 ; le message du script parle de Mechanic dans tous les cas) ; `cadeau-annule` aussi (code 1). C’est pourquoi Claude ne pose `cadeau-envoye` que lorsque plus aucun cadeau de la commande n’attend.
> - Le skill `commandes` (§9) suit ce réglage depuis le 01/10/2026 : E4/E5 par ce script, `--etiquettes` transmis, `commande_cree_le` et `fin_fenetre` dans `brief.json`.

**Légende**
- **[V]** : vérifié le 01/10/2026 dans la documentation officielle (liens au §11).
- **[T]** : à tester lors de la mise en place (§6).
- **[S]** : supposé, rien ne le documente.

---

## 0. En bref

| # | Email | À qui | Quand | Commande lancée par Claude |
|---|---|---|---|---|
| E2 | « Les paroles de la chanson de Théo sont prêtes » (paroles dans l’email, question de prononciation, heure limite) | acheteur | 1er passage après la commande | `send <dossier> paroles` |
| E2b | « Paroles modifiées » (version 2, 3…) | acheteur | après une demande de changement | `send <dossier> paroles-modifiees --changements "…"` |
| E3 | « Ta-da ! La chanson de Théo est prête » (lien de la page, téléchargements, date du cadeau) | acheteur | livraison | `send <dossier> tada` |
| E4 | Email cadeau « Mamie Jo t’a offert une chanson · Tadasong » | destinataire | date choisie (programmé) | `schedule <dossier> cadeau --le auto` |
| E5 | « Ça y est, le cadeau est parti » (facultatif) | acheteur | même heure qu’E4 | `schedule <dossier> cadeau-parti --le auto` |

Numérotation : celle de la mission « emails ». Elle diffère de `recherche/process-apres-achat.md` §2.4 :

| Ici | process-apres-achat §2.4 |
|---|---|
| E2 paroles | E2 |
| E2b paroles modifiées | E2 « version 2 » |
| — | E3 rappel « plus que 6 h » : **non fait** (voir §10) |
| E3 Ta-da | E4 |
| E4 cadeau | E5 |
| E5 cadeau parti | E6 |

- Chaque email a une version **HTML** (aux couleurs « Lever de rideau ») et une version **texte brut**.
- **Aucun pixel de suivi, aucun lien de suivi, aucune police téléchargée.** Le suivi des ouvertures et des clics est désactivé par défaut chez Resend [V] : ne l’activez pas.
- Les réponses des clients arrivent dans la boîte `bonjour@tadasong.com` (paramètre `reply_to`), voir §9.
- La clé Resend reste dans un fichier de votre Mac. **Vous ne la collez jamais dans le chat**, et Claude ne la lit jamais : seul le script la lit.

---

## 1. Ce que dit la documentation Resend (vérifié le 01/10/2026)

| Point | Ce qu’il faut retenir | Source |
|---|---|---|
| Envoyer | `POST https://api.resend.com/emails`, en-tête `Authorization: Bearer re_…`. Champs : `from` (chez nous `Tadasong <bonjour@tadasong.com>`), `to` (50 adresses max), `subject`, `html`, `text`, `reply_to`, `scheduled_at`, `headers`, `tags`, `attachments`. Réponse : `{"id": "…"}` [V] | send-email |
| En-tête `User-Agent` | Obligatoire, sinon refus 403 (erreur 1010) [V]. Le script envoie `tadasong-pipeline/1.0`. | introduction |
| Version texte | Si `text` manque, Resend la fabrique depuis le HTML [V]. Nous envoyons toujours notre propre version texte. | send-email |
| Étiquettes `tags` | Nom et valeur : lettres ASCII, chiffres, `_` et `-` seulement, 256 caractères max [V]. Nous mettons `modele` et `commande` (jamais de prénom). | send-email |
| Clé anti-doublon `Idempotency-Key` | 256 caractères max, gardée **24 h**. Même clé + même contenu : Resend renvoie le même id **sans renvoyer l’email**. Même clé + contenu différent : erreur 409 `invalid_idempotent_request`. Deux requêtes simultanées : 409 `concurrent_idempotent_requests`. Format conseillé : `<événement>/<identifiant>` [V] | idempotency-keys, errors |
| Programmer | `scheduled_at` en ISO 8601 (ex. `2026-08-05T11:52:01.858Z`) ou en langage naturel (`in 1 min`). **30 jours à l’avance au maximum**. Impossible par SMTP [V]. Le script envoie toujours une date ISO en UTC. | schedule-email |
| Reprogrammer | `PATCH /emails/{id}` avec `{"scheduled_at": "…"}`, ou dans le tableau de bord [V] | update-email, schedule-email |
| Annuler | `POST /emails/{id}/cancel`, ou dans le tableau de bord. **Un email annulé ne peut plus être reprogrammé** [V] | cancel-email, schedule-email |
| Lire l’état | `GET /emails/{id}` → `last_event` : `scheduled`, `sent`, `delivered`, `delivery_delayed`, `bounced`, `complained`, `failed`, `suppressed`, `canceled`, `queued`… [V] | retrieve-email, manage-emails |
| Clé « Sending access » | « Can only send emails ». Pour tout le reste (lire l’état, reprogrammer, annuler) : erreur 401 `restricted_api_key`, il faut une clé « Full access » [V]. Le comportement exact sur `PATCH` et `cancel` est [T]. | api-keys, errors |
| Clé supprimée | Un email **programmé** avec une clé supprimée **ne part pas** (« API key is no longer active ») [V] | schedule-email |
| Offre gratuite | **3 000 emails/mois et 100/jour** ; le jour est un jour UTC, remis à zéro à minuit UTC (1 h du matin à Paris en hiver, 2 h en été). Les emails **reçus** par Resend comptent aussi. 3 domaines. Contenu des emails gardé **30 jours** [V] | account-quotas-and-limits, rate-limit, pricing |
| Programmation sur l’offre gratuite | Rien ne l’exclut dans la doc, mais la page tarifs n’en parle pas → [T] (§6, étape 3) | pricing |
| Débit | 10 requêtes par seconde pour tout le compte. Au-delà : 429 `rate_limit_exceeded`, avec l’en-tête `retry-after` [V] | rate-limit |
| Mise en production | Aucune validation par Resend : un compte gratuit peut envoyer dès que le domaine est vérifié [V] | production-approval |
| Sous-domaine | Resend recommande **fortement** d’envoyer depuis un sous-domaine (ex. `updates.example.com`), pour isoler la réputation d’envoi [V]. Chez nous : choix de la personne le 01/10/2026, le **domaine principal** `tadasong.com` (même expéditeur que Shopify, §3). | add-a-domain, subdomain |
| Régions | Virginie du Nord (`us-east-1`), **Irlande (`eu-west-1`)**, São Paulo (`sa-east-1`), Tokyo (`ap-northeast-1`). Choisie à la création du domaine ; pour en changer, il faut supprimer et recréer le domaine. Les données du compte restent stockées aux États-Unis, quelle que soit la région [V] | regions |
| DNS | SPF (un MX + un TXT sur `send.<domaine>`) et DKIM (un TXT `resend._domainkey…`). **Pour les domaines créés après août 2026, Resend peut donner des CNAME à la place** : recopiez toujours exactement l’onglet *Records* [V] | manage-domains, add-a-domain |
| Délai de vérification | Souvent moins de 15 minutes, jusqu’à 72 h. Outil de contrôle : https://dns.email. Bouton « Restart verification » si rien après 72 h [V] | add-a-domain |
| DMARC | Un TXT sur `_dmarc`, en commençant par `p=none` [V] | dmarc |

Erreurs traduites par le script : 400/422 (champ refusé), 401 (clé absente ou « envoi seulement »), 403 (clé inactive, domaine non vérifié), 404 (email inconnu ou de plus de 30 jours), 409 (clé anti-doublon), 429 (débit, quota du jour, quota du mois), 500/503 (Resend indisponible) [V errors].

---

## 2. Créer le compte Resend (5 min, gratuit)

1. Allez sur https://resend.com/signup et créez le compte avec l’email de la LLC (le mot de passe, c’est vous qui le tapez : **jamais dans le chat**).
2. Restez sur l’offre **Free**. Ne saisissez aucune carte.
3. Conseillé : activez la double authentification (menu du compte → *Security*).

---

## 3. Le domaine d’envoi : `tadasong.com` (fait le 01/10/2026)

**Choix de la personne, le 01/10/2026 au soir** : Resend envoie depuis le **domaine principal** `tadasong.com`, avec la même adresse que Shopify : `pipeline/emails/config.json` → `"expediteur": "Tadasong <bonjour@tadasong.com>"`. Les clients n’ont donc qu’une adresse à reconnaître (et à ajouter à leurs contacts, `NOTIFICATIONS.md` §1). Le sous-domaine `mail.tadasong.com` prévu au départ n’est pas utilisé (aucune ligne Resend sous `mail` dans le DNS au 01/10/2026).

Constaté le 01/10/2026 (DNS public, lecture seule) : `resend._domainkey.tadasong.com` (TXT, clé DKIM de Resend) et `send.tadasong.com` (CNAME + MX + TXT SPF de Resend) existent ; le 1er envoi réel de test est parti à 19 h 33 (`commandes/_exemple/emails/journal.json`, statut « envoyé »). Resend refuse tout envoi depuis un domaine non vérifié : le domaine est donc bien **Verified**. À regarder une fois dans Resend → **Domains** : l’état « Verified » et la région choisie.

Pour refaire (nouveau compte, autre domaine) : Resend → **Domains** → **Add Domain** → le nom du domaine **exactement comme l’adresse d’expédition** (`tadasong.com` pour `bonjour@tadasong.com`) → région (Irlande conseillée pour la France) → **Add**, puis l’onglet **Records** et le §4. Si un jour vous préférez un sous-domaine (Resend le recommande pour isoler la réputation d’envoi), il faut changer `expediteur` dans `config.json` **et** la phrase des contacts de `NOTIFICATIONS.md` §1.

---

## 4. Les enregistrements DNS chez OVH (fait le 01/10/2026 ; pour mémoire)

**Où cliquer :** https://www.ovh.com/manager/ → **Web Cloud** → **Noms de domaine** → **tadasong.com** → onglet **Zone DNS** → bouton **Ajouter une entrée** (au-dessus du tableau). Un formulaire s’ouvre entre la barre d’outils et le tableau [V OVH, guide mis à jour le 31/07/2026].

Le formulaire propose **une seule liste de types** (A, AAAA, CNAME, MX, TXT, SPF, DKIM, DMARC…), chacun avec une courte description [V OVH]. Il n’y a plus de catégories.

Pour **chaque ligne** de l’onglet *Records* de Resend :

| Dans Resend | Dans le formulaire OVH |
|---|---|
| Type `MX` | type **MX** |
| Type `TXT` | type **TXT**. Prenez bien **TXT**, pas les types « SPF », « DKIM » ou « DMARC » de la liste : ce sont des assistants, et on veut coller la valeur telle quelle. |
| Type `CNAME` (si Resend en donne) | type **CNAME** |
| Name | **Sous-domaine** : recopiez le nom **sans** `.tadasong.com` à la fin. Ex. `send`, `resend._domainkey`. OVH ajoute `.tadasong.com` tout seul. |
| Content / Value | **Cible**, y compris pour un TXT. Copiez-collez, ne retapez rien. |
| Priority | **Priorité** (MX) : la valeur affichée par Resend, en général `10`. |
| — | **TTL** : laissez « Par défaut ». |

Deux pièges OVH :
- **Point final obligatoire** pour une cible qui est un nom de serveur (MX, CNAME) : écrivez la cible **avec le point** à la fin (ex. `feedback-smtp.eu-west-1.amazonses.com.`). Sans ce point, OVH ajoute votre domaine au bout de la cible et la vérification échoue [V OVH].
- Après avoir ajouté un TXT, regardez la ligne dans le tableau : la valeur ne doit pas être entourée de **deux** paires de guillemets (`""v=spf1…""`). Si c’est le cas, modifiez la ligne et retirez les guillemets que vous aviez collés [S].

Ce qui existe au 01/10/2026 pour Resend (les vraies valeurs sont celles de l’onglet *Records* de Resend) :

| Type | Sous-domaine chez OVH | Rôle |
|---|---|---|
| TXT | `resend._domainkey` | clé DKIM de Resend (`p=MIGfMA0GCSq…`) |
| CNAME (+ MX et TXT SPF lus sur le même nom) | `send` | adresse de retour des emails Resend (rebonds) et son SPF |

Ces lignes sont **sous** `tadasong.com` (`send`, `resend._domainkey`) : elles ne touchent ni aux enregistrements de Shopify (`@`, `www`, ses propres clés DKIM), ni aux MX (`mx1`–`mx3.mail.ovh.net`) et au SPF de `tadasong.com` (votre boîte `bonjour@tadasong.com`). **Ne modifiez pas** les lignes existantes. La ligne `mail` (CNAME vers le webmail OVH) n’a rien à voir avec Resend : n’y touchez pas.

### DMARC : un seul enregistrement, partagé avec Shopify

- Un domaine ne doit avoir **qu’un seul** enregistrement DMARC. Shopify le dit en toutes lettres : avec deux enregistrements DMARC, la vérification échoue et votre adresse d’expéditeur Shopify peut être remplacée par `store+123@shopifyemail.com` [V Shopify].
- Shopify demande `_dmarc` → `v=DMARC1; p=none;` quand vous authentifiez son expéditeur. Resend conseille aussi de démarrer en `p=none` [V]. **Une seule ligne suffit pour les deux** : Shopify et Resend envoient tous les deux depuis `tadasong.com`, qui n’a qu’une ligne `_dmarc` (lue le 01/10/2026 : `v=DMARC1; p=none;`).
- Donc :
  1. Dans la Zone DNS OVH, tapez `_dmarc` dans le filtre. **Une ligne existe déjà** (ajoutée pour Shopify) → ne faites rien. Si Resend affiche aussi une ligne DMARC, **ne la créez pas**.
  2. **Aucune ligne** → ajoutez-en une seule : type **TXT**, sous-domaine **`_dmarc`**, cible **`v=DMARC1; p=none;`**. C’est cette même ligne que Shopify demandera : ne la recréez pas en authentifiant l’expéditeur Shopify.
  3. **Deux lignes** → supprimez-en une pour n’en garder qu’une.
- Plus tard, une fois que tout passe (§6), vous pourrez passer à `p=quarantine` : même ligne, une seule valeur [V].

### Vérifier

1. Resend → Domains → `tadasong.com` → **Verify DNS Records**.
2. Attendez : souvent 15 minutes, parfois plus. OVH annonce jusqu’à 24 h de propagation, Resend jusqu’à 72 h [V]. https://dns.email permet de voir si les lignes sont visibles.
3. L’état doit passer à **Verified**. Ensuite seulement, les envois réels fonctionnent (avant : erreur 403 « domain is not verified », que le script traduit).

---

## 5. La clé API « envoi seulement », rangée sur le Mac

1. Resend → **API Keys** → **Create API Key**.
2. Nom : `tadasong-mac-envoi` · Permission : **Sending access** · Domain : **tadasong.com** → **Add**.
3. La clé (`re_…`) ne s’affiche **qu’une fois** [V]. Cliquez sur l’icône de copie. **Ne la collez nulle part** : ni dans le chat avec Claude, ni dans un fichier du projet.
4. Ouvrez l’application **Terminal** du Mac et collez ces 4 lignes, une par une (Entrée après chacune) :

```bash
mkdir -p ~/.tadasong && chmod 700 ~/.tadasong
( umask 077; printf 'RESEND_API_KEY=%s\n' "$(pbpaste | tr -d '[:space:]')" > ~/.tadasong/resend.env )
chmod 600 ~/.tadasong/resend.env
pbcopy < /dev/null
```

   - Ligne 2 : la clé passe du presse-papiers au fichier **sans s’afficher** à l’écran.
   - Ligne 3 : seul votre compte peut lire ce fichier (droits 600). Le script **refuse** de démarrer si les droits sont plus larges.
   - Ligne 4 : vide le presse-papiers.
5. Contrôle (n’affiche jamais la clé) :

```bash
cd ~/Documents/Tadasong
python3 pipeline/email_resend.py verifier
```

   Attendu : une ligne `Clé d’envoi : trouvée (fichier …/resend.env (droits 600), … caractères, jamais affichée) ✓`.

**Une 2e clé ? (facultatif)** Avec la clé « envoi seulement », Claude peut envoyer et programmer, mais pas **lire l’état**, **reprogrammer** ni **annuler** [V].
- **Sans 2e clé (conseillé au début)** : ces actions sont rares (un acheteur qui change la date du cadeau). Claude lance la commande ; Resend la refuse, et le script affiche **la liste des emails à changer à la main** : pour chacun, son identifiant, sa date actuelle et la nouvelle (en général E4 **et** E5). Vous les changez dans resend.com → **Emails** → l’email programmé, qui propose de le reprogrammer ou de l’annuler [V : possible dans le tableau de bord ; libellés exacts à repérer, T]. Puis Claude note **chaque email réellement changé, un par un**, avec les commandes `--deja-fait` affichées (§7).
- **Avec 2e clé** : créez `tadasong-mac-gestion` en **Full access**, copiez-la, puis dans le Terminal :

```bash
( umask 077; printf 'RESEND_API_KEY_GESTION=%s\n' "$(pbpaste | tr -d '[:space:]')" >> ~/.tadasong/resend.env ); pbcopy < /dev/null
```

  Attention : une clé « Full access » peut aussi supprimer le domaine ou les clés du compte. Elle reste sur le Mac, dans le même fichier protégé.

**Ne supprimez jamais une clé tant que des cadeaux sont programmés avec elle** : ils ne partiraient pas [V]. Pour changer de clé : créez la nouvelle, copiez-la, puis dans le Terminal (ces lignes ne remplacent que la clé d’envoi ; la clé de gestion, si vous en avez une, est gardée) :

```bash
sed -i '' '/^RESEND_API_KEY=/d' ~/.tadasong/resend.env
( umask 077; printf 'RESEND_API_KEY=%s\n' "$(pbpaste | tr -d '[:space:]')" >> ~/.tadasong/resend.env ); pbcopy < /dev/null
chmod 600 ~/.tadasong/resend.env
```

Pour la clé de gestion, remplacez `RESEND_API_KEY=` par `RESEND_API_KEY_GESTION=` sur les deux premières lignes. Contrôle : `python3 pipeline/email_resend.py verifier`. Ne supprimez l’ancienne clé dans Resend qu’après 30 jours.

---

## 6. Tester (20 min)

Toutes les commandes se lancent depuis `~/Documents/Tadasong`.

1. **Essai à blanc, sans clé ni réseau** (exemple fictif « Adam ») :

```bash
python3 pipeline/email_resend.py send commandes/_exemple paroles --a votre.adresse@gmail.com --dry-run
open commandes/_exemple/emails/apercu/paroles-v1-test.html
```

   Le dossier `commandes/_exemple/emails/apercu/` contient l’aperçu HTML, la version texte et `…requete.json` : la requête **exacte** envoyée à Resend, sans la clé.
2. **Envoi réel à vous-même** (après « Verified » au §4 ; **fait le 01/10/2026 à 19 h 33**, il reste à regarder les points ci-dessous) :

```bash
python3 pipeline/email_resend.py send commandes/_exemple paroles --a votre.adresse@gmail.com
```

   Vérifiez : l’email arrive **dans la boîte de réception** (pas dans les indésirables), l’objet commence par `[TEST]`, l’expéditeur est « Tadasong ». Dans Gmail : menu « ⋮ » → **Afficher l’original** → SPF, DKIM et DMARC doivent indiquer **PASS** [T]. Refaites le test avec une adresse Outlook/Hotmail et, si possible, Orange ou Free [T].
3. **Envoi programmé** (vérifie que la programmation marche sur l’offre gratuite — **[V] le 04/10/2026** : programmé pour 16 h 35, reçu en boîte de réception sur bonjour@) : remplacez l’heure par « dans 10 minutes » :

```bash
python3 pipeline/email_resend.py schedule commandes/_exemple paroles --a votre.adresse@gmail.com --le 2026-10-05T18:30
```

   L’email doit apparaître « Scheduled » dans resend.com → Emails, puis arriver à l’heure dite.
4. **Réponse** : répondez à l’email de test. La réponse doit arriver dans la boîte `bonjour@tadasong.com` (§9) [T].

Pour Claude : la suite de tests (faux serveur Resend local, aucune vraie clé) se lance avec
`python3 -m unittest discover -s pipeline/emails/tests -v`, et les captures d’écran avec
`python3 pipeline/emails/tests/captures.py <dossier d'aperçus> <dossier de sortie>`.

---

## 7. Au quotidien (pendant la routine « traite les commandes »)

**Règle : toujours un `--dry-run` d’abord**, montrer l’aperçu (objet, destinataire, heure limite), puis envoyer après le « oui » de la personne.

| Moment | Commande |
|---|---|
| Paroles prêtes (standard ou express : le script lit `express` dans `brief.json`) | `python3 pipeline/email_resend.py send commandes/1001 paroles` (d’abord `--dry-run`) |
| … avec une question au client | ajouter `--question "Nous avons écrit Papy Jo : c'est bien ainsi que Théo l'appelle ?"` (répétable ; ou un fichier `questions.txt` dans le dossier) |
| Nouvelle version après une demande | corriger `paroles.txt`, puis `… send commandes/1001 paroles-modifiees --changements "Mamie Jo au lieu de Mamie Josette"` (version suivante automatique) |
| Livraison | `… send commandes/1001 tada` (lien lu dans `brief.json` → `page_cadeau.url`). Seulement si `canal_tada` = `resend` dans `config.json` (réglage actuel) ; avec `shopify`, c’est la notification native qui part (`NOTIFICATIONS.md` §2) |
| Cadeau « dès que c’est prêt », ou date déjà passée à la livraison | `… send commandes/1001 cadeau --etiquettes "<étiquettes de la commande>"`, **puis** `… send commandes/1001 tada` (E3 dit alors « vient de la recevoir » ; pas besoin d’E5) |
| Cadeau à une date (≤ 30 jours) | `… schedule commandes/1001 cadeau --le auto --etiquettes "…"` puis `… schedule commandes/1001 cadeau-parti --le auto` |
| Cadeau à plus de 30 jours | même commande : le script **refuse** (code 3) et dit **à partir de quand** le programmer → étiquette `cadeau-a-programmer` (étiquettes cadeau d’une commande à plusieurs chansons : règle du SKILL `commandes` §1) |
| L’acheteur change la date | d’abord `python3 pipeline/page_cadeau.py corriger-envoi commandes/1001 --date "2026-12-24 08:00"`, qui donne la bonne commande : `… reschedule commandes/1001 cadeau --le auto` (E5 suit automatiquement) si la nouvelle date est à 30 jours ou moins ; au-delà, `cancel` puis `schedule … --version N` plus tard (Resend ne programme pas à plus de 30 jours) |
| L’acheteur annule le cadeau | `… cancel commandes/1001 cadeau --oui` (définitif ; E5 est annulé aussi). Interrompu en route (panne) ? Relancez la même commande : elle termine ce qui reste. |
| Fait à la main dans resend.com (clé « envoi seulement ») | les commandes `… --id <id> … --seul --deja-fait` affichées par le script, **une par email réellement changé** : seul le journal est mis à jour |
| Où en sont les emails ? | `… status commandes/1001` (clé « gestion » nécessaire) |

- **Heure limite** des paroles : envoi + 12 h, arrondie au quart d’heure supérieur, calculée en temps réel (juste au changement d’heure du 25/10/2026). Elle est écrite dans l’email (« Répondez à cet email avant dimanche 25 octobre à 7 h 15 (heure de Paris)… ») et dans `brief.json` → `paroles_limite`. Claude la recopie dans `brief.json` → `fin_fenetre` et dans le champ de commande « Paroles – réponse attendue avant » (`tadasong.fin_fenetre`, SKILL `commandes` §2). Autre heure : `--limite 2026-10-08T21:00`.
- **Aperçu puis envoi** : l’envoi réel reprend l’heure limite de l’aperçu (`--dry-run`) tant qu’elle laisse au moins 11 h 45 au client, c’est-à-dire si l’envoi suit l’aperçu de près. Sinon il la recalcule et l’écrit en clair (« heure limite RECALCULÉE… ») : montrez alors la nouvelle heure à la personne.
- **Date de livraison** dans l’email des paroles : 48 h après la commande. Mettez dans `brief.json` → `commande_cree_le` le `createdAt` de Shopify (date **et** heure). Avec seulement le jour (`"date": "2026-10-24"`), l’email donne le jour au plus tard (« au plus tard le lundi 26 octobre ») ; sans rien, « au plus tard 48 h après votre commande ».
- **Paroles modifiées (E2b)** : le script refuse (code 7) si `paroles.txt` et le titre n’ont pas changé depuis la dernière version envoyée. Cela évite d’envoyer deux fois la même version. Si un envoi E2b a été interrompu ou refusé, la relance reprend **la même version** (même clé anti-doublon), sans passer à la suivante.
- **E5 (cadeau parti)** : refusé tant qu’E4 n’est pas programmé ou parti, et toujours à **la même heure qu’E4** (`--le auto` lit la date d’E4 dans le journal, même si elle a été changée).
- **Adresses** : une adresse avec accents dans le nom de domaine (`zoe@café.fr`) est convertie automatiquement. Avec un accent **avant** le @ (`zoé@…`), le script refuse (code 1) : vérifiez l’adresse avec le client.
- **Dates** : `2026-12-24T08:00` = heure de Paris. Une heure qui existe deux fois (nuit du passage à l’heure d’hiver) ou pas du tout (passage à l’heure d’été) est refusée avec une explication.
- **Journal** : `commandes/1001/emails/journal.json` (id Resend, modèle, version, date d’envoi ou de programmation, historique) + une copie HTML/texte de chaque email envoyé. Rien ne sort du dossier de la commande.
- **Anti-doublon** : clé `tadasong/<dossier>/<modèle>/v<version>`. Relancer la même commande ne renvoie rien (code 7). Après une coupure réseau, une erreur 5xx, une erreur 409 « requête identique en cours », une redirection ou une réponse illisible, l’email est peut-être parti : le journal le garde « en cours », et la relance renvoie **exactement** la même requête. Resend ne l’envoie pas une 2e fois [V] (dans les 24 h : au-delà, le script demande de regarder dans resend.com).
- **Sécurité de la clé** : le script ne parle qu’à `https://api.resend.com` et ne suit jamais une redirection. La clé ne peut donc pas partir vers un autre serveur.
- **Lien de la page** : un lien `…myshopify.com/pages/cadeau-…` est réécrit sur le domaine de la boutique (`site` dans `pipeline/emails/config.json`). tadasong.com est **déjà branché** : `eak722-v2.myshopify.com` redirige vers `https://tadasong.com/` (vérifié le 01/10/2026). Gardez donc `"site": "https://tadasong.com"`. Tant que la boutique est protégée par mot de passe, les liens des emails (page cadeau, « Confidentialité ») mènent à la page `/password` : c’est normal pendant les tests.

**Codes de sortie** : 0 fait · 1 commande ou données incorrectes · 2 clé absente, mal protégée ou refusée · 3 date refusée · 4 refus de Resend (rien n’est parti) · 5 quota ou limite atteints · 6 Resend ou réseau indisponible : l’email est **peut-être** parti, relancez la même commande plus tard (même requête, sans doublon) · 7 déjà fait · 8 erreur inattendue (montrer le message à Claude).

---

## 8. Le logo (facultatif)

Par défaut, l’en-tête affiche une étoile dorée et « Tadasong » **en texte** : aucune image n’est chargée à l’ouverture.
Pour le vrai logo :
1. Shopify → **Contenu** → **Fichiers** → **Importer** → `pipeline/emails/logo-email.png` (360 × 80 px, 20 Ko, version pour fond sombre).
2. Copiez le lien du fichier (`https://cdn.shopify.com/…`) et collez-le dans `pipeline/emails/config.json` → `"logo_url"`.

C’est la même image pour tout le monde : ce n’est pas un pixel de suivi. Mais son chargement révèle l’ouverture de l’email au serveur d’images de Shopify. Le texte seul n’a pas cet inconvénient.

---

## 9. Recevoir les réponses (`reply_to`)

- Les emails disent « Répondez à cet email » : les réponses vont à `repondre_a` dans `pipeline/emails/config.json` (`bonjour@tadasong.com`, l’adresse déjà affichée sur le site).
- **Cette adresse doit exister.** Chez OVH, une **redirection gratuite** est disponible si le domaine n’a pas d’offre email [V OVH] : elle peut renvoyer `bonjour@tadasong.com` vers votre boîte habituelle. Espace OVH → Web Cloud → Emails (ou MX Plan) → `tadasong.com` → **Gestion des redirections** [T : l’intitulé exact peut varier].
- En attendant, vous pouvez mettre votre adresse habituelle dans `repondre_a` (elle sera alors visible des clients qui répondent).
- Test : écrivez à `bonjour@tadasong.com` depuis une autre adresse, et vérifiez que le message arrive.

---

## 10. Ce qui reste à vérifier

1. Programmation sur l’offre gratuite (§6, étape 3) [T].
2. Arrivée en boîte de réception (Gmail, Outlook, Orange, Free) et SPF/DKIM/DMARC « PASS » [T].
3. Rendu dans Outlook pour Windows : les coins arrondis n’y apparaissent pas (normal), le reste doit être lisible [T].
4. Refus réel d’une clé « Sending access » sur `status`, `reschedule`, `cancel` (la doc l’annonce) [T].
5. La page « Confidentialité » (`/policies/privacy-policy`) existe dans Shopify → Paramètres → Politiques [T]. Aujourd’hui, elle mène à `/password` (boutique sous mot de passe).
6. La redirection `bonjour@tadasong.com` (§9) [T].
7. **Rappel « plus que 6 h »** (process-apres-achat.md, étape 1.6) : **non fait**. La mission ne le demandait pas. Surtout, avec une clé « envoi seulement », un rappel programmé ne peut pas être annulé quand le client répond : il partirait quand même. À décider : le faire avec une clé de gestion, ou s’en passer (12 h, c’est court).
8. **Mode « J’écris mes paroles – tel quel »** : pas de variante d’email dédiée. Choix du 01/10/2026 (SKILL `commandes` §4) : E2 standard, avec la fenêtre de 12 h.
9. ~~Skill `commandes`~~ : fait le 01/10/2026 (routine en 6 temps, §0 du skill ; livraison §9).

---

## 11. Sources (consultées le 01/10/2026)

**Resend**
- send-email : https://resend.com/docs/api-reference/emails/send-email
- retrieve-email : https://resend.com/docs/api-reference/emails/retrieve-email
- update-email : https://resend.com/docs/api-reference/emails/update-email
- cancel-email : https://resend.com/docs/api-reference/emails/cancel-email
- schedule-email : https://resend.com/docs/dashboard/emails/schedule-email
- idempotency-keys : https://resend.com/docs/dashboard/emails/idempotency-keys
- manage-emails (liste des `last_event`) : https://resend.com/docs/dashboard/emails/manage-emails
- errors : https://resend.com/docs/api-reference/errors
- introduction (authentification, `User-Agent`) : https://resend.com/docs/api-reference/introduction
- rate-limit : https://resend.com/docs/api-reference/rate-limit
- account-quotas-and-limits : https://resend.com/docs/knowledge-base/account-quotas-and-limits
- pricing : https://resend.com/pricing
- production-approval : https://resend.com/docs/knowledge-base/does-resend-require-production-approval
- add-a-domain : https://resend.com/docs/add-a-domain
- manage-domains : https://resend.com/docs/dashboard/domains/manage-domains
- subdomain : https://resend.com/docs/knowledge-base/is-it-better-to-send-emails-from-a-subdomain-or-the-root-domain
- regions : https://resend.com/docs/dashboard/domains/regions
- dmarc : https://resend.com/docs/dashboard/domains/dmarc
- tracking : https://resend.com/docs/dashboard/domains/tracking
- api-keys : https://resend.com/docs/create-an-api-key · https://resend.com/docs/api-reference/api-keys/create-api-key · https://resend.com/docs/knowledge-base/how-to-handle-api-keys
- adresses de test : https://resend.com/docs/dashboard/emails/send-test-emails

**OVH**
- Modifier une zone DNS (guide mis à jour le 31/07/2026) : https://docs.ovhcloud.com/fr/guides/web-cloud/domains/dns-zone-edit
- Redirections email : https://docs.ovhcloud.com/fr/guides/web-cloud/email-and-collaborative-solutions/common-email-features/feature-redirections

**Shopify et DMARC**
- Un seul enregistrement DMARC : https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/setup-your-email
- RFC 7489 (DMARC), §6.6.3 : https://www.rfc-editor.org/rfc/rfc7489#section-6.6.3
