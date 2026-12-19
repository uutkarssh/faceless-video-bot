// Check stills: render frames of one reel from a single bundle.
//   node tools/stills.mjs FG-<slug> <outDir> <scale 0.4> [sec,sec,...]
// With no times: renders a still at 70% of every shot in the plan (the pre-render visual check).
// CHROME env optional; otherwise Remotion's own headless browser is used.
import { bundle } from "@remotion/bundler";
import { selectComposition, renderStill, openBrowser } from "@remotion/renderer";
import { getCompositions } from "@remotion/renderer";
import fs from "fs";
import path from "path";

const [, , id, outDir, scaleArg, secsArg] = process.argv;
const CHROME = process.env.CHROME;
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const browser = await openBrowser("chrome", CHROME ? { browserExecutable: CHROME } : { chromiumOptions: { gl: "swangle" } });
const composition = await selectComposition({ serveUrl, id, inputProps: {}, puppeteerInstance: browser });

let secs;
if (secsArg) {
  secs = secsArg.split(",").map(Number);
} else {
  const slug = id.replace(/^FG-/, ""); // reel folders keep their dashed slug (e.g. history-of-computers)
  const plan = JSON.parse(fs.readFileSync(path.resolve("src/reels", slug, "editPlan.json"), "utf8"));
  secs = plan.shots.map((s) => Math.round((s.start + (s.end - s.start) * 0.7) * 100) / 100);
}
const compositions = await getCompositions(serveUrl, { puppeteerInstance: browser });
console.log(`${compositions.length} composition(s); rendering ${secs.length} stills of ${id}`);

let n = 0;
for (const s of secs) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(s * composition.fps));
  const output = path.join(outDir, `f_${String(s.toFixed(2)).padStart(7, "0")}.jpg`);
  try {
    await renderStill({ composition, serveUrl, frame, output, scale: Number(scaleArg || 0.4), imageFormat: "jpeg", jpegQuality: 82, inputProps: {}, puppeteerInstance: browser });
    n += 1;
    process.stdout.write(".");
  } catch (e) {
    console.log(`\nFAIL ${s}s: ${String(e.message).split("\n")[0]}`);
  }
}
await browser.close({ silent: true });
fs.rmSync(serveUrl, { recursive: true, force: true }); // the bundle copies all of public/: delete it
console.log(`\n${n}/${secs.length} stills -> ${outDir}`);
