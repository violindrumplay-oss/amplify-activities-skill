// 폴리그래프 카드 16장을 화면 JSON으로 한 번에 넣기 (2026-11-10 검증)
// 쓰는 법: 편집기에서 빈 폴리그래프(Graphing)가 든 화면을 선택하고 이 코드를 javascript_tool로 실행.
//         지금 화면 뒤에 카드가 채워진 새 화면이 붙는다. 옛 화면은 copy로 확인한 뒤 지운다.
// CARDS: [꼭짓점 목록, 카드 설명] 정확히 16개를 채워야 실행된다(아래는 2개만 예시). 카드 1·2는 성찰 질문에 나오는 짝이다.
// 카드 설명(alt)은 화면 낭독기가 읽으므로 좌표처럼 답이 드러나는 말 대신 보이는 모양을 적는다.
(async () => {
  const CARDS = [
    [[[0,0],[4,0],[0,3]], '직각삼각형, 직각이 왼쪽 아래'],
    [[[0,0],[4,0],[4,3]], '직각삼각형, 직각이 오른쪽 아래'],
    // … 16개까지
  ];
  if (CARDS.length !== 16) throw new Error('카드는 정확히 16장이어야 함: 지금 ' + CARDS.length);
  if (new Set(CARDS.map(c => JSON.stringify(c[0]))).size !== 16) throw new Error('겹치는 카드가 있음');
  const VIEW = {xmin: -1, ymin: -1, xmax: 7, ymax: 7};   // 모든 카드 같은 범위 → 크기 비교 가능
  document.activeElement && document.activeElement.blur();
  const d = new DataTransfer();
  document.dispatchEvent(new ClipboardEvent('copy', {clipboardData: d, bubbles: true, cancelable: true}));
  const S = JSON.parse(d.getData('vnd.desmos.ab.screen'));
  // 폴리그래프 컴포넌트 찾기(레이아웃 안 어디에 있든)
  let p = null;
  (function walk(o) { if (!o || typeof o !== 'object' || p) return;
    if (o.polygraph) { p = o.polygraph; return; } Object.values(o).forEach(walk); })(S);
  if (!p) throw new Error('이 화면에 폴리그래프가 없음');
  const base = p.cards[0].calculatorState;
  const pt = v => `\\left(${v[0]},${v[1]}\\right)`;
  p.cards = CARDS.map(([verts, alt], i) => {
    const cs = JSON.parse(JSON.stringify(base));
    delete cs.randomSeed;
    cs.graph.viewport = VIEW;
    cs.graph.__v12ViewportLatexStash = Object.fromEntries(Object.entries(VIEW).map(([k, v]) => [k, String(v)]));
    cs.graph.showXAxis = false; cs.graph.showYAxis = false;   // 격자만 남김
    cs.expressions = {list: [{type: 'expression', id: '1', color: '#2d70b3',
      latex: `\\operatorname{polygon}\\left(${verts.map(pt).join(',')}\\right)`, fillOpacity: '0.3', lineWidth: '4'}]};
    return {id: 's-' + (i + 1), type: 'graph', calculatorState: cs, alt};   // 카드 설명 = alt
  });
  p.incompleteCards = false;
  const dt = new DataTransfer();
  dt.setData('vnd.desmos.ab.screen', JSON.stringify(S));
  document.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}));
  return `카드 ${p.cards.length}장 붙여넣음`;
})();
