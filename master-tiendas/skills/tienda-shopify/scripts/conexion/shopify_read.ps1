# Lector local de Shopify (Marca3) via client credentials grant (metodo Dev Dashboard 2026).
# Pide un token de 24h con Client ID + secret y consulta la Admin API.
# Uso:   powershell -File shopify_read.ps1 [que]
#   que = shop | orders | checkouts | summary   (default: summary)
# Guarda los JSON crudos en shopify_data\ para que Claude los lea.

param([string]$What = "summary")
$ErrorActionPreference = "Stop"
$dir = "C:\Users\<usuario>\shopify_data"
$c = Get-Content (Join-Path $dir "creds.json") -Raw -Encoding UTF8 | ConvertFrom-Json
$shop = $ejemplo.com; $ver = $c.api_version

# --- token (client credentials) ---
$body = @{ grant_type='client_credentials'; client_id=$c.client_id; client_secret=$c.client_secret }
$tok = Invoke-RestMethod -Uri "https://$shop/admin/oauth/access_token" -Method Post -Body $body -ContentType 'application/x-www-form-urlencoded' -TimeoutSec 40
$h = @{ 'X-Shopify-Access-Token' = $tok.access_token }
function Api($path) { Invoke-RestMethod -Uri "https://$shop/admin/api/$ver/$path" -Headers $h -Method Get -TimeoutSec 60 }

function Save($name, $obj) { $obj | ConvertTo-Json -Depth 10 | Out-File (Join-Path $dir $name) -Encoding utf8 }

switch ($What) {
  "shop" {
    $s = Api "shop.json"
    Save "shop.json" $s
    "Tienda: " + $ejemplo.com.name + " | " + $ejemplo.com.currency + " | plan " + $ejemplo.com.plan_name
  }
  "orders" {
    $o = Api "orders.json?status=any&limit=100&fields=id,name,created_at,total_price,financial_status,fulfillment_status,source_name,landing_site,referring_site,customer"
    Save "orders.json" $o
    "Pedidos descargados: " + $o.orders.Count
  }
  "checkouts" {
    $ch = Api "checkouts.json?limit=100"
    Save "checkouts.json" $ch
    "Checkouts abandonados descargados: " + $ch.checkouts.Count
  }
  default {
    # summary: cuenta pedidos + ultimos pedidos + checkouts abandonados
    $cnt = Api "orders/count.json?status=any"
    $o = Api "orders.json?status=any&limit=50&fields=id,name,created_at,total_price,financial_status,source_name,landing_site"
    $ch = Api "checkouts.json?limit=50"
    $out = [ordered]@{
      total_orders = $cnt.count
      recent_orders = $o.orders
      abandoned_checkouts = $ch.checkouts
    }
    Save "summary.json" $out
    "Pedidos totales: " + $cnt.count + " | recientes guardados: " + $o.orders.Count + " | checkouts abandonados: " + $ch.checkouts.Count
  }
}
