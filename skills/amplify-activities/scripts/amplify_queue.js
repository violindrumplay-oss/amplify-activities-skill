// Amplify 액티비티를 편집기 클릭 없이 대기열로 만들고 발행한다 (2026-12-07 확인, 액티비티 약 560개 만들기·고치기).
// 쓰는 법 (classroom.amplify.com의 아무 페이지, 탭은 끝날 때까지 다른 곳으로 옮기지 않는다):
//   localStorage에 이 코드를 '__q'로, scripts/amplify_page.js 주입 코드를 '__ampcode'로 저장해 둔 뒤
//   eval(localStorage.getItem('__q'));
//   const list = await (await fetch('http://127.0.0.1:8765/file?p=' + encodeURIComponent('<과목>/_queue.json'))).json();
//   localStorage.setItem('__qlog', '[]'); __qrun(list, '<표지 썸네일 업로드 주소>');   // await 하지 않고 돌려 둔다
//   진행 확인: JSON.parse(localStorage.getItem('__qlog'))  ('OK 제목|ID|화면수|업로드 결과', 끝나면 'DONE')
// list = [{t: 제목, d: '<과목>/<폴더>/scenes', k: localStorage 키, id?: 기존 액티비티 ID(화면 갈아 끼우기, 이때 k는 새 키를 쓰고 thumb는 null)}]
// 공유: window.__qshare = true(링크) / false(비공개)로 정해 두면 저장할 때 바꾼다. 정하지 않으면 그대로(새로 만든 것은 비공개).
// 흐름: POST /activity/new → 숨긴 iframe으로 편집기 열기 → __uploadLocal → 한 장 붙여 save 본문(editToken·data) 잡기
//       → POST /activity/<id>/save {finish:true, data.steps 전체, data.thumb} → POST /activity/<id>/publish {}
window.__qrun = async (list, thumb) => {
  const log = (s) => { const a = JSON.parse(localStorage.getItem('__qlog') || '[]'); a.push(s); localStorage.setItem('__qlog', JSON.stringify(a)); };
  for (const it of list) {
    try {
      let id = it.id; // it.id가 있으면 새로 만들지 않고 그 액티비티의 화면 전체를 갈아 끼운다(썸네일·제목·공유 설정은 그대로)
      if (!id) { const r = await fetch('/activity/new', {method:'POST', credentials:'include', headers:{'Content-Type':'application/json'}, body: JSON.stringify({meta:{permissionToShare:false}, doc:{title: it.t, blurb:'', themeId:'default', disableFallbackAudio:false, customMetadata:{}, grades:[]}})}); id = (await r.json()).customId; }
      const fr = document.createElement('iframe'); fr.style.cssText = 'position:fixed;left:0;top:0;width:1600px;height:900px;opacity:0.01;z-index:-1'; fr.src = '/activity/' + id + '/edit?lang=ko'; document.body.appendChild(fr);
      await new Promise(res => fr.onload = res);
      const w = fr.contentWindow; let k = 0; while (!w.document.querySelector('[role=option]') && k < 60) { await new Promise(r => setTimeout(r, 500)); k++; }
      w.eval(localStorage.getItem('__ampcode'));
      w.__save = null; const X = w.XMLHttpRequest.prototype; const sv = X.send, op = X.open; X.open = function(m,u){ this.__u3 = String(u); return op.apply(this, arguments); }; X.send = function(b){ try { if (/\/save$/.test(this.__u3)) w.__save = JSON.parse(b); } catch(e){} return sv.apply(this, arguments); };
      const up = await w.__uploadLocal(it.d, it.k);
      const m = JSON.parse(localStorage.getItem(it.k)); const names = Object.keys(m).sort();
      await w.__pasteRange(it.k, 0, 1);
      let i = 0; while (!w.__save && i < 40) { await new Promise(r => setTimeout(r, 500)); i++; }
      if (!w.__save) { log('FAIL token ' + it.t + ' ' + id); fr.remove(); continue; }
      const s = w.__save; const steps = names.map(n => w.__mkScreen(m[n]).stepConfig.steps[0]);
      fr.remove(); await new Promise(r => setTimeout(r, 4000)); // 편집기를 닫을 때 나가는 마지막 저장이 먼저 끝나게 기다린 뒤 덮어쓴다
      const r1 = await fetch('/activity/' + id + '/save', {method:'POST', credentials:'include', headers:{'Content-Type':'application/json'}, body: JSON.stringify({finish: true, editToken: s.editToken, data: {...s.data, steps, thumb: thumb || s.data.thumb, ...(window.__qshare === undefined ? {} : {permissionToShare: window.__qshare})}})});
      const r2 = await fetch('/activity/' + id + '/publish', {method:'POST', credentials:'include', headers:{'Content-Type':'application/json'}, body: '{}'});
      log((r1.status === 200 && r2.status === 200 ? 'OK ' : 'ERR ' + r1.status + '/' + r2.status + ' ') + it.t + '|' + id + '|' + steps.length + '|' + up);
    } catch (e) { log('EXC ' + it.t + ' ' + e); }
  }
  log('DONE');
};

// ── 이미 있는 액티비티의 공유 설정만 바꾸기 (2026-12-07 확인, 약 400개) ──
// __srun(ids, share, mk): share = true(링크) / false(비공개). mk = 이 액티비티들에 쓰지 않은 아무 업로드 그림 주소(표식).
// 숨긴 편집기에 표식 화면을 한 장 붙여 save 본문(editToken·현재 초안 data)을 잡고, 표식 화면을 뺀 steps로 저장 → 발행.
// 기록은 localStorage '__slog'. 편집기를 닫은 뒤 4초 기다리는 까닭은 __qrun과 같다(늦게 온 편집기 저장이 덮어씀).
window.__srun = async (ids, share, mk) => {
  const log = (s) => { const a = JSON.parse(localStorage.getItem('__slog') || '[]'); a.push(s); localStorage.setItem('__slog', JSON.stringify(a)); };
  localStorage.setItem('__marker', JSON.stringify({'00.png': mk}));
  for (const id of ids) {
    try {
      const fr = document.createElement('iframe'); fr.style.cssText = 'position:fixed;left:0;top:0;width:1600px;height:900px;opacity:0.01;z-index:-1'; fr.src = '/activity/' + id + '/edit?lang=ko'; document.body.appendChild(fr);
      await new Promise(res => fr.onload = res);
      const w = fr.contentWindow; let k = 0; while (!w.document.querySelector('[role=option]') && k < 60) { await new Promise(r => setTimeout(r, 500)); k++; }
      w.eval(localStorage.getItem('__ampcode'));
      w.__save = null; const X = w.XMLHttpRequest.prototype; const sv = X.send, op = X.open; X.open = function(m,u){ this.__u3 = String(u); return op.apply(this, arguments); }; X.send = function(b){ try { if (/\/save$/.test(this.__u3)) w.__save = JSON.parse(b); } catch(e){} return sv.apply(this, arguments); };
      await w.__pasteRange('__marker', 0, 1);
      let i = 0; while (!w.__save && i < 40) { await new Promise(r => setTimeout(r, 500)); i++; }
      if (!w.__save) { log('FAIL token ' + id); fr.remove(); continue; }
      const s = w.__save; const steps = s.data.steps.filter(st => !JSON.stringify(st).includes(mk));
      fr.remove(); await new Promise(r => setTimeout(r, 4000));
      const r1 = await fetch('/activity/' + id + '/save', {method:'POST', credentials:'include', headers:{'Content-Type':'application/json'}, body: JSON.stringify({finish: true, editToken: s.editToken, data: {...s.data, steps, permissionToShare: share}})});
      const r2 = await fetch('/activity/' + id + '/publish', {method:'POST', credentials:'include', headers:{'Content-Type':'application/json'}, body: '{}'});
      log((r1.status === 200 && r2.status === 200 ? 'OK ' : 'ERR ' + r1.status + '/' + r2.status + ' ') + id + '|' + steps.length);
    } catch (e) { log('EXC ' + id + ' ' + e); }
  }
  log('DONE');
};
