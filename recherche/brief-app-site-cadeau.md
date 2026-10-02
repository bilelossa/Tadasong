## 1) Application ou site ?

**Ma recommandation : un site web maintenant. Pas d'application avant le Black Friday.** Cinq raisons :

1. **Aucun concurrent n'a d'application.** J'ai cherché Votre Mélodie, MeCantara, Melodfy, Tailor Tune, Ma Chanson Magique, Songfinch et Unique Song sur l'App Store et Google Play : aucun n'y est. Les seules applis de chanson cadeau qui ont du succès sont des outils d'IA vendus par abonnement, comme OurSongs (519 notes sur iOS aux US, plus de 500 000 installations sur Android). C'est un autre métier.
2. **Les stores prennent une commission.** Sur ton site, tu ne paies aucune commission de store.
   - **Apple** : pour vendre un MP3 ou un MP4 dans une appli, il faudra très probablement passer par le paiement d'Apple. Cameo le fait. Fiverr est un contre-exemple, donc la question n'est pas tranchée.
   - **Europe, à partir du 1er octobre 2026** : Apple prend 26 % (15 % pour une petite entreprise) avec son paiement, ou 15 % (10 %) si l'appli renvoie vers ton site pour payer.
   - **Suisse** : le paiement Apple est obligatoire, 30 % (15 %), et tout lien vers ton site est interdit.
   - **Google** : 10 %, plus 5 % si tu utilises son paiement.
3. **La pub rapporte plus vers un site.** Ordre de grandeur (mon calcul, pas une mesure) : environ 245 $ pour gagner un acheteur avec une pub d'installation iOS, contre environ 70 $ avec une pub qui mène au site. Quelqu'un qui achète un cadeau une seule fois n'installera pas une appli pour ça.
4. **Le temps manque : il reste 58 jours.** Une appli ajoute beaucoup de démarches :
   - un numéro D-U-N-S pour la LLC (environ 1 à 2 semaines) et 99 $ par an ;
   - une validation Apple à chaque mise à jour, même pour changer les prix du Black Friday ;
   - chez Google, avec un compte personnel, 12 testeurs pendant 14 jours avant la sortie ;
   - 6 à 10 semaines de développement en plus (estimation).
5. **Le destinataire ne doit rien installer.** Le cadeau arrive sous forme de lien. Même l'appli GiftSong partage ses chansons par lien.

**Plus tard :** l'espace client peut devenir une appli web que le client ajoute à l'écran d'accueil de son téléphone. Elle peut envoyer des notifications comme « paroles à valider » ou « ta chanson est prête ». Sur iPhone, c'est possible depuis iOS 16.4, mais seulement après cet ajout manuel à l'écran d'accueil.

Une vraie appli n'a de sens qu'en 2027, et seulement si les clients reviennent souvent (bibliothèque des chansons de l'enfant, lecteur du soir, abonnement). Ce serait une appli de lecture gratuite, avec l'achat sur le site. Attention : Apple refuse les applis qui ne font que reprendre un site (règle 4.2).

## 2) Envoyer le cadeau au destinataire

**C'est un vrai avantage.** Aucun concurrent français que j'ai vérifié ne demande l'email du destinataire ni ne permet de programmer l'envoi. Tous envoient la chanson à l'acheteur, qui transfère ensuite un lien.

**Le parcours proposé :**
1. **À la dernière étape de la commande**, une option « Envoyer directement au destinataire » avec :
   - son prénom ;
   - son email (celui d'un parent si c'est un enfant) ;
   - la date et l'heure d'envoi (par défaut « dès que c'est prêt ») ;
   - un message personnel ;
   - le nom de l'expéditeur, ou « anonyme » ;
   - une case « Je confirme que cette personne sera ravie de recevoir ce cadeau ».
2. **Le même bouton « Offrir par email »** dans l'espace client et dans l'email de livraison, pour ceux qui se décident après.
3. **L'envoi part seulement une fois les paroles validées et le fichier prêt.** Jusque-là, l'acheteur peut changer la date ou l'email, ou annuler. Resend (le service d'emails) programme un envoi jusqu'à 30 jours à l'avance, même en offre gratuite. Pour une date plus lointaine, le site garde l'envoi en mémoire et l'expédie le jour venu.
4. **L'email cadeau** arrive de la part de « {Prénom} via [Marque] ». Il contient le message, un bouton « Ouvrir mon cadeau » et la mention RGPD. Pas de pub, pas de pixel de suivi.
5. **La page de découverte du cadeau :**
   - une animation d'enveloppe ou de boîte qui s'ouvre ;
   - la chanson ou le clip, avec les paroles ;
   - le téléchargement MP3/MP4, le partage WhatsApp et un bouton « Remercier {prénom} ».
6. **Plus bas sur la page :** « Crée la tienne –10 % » et une case newsletter non cochée.
7. **Pour l'acheteur :**
   - une alerte « Marie a ouvert son cadeau », détectée quand elle visite la page ;
   - une invitation à partager la vidéo de sa réaction (comme MeCantara et Songfinch) ;
   - un parrainage qui profite aux deux (chez Melodfy, 15 % chacun).

**Les règles RGPD à respecter :**
- **Aucune pub dans l'email.** Sans promotion, il peut partir sans consentement. Mettre en avant l'image de la marque compte déjà comme de la promotion (article L34-5). La pub va donc sur la page du cadeau, pas dans l'email. C'est une interprétation : aucune décision de la CNIL ne porte sur ce cas précis.
- **Ce que l'email doit dire :** qui tu es, que « {prénom} nous a donné votre adresse pour ce cadeau », et un lien vers la politique de confidentialité (RGPD, article 14).
- **Pas de newsletter sans accord :** jamais d'inscription sans case cochée par le destinataire. Ouvrir le cadeau ne doit pas en dépendre. Même logique en Belgique et en Suisse.
- **Effacer l'email du destinataire** après la livraison, avec une marge de 30 à 90 jours (ma suggestion, pas un chiffre de la CNIL).
- **Pas de pixel de suivi d'ouverture** (recommandation de la CNIL de 2026).
- **Enfants :** l'email d'un parent, son autorisation pour la photo, un lien secret non référencé par Google, et un bouton pour tout supprimer.
- **LLC américaine :** le RGPD s'applique. Il faut probablement un représentant dans l'UE (à confirmer avec un juriste).

## 3) Un site sur mesure, pas Shopify

**Les outils :**
- **Next.js** (le site), hébergé sur **Vercel Pro** ;
- **Stripe Checkout** pour le paiement, en direct ;
- **Supabase** : base de données, comptes clients, fichiers ;
- **Resend** pour les emails ;
- **Cloudflare R2** pour les MP4 : pas de frais de téléchargement, et suppression automatique des photos ;
- **Motion, GSAP et Lottie** pour les animations : gratuits, usage commercial autorisé.

**Pourquoi pas Framer seul :** c'est superbe pour des pages vitrines. Mais il n'a ni panier, ni paiement, ni compte client, ni envoi de fichiers, et le code ne peut pas être récupéré. Il faudrait 3 ou 4 plugins, ce qui est fragile. On pourra ajouter une page d'accueil Framer plus tard.

| Coûts par mois (panier moyen 55 €) | 0 commande | 100 | 500 |
|---|---|---|---|
| Hébergement, base, emails, stockage | ~0 $ | ~65 $ (~56 €) | ~66-72 $ |
| Frais Stripe (5,4 % + 0,30 $ par carte européenne) | 0 | ~323 € | ~1 615 € |
| **Total** (avec Stripe Tax en option) | **~0** | **~380-410 €** | **~1 680-1 820 €** |

- **Frais par commande :** 2,14 € (pack à 34,90 €), 3,22 € (54,90 €), 5,61 € (99 €).
- **Taux de change** retenu : 1 $ = 0,86 €, non vérifié.
- **Vercel Pro dès la mise en vente :** l'offre gratuite de Vercel interdit d'encaisser des paiements, donc 20 $ par mois dès l'ouverture.

**Ce que tu y gagnes :**
- un design 100 % libre, avec des animations du niveau de Framer ;
- un seul outil pour tout le parcours : formulaire, validation des paroles, livraison, cadeau.

**Ce que tu perds par rapport à Shopify :** l'admin toute prête et les applis prêtes à brancher (avis clients, relance des paniers abandonnés), qu'il faudra construire.

**Limites du compte Stripe américain :**
- pas de Klarna ;
- pas de PayPal via Stripe (une intégration PayPal séparée est possible, frais inconnus) ;
- pas de TWINT pour la Suisse ;
- Bancontact, Apple Pay et Google Pay fonctionnent.

**TVA et revendeurs :** tu déclares la TVA toi-même (Stripe Tax et un comptable). Paddle est risqué à cause de l'avatar créé à partir d'une photo, et Lemon Squeezy refuse les services.

**Planning réaliste** (les durées de développement sont des estimations) :
- **Jusqu'au 27 octobre :** version 1, avec le site, le formulaire, Stripe, la validation des paroles par lien et la livraison par email.
- **En vente au plein tarif au plus tard le 28 octobre :** le prix barré du Black Friday doit être le prix le plus bas des 30 jours précédents. Si la promo démarre plus tôt, il faut ouvrir plus tôt.
- **Du 28 octobre au 14 novembre :** espace client, envoi programmé du cadeau, page de découverte, finitions des animations.
- **Du 15 au 19 novembre :** tests et correctifs.
- **20 novembre :** lancement de la campagne.
- **27 novembre :** Black Friday.
- **Pack premium avatar 3D :** en précommande ou traité à la main au début.

**À faire confirmer par un professionnel :**
- la TVA ;
- le représentant dans l'UE ;
- les frais Stripe pour être payé en euros ;
- la position d'Apple si une appli se fait un jour.

Sources principales :
- Règles de l'App Store : developer.apple.com/app-store/review/guidelines
- Commissions Apple en Europe : apple.com/newsroom/2026/08/apple-announces-changes-for-apps-in-the-european-union
- Parrainage (CNIL) : cnil.fr/fr/cnil-direct/question/quelles-sont-les-regles-suivre-en-matiere-de-parrainage
- Article L34-5 : legifrance.gouv.fr/codes/article_lc/LEGIARTI000042155961
- Pixels de suivi (CNIL) : cnil.fr/fr/recommandation-pixel-suivi-courriels
- Envoi programmé Resend : resend.com/docs/dashboard/emails/schedule-email
- Klarna et compte Stripe américain : docs.stripe.com/payments/klarna
- Tarifs Framer : framer.com/pricing