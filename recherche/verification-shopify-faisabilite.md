CONTRE-VÉRIFICATION SHOPIFY, plan BASIC (1er octobre 2026). Lecture seule, sur les sources officielles et les fiches App Store.
Légende : CONFIRMÉ = la doc officielle le dit. CORRIGÉ = l'affirmation de départ était fausse ou incomplète. NON VÉRIFIÉ = aucune source fiable trouvée.

=== RÉPONSE COURTE POUR LE FONDATEUR ===
- Espace client : oui, il existe, il est natif et gratuit sur Basic. On s'y connecte avec un code reçu par email et on y voit ses commandes.
- Ce qu'il faut ajouter : nos statuts de production, les téléchargements et le bouton « Offrir par email ». Ça passe par une petite app privée (des « extensions » d'espace client). C'est autorisé sur Basic.
- Gérer le process de vente et de livraison : dans l'admin Shopify (fiche commande, tags, champs personnalisés), avec Shopify Flow (gratuit), plus une ou deux apps : livraison du fichier, et un outil d'email pour les messages que Shopify n'envoie pas.
- Trois corrections importantes ressortent de cette vérification (détails plus bas) :
  1. Sur Basic, la section Fichiers est plafonnée à 250 vidéos, et Shopify déconseille d'y mettre des données personnelles.
  2. On ne peut pas lancer depuis Flow les déclencheurs et actions de notre propre app privée (réservé au plan Plus).
  3. Chez AnyAsset, les fichiers propres à chaque commande commencent à 20 $/mois, pas 10 $.

=== A. ESPACE CLIENT ET EXTENSIONS ===
1. CONFIRMÉ. Les anciens comptes clients (« legacy ») ne sont plus proposés : « no longer available to new stores and existing stores not using it » (26/02/2026). La date de fin définitive « will be announced later in 2026 ». Une nouvelle boutique n'a donc que les nouveaux comptes.
2. CONFIRMÉ. Connexion par code à 6 chiffres, sans mot de passe, ou via Shop, Google ou Facebook. Sessions jusqu'à 365 jours. Un profil est créé automatiquement à la première connexion. Brancher son propre système de connexion est réservé à Plus.
3. CONFIRMÉ. Sur la page d'aide « checkout apps », ces types d'apps sont disponibles dès Basic :
   - apps avec extensions pour toutes les pages de l'espace client ;
   - apps avec extensions pour les pages « merci » et « statut de commande » ;
   - web pixels ;
   - extensions après achat (post-purchase) ;
   - apps publiques utilisant Shopify Functions ;
   - Checkout Blocks (avec restrictions).
   Réservé à Plus : les extensions sur les étapes informations, livraison et paiement, et les apps privées utilisant Functions.
4. CONFIRMÉ :
   - personnaliser les pages par marché demande Advanced ou Plus ;
   - le sous-domaine account.<domaine> est créé automatiquement ;
   - le menu peut contenir des liens vers le profil, des pages d'app, des pages de la boutique et des liens externes.
   NON VÉRIFIÉ : la limite à un seul sous-domaine.
5. CONFIRMÉ. Le bouton « Racheter » se masque : Réglages > Paiement > Personnaliser > icône des réglages (changelog du 5 mai 2025).
6. CONFIRMÉ. Habillage des pages : logo, couleurs, palette et polices choisies dans une liste.
   - Depuis le 5 février 2026, on ne peut plus ajouter d'image de fond dans l'en-tête ni dans la zone principale.
   - Checkout Branding API et habillage avancé via Checkout Blocks : Plus uniquement.
   - Nuance : seule une partie de cet habillage s'applique à l'espace client (« Some of the branding… also applies »). Le thème Liquid ne s'y applique pas du tout.
7. CONFIRMÉ, avec une précision. Composants disponibles dans les extensions de compte (API 2026-07) :
   - présents : Image, Lien, Bouton, Fenêtre (Modal), Zone de dépôt (Drop zone), Carte (Map), QR code, etc. ;
   - absents : aucun composant audio ni vidéo, donc pas de lecteur intégré dans l'espace client ;
   - la zone de dépôt ne fait que sélectionner le fichier : « Implement upload and storage in your extension logic ». Pour envoyer la photo après l'achat depuis le compte, il faut donc notre propre stockage (un serveur).
   Taille maximale : 64 Ko par extension, 128 Ko pour une page entière. CONFIRMÉ.
8. CONFIRMÉ. Écriture de champs personnalisés (metafields) depuis une extension, sans serveur :
   - via `metafieldsSet` de la Customer Account API, sur les objets Customer, Order, Company et CompanyLocation, depuis l'API 2024-07 ;
   - le champ doit être défini avec `access.customer_account = "read_write"` ;
   - l'app doit avoir accès aux données clients protégées de niveau 1 ;
   - pour une app privée, les niveaux 1 et 2 sont « Always available », sans validation par Shopify.
   NON VÉRIFIÉ : les erreurs APP_NOT_AUTHORIZED signalées sur le forum lors d'écritures sur les commandes. À prototyper tôt.
9. CONFIRMÉ. Bouton dans le menu d'actions d'une commande :
   - il ne peut contenir qu'un bouton ;
   - il s'affiche sur la liste des commandes et sur la page de statut ;
   - il ouvre une fenêtre ou une page entière de l'extension.
   PROBABLE, à tester : ouvrir une page externe. Le composant Lien accepte des URL standard et `target="_blank"`, mais la doc du bouton d'action ne mentionne pas les liens externes.
10. CONFIRMÉ, avec deux formulations officielles. Page de statut ouverte depuis l'email, sans connexion :
   - le tutoriel dit : « valid for five uses or two weeks » ;
   - la page de présentation dit : 3 semaines dans le même navigateur, ou 2 semaines sur 5 navigateurs au maximum.
   Autres points confirmés :
   - une app qui renvoie les clients vers cette page doit avoir l'accès aux données protégées de niveau 2 ;
   - un clic sur un bouton d'action depuis cette page demande de se connecter ;
   - seuls deux emplacements s'y affichent : le bouton d'action de commande et le bloc du résumé de commande.
   Conclusion confirmée : la page cadeau durable ne peut pas être cette page Shopify.
11. CONFIRMÉ. Apps privées :
   - depuis le 1er janvier 2026, on ne peut plus en créer dans l'admin, il faut passer par le Dev Dashboard ;
   - une app composée uniquement d'extensions est hébergée par Shopify, sans serveur, et s'installe « only… with custom distribution » ;
   - elle peut contenir des extensions d'espace client, d'admin, de checkout et de Flow.
12. CORRIGÉ / NOUVEAU (important). Flow : « Stores on the Plus plan can use tasks created by custom partner apps ». Les déclencheurs et actions Flow définis dans NOTRE app privée ne fonctionneront donc pas sur Basic. Les extensions d'espace client et d'admin restent possibles.
13. CONFIRMÉ. Dans le thème, l'objet Liquid `customer` est disponible partout quand le client est connecté, avec `customer.orders` (20 commandes maximum par page).
    NON RE-VÉRIFIÉ : le correctif de juin 2025 pour les nouveaux comptes.
14. CONFIRMÉ. Les pages « merci » et « statut de commande » des boutiques hors Plus devaient être mises à jour avant le 26/08/2026. Les boutiques non mises à jour l'ont été automatiquement (Help Center).

=== B. CHAMPS DU QUESTIONNAIRE SUR LE PRODUIT (line item properties) ET ENVOI DE LA PHOTO ===
15. CONFIRMÉ. La doc officielle du modèle produit cite `properties[...]` et « let a customer upload a file ». Le code officiel du modèle panier teste `'/uploads/'`.
16. CONFIRMÉ. Champs cachés et panier :
   - un nom commençant par `_` est « visually hidden at checkout, but are visible on the Order details page » ; c'est au thème de le masquer côté boutique ;
   - un attribut de panier commençant par `__` n'est lisible ni en Liquid ni par l'Ajax API ;
   - un POST avec `properties` sur /cart/change remplace tout l'objet.
17. CONFIRMÉ : aucune limite documentée sur le nombre ou la longueur des champs, donc INCONNU. Le risque reste le mode B (paroles longues).
18. CONFIRMÉ. Message d'un employé Shopify du 05/08/2026 : « There isn't currently a configurable lifetime or automatic deletion policy » pour ces fichiers. Shopify conseille un stockage géré par une app, avec suppression automatique.
19. NON VÉRIFIÉ : la taille maximale d'un fichier envoyé de cette façon (le chiffre de 20 Mo vient de sources tierces).
20. CONFIRMÉ : `properties` est disponible dans les variables des emails de notification. Le modèle de mail doit quand même être modifié pour les afficher et filtrer les clés commençant par `_`.

=== C. CASE À COCHER DANS LE CHECKOUT SUR BASIC ===
21. CONFIRMÉ. Pas de case à cocher dans le checkout sur Basic :
   - les extensions des étapes informations, livraison et paiement sont Plus uniquement ;
   - Checkout Blocks réserve « custom fields » à Plus ;
   - le tableau des tarifs indique « Checkout customization: Limited » pour Basic, Grow et Advanced.
   Les apps de case à cocher la placent dans le panier ou le tiroir panier, par exemple « Terms and Conditions checkbox » à 4,99 $/mois (4,9★ sur 21 avis). La case de renonciation doit donc vivre dans le questionnaire ou le panier du thème.
22. CONFIRMÉ, avec une piste nouvelle. Les apps publiques utilisant Functions sont disponibles sur Basic. Une Function de validation du panier peut lire les attributs du panier et les champs des produits.
    NON VÉRIFIÉ : trouver une app publique qui bloque le paiement si l'attribut « renonciation » manque. CartGate (5,0★ sur 8 avis, 9 $) et Cart Lock (4,8★ sur 86 avis, 6,99 à 19,99 $) ne mentionnent pas cette possibilité.

=== D. FLOW ET EMAILS ===
23. CONFIRMÉ : « Shopify Flow is a free app available on the Basic, Grow, Advanced, and Plus plans ».
24. CONFIRMÉ : Send HTTP request est « only available to the Shopify Plus, Advanced, or Grow plans ». Absent de Basic.
25. CONFIRMÉ. Send internal email : destiné au personnel ; « You can't use variables to customize the email address ».
26. CONFIRMÉ. L'email marketing de Flow n'est envoyé qu'aux abonnés marketing. Un employé Shopify l'a confirmé le 17/10/2025 (« fraud vector ») et oriente vers FlowMail ou DotDigital.
    Flow ne peut donc pas envoyer lui-même « tes paroles sont prêtes » ni l'email au destinataire du cadeau.
27. CONFIRMÉ. Limites de Flow :
   - déclencheur « Scheduled time » : au minimum toutes les 10 minutes ;
   - « Get order data » : 100 résultats maximum ;
   - « Wait » : 90 jours maximum, en durée relative uniquement ;
   - « Run code » : pas de fetch, pas d'aléatoire ni d'horloge, 5 secondes maximum ;
   - lancement manuel : seulement avec les déclencheurs Order created, Order paid ou Order deleted, 50 commandes maximum en masse, via « Run Flow automation ».
28. CONFIRMÉ. Send Admin API request :
   - accepte uniquement des mutations ;
   - exclut « some subscription, marketing activity, and discount mutations », les mutations asynchrones (type Job) et celles qui n'implémentent pas Node ;
   - aucune restriction de plan n'est mentionnée.
   NON VÉRIFIÉ : `metaobjectCreate` / `metaobjectUpdate` / `discountCodeBasicCreate` dans cette action.
29. CORRIGÉ en « À TESTER ». Champs personnalisés de commande dans les emails de notification :
   - la page officielle des variables indique que `metafields.NAMESPACE.KEY` fonctionne pour les commandes ;
   - un employé Shopify a écrit le 25/11/2024 que seuls les champs produit et variante sont supportés ;
   - aucun changelog de correction trouvé.
   L'affirmation « accessible nativement » (recherche validation/cadeau) n'est pas fiable.
30. CONFIRMÉ. Apps d'email :
   - WorkflowMail : gratuit pour 500 actions au total, puis 9,99 $ (500 par mois), 29,99 $ (2 500 par mois), 49,99 $ (illimité) ; 5,0★ sur 48 avis ;
   - Workflow Companion (Mivicle Oy) : 9 $/mois sur Basic ; 4,9★ sur 22 avis ; déclencheurs sur changement de champ, de champ personnalisé, de tag ou de commentaire ; emails via SMTP ; requêtes HTTP ;
   - Mechanic : 16 $/mois sur Basic (29 $ sur Grow) ; 5,0★ sur 148 avis ; l'email peut partir vers n'importe quelle adresse (flux transactionnel Postmark, marketing interdit) ; domaine d'envoi personnalisé après vérification DNS ; planification à heure précise avec `run_at`.
31. CONFIRMÉ. Shopify Messaging :
   - 10 000 emails gratuits par mois, puis 1 $ les 1 000 jusqu'à 300 000 ;
   - « Abandoned checkout automations are always free » ;
   - un checkout est abandonné 10 minutes après la saisie de l'email ;
   - relance disponible pour la boutique en ligne et le Buy Button uniquement.
   PLAUSIBLE : l'envoi à « tous les clients ». La doc dit seulement qu'on choisit la catégorie de visiteurs.

=== E. FICHIERS ET APPS DE LIVRAISON PAR COMMANDE ===
32. CONFIRMÉ. Limites de la section Fichiers :
   - vidéo : 1 Go maximum, 10 minutes, MOV/MP4/WEBM ;
   - fichier générique (donc un MP3) : 20 Mo maximum, tout type sauf HTML ;
   - image : 20 Mo ;
   - stockage sur Basic : 100 Go au total, dont 50 Go pour la vidéo.
33. CORRIGÉ (important) :
   - Basic = 250 envois de vidéos et modèles 3D par boutique (« Limit per store »). Grow = 1 000.
   - Le calcul « environ 1 000 vidéos de 50 Mo » (recherche back-office) est donc faux. Un MP4 par commande dans Fichiers, ou dans un champ de commande de type fichier, bloque vers 250 commandes, sauf à supprimer les anciens.
   - L'achat de stockage supplémentaire est réservé à Plus et Enterprise.
   - La page officielle prévient : les fichiers sont « intended for public access… Never upload any documents that contain confidential, personal, or sensitive information about… your customers ». Shopify Fichiers est donc déconseillé pour les chansons personnalisées.
34. CONFIRMÉ, avec un nouveau nom. L'app gratuite s'appelle maintenant « Shopify Digital Products » (4,8★ sur 1 320 avis). Fichiers jusqu'à 5 Go, rattachés aux variantes de produit et jamais à une commande. Non adaptée.
35. CONFIRMÉ, et précise un point inconnu. Filemonk :
   - Free : 50 commandes par mois, « Upload upto 250MB » ;
   - Lite à 10 $ : commandes illimitées, 10 Go, « Sell personalized/custom content », téléchargement depuis la page « merci », envoi depuis notre email ;
   - Plus à 25 $ : stockage illimité ;
   - 4,9★ sur 497 avis, Built for Shopify, en anglais uniquement, « Based in France » (adresse légale : Artos Software, Dover, Delaware) ;
   - « Works with Customer accounts ».
   L'aide confirme :
   - les produits personnalisés demandent un plan payant ;
   - le fichier est envoyé après la commande ;
   - le client est prévenu par email quand le fichier est prêt.
   Le plan qui inclut les fichiers personnalisés est donc Lite, à 10 $.
   NON VÉRIFIÉ : la taille maximale d'un fichier (« File exceeds plan limit »).
36. CONFIRMÉ. Sky Pilot :
   - Free : 100 Mo de stockage, 1 Go de bande passante par mois ;
   - Starter à 9 $ : 10 Go de stockage, 15 Go de bande passante, 2 $/Go au-delà ;
   - Lite à 24,99 $ : 20 Go de stockage, 50 Go de bande passante, 1,50 $/Go au-delà, envois de fichiers programmés, emails à notre marque ;
   - Growth à 54,99 $ : stockage illimité, 200 Go de bande passante, 1 $/Go au-delà, streaming vidéo ;
   - 4,8★ sur 420 avis, disponible en français, « Works with Customer accounts » ;
   - un bouton « Add Custom File(s) » existe sur la commande, mais le guide dit de prévenir le client soi-même (manuel).
   NON VÉRIFIÉ : le plan requis pour les fichiers par commande.
   Calcul personnel : avec des fichiers de 60 Mo, la bande passante du plan Starter (15 Go) est vite dépassée.
37. CORRIGÉ. AnyAsset :
   - Basic à 10 $ (1 Go) ne comprend PAS « Custom Digital Assets » ;
   - Business à 20 $ (5 Go) les inclut ;
   - Extended à 30 $ ajoute les liens qui expirent et une page de téléchargement personnalisée ;
   - Pro à 50 $ (500 Go) ajoute la suppression automatique des fichiers personnalisés ;
   - 1,5 Go maximum par fichier ; 5,0★ sur seulement 4 avis.
38. CONFIRMÉ. Proofer (validation des paroles) :
   - Free : 10 commandes par mois ;
   - 9,99 $ : 50 commandes ;
   - 29,99 $ : 100 commandes ;
   - 49,99 $ : 300 commandes ;
   - révisions illimitées, donc pas de plafond automatique à 2 tours ;
   - 5,0★ sur 36 avis ; éditeur ShopFox (Düsseldorf).

=== F. MARCHÉS EUR/CHF ET PAYPAL POUR UNE BOUTIQUE US ===
39. CONFIRMÉ. Prix par marché :
   - prix fixes et ajustements en pourcentage par marché possibles sur tous les plans ;
   - l'affichage en monnaie locale et les taux de change manuels demandent Shopify Payments ;
   - la vente en monnaie locale ne fonctionne qu'avec Shopify Payments ou Adyen (Shop Pay, Apple Pay, Google Pay et PayPal compris).
   L'EUR et le CHF figurent dans la liste des monnaies de Shopify Payments.
40. CONFIRMÉ. Nombre de marchés : « There's no limit to the number of country or region markets » (Help Center). Un employé Shopify a toutefois écrit en mai 2025 que le nombre de marchés internationaux dépend du plan (des tiers citent 3 sur Basic). Non bloquant pour FR/BE/CH.
41. CONFIRMÉ. Versements :
   - les versements en plusieurs devises sont réservés à Advanced et Plus ;
   - sur Basic, les versements se font uniquement dans la devise nationale (USD) ;
   - pour une boutique US, les devises de versement possibles sont AUD, CAD, EUR et GBP. Le CHF n'est pas disponible.
42. CONFIRMÉ. Frais de conversion pour une boutique US : 1,5 % avec Shopify Payments, 3 % avec PayPal Wallet (quand la devise payée diffère de la devise de versement).
43. CONFIRMÉ. Les prix fixes par marché remplacent le prix et le prix barré de l'admin. Les prix soldés fixes d'un marché se créent uniquement par import CSV (« can't be created within the Shopify admin »). Le prix barré est natif.
44. CONFIRMÉ. PayPal :
   - « PayPal Express Checkout isn't available to merchants in France or the United States » ;
   - on propose donc PayPal Wallet via Shopify Payments, qui exige la version la plus récente du checkout ;
   - en cas de litige, seul un remboursement total est possible ;
   - les versements PayPal sont regroupés avec ceux de Shopify Payments.
   NON RE-VÉRIFIÉ : Venmo.
45. CONFIRMÉ (ce n'est pas un avis juridique). Shopify Payments US demande :
   - un compte courant dans une banque américaine, en USD ;
   - le SSN ou l'ITIN des associés à 25 % ou plus ;
   - un représentant non résident peut fournir un passeport à la place.
   NON VÉRIFIÉ en source officielle : un surcoût pour les cartes internationales (environ +1 % selon des sites tiers). Ça compte, car presque toutes les cartes FR/BE/CH seront étrangères pour une boutique US.

=== G. PLAN ET TARIFS ===
46. CONFIRMÉ. Comptes collaborateurs :
   - Basic = 0 compte en plus du propriétaire ; Grow = 5 ; Advanced = 15 ;
   - les comptes « collaborator » (partenaires Shopify, freelances) sont illimités et ne sont pas décomptés.
47. PARTIELLEMENT CONFIRMÉ. Prix :
   - la page officielle, affichée en EUR depuis notre position, indique Basic à 36 €/mois ou 27 €/mois en annuel, et Grow à 79 €/mois en annuel ;
   - le prix de 39 $ / 29 $ n'est confirmé que par des sites tiers.
   Codes promo et relance des paniers abandonnés : inclus dans tous les plans. CONFIRMÉ.

=== H. PAGE CADEAU (métaobjet) ET APP PROXY ===
48. CONFIRMÉ. Métaobjets :
   - `onlineStore` donne un modèle de page et une URL `/pages/{urlHandle}/{handle}` ;
   - `publishable` met une entrée en DRAFT, invisible sur la boutique ;
   - `renderable` ajoute l'entrée au sitemap ;
   - `onlineStore` « is not supported in TOML », il faut passer par la mutation GraphQL.
   La doc du thème dit qu'on « should » activer renderable, ce qui n'est pas une obligation.
   NON VÉRIFIÉ : si le bouton « Web pages » de l'admin active aussi le référencement et le sitemap. Un fil du forum dit que seo.hidden n'est pas pris en charge. À tester.
49. CONFIRMÉ. App proxy :
   - l'adresse /apps/... est transmise à NOTRE serveur ;
   - avec `Content-Type: application/liquid`, la réponse s'affiche dans le thème ;
   - Set-Cookie et Cookie sont supprimés ;
   - un serveur externe est donc nécessaire.

=== RESTE INCONNU ===
- Taille maximale d'un fichier chez Filemonk.
- Plan Sky Pilot requis pour les fichiers par commande.
- Limites du nombre et de la longueur des champs du questionnaire.
- Taille maximale d'une photo envoyée depuis la fiche produit.
- Champs de commande dans les emails (sources contradictoires).
- Mutations de métaobjets et de remises depuis Flow.
- Liens externes depuis le bouton d'action de commande.
- Surcoût des cartes internationales pour une boutique US.
- Devise de la boutique (EUR) pour une boutique US.
- Une app publique capable de bloquer le paiement sur Basic.
- Date de fin définitive des anciens comptes clients.