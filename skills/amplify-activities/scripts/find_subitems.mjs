// 소문항 표시(⑴⑵…, (1)(2)…)가 2개 이상 든 장면 찾기: node scripts/find_subitems.mjs work/<과목> [...]
import * as mupdf from "mupdf"; import fs from "fs"; import path from "path";
const RX = /[⑴⑵⑶⑷⑸⑹]|\(\s*[1-6]\s*\)/g;
const res = []; const DOCS = {}, LC = {};
for (const dir of process.argv.slice(2)) {
  for (const f of (fs.existsSync(path.join(dir, "scenes.json")) ? [""] : fs.readdirSync(dir))) {
    const sj = path.join(dir, f, "scenes.json"); if (!fs.existsSync(sj)) continue;
    const spec = JSON.parse(fs.readFileSync(sj, "utf8"));
    const doc = DOCS[spec.pdf] ??= mupdf.Document.openDocument(fs.readFileSync(spec.pdf), "application/pdf");
    const cache = LC[spec.pdf + spec.refPx] ??= {};
    const linesOf = p => cache[p] ??= (() => { const pg = doc.loadPage(p - 1); const k = spec.refPx / pg.getBounds()[2];
      const stx = pg.toStructuredText("preserve-images"); const st = JSON.parse(stx.asJSON()); stx.destroy?.(); pg.destroy?.(); const L = [];
      for (const b of st.blocks) for (const l of b.lines || []) { const bb = l.bbox; L.push({ r: [bb.x, bb.y, bb.x + bb.w, bb.y + bb.h].map(v => v * k), t: l.text || "" }); }
      return L; })();
    for (const sc of spec.scenes) {
      if (sc.layout === "split") continue;
      const parts = sc.parts || [{ page: sc.page, rect: sc.rect }];
      const marks = new Set();
      for (const pt of parts) for (const l of linesOf(pt.page)) {
        const [x0, y0, x1, y1] = l.r, [a, b, c, d] = pt.rect; const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
        if (cx < a || cx > c || cy < b || cy > d) continue;
        for (const m of l.t.match(RX) || []) marks.add(m.replace(/\s/g, "").replace(/[()]/g, "").replace(/[⑴⑵⑶⑷⑸⑹]/, ch => "⑴⑵⑶⑷⑸⑹".indexOf(ch) + 1));
      }
      if (marks.size >= 2) res.push(`${path.join(dir, f).split(path.sep).join("/")}	${sc.id}	${[...marks].sort().join("")}`);
    }
  }
}
console.log(res.join("\n")); console.error("count", res.length);
