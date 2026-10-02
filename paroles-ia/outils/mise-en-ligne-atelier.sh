#!/bin/bash
# Étape 4 du guide routine cloud : les clés du Worker « tadasong-atelier » et le lien secret de l'Atelier.
# À lancer PAR LA PERSONNE dans le Terminal : bash ~/Documents/Tadasong/paroles-ia/outils/mise-en-ligne-atelier.sh
# Les secrets sont collés en saisie invisible et envoyés directement à Cloudflare : jamais affichés ni écrits sur le disque.
# Le Worker est déjà déployé (Claude, 02/10/2026) : ce script ne fait que les clés.
set -euo pipefail
cd "$(dirname "$0")/.."
CONF="-c wrangler.atelier.toml"

lire_secret () {  # $1 = question ; renvoie la valeur sans espaces
  local v=""
  while [ -z "$v" ]; do
    read -rs -p "  $1 (rien ne s'affiche, c'est normal) puis Entrée : " v; echo >&2
    v="$(printf '%s' "$v" | tr -d '[:space:]')"
  done
  printf '%s' "$v"
}

echo ""
echo "=== 1/2 L'appli Shopify « Tadasong – Atelier » (Dev Dashboard → l'appli → Settings)"
I="$(lire_secret "Colle le CLIENT ID de l'appli ATELIER")"
printf '%s' "$I" | npx wrangler secret put SHOPIFY_CLIENT_ID $CONF >/dev/null && echo "  ID client : rangé ✓"; unset I
S="$(lire_secret "Colle le SECRET CLIENT de l'appli ATELIER (shpss_…)")"
printf '%s' "$S" | npx wrangler secret put SHOPIFY_CLIENT_SECRET $CONF >/dev/null && echo "  Secret client : rangé ✓"; unset S

echo ""
echo "=== 2/2 Ta clé personnelle de l'Atelier"
echo "  Le lien secret va s'afficher UNE SEULE FOIS : range-le tout de suite dans l'appli Mots de passe"
echo "  (site : tadasong-atelier.serveur-traduction.workers.dev · identifiant : atelier ·"
echo "   mot de passe : la partie après #k= · Notes : le lien complet)."
python3 outils/atelier_cles.py atelier --vers-wrangler | npx wrangler secret put ATELIER_CLE $CONF >/dev/null && echo "  Clé de l'Atelier : rangée chez Cloudflare ✓"

echo ""
echo "C'est fait. Quand le lien est rangé dans Mots de passe : efface l'écran (Cmd + K), puis dis à Claude « c'est fait »."
