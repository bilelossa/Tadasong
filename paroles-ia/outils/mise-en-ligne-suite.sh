#!/bin/bash
# Reprise de la mise en ligne de l'espace paroles : ne range que les secrets qui manquent encore.
# À lancer par la personne : bash ~/Documents/Tadasong/paroles-ia/outils/mise-en-ligne-suite.sh
# Les secrets sont collés par la personne (saisie invisible) et envoyés directement à Cloudflare : jamais affichés ni écrits sur le disque.
set -euo pipefail
cd "$(dirname "$0")/.."

echo ""
echo "=== Vérification de ce qui est déjà en place…"
DEJA="$(npx wrangler secret list 2>/dev/null || echo "[]")"
a () { printf '%s' "$DEJA" | grep -q "\"$1\""; }

if a SHOPIFY_CLIENT_ID; then echo "  ID client Shopify : déjà rangé ✓"; else
  printf '%s' "9ac63bd531448b86311a04f652977bea" | npx wrangler secret put SHOPIFY_CLIENT_ID >/dev/null && echo "  ID client Shopify : rangé ✓"; fi

if a SHOPIFY_CLIENT_SECRET; then echo "  Secret client Shopify : déjà rangé ✓"; else
  S=""
  while [ -z "$S" ]; do
    read -rs -p "  Colle le SECRET CLIENT Shopify (shpss_…) puis Entrée (rien ne s'affiche, c'est normal) : " S; echo
    S="$(printf '%s' "$S" | tr -d '[:space:]')"
  done
  printf '%s' "$S" | npx wrangler secret put SHOPIFY_CLIENT_SECRET >/dev/null && echo "  Secret client Shopify : rangé ✓"
  unset S
fi

if a ANTHROPIC_API_KEY; then echo "  Clé Anthropic : déjà rangée ✓"; else
  K=""
  while [ -z "$K" ]; do
    read -rs -p "  Colle la CLÉ ANTHROPIC (sk-ant-…) puis Entrée (rien ne s'affiche, c'est normal) : " K; echo
    K="$(printf '%s' "$K" | tr -d '[:space:]')"
  done
  printf '%s' "$K" | npx wrangler secret put ANTHROPIC_API_KEY >/dev/null && echo "  Clé Anthropic : rangée ✓"
  unset K
fi

if a PAROLES_HMAC_SECRET; then echo "  Secret des liens : déjà rangé ✓"; else
  python3 outils/espace_paroles.py secret --vers-wrangler | npx wrangler secret put PAROLES_HMAC_SECRET >/dev/null && echo "  Secret des liens : rangé ✓"; fi

echo ""
echo "=== Adresse du programme :"
npx wrangler deploy 2>&1 | grep -Eo 'https://[A-Za-z0-9.-]+\.workers\.dev' | head -1 || true
echo ""
echo "C'est en ligne. Dis à Claude « c'est fait »."
