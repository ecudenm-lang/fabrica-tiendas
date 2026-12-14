#!/usr/bin/env bash
# Re-sube el dashboard a Vercel (produccion). Uso: bash deploy.sh
set -e
cd "$(dirname "$0")"
TK="${VERCEL_TOKEN:?falta la variable VERCEL_TOKEN}"  # SECRETO: antes leía secrets/vercel-token.txt
cp build/dashboard-marca3.html vercel-deploy/index.html
cd vercel-deploy
npx --yes vercel@latest deploy --prod --yes --archive=tgz --token "$TK" --scope trueprofit
