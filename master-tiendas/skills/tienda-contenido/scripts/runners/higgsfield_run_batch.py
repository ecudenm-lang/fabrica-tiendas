# -*- coding: utf-8 -*-
# Dispara un batch de fotos en Higgsfield (CLI local) con nano_banana_2.
# Uso: python run_batch.py DX1
import json, os, re, subprocess, sys

BASE = r"D:\CarpetaAnterior\FOTOS_HF"
NPM  = r"C:\Users\<usuario>\AppData\Roaming\npm"
HF   = os.path.join(NPM, "higgsfield.cmd")

batch = sys.argv[1] if len(sys.argv) > 1 else "DX1"
jpath = os.path.join(BASE, "prompts", f"{batch}_PROMPTS_JSON.json")
d = json.load(open(jpath, encoding="utf-8"))
rg = d["reglas_globales"]
pouch = rg["pouch_ref"]
res = rg.get("resolucion", "2k")
outdir = os.path.join(BASE, batch)
os.makedirs(outdir, exist_ok=True)

from concurrent.futures import ThreadPoolExecutor

print(f"== BATCH {batch} · {len(d['prompts'])} imagenes EN PARALELO · pouch={pouch} ==", flush=True)

def gen_one(p):
    pid = p["id"]; ar = p.get("aspect_ratio", rg.get("aspect_ratio_default", "1:1"))
    out = os.path.join(outdir, f"{pid}.png")
    if os.path.exists(out):
        return f"[skip] {pid} ya existe"
    cmd = [HF, "generate", "create", "nano_banana_2",
           "--aspect_ratio", ar, "--resolution", res,
           "--image", pouch, "--prompt", p["full_prompt"],
           "--wait", "--wait-timeout", "10m", "--wait-interval", "8s"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    urls = re.findall(r"https://\S+\.(?:png|jpg|jpeg|webp)", r.stdout + r.stderr)
    if not urls:
        return f"   ERROR {pid}: sin URL. STDERR: {r.stderr[-300:]}"
    subprocess.run(["curl", "-s", "-o", out, urls[-1]])
    sz = os.path.getsize(out) if os.path.exists(out) else 0
    return f"   OK -> {pid}.png ({sz:,} bytes)"

with ThreadPoolExecutor(max_workers=len(d["prompts"])) as ex:
    for msg in ex.map(gen_one, d["prompts"]):
        print(msg, flush=True)
print(f"== LISTO en {outdir} ==", flush=True)
