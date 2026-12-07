// Amplify 편집기 탭에서 javascript_tool로 넣어 쓰는 함수 모음 (파일 자체는 기록·복사용).
// 순서: (1) __ensureInput() → find로 'claude scene upload' 파일 입력 ref → file_upload로 장면 PNG 전부(10MB 미만씩)
//       (2) await __uploadAll(key)  → /s3/uploadDataUrl로 원본 해상도 업로드, localStorage[key] = {파일이름: 주소}
//       (3) 첫 화면 썸네일을 실제 클릭(computer)해 화면 목록에 포커스 → await __pasteRange(key, 0, 10) … (45초 제한: 한 번에 10장 안팎)
//       새 액티비티의 빈 1번 화면에 처음 paste하면 그 자리가 채워진다(화면 수가 안 늘어도 정상).
// 화면 = 한 단 + 그림판(sketch) 하나, 배경 = 장면 그림, 16:9, 제목 없음.
window.__ensureInput = () => {
  let inp = document.getElementById('__claude_scene_input');
  if (!inp) {
    inp = document.createElement('input'); inp.type = 'file'; inp.multiple = true; inp.id = '__claude_scene_input';
    inp.setAttribute('aria-label', 'claude scene upload');
    inp.style.cssText = 'position:fixed;left:-9999px;top:0;width:10px;height:10px'; // 화면 밖(왼쪽 위에 두면 클릭이 걸려 OS '열기' 창이 뜸)
    document.body.appendChild(inp);
  }
  return 'ok';
};
window.__uploadAll = async (key) => {
  const files = [...document.getElementById('__claude_scene_input').files];
  const toData = f => new Promise(r => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(f); });
  const res = JSON.parse(localStorage.getItem(key) || '{}'); let bad = 0;
  for (const f of files) {
    if (res[f.name]) continue;
    const resp = await fetch('/s3/uploadDataUrl', { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url: await toData(f), keyPrefix: 'activitybuilder/' }) });
    const t = (await resp.text()).trim().replace(/"/g, '');
    if (resp.status === 200 && t.startsWith('https://uploads.desmos.com/')) res[f.name] = t; else bad++;
  }
  localStorage.setItem(key, JSON.stringify(res));
  return `uploaded ${Object.keys(res).length}, failed ${bad}`;
};
window.__mkScreen = (img) => ({ version: 3, stepConfig: { version: 1, steps: [{ type: 'two-column', id: crypto.randomUUID(), teacherTips: {}, root: { linearlayout: { mainType: 'columns', components: [{ linearlayout: { mainType: 'rows', components: [{ sketch: { version: 2, background: { type: 'image', img }, enabledTools: { points: false, line: true, pencil: true, math: true, text: true }, isColorPickerEnabled: true, isClearEnabled: true, isEraserEnabled: true, aspectRatio: '16:9', id: crypto.randomUUID() } }] } }] } } }] }, licenses: [], retailAssetIds: [], copyType: 'screen' });
window.__pasteRange = async (key, from, to) => {
  const urls = JSON.parse(localStorage.getItem(key)); const names = Object.keys(urls).sort();
  const log = [];
  for (let i = from; i < Math.min(to, names.length); i++) {
    document.activeElement && document.activeElement.blur();
    const dt = new DataTransfer(); dt.setData('vnd.desmos.ab.screen', JSON.stringify(window.__mkScreen(urls[names[i]])));
    document.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true }));
    await new Promise(r => setTimeout(r, 2800));
    log.push(`${i + 1}/${names.length} ${names[i]} screens=${document.querySelectorAll('[role=option]').length}`);
  }
  return log.join('\n');
};

// ── 로컬 서버(scripts/serve_scenes.mjs, 127.0.0.1:8765)에서 장면을 읽어 업로드 (file_upload 없이) ──
// 편집기 localStorage['__ampcode']에 위 함수들 + 아래 함수를 문자열로 저장해 두고, 새 편집기마다 eval(localStorage.getItem('__ampcode')).
window.__uploadLocal = async (dir, key) => { const base='http://127.0.0.1:8765'; const names = await (await fetch(base+'/list?dir='+encodeURIComponent(dir))).json(); const res = JSON.parse(localStorage.getItem(key) || '{}'); let bad = 0; const toData = b => new Promise(r => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(b); }); for (const n of names) { if (res[n]) continue; const blob = await (await fetch(base+'/file?p='+encodeURIComponent(dir+'/'+n))).blob(); const resp = await fetch('/s3/uploadDataUrl', { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url: await toData(new Blob([blob],{type:'image/png'})), keyPrefix: 'activitybuilder/' }) }); const t = (await resp.text()).trim().split(String.fromCharCode(34)).join(''); if (resp.status === 200 && t.startsWith('https://uploads.desmos.com/')) res[n] = t; else bad++; } localStorage.setItem(key, JSON.stringify(res)); return 'local uploaded ' + Object.keys(res).length + '/' + names.length + ', failed ' + bad; };
