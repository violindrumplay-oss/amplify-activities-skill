// 썸네일: PDF 쪽의 한 부분을 정사각형 흰 캔버스 가운데에 놓는다.
// node thumb.mjs <pdf> <page> <x0> <y0> <x1> <y1> <size> <out.png>   (좌표는 쪽 폭 1270px 기준)
import * as mupdf from "mupdf"; import fs from "fs"; import { PNG } from "pngjs";
const [file, p, x0, y0, x1, y1, sizeArg, out] = process.argv.slice(2);
const doc = mupdf.Document.openDocument(fs.readFileSync(file), "application/pdf"); const page = doc.loadPage(+p - 1);
const k = page.getBounds()[2] / 1270; const r = [x0, y0, x1, y1].map(v => +v * k); const S = +sizeArg || 800; const pad = S * 0.06;
const s = Math.min((S - 2 * pad) / (r[2] - r[0]), (S - 2 * pad) / (r[3] - r[1]));
const bbox = [Math.floor(r[0] * s), Math.floor(r[1] * s), Math.ceil(r[2] * s), Math.ceil(r[3] * s)];
const pix = new mupdf.Pixmap(mupdf.ColorSpace.DeviceRGB, bbox, false); pix.clear(255);
const dev = new mupdf.DrawDevice(mupdf.Matrix.scale(s, s), pix); page.run(dev, mupdf.Matrix.identity); dev.close();
const img = PNG.sync.read(Buffer.from(pix.asPNG())); const c = new PNG({ width: S, height: S }); c.data.fill(255);
const ox = Math.round((S - img.width) / 2), oy = Math.round((S - img.height) / 2);
for (let y = 0; y < img.height; y++) for (let x = 0; x < img.width; x++) { const si = (y * img.width + x) * 4, di = ((y + oy) * S + x + ox) * 4; c.data[di] = img.data[si]; c.data[di + 1] = img.data[si + 1]; c.data[di + 2] = img.data[si + 2]; }
fs.writeFileSync(out, PNG.sync.write(c)); console.log(out, S, img.width + "x" + img.height);
