#!/usr/bin/env bash
# Sube la web del contador a Vercel (producción). Uso: bash deploy.sh
set -e
cd "$(dirname "$0")/conta-meta"
TK="${VERCEL_TOKEN:?falta la variable VERCEL_TOKEN}"  # SECRETO: antes leía secrets/vercel-token.txt
npx --yes vercel@latest deploy --prod --yes --token "$TK" --scope trueprofit
