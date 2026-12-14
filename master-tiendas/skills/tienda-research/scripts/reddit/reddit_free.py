#!/usr/bin/env python3
"""
reddit_free.py — VoC de Reddit GRATIS, via el archivo publico Arctic Shift.

Reemplaza al actor de Apify para el bucket de Reddit. Sin API key, sin cuenta,
sin costo. Arctic Shift es el sucesor de Pushshift: archivo historico completo
(2005-hoy) con ~120k peticiones/hora.

Estrategia (la busqueda full-text de comentarios da timeout, asi que la evitamos):
  1. Buscar POSTS por keyword dentro de cada subreddit
  2. Bajar los COMENTARIOS de cada post por link_id
  3. Escribir un JSON con el MISMO formato que el actor de Apify,
     para que tools\\kimi.py batch funcione sin cambios

Uso:
  python tools\\reddit_free.py --subs SkincareAddiction 30PlusSkinCare ^
      --queries "under eye patches" "dark circles" "microneedling" ^
      --posts-per-query 15 --comments-per-post 25 ^
      --out raw\\voc_reddit.json

Despues:
  python tools\\kimi.py batch --file raw\\voc_reddit.json --field body --task "..."
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://ejemplo.com"
UA = "voc-research/1.0 (personal market research)"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# el archivo es gratis pero pide cortesia: 422 = "slow down a bit"
GAP = 1.2
_last = [0.0]


def get(path, params, retries=4):
    url = f"{API}{path}?" + urllib.parse.urlencode(params)
    for attempt in range(retries):
        wait = GAP - (time.monotonic() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.monotonic()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode("utf-8"))
            return data.get("data") or []
        except urllib.error.HTTPError as e:
            # 422 = ibamos rapido; 429 = rate limit. Ambos se arreglan esperando.
            if e.code in (422, 429) and attempt < retries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            print(f"  ! {e.code} en {path} {params.get('query','')}", file=sys.stderr)
            return []
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            print(f"  ! {type(e).__name__} en {path}", file=sys.stderr)
            return []
    return []


def as_apify(kind, raw, sub):
    """Normaliza al formato del actor de Apify para reusar el pipeline."""
    created = raw.get("created_utc")
    if isinstance(created, (int, float)):
        created = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(created))
    return {
        "dataType": kind,
        "id": raw.get("id"),
        "title": raw.get("title") or "",
        "body": raw.get("selftext") if kind == "post" else raw.get("body", ""),
        "username": raw.get("author"),
        "communityName": f"r/{sub}",
        "parsedCommunityName": sub,
        "url": raw.get("url") or
               f"https://reddit.com/comments/{raw.get('link_id','').replace('t3_','')}",
        "createdAt": created,
        "score": raw.get("score"),
        "numComments": raw.get("num_comments"),
    }


def main():
    ap = argparse.ArgumentParser(prog="reddit_free",
                                 description="VoC de Reddit gratis (Arctic Shift)")
    ap.add_argument("--subs", nargs="+", required=True, help="subreddits, sin r/")
    ap.add_argument("--queries", nargs="+", required=True, help="keywords a buscar")
    ap.add_argument("--posts-per-query", type=int, default=15, dest="ppq")
    ap.add_argument("--comments-per-post", type=int, default=25, dest="cpp")
    ap.add_argument("--min-chars", type=int, default=60,
                    help="descarta comentarios mas cortos (ruido)")
    ap.add_argument("--out", default="raw/voc_reddit.json")
    args = ap.parse_args()

    out, seen = [], set()
    posts_idx = []

    for sub in args.subs:
        for q in args.queries:
            found = get("/posts/search",
                        {"subreddit": sub, "query": q, "limit": args.ppq})
            fresh = 0
            for p in found:
                pid = p.get("id")
                if not pid or pid in seen:
                    continue
                seen.add(pid)
                out.append(as_apify("post", p, sub))
                posts_idx.append((pid, sub))
                fresh += 1
            print(f"  r/{sub} '{q}': {fresh} posts nuevos", file=sys.stderr)

    print(f"[reddit_free] {len(posts_idx)} posts -> bajando comentarios",
          file=sys.stderr)

    skipped = 0
    for i, (pid, sub) in enumerate(posts_idx, 1):
        cs = get("/comments/search", {"link_id": f"t3_{pid}", "limit": args.cpp})
        for c in cs:
            body = (c.get("body") or "").strip()
            # AutoModerator y comentarios de una linea = ruido que luego pagas analizando
            if (len(body) < args.min_chars or c.get("author") == "AutoModerator"
                    or body in ("[removed]", "[deleted]")):
                skipped += 1
                continue
            out.append(as_apify("comment", c, sub))
        if i % 10 == 0:
            print(f"  {i}/{len(posts_idx)} posts", file=sys.stderr)

    path = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)

    posts = sum(1 for x in out if x["dataType"] == "post")
    print(f"[reddit_free] OK -> {path}", file=sys.stderr)
    print(f"[reddit_free] {posts} posts + {len(out)-posts} comentarios "
          f"({skipped} descartados por ruido) | costo: $0.00", file=sys.stderr)


if __name__ == "__main__":
    main()
