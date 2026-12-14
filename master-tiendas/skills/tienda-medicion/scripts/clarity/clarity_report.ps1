# Reporte Clarity: trafico por pagina (ultimos N dias, max 3). Uso: .\clarity_report.ps1 [-days 3]
param([int]$days = 3)
$tok = $env:CLARITY_TOKEN  # SECRETO: token de Clarity Data Export (antes clarity_key.txt)
$r = Invoke-RestMethod -Uri "https://www.clarity.ms/export-data/api/v1/project-live-insights?numOfDays=$days&dimension1=Page" -Headers @{ Authorization = "Bearer $tok" }
$traffic = ($r | Where-Object { $_.metricName -eq 'Traffic' }).information[0]
Write-Output ("Sesiones: {0} (bots: {1}) | paginas/sesion: {2:N2}" -f $traffic.totalSessionCount, $traffic.totalBotSessionCount, $traffic.pagesPerSessionPercentage)
$scroll = ($r | Where-Object { $_.metricName -eq 'ScrollDepth' }).information[0]
Write-Output ("Scroll promedio: {0:N1}%" -f $scroll.averageScrollDepth)
Write-Output "`n-- Paginas populares --"
($r | Where-Object { $_.metricName -eq 'PopularPages' }).information | ForEach-Object { Write-Output ("{0,6}  {1}" -f $_.visitsCount, $_.url) }
Write-Output "`n-- Nota funnel --"
Write-Output "Los CTAs llevan ?via=<lp|adv>-<angulo>. En el dashboard de Clarity filtra 'Visited URL contains via=lp-rinones' (etc.) para contar cuantos llegaron a la PDP desde cada landing. % de paso = sesiones con via=X / visitas de la landing X."
