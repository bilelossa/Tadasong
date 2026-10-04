# Tadasong — règles pour Claude Code

**Lis d'abord `TADASONG.md`** : c'est le dossier complet du projet (décisions, offre, prix, parcours client, stack technique, chaîne de production, calendrier, prochaines étapes).

Règles essentielles :
- Répondre en **français**, concis, étapes simples (niveau débutant côté technique).
- **Budget serré** : toujours l'option la moins chère ; **demander avant toute dépense** (crédits Higgsfield, abonnements, domaines, pubs). Annoncer le coût (`get_cost: true`) avant une génération. **Exception décidée par la personne le 02/10/2026 pour la routine cloud « traite les commandes »** (`boutique/ROUTINE-CLOUD.md`) : elle dépense seule les crédits d'un **Clip illustré** (≈ 3-4 crédits, images en qualité basse) et la **pochette** (≈ 0,25 crédit) des packs Chanson et Premium et envoie seule les emails clients une fois les contrôles passés (en cas de doute : ne rien envoyer, demander via l'Atelier) ; le **Premium 3D** reste toujours soumis à l'accord de la personne.
- LLC aux USA : **ne jamais proposer** de dépôt de marque, avocat, conseil juridique ou fiscal. Ne pas inclure impôts/cotisations dans les calculs ; inclure les frais Stripe (~5,4 % + 0,30 $ sur carte UE).
- **Décision du 01/10/2026 : Shopify (plan Basic) avec un thème 100 % sur mesure** codé depuis la maquette `mockups/rideau/` (dossier `theme/`, zip `tadasong-theme-rideau.zip`). Rendu identique à la maquette exigé. **Aucune appli payante** (plus de Proofer, Filemonk ni Mechanic) : emails via Resend gratuit (`pipeline/email_resend.py`, expéditeur `bonjour@tadasong.com`), validation des paroles par l'espace paroles avec IA (`paroles-ia/`, page `/pages/mes-paroles`) ou réponse « OK » par email (12 h, création tacite en secours), page privée par commande pour la livraison et le cadeau (`pipeline/page_cadeau.py`, conservée 6 mois), routine « traite les commandes » à 9 h et 19 h. Voir TADASONG.md §12–13. Pas d'app mobile avant le Black Friday.
- Dates clés : V1 en ligne **≤ 27/10/2026**, vente au prix normal **dès le 28/10**, Black Friday **27/11**.
- Suno n'est pas automatisable : Claude prépare paroles/style, la personne clique « Create » dans Suno. Prénoms écrits avec tiret (`Té-o`) en français ; en anglais et espagnol voir le skill (`commandes` §4 bis) ; pas de parenthèses dans les paroles.
- Scripts de production testés dans `pipeline/` ; démos dans `assets/demos/` ; recherches dans `recherche/`.
- `assets/tests-lylia/` = contenu familial privé (enfant mineure) : jamais sur le site ni en pub.
