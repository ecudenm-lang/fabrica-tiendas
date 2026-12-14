/**
 * kf_gpt25.mjs — keyframes con GPT Image 2.5 (Flare) en kie.ai, 1K por defecto.
 *   node kf_gpt25.mjs <tomas.json> [1K|2K]
 * tomas.json: [ { "n":"villano", "prompt":"…", "refs":["ruta local o url", …] | null, "ar":"9:16" } ]
 * Con refs -> gpt-image-2-5-flare-image-to-image (input_urls); sin refs -> …-text-to-image.
 * Salida: kf_<n>.png + kf_<n>.json (credits). Resumible: salta los kf_<n>.png que ya existen.
 */
import { createWriteStream, readFileSync, writeFileSync, existsSync } from "fs";
import { Readable } from "stream";
import { pipeline } from "stream/promises";
import { basename } from "path";
const KEY = process.env.KIE_API_KEY; const BASE = "https://api.kie.ai/api/v1/jobs";
const sleep = ms => new Promise(r => setTimeout(r, ms));
const [,, file, RES = "1K"] = process.argv;
const tomas = JSON.parse(readFileSync(file, "utf8"));
const cache = {};
async function hostea(ruta) {
  if (/^https?:\/\//.test(ruta)) return ruta;
  if (cache[ruta]) return cache[ruta];
  const b64 = readFileSync(ruta).toString("base64");
  const ext = /\.jpe?g$/i.test(ruta) ? "jpeg" : "png";
  const r = await fetch("https://kieai.redpandaai.co/api/file-base64-upload", { method: "POST",
    headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ base64Data: `data:image/${ext};base64,${b64}`, uploadPath: "vp_mrk", fileName: basename(ruta) }) });
  const j = await r.json(); const url = j?.data?.downloadUrl || j?.data?.fileUrl;
  if (!url) throw new Error("upload fallo " + JSON.stringify(j).slice(0, 300));
  cache[ruta] = url; return url;
}
async function una(t) {
  const out = `kf_${t.n}.png`; if (existsSync(out)) { console.log("skip", out); return; }
  const refs = t.refs ? await Promise.all(t.refs.map(hostea)) : null;
  const model = refs ? "gpt-image-2-5-flare-image-to-image" : "gpt-image-2-5-flare-text-to-image";
  const input = { prompt: t.prompt, aspect_ratio: ejemplo.com || "9:16", resolution: RES }; if (refs) input.input_urls = refs;
  const r = await fetch(`${BASE}/createTask`, { method: "POST", headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" }, body: JSON.stringify({ model, input }) });
  const j = await r.json(); const taskId = j?.data?.taskId; if (!taskId) { console.error(t.n, "no taskId", JSON.stringify(j).slice(0, 300)); return; }
  const t0 = Date.now();
  while (Date.now() - t0 < 600000) {
    const d = (await (await fetch(`${BASE}/recordInfo?taskId=${taskId}`, { headers: { Authorization: `Bearer ${KEY}` } })).json())?.data ?? {};
    if (d.state === "success") {
      const url = JSON.parse(d.resultJson || "{}")?.resultUrls?.[0];
      await pipeline(Readable.fromWeb((await fetch(url)).body), createWriteStream(out));
      writeFileSync(out.replace(/\.png$/, ".json"), JSON.stringify({ taskId, url, model, credits: d.creditsConsumed, costTime: d.costTime, prompt: t.prompt, refs }, null, 1));
      console.log("OK", out, "credits", d.creditsConsumed, Math.round((Date.now() - t0) / 1000) + "s"); return;
    }
    if (d.state === "fail") { console.error("FAIL", t.n, d.failCode, d.failMsg); return; }
    await sleep(4000);
  }
  console.error("timeout", t.n);
}
await Promise.all(tomas.map(una));
