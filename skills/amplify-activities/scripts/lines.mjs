// 쪽의 글줄·그림 위치 뽑기: node lines.mjs <pdf> <refPx> <page...>
// 좌표는 쪽 폭을 refPx(보통 1270 = 150dpi)로 본 픽셀. 장면 범위(rect)를 잡을 때 글자가 잘리지 않게 확인하는 용도.
import * as mupdf from "mupdf"; import fs from "fs";
const [file, refArg, ...specs] = process.argv.slice(2);
const doc = mupdf.Document.openDocument(fs.readFileSync(file), "application/pdf");
const pages = specs.flatMap(s => { const [a, b] = s.split("-").map(Number); return b ? Array.from({ length: b - a + 1 }, (_, i) => a + i) : [a]; });
for (const p of pages) {
  const page = doc.loadPage(p - 1); const k = (+refArg || 1270) / page.getBounds()[2];
  const st = JSON.parse(page.toStructuredText("preserve-images").asJSON());
  console.log(`=== p${p}`);
  const rows = [];
  for (const b of st.blocks) {
    const bb = b.bbox; const r = [bb.x, bb.y, bb.x + bb.w, bb.y + bb.h].map(v => Math.round(v * k));
    if (b.type === "image") { rows.push([r[1], `IMG  [${r}]`]); continue; }
    for (const l of b.lines || []) { const lb = l.bbox; const lr = [lb.x, lb.y, lb.x + lb.w, lb.y + lb.h].map(v => Math.round(v * k)); rows.push([lr[1], `TXT  [${lr}] ${(l.text || "").slice(0, 60)}`]); }
  }
  rows.sort((a, b) => a[0] - b[0]).forEach(r => console.log(r[1]));
}
