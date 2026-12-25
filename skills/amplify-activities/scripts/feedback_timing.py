#!/usr/bin/env python3
r"""안내가 스치는 것을 막는 코드를 화면 JSON(steps.json)에 넣는다. 까닭은 references/feedback-timing.md
  wait(S)   누른 직후의 반대 안내: 누른 횟수를 그래프에 보내고(n_{0}) 되읽어(N_{0}) 같아질 때까지 안내를 비움. 단추마다 따로, 셋까지 [크롬북]
  ready(S)  새로 고친 직후: 늘 값이 있는 숨긴 식 R_{0}=1을 기다림. 되읽기를 넣은 그래프는 건너뜀 [크롬북]
  cross(S)  찾기만: 다른 화면의 그래프를 읽는데 기다리지 않는 안내(손으로 넣을 것)
보기:  python -X utf8 feedback_timing.py steps.json …
넣기:  python -X utf8 feedback_timing.py steps.json --out 새파일.json      (원본은 안 고침)
생성 코드에서:  S를 다 만든 뒤 json.dump 앞에  wait(S); ready(S)      두 번 돌려도 한 번만 들어감
  고를 때  wait(S, screens=(2, 3)).  판정 글이 아닌 이름은  wait(S, skip=r'(why|class)\d').  꼭 넣을 이름은  wait(S, also=('got1',)),
  값을 바꾸는 단추만 기다릴 때  wait(S, also={'got1': 'btnO1'})
이름에 fb가 있거나 판정하는 낱말이 있는 글에 넣는다. 낱말로 가리므로 '안 넣음'과 '볼 것'은 눈으로 본다. 넣은 뒤 안내가 영영 비지 않는지 학생 화면에서 먼저 본다.

  slow_expression(칸, 변수, 그래프)   학생의 식을 그래프로 보내 판정하는 칸이 앞 식의 이유로 잠기는 것(3.1). 저절로 넣지 않고 만들어만 줌. wait(S)보다 먼저 손으로 넣는다
    s = slow_expression('eq1', 'xy', 'g1')          # 방정식 칸. 식만 쓰는 칸은 slow_expression('eq1', 'x', 'g1'), 표의 칸은 'tb1.cellContent(1,1)'
    graph('g1', [*판정식, *s.exprs], s.sink + '\n' + …)
    button('btn1', f'{s.lines}\ndisabled: isBlank(eq1.latex) or (CL로 바로 아는 이유) or {s.name} or (그래프의 수로 아는 이유)\nlabel: "확인"')
    note(alias='fm1', script=f'{s.lines}\nhidden: …\ncontent: when isBlank(eq1.latex) "…" when (CL로 바로 아는 이유) "…" when {s.name} "{s.text}" when (그래프의 수로 아는 이유) "…" otherwise "…"')
    [제출] 칸의 안내는  content: when eq1.submitted and {s.name} "{s.text}" when …
    판정식은 s.exprs가 만드는 D_{91}(x,y)로 쓴다. 그래프에 이미 식을 받는 함수가 있으면 func='D_{1}'처럼 그 이름을 준다
    자기 칸을 읽는 스크립트(표의 correct 등)에는 slow_expression('this.cellContent(1,2)', …)로 한 번 더 만들어 그 .lines를 넣는다. exprs·sink는 그래프에 한 번만 [학생 화면]·[대시보드]
    학생의 곡선을 그릴 때는 0=D_{91}(x,y)로 쓴다 [학생 화면]. D_{91}(x,y)=0은 정의로 읽혀 두 번 정의한 것이 되고 그림이 안 나온다(판정은 됨)
"""
import json
import re
import sys
from collections import namedtuple

JUDGE = re.compile(r'정답|오답|✅|❌|맞다|맞는|맞지|맞아|맞았|틀|다르|않|아니|확인|고쳐|정확한 값|만족시|성립|다시')
WORD = re.compile(r'정답|오답|✅|❌|맞|틀|다시|다르|아니|않|정확|고쳐|확인')
MAX_BUTTONS = 3         # 한 그래프가 되읽을 단추 수의 한도. 넷 이상은 학생 화면에서 안 봄


def comps(o):
    """(종류, 컴포넌트) 모두. script가 없어도 이름이 있으면 냄"""
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, dict) and (isinstance(v.get('script'), str) or v.get('alias')) and k != 'attrs':
                yield k, v
            yield from comps(v)
    elif isinstance(o, list):
        for v in o:
            yield from comps(v)


def expr_list(o):
    """컴포넌트의 그래프 식 목록"""
    st = o.get('calculatorState')
    if isinstance(st, dict) and isinstance((st.get('expressions') or {}).get('list'), list):
        return st['expressions']['list']
    return None


def shows_late(o):
    """단추를 누르기 전 등에 숨는 그래프인지(hidden에 조건이 있음). 숨은 동안 값이 안 오면 안내가 비어 있을 수 있음"""
    h = re.search(r'(?m)^hidden:\s*(.*)$', o.get('script') or '')
    return bool(h) and h[1].strip() not in ('true', 'false')


def prepend(v, m, cond):
    """content: 앞에 '조건이면 빈 글'을 붙임. m은 content의 시작을 맞춘 것"""
    s = v['script']
    rest = s[m.end():]
    v['script'] = s[:m.end()] + f'when {cond} "" ' + (rest if re.match(r'\s*when\b', rest) else 'otherwise ' + rest)


def wait(S, screens=None, skip=None, also=()):
    out, kind = [], {}
    for k, v in comps(S):
        if v.get('alias'):
            kind.setdefault(v['alias'], set()).add(k)
    for i, st in enumerate(S, 1):
        if screens and i not in screens:
            continue
        C = [v for _, v in comps(st)]
        for v in C:
            s, a = v.get('script') or '', v.get('alias') or '(이름 없음)'
            G = sorted(set(re.findall(r'\b(\w+)\.number\("', s)))
            if not G:
                continue
            other = [w for w in ('hidden', 'capture', 'suffix', 'cellContent', 'cellSuffix') if re.search(rf'(?m)^{w}\b.*:.*\.number\("', s)]
            if other:
                out.append((i, a, '볼 것: 그래프 값을 읽는 ' + '·'.join(other)))
            m = re.search(r'(?m)^content:\s*', s)
            if not m or re.search(r'\.number\("N_\{\d+\}"\) = \w+\.pressCount', s):
                continue
            rest = s[m.end():]
            lit = [t for t in re.findall(r'"([^"]*)"', re.sub(r'\w+\.(?:number|lastValue|history|evaluateAt)\("[^"]*"\)', '', rest)) if t.strip()]
            if (rest.startswith('"') and '${' not in rest) or (len(lit) <= 1 and rest.startswith('when') and not any('${' in t or WORD.search(t) for t in lit)):
                out.append((i, a, '안 넣음: 물음처럼 늘 같은 글'))
                continue
            if a not in also and ((skip and re.search(skip, a)) or not ('fb' in a or any(JUDGE.search(t) for t in lit))):
                out.append((i, a, "볼 것: 값을 보여 주는 글. 처음 값이 스치면 also={'%s': '값을 바꾸는 단추'}" % a if '${' in rest else '안 넣음: 판정을 말하는 글이 아님'))
                continue
            own = set(re.findall(r'\b(\w+)\.pressCount', s))        # 이 안내를 여는 단추
            todo, why = [], ''
            for g in G:
                gv = [w for w in C if w.get('alias') == g]
                if not gv:
                    continue                                        # 다른 화면의 그래프 → cross()
                gv = gv[0]
                B = sorted(set(re.findall(r'\b(\w+)\.(?:lastValue|pressCount|history)\b', gv.get('script') or '')))
                if not B or (own and not own & set(B)):
                    continue                                        # 지금 값으로 미리 계산해 둠
                L = expr_list(gv)
                bad = [b for b in B if b in kind and kind[b] != {'action-button'}]
                if L is None:
                    why = f'안 넣음: {g}에 식 목록이 없음'
                elif bad:
                    why = f'볼 것: {"·".join(bad)}은(는) 행동 단추가 아님(pressCount가 없음) → feedback-timing.md 3절'
                elif len(B) > MAX_BUTTONS:
                    why = f'볼 것: 단추가 {len(B)}개인 그래프(확인된 것은 {MAX_BUTTONS}개까지)'
                if why:
                    break
                if isinstance(also, dict) and also.get(a) in B:
                    B = [also[a]]
                todo += [(g, gv, L, b) for b in B]
            if why:
                out.append((i, a, why))
                continue
            if not todo:
                out.append((i, a, '안 넣음: 단추로 값을 받는 그래프가 아님(지금 값, 제출한 값, 다른 화면의 그래프)'))
                continue
            cond = []
            for g, gv, L, b in todo:
                n = re.search(r'(?m)^number\("(n_\{\d+\})"\): ' + re.escape(b) + r'\.pressCount *$', gv['script'])
                if n:
                    n = n[1]
                else:
                    used = json.dumps(L) + gv['script']
                    n = next(q for q in (f'n_{{{c}}}' for c in range(100)) if q not in used and 'N' + q[1:] not in used)
                    gv['script'] = gv['script'].rstrip('\n') + f'\nnumber("{n}"): {b}.pressCount'
                    for q, t in ((1, f'{n}=0'), (2, f'N{n[1:]}={n}')):
                        L.append({'type': 'expression', 'id': f'wait{n[3:-1]}_{q}', 'latex': t, 'hidden': True, 'color': '#000000'})
                cond.append(f'not({g}.number("N{n[1:]}") = {b}.pressCount)')
            prepend(v, m, ' or '.join(cond))
            out.append((i, a, '넣음'))
            late = sorted({g for g, gv, _, _ in todo if shows_late(gv)})
            if late:
                out.append((i, a, f'볼 것: {"·".join(late)}은(는) 조건에 따라 숨는 그래프. 안내가 영영 비지 않는지 화면에서 봄'))
    return out


def full(sc, e):
    """식 e가 쓰는 이름의 정의까지 이어 붙인 글"""
    D = dict(re.findall(r'(?m)^(\w+) = (.*)$', sc))
    out, done, todo = e, set(), set(re.findall(r'\b\w+\b', e)) & set(D)
    while todo:
        q = todo.pop()
        if q not in done:
            done.add(q)
            out += ' ' + D[q]
            todo |= set(re.findall(r'\b\w+\b', D[q])) & set(D)
    return out


def waits(g, f):
    """글 f가 그래프 g를 이미 기다리는지"""
    g = re.escape(g)
    return bool(re.search(rf'not\({g}\.number\("N_\{{\d+\}}"\) = ', f) or re.search(rf'isUndefined\({g}\.number\("R_\{{0+\}}"\)\)', f))


def ready(S, screens=None, dry=False):
    out = []
    for i, st in enumerate(S, 1):
        if screens and i not in screens:
            continue
        C = {v['alias']: (t, v) for t, v in comps(st) if v.get('alias')}
        for a, (t, v) in C.items():
            sc = v.get('script') or ''
            m = re.search(r'(?m)^content:\s*', sc)
            if t != 'exhibit/text' or not m:
                continue
            f = full(sc, sc[m.end():])
            G = [g for g in dict.fromkeys(re.findall(r'\b(\w+)\.number\("', f)) if g in C and expr_list(C[g][1]) is not None and not waits(g, f)]
            if not G:
                continue
            late = [g for g in G if shows_late(C[g][1])]
            out.append((i, a, '기다림 ' + ('없음: ' if dry else '넣음: ') + '·'.join(G) + (f' (볼 것: {"·".join(late)}은(는) 조건에 따라 숨음. 안내가 영영 비지 않는지 화면에서 봄)' if late else '')))
            if dry:
                continue
            cond = []
            for g in G:
                L, n = expr_list(C[g][1]), 'R_{0}'
                while any((e.get('latex') or '').startswith(n + '=') and e.get('id') != 'ready0' for e in L):
                    n = n[:-1] + '0}'
                if not any(e.get('id') == 'ready0' for e in L):
                    L.append({'type': 'expression', 'id': 'ready0', 'color': '#000000', 'latex': n + '=1', 'hidden': True})
                cond.append(f'isUndefined({g}.number("{n}"))')
            prepend(v, m, ' or '.join(cond))
    return out


def cross(S):
    where = {v['alias']: i for i, st in enumerate(S, 1) for _, v in comps(st) if v.get('alias') and expr_list(v) is not None}
    out = []
    for i, st in enumerate(S, 1):
        for t, v in comps(st):
            sc = v.get('script') or ''
            m = re.search(r'(?m)^content:\s*', sc)
            if t != 'exhibit/text' or not m:
                continue
            f = full(sc, sc[m.end():])
            g = [x for x in dict.fromkeys(re.findall(r'\b(\w+)\.number(?:List)?\("', f)) if where.get(x, i) != i and not waits(x, f)]
            if g:
                out.append((i, v.get('alias') or '(이름 없음)', '볼 것: 다른 화면의 그래프를 기다리지 않고 읽음 ' + ', '.join(f'{x}({where[x]}번)' for x in g)))
    return out


SPOTS = ((1.3172, 0.7391, 2.1637), (-1.4813, 2.6127, -0.8459))     # 견줄 점. 변수의 수만큼 앞에서부터 씀. 간단한 계수의 식 둘이 같은 값이 되지 않는 점
FAR = ((9, 8), (-9, -8))        # 두 점에서 모두 값이 없는 식(√(x²-9) 등)도 견줄 때 at=SPOTS + FAR (변수 둘까지)
WAITING = '식을 확인하는 중이다. 잠시 기다리시오.'
Slow = namedtuple('Slow', 'exprs sink late lines name text')


def slow_value(graph, val, echo):
    """참이면 그래프의 echo가 아직 지금 값 val이 아님(차를 1+크기로 나눈 것이 1e-9 이상이거나 아직 값이 없음)
    val이 없으면(다른 문자, 못 읽는 식) 견주지 않음: 그래프에 앞 식이 남아 영영 안 풀릴 수 있음
    val이 무한(10^15 넘음)인데 그래프는 보통 수(10^14 안쪽)이면 그것도 앞 식의 값. 셈이 끝나면 그래프도 무한이나 '값 없음'이 되어 풀림 [학생 화면]"""
    e = f'{graph}.number("{echo}")'
    gap = r'simpleFunction("\\frac{\\left|x-y\\right|}{1+\\left|x\\right|}", "x", "y")' + f'.evaluateAt({val},{e})'
    return (f'((not(isUndefined({val})) and {val} < 1000000000000000 and {val} > -1000000000000000 and not({gap} < 0.000000001)) or '
            f'(({val} > 1000000000000000 or {val} < -1000000000000000) and {e} < 100000000000000 and {e} > -100000000000000))')


def slow_expression(cell, var, graph, at=SPOTS, first=91, func=None, equation=None):
    r"""식 칸이 앞 식의 이유로 잠기지 않게, 그래프의 셈이 지금 식의 것인지 견주는 코드 [학생 화면] (변수 하나, 둘, 셋). 크롬북에서는 변수 둘인 방정식 칸만 봄
    cell: 수식 답변의 이름 'eq1' 또는 칸의 글자 'tb1.cellContent(1,1)'.  var: 'x', 'xy', ('x','y','z').  graph: 식을 보낼 그래프의 이름
    at: 견줄 점들. 답의 정의역에 드는 점이 하나는 있게.  first: E_{91}, E_{92}, …의 첫 번호. 한 그래프에 칸이 둘이면 둘째는 93(점의 수만큼 띄움)
    func: 그래프가 이미 이 칸의 식을 받는 함수 이름('D_{1}'). 안 주면 D_{91}을 새로 만듦.  equation: 변수 둘인 '식만 쓰는 칸'이면 False(보통은 변수 하나면 식, 둘부터 방정식)
    돌려줌: exprs 그래프에 더할 숨긴 식 / sink 그래프의 script에 더할 줄(func를 주면 '') / late 늦은지의 조건 하나 /
            lines 같은 조건을 이름에 나누어 담은 줄들, name 그 이름(late91) / text 기다리는 글.  lines+name과 late 가운데 하나만 쓰면 됨
    빈칸, 등호, 못 읽는 식처럼 CL로 바로 아는 이유는 앞에, 그래프의 수(판정)를 읽는 것은 모두 뒤에 둔다. 그래프의 수를 읽지 않는 칸에는 필요 없음"""
    var = tuple(var)
    n = len(var)
    if not 1 <= n <= 3 or not at or any(len(p) < n for p in at):
        raise ValueError('변수는 하나에서 셋까지, 점마다 변수의 수만큼 좌표가 있어야 함')
    pts = [','.join(map(str, p[:n])) for p in at]
    if any('e' in p for p in pts):
        raise ValueError('견줄 점은 1e-05 꼴이 되지 않는 수로')
    c = cell if '.' in cell else f'{cell}.latex'
    q = ','.join(f'"{v}"' for v in var)
    f = f'parseEquation({c}).differenceFunction({q})' if (n > 1 if equation is None else equation) else f'simpleFunction({c}, {q})'
    F, exprs, sink = func, [], ''
    hide = lambda i, t: {'type': 'expression', 'id': i, 'color': '#000000', 'latex': t, 'hidden': True}
    if not F:
        F = f'D_{{{first}}}'
        exprs.append(hide(f'lateD{first}', F + r'\left(' + ','.join(var) + r'\right)=1'))
        sink = f'function("{F}"): {f}'
    E = [f'E_{{{first + i}}}' for i in range(len(pts))]
    exprs += [hide(f'late{first + i}', f'{E[i]}={F}' + r'\left(' + p + r'\right)') for i, p in enumerate(pts)]
    val = [f'{f}.evaluateAt({p})' for p in pts]
    late = '(' + ' or '.join(slow_value(graph, v, e) for v, e in zip(val, E)) + ')'
    names = [f'at{first + i}' for i in range(len(pts))]
    lines = '\n'.join([f'{a} = {v}' for a, v in zip(names, val)] + [f'late{first} = (' + ' or '.join(slow_value(graph, a, e) for a, e in zip(names, E)) + ')'])
    return Slow(exprs, sink, late, lines, f'late{first}', WAITING)


def main(args):
    dest = None
    if '--out' in args:
        k = args.index('--out')
        dest = args[k + 1]
        args = args[:k] + args[k + 2:]
    if not args or (dest and len(args) != 1):
        sys.exit(__doc__)
    for p in args:
        S = json.load(open(p, encoding='utf8'))
        print(p)
        for r in [('되읽기',) + r for r in wait(S)] + [('새로 고침',) + r for r in ready(S)] + [('다른 화면',) + r for r in cross(S)]:
            print('  ', r[0], '|', f'{r[1]}번', r[2], '|', r[3])
        if dest:
            json.dump(S, open(dest, 'w', encoding='utf8'), ensure_ascii=False)
            print('  씀:', dest)
        else:
            print('   (보기만 함. 파일은 안 고침)')


if __name__ == '__main__':
    main(sys.argv[1:])
