// 짧은 표기 → Amplify 메모(exhibit/text) doc / 교사 팁(teacherTips) 문서
// 표기: 줄 하나 = 문단 하나(빈 줄 = 빈 문단), **굵게**, `LaTeX`(수식 → mq 노드), [글자](주소)(링크, 새 탭)
// 사용 예:
//   import { noteDoc, tipDoc, note } from './mkdoc.mjs';
//   const comp = note('🎯 **핵심 질문**\n`(a+b)^{2}`은 왜 그럴까?');   // {'exhibit/text': {...}}
//   step.teacherTips = { 'sample-responses': tipDoc('정답: `3`\n풀이: `f(2)=3`') };
// 검증: node scripts/mkdoc.mjs --selftest <폴더>  → 폴더 안 발행본 JSON(GET /activity/<id>)의 모든 메모 doc을 표기로 바꿨다가 되살려 같은지 확인
// mq 안에서 안 되는 LaTeX 명령(\circ, \cdots, \cap, \cup …)은 references/gotchas.md 2절 — 유니코드 글자로 쓴다.
import { randomUUID } from 'crypto';

function inline(line) {
  const out = []; const re = /\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)\)/g; let last = 0, m;
  const txt = (text, marks) => { if (!text) return; const n = { type: 'text', text }; if (marks) n.marks = marks; out.push(n); };
  while ((m = re.exec(line))) {
    txt(line.slice(last, m.index));
    if (m[1] !== undefined) { // 굵게 안에 수식이 섞이면 수식은 굵게 없이 넣는다
      for (const piece of m[1].split(/(`[^`]+`)/)) { if (!piece) continue; if (piece.startsWith('`')) out.push({ type: 'mq', content: [{ type: 'text', text: piece.slice(1, -1) }] }); else txt(piece, [{ type: 'strong' }]); }
    } else if (m[2] !== undefined) out.push({ type: 'mq', content: [{ type: 'text', text: m[2] }] });
    else txt(m[3], [{ type: 'link', attrs: { href: m[4], title: null, target: '_blank' } }]);
    last = re.lastIndex;
  }
  txt(line.slice(last));
  return out;
}
// 메모 doc: 문단마다 attrs.alignment 'left' (분석한 발행본 9,482문단 모두 이 꼴)
export function noteDoc(src) {
  return { type: 'doc', content: src.split('\n').map(l => { const c = inline(l); const p = { type: 'paragraph', attrs: { alignment: 'left' } }; if (c.length) p.content = c; return p; }) };
}
// 교사 팁 문서(teacher-moves / sample-responses / student-support): schemaKey document v3, 문단에 attrs 없음, 수식은 mq
export function tipDoc(src) {
  return { schemaKey: 'document', version: 3, content: { type: 'doc', content: src.split('\n').map(l => { const c = inline(l); const p = { type: 'paragraph' }; if (c.length) p.content = c; return p; }) } };
}
export function note(src, extra = {}) {
  return { 'exhibit/text': { text: '', background: { type: 'blank' }, noteType: 'note', id: randomUUID(), doc: JSON.stringify(noteDoc(src)), ...extra } };
}
// 거꾸로: doc → 표기 (분석·검증용)
export function toSrc(doc) {
  return (doc.content || []).map(p => (p.content || []).map(n => {
    if (n.type === 'mq') return '`' + n.content.map(c => c.text).join('') + '`';
    const mk = n.marks || []; const link = mk.find(x => x.type === 'link');
    if (link) return '[' + n.text + '](' + link.attrs.href + ')';
    if (mk.some(x => x.type === 'strong')) return '**' + n.text + '**';
    return n.text;
  }).join('')).join('\n');
}

if (process.argv[2] === '--selftest') {
  const fs = await import('fs'); const dir = process.argv[3] || 'json';
  let ok = 0, bad = 0, ex = [];
  const norm = d => JSON.stringify(d, (k, v) => (v && typeof v === "object" && !Array.isArray(v)) ? Object.fromEntries(Object.keys(v).sort().map(x => [x, v[x]])) : v);
  // 이웃한 같은 꼴(굵게+굵게) 글자 조각은 합쳐서 비교한다
  const merge = d => { for (const p of d.content || []) { const a = []; for (const n of p.content || []) { const prev = a[a.length - 1]; if (prev && prev.type === 'text' && n.type === 'text' && JSON.stringify(prev.marks || []) === JSON.stringify(n.marks || [])) prev.text += n.text; else a.push({ ...n }); } if (p.content) p.content = a; } return d; };
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.json'))) {
    const j = JSON.parse(fs.readFileSync(dir + '/' + f, 'utf8'));
    (function w(o) { if (!o || typeof o !== 'object') return; for (const [k, v] of Object.entries(o)) { if (k === 'exhibit/text' && !v.script) { const d = JSON.parse(v.doc); const back = noteDoc(toSrc(d)); if (norm(merge(d)) === norm(merge(back))) ok++; else { bad++; if (ex.length < 5) ex.push(f + ' ' + toSrc(d).slice(0, 120)); } } else w(v); } })(j);
  }
  console.log({ ok, bad, ex });
}
