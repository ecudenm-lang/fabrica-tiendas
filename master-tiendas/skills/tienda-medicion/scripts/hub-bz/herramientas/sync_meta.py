#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_meta.py — Meta Graph API -> Supabase (bz_ad_perf + bz_creative_registry).

    python sync_meta.py --dias 7            # incremental (lo de siempre)
    python sync_meta.py --desde 2026-05-01 --hasta 2026-07-16   # backfill
    python sync_meta.py --dias 3 --dry-run  # ver sin escribir

LAS CUATRO TRAMPAS YA PAGADAS (documentadas en white-label CLAUDE.md §7 — no re-descubrirlas):

 1. EL HOOK son las vistas de 3s = action_type 'video_view' DENTRO de actions[].
    NO es video_play_actions: con autoplay da 85-97% en TODOS los ads y no discrimina.
    (video_3_sec_watched_actions está deprecado; video_continuous_2_sec devuelve 0.)
    Guardamos las dos: v3s = el hook, video_plays = el dato inútil, para que nadie
    lo vuelva a confundir.
 2. adset_id/adset_name vienen GRATIS en el mismo insights. El algoritmo reparte
    plata entre ADSETS: sin ese campo, la regla de 72h se mide donde no es.
 3. NADA de ignoreDuplicates: un upsert que ignora duplicados nunca actualiza lo
    viejo, y un campo agregado después queda NULL para siempre. Acá todo es
    on_conflict -> merge-duplicates (self-heal).
 4. Los tramos largos se parten por fecha (la edge function corta a los 150s).

Y una quinta, encontrada acá (16-jul):
 5. bz_bep(producto) está roto para esta marca: espera el NOMBRE DE CAMPAÑA pero la
    vista le pasa la clave normalizada, así que bz_bep('Spain') devuelve el default
    1.42 en vez de 1.44 — en silencio. Por eso este sync SIEMPRE escribe
    ad_perf.bep_roas (que tiene precedencia) y el camino roto nunca se usa.

REGLA QUE NO SE TOCA: este script escribe SOLO campos de sistema. Jamás
`apuesta`, `funcionamiento` ni ningún `_claude`. Si el sync pisara el criterio del
equipo, el hit rate por hipótesis dejaría de significar nada.
"""
import json, io, os, sys, time, argparse, datetime, urllib.parse, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))


def leer(p):
    return io.open(os.path.join(BASE, p), encoding="utf-8").read().strip()


CFG = json.loads(leer("marca.config.json"))
TOKEN = os.environ['META_TOKEN']  # SECRETO (antes: archivo token_file del config)
SB_URL = CFG["supabase"]["url"]
SB_KEY = os.environ['SUPABASE_SERVICE_ROLE_KEY']  # SECRETO
PRE = CFG["supabase"]["prefijo_tablas"]
ACT = CFG["meta"]["ad_account_id"]
GV = CFG["meta"]["graph_version"]
PRODS = CFG["productos"]


def http(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.read().decode("utf-8")


def graph(path, params, reintentos=3):
    """GET a la Graph API con reintentos. Un 190 (token muerto) NO se reintenta:
    se propaga para que quede escrito en bz_status."""
    params = dict(params, access_token=TOKEN)
    url = "https://graph.facebook.com/%s/%s?%s" % (GV, path, urllib.parse.urlencode(params))
    for i in range(reintentos):
        try:
            _, body = http(url)
            return json.loads(body)
        except urllib.error.HTTPError as e:
            detalle = e.read().decode("utf-8", "replace")
            try:
                err = json.loads(detalle).get("error", {})
            except Exception:
                err = {}
            if err.get("code") == 190:
                raise RuntimeError("TOKEN MUERTO (190): %s" % err.get("message"))
            if i == reintentos - 1:
                raise RuntimeError("Graph %s: %s" % (e.code, detalle[:300]))
            time.sleep(2 ** i)


def sb_upsert(tabla, filas, on_conflict):
    """merge-duplicates = self-heal. NUNCA ignore-duplicates (trampa 3)."""
    if not filas:
        return 0
    url = "%s/rest/v1/%s?on_conflict=%s" % (SB_URL, tabla, on_conflict)
    h = {
        "apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY,
        "Content-Type": "application/json; charset=utf-8",
        "Prefer": "resolution=merge-duplicates,return=minimal",
    }
    total = 0
    for i in range(0, len(filas), 200):  # lotes: el payload entero puede ser enorme
        chunk = filas[i:i + 200]
        http(url, data=json.dumps(chunk, ensure_ascii=False).encode("utf-8"), headers=h, method="POST")
        total += len(chunk)
    return total


def sb_status(key, value):
    sb_upsert("%s_status" % PRE, [{"key": key, "value": str(value)[:800],
                                   "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}], "key")


def acciones(row, campo="actions"):
    """Ojo: no todas las entradas traen 'value' — algunas vienen solo con la ventana
    de atribución (7d_click/1d_view). a["value"] revienta con KeyError."""
    out = {}
    for a in row.get(campo, []) or []:
        v = a.get("value")
        if v is None:
            v = a.get("7d_click") or a.get("1d_view") or 0
        try:
            out[a["action_type"]] = float(v)
        except (TypeError, ValueError):
            pass
    return out


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def producto_de(campaign_name):
    """Espeja bz_norm_prod(). Devuelve la CLAVE ('Spain'), como guarda la marca original."""
    v = (campaign_name or "").lower()
    for p in PRODS:
        if any(m.lower() in v for m in p.get("match", [])):
            return p["key"]
    return None


def bep_de(campaign_name):
    v = (campaign_name or "").lower()
    for p in PRODS:
        if any(m.lower() in v for m in p.get("match", [])):
            return p["bep_roas"]
    return None  # sin match -> NULL, no un promedio inventado


def tramos(desde, hasta, dias=7):
    """Trampa 4: partir el rango. Cada tramo es una llamada corta."""
    d0 = datetime.date.fromisoformat(desde)
    d1 = datetime.date.fromisoformat(hasta)
    while d0 <= d1:
        fin = min(d0 + datetime.timedelta(days=dias - 1), d1)
        yield d0.isoformat(), fin.isoformat()
        d0 = fin + datetime.timedelta(days=1)


CAMPOS = ("ad_id,ad_name,adset_id,adset_name,campaign_id,campaign_name,spend,impressions,clicks,"
          "reach,frequency,ctr,cpc,cpm,actions,action_values,purchase_roas,"
          "video_play_actions,video_thruplay_watched_actions,video_p25_watched_actions,"
          "video_p50_watched_actions,video_p75_watched_actions,video_p100_watched_actions")


def traer_insights(desde, hasta):
    filas, params = [], {
        "level": "ad", "fields": CAMPOS, "time_increment": "1",
        "time_range": json.dumps({"since": desde, "until": hasta}),
        "limit": "500", "action_attribution_windows": "7d_click,1d_view",
    }
    r = graph("%s/insights" % ACT, params)
    while True:
        filas.extend(r.get("data", []))
        nxt = (r.get("paging") or {}).get("next")
        if not nxt:
            return filas
        _, body = http(nxt)
        r = json.loads(body)


def traer_ads():
    """created_time + effective_status: dias_vida sale de acá (la vista usa
    creative_registry.created_time). Sin esto, el reloj no arranca."""
    out, params = {}, {"fields": "id,name,created_time,effective_status,adset{id,name},campaign{id,name},"
                                "creative{thumbnail_url,effective_object_story_id}", "limit": "300"}
    r = graph("%s/ads" % ACT, params)
    while True:
        for a in r.get("data", []):
            out[a["id"]] = a
        nxt = (r.get("paging") or {}).get("next")
        if not nxt:
            return out
        _, body = http(nxt)
        r = json.loads(body)


def extraer_link(creative):
    if not creative:
        return None
    oss = creative.get("object_story_spec") or {}
    for k in ("video_data", "link_data", "template_data"):
        d = oss.get(k) or {}
        cta = (d.get("call_to_action") or {}).get("value") or {}
        if cta.get("link"):
            return cta["link"]
        if d.get("link"):
            return d["link"]
    return creative.get("link_url")


def heal(campo="destino_url"):
    """Rellena destino_url / preview_url en TODOS los ads, no solo los de la ventana.

    El self-heal del original solo mira los ads del tramo actual y corta en 80 por
    corrida: los ads viejos nunca se rellenan. Acá se pide de a 50 con ?ids=.

    preview_url = el iframe de Meta que el dashboard renderiza para VER el creativo.
    Nadie lo llenaba (ni el sync original), por eso el dashboard no mostraba videos.
    Verificado 17-jul: una preview guardada hace 8 días sigue devolviendo el anuncio
    real (200, con sus .mp4), así que guardarlas no es plantar links podridos.
    """
    import re as _re
    import html as _html
    sel = "%s/rest/v1/%s_creative_registry?select=ad_id&%s=is.null&limit=5000" % (SB_URL, PRE, campo)
    _, body = http(sel, headers={"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY})
    ids = [r["ad_id"] for r in json.loads(body)]
    print("  ads sin %s: %d" % (campo, len(ids)))
    if not ids:
        return

    fields = ("previews.ad_format(MOBILE_FEED_STANDARD){body}" if campo == "preview_url"
              else "creative{object_story_spec,link_url}")
    filas, sin_dato = [], 0
    for i in range(0, len(ids), 50):
        lote = ids[i:i + 50]
        try:
            j = graph("", {"ids": ",".join(lote), "fields": fields}, reintentos=2)
        except Exception as e:
            print("    lote %d falló: %s" % (i // 50, str(e)[:80]))
            continue
        for ad_id in lote:
            a = j.get(ad_id)
            if not a:
                sin_dato += 1
                continue
            if campo == "preview_url":
                b = ((a.get("previews") or {}).get("data") or [{}])[0].get("body") or ""
                m = _re.search(r'src="([^"]+)"', b)
                if not m:
                    sin_dato += 1
                    continue
                filas.append({"ad_id": ad_id, "preview_url": _html.unescape(m.group(1))})
            else:
                link = extraer_link(a.get("creative"))
                if not link:
                    sin_dato += 1
                    continue
                path = link.split("://")[-1]
                path = "/" + path.split("/", 1)[1] if "/" in path else path
                path = path.split("?")[0].split("#")[0]
                filas.append({"ad_id": ad_id, "destino_url": path,
                              "tipo_destino": "PDP" if path.startswith("/products/")
                              else ("Advertorial" if path.startswith("/pages/") else None)})
        if (i + 50) % 200 == 0:
            print("    %d/%d" % (min(i + 50, len(ids)), len(ids)))
    n = sb_upsert("%s_creative_registry" % PRE, filas, "ad_id")
    print("  %s escrito en %d ads (%d sin dato)" % (campo, n, sin_dato))


def nivel_de(ad_name):
    """Convención de MARCA3 (del MAPA_CREATIVOS), no la de jp2.
    Solo mapea lo que el NOMBRE dice sin ambigüedad. Lo demás queda NULL: el nivel
    real de los batches de foto (B##) lo define el research, no un prefijo."""
    import re
    m = (ad_name or "").strip().upper()
    if re.match(r"^U\d", m):
        return "U"
    if re.match(r"^SO\d", m):
        return "SO"
    if re.match(r"^AN\b|^AN[ _|\-]", m):
        return "MA"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dias", type=int, default=7)
    ap.add_argument("--desde")
    ap.add_argument("--hasta")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--heal", metavar="CAMPO", nargs="?", const="destino_url",
                    help="rellena destino_url o preview_url en TODOS los ads y sale")
    a = ap.parse_args()

    if a.heal:
        heal(a.heal)
        return

    hoy = datetime.date.today()
    hasta = a.hasta or hoy.isoformat()
    desde = a.desde or (hoy - datetime.timedelta(days=a.dias - 1)).isoformat()

    print("Sync Marca3 | %s -> %s | %s" % (desde, hasta, "DRY-RUN" if a.dry_run else "escribiendo"))

    try:
        print("  ads (created_time/status)...", end=" ")
        ads = traer_ads()
        print("%d" % len(ads))

        perf, vistos = [], {}
        for t0, t1 in tramos(desde, hasta):
            rows = traer_insights(t0, t1)
            print("  %s -> %s : %d filas" % (t0, t1, len(rows)))
            for r in rows:
                ac = acciones(r)
                av = acciones(r, "action_values")
                imp = int(num(r.get("impressions")) or 0)
                v3s = int(ac.get("video_view", 0))                       # ← EL HOOK (trampa 1)
                plays = int((r.get("video_play_actions") or [{}])[0].get("value", 0) or 0)  # NO es el hook
                thru = int((r.get("video_thruplay_watched_actions") or [{}])[0].get("value", 0) or 0)
                p = {}
                for q in (25, 50, 75, 100):
                    p[q] = int((r.get("video_p%d_watched_actions" % q) or [{}])[0].get("value", 0) or 0)
                spend = num(r.get("spend")) or 0
                compras = int(ac.get("purchase", 0))
                roas = num((r.get("purchase_roas") or [{}])[0].get("value"))
                if roas is None and spend > 0 and av.get("purchase"):
                    roas = av["purchase"] / spend
                cname = r.get("campaign_name")
                perf.append({
                    "snapshot_date": r["date_start"], "account_id": ACT.replace("act_", ""),
                    "product": producto_de(cname), "campaign_label": cname,
                    "campaign_id": r.get("campaign_id"), "ad_id": r["ad_id"], "ad_name": r.get("ad_name"),
                    "spend_clp": spend, "purchases": compras,
                    "cpa_clp": round(spend / compras, 4) if compras else None,
                    "roas": roas,
                    "bep_roas": bep_de(cname),          # ← trampa 5: siempre explícito
                    "ctr": num(r.get("ctr")), "cpc_clp": num(r.get("cpc")), "cpm_clp": num(r.get("cpm")),
                    "frequency": num(r.get("frequency")), "impressions": imp,
                    "clicks": int(num(r.get("clicks")) or 0),
                    "link_clicks": int(ac.get("link_click", 0)),
                    "reach": int(num(r.get("reach")) or 0),
                    "adds_to_cart": int(ac.get("add_to_cart", 0) or ac.get("omni_add_to_cart", 0)),
                    "v3s": v3s, "video_plays": plays, "thruplay": thru,
                    "p25": p[25], "p50": p[50], "p75": p[75], "p100": p[100],
                    "hold_rate": round(v3s / imp, 6) if imp else None,      # el hook, como tasa
                    "compl_rate": round(p[100] / v3s, 6) if v3s else None,  # retención sobre los que SÍ vieron
                })
                vistos[r["ad_id"]] = r

        # registry: SOLO campos de sistema. El criterio es del equipo.
        reg = []
        for ad_id, r in vistos.items():
            meta_ad = ads.get(ad_id, {})
            cname = r.get("campaign_name")
            reg.append({
                "ad_id": ad_id, "ad_name": r.get("ad_name"),
                "campaign_id": r.get("campaign_id"), "campana": cname,
                "adset_id": r.get("adset_id"), "adset_name": r.get("adset_name"),  # trampa 2
                "ad_status": meta_ad.get("effective_status"),
                "producto": producto_de(cname),
                "created_time": meta_ad.get("created_time"),   # de acá sale dias_vida
                "thumb_url": ((meta_ad.get("creative") or {}).get("thumbnail_url")),
                "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            })

        if a.dry_run:
            print("\n  DRY-RUN: %d filas de perf, %d ads. Muestra:" % (len(perf), len(reg)))
            for x in sorted(perf, key=lambda z: -z["spend_clp"])[:3]:
                hr = ("%.1f%%" % (x["hold_rate"] * 100)) if x["hold_rate"] else "s/video"
                print("    %-30s %s spend %7.2f roas %-6s hook %s bep %s"
                      % (str(x["ad_name"])[:30], x["snapshot_date"], x["spend_clp"],
                         round(x["roas"], 2) if x["roas"] else "-", hr, x["bep_roas"]))
            return

        n1 = sb_upsert("%s_creative_registry" % PRE, reg, "ad_id")
        n2 = sb_upsert("%s_ad_perf" % PRE, perf, "ad_id,snapshot_date")
        print("  escrito: %d ads en registry, %d filas de perf" % (n1, n2))

        sb_status("last_sync", datetime.datetime.now(datetime.timezone.utc).isoformat())
        sb_status("last_sync_ok", "true")
        sb_status("last_sync_rango", "%s -> %s (%d filas)" % (desde, hasta, len(perf)))
        sb_status("last_error", "")
        print("OK")

    except Exception as e:
        # El error VA A LA BASE. Si se lo traga, el dashboard muestra data vieja como
        # si fuera de hoy y nadie se entera (esto pasa seguro el 15-sep con el token).
        try:
            sb_status("last_sync_ok", "false")
            sb_status("last_error", "%s | %s" % (datetime.datetime.now(datetime.timezone.utc).isoformat(), e))
        except Exception:
            pass
        print("FALLO: %s" % e)
        sys.exit(1)


if __name__ == "__main__":
    main()
