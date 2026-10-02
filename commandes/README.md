# Dossier `commandes/`

Ici, **un dossier par chanson commandée**. C’est l’atelier : tout ce qu’il faut pour écrire, faire relire, produire et livrer une chanson.

Pour s’en servir, demande simplement à Claude Code : « **traite les commandes** » (2 fois par jour, à heures fixes), « écris les paroles des nouvelles commandes » ou « prépare la livraison de la #1001 ». Il suit la marche à suivre de `.claude/skills/commandes/SKILL.md`.

## Données privées (important)

Ce dossier contient des prénoms et des âges d’enfants, des emails de clients, parfois des photos.
- Ne jamais le publier, le partager ni le mettre sur le site ou dans une pub.
- Les **photos** (pack Premium) sont supprimées **30 jours après la livraison** (date notée dans `brief.json` → `photo_a_supprimer_le`).
- `_exemple/` est fictif (fait à partir de la démo d’Adam) : il sert de modèle pour `brief.json`.

## Nom des dossiers

| Dossier | Contenu |
|---|---|
| `1001/` | la commande Shopify #1001 (sans le #) |
| `1001-2/` | 2e chanson de la même commande (rare) |
| `_exemple/` | modèle fictif |
| `_demo-adam/` | import du clip de démo d’Adam dans Shopify Fichiers (`boutique/MISE-EN-PLACE.md` §2.2), aucune donnée de client |

**Ne renomme jamais un dossier de commande** : son nom fait partie de la clé anti-doublon des emails (un dossier renommé pourrait renvoyer un email déjà parti).

## Ce qu’on trouve dans un dossier de commande

| Fichier | À quoi il sert | Qui le crée |
|---|---|---|
| `brief.json` | Toutes les réponses du questionnaire + pack, options, cadeau, étape, étiquettes, fin de la fenêtre de 12 h | Claude (et les scripts pour quelques champs) |
| `paroles.txt` | Les paroles **au format Suno** (balises `[Verse 1]`, prénom avec tiret `A-dam`) : à coller dans Suno | Claude |
| `style.txt` | La ligne « Style » à coller dans Suno | Claude |
| `controle_paroles.json` | Résultat du contrôle des paroles (doit être au code 0 avant l’email) | `pipeline/controle_paroles.py` |
| `questions.txt` | Les questions et informations du contrôle, mises en tête de l’email des paroles | Claude |
| `proprietes.json` | Seulement si le client a changé une réponse du questionnaire par email : les propriétés de la commande avec ce changement (le contrôle les lit en priorité) | Claude |
| `emails/` | Journal des emails Resend (`journal.json`), copie de chaque email envoyé, aperçus des essais à blanc | `pipeline/email_resend.py` |
| `paroles.pdf` / `paroles_p1.png` | Les paroles mises en page (A4, couleurs Tadasong), livrées sur la page cadeau ; aperçu image pour vérifier | Claude (`pipeline/paroles_pdf.py`) |
| `song.mp3` | La chanson choisie dans Suno | Toi (téléchargée depuis suno.com) |
| `cover.png` / `cover_titled.png` | Pochette sans texte / avec titre | Claude (Higgsfield + `make_cover.py`) |
| `clip/` | Packs Clip et Premium : images, calques, plans vidéo, `transcript.json`, clip final | Claude |
| `livraison/` | Les fichiers finaux bien nommés, envoyés sur la page cadeau | Claude |
| `page_cadeau.json` et `page_cadeau_*.json` | État de la page cadeau privée et réponses de Shopify (`boutique/PAGE-CADEAU.md` §7) | `pipeline/page_cadeau.py` + Claude |

## Les étapes (étiquettes de la commande dans Shopify)

`a-ecrire` → `paroles-envoyees` (fenêtre de 12 h pour répondre) → `en-production` → `livre`

- Une commande payée sans étiquette est une nouvelle commande.
- Express : `a-ecrire` → `en-production` dans le même passage (pas de fenêtre).
- `valide` n’existe plus : la validation est tacite (sans réponse après 12 h) ; elle est notée dans `brief.json` (`validation`, `valide_le`).
- Repères à côté : `express`, `cadeau`, `page-cadeau`, `cadeau-a-programmer`, `cadeau-programme`, `cadeau-envoye`, `cadeau-annule`, `avis-demande`. Les étiquettes cadeau résument **toutes** les chansons de la commande : `cadeau-envoye` seulement quand plus aucun cadeau n’attend (règle du SKILL §1).
- L’étape est aussi notée dans `brief.json` (`"etape"`, et `"etiquettes"` pour la liste complète) ; l’état du cadeau de chaque chanson dans `"cadeau_etat"`.
- Commande à plusieurs chansons : l’étiquette d’étape de la commande est celle de la chanson la moins avancée (SKILL §2).

## Refaire le PDF des paroles

```bash
cd ~/Documents/Tadasong
python3 pipeline/paroles_pdf.py commandes/1001 --apercu
```

- Un autre prénom écrit avec tiret pour Suno (`Li-na`) ? Ajoute-le dans `brief.json` : `"remplacements_pdf": {"Li-na": "Lina"}`.
- Option « paroles illustrées » : ajoute `"illustration": "clip/images/02.png"` (ou la pochette) dans `brief.json`.
- Petite phrase sous le titre : `"dedicace": "De la part de Papa et Maman"`.
- Tous les refrains en entier (au lieu du rappel « … ») : ajoute `--complet`.

## L’exemple `_exemple/`

- `brief.json` montre tous les champs du SKILL §3, vides ou à leur valeur de départ, y compris ceux du process du 01/10/2026 (`commande_cree_le`, `etiquettes`, `fin_fenetre`, `validation`, `valide_le`, `demandes_client`, `questions_client`, `cadeau_etat`, `retouches`) et ceux que les scripts écrivent (`paroles_limite`, `paroles_envoyees_le`).
- `emails/` contient l’essai réel du 01/10/2026 (email des paroles envoyé à la personne, objet `[TEST]`) : c’est l’anti-doublon de cet essai, ne le supprimez pas.
- `paroles.txt` est la **version courte** de la démo (41 s, 9 vers) : elle **ne passe pas** `controle_paroles.py` (anniversaire non évoqué, trop courte pour 2 min), et c’est voulu : le cas de test n° 01 de `pipeline/tests_controle/` vérifie justement que le contrôle le voit. La version complète d’Adam, qui passe (code 0), est dans `pipeline/tests_controle/cas/02_adam_complet/paroles.txt`.
- Pour un essai à blanc de l’email des paroles : `python3 pipeline/email_resend.py send commandes/_exemple paroles --a votre.adresse@gmail.com --dry-run` (`boutique/RESEND.md` §6).
