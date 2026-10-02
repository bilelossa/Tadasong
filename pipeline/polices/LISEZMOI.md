# Police libre des clips et des pochettes (routine cloud)

Sur le Mac, `build_clip.py`, `build_clip_v2.py` et `make_cover.py` utilisent **Arial Rounded Bold**
(`/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf`). Cette police appartient à macOS : elle n’existe pas
dans le cloud (Ubuntu) et ne peut pas aller dans le dépôt. Il faut donc une police **libre** et **arrondie** ici
(boutique/ROUTINE-CLOUD.md §5 et §7.1).

## Ordre de choix (le même dans les 3 scripts et dans `dossier_shopify.py verifier`)

1. variable `TADASONG_POLICE` (chemin d’un fichier .ttf) ;
2. sinon la police du Mac, si elle existe (rendu inchangé sur le Mac) ;
3. sinon, dans ce dossier, le premier fichier présent parmi :
   `Nunito-Black.ttf`, `Nunito-ExtraBold.ttf`, `VarelaRound-Regular.ttf`.

Sans aucune des trois, le script s’arrête avec un message clair (rien n’est rendu avec une police au hasard).

## À faire une fois (fait le 02/10/2026 : voir « Provenance » en bas)

Le fichier de police **n’est pas encore dans ce dossier** : le télécharger est une action à valider par la personne.
Choix conseillé : **Nunito Black** (graisse proche d’Arial Rounded Bold), en **TTF statique**, licence
**SIL Open Font License 1.1** (OFL), libre d’usage commercial, à garder avec son fichier `OFL.txt`.

- Source officielle : le dépôt du projet Nunito, `https://github.com/googlefonts/nunito`
  (fichiers `.ttf` statiques des « releases »), ou Google Fonts (`https://fonts.google.com/specimen/Nunito`,
  bouton « Get font » : le zip contient `static/Nunito-Black.ttf` et `OFL.txt`).
- Plus simple encore, police d’une seule graisse : **Varela Round**
  (`https://github.com/google/fonts/tree/main/ofl/varelaround` : `VarelaRound-Regular.ttf` et `OFL.txt`),
  un peu plus fine que l’Arial Rounded Bold.

Une fois le fichier copié ici avec son `OFL.txt`, noter ci-dessous la provenance exacte (adresse, version, date,
empreinte `shasum -a 256`), puis :

```bash
python3 pipeline/dossier_shopify.py verifier --sans-reseau     # « police des paroles : Nunito-Black.ttf »
```

## Validation obligatoire avant la 1re vraie commande

Le rendu change un peu (largeur des lettres, retours à la ligne des paroles). **À valider sur un clip test** :
`TADASONG_POLICE=pipeline/polices/Nunito-Black.ttf` puis `build_clip_v2.py --preview 12 40 75` sur le dossier
de démonstration, et comparer avec le rendu du Mac.

## Provenance (à remplir)

| Fichier | Source | Version | Date | SHA-256 |
|---|---|---|---|---|
| `Nunito-Black.ttf` | instance statique **wght = 900** (« Black ») tirée de la police variable officielle `https://github.com/google/fonts/blob/main/ofl/nunito/Nunito[wght].ttf` (SHA-256 `bb55a5ca5c2042335b3991af27c4d0705d0ef41cac6164ac737fd8f2a1e85207`) avec `fontTools.varLib.instancer` (noms mis à jour : « Nunito Black ») ; aucun « Reserved Font Name » dans la licence | dépôt google/fonts, branche main | 02/10/2026 | `3a31fc17d524eca6e25346b5a1f86b6dddcc53963e7d06f1f5b7cc8264da61ac` |
| `OFL.txt` | `https://github.com/google/fonts/blob/main/ofl/nunito/OFL.txt` (SIL Open Font License 1.1, Copyright 2014 The Nunito Project Authors) | idem | 02/10/2026 | `580df76c95a1ec5ab878ceb25bb3d85c6a076804e9c970c8c6972aea775fdf65` |

Pourquoi une instance : le zip « Get font » de Google Fonts n'est pas téléchargeable sans navigateur et le dépôt `googlefonts/nunito` ne publie que la police variable. L'instance statique Black est une modification permise par l'OFL (la licence est jointe).
