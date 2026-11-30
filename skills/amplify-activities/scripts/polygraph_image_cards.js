// 폴리그래프 카드 16장을 그림(PNG) 카드로 넣기 (2026-11 검증)
// Graphing 카드 계산기는 점·라벨을 그리지 않았으므로, 글자가 필요한 카드는 그림으로 넣는다(references/polygraph.md).
// 쓰는 법:
//  1) 바꿀 폴리그래프 화면(또는 빈 폴리그래프(Graphing) 화면)을 썸네일 pointer 이벤트로 선택해 둔다(editor-automation.md 1절).
//  2) 편집기 탭에 파일 칸을 만든다:
//     const i=document.createElement('input'); i.type='file'; i.multiple=true; i.id='__up';
//     i.style.cssText='position:fixed;top:0;left:0;z-index:99999'; document.body.appendChild(i);
//  3) find로 그 칸을 찾아 file_upload로 PNG 16장을 올린다(파일 이름 순서 = 카드 순서. 01~16처럼 번호를 붙인다).
//  4) 이 코드를 javascript_tool로 실행한다. 지금 화면 뒤에 그림 카드 화면이 붙는다. 결과를 확인한 뒤 옛 화면을 지운다.
//     옛 화면 JSON은 localStorage 'polygraph_backup_<시각>'에 남는다. 올린 그림 주소는 localStorage 'polygraph_urls'(재시도용).
//     45초 제한에 걸리면 같은 코드를 다시 실행한다(이미 올린 그림은 'polygraph_urls'에서 다시 씀).
// ALT: 카드 설명 16개(낭독기·대시보드가 이 글로 카드를 가리킴). 비워 두면 옛 카드 설명을 같은 번호에 그대로 쓴다.
(async () => {
  const ALT = [];   // 예: ['직각삼각형: 직각을 낀 두 변의 길이 3, 4, 빗변의 길이 x', ...]
  if (ALT.length && ALT.length !== 16) throw new Error('ALT는 비우거나 정확히 16개: 지금 ' + ALT.length);
  // 1) 대상 화면부터 확인·백업(업로드 전에)
  document.activeElement && document.activeElement.blur();
  const copyScreen = () => { const d = new DataTransfer();
    document.dispatchEvent(new ClipboardEvent('copy', { clipboardData: d, bubbles: true, cancelable: true }));
    return d.getData('vnd.desmos.ab.screen'); };
  const raw = copyScreen();
  if (!raw) throw new Error('화면이 선택되지 않음(썸네일을 pointer 이벤트로 누른 뒤 다시)');
  const S = JSON.parse(raw);
  const findPg = o => { let p = null; (function walk(x) { if (!x || typeof x !== 'object' || p) return; if (x.polygraph) { p = x.polygraph; return; } Object.values(x).forEach(walk); })(o); return p; };
  const p = findPg(S);
  if (!p) throw new Error('이 화면에 폴리그래프가 없음');
  if (!p.cards || !p.cards.length || !p.cards[0].calculatorState) throw new Error('틀로 쓸 카드가 없음(카드 작업 공간을 Graphing으로 한 번 열어 둘 것)');
  localStorage.setItem('polygraph_backup_' + Date.now(), raw);
  const oldAlt = p.cards.map(c => c.alt || '');
  if (!ALT.length && oldAlt.filter(Boolean).length < 16) console.warn('옛 카드 설명이 16개가 아님 — 빈 설명 카드가 생김');
  // 2) 그림 읽기·올리기(오류는 파일 이름과 함께 알림)
  const inp = document.getElementById('__up');
  if (!inp) throw new Error('파일 칸(#__up)이 없음');
  const files = [...inp.files].sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
  if (files.length !== 16) throw new Error('그림은 정확히 16장이어야 함: 지금 ' + files.length);
  const read = f => new Promise((res, rej) => { const x = new FileReader(); x.onload = () => res(x.result);
    x.onerror = () => rej(new Error('읽기 실패: ' + f.name)); x.onabort = () => rej(new Error('읽기 취소: ' + f.name)); x.readAsDataURL(f); });
  const size = (u, name) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res([im.width, im.height]);
    im.onerror = () => rej(new Error('그림 해석 실패: ' + name)); im.src = u; });
  const saved = JSON.parse(localStorage.getItem('polygraph_urls') || '{}');
  const urls = [], dims = [];
  for (const f of files) {
    const u = await read(f);
    dims.push(await size(u, f.name));
    const key = f.name + ':' + f.size;
    if (saved[key]) { urls.push(saved[key]); continue; }
    const r = await fetch('/s3/uploadDataUrl', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: u, keyPrefix: 'activitybuilder/' }), credentials: 'include' });
    const url = (await r.text()).trim();
    if (!r.ok || !url.startsWith('https://')) throw new Error('올리기 실패(' + r.status + '): ' + f.name + ' — 401·403이면 editor-automation.md 5절처럼 헤더를 잡아 쓴다');
    saved[key] = url; localStorage.setItem('polygraph_urls', JSON.stringify(saved));
    urls.push(url);
  }
  // 3) 카드 만들기: 긴 변 10, 정사각형 보기 안에 그림 전체가 들어가게
  const base = p.cards[0].calculatorState;
  const VIEW = { xmin: -0.3, xmax: 10.3, ymin: -0.3, ymax: 10.3 };
  p.cards = urls.map((u, i) => {
    const cs = JSON.parse(JSON.stringify(base)); delete cs.randomSeed;
    const [w, h] = dims[i]; const k = 10 / Math.max(w, h);
    cs.expressions = { list: [{ type: 'image', id: 'img1', image_url: u, name: 'card' + (i + 1),
      width: String(+(w * k).toFixed(3)), height: String(+(h * k).toFixed(3)), center: '\\left(5,5\\right)' }] };
    cs.graph = cs.graph || {};
    cs.graph.viewport = VIEW;
    cs.graph.__v12ViewportLatexStash = Object.fromEntries(Object.entries(VIEW).map(([a, b]) => [a, String(b)]));
    cs.graph.showGrid = false; cs.graph.showXAxis = false; cs.graph.showYAxis = false;
    return { id: 's-' + (i + 1), type: 'graph', calculatorState: cs, alt: ALT.length ? ALT[i] : (oldAlt[i] || '') };
  });
  p.incompleteCards = false;
  const dt = new DataTransfer();
  dt.setData('vnd.desmos.ab.screen', JSON.stringify(S));
  document.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true }));
  // 4) 붙은 화면을 다시 복사해 확인(붙여 넣은 화면이 선택된 상태가 된다)
  await new Promise(r => setTimeout(r, 1500));
  const after = copyScreen();
  const p2 = after ? findPg(JSON.parse(after)) : null;
  const got = p2 ? p2.cards.map(c => ((c.calculatorState.expressions || {}).list || [])[0]).map(e => e && e.image_url) : [];
  const ok = got.length === 16 && got.every((u, i) => u === urls[i]);
  inp.remove();
  return ok ? '그림 카드 16장 붙여넣고 확인함' : '붙여넣기는 보냈지만 확인 실패 — 화면 목록을 보고 새 화면을 선택해 다시 확인할 것';
})();
