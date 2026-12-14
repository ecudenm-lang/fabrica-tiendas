# -*- coding: utf-8 -*-
"""Finaliza los 5 batches en ClickUp: en cada subtarea escribe Carga de creativos (carpeta Drive),
Destino del CTA (listicle por avatar) y Brief (Google Doc); y en la madre la carpeta del batch.
Lee finalize_<n>.json (IDs) + drive_map.json (folders+docs) + bundle_all.json (concepto/nombre/trigger)."""
import json, os, urllib.request
from motor_config import get_token
CASE = r"D:\CarpetaAnterior\motor-creativos-dtc\casos\marca3-ceylon-cinnamon-uk"
TOK = get_token("CLICKUP_TOKEN")
API = "https://api.clickup.com/api/v2"

bundle = json.load(open(os.path.join(CASE, "bundle_all.json"), encoding="utf-8"))
dm = json.load(open(os.path.join(CASE, "clickup", "drive_map.json"), encoding="utf-8"))
CTA = {1: "https://ejemplo.com",
       2: "https://ejemplo.com",
       3: "https://ejemplo.com",
       4: "https://ejemplo.com"}
SUF = {1: "S1", 2: "S2", 3: "S3", 4: "S5"}

def put(tid, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(f"{API}/task/{tid}", data=data, method="PUT",
        headers={"Authorization": TOK, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))

def sub_desc(ad, folder, cta, doc):
    return "\n".join([
        f"**Concepto:** {ad.get('concepto_corto','')}",
        f"**Nombre creativo:** {ad.get('nombre_creativo','')}",
        f"**Carga de creativos:** {folder}",
        f"**Destino del CTA:** {cta}",
        f"**Brief:** {doc}",
        f"**Trigger emocional:** {ad.get('trigger_emocional','')}",
    ])

done = 0
for i, b in enumerate(bundle["batches"], 1):
    fpath = os.path.join(CASE, "clickup", f"finalize_{i}.json")
    entry = json.load(open(fpath, encoding="utf-8"))[0]
    folder = dm["folders"][f"B{i}"]
    # madre: setear carpeta
    put(entry["mother_id"], {"markdown_description":
        f"Ver subtareas (una por sub-avatar).\n\n**Carpeta de carga de creativos:** {folder}\n**Destino del CTA:** varía por sub-avatar (ver cada subtarea)."})
    for pos_str, sid in entry["subtasks"].items():
        pos = int(pos_str)
        ad = b["ads"][pos-1]
        code = f"B{i}_{SUF[pos]}"
        doc = dm["docs"].get(code, "[FALTA DOC]")
        put(sid, {"markdown_description": sub_desc(ad, folder, CTA[pos], doc)})
        done += 1
    print(f"BATCH #{i} finalizado (carpeta + {len(entry['subtasks'])} subtareas con CTA+Brief)")
print("subtareas actualizadas:", done)
