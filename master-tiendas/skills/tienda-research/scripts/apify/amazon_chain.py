# -*- coding: utf-8 -*-
# Cadena Amazon UK para Marca1 (ajo envejecido): search -> top productos -> reviews.
# Adaptado de tools/amazon_chain_uk.py. Costo aprox: ~$0.0009/fila de review.
import json, subprocess, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
R = "D:/apify"  # MARCA: raiz de trabajo (MASTER_TIENDAS_HOME)
TOK = f"{R}/config/apify_token.txt"  # MARCA: archivo con el token de Apify (fuera del plugin; nunca se copia)
RAW = f"{R}/marca1/raw"  # MARCA: tiendas/<slug>/research/raw

def run(actor, inp, out, tmin=15):
    subprocess.run(["python", f"{R}/marca3/scripts/apify_run.py", TOK, actor, inp, out, str(tmin)], check=False)

# 1) search
run("junglee/amazon-crawler", f"{R}/config/inputs/amazon_search_uk_garlic.json", f"{RAW}/amazon_products_uk.json", 12)
prods = json.load(open(f"{RAW}/amazon_products_uk.json", encoding='utf-8'))
urls = []
for p in prods:
    u = p.get("url") or (("https://ejemplo.com" + p["asin"]) if p.get("asin") else None)
    if u and "/dp/" in u.split("?")[0]:
        urls.append({"url": u.split("?")[0]})
# dedup, cap 8
seen = set(); ded = []
for u in urls:
    if u["url"] not in seen:
        seen.add(u["url"]); ded.append(u)
ded = ded[:8]
print("PRODUCTOS con URL:", len(ded))
json.dump({"productUrls": ded, "maxReviews": 150, "sort": "recent", "scrapeProductDetails": True},
          open(f"{R}/config/inputs/amazon_reviews_uk_garlic_ready.json", "w"), indent=1)
if not ded:
    print("SIN URLS -> no reviews"); sys.exit(0)
# 2) reviews
run("junglee/amazon-reviews-scraper", f"{R}/config/inputs/amazon_reviews_uk_garlic_ready.json", f"{RAW}/amazon_reviews_uk.json", 20)
try:
    rv = json.load(open(f"{RAW}/amazon_reviews_uk.json", encoding='utf-8'))
    print("AMAZON reviews:", len(rv))
except Exception as e:
    print("reviews err", e)
print("AMAZON_CHAIN_DONE")
