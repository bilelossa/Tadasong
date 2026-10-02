#!/bin/bash
# Étape 5d du guide routine cloud : envoyer au Worker Atelier la clé du pont déjà créée (~/.tadasong/routine.env).
# À lancer PAR LA PERSONNE dans le Terminal : bash ~/Documents/Tadasong/paroles-ia/outils/pont-atelier.sh
# La clé passe du fichier du Mac à Cloudflare sans jamais s'afficher.
set -euo pipefail
cd "$(dirname "$0")/.."
echo ""
echo "=== Envoi de la clé du pont à l'Atelier (Cloudflare)…"
python3 outils/atelier_cles.py routine --vers-wrangler | npx wrangler secret put ROUTINE_CLE -c wrangler.atelier.toml >/dev/null && echo "  Clé du pont : rangée chez Cloudflare ✓"
echo ""
echo "=== Vérification du fichier sur le Mac"
python3 outils/atelier_cles.py verifier
echo ""
echo "C'est fait. Dis à Claude « c'est fait »."
