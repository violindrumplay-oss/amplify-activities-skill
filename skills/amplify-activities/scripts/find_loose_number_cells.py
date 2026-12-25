# 채점하는 수 칸이 3x를 3, 0x를 0, y=3을 3으로 읽어 맞음이 될 수 있는 곳을 찾는다. steps.json을 읽기만 한다.
# 쓰는 법: python -X utf8 find_loose_number_cells.py <steps.json> … [--text]   (--text는 물음의 글도 보임)
# 까닭과 막는 식은 references/answer-checking.md 1절(만들어 주는 함수 answer_guards.py). 드물게만 나올 답(좌표·개수 칸)도 모두 걸리니 계수·기울기 칸부터 본다
# 잡는 것: correct가 (다른 칸·그래프의 number·단추의 capture를 거쳐서라도) 그 칸의 수를 읽는데
#   '수로 읽음'    그 칸을 막는 식이 활동 안에 없음. 3x도 통과
#   '한 곳'        simpleFunction(칸, "x").evaluateAt(1)처럼 한 곳의 값만 보고 수로 씀(26x가 26이 됨)
#   '0x가 남음'    x에 두 수를 넣어 비교하지만 다른 문자(u)로 읽는 줄이 없음
#   'y=수가 남음'  parseEquation으로 등식을 막지 않음
#   '✓만 샐 수 있음'  단추 쪽에는 막기가 있는데 correct가 지금 값을 막기 없이 읽음(확인한 뒤 3x로 고치면 ✓)
# k1 = simpleFunction(칸, "x")처럼 함수나 칸의 글자를 이름에 담아 쓴 막기도 따라간다(이름을 풀어 넣고 봄). x에 넣는 두 수는 1과 2가 아니어도 됨
# 못 잡는 것: 막는 식이 있어도 잘못 쓴 것, 부등식으로 채점하는 칸의 1/0, answerKey로 채점하는 칸, 정말 맞음이 나오는지(화면에서 봐야 함)
# 끝에 본 활동과 칸의 수를 찍는다. 칸이 0이면 '없음'이 아니라 '안 봄'일 수 있음
import json, os, re, sys

ANS = r'(\w+)\.(?:cellNumericValue\((\d+), ?(\d+)\)|numericValue\b|inlineMathNumericValue\("(\w+)"\))'
FN = r'simpleFunction\((\w+)\.(?:cellContent\((\d+), ?(\d+)\)|latex\b|inlineMathLatex\("(\w+)"\))((?:, ?"\w+")*)\)\.evaluateAt\(([^()]*)\)'

SINKS = {'content', 'initialLatex', 'placeholderLatex', 'suffix', 'prefix', 'label'}      # 이름이 아니라 싱크


def comps(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, dict) and v.get('alias') and k != 'attrs':
                yield k, v
            yield from comps(v)
    elif isinstance(o, list):
        for v in o:
            yield from comps(v)


def words(o):
    if isinstance(o, dict):
        if o.get('type') == 'text':
            yield o.get('text', '')
        for k, v in o.items():
            if k == 'doc' and isinstance(v, str):
                try:
                    yield from words(json.loads(v))
                    yield ' / '
                except ValueError:
                    pass
            elif k == 'content' and isinstance(v, str) and '$' not in v:
                yield v + ' '
            else:
                yield from words(v)
    elif isinstance(o, list):
        for v in o:
            yield from words(v)


def lines(sc):
    """{이름이나 싱크: 식}. 여러 줄 글은 앞줄에 붙임"""
    out, k = {}, None
    for l in (sc or '').split('\n'):
        m = re.match(r'(\w+(?:\([^()]*\))?)(?: = |: ?)(.*)', l)
        if m and not l.lstrip().startswith('#'):
            k = m[1].replace(' ', '')
            out[k] = m[2]
        elif k:
            out[k] += '\n' + l
    return out


REF = r'\w+\.(?:cellContent\(\d+, ?\d+\)|latex|inlineMathLatex\("\w+"\))'
KEEP = re.compile(rf'(?:{REF}|simpleFunction\({REF}(?:, ?"\w+")*\))')


def inline(d):
    """k1 = simpleFunction(칸, "x")나 c = tb.cellContent(1,2)처럼 함수나 칸의 글자를 담은 이름을 쓰는 자리에 풀어 넣고 정의는 뺌(글 안은 안 건드림)"""
    while True:
        k = next((k for k, v in d.items() if re.fullmatch(r'\w+', k) and k not in SINKS and KEEP.fullmatch(v.strip())), None)
        if k is None:
            return
        body = d.pop(k).strip()
        for q, v in d.items():
            d[q] = re.sub(rf'"[^"]*"|(?<![\w.]){k}\b(?!\()', lambda m: m[0] if m[0][0] == '"' else body, v)


def look(path):
    steps = json.load(open(path, encoding='utf8'))
    S, where, kind, comp = {}, {}, {}, {}
    for n, s in enumerate(steps, 1):
        for t, c in comps(s.get('root', {})):
            a = c['alias']
            S[a] = {k: re.sub(r'\bthis\b', a, v) for k, v in lines(c.get('script')).items()}
            where[a], kind[a], comp[a] = n, t, c
    for d in S.values():
        inline(d)
    text = '\n'.join(v for d in S.values() for v in d.values())
    key = lambda m: (m[1], m[2] or m[4] or '', m[3] or '')
    pts, free = {}, set()
    # 함수로 그래프에 넘겨 견주는 칸은 정답을 식으로 받는 칸 → 한 곳만 보아도 뺌
    asfun = {(m[1], m[2] or m[4] or '', m[3] or '') for m in re.finditer(FN.split(r'\)\.evaluateAt')[0] + r'\)(?!\.evaluateAt)', text)}
    for m in re.finditer(FN, text):
        pts.setdefault(key(m), set()).add(m[6].replace(' ', ''))
        if not m[5]:
            free.add(key(m))

    letters = {}
    for m in re.finditer(FN, text):
        for w in re.findall(r'"(\w+)"', m[5]):
            letters.setdefault(key(m), set()).add(w)
    noeq = {(m[1], m[2] or m[4] or '', m[3] or '') for m in re.finditer(r'parseEquation\((\w+)\.(?:cellContent\((\d+), ?(\d+)\)|latex\b|inlineMathLatex\("(\w+)"\))\)', text)}

    def reach(a, expr, press=True):
        """correct 식이 거쳐 읽는 모든 식. press=False면 누를 때 값(capture)은 따라가지 않음"""
        seen, todo, got = set(), [(a, expr)], []
        while todo:
            b, e = todo.pop()
            got.append(e)
            nxt = [(b, n) for n in re.findall(r'\b\w+\b', re.sub(r'"[^"]*"', '', e)) if n in S[b]]
            nxt += [(g, k) for g in re.findall(r'(\w+)\.number(?:List)?\(', e) if g in S for k in S[g] if re.match(r'(number|numberList|function)\(', k)]
            nxt += [(g, f'capture("{v}")') for g, v in re.findall(r'(\w+)\.(?:lastValue|history)\("([^"]+)"\)', e) if g in S and press]
            for q in nxt:
                if q not in seen and q[1] in S[q[0]]:
                    seen.add(q)
                    todo.append((q[0], S[q[0]][q[1]]))
        return '\n'.join(got)
    rows, looked = {}, set()
    for a, d in S.items():
        if 'correct' not in d:
            continue
        t = reach(a, d['correct'])
        for m in re.finditer(ANS, t):
            c = key(m)
            if c[0] in kind and c not in free and len(pts.get(c, ())) < 2:
                rows.setdefault(c, '수로 읽음')
        for m in re.finditer(FN, t):
            c = key(m)
            if c[0] in kind and m[5] and len(pts[c]) == 1 and c not in asfun and c not in rows:
                rows[c] = f'한 곳({m[6]})'
        now = reach(a, d['correct'], False)
        for m in re.finditer(ANS, t):
            c = key(m)
            if c[0] not in kind:
                continue
            looked.add(c)
            if c in rows or c in free:
                continue
            why = (['0x가 남음'] if len(letters.get(c, ())) < 2 else []) + (['y=수가 남음'] if c not in noeq else [])
            if not why and any(key(q) == c for q in re.finditer(ANS, now)) and not any(key(q) == c for q in re.finditer(FN, now)):
                why = ['✓만 샐 수 있음']
            if why:
                rows[c] = ', '.join(why)
    out = []
    for c, why in sorted(rows.items(), key=lambda r: (where[r[0][0]], r[0])):
        name = c[0]
        if kind[c[0]] == 'table':
            T = comp[c[0]]
            g = lambda i, j: T['cells'][T['rows'][T['rowIds'][i]][j - 1]].get('content', '') if i < len(T['rowIds']) and j <= len(T['rows'][T['rowIds'][i]]) else ''
            i, j = int(c[1]), int(c[2])
            if g(i, j):
                continue  # 미리 채운 칸
            name += f'({i},{j}) {g(i, 1) if j > 1 else ""}·{g(0, j)}'
        elif c[1]:
            name += f' {c[1]}'
        out.append((os.path.basename(os.path.dirname(os.path.abspath(path))), where[c[0]], name, why))
    return out, steps, len(looked)


def main(args):
    show = '--text' in args
    n = k = f = seen = 0
    for p in (a for a in args if not a.startswith('--')):
        f += 1
        out, steps, cells = look(p)
        seen += cells
        n += len(out)
        k += bool(out)
        last = None
        for r in out:
            if show and last != r[1]:
                print(f'   [{r[0]} {r[1]}번 글] ' + re.sub(r'\s+', ' ', ''.join(words(steps[r[1] - 1].get('root', {}))))[:700])
            last = r[1]
            print(f'{r[0]} · {r[1]}번 · {r[2]} · {r[3]}')
    print(f'활동 {f}개, 채점하는 수 칸 {seen}, 걸린 칸 {n}, 걸린 활동 {k}')


if __name__ == '__main__':
    main(sys.argv[1:])
