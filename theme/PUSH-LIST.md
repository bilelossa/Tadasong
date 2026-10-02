
## Flux C — ajouts au thème (01/10/2026)

> **Historique (contrôle du 01/10/2026 vers 21 h 30)** : les 6 fichiers ci-dessous sont sur le thème non publié, avec le même md5 que le dossier local. La page cadeau lit maintenant les métachamps de page `tadasong.*` (une page par commande, `CADEAU_PUSH.md` zone theme) ; le lien de la page n’est plus lu par Mechanic mais par le script Resend et la notification « Ta-da ! » (TADASONG.md §13). Fichiers encore à envoyer : `CADEAU_PUSH.md` (zone quiz) et `TEXTES_PUSH.md`.

Fichiers à envoyer sur le thème non publié (gid://shopify/OnlineStoreTheme/210883576199) :

- `snippets/act-visual-form.liquid` (modifié) : la carte « formulaire » de l'acte I mène à `/pages/creer` (« Commencer le questionnaire »), le segment « J’écris mes paroles » mène à `/pages/creer?mode=paroles` ; survol discret, rendu identique au repos.
- `layout/theme.liquid` (modifié) : `<meta name="robots" content="noindex">` si `template.suffix == 'cadeau'`.
- `templates/page.cadeau.json` (nouveau) : page cadeau privée, données de démo d'Adam.
- `sections/gift-reveal.liquid` (nouveau) : lever de rideau, « Ta-da ! », lecteur, mot, téléchargements, Remercier, WhatsApp, paroles, « Crée la tienne –10 % ».
- `assets/gift.css` (nouveau)
- `assets/gift.js` (nouveau)

Après envoi : créer une page (ex. « Ton cadeau ») avec le modèle `page.cadeau`.

Contrôle croisé (01/10/2026) :
- `sections/gift-reveal.liquid` : le bouton « Crée la tienne –10 % » pointe maintenant vers `/discount/CADEAU10?redirect=/pages/creer` (lien de réduction natif de Shopify : le code est appliqué au paiement sans toucher au questionnaire). Code `CADEAU10` créé le 01/10/2026 (gid://shopify/DiscountCodeNode/2431502254471) : –10 % sur tout, une fois par client, sans date de fin, non cumulable avec d'autres codes.
- **Reste à coder avant le 27/10** : la page cadeau lit toutes ses données dans les réglages de section (démo d'Adam), communs à toutes les pages `page.cadeau`. Il faut lui faire lire des données propres à chaque commande (ex. métachamps de page `tadasong.*`, avec repli sur les réglages actuels), puis créer une page par commande (`/pages/cadeau-<code aléatoire>`) dont l'adresse va dans le métachamp de commande `tadasong.page_cadeau` (lu par Mechanic). Les fichiers MP4/MP3 doivent être hébergés dans Shopify (Contenu → Fichiers), pas via Filemonk (connexion obligatoire).
- `?mode=paroles` (lien de l'accueil) n'est pas encore lu par le questionnaire : à signaler à l'agent du questionnaire (le lien fonctionne, mais ouvre le mode « On écrit pour vous »).
