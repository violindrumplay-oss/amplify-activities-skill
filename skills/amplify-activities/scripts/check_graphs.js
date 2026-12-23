// 액티비티 속 그래프의 식을 진짜 데스모스 계산기에 넣어 오류 난 식을 찾는다. 읽기만 하고 저장하지 않는다.
// 쓰는 법: classroom.amplify.com/activity/<아무 id> 탭(계산기가 이미 실려 있음)에서 이 글을 실행한 뒤
//   const r = await __graphErr(['<액티비티 id 24자>' 또는 '<serve_scenes.mjs 루트 아래 steps.json 경로>', …]); JSON.stringify([r, __graphCnt, __graphWant])
//   → {키: [[화면, 그래프, 식, 오류 글], …]}. __graphCnt(읽은 식)와 __graphWant(있는 식)가 같아야 다 본 것
// 먼저 틀린 식(y=x\left\{x\ne 0\right\})이 든 파일로 잡히는지 본다. 못 잡는 것은 references/gotchas.md 8절
window.__graphErr = async keys => {
  const out = {}; window.__graphCnt = 0; window.__graphWant = 0; let n = 0;
  const graphs = o => !o || typeof o !== 'object' ? [] : Object.entries(o).flatMap(([k, v]) => [...(k === 'input/graph' && v ? [v] : []), ...graphs(v)]);
  const div = document.createElement('div'); div.style.cssText = 'width:300px;height:300px;position:fixed;left:-2000px;top:0'; document.body.append(div);
  const calc = Desmos.GraphingCalculator(div, {expressions: false});
  for (const k of keys) {
    out[k] = [];
    const steps = /^[0-9a-f]{24}$/.test(k)
      ? (await (await fetch('/activity/' + k, {headers: {accept: 'application/json'}, cache: 'no-store'})).json()).content.steps
      : await (await fetch('http://127.0.0.1:8765/file?p=' + encodeURIComponent(k) + '&v=' + Date.now())).json();
    for (let i = 0; i < steps.length; i++) for (const g of graphs(steps[i])) {
      const c = typeof g.calculatorState === 'string' ? JSON.parse(g.calculatorState) : g.calculatorState;
      if (!c?.expressions?.list?.length) continue;
      try {
        // 끝 표시 식(zz…)이 분석될 때까지 기다림. 앞 그래프의 결과를 읽는 일도 막음
        const z = 'zz' + (++n), t = Date.now();
        calc.setState({...c, expressions: {...c.expressions, list: [...c.expressions.list, {type: 'expression', id: z, latex: n + '+1', hidden: true}]}});
        while (!calc.expressionAnalysis[z]) { if (Date.now() - t > 15000) throw '시간 넘김'; await new Promise(r => setTimeout(r, 10)); }
        for (const e of c.expressions.list) { if (e.type === 'expression' && e.latex) window.__graphWant++; const a = calc.expressionAnalysis[e.id]; if (a) window.__graphCnt++; if (a?.isError) out[k].push([i + 1, g.alias, e.latex, a.errorMessage]); }
      } catch (x) { out[k].push([i + 1, g.alias, '못 봄 ' + x]); }
    }
  }
  calc.destroy(); div.remove();
  return out;
};
