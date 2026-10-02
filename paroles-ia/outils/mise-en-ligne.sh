#!/bin/bash
# Mise en ligne de l'espace paroles (Worker Cloudflare) en une seule commande.
# À lancer par la personne dans le Terminal : bash ~/Documents/Tadasong/paroles-ia/outils/mise-en-ligne.sh
# Les secrets sont collés par la personne (saisie invisible) et envoyés directement à Cloudflare : jamais affichés ni écrits sur le disque.
set -euo pipefail
cd "$(dirname "$0")/.."

echo ""
echo "=== 1/4 Connexion à Cloudflare : le navigateur va s'ouvrir, connecte-toi puis clique « Allow »."
npx wrangler login

echo ""
echo "=== 2/4 Mise en ligne du programme (si on te demande un sous-domaine workers.dev, tape : tadasong)"
npx wrangler deploy

echo ""
echo "=== 3/4 Les clés (quand tu colles, RIEN ne s'affiche : c'est normal)"
printf '%s' "9ac63bd531448b86311a04f652977bea" | npx wrangler secret put SHOPIFY_CLIENT_ID >/dev/null && echo "  ID client Shopify : rangé ✓"

S=""
while [ -z "$S" ]; do
  read -rs -p "  Colle le SECRET CLIENT Shopify (shpss_…) puis Entrée : " S; echo
  S="$(printf '%s' "$S" | tr -d '[:space:]')"
done
printf '%s' "$S" | npx wrangler secret put SHOPIFY_CLIENT_SECRET >/dev/null && echo "  Secret client Shopify : rangé ✓"
unset S

K=""
while [ -z "$K" ]; do
  read -rs -p "  Colle la CLÉ ANTHROPIC (sk-ant-…) puis Entrée : " K; echo
  K="$(printf '%s' "$K" | tr -d '[:space:]')"
done
printf '%s' "$K" | npx wrangler secret put ANTHROPIC_API_KEY >/dev/null && echo "  Clé Anthropic : rangée ✓"
unset K

python3 outils/espace_paroles.py secret --vers-wrangler | npx wrangler secret put PAROLES_HMAC_SECRET >/dev/null && echo "  Secret des liens : rangé ✓"

echo ""
echo "=== 4/4 C'est en ligne. Dis à Claude « c'est fait » : il vérifie tout et branche la page."
