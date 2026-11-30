// Amplify(Desmos) 액티비티 편집기 자동화 도우미.
// Claude in Chrome의 javascript_tool로 편집 페이지에 한 번 주입한 뒤 사용한다.
// 새 탭을 열거나 새로고침하면 다시 주입해야 한다.
//
// 사용 전: window.__CL = { "note1": "...CL...", ... } 와 window.__G = { "g1": "...수식..." } 를 먼저 넣는다.
// 한 번의 javascript_tool 호출은 45초 제한이 있으므로 __apply는 2~3개씩 끊어서 호출한다.

window.__sleep = ms => new Promise(r => setTimeout(r, ms));

// 현재 화면의 컴포넌트 이름 목록(위→아래). 순서 확인용.
window.__names = () => [...document.querySelectorAll('input')]
  .map(i => i.value || ('[' + i.placeholder + ']'))
  .filter(v => v !== '[확인]').join(' | ');

// 열려 있는 CL 편집기(CodeMirror 5)에 코드 넣기
window.__set = (k) => {
  const cm = document.querySelector('.CodeMirror').CodeMirror;
  cm.setValue(window.__CL[k]);
  return cm.getValue() === window.__CL[k] ? 'OK ' + k : 'MISMATCH ' + k;
};

// 편집기 오류 메시지 목록
window.__lint = () => {
  const cm = document.querySelector('.CodeMirror').CodeMirror;
  return JSON.stringify((cm.state.lint && cm.state.lint.marked || []).map(m => m.__annotation && m.__annotation.message));
};

// [완료] 버튼은 <span class="done-btn">이라 .click()만으로는 안 눌린다 → 포인터 이벤트를 모두 보낸다.
// (이게 안 눌린 채로 다른 컴포넌트 스크립트를 열면 편집 창이 조용히 바뀌어 엉뚱한 곳에 코드가 들어간다.)
window.__clickDone = () => {
  const b = document.querySelector('.done-btn');
  if (!b) return false;
  const r = b.getBoundingClientRect();
  const o = {bubbles: true, cancelable: true, clientX: r.x + 5, clientY: r.y + 5, button: 0};
  for (const t of ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click'])
    b.dispatchEvent(new (t.startsWith('pointer') ? PointerEvent : MouseEvent)(t, o));
  return true;
};

// 이름으로 컴포넌트의 CL 편집기 열기
window.__openFor = (name) => {
  const inp = [...document.querySelectorAll('input')].find(i => i.value === name);
  let el = inp;
  for (let d = 0; d < 8 && el; d++) {
    el = el.parentElement;
    const btn = el && [...el.querySelectorAll('button')].find(b => (b.getAttribute('aria-label') || '').includes('스크립트'));
    if (btn) { btn.click(); return 'opened'; }
  }
  return 'no button';
};

// 지금 열린 편집기가 어느 컴포넌트 것인지 (화면 CL이면 'SCREEN')
window.__editorName = () => {
  const m = location.href.match(/script=(component|step)\//);
  if (!m) return null;
  if (m[1] === 'step') return 'SCREEN';
  const dlg = document.querySelector('.CodeMirror').closest('.modal, [role=dialog], .dcg-modal') || document;
  const inp = [...dlg.querySelectorAll('input')].find(i => i.value);
  return inp ? inp.value : '?';
};

// 컴포넌트 CL 넣기: 열기 → 이름 확인 → 넣기 → 오류 읽기 → 닫기
window.__apply = async (name, key) => {
  key = key || name;
  if (document.querySelector('.CodeMirror')) { window.__clickDone(); await __sleep(900); }
  if (document.querySelector('.CodeMirror')) return 'ABORT editor stuck open';
  if (window.__openFor(name) !== 'opened') return name + ': not found';
  await __sleep(1200);
  const en = window.__editorName();
  if (en !== name) { window.__clickDone(); return 'ABORT editor is ' + en + ' not ' + name; }
  const r = window.__set(key);
  await __sleep(1500);
  const l = window.__lint();
  window.__clickDone();
  await __sleep(900);
  return r + ' lint=' + l + ' closed=' + !document.querySelector('.CodeMirror');
};

// 이미 들어간 CL이 기대값과 같은지 확인 (편집기 이름도 같이 확인)
window.__verify = async (name) => {
  if (document.querySelector('.CodeMirror')) { window.__clickDone(); await __sleep(800); }
  if (window.__openFor(name) !== 'opened') return name + ': not found';
  await __sleep(1100);
  const en = window.__editorName();
  const ok = document.querySelector('.CodeMirror').CodeMirror.getValue() === window.__CL[name];
  const l = window.__lint();
  window.__clickDone(); await __sleep(800);
  return name + ' [editor=' + en + '] ' + (ok ? 'OK' : 'DIFF') + ' lint=' + l;
};

// 화면 CL: 왼쪽 위 </> 버튼으로 연 뒤 호출. URL에 script=step/이 있어야 화면 편집기다.
window.__screenApply = async (key) => {
  if (!location.href.includes('script=step/')) return 'ABORT not screen editor';
  const r = window.__set(key); await __sleep(1500);
  const l = window.__lint(); window.__clickDone(); await __sleep(900);
  return r + ' lint=' + l + ' closed=' + !document.querySelector('.CodeMirror');
};

// 그래프 편집기의 "첫 줄" 위치(스크린샷 좌표). 스크린샷 폭(px)을 넘겨준다.
window.__firstLinePos = (shotWidth) => {
  const it = document.querySelector('.dcg-expressionitem');
  const r = it.getBoundingClientRect(); const s = shotWidth / innerWidth;
  return JSON.stringify({x: Math.round((r.x + 100) * s), y: Math.round((r.y + r.height / 2) * s),
                         items: document.querySelectorAll('.dcg-expressionitem').length});
};

// 그래프 수식 블록을 클립보드에 넣기 (수식 입력칸에 포커스가 있고, 탭이 화면에 보여야 함)
window.__clipGraph = async (key) => {
  const el = document.activeElement;
  if (!(el.closest && el.closest('.dcg-expressionitem'))) return 'NO FOCUS (vis=' + document.visibilityState + ')';
  await Promise.race([navigator.clipboard.writeText(window.__G[key]),
                      new Promise((_, j) => setTimeout(() => j(new Error('clipboard timeout')), 5000))]);
  return 'ready';  // 다음 단계: 진짜 키 입력으로 ctrl+v
};

// 그래프의 한 줄만 고치기: 해당 줄 클릭 → ctrl+a(진짜 키) → 이 함수
window.__pasteLine = (n, latex) => {
  const el = document.activeElement;
  const item = el && el.closest && el.closest('.dcg-expressionitem');
  if (!item || !item.textContent.includes('수식 ' + n + ':'))
    return 'ABORT focus is ' + (item ? item.textContent.slice(0, 20) : el.tagName);
  el.dispatchEvent(new Event('paste', {bubbles: true}));
  el.value = latex;
  el.dispatchEvent(new Event('input', {bubbles: true}));
  return 'pasted line ' + n;
};

// 그래프 편집기 [+] 메뉴가 열린 상태에서 "티커" 항목의 스크린샷 좌표
window.__tickerPos = (shotWidth) => {
  const b = document.querySelector('.dcg-action-newticker');
  if (!b) return 'menu closed';
  const r = b.getBoundingClientRect(); const s = shotWidth / innerWidth;
  return JSON.stringify({x: Math.round((r.x + 20) * s), y: Math.round((r.y + r.height / 2) * s)});
};

// 포커스된 입력칸(수식 줄 또는 티커 Run 칸)이 있을 때 __G[key]를 클립보드에 넣기
window.__clip = async (key) => {
  const el = document.activeElement;
  if (el.tagName !== 'TEXTAREA') return 'NO FOCUS ' + el.tagName;
  await Promise.race([navigator.clipboard.writeText(window.__G[key]),
                      new Promise((_, j) => setTimeout(() => j(new Error('clipboard timeout')), 5000))]);
  return 'ready ' + key;
};

'helpers ready';
