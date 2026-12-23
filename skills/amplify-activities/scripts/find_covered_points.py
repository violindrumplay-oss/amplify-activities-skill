# 속이 흰 동그라미(pointStyle OPEN)가 같은 자리의 점을 가릴 수 있는 곳을 찾는다. steps.json을 읽기만 한다.
# 쓰는 법: python -X utf8 find_covered_points.py <steps.json> … [--table]   (--table은 마크다운 표). 고치는 꼴은 references/gotchas.md 8절
# 잡는 것: 동그라미가 식 목록에서 점보다 뒤에 있어(뒤의 것이 위에 그려짐) 겹칠 수 있는 짝.
#   '문제'는 두 점의 좌표가 같은 단추 값에서 와서 반드시 겹치고 점이 동그라미보다 크지 않을 때만. 그 밖은 모두 '후보'라 사람이 식과 글을 보고 정함(겹치지 않을 수도 있음).
# 못 잡는 것: 막대·선·글자를 가리는 것, 속이 찬 점끼리 가리는 것, 스케치·CL이 만든 점, 화면에서 정말 그렇게 보이는지.
#   좌표가 상수로 다르거나, 조건이 서로 반대이거나(W=0과 W=1, 5보다 큼과 작음), 같은 식에 더한 상수만 다른 짝은 안 겹친다고 보고 뺌
import json, os, re, sys

COL = {'#2d70b3': '파란', '#388c46': '초록', '#e8590c': '주황', '#868e96': '회색', '#000000': '검은', '#c74440': '빨간', '#6042a6': '보라'}
SHAPE = {'SQUARE': '네모', 'CROSS': '×', 'DIAMOND': '마름모', 'OPEN': '동그라미'}
TOK = re.compile(r'\\left|\\right|\\[a-zA-Z]+|\\.|.', re.S)


def graphs(o):
    if isinstance(o, dict):
        if isinstance(o.get('calculatorState'), dict):
            yield o
        for v in o.values():
            yield from graphs(v)
    elif isinstance(o, list):
        for v in o:
            yield from graphs(v)


def words(o):
    """학생 화면의 글: 메모 문서, CL의 따옴표 안"""
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'script' and isinstance(v, str):
                yield from re.findall(r'"([^"]*[가-힣][^"]*)"', v)
            elif k == 'doc' and isinstance(v, str):
                yield from re.findall(r'"text": ?"([^"]*)"', v)
            elif k == 'text' and isinstance(v, str):
                yield v
            elif k != 'calculatorState':
                yield from words(v)
    elif isinstance(o, list):
        for v in o:
            yield from words(v)


def point(latex):
    """\\left(x,y\\right)조건 → (x, y, 조건 목록). 점이 아니면 None"""
    s = re.sub(r'^[A-Za-z](_\{?\w+\}?)?=(?=\\left\()', '', latex.strip())
    if not s.startswith(r'\left('):
        return None
    d, cut, end, pos = 0, None, None, 0
    for m in TOK.finditer(s):
        t = m[0]
        d += (t in (r'\left', '{')) - (t in (r'\right', '}'))
        if t == ',' and d == 1 and cut is None:
            cut = m.start()
        if d == 0 and m.start() > 0:
            end = m.start()
            break
    if cut is None or end is None:
        return None
    x, y, rest = s[6:cut], s[cut + 1:end], s[end + 7:]
    conds = []
    def strip(e):  # 좌표 안에 붙은 {조건}을 떼어 냄
        m = re.search(r'\\left\\\{[^{}]*(?:\{[^{}]*\}[^{}]*)*?\\right\\\}$', e)
        while m and ':' not in m[0]:
            conds.append(m[0]); e = e[:m.start()]
            m = re.search(r'\\left\\\{[^{}]*(?:\{[^{}]*\}[^{}]*)*?\\right\\\}$', e)
        return e
    x, y = strip(x), strip(y)
    if rest and not rest.startswith(r'\left\{'):
        return None  # 점끼리의 셈 등
    conds += re.findall(r'\\left\\\{.*?\\right\\\}(?=\\left\\\{|$)', rest)
    return x, y, conds


def nums(e):
    """수나 수의 목록이면 값의 목록, 아니면 None"""
    s = re.sub(r'\\left|\\right|\\ ', '', e).replace(r'\cdot', '*').replace(r'\times', '*')
    s = re.sub(r'\\frac\{([-\d.]+)\}\{([-\d.]+)\}', r'((\1)/(\2))', s)
    if not re.fullmatch(r'[-+*/().,\[\]\d]+', s) or '...' in s or re.search(r'[\d)]\[|\]\(?\d', s):
        return None
    try:
        v = eval(s, {'__builtins__': {}})
    except Exception:
        return None
    v = v if isinstance(v, list) else [v]
    return v if all(isinstance(t, (int, float)) for t in v) else None


def base(e):
    """끝에 더한 상수를 떼어 냄: X-0.76 → (X, -0.76)"""
    m = re.fullmatch(r'(.*[A-Za-z}\])])([+-][\d.]+)', e)
    return (m[1], float(m[2])) if m else (e, 0.0)


def eqs(conds):
    out = {}
    for c in conds:
        m = re.fullmatch(r'\\left\\\{(.+)=(-?[\d.]+)\\right\\\}', c)
        if m and not re.search(r'[<>=]|\\[lg]e(?!ft)', m[1]):
            out[m[1]] = float(m[2])
    return out


def apart(p, q):
    a, b = eqs(p[2]), eqs(q[2])
    if any(k in b and a[k] != b[k] for k in a):
        return True
    n = [nums(e) for e in (p[0], p[1], q[0], q[1])]
    far = lambda u, v: u is not None and v is not None and not any(abs(s - t) < 1e-9 for s in u for t in v)
    if far(n[0], n[2]) or far(n[1], n[3]):
        return True
    if None not in n and len(n[0]) == len(n[1]) and len(n[2]) == len(n[3]):
        P, Q = zip(n[0], n[1]), list(zip(n[2], n[3]))
        return not any(abs(s[0] - t[0]) < 1e-9 and abs(s[1] - t[1]) < 1e-9 for s in P for t in Q)
    for i, j in ((0, 1), (1, 0)):  # 한쪽 좌표는 같은 식, 다른 쪽은 상수만 다름
        u, v = base(p[i]), base(q[i])
        if u[0] == v[0] and abs(u[1] - v[1]) > 1e-9 and p[j] == q[j]:
            return True
    return False


def sources(script):
    """그래프 이름 → (단추, 잡은 이름). number와 numberList 둘 다"""
    out = {}
    for name, rhs in re.findall(r'(?m)^\s*number(?:List)?\("([^"]+)"\):(.*)$', script or ''):
        v = set(re.findall(r'(\w+)\.lastValue\("(\w+)"\)', rhs))
        if len(v) == 1:
            out[name] = '⟨%s.%s⟩' % v.pop()
    return out


def resolve(e, src):
    e = re.sub(r'\\left\[[^\[\]]*[=<>][^\[\]]*\\right\]', '', e)  # A[C=1] → A
    return re.sub(r'(?<![A-Za-z\\])([A-Za-z](?:_\{\w+\}|_\w)?)(?![A-Za-z])', lambda m: src.get(m[1], m[1]), re.sub(r'\\[a-zA-Z]+', lambda m: '\\' + m[0][1:].upper() + ' ', e))


def against(p, q, src):
    """좌표가 같은 두 점의 조건이 서로 어긋나는가. 부등식의 방향이 반대이거나, 이름의 대소문자만 다른 조건의 값이 다름"""
    flip = [(r'<', r'>'), (r'<', r'\GE '), (r'>', r'\LE '), (r'\GE ', r'<'), (r'>', r'<'), (r'\LE ', r'>')]
    a, b = ([resolve(c, src) for c in t[2]] for t in (p, q))
    if any(u in c and c.replace(u, v) in b for c in a for u, v in flip):
        return True
    a, b = ({k.lower(): v for k, v in eqs(t[2]).items()} for t in (p, q))
    return any(k in b and a[k] != b[k] for k in a)


def look(path):
    key = os.path.basename(os.path.dirname(os.path.abspath(path)))
    rows, seen = [], set()
    for n, s in enumerate(json.load(open(path, encoding='utf8')), 1):
        said = None
        for g in graphs(s.get('root', {})):
            src = sources(g.get('script'))
            P = [(e, point(e.get('latex', ''))) for e in g['calculatorState'].get('expressions', {}).get('list', [])
                 if e.get('type', 'expression') == 'expression' and not e.get('hidden') and e.get('points', True)]
            for i, (e, p) in enumerate(P):
                if not p or e.get('pointStyle') != 'OPEN':
                    continue
                for f, q in P[:i]:
                    if not q or apart(p, q) or f.get('pointStyle') == 'OPEN' and f.get('color') == e.get('color') and f.get('pointSize') == e.get('pointSize'):
                        continue
                    size = [float(t.get('pointSize') or 9) if re.fullmatch(r'[\d.]+', str(t.get('pointSize') or 9)) else 9 for t in (e, f)]
                    if f.get('pointStyle') == 'OPEN' and size[1] > size[0]:
                        continue  # 큰 고리 안에 작은 동그라미: 둘 다 보임
                    r = [resolve(t, src) for t in (*p[:2], *q[:2])]
                    must = r[0] == r[2] and r[1] == r[3] and '⟨' in r[0] + r[1]
                    if must and against(p, q, src):
                        continue
                    verdict = ('문제' if size[1] <= size[0] else '조금 겹침') if must else '후보'
                    c = [COL.get(t.get('color'), t.get('color', '?')) for t in (e, f)]
                    shape = SHAPE.get(f.get('pointStyle'), '점')
                    said = ' '.join(words(s.get('root', {}))) if said is None else said
                    talk = '예' if re.search(re.escape(c[1]) + r'(색)?( 빈)? ?(' + shape + '|점)', said) or shape == '×' and '×' in said else '아니요'
                    row = (key, f'{n}번', g.get('alias', '-'), f'{c[1]} {shape} {size[1]:g}', f'{c[0]} 동그라미 {size[0]:g}' + (f" '{e['label']}'" if e.get('label') else ''), talk, verdict)
                    if row not in seen:
                        seen.add(row)
                        rows.append(row + (f['latex'], e['latex']))
    return rows


def main(args):
    table = '--table' in args
    rows, n = [], 0
    for p in (a for a in args if not a.startswith('--')):
        n += 1
        try:
            rows += look(p)
        except Exception as err:
            print('못 읽음:', p, repr(err)[:100])
    print(f"활동 {n}개, " + ', '.join(f"{v} {sum(r[6] == v for r in rows)}" for v in ('문제', '조금 겹침', '후보')))
    if table and rows:
        print('| 활동 | 화면 | 가려지는 것 | 가리는 것 | 글이 말함 | 판정 |\n|---|---|---|---|---|---|')
    for r in rows:
        print('| ' + ' | '.join((r[0], f'{r[1]} {r[2]}', *r[3:7])) + ' |' if table else ' · '.join(r[:7]) + f'\n    아래 {r[7][:200]}\n    위   {r[8][:200]}')


if __name__ == '__main__':
    main(sys.argv[1:])
