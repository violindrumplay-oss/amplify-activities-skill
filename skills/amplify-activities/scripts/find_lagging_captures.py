# 단추를 누른 순간 그래프가 셈한 값을 capture해 aggregate로 반에 모으는 곳을 찾는다. steps.json을 읽기만 한다.
# 쓰는 법: python -X utf8 find_lagging_captures.py <steps.json> … [--detail] [--table]   (--detail은 capture 식, --table은 마크다운 표)
# 까닭: 누른 순간 그래프의 셈이 덜 끝나면 앞의 값(처음에는 0)이 capture되고, 다시 누를 때까지 그대로 반에 모인다. 고치는 법은 references/feedback-timing.md 7절
# 잡는 것: aggregate(단추.lastValue("이름"))·history의 capture 식이 (이름 붙인 식을 거쳐서라도) 그래프의 값을 읽고, 그 값이 학생이 쓴 답에서 옴
#   판정 = 맞았는지를 그래프에서 읽어 보냄 / 셈 = 그래프가 셈한 수를 보냄 / 되읽기 = 학생이 쓴 수를 그래프에 넣었다가 그대로 다시 읽어 보냄
#   '단추가 기다림' = 그래프가 학생 답을 셈할 때까지 단추가 잠겨 있음. 처음 누를 때는 안전하고, 답을 고친 뒤 곧바로 누를 때만 앞의 값이 갈 수 있음
# 빼는 것: 학생이 쓴 값을 바로 모으는 것, 그래프에서 점을 끌거나 그린 것처럼 값이 그래프에서 처음 생기는 것
# 못 잡는 것: 실제로 늦는지(기기마다 다름), 앞서 누른 단추의 값으로 셈하는 그래프(대개 셈이 끝나 있음)는 뺌, aggregate를 쓰지 않고 짝끼리 주고받는 것
import collections, json, os, re, sys

LIVE = re.compile(r'\.(?:cellContent|cellNumericValue|latex|numericValue|inlineMath\w*|isSelected|content|dropdown\w*|choiceContent|isChecked|matches\w*)\b|parseEquation|simpleFunction|xyLine')
READ = re.compile(r'\b(\w+)\.(?:number|numberList|point|pointList|function)\("([^"]+)"\)')
AGG = re.compile(r'aggregate\((\w+)\.(?:lastValue|history)\("([^"]+)"\)')
VAR = re.compile(r'\\(?:operatorname|left|right|[a-zA-Z]+)|([a-zA-Z](?:_\{[^{}]*\}|_\w)?)')


def comps(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, dict) and v.get('alias') and k != 'attrs':
                yield k, v
            yield from comps(v)
    elif isinstance(o, list):
        for v in o:
            yield from comps(v)


def lines(sc):
    """CL을 (이름, 식)으로. 따옴표 안의 줄바꿈은 나누지 않음"""
    out, cur, q = [], '', 0
    for ch in sc + '\n':
        if ch == '"':
            q ^= 1
        if ch == '\n' and not q:
            m = re.match(r'\s*([a-zA-Z]\w*(?:\([^)]*\))?)\s*(?::|=)\s*(.*)$', cur, re.S)
            if m:
                out.append((m[1], m[2]))
            cur = ''
        else:
            cur += ch
    return dict(out)


def norm(v):
    return re.sub(r'_(\w)$', r'_{\1}', v)


class Act:
    def __init__(s, path):
        s.C, s.S, s.W = {}, {}, {}
        s.steps = json.load(open(path, encoding='utf8'))
        for i, st in enumerate(s.steps, 1):
            for _, c in comps(st):
                a = c['alias']
                s.C[a], s.S[a], s.W[a] = c, lines(c.get('script') or ''), i
        s.memo = {}

    def full(s, a, e):
        """식이 쓰는 이름의 뜻까지 붙인 글. this는 그 칸의 이름으로"""
        seen, todo, out = set(), [e], []
        while todo:
            t = todo.pop()
            out.append(re.sub(r'\bthis\b', a, t))
            bare = re.sub(r'"[^"]*"', '""', t) if '${' not in t else t
            for n in re.findall(r'(?<![.\w])[a-zA-Z]\w*\b(?!\()', bare):
                if n in s.S[a] and n not in seen:
                    seen.add(n)
                    todo.append(s.S[a][n])
        return '\n'.join(out)

    def source(s, g, v):
        """그래프 g의 v가 학생의 답에서 오는가: '' 아님, '되읽기' 쓴 수 그대로, '셈'"""
        key = g, norm(v)
        if key in s.memo:
            return s.memo[key]
        s.memo[key] = ''
        if g not in s.C or 'calculatorState' not in s.C[g]:
            return ''
        over = {}
        for k, e in s.S[g].items():
            m = re.match(r'(?:number|numberList|function|point|pointList)\("([^"]+)"', k)
            if m:
                over[norm(re.sub(r'\(.*', '', m[1]))] = e
        defs = {}
        for e in s.C[g]['calculatorState'].get('expressions', {}).get('list', []):
            m = re.match(r'\s*([a-zA-Z](?:_\{[^{}]*\}|_\w)?)\s*(?:\\left\([^=]*?\\right\))?\s*=(.*)$', e.get('latex') or '', re.S)
            if m:
                defs[norm(m[1])] = m[2]

        def live(e):
            t = s.full(g, e)
            return bool(LIVE.search(t)) or any(s.source(h, w) for h, w in READ.findall(t) if h != g)
        r, seen, todo = '', set(), [key[1]]
        while todo:
            n = todo.pop()
            if n in seen:
                continue
            seen.add(n)
            if n in over:
                if live(over[n]):
                    r = '되읽기' if n == key[1] else '셈'
                    break
                continue
            todo += [norm(x) for x in VAR.findall(defs.get(n, '')) if x]
        s.memo[key] = r
        return r

    def find(s):
        """{(단추, 이름): (꼴, 식, 그래프, 받는 화면들)}"""
        out = {}
        for a, d in s.S.items():
            for e in d.values():
                for b, n in AGG.findall(e):
                    b = a if b == 'this' else b
                    cap = s.S.get(b, {}).get(f'capture("{n}")')
                    if cap is None:
                        continue
                    t = s.full(b, cap)
                    hit = [(g, v, s.source(g, v)) for g, v in READ.findall(t)]
                    hit = [h for h in hit if h[2]]
                    if not hit:
                        continue
                    judge = re.search(r'(?:number\("[^"]+"\)\s*[=<>]|when\b)', cap) or re.fullmatch(r'\s*\w+\.number\("I"\)\s*', cap)
                    kind = '판정' if judge else '셈' if any(h[2] == '셈' for h in hit) else '되읽기'
                    out.setdefault((b, n), [kind, cap, sorted({h[0] for h in hit}), set()])[3].add(s.W[a])
        return out


def waits(A, b):
    return any(A.source(g, v) for g, v in READ.findall(A.full(b, A.S[b].get('disabled') or '')))


def main():
    files = [a for a in sys.argv[1:] if not a.startswith('--')]
    hit = 0
    for f in files:
        k = os.path.basename(os.path.dirname(os.path.abspath(f))) or f
        A = Act(f)
        by = collections.defaultdict(list)
        for (b, n), v in A.find().items():
            by[b].append((n, *v))
        hit += bool(by)
        for b, L in by.items():
            kinds = '·'.join(x for x in ('판정', '셈', '되읽기') if any(l[1] == x for l in L))
            to = ', '.join(map(str, sorted(set().union(*(l[4] for l in L)))))
            names = ', '.join(l[0] for l in L)
            kinds += ' (단추가 기다림)' if waits(A, b) else ''
            if '--table' in sys.argv:
                print(f'| {k} | {A.W[b]}→{to} | {b}: {names} | {kinds} |')
            else:
                print(f'{k} · {A.W[b]}번 {b} → {to}번 · {names} · {kinds}')
            if '--detail' in sys.argv:
                for l in L:
                    print(f'    {l[1]} {l[0]}: {" ".join(l[2].split())[:170]}')
    print(f'활동 {len(files)}개 가운데 {hit}개')


if __name__ == '__main__':
    main()
