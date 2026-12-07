// 교과서 장면 그림 만들기: node scripts/scenes.mjs <scenes.json> <출력폴더> [장면id ...]
// scenes.json: { pdf, refPx(쪽 그림 폭 px, 좌표 기준. 150dpi 렌더링이면 1270), canvas:[W,H], margin, maxScale, scenes:[...] }
// 장면 꼴:
//   {id, page, rect:[x0,y0,x1,y1]}                       조각 하나
//   {id, parts:[{page, rect}, ...], layout:"stack"|"row", gap?}  조각 여럿을 위아래(stack) 또는 좌우(row)로 이어 붙임(같은 배율)
//   {id, layout:"split", dir:"h"|"v", head:[{page,rect}...], items:[[{page,rect}...], [...]], divider?:true}
//     소문항 떼어 놓기: head(발문)는 위에 걸쳐 두고, items는 h면 좌우 반쪽(왼쪽 위·오른쪽 위), v면 위아래 반쪽에 하나씩.
//     각 소문항 아래가 풀이 공간. divider면 반쪽 사이에 옅은 점선. 배율은 발문 폭·반쪽 폭·높이(위쪽 45%)·maxScale 중 최소.
//   선택: noimg:true(사진 빼고 그림), scaleOf:"다른 장면 id"(그 장면과 같은 배율), scale:숫자(배율 직접), maxScale:숫자(이 장면만 상한)
// 각 조각을 PDF에서 벡터로 바로 렌더링해(흐려지지 않게) 흰 W×H 캔버스 왼쪽 위에 붙인다. 아래·오른쪽 남는 자리는 풀이 공간.
// 배율 단위는 px/pt. 출력에 각 장면의 배율과 조각 크기를 적는다.
import * as mupdf from "mupdf"; import fs from "fs"; import path from "path"; import { PNG } from "pngjs";
const [specFile, outDir, ...only] = process.argv.slice(2);
const spec = JSON.parse(fs.readFileSync(specFile, "utf8"));
const doc = mupdf.Document.openDocument(fs.readFileSync(spec.pdf), "application/pdf");
const [W, H] = spec.canvas || [1920, 1080]; const M = spec.margin ?? 24; const GAP = 24;
fs.mkdirSync(outDir, { recursive: true });
const partsOf = sc => sc.parts || [{ page: sc.page, rect: sc.rect }];
const toPts = pt => { const pw = doc.loadPage(pt.page - 1).getBounds()[2]; const k = pw / spec.refPx; return pt.rect.map(v => v * k); };
const sizePts = sc => { // 이어 붙인 전체 크기(pt, gap은 px라 배율과 함께 따로 계산)
  const ps = partsOf(sc).map(toPts).map(([a, b, c, d]) => [c - a, d - b]);
  const lay = sc.layout || "stack"; const n = ps.length; const gap = (sc.gap ?? GAP) * (n - 1);
  return lay === "row" ? { w: ps.reduce((s, p) => s + p[0], 0), h: Math.max(...ps.map(p => p[1])), gw: gap, gh: 0 }
                       : { w: Math.max(...ps.map(p => p[0])), h: ps.reduce((s, p) => s + p[1], 0), gw: 0, gh: gap };
};
const grpPts = parts => { const ps = parts.map(toPts).map(([a, b, c, d]) => [c - a, d - b]); return { w: Math.max(0, ...ps.map(p => p[0])), h: ps.reduce((t, p) => t + p[1], 0), n: ps.length }; };
const splitScale = sc => {
  const hd = grpPts(sc.head || []), its = sc.items.map(grpPts); const iw = Math.max(...its.map(g => g.w)), ih = Math.max(...its.map(g => g.h));
  const gh = GAP * Math.max(0, hd.n - 1), gi = GAP * Math.max(0, ...its.map(g => g.n - 1)), gHI = hd.n ? GAP : 0;
  const lim = [sc.maxScale ?? spec.maxScale ?? 99];
  if (hd.n) lim.push((W - 2 * M) / hd.w);
  if ((sc.dir || "h") === "h") { lim.push((W / 2 - 2 * M) / iw); lim.push((H * 0.45 - M - gh - gHI - gi) / (hd.h + ih)); }
  else { lim.push((W - 2 * M) / iw); lim.push((H * 0.40 - M - gh - gHI - gi) / (hd.h + ih)); }
  return Math.min(...lim);
};
const byId = Object.fromEntries(spec.scenes.map(s => [s.id, s]));
const scaleOf = sc => {
  if (sc.scale) return sc.scale;
  if (sc.scaleOf) return scaleOf(byId[sc.scaleOf]);
  if (sc.layout === "split") return splitScale(sc);
  const { w, h, gw, gh } = sizePts(sc);
  return Math.min((W - 2 * M - gw) / w, (H - 2 * M - gh) / h, sc.maxScale ?? spec.maxScale ?? 99);
};
let NOIMG = false; // 장면에 noimg:true면 사진(이미지)을 빼고 그린다(사진이 글 뒤에 깔린 장면용)
const renderPart = (pt, s) => {
  const [x0, y0, x1, y1] = toPts(pt);
  const bbox = [Math.floor(x0 * s), Math.floor(y0 * s), Math.ceil(x1 * s), Math.ceil(y1 * s)];
  const pix = new mupdf.Pixmap(mupdf.ColorSpace.DeviceRGB, bbox, false); pix.clear(255);
  const draw = new mupdf.DrawDevice(mupdf.Matrix.scale(s, s), pix);
  if (NOIMG) { const MS = ["beginGroup","beginLayer","beginMask","beginTile","clipImageMask","clipPath","clipStrokePath","clipStrokeText","clipText","endGroup","endLayer","endMask","endTile","fillPath","fillShade","fillText","ignoreText","popClip","strokePath","strokeText"]; const cb = {}; for (const m of MS) cb[m] = (...a) => draw[m](...a); cb.fillImage = () => {}; cb.fillImageMask = () => {}; const dev = new mupdf.Device(cb); doc.loadPage(pt.page - 1).run(dev, mupdf.Matrix.identity); dev.close(); draw.close(); }
  else { doc.loadPage(pt.page - 1).run(draw, mupdf.Matrix.identity); draw.close(); }
  return PNG.sync.read(Buffer.from(pix.asPNG()));
};
const out = [];
for (const sc of spec.scenes) {
  if (only.length && !only.includes(sc.id)) continue;
  const s = scaleOf(sc); NOIMG = !!sc.noimg;
  const canvas = new PNG({ width: W, height: H }); canvas.data.fill(255);
  let ox = M, oy = M; const sizes = []; let overflow = false;
  const blit = (img, bx, by) => { for (let y = 0; y < img.height; y++) for (let x = 0; x < img.width; x++) {
      const X = x + bx, Y = y + by; if (X >= W || Y >= H) { overflow = true; continue; }
      const si = (y * img.width + x) * 4, di = (Y * W + X) * 4;
      canvas.data[di] = img.data[si]; canvas.data[di + 1] = img.data[si + 1]; canvas.data[di + 2] = img.data[si + 2]; canvas.data[di + 3] = 255;
    } };
  const dot = (X, Y) => { if (X < 0 || Y < 0 || X >= W || Y >= H) return; const di = (Y * W + X) * 4; canvas.data[di] = canvas.data[di + 1] = canvas.data[di + 2] = 190; };
  if (sc.layout === "split") {
    for (const pt of sc.head || []) { const img = renderPart(pt, s); sizes.push([img.width, img.height]); blit(img, M, oy); oy += img.height + GAP; }
    const top = oy; const h = (sc.dir || "h") === "h";
    sc.items.forEach((grp, i) => {
      let bx = h ? M + i * (W / 2) : M, by = h ? top : (i === 0 ? top : Math.round(top + (H - top) / 2));
      for (const pt of grp) { const img = renderPart(pt, s); sizes.push([img.width, img.height]); blit(img, Math.round(bx), by); by += img.height + GAP; }
    });
    if (sc.divider ?? true) {
      if (h) { for (let y = top; y < H - M; y++) if ((y >> 3) % 2 === 0) { dot(W / 2, y); dot(W / 2 + 1, y); } }
      else { const my = Math.round(top + (H - top) / 2) - GAP; for (let x = M; x < W - M; x++) if ((x >> 3) % 2 === 0) { dot(x, my); dot(x, my + 1); } }
    }
  } else for (const pt of partsOf(sc)) {
    const img = renderPart(pt, s); sizes.push([img.width, img.height]); blit(img, ox, oy);
    if ((sc.layout || "stack") === "row") ox += img.width + (sc.gap ?? GAP); else oy += img.height + (sc.gap ?? GAP);
  }
  const f = path.join(outDir, `${sc.id}.png`); fs.writeFileSync(f, PNG.sync.write(canvas));
  out.push(`${sc.id}  scale ${s.toFixed(2)}  parts ${sizes.map(z => z.join("x")).join(" + ")}${overflow ? "  !! 캔버스 밖으로 잘림" : ""}`);
}
console.log(out.join("\n"));
