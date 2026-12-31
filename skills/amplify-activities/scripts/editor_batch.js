// ⚠ 자기 활동에만 쓴다. 쓰기 전에 references/terms.md를 볼 것: 편집기 자동 조작은 Amplify 약관에서 분명히 허용된 일이 아니라 '확인 필요'이다
// 편집기에서 사람이 누르는 것을 대신한다. 화면의 단추와 붙여 넣기만 쓰고, 사이트가 속으로 쓰는 주소를 부르지 않는다
// 활동 a = {no:'번호', title:'제목', blurb:'소개 글(줄바꿈 = 문단, **묶음 제목**은 ■로)', steps:[화면 JSON…], publish:true}
// 쓰는 차례: 커스텀 액티비티 목록에서 await create(a) → 편집기가 열리면 이 파일을 다시 넣고 await build(a)
//           올린 활동 고치기: await sync(a) → 확인 → 발행. 결과가 STOP으로 시작하면 멈추고 화면을 본다
// 발행은 사용자가 맡겼을 때만 publish:true. 없으면 화면만 넣고 멈춘다
// 화면 JSON의 id는 "@"로 두면 새 id로 바뀐다. 한 묶음은 기다리는 시간의 합이 2분 반 안쪽으로(응답이 끊겨도 뒤에서 계속 돈다 → 끼어들지 말고 기다린 뒤 상태만 본다)
// key(): 화면 안의 글, 식, 스크립트, 이름표, 교사 팁을 모두 모아 견준다. Class Gallery도 된다(2026-12, 갤러리 15개). 화면 제목도 견준다. 슬라이더의 범위, 켬/끔(hidden), 색처럼 글이 아닌 값은 견주지 않는다
// same()이 "모두 같음"이어도 CL이 깨져 있을 수 있다 → warns()가 0인지 함께 본다. go()는 둘 다 맞을 때만 발행한다
// W, key, sel 같은 짧은 전역 이름을 쓴다 → 편집기 탭에서만 쓰고, 학생 화면을 시험하는 탭에는 넣지 않는다(student-testing.md 1절)
window.W = ms => new Promise(r => setTimeout(r, ms));
window.press = e => { const b = e.getBoundingClientRect(), o = { bubbles: true, cancelable: true, composed: true, button: 0, clientX: b.x + b.width / 2, clientY: b.y + b.height / 2, pointerId: 1, isPrimary: true, view: window }; for (const t of ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click']) e.dispatchEvent(new (t[0] === 'p' ? PointerEvent : MouseEvent)(t, o)); };
window.btn = t => [...document.querySelectorAll('button,[role=button]')].filter(b => b.innerText.trim() === t && b.offsetParent).pop();
window.until = async (f, ms = 15000) => { for (let i = 0; i < ms / 300; i++) { const v = f(); if (v) return v; await W(300); } throw Error('기다리다 멈춤 ' + f); };
window.esc = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
window.opts = () => [...document.querySelectorAll('[role=option]')];
window.ed = () => [...document.querySelectorAll('.ProseMirror[contenteditable=true]')].pop();
// 1. 커스텀 액티비티 목록에서: 새 액티비티 창을 열어 이름과 소개 글을 넣음
window.create = async a => {
  press(await until(() => btn('새 액티비티'))); const t = await until(() => document.querySelector('.editable-activity-title')); await W(700);
  t.focus(); Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(t, a.title);
  for (const n of ['input', 'change']) t.dispatchEvent(new Event(n, { bubbles: true }));
  const e = ed(); e.focus(); await W(200);
  const d = new DataTransfer(); d.setData('text/html', a.blurb.replace(/\*\*(.+?)\*\*/g, '■ $1').split('\n').map(l => '<p>' + esc(l) + '</p>').join('')); d.setData('text/plain', ' ');
  e.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); await W(700);
  const n = e.pmViewDesc.node.toJSON().content.length, want = a.blurb.split('\n').length;
  if (t.value !== a.title || n !== want) return 'STOP ' + t.value + ' ' + n + '/' + want;
  setTimeout(() => press(btn('새 액티비티 생성')), 100); return a.no + ' 만듦';
};
// 2. 편집기에서: 화면을 붙여 넣고 발행
window.cur = () => { if (document.activeElement) document.activeElement.blur(); const d = new DataTransfer(); document.dispatchEvent(new ClipboardEvent('copy', { clipboardData: d, bubbles: true, cancelable: true })); return JSON.parse(d.getData('vnd.desmos.ab.screen')).stepConfig.steps[0]; };
window.key = s => { const o = []; const w = (x, k) => { if (Array.isArray(x)) x.forEach(v => w(v, k)); else if (x && typeof x === 'object') Object.keys(x).sort().forEach(q => w(x[q], q)); else if (typeof x === 'string') { if (k === 'doc') w(JSON.parse(x), 'd'); else if (/^(script|latex|content|title|label|text|colorLatex|handlerLatex|dragMode|choiceLayout|pointStyle)$/.test(k) && x) o.push(k + ':' + x); else if (k === 'type' && x === 'strong') o.push('굵게'); } else if (/^(showPeerResponses|readonly|fullyEditable|authorSkipsResponse)$/.test(k) && x) o.push(k + ':1'); }; w({ title: s.title, r: s.root, p: s.teacherTips }, ''); return o.join('|'); };
window.build = async a => {
  await until(() => opts().length === 1); await W(1500); press(opts()[0]); await W(1000); let n = 0;
  for (const s0 of a.steps) {
    const s = JSON.parse(JSON.stringify(s0).replace(/"id":"@"/g, () => '"id":"' + crypto.randomUUID() + '"')); if (document.activeElement) document.activeElement.blur();
    const dt = new DataTransfer(); dt.setData('vnd.desmos.ab.screen', JSON.stringify({ version: 3, stepConfig: { version: 1, steps: [s] }, licenses: [], retailAssetIds: [], copyType: 'screen' }));
    document.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); n++; await W(2500);
    if (opts().length !== n) return 'STOP 화면 수 ' + opts().length;
  }
  const bad = []; for (let i = 0; i < n; i++) { press(opts()[i]); await W(1200); if (key(cur()) !== key(a.steps[i])) bad.push(i + 1); }
  if (bad.length) return 'STOP 다름 ' + bad; await W(1500); if (warns()) return 'STOP CL 경고 ' + warns();
  const id = location.pathname.match(/[0-9a-f]{24}/)[0]; if (!a.publish) return a.no + ' ' + id + ' ' + n + '화면 같음, 발행 안 함'; setTimeout(() => press(btn('발행')), 100); return a.no + ' ' + id + ' ' + n + '화면 같음, 발행';
};
// 3. 올린 활동의 화면 하나를 바꾸거나(q가 있으면 그 뒤에 넣고) 지움. 제목을 확인한 뒤에만
window.pasteScreen = async s0 => { const c = opts().length, s = JSON.parse(JSON.stringify(s0).replace(/"id":"@"/g, () => '"id":"' + crypto.randomUUID() + '"')); if (document.activeElement) document.activeElement.blur(); const dt = new DataTransfer(); dt.setData('vnd.desmos.ab.screen', JSON.stringify({ version: 3, stepConfig: { version: 1, steps: [s] }, licenses: [], retailAssetIds: [], copyType: 'screen' })); document.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); await W(3000); return opts().length === c + 1; };
window.sel = async n => { const e = opts()[n - 1]; e.scrollIntoView({ inline: 'center' }); await W(500); press(e); await W(1500); return cur(); };
window.repl = async (n, title, q) => {
  let s = await sel(n); if (s.title !== title) return 'STOP ' + s.title; if (q && !(await pasteScreen(q))) return 'STOP 붙여넣기';
  s = await sel(n); if (s.title !== title) return 'STOP2 ' + s.title; const c = opts().length, b = opts()[n - 1].getBoundingClientRect(), k = innerWidth / 1568;
  press(document.elementFromPoint(b.x + b.width - 9 * k, b.y + 8 * k)); await W(1200); const ok = btn('화면 삭제'); if (!ok) return 'STOP 지우기 창'; press(ok); await W(2200); return n + (opts().length === c - 1 ? ' 바뀜' : ' 이상함');
};
// 4. 편집기에서 활동 정보(소개 글)를 바꾸고 저장
window.setBlurb = async (title, blurb) => {
  const h = [...document.querySelectorAll('span,div,h1,button')].filter(e => e.children.length === 0 && e.textContent.trim() === title && e.getBoundingClientRect().y < 60 && e.offsetParent).pop(); if (!h) return 'STOP 제목'; press(h);
  await until(() => btn('저장'), 8000); await W(800); const e = ed(); e.focus(); const g = getSelection(), r = document.createRange(); r.selectNodeContents(e); g.removeAllRanges(); g.addRange(r); await W(250); document.execCommand('delete'); await W(250);
  const d = new DataTransfer(); d.setData('text/html', blurb.replace(/\*\*(.+?)\*\*/g, '■ $1').split('\n').map(l => '<p>' + esc(l) + '</p>').join('')); d.setData('text/plain', ' '); e.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); await W(800);
  const n = e.pmViewDesc.node.toJSON().content.length, w = blurb.split('\n').length; if (n !== w) return 'STOP 줄 수 ' + n + '/' + w; press(btn('저장')); await W(3500); return btn('저장') ? 'STOP 저장 안 됨' : '소개 글 ' + n + '줄';
};
window.same = async steps => { const bad = []; if (opts().length !== steps.length) return 'STOP 화면 수 ' + opts().length; for (let i = 0; i < steps.length; i++) if (key(await sel(i + 1)) !== key(steps[i])) bad.push(i + 1); return bad.length ? 'STOP 다름 ' + bad : '모두 같음'; };
// 5. 올린 활동을 새 steps에 맞춤: 다른 화면만 바꾸고 모자라면 뒤에 붙임. 줄이지는 않음. a.ch = [바꿀 화면 번호]를 주면 그 밖의 화면이 다를 때 멈춤
window.sync = async a => { if (document.title.trim() !== a.title) return 'STOP ' + document.title; const o = []; for (let i = 0; i < a.steps.length; i++) { if (i >= opts().length) { await sel(opts().length); o.push(await pasteScreen(a.steps[i]) ? i + 1 + ' 더함' : 'STOP 붙이기'); } else { const c = await sel(i + 1); if (key(c) !== key(a.steps[i])) { if (a.ch && !a.ch.includes(i + 1)) return 'STOP 바꿀 화면이 아닌데 다름 ' + (i + 1); o.push(await repl(i + 1, c.title, a.steps[i])); } } if (/STOP|이상/.test(o.join())) return o.join(); } if (a.bl) o.push(await setBlurb(a.title, a.blurb)); o.push(await same(a.steps)); return o.join(', '); };
// 6. 액티비티 정보에서 학생 화면의 계산기를 켬. kind: '사칙 연산' | '공학용' | '그래핑'
window.openInfo = async title => { const h = [...document.querySelectorAll('span,div,h1,button')].filter(e => e.children.length === 0 && e.textContent.trim() === title && e.getBoundingClientRect().y < 60 && e.offsetParent).pop(); if (!h) return false; press(h); await until(() => btn('저장'), 8000); await W(900); return true; };
window.calcOn = async (title, kind) => { if (!await openInfo(title)) return 'STOP 제목'; const lab = [...document.querySelectorAll('.calculator-disabled-setting')].pop(); if (!lab) return 'STOP 옵션'; if (!document.querySelector('.calculator-type-toggle')) { const cb = lab.closest('label,[role=checkbox],.dcg-checkbox') || lab.parentElement.parentElement; press(cb); await W(900); if (!document.querySelector('.calculator-type-toggle')) { cb.click(); await W(900); } } const k = [...document.querySelectorAll('.calculator-type-toggle .dcg-segmented-control-btn')].find(e => e.textContent.trim() === kind); if (!k) return 'STOP 종류'; press(k); await W(700); const on = document.querySelector('.calculator-type-toggle .dcg-selected'); if (!on || on.textContent.trim() !== kind) return 'STOP 안 바뀜 ' + (on && on.textContent); press(btn('저장')); await W(4000); return btn('저장') ? 'STOP 저장 안 됨' : kind + ' 켬'; };
// 6. 편집기가 CL 오류를 표시한 화면 수(화면 띠의 주황 세모). 0이 아니면 발행하지 않는다
window.warns = () => document.querySelectorAll('.miniscreen-warning').length;
// 7. 화면 안에서 돌게 하고 결과는 window.__res로 읽는다(javascript_tool의 45초 제한을 피함). 시작한 뒤 wait로 기다린다. 화면 하나에 10초쯤
window.bg = f => { window.__res = '도는 중'; f().then(r => window.__res = String(r), e => window.__res = 'ERR ' + e); return 1; };
window.delScreen = async (n, title) => { const s = await sel(n); if (s.title !== title) throw Error('제목 ' + s.title); const c = opts().length; if (n === 1) await sel(c); const b = opts()[n - 1].getBoundingClientRect(), k = innerWidth / 1568; press(document.elementFromPoint(b.x + b.width - 9 * k, b.y + 8 * k)); await W(1200); const ok = btn('화면 삭제'); if (!ok) throw Error('지우기 창'); press(ok); await W(2200); if (opts().length !== c - 1) throw Error('화면 수'); };
// 8. 1번이 Class Gallery인 활동을 통째로 새 판으로: 갤러리는 하나만 들어가므로 옛것을 먼저 지우고, 새 화면을 뒤에 붙인 다음, 남은 옛 화면을 앞에서 지운다
window.regalN = async a => { if (document.title.trim() !== a.title || opts().length !== a.steps.length || a.steps.length < 2) return 'STOP ' + document.title + opts().length; const n = a.steps.length, t = []; for (let i = 1; i <= n; i++) t.push((await sel(i)).title); await delScreen(1, t[0]); await sel(n - 1); for (const s of a.steps) if (!(await pasteScreen(s))) return 'STOP 붙이기'; for (let i = 1; i < n; i++) await delScreen(1, t[i]); return a.no + ' ' + await same(a.steps); };
// 9. 올리고 확인하고 발행까지(발행은 사용자가 맡겼을 때만). k: 'N' 갤러리까지 통째로, 'S' 다른 화면만, '' 견주기만, pub=false면 발행하지 않음
window.go = (a, k, pub) => bg(async () => { const r = k === 'N' ? await regalN(a) : k === 'S' ? await sync(a) : await same(a.steps); await W(2500); if (warns()) return 'STOP CL 경고 ' + warns() + ' / ' + r; if (/모두 같음$/.test(r) && pub) { await W(1000); setTimeout(() => press(btn('발행')), 300); } return r; });
// 10. 소개 글: setBlurb가 '기다리다 멈춤'이면 제목을 실제로 눌러 창을 연 뒤 이것을 쓴다. 이름도 그 창의 제목 칸에서 바꾼다
window.blurbOpen = async a => { const e = ed(); e.focus(); const g = getSelection(), r = document.createRange(); r.selectNodeContents(e); g.removeAllRanges(); g.addRange(r); await W(250); document.execCommand('delete'); await W(250); const d = new DataTransfer(); d.setData('text/html', a.blurb.replace(/\*\*(.+?)\*\*/g, '■ $1').split('\n').map(l => '<p>' + esc(l) + '</p>').join('')); d.setData('text/plain', ' '); e.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); await W(800); const n = e.pmViewDesc.node.toJSON().content.length, w = a.blurb.split('\n').length; if (n !== w) return 'STOP 줄 수 ' + n + '/' + w; press(btn('저장')); await W(3500); return btn('저장') ? 'STOP 저장 안 됨' : '소개 글 ' + n + '줄'; };
