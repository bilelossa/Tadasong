# Vérification Shopify : ce qui change pour Tadasong

*État au 1er octobre 2026, sur le plan Basic. Sources : documentation officielle Shopify et pages de l'App Store.*

## 1) Réponse directe

**(a) Un espace client : oui, il est inclus et gratuit.**
- Le client se connecte avec un code à 6 chiffres reçu par email, sans mot de passe.
- Il y voit la liste de ses commandes et le détail de chacune.
- **Limite :** ces pages sont hébergées par Shopify. On peut régler le logo, les couleurs et les polices, mais pas notre thème : pas de rideau, pas nos styles.
- Pour afficher nos statuts de production, le lien vers la page cadeau et le bouton « Offrir par email », il faut une petite application privée. C'est autorisé sur Basic, Shopify l'héberge et l'assistant IA peut la construire.
- On ne peut pas intégrer de lecteur audio ou vidéo dans l'espace client. On y met donc un bouton « Écouter » qui ouvre la page cadeau.
- Le bouton de téléchargement peut venir de l'application Filemonk (voir plus bas).

**(b) Un endroit pour gérer tout le process : oui, dans l'administration Shopify, sur la fiche de chaque commande.**
- Une étiquette par étape (« à écrire », « validé »…) et une liste filtrée enregistrée pour chaque étape.
- Un champ « Statut production » avec une liste de choix.
- Shopify Flow (gratuit) : des boutons qu'on lance à la main sur une commande, par exemple « → Paroles envoyées » ou « → Livré ».

Ce que Shopify ne sait pas faire seul :
- envoyer au client l'email « valide tes paroles » ;
- livrer un fichier différent pour chaque commande ;
- envoyer l'email cadeau à une date et une heure précises.

Pour ces trois points, il faut des applications.

## 2) Ce qui change, étape par étape

| Étape | Inclus dans Shopify | Application (prix par mois) | Petit code à nous |
|---|---|---|---|
| Questionnaire | Les réponses sont enregistrées sur la commande | — | Questionnaire dans le thème. La case de renonciation au droit de rétractation se met dans le questionnaire ou le panier : pas de case possible dans la page de paiement sur Basic |
| Photo | Envoi possible, mais les photos ne sont jamais supprimées automatiquement | — | Mieux vaut un stockage à nous (photos d'enfants) |
| Paiement | Page de paiement Shopify, cartes, Apple Pay, Google Pay, PayPal (via Shopify Payments). Les options payantes deviennent des variantes du produit | — | Retirer les boutons « Acheter maintenant » qui sautent le panier (et donc la case) |
| Validation des paroles | Rien de prévu | Proofer : gratuit jusqu'à 10 commandes par mois, 9,99 $ jusqu'à 50, 29,99 $ jusqu'à 100. Révisions illimitées : la limite de 2 tours se gère à la main | — |
| Production | Étiquettes, listes filtrées, statut, boutons Flow | — | — |
| Livraison du fichier | L'espace Fichiers de Shopify est déconseillé : 250 vidéos maximum, liens publics, MP3 limités à 20 Mo | Filemonk Lite, 10 $ : un fichier par commande, email « c'est prêt », téléchargement dans l'espace client | Page cadeau privée dans le thème : lien secret, animation, partage WhatsApp, « -10 % » |
| Espace client | Commandes, connexion par code | Filemonk (téléchargement) | Application privée : statut, lien vers la page cadeau, « Offrir / modifier l'envoi » |
| Cadeau programmé | Rien | Mechanic, 16 $ : email vers n'importe quelle adresse, à l'heure prévue | Petit script Mechanic : n'envoie que si le fichier est prêt et que le cadeau n'est pas déjà parti |
| Promos et publicités | Prix barrés, codes promo, relance gratuite des paiements abandonnés, 10 000 emails marketing gratuits par mois | Applications Facebook & Instagram et TikTok, gratuites (pixel et envoi serveur des conversions, dit « CAPI ») | Mesure des étapes du questionnaire |

Les avis clients n'ont pas été étudiés dans cette vérification.

## 3) Le montage recommandé

- **Thème sur mesure :** la maquette avec le rideau, le questionnaire, le panier avec la case de renonciation, la page cadeau.
- **Applications :** Filemonk Lite (10 $), Proofer (0 à 9,99 $), Mechanic (16 $). Gratuites : Facebook & Instagram, TikTok, Shopify Flow, Shopify Email.
- **Application privée pour l'espace client :** 0 €.
- **Coût mensuel :**
  - Abonnement Basic : 36 € par mois, ou 27 € par mois en paiement annuel. C'est le prix affiché en euros par la page officielle ; 39 $ et 29 $ ne sont confirmés que par des sites tiers.
  - Applications : environ 26 à 36 $.
  - **Total : environ 50 à 70 € par mois.**
  - En plus : les frais de paiement (non chiffrés ici) et 1,5 % de frais de conversion vers le dollar, ou 3 % avec PayPal.
- **Variante moins chère mais plus technique :** remplacer Proofer et Mechanic par un petit service à nous (Cloudflare pour le serveur, Resend pour les emails), gratuit au départ.

**Au quotidien :**
1. Ouvrir la liste « À écrire » et lire les réponses du questionnaire sur la commande.
2. Écrire les paroles et les envoyer depuis Proofer. Le client valide ou demande une modification.
3. Ouvrir la liste « Validé » et produire la chanson.
4. Dans Filemonk, ouvrir la commande et déposer le MP3 ou le MP4 : l'email part tout seul. Remplir ensuite la fiche de la page cadeau.
5. Sur la commande, cliquer sur le bouton Flow « Livré » (Plus d'actions > Run Flow automation). Mechanic envoie ensuite l'email cadeau à la date prévue.

## 4) Limites et verdict

- **Design :** la page de paiement et l'espace client gardent le design Shopify (logo, couleurs, polices).
- **Équipe :** Basic ne donne qu'un seul accès à l'administration. Les prestataires invités comme collaborateurs ne comptent pas. Pour 5 accès, il faut le plan Grow, à 79 € par mois en paiement annuel.
- **Versements :** sur Basic, l'argent est versé uniquement en dollars.
- **À tester dès la première semaine (non confirmé) :**
  - l'enregistrement des infos cadeau depuis l'espace client (des développeurs signalent des erreurs) ;
  - la taille maximale d'un fichier chez Filemonk ;
  - la lecture du fichier Filemonk dans la page cadeau ;
  - des paroles longues (mode où le client écrit ses paroles) dans les réponses du questionnaire ;
  - une page cadeau en brouillon qui reste bien invisible.

**Verdict : Shopify avec thème sur mesure, pour être en ligne le 27/10.**

Paiement, comptes clients, emails de commande, promos, relances de panier et pixels sont déjà prêts. Avec un site entièrement sur mesure, il faudrait tout construire et tout sécuriser en 26 jours.

- **Au lancement :** thème, questionnaire, Proofer, Filemonk, page cadeau et Mechanic.
- **Juste après :** l'application privée de l'espace client (statuts, « Offrir par email »). Dès le premier jour, l'espace client de base et le téléchargement via Filemonk fonctionnent déjà.