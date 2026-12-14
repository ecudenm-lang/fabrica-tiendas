#!/usr/bin/env python3
"""
youtube_free.py — VoC de YouTube GRATIS con la API oficial (10.000 unidades/dia).

Economia de la cuota (esto es lo que importa):
  search.list        = 100 unidades por llamada  -> CARO, usar poco
  commentThreads.list=   1 unidad por 100 comentarios -> BARATO, exprimir

Por eso: buscamos pocos videos y les sacamos todos los comentarios posibles.
Con 10 busquedas (1.000 unidades) y 9.000 unidades restantes se pueden bajar
~900.000 comentarios al dia. En la practica la cuota nunca es el limite.

Uso:
  python tools\\youtube_free.py --queries "ojeras" "bolsas en los ojos" ^
      --videos-per-query 10 --comments-per-video 200 --region MX --lang es ^
      --out raw\\voc_youtube.json

Key: env YOUTUBE_API_KEY o config\\youtube_key.txt (1 linea).
Sacala gratis en https://ejemplo.com
(habilita "YouTube Data API v3" en el proyecto).

Salida: mismo formato que reddit_free.py y el actor de Apify, para que
tools\\kimi.py batch --field body funcione sin cambios.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COST = {"search": 100, "commentThreads": 1, "videos": 1}
_spent = [0]


def load_key():
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        path = os.path.join(ROOT, "config", "youtube_key.txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                key = fh.read().strip()
    if not key:
        sys.exit("[youtube] Falta la API key: define YOUTUBE_API_KEY o crea "
                 "config\\youtube_key.txt")
    return key


def call(endpoint, params, key, retries=3):
    params = dict(params, key=key)
    url = f"{API}/{endpoint}?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=45) as r:
                _spent[0] += COST.get(endpoint, 1)
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            # comentarios deshabilitados en el video: no es un fallo, se salta
            if "commentsDisabled" in body:
                return {"items": []}
            if "quotaExceeded" in body:
                sys.exit(f"[youtube] CUOTA AGOTADA (usaste ~{_spent[0]} unidades). "
                         "Se reinicia a medianoche hora del Pacifico.")
            if e.code in (403, 429, 500, 503) and attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            print(f"  ! HTTP {e.code}: {body[:160]}", file=sys.stderr)
            return {"items": []}
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            print(f"  ! {type(e).__name__}", file=sys.stderr)
            return {"items": []}
    return {"items": []}


def search_videos(query, n, key, region, lang):
    params = {"part": "snippet", "q": query, "type": "video",
              "maxResults": min(n, 50), "order": "relevance"}
    if region:
        params["regionCode"] = region
    if lang:
        params["relevanceLanguage"] = lang
    data = call("search", params, key)
    out = []
    for it in data.get("items", []):
        vid = (it.get("id") or {}).get("videoId")
        if vid:
            out.append({"id": vid, "title": it["snippet"]["title"],
                        "channel": it["snippet"]["channelTitle"],
                        "publishedAt": it["snippet"]["publishedAt"]})
    return out


def video_comments(vid, want, key, min_chars):
    got, token = [], None
    while len(got) < want:
        params = {"part": "snippet", "videoId": vid,
                  "maxResults": min(100, want - len(got)),
                  "order": "relevance", "textFormat": "plainText"}
        if token:
            params["pageToken"] = token
        data = call("commentThreads", params, key)
        items = data.get("items", [])
        if not items:
            break
        for it in items:
            s = it["snippet"]["topLevelComment"]["snippet"]
            text = (s.get("textDisplay") or "").strip()
            if len(text) < min_chars:          # ruido: "jajaja", "gracias"
                continue
            got.append({"text": text, "author": s.get("authorDisplayName"),
                        "likes": s.get("likeCount"), "at": s.get("publishedAt")})
        token = data.get("nextPageToken")
        if not token:
            break
    return got


def main():
    ap = argparse.ArgumentParser(prog="youtube_free",
                                 description="VoC de YouTube gratis (API oficial)")
    ap.add_argument("--queries", nargs="+", required=True)
    ap.add_argument("--videos-per-query", type=int, default=10, dest="vpq")
    ap.add_argument("--comments-per-video", type=int, default=200, dest="cpv")
    ap.add_argument("--region", default="MX", help="codigo de pais, ej MX/ES")
    ap.add_argument("--lang", default="es", help="idioma relevante, ej es/en")
    ap.add_argument("--min-chars", type=int, default=40,
                    help="descarta comentarios mas cortos (ruido)")
    ap.add_argument("--out", default="raw/voc_youtube.json")
    args = ap.parse_args()

    key = load_key()
    out, seen = [], set()

    videos = []
    for q in args.queries:
        found = search_videos(q, args.vpq, key, args.region, args.lang)
        fresh = [v for v in found if v["id"] not in seen]
        for v in fresh:
            seen.add(v["id"])
        videos.extend(fresh)
        print(f"  '{q}': {len(fresh)} videos nuevos", file=sys.stderr)

    print(f"[youtube] {len(videos)} videos | cuota usada: {_spent[0]}",
          file=sys.stderr)

    for i, v in enumerate(videos, 1):
        out.append({"dataType": "video", "id": v["id"], "title": v["title"],
                    "body": v["title"], "username": v["channel"],
                    "communityName": "youtube",
                    "url": f"https://youtube.com/watch?v={v['id']}",
                    "createdAt": v["publishedAt"]})
        for c in video_comments(v["id"], args.cpv, key, args.min_chars):
            out.append({"dataType": "comment", "id": None, "title": v["title"],
                        "body": c["text"], "username": c["author"],
                        "communityName": "youtube", "score": c["likes"],
                        "url": f"https://youtube.com/watch?v={v['id']}",
                        "createdAt": c["at"]})
        if i % 5 == 0:
            print(f"  {i}/{len(videos)} videos | {len(out)} items | "
                  f"cuota {_spent[0]}", file=sys.stderr)

    path = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)

    vids = sum(1 for x in out if x["dataType"] == "video")
    print(f"[youtube] OK -> {path}", file=sys.stderr)
    print(f"[youtube] {vids} videos + {len(out)-vids} comentarios | "
          f"cuota usada: {_spent[0]}/10000 | costo: $0.00", file=sys.stderr)


if __name__ == "__main__":
    main()
