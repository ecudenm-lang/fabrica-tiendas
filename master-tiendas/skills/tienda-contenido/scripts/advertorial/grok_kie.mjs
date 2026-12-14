/**
 * grok_speak.mjs — PRUEBA: Grok Imagine i2v en kie con DIALOGO en el prompt (voz nativa de Grok).
 * Sube la imagen local a kie (file-base64-upload), crea la tarea y descarga el mp4.
 *
 *   node grok_speak.mjs <imagen.png|url> <salida.mp4> <duracion 6-30> "<prompt>" [720p|480p|1080p]
 *
 * El prompt lleva la linea hablada entre comillas: The man speaks in Chilean Spanish: "..."
 * Salida: mp4 + <salida>.json con creditsConsumed. KIE_API_KEY por env var.
 */
import { createWriteStream, readFileSync, writeFileSync, existsSync } from "fs";
import { Readable } from "stream";
import { pipeline } from "stream/promises";
import { basename } from "path";
const KEY = process.env.KIE_API_KEY;
const BASE = "https://api.kie.ai/api/v1/jobs";
const MODEL = process.env.GROK_MODEL || "grok-imagine-video-1-5-preview";
const sleep = ms => new Promise(r => setTimeout(r, ms));
const [,, img, outPath, dur = "10", prompt, res = "720p"] = process.argv;
if (!img || !outPath || !prompt) { console.error("uso: node grok_speak.mjs <img> <out.mp4> <dur> \"<prompt>\" [res]"); process.exit(1); }

async function hostea(ruta) {
  if (/^https?:\/\//.test(ruta)) return ruta;
  const b64 = readFileSync(ruta).toString("base64");
  const ext = ruta.toLowerCase().endsWith(".jpg") ? "jpeg" : "png";
  const r = await fetch("https://kieai.redpandaai.co/api/file-base64-upload", { method: "POST",
    headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ base64Data: `data:image/${ext};base64,${b64}`, uploadPath: "vt_advar", fileName: basename(ruta) }) });
  const j = await r.json();
  const url = j?.data?.downloadUrl || j?.data?.fileUrl || j?.downloadUrl;
  if (!url) { console.error("upload fallo", JSON.stringify(j).slice(0, 300)); process.exit(1); }
  console.log("hosteada:", url);
  return url;
}

const image_url = await hostea(img);
const r = await fetch(`${BASE}/createTask`, { method: "POST",
  headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
  body: JSON.stringify({ model: MODEL,
    input: MODEL.includes("1-5") ? { prompt, image_urls: [image_url], duration: Math.max(1, Math.min(15, Number(dur))), resolution: res, aspect_ratio: "9:16", nsfw_checker: false } : { prompt, image_urls: [image_url], duration: String(Math.max(6, Math.min(30, Number(dur)))), resolution: res, mode: "normal" } }) });
const j = await r.json(); const taskId = j?.data?.taskId ?? j?.data?.task_id;
if (!taskId) { console.error("no taskId", JSON.stringify(j).slice(0, 400)); process.exit(1); }
console.log("task:", taskId);
const t0 = Date.now();
while (Date.now() - t0 < 900000) {
  const d = (await (await fetch(`${BASE}/recordInfo?taskId=${encodeURIComponent(taskId)}`, { headers: { Authorization: `Bearer ${KEY}` } })).json())?.data ?? {};
  if (d.state === "success") {
    const url = JSON.parse(d.resultJson || "{}")?.resultUrls?.[0];
    await pipeline(Readable.fromWeb((await fetch(url)).body), createWriteStream(outPath));
    writeFileSync(outPath + ".json", JSON.stringify({ taskId, url, credits: d.creditsConsumed, costTime: d.costTime, prompt, image_url }, null, 1));
    console.log("OK ->", outPath, "credits", d.creditsConsumed, "time", d.costTime); process.exit(0);
  }
  if (d.state === "fail") { console.error("FAIL", d.failCode, d.failMsg); process.exit(1); }
  process.stdout.write(`  ${d.state} ${Math.round((Date.now() - t0) / 1000)}s\r`); await sleep(5000);
}
console.error("timeout"); process.exit(1);
