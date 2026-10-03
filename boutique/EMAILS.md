# Les emails Tadasong : qui les envoie, où sont les textes

> Ton : chaleureux, simple, un peu magique, jamais « marketing ». On vouvoie l’acheteur. L’email cadeau tutoie le destinataire, comme sur le site.
> Process du 01/10/2026 (TADASONG.md §13) : plus de Proofer, Filemonk ni Mechanic. Les emails sont des **notifications Shopify** (confirmation de commande) et des emails **Resend** lancés par Claude pendant la routine (`pipeline/email_resend.py`, guide `RESEND.md`).
> Délais : paroles par email sous 24 h maximum, **12 h pour répondre** (validation tacite), livraison en **48 h** (express : 24 h, sans fenêtre). Deux allers-retours inclus ; un changement fait repartir le délai de la nouvelle version.

| # | Email | Envoyé par | Quand | Texte |
|---|---|---|---|---|
| E1 | Confirmation de commande + bloc « Et maintenant ? » | Shopify (notification) | au paiement | `NOTIFICATIONS.md` §1 |
| E2 | « Les paroles de la chanson de … sont prêtes » (paroles dans l’email, questions, heure limite) | Resend (`send … paroles`) | 1er passage après la commande | `pipeline/emails/paroles.html` / `.txt` |
| E2b | « Paroles modifiées » (version 2, 3) | Resend (`send … paroles-modifiees`) | après une demande de changement | `pipeline/emails/paroles-modifiees.html` / `.txt` |
| — | Au-delà des 2 allers-retours | vous, à la main | 3e demande | §3 ci-dessous |
| E3 | « Ta-da ! La chanson de … est prête » (lien de la page) | Resend (`send … tada`) ; la notification « Confirmation d’expédition » seulement si le test de `NOTIFICATIONS.md` §2 la valide | livraison | `pipeline/emails/tada.html` / `.txt` |
| E4 | Email cadeau au destinataire | Resend (`send` ou `schedule … cadeau`) | à la date choisie (programmé jusqu’à 30 jours à l’avance) | `pipeline/emails/cadeau.html` / `.txt` |
| E5 | « Ça y est : le cadeau de … vient de partir » (facultatif) | Resend (`schedule … cadeau-parti`) | même heure qu’E4 | `pipeline/emails/cadeau-parti.html` / `.txt` |
| Avis | Demande d’avis J+3 | Shopify Messaging via Flow | 3 jours après l’exécution | §5 ci-dessous |
| Interne | Alerte « commande express » | Flow (email interne) | au paiement | `FLOW.md` §2 |

La numérotation E2 à E5 est celle de `RESEND.md` §0 (elle diffère de celle de `recherche/process-apres-achat.md` §2.4 : le rappel « plus que 6 h » n’est pas fait).

---

## 1. E1 : confirmation de commande

Le bloc « Et maintenant ? » à coller dans la notification Shopify est dans **`NOTIFICATIONS.md` §1** (seule version à jour). L’ancien bloc de ce fichier (« validez vos paroles… 48 h après validation ») ne correspond plus au process : remplacez-le s’il a déjà été collé.

---

## 2. Les emails Resend (E2 à E5)

**Où sont les textes.** Chaque email a une version HTML (couleurs « Lever de rideau ») et une version texte brut, dans `pipeline/emails/` : `paroles`, `paroles-modifiees`, `tada`, `cadeau`, `cadeau-parti` (+ `_base.html` / `_base.txt` pour l’en-tête et le pied, `modeles.json` pour les objets et le texte d’aperçu). **Pour changer un mot, demandez-le à Claude** : il modifie les deux versions, puis relance les tests (`python3 -m unittest discover -s pipeline/emails/tests`).

**Ce que contient chaque email (résumé)**
- **E2 paroles** : « Bonjour Claire, voici les paroles de « … ». Répondez à cet email avant {jour} à {heure} (heure de Paris) si vous souhaitez un changement. Sans réponse de votre part, nous lançons la création. » Puis, en tête, les vérifications : « Le prénom sera chanté « Ni-no ». C’est bien ça ? » et les questions du contrôle des paroles (`questions.txt`). Puis les paroles complètes (prénoms écrits normalement, refrains répétés en rappel). Fin : « Votre chanson arrivera au plus tard le {date} à {heure}. Si vous demandez un changement, ce délai repart de la nouvelle version. » **Express** : « la création de la chanson est déjà lancée » et « répondez au plus vite » à la place de l’heure limite.
- **E2b paroles modifiées** : « Merci pour votre retour ! Voici la version 2… », la liste des changements, la nouvelle heure limite, les paroles, et « Le délai de livraison repart de cette nouvelle version : … au plus tard le … ».
- **E3 Ta-da** : le bouton vers la page privée, la liste des fichiers à télécharger, « Téléchargez vos fichiers dès maintenant ». S’il y a un cadeau : « Zélie la recevra le {date} … C’est la même page que la sienne : ne partagez pas ce lien avant. Pour changer la date ou annuler l’envoi, répondez à cet email avant le jour J », ou « vient de la recevoir » si l’envoi était immédiat. Fin : prénom mal prononcé = correction gratuite.
- **E4 cadeau** (au destinataire, tutoiement) : objet « Mamie Lou t’a offert une chanson · Tadasong » (sans signature : « Une chanson a été écrite pour toi · Tadasong » ; plus jamais « une surprise » seule, qui ressemble aux arnaques : décision du 02/10/2026), aperçu « Zoé, ta chanson personnalisée t’attend sur sa page privée tadasong.com. Un clic pour l’écouter. », 1re phrase « Une chanson a été créée rien que pour toi. Elle t’attend derrière le rideau… » (sans signature : « Elle a été créée rien que pour toi et t’attend… », pour ne pas répéter le titre), le mot de la personne qui offre, le bouton « Ouvrir mon cadeau », « Rien à installer, aucun compte à créer », et en bas « Mamie Lou nous a donné cette adresse email pour ce cadeau. Aucun autre email ne suivra. » + lien Confidentialité. **Aucune image chargée, aucun lien de suivi, aucune publicité** (« Crée la tienne –10 % » n’apparaît que sur la page).
- **E5 cadeau parti** (à l’acheteur) : « L’email cadeau pour Zélie vient de partir vers … », conseil des indésirables, lien direct de la page.

Les réponses à tous ces emails vont à `bonjour@tadasong.com` (`reply_to`). L’expéditeur est `Tadasong <bonjour@tadasong.com>`, le même que pour les notifications Shopify (réglage `expediteur` de `pipeline/emails/config.json`, domaine `tadasong.com` vérifié chez Resend le 01/10/2026, `RESEND.md` §3).

---

## 3. Au-delà des 2 allers-retours (réponse manuelle)

À envoyer par vous, en réponse au client, s’il demande une 3e modification des paroles (SKILL `commandes` §7.3). Claude ne l’envoie pas.

> Bonjour [prénom],
>
> Merci pour votre retour ! Nous avons déjà fait les deux allers-retours inclus, et nous tenons à ce que la chanson vous ressemble.
>
> Nous pouvons faire une nouvelle version des paroles pour [prix décidé, ex. 9,90 €]. Dites-nous simplement « oui » et ce que vous souhaitez changer : vous recevrez un lien de paiement, puis la nouvelle version.
>
> Si c’est un tout petit détail (une faute, un prénom), on le corrige bien sûr sans frais.
>
> L’équipe Tadasong

Pour faire payer une retouche : Commandes → **Créer une commande** (brouillon) → **Ajouter un article personnalisé** « Retouche des paroles », au prix décidé (suggestion : 9,90 €, comme la retouche après livraison) → **Envoyer la facture**.

---

## 4. Ce qui n’existe plus

- Les textes Proofer (« cliquez sur Approve », relance « vos paroles vous attendent »), l’email « Paroles validées » et l’email Filemonk : remplacés par E2, E2b et E3 (validation tacite, aucun email au moment de la création).
- L’email cadeau de la tâche Mechanic : remplacé par E4 (Resend). La tâche reste en archive comme plan B (`MECHANIC-cadeau.md`) ; avec ce plan B, c’est son propre texte qui part, et `email_resend.py` refuse E4 et E5 (un seul canal).

---

## 5. Demande d’avis J+3 (Shopify Messaging, déclenchée par Flow)

**Où :** dans Flow, workflow « 2 · Avis J+3 (auto) », action « Send marketing email » (`FLOW.md` §3).
- Envoyé **uniquement** aux clients abonnés à la newsletter.
- Shopify ajoute lui-même le lien de désinscription.

**Objet :** `Alors, c’était Ta-da ?`
**Aperçu (texte gris sous l’objet) :** `Deux lignes de vous, et toute l’équipe sourit.`

> Bonjour [prénom],
>
> Il y a quelques jours, votre chanson Tadasong est entrée en scène. Alors, comment s’est passé le grand moment ?
>
> **Répondez simplement à cet email**, deux lignes suffisent : sa réaction, ce qui vous a plu, ce qu’on pourrait faire encore mieux. Nous lisons tout.
>
> Vous avez filmé la réaction ? Envoyez-la-nous ! Nous ne publions jamais rien sans votre accord écrit.
>
> Merci d’avoir choisi Tadasong,
> L’équipe Tadasong
>
> *P.-S. Un autre anniversaire arrive ? Le questionnaire ne prend que quelques minutes : [lien vers la page Créer].*
