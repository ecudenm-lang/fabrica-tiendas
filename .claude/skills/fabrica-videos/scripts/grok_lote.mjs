/**
 * grok_lote.mjs — lote de Grok Imagine i2v en kie, hasta 20 tareas nuevas por minuto, resumible.
 *   node grok_lote.mjs <jobs.json> [carpeta_salida=tomas]
 * jobs.json: [ { "n":"D01", "img":"kf/kf_esc.png", "dur":10, "prompt":"…", "ar":"9:16", "res":"720p" } ]
 * Modelo por env GROK_MODEL (por defecto el viejo, grok-imagine/image-to-video, el que eligió el usuario).
 * Salta los <n>.mp4 que ya existen. Guarda taskIds en <salida>/_tasks.json para retomar sin volver a pagar.
 */
import { createWriteStream, readFileSync, writeFileSync, existsSync, mkdirSync } from "fs";
import { Readable } from "stream";
import { pipeline } from "stream/promises";
import { basename } from "path";
const KEY = process.env.KIE_API_KEY;
if (!KEY) { console.error("Falta la variable de entorno KIE_API_KEY (ver references/conexiones.md)"); process.exit(1); } const KIE_HOST = process.env.KIE_API_BASE || await (await import("node:dns/promises")).lookup("api.kie.ai").then(() => "https://api.kie.ai", () => "https://kieai.erweima.ai"); // 08-dic-2026: kie.ai fuera del registro .ai
const BASE = KIE_HOST + "/api/v1/jobs";
const MODEL = process.env.GROK_MODEL || "grok-imagine/image-to-video";
const sleep = ms => new Promise(r => setTimeout(r, ms));
const [,, file, OUT = "tomas"] = process.argv;
mkdirSync(OUT, { recursive: true });
const jobs = JSON.parse(readFileSync(file, "utf8"));
const TF = `${OUT}/_tasks.json`; const tasks = existsSync(TF) ? JSON.parse(readFileSync(TF, "utf8")) : {};
const guarda = () => writeFileSync(TF, JSON.stringify(tasks, null, 1));
const urls = {};
async function hostea(ruta) {
  if (urls[ruta]) return urls[ruta];
  const b64 = readFileSync(ruta).toString("base64");
  const r = await fetch("https://kieai.redpandaai.co/api/file-base64-upload", { method: "POST",
    headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ base64Data: `data:image/${/\.jpe?g$/i.test(ruta) ? "jpeg" : "png"};base64,${b64}`, uploadPath: "fabrica", fileName: basename(ruta) }) });
  const j = await r.json(); const u = j?.data?.downloadUrl || j?.data?.fileUrl;
  if (!u) throw new Error("upload " + JSON.stringify(j).slice(0, 200));
  return (urls[ruta] = u);
}
async function crea(j) {
  const image_url = await hostea(j.img);
  const input = MODEL.includes("1-5")
    ? { prompt: j.prompt, image_urls: [image_url], duration: Math.min(15, j.dur), resolution: j.res || "720p", aspect_ratio: ejemplo.com || "9:16", nsfw_checker: false }
    : { prompt: j.prompt, image_urls: [image_url], duration: String(Math.max(6, j.dur)), resolution: j.res || "720p", aspect_ratio: ejemplo.com || "9:16", mode: "normal" };
  const r = await fetch(`${BASE}/createTask`, { method: "POST", headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" }, body: JSON.stringify({ model: MODEL, input }) });
  const x = await r.json(); const id = x?.data?.taskId;
  if (!id) throw new Error(JSON.stringify(x).slice(0, 300));
  return id;
}
const pend = jobs.filter(j => !existsSync(`${OUT}/${j.n}.mp4`));
console.log(`${pend.length} por hacer de ${jobs.length}`);
// 1) crear: 20 por minuto
const nuevos = pend.filter(j => !tasks[j.n]);
// OLA_N tareas por ola cada OLA_MS ms (por defecto 20 por minuto). Si kie responde límite de frecuencia, reintenta solo esa.
const OLA_N = +(process.env.OLA_N || 20), OLA_MS = +(process.env.OLA_MS || 61000);
async function creaConReintento(j) {
  for (let k = 0; k < 8; k++) {
    try { return await crea(j); }
    catch (e) { if (/429|frequen|too many|limit|fetch failed|ECONNRESET|ETIMEDOUT|socket/i.test(e.message) && k < 7) { await sleep(12000); continue; } throw e; }
  }
}
for (let i = 0; i < nuevos.length; i += OLA_N) {
  const ola = nuevos.slice(i, i + OLA_N); const t0 = Date.now();
  await Promise.all(ola.map(async j => { try { tasks[j.n] = { id: await creaConReintento(j), t: Date.now() }; console.log("creada", j.n); } catch (e) { console.error("ERROR crear", j.n, e.message); } }));
  guarda();
  if (i + OLA_N < nuevos.length) { const w = OLA_MS - (Date.now() - t0); if (w > 0) { console.log(`esperando ${Math.round(w / 1000)} s para la siguiente ola`); await sleep(w); } }
}
// 2) esperar y bajar
const vivos = new Set(pend.filter(j => tasks[j.n]).map(j => j.n)); const t0 = Date.now(); let cr = 0;
while (vivos.size && Date.now() - t0 < +(process.env.ESPERA_MIN || 40) * 60000) {
  for (const n of [...vivos]) {
    const d = (await (await fetch(`${BASE}/recordInfo?taskId=${tasks[n].id}`, { headers: { Authorization: `Bearer ${KEY}` } })).json())?.data ?? {};
    if (d.state === "success") {
      const u = JSON.parse(d.resultJson || "{}")?.resultUrls?.[0];
      await pipeline(Readable.fromWeb((await fetch(u)).body), createWriteStream(`${OUT}/${n}.mp4`));
      cr += d.creditsConsumed || 0; tasks[n].credits = d.creditsConsumed; tasks[n].url = u; guarda();
      console.log("OK", n, d.creditsConsumed, "cr"); vivos.delete(n);
    } else if (d.state === "fail") { console.error("FAIL", n, d.failCode, d.failMsg); delete tasks[n]; guarda(); vivos.delete(n); }
  }
  if (vivos.size) await sleep(8000);
}
console.log("listo. créditos de esta corrida:", cr, "| pendientes:", [...vivos].join(" ") || "ninguno");
