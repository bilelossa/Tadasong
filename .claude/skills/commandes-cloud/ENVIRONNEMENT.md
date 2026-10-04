# Environnement cloud « Tadasong » : à copier-coller

> Pour : la mise en place (`boutique/GUIDE-ROUTINE-CLOUD.md`, étape 5). Copie fidèle de `boutique/ROUTINE-CLOUD.md` §8.1 : les 4 blocs ci-dessous doivent rester **identiques** à ceux du §8.1 (contrôle automatique : `boutique/TESTS-ROUTINE-CLOUD.md` §1.3).
> Où : claude.ai/code → sélecteur d'environnement (icône nuage) → **Add environment**. Les **API credentials** n'apparaissent qu'en **modifiant** un environnement déjà créé, et seulement sur les abonnements **Pro ou Max** [V cloud-environments].
> **Aucun secret dans ce fichier.** Les clés passent de votre écran à leur place, jamais par le chat.

---

## 1. Nom

`Tadasong`

## 2. Network access : **Custom**

Cochez **« Also include default list of common package managers »** (garde la liste « Trusted » : PyPI, Ubuntu, `storage.googleapis.com`, `fonts.googleapis.com`, `fonts.gstatic.com`, GitHub…). Puis, dans **Allowed domains**, un domaine par ligne :

```text
cdn.shopify.com
tadasong.com
huggingface.co
*.huggingface.co
*.hf.co
cdn.playwright.dev
playwright.download.prss.microsoft.com
playwright.azureedge.net
higgsfield.ai
*.higgsfield.ai
```

- `api.resend.com` et `tadasong-atelier.serveur-traduction.workers.dev` n'ont **pas** besoin d'y être : les hôtes d'une API credential passent toujours [V].
- Les connecteurs Shopify et Higgsfield passent par les serveurs d'Anthropic : rien à ajouter pour eux [V].
- Le domaine où Higgsfield range ses **images et vidéos** n'est pas connu à coup sûr [T] : au 1er essai, un refus s'affiche `403 host_not_allowed` avec son nom. Ajoutez-le ici, enregistrez, puis relancez.
- Changer cette liste refait le script d'installation au passage suivant (≈ 4 min de plus, une fois).

## 3. Environment variables (format `.env`)

```text
TADASONG_CLOUD=1
TADASONG_PONT=https://tadasong-atelier.serveur-traduction.workers.dev
ROUTINE_CLE=proxy
RESEND_API_KEY=proxy
TADASONG_PY=/opt/tadasong/venv/bin/python
HF_HOME=/opt/tadasong/modeles/hf
U2NET_HOME=/opt/tadasong/modeles/u2net
PLAYWRIGHT_BROWSERS_PATH=/opt/tadasong/navigateurs
TADASONG_PROCESSUS=4
BASH_DEFAULT_TIMEOUT_MS=600000
BASH_MAX_TIMEOUT_MS=1800000
```

Puis **une ligne de plus**, la seule secrète, que vous ajoutez vous-même à la fin : `PAROLES_HMAC_SECRET=…` (le même secret que celui du Mac, qui signe les liens « Mes paroles »). Sur le Mac, dans le Terminal, cette commande la copie **sans l'afficher** :

```bash
grep -E '^(export )?PAROLES_HMAC_SECRET=' ~/.tadasong/paroles.env | sed 's/^export //' | tr -d '\n' | pbcopy
```

Collez (⌘V) sur une nouvelle ligne du champ, enregistrez, puis videz le presse-papiers : `pbcopy < /dev/null`.

- `ROUTINE_CLE=proxy` et `RESEND_API_KEY=proxy` ne sont pas des clés : ils disent aux scripts « la clé est ajoutée par le proxy d'Anthropic ».
- Une variable d'environnement est lisible par qui utilise l'environnement : vous seule (environnement personnel) [V]. Le skill interdit à Claude d'afficher l'environnement, et les scripts masquent le secret.
- **Ne recréez jamais** ce secret (`creer-secret`) : tous les liens déjà envoyés aux clients cesseraient de marcher.

## 4. Setup script

```bash
#!/bin/bash
# Environnement « Tadasong » : outils de production. Aucun secret ici. Toujours finir par exit 0 (sinon la session ne démarre pas).
export DEBIAN_FRONTEND=noninteractive
B=/opt/tadasong
mkdir -p $B/modeles/hf $B/modeles/u2net $B/navigateurs
P=(faster-whisper==1.2.1 numpy==2.0.2 pillow==11.3.0 "rembg[cpu]==2.0.61" onnxruntime==1.19.2 opencv-python-headless==5.0.0.93 playwright==1.60.0)
# 1) Paquets système : ffmpeg (clips), poppler (aperçu du PDF), polices de secours, fuseaux horaires, venv de Python. En parallèle de 2).
( apt-get update -q && apt-get install -y -q --no-install-recommends ffmpeg poppler-utils fonts-dejavu-core tzdata python3-venv ) > $B/apt.log 2>&1 &
# 2) Python de production dans un environnement à part (Ubuntu 24.04 refuse pip hors venv). Versions de pipeline/requirements.txt.
( python3 -m venv $B/venv && $B/venv/bin/pip install -q --upgrade pip && $B/venv/bin/pip install -q "${P[@]}" ) > $B/pip.log 2>&1 &
wait
# 2 bis) Venv raté faute du paquet python3-venv (installé en 1) : on le refait maintenant. Sinon, rien à faire.
$B/venv/bin/python -c "import faster_whisper" 2>/dev/null || ( rm -rf $B/venv && python3 -m venv $B/venv && $B/venv/bin/pip install -q --upgrade pip && $B/venv/bin/pip install -q "${P[@]}" ) >> $B/pip.log 2>&1
# 3) Navigateur du PDF (utilise apt, donc après 1), modèle de transcription et modèle de détourage, en parallèle.
( PLAYWRIGHT_BROWSERS_PATH=$B/navigateurs $B/venv/bin/python -m playwright install --with-deps chromium ) > $B/playwright.log 2>&1 &
( HF_HOME=$B/modeles/hf $B/venv/bin/python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')" ) > $B/whisper.log 2>&1 &
( U2NET_HOME=$B/modeles/u2net $B/venv/bin/python -c "from rembg import new_session; new_session('isnet-anime')" ) > $B/rembg.log 2>&1 &
wait
exit 0
```

- Il tourne en administrateur (root) sur Ubuntu 24.04, **avant** que Claude démarre, et sans les API credentials (aucune n'est utile ici) [V].
- S'il dure moins de **5 minutes environ**, le résultat est mis en cache ≈ 7 jours : les passages suivants démarrent tout de suite [V]. Au-delà, il serait refait à **chaque** passage : à mesurer au 1er essai [T].
- Le modèle de détourage vient des « releases » GitHub d'un autre dépôt : le proxy GitHub du cloud peut le refuser (403) [T]. Dans ce cas les clips se font **sans effet de profondeur** (plan B du skill, C4.5), ou le modèle est mis dans une release du dépôt Tadasong (`boutique/ROUTINE-CLOUD.md` §5).
- L'étape « 2 bis » refait le Python de production si le 1er essai a échoué faute du paquet `python3-venv` (installé en 1). Quand tout marche du premier coup, elle ne fait rien.
- La **police libre** des clips et des pochettes n'est pas installée ici : elle vient du dépôt (`pipeline/polices/`, guide étape 1, point 1a bis). Aucune variable `TADASONG_POLICE` à ajouter : le skill donne lui-même le chemin à `make_cover.py` (skill C3.5).
- Toute modification de `pipeline/requirements.txt` doit être reportée ici **et** au §8.1.

## 5. API credentials (Edit → API credentials → Add credential, type **Bearer**)

| Nom | Allowed websites | En-tête (Custom headers) | Valeur |
|---|---|---|---|
| `Resend envoi` | `api.resend.com` | `Authorization`, préfixe `Bearer` | une **nouvelle** clé Resend « Sending access » nommée `tadasong-cloud-envoi`, domaine `tadasong.com` (resend.com → API Keys → Create API Key) |
| `Pont Atelier` | `tadasong-atelier.serveur-traduction.workers.dev` | `Authorization`, préfixe `Bearer` | `ROUTINE_CLE` (format `rtn1_…`), affichée une fois par `paroles-ia/outils/atelier_cles.py` (`paroles-ia/ATELIER.md`) |

- Collez chaque clé directement depuis son écran d'origine dans le champ **Value**, puis **Connect**. Elle ne se réaffiche jamais [V].
- La clé Resend du cloud est **différente** de celle du Mac (`tadasong-mac-envoi`) : on peut couper l'une sans l'autre. Ne supprimez jamais une clé Resend tant que des cadeaux programmés avec elle attendent (RESEND.md §5).
- Abonnement **Team ou Enterprise** : pas d'API credentials [V]. Ne continuez pas : à revoir ensemble (`boutique/ROUTINE-CLOUD.md` §6.1).
