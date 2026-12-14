#!/usr/bin/env bash
# Sube la web de Atribución real (Marca2) a Vercel (producción). Uso: bash deploy.sh
# Mete la llave pública (anon) de la base de Marca2 en el HTML; lo que protege los datos es la clave de la RPC.
set -e
cd "$(dirname "$0")"
mkdir -p _deploy/atribucion-marca2
ANON="${SUPABASE_ANON_KEY:?falta SUPABASE_ANON_KEY (llave anon/publishable del proyecto)}"
[ -n "$ANON" ] || { echo "no encontré la llave anon"; exit 1; }
sed "s|__ANON__|$ANON|" web/index.html > _deploy/atribucion-marca2/index.html
cp /d/CarpetaAnterior/contabilidad-ads/conta-meta/vercel.json _deploy/atribucion-marca2/vercel.json
cd _deploy/atribucion-marca2
TK="${VERCEL_TOKEN:?falta la variable VERCEL_TOKEN}"  # SECRETO: antes leía secrets/vercel-token.txt
npx --yes vercel@latest deploy --prod --yes --token "$TK" --scope trueprofit --name atribucion-marca2
