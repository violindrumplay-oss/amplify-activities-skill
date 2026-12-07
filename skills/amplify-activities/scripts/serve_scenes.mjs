// 장면 PNG를 Amplify 편집기 탭에서 fetch로 읽게 해 주는 로컬 서버 (localhost 전용)
// node serve_scenes.mjs [port] [루트폴더=work]  →  GET /list?dir=<루트 아래 상대 폴더>(PNG 이름, 사전순)  ,  GET /file?p=<루트 아래 상대 경로>
// 127.0.0.1에만 열고, 루트 밖 경로는 403. 작업이 끝나면 끈다.
import http from "http"; import fs from "fs"; import path from "path";
const root = path.resolve(process.argv[3] || "work"); const port = +process.argv[2] || 8765;
const H = { "Access-Control-Allow-Origin": "https://classroom.amplify.com", "Access-Control-Allow-Private-Network": "true", "Access-Control-Allow-Headers": "*" };
http.createServer((req, res) => {
  if (req.method === "OPTIONS") { res.writeHead(204, H); return res.end(); }
  const u = new URL(req.url, "http://x"); const rel = u.searchParams.get("dir") ?? u.searchParams.get("p") ?? "";
  const f = path.resolve(root, rel); if (!f.startsWith(root)) { res.writeHead(403, H); return res.end(); }
  try {
    if (u.pathname === "/list") { const names = fs.readdirSync(f).filter(n => n.endsWith(".png")).sort(); res.writeHead(200, { ...H, "Content-Type": "application/json" }); return res.end(JSON.stringify(names)); }
    if (u.pathname === "/file") { res.writeHead(200, { ...H, "Content-Type": "image/png" }); return res.end(fs.readFileSync(f)); }
  } catch (e) { res.writeHead(404, H); return res.end(String(e)); }
  res.writeHead(404, H); res.end();
}).listen(port, "127.0.0.1", () => console.log("serving", root, "on", port));
