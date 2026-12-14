# -*- coding: utf-8 -*-
"""Finaliza BATCH #6 (video Marksman): carpeta Drive en la madre + en cada subtarea
Carga de creativos + CTA por sub-avatar + Brief (Google Doc)."""
import json, os, urllib.request
from motor_config import get_token
CASE = r"D:\CarpetaAnterior\motor-creativos-dtc\casos\marca3-ceylon-cinnamon-uk"
TOK = get_token("CLICKUP_TOKEN")
API = "https://api.clickup.com/api/v2"

FOLDER = "https://ejemplo.com"
# posicion -> (suf, CTA, doc link)
POS = {
 "1": ("S3", "https://ejemplo.com",
       "https://ejemplo.com"),
 "2": ("S2", "https://ejemplo.com",
       "https://ejemplo.com"),
 "3": ("S5", "https://ejemplo.com",
       "https://ejemplo.com"),
}

bundle = json.load(open(os.path.join(CASE, "bundle_mrk.json"), encoding="utf-8"))
ads = bundle["batches"][0]["ads"]
entry = json.load(open(os.path.join(CASE, "clickup", "finalize_6.json"), encoding="utf-8"))[0]

def put(tid, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(f"{API}/task/{tid}", data=data, method="PUT",
        headers={"Authorization": TOK, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))

put(entry["mother_id"], {"markdown_description":
    "Marksman Pixar (villano->heroe) · 3 videos 9:16 (un sub-avatar por subtarea).\n\n"
    f"**Carpeta de carga de creativos:** {FOLDER}\n"
    "**Destino del CTA:** varia por sub-avatar (ver cada subtarea).\n"
    "**Videos finales:** D:/CarpetaAnterior/MRK_VIDEO/finals/"})

for pos, sid in entry["subtasks"].items():
    suf, cta, doc = POS[pos]
    ad = ads[int(pos) - 1]
    desc = "\n".join([
        f"**Concepto:** {ad['concepto_corto']}",
        f"**Nombre creativo:** {ad['nombre_creativo']}",
        f"**Carga de creativos:** {FOLDER}",
        f"**Destino del CTA:** {cta}",
        f"**Brief:** {doc}",
        f"**Trigger emocional:** {ad['trigger_emocional']}",
    ])
    put(sid, {"markdown_description": desc})
    entry["docs"][pos] = doc
    print(f"subtarea {pos} ({suf}) actualizada -> brief + CTA")

entry["folder_url"] = FOLDER
json.dump([entry], open(os.path.join(CASE, "clickup", "finalize_6.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("BATCH #6 finalizado.")
