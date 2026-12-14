/**
 * wan3.mjs — Wan 3.0 en kie (wan/3-0-video). Lee un job .json y descarga el mp4.
 *   node wan3.mjs <job.json>
 * job = { out, input: {prompt, first_frame_url?, reference_image_urls?, duration, resolution, aspect_ratio, audio} }
 * Las rutas locales en first_frame_url / reference_image_urls se suben a kie (file-base64-upload).
 */
import { createWriteStream, readFileSync, writeFileSync } from "fs";
import { Readable } from "stream";
import { pipeline } from "stream/promises";
import { basename } from "path";
const KEY = process.env.KIE_API_KEY;
if (!KEY) { console.error("Falta la variable de entorno KIE_API_KEY"); process.exit(1); }
const KIE_HOST = process.env.KIE_API_BASE || await (await import("node:dns/promises")).lookup("api.kie.ai").then(() => "https://api.kie.ai", () => "https://kieai.erweima.ai"); // 08-dic-2026: kie.ai fuera del registro .ai
const BASE = KIE_HOST + "/api/v1/jobs";
const sleep = ms => new Promise(r => setTimeout(r, ms));
const job = JSON.parse(readFileSync(process.argv[2], "utf8"));

async function hostea(ruta) {
  if (/^https?:\/\//.test(ruta)) return ruta;
  const b64 = readFileSync(ruta).toString("base64");
  const ext = /\.jpe?g$/i.test(ruta) ? "jpeg" : "png";
  const r = await fetch("https://kieai.redpandaai.co/api/file-base64-upload", { method: "POST",
    headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ base64Data: `data:image/${ext};base64,${b64}`, uploadPath: "fabrica", fileName: basename(ruta) }) });
  const j = await r.json();
  const url = j?.data?.downloadUrl || j?.data?.fileUrl || j?.downloadUrl;
  if (!url) { console.error("upload fallo", JSON.stringify(j).slice(0, 300)); process.exit(1); }
  return url;
}

const input = { ...job.input, nsfw_checker: false };
if (input.first_frame_url) input.first_frame_url = await hostea(input.first_frame_url);
if (input.reference_image_urls) input.reference_image_urls = await Promise.all(input.reference_image_urls.map(hostea));
const r = await fetch(`${BASE}/createTask`, { method: "POST",
  headers: { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" },
  body: JSON.stringify({ model: job.model || "wan/3-0-video", input }) });
const j = await r.json(); const taskId = j?.data?.taskId ?? j?.data?.task_id;
if (!taskId) { console.error("no taskId", JSON.stringify(j).slice(0, 500)); process.exit(1); }
console.log(job.out, "task:", taskId);
const t0 = Date.now();
while (Date.now() - t0 < 1800000) {
  const d = (await (await fetch(`${BASE}/recordInfo?taskId=${encodeURIComponent(taskId)}`, { headers: { Authorization: `Bearer ${KEY}` } })).json())?.data ?? {};
  if (d.state === "success") {
    const url = JSON.parse(d.resultJson || "{}")?.resultUrls?.[0];
    await pipeline(Readable.fromWeb((await fetch(url)).body), createWriteStream(job.out));
    writeFileSync(job.out + ".json", JSON.stringify({ taskId, url, credits: d.creditsConsumed, costTime: d.costTime, input }, null, 1));
    console.log("OK ->", job.out, "credits", d.creditsConsumed, "time", d.costTime); process.exit(0);
  }
  if (d.state === "fail") { console.error("FAIL", job.out, d.failCode, d.failMsg); process.exit(1); }
  await sleep(8000);
}
console.error("timeout", job.out); process.exit(1);
