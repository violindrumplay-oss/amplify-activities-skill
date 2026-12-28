# 화면 JSON(steps.json) 자동 점검. 활동 여러 개를 만들며 실제로 겪은 실수만 본다(까닭과 고치는 꼴은 references/gotchas.md)
# 쓰는 법: python -X utf8 check_steps.py <steps.json> … [--ban 정규식] [--tips 말,말] [--books 정규식]
#   --ban    학생 화면·제목에 있으면 안 되는 말. 예) --ban '교과서|\d+\s*쪽'
#   --tips   교사 참고 사항(teacher-moves)에 꼭 있어야 하는 말. 예) --tips 목적,근거   채점 화면의 예시 답변(sample-responses)도 봄
#   --books  교사 참고 사항에 '쪽'이 있으면 함께 있어야 하는 책 이름
# 걸린 것이 있으면 종료 코드 1. '경고'는 건수와 종료 코드에 넣지 않는다. 0건이어도 수학이 맞다는 뜻은 아니다. 읽기만 한다.
# 2026-12-24에 더한 것: 이탤릭으로 보이는 \operatorname{A}, ${}_{n}(건수) / 대문자 뒤의 프라임, 홀로 쓴 ∑, 물음 글의 수식, 표의 왼쪽 위 빈 칸, 글자만 놓은 점, correct의 pressCount, 스치는 안내(경고)
import argparse, copy, json, re, sys

import feedback_timing

BAD_MQ = ['\\circ', '\\cdots', '\\ldots', '\\cap', '\\cup', '\\Leftrightarrow', '\\subset', '\\notin', '\\varnothing', '\\text', '\\begin', '\\in ']
BAN = BOOKS = None      # --ban, --books
TIPS = []               # --tips
HAN = re.compile('[가-힣]')
SINKS = ('hidden', 'content', 'correct', 'warning')


def comps(o):
    """화면 안의 컴포넌트를 (종류, 내용)으로 차례대로 냄"""
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'linearlayout':
                for c in v.get('components', []):
                    yield from comps(c)
            elif k == 'challenge' and isinstance(v, dict):   # Class Gallery: 안의 만들기·풀기 화면까지
                yield k, {q: x for q, x in v.items() if q != 'activityConfig'}
                for st in (v.get('activityConfig') or {}).get('steps', []):
                    for q, x in comps(st.get('root', {})):
                        yield q, {**x, '_gallery': True}
            elif isinstance(v, dict):
                yield k, v


def texts(doc):
    """ProseMirror 문서의 (종류, 글)"""
    if isinstance(doc, dict):
        if doc.get('type') == 'mq':
            yield 'mq', ''.join(t for _, t in texts(doc.get('content', [])))
            return
        if doc.get('type') == 'text':
            yield 'text', doc.get('text', '')
        for v in doc.values():
            if isinstance(v, (dict, list)):
                yield from texts(v)
    elif isinstance(doc, list):
        for v in doc:
            yield from texts(v)


def sink(script, name):
    m = re.search(r'(?m)^\s*' + re.escape(name) + r'\s*:\s*(.*)$', script)
    return m.group(1).strip() if m else None


def bold_math(doc):
    """굵게 안에 수식 역따옴표가 든 글. 굵게 표시가 된 글과, 바뀌지 않고 남은 **…** 둘 다 봄"""
    if isinstance(doc, str):
        return [b for b in re.findall(r'\*\*(.+?)\*\*', doc) if '`' in b]
    if isinstance(doc, list):
        return [b for v in doc for b in bold_math(v)]
    if not isinstance(doc, dict):
        return []
    if doc.get('type') == 'text':
        t = doc.get('text', '')
        if '`' in t and any(m.get('type') == 'strong' for m in doc.get('marks') or []):
            return [t]
        return bold_math(t)
    return bold_math(doc.get('content'))


def graph_latex(o):
    """그래프 안의 식 모두"""
    if isinstance(o, list):
        for v in o:
            yield from graph_latex(v)
    elif isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str):
                if 'latex' in k.lower():
                    yield v
            else:
                yield from graph_latex(v)


def num_list(o):
    """수 바로 뒤에 [ 가 오는 그래프 식. 계산기가 '리스트 인덱싱' 오류를 내고 그리지 않음(a_1[2]는 됨)"""
    if isinstance(o, list):
        return [b for v in o for b in num_list(v)]
    if not isinstance(o, dict):
        return []
    out = []
    for k, v in o.items():
        if isinstance(v, str):
            m = 'latex' in k.lower() and re.search(r'(?<![_\d.])[\d.]*\d\s*(?:\\left)?\[.{0,14}', v)
            if m:
                out.append(m.group(0))
        else:
            out += num_list(v)
    return out


AGG = ('total', 'length', 'mean', 'median', 'count', 'min', 'max', 'stdev', 'stdevp', 'var', 'mad', 'quantile', 'corr')
NAME = r'[A-Za-z](?:_(?:\{\w+\}|\w))?'
VAR = re.compile(NAME)


def names(l):
    '''식에 나오는 변수 자리. 명령(frac 등)은 빼고, zM은 z와 M으로 봄'''
    return [m for m in re.finditer(r'\\[A-Za-z]+|' + NAME, l) if m.group(0)[0] != '\\']


def tidy(l):
    """식을 견주기 쉬운 꼴로: \\left \\right 빼고, 아래 첨자는 {}로"""
    l = re.sub(r'\\left(?![a-z])|\\right(?![a-z])', '', l).replace('\\{', '«').replace('\\}', '»')
    l = re.sub(r'\\operatorname\{(\w+)\}', r'\\\1 ', l)
    return re.sub(r'_(\w)', r'_{\1}', l)


def close(s, i):
    """s[i]의 여는 괄호와 짝이 되는 자리"""
    d = 0
    for j in range(i, len(s)):
        d += s[j] in '([{«'
        d -= s[j] in ')]}»'
        if d == 0:
            return j
    return len(s) - 1


def is_list(l, kind):
    """식의 값이 리스트인지. True·False, 모르면 None. kind: 이름 → True(리스트)·False(수)·None(모름)"""
    unsure = False
    i = 0
    while i < len(l):
        m = re.compile(r'\\(\w+?)\s*(?=[^A-Za-z]|$)').match(l, i)
        if m:
            w, j = m.group(1), m.end()
            if w == 'for':
                return True
            if w in AGG and l[j:j + 1] == '(':
                i = close(l, j) + 1
                continue
            if w in ('join', 'sort', 'shuffle', 'unique', 'random', 'repeat'):
                return None if w == 'random' else True
            i = j
            continue
        if l[i] == '[':
            return True
        m = VAR.match(l, i)
        if m:
            v, j = m.group(0), m.end()
            k = kind.get(v)
            if l[j:j + 1] == '[':       # 꺼내기: 자리 하나면 수, 조건이나 여럿이면 리스트
                e = close(l, j)
                inner = l[j + 1:e]
                if re.search(r'[=<>]|\\[lg]e|\.\.\.|,', inner) or is_list(inner, kind):
                    return True
                if is_list(inner, kind) is None:
                    unsure = True
                i = e + 1
                continue
            if re.match(r'\.(?:' + '|'.join(AGG) + r')\b', l[j:]):
                i = j + 1
                continue
            if l[j:j + 1] == '(' and v + '(' in kind:       # 함수
                unsure = True
            elif k:
                return True
            elif k is None and v not in ('x', 'y', 'e', 'i'):
                unsure = True
            i = j
            continue
        i += 1
    return None if unsure else False


def var_list(c):
    """수인 변수 바로 뒤에 [ 가 오는 그래프 식(k[-1,1]). 변수가 수라고 확실할 때만 냄. L[1]처럼 리스트에서 꺼내는 것은 바른 식"""
    st = c.get('calculatorState')
    if not isinstance(st, dict):
        return []
    ls = [tidy(e['latex']) for e in (st.get('expressions') or {}).get('list', []) if isinstance(e, dict) and e.get('latex')]
    if not any(re.search(NAME + r'\[', l) for l in ls):
        return []
    kind, defs = {}, {}
    for f, v in re.findall(r'(?m)^\s*(number|numberList)\(\s*"([^"]+)"\s*\)\s*:', c.get('script') or ''):
        kind[tidy(v)] = f == 'numberList'
    for l in ls:
        m = re.match(r'(' + NAME + r')=(.+)$', l)
        f = re.match(r'(' + NAME + r')\(([^()]*)\)=', l)
        if m and m.group(1) not in kind and m.group(1) not in ('x', 'y'):
            defs[m.group(1)] = m.group(2)
        elif f:
            kind[f.group(1) + '('] = None
    for _ in range(len(defs) + 1):
        now = {v: r for v, d in defs.items() if v not in kind and (r := is_list(d, kind)) is not None}
        if not now:
            break
        kind.update(now)
    out = []
    for l in ls:
        local = set(re.findall(r'(' + NAME + r')=', l.split('\\for', 1)[1])) if '\\for' in l else set()
        f = re.match(NAME + r'\(([^()]*)\)=', l)
        local |= set(f.group(1).split(',')) if f else set()
        for m in names(l):
            if l[m.end():m.end() + 1] == '[' and kind.get(m.group(0)) is False and m.group(0) not in local:
                out.append(l[m.start():m.start() + 24])
                break
    return out

def arith(script):
    """글자·주석 밖에서 수끼리 + - * / 를 그대로 쓴 줄. 편집기에서 스크립트 오류. 그래프 식에서 셈해 number()로 받음"""
    script = re.sub(r'\$\{(?:[^{}]|\{[^{}]*\})*\}', '', script)
    t = re.sub(r'"(?:\\.|[^"\\])*"|`[^`]*`', '""', script)
    t = re.sub(r'#.*', '', t)
    out = []
    for ln in t.split('\n'):
        for m in re.finditer(r'([\w.]+|[)\]])\s*([+\-*/])(\s*)[\w(.]', ln):
            if m.group(1) in ('otherwise', 'when', 'and', 'or', 'not') or (m.group(1) in ')]' and m.group(2) == '-' and not m.group(3)):
                continue
            out.append(ln.strip()[:70])
            break
    return out


def statements(script):
    """CL을 (이름, 내용)으로 나눔. 여러 줄 글과 글 속 ${…}의 따옴표를 헤아림"""
    out, stack, start = [], [], 0
    cuts = [0]
    for i, ch in enumerate(script):
        top = stack[-1] if stack else ''
        if top == '"':
            if ch == '"' and script[i - 1] != '\\':
                stack.pop()
            elif ch == '{' and script[i - 1] == '$':
                stack.append('{')
        elif ch == '"':
            stack.append('"')
        elif ch == '}' and top == '{':
            stack.pop()
        elif ch == '\n' and not stack:
            cuts.append(i + 1)
    for a, b in zip(cuts, cuts[1:] + [len(script)]):
        line = script[a:b]
        m = re.match(r'\s*(\w+)\s*(?:\((?:[^()"]|"[^"]*")*\))?\s*[:=](.*)', line, re.S)
        if m:
            out.append([m.group(1), m.group(2)])
        elif out:
            out[-1][1] += line
    return out


def strip_done(v):
    """'썼는지·냈는지'만 묻는 말은 판정이 아니므로 뺌"""
    v = re.sub(r'isBlank\([\w.]+(?:\((?:[^()"]|"[^"]*")*\))?\)', '', v)
    return re.sub(r'(?<![\w.])[A-Za-z_]\w*\.submitted\b', '', v)


def expand(v, var, seen=()):
    """스크립트 안에서 만든 이름을 그 내용으로 풀어 덧붙임"""
    for w in set(re.findall(r'(?<![\w.])[A-Za-z_]\w*(?![\w.(])', v)):
        if w in var and w not in seen and w not in SINKS:
            v += ' ' + expand(var[w], var, seen + (w,))
    return v


def owners(v):
    return set(re.findall(r'(?<![\w.])([A-Za-z_]\w*)\.[A-Za-z]', v))


def stale(script, b, me, scripts, watched, same_screen):
    """버튼 b를 누른 뒤 답을 고쳐도 옛 판정이 남거나, 안 눌러도 판정이 바뀔 수 있는 줄의 이름들"""
    st = statements(script)
    last = r'(?<!\w)' + re.escape(b) + r'\.lastValue\((?:[^()"]|"[^"]*")*\)'
    press = re.compile(r'(?<!\w)' + re.escape(b) + r'\.pressCount\b')
    kept = re.compile(r'(?<!\w)' + re.escape(b) + r'\.(?:lastValue|history)\b')
    full = lambda v: expand(v, dict(st))

    def compares(code):     # 지금 값 = 누를 때 값
        return any(re.search(r'[\w)]\s*=\s*' + last, re.sub(r'(?<![\w.])-?[\d.]+\s*=', '#', v))
                   or re.search(last + r'\s*=(?!\s*-?[\d."])', v) for _, v in statements(code))

    def reads(v, seen=()):
        """v가 버튼이 지켜보는 답(또는 누를 때 값)을 읽는지. 그래프를 거친 것도 봄"""
        if same_screen and kept.search(v):
            return True
        for o in owners(strip_done(v)) - {b} - set(seen):
            o = me if o == 'this' else o
            if o in watched or (o in scripts and o != me and reads(scripts[o], seen + (o,))):
                return True
        return False

    shown = [(k, full(v)) for k, v in st if k in ('hidden', 'content', 'warning')]
    alltext = ' '.join(v for _, v in shown)
    hidden = next((v for k, v in shown if k == 'hidden'), '')
    # 누르기 전에만 보이는 안내는 괜찮음
    e = re.escape(b)
    before = re.match(r'\s*(?:' + e + r'\.pressCount > 0\s*(?:or\b|$)|not\(\s*' + e + r'\.pressCount = 0\b(?! or))', hidden.strip())
    # 같은 script에서, 또는 읽어 오는 그래프 안에서 견주면 괜찮음
    if compares(script) or any(compares(scripts[o]) or (kept.search(scripts[o]) and owners(scripts[o]) & watched)
                               for o in (owners(alltext) & set(scripts)) - {b, me}):
        return []
    hit = []
    if press.search(alltext) and not before:
        # 눌렀는지만 보는 것(다음 물음 보이기)은 괜찮음. 답도 함께 볼 때만
        hit += [k for k, v in shown if reads(v)]
    # correct는 지금 값으로 판정하는 것이 맞는 꼴. 누를 때 값으로 판정할 때만
    hit += [k for k, v in st if k == 'correct' and press.search(full(v)) and kept.search(full(v))]
    return hit


def shown_math(c):
    """학생에게 보이는 수식: 메모의 mq, 글 속 역따옴표(CL·보기·표·이름표)"""
    if c.get('doc'):
        for t, v in texts(json.loads(c['doc'])):
            if t == 'mq':
                yield v
    st = c.get('calculatorState')
    labels = [e.get('label') or '' for e in (st.get('expressions') or {}).get('list', []) if isinstance(e, dict)] if isinstance(st, dict) else []
    said = re.findall(r'"((?:[^"\\]|\\.)*)"', c.get('script') or '')
    said += [ch.get('text', '') for ch in (c.get('choices') or {}).values()] + [str(x.get('content', '')) for x in (c.get('cells') or {}).values()] + labels
    for t in said:
        yield from re.findall(r'`([^`]*)`', t)


def new_warn(steps):
    """2026-12-24에 더한 경고. 까닭은 gotchas.md 2·3절, screen-layout.md 7절, component-recipes.md 5절, feedback-timing.md"""
    out = []
    for i, s in enumerate(steps, 1):
        for kind, c in comps(s.get('root', {})):
            who, sc = c.get('alias') or kind, c.get('script') or ''
            ms = list(shown_math(c))
            p = [m for m in ms if re.search(r"[A-Z]\}?(?:'|\\prime)", m)]
            if p:
                out.append(f"{i}번 화면 [{who}] 대문자에 붙은 프라임이 안 보일 수 있음 → 앞에 '\\ '를 넣음: {p[0][:40]}")
            if any(m.strip() in ('∑', '\\sum', '\\\\sum') for m in ms):
                out.append(f'{i}번 화면 [{who}] 홀로 쓴 ∑에 회색 네모가 보임 → 역따옴표 없이 글자로')
            if '`' in (sink(sc, 'prompt') or ''):
                out.append(f'{i}번 화면 [{who}] 객관식의 물음 글(prompt)은 수식이 안 됨 → 바로 위 메모로')
            if kind == 'table' and c.get('columnHeaders') and c.get('rowIds') and 'cellEditable(0,1)' not in sc.replace(', ', ','):
                first = c['rows'][c['rowIds'][0]]
                if first and not str(c['cells'].get(first[0], {}).get('content', '')).strip():
                    out.append(f'{i}번 화면 [{who}] 표의 왼쪽 위 빈 칸에 글자가 써짐 → cellEditable(0,1): false')
            if re.search(r'\w+\.pressCount\b', sink(sc, 'correct') or ''):
                out.append(f'{i}번 화면 [{who}] correct에 pressCount → 맞게 고친 뒤 다시 안 누르면 ✕. 지금 답만 봄(점수를 지키는 평가는 그대로)')
            st = c.get('calculatorState')
            ls = (st.get('expressions') or {}).get('list', []) if isinstance(st, dict) else []
            n = sum(1 for e in ls if isinstance(e, dict) and e.get('showLabel') and (e.get('label') or '').strip() and not e.get('hidden') and str(e.get('pointSize', '')) in ('0', '1', '0.1', '0.5'))
            if n:
                out.append(f'{i}번 화면 [{who}] 글자만 놓은 듯한 점 {n}개에 hidden이 없음 → 작은 점이 보임. hidden: true와 labelOrientation')
    S = copy.deepcopy(steps)
    for i, a, why in feedback_timing.wait(S):
        if why == '넣음':
            out.append(f'{i}번 화면 [{a}] 누른 직후 반대 안내가 스칠 수 있음 → feedback_timing.py의 wait')
    for i, a, _ in feedback_timing.ready(S, dry=True) + feedback_timing.cross(S):
        out.append(f'{i}번 화면 [{a}] 새로 고친 직후 그래프 값이 없어 반대 안내가 스칠 수 있음 → feedback_timing.py의 ready')
    return out


def warn(steps):
    """건수에 넣지 않는 경고"""
    out = new_warn(steps)
    cs = [(i, k, c) for i, s in enumerate(steps, 1) for k, c in comps(s.get('root', {}))]
    scripts = {c['alias']: c.get('script') or '' for _, _, c in cs if c.get('alias')}
    btn = {}
    for i, k, c in cs:
        if k == 'action-button' and c.get('alias'):
            var = dict(statements(c.get('script') or ''))
            if 'resetOnChange' in var:
                btn[c['alias']] = (i, owners(expand(var['resetOnChange'], var)))
    for i, kind, c in cs:
        for b, (bi, watched) in btn.items():
            h = stale(c.get('script') or '', b, c.get('alias'), scripts, watched, i == bi)
            if h:
                out.append(f"{i}번 화면 [{c.get('alias') or kind}] {b}의 resetOnChange는 pressCount·lastValue를 안 되돌림 → {'·'.join(h)}에 '지금 값 = {b}.lastValue(…)' 견주기")
    for i, kind, c in cs:
        g = (c.get('calculatorState') or {}).get('graph') if isinstance(c.get('calculatorState'), dict) else None
        v = (g or {}).get('viewport') or {}
        if not all(isinstance(v.get(k), (int, float)) for k in ('xmin', 'xmax', 'ymin', 'ymax')) or g.get('squareAxes') is False:
            continue
        w, h = v['xmax'] - v['xmin'], v['ymax'] - v['ymin']
        if w > 0 and h > 0 and not 0.67 < w / h / 1.34 < 1.5:
            out.append(f"{i}번 화면 [{c.get('alias') or kind}] 가로 {w:g}, 세로 {h:g}인데 squareAxes가 false가 아님 → 잘리거나 납작할 수 있음, 화면으로 확인")
    ss = [(i, '화면 CL', s.get('script') or '') for i, s in enumerate(steps, 1)]
    for i, who, sc in ss + [(i, c.get('alias') or k, c.get('script') or '') for i, k, c in cs]:
        for ln in arith(sc):
            out.append(f'{i}번 화면 [{who}] CL에서 수끼리 셈을 그대로 씀(편집기 ⚠): {ln}')
    for i, kind, c in cs:
        sc = c.get('script') or ''
        if kind.endswith('multiple-choice') and c.get('showExplanation') and sink(sc, 'correct') and not sink(sc, 'readOnly'):
            out.append(f"{i}번 화면 [{c.get('alias') or kind}] 까닭 쓰기를 켠 객관식에 correct → 맞혀도 대시보드에 ●. 까닭을 끄고 readOnly 글 칸을 따로 둠")
    for i, kind, c in cs:
        st = c.get('calculatorState')
        if isinstance(st, dict):
            ls = [e['latex'] for e in (st.get('expressions') or {}).get('list', []) if isinstance(e, dict) and e.get('latex')]
            for l in const_answer(c.get('script') or '', ls):
                out.append(f"{i}번 화면 [{c.get('alias') or kind}] 학생 답이 수뿐이면 깨지는 판정(gotchas.md 8절): {l[:60]}")
    for i, s in enumerate(steps, 1):
        txt = json.dumps(s, ensure_ascii=False)
        for kind, c in comps(s.get('root', {})):
            hit = locked(c, txt) if kind == 'table' else []
            if hit:
                out.append(f"{i}번 화면 [{c.get('alias') or kind}] 미리 채워 학생이 못 고치는 칸을 CL이 읽음(학생이 고칠 칸이면 cellEditable(i,j): true): {', '.join(hit)}")
    return out


def locked(t, txt):
    """fullyEditable이 아닌 표에서 값을 미리 넣어 둔 칸을 CL이 읽는 곳. cellEditable을 켠 표는 뺌"""
    if t.get('fullyEditable') or re.search(r'cellEditable\(\d+, ?\d+\): true', t.get('script') or ''):
        return []
    hit = []
    for i, r in enumerate(t.get('rowIds') or [], 0 if t.get('columnHeaders') else 1):
        for j, c in enumerate(t['rows'][r], 1):
            v = str(t['cells'].get(c, {}).get('content', ''))
            if v and re.search(re.escape(t.get('alias') or '?') + r'\.cell(?:NumericValue|Content)\(%d, ?%d\)' % (i, j), txt):
                hit.append(f'({i},{j})={v[:12]}')
    return hit


# 학생 식이 상수일 때 깨지는 판정
N = r'[A-Za-z](?:_(?:\{\w+\}|\w))?'                  # 이름 하나: T, K_{12}

def end(s, i):                                       # s[i]의 괄호가 닫히는 자리
    d = 0
    for j in range(i, len(s)):
        d += (s[j] in '([{') - (s[j] in ')]}')
        if d == 0: return j
    return len(s) - 1

def cut(s, names):                                   # names에 든 함수의 부름을 수 0으로 바꿈
    i = 0
    while (m := re.compile('(' + N + r')\(').search(s, i)):
        if m[1] in names: s = s[:m.start()] + '0' + s[end(s, m.end() - 1) + 1:]; i = m.start()
        else: i = m.end()
    return s

def const_answer(script, latexes):
    """학생 식이 모두 상수이면 리스트가 수 하나로 줄어 '세는 값'이나 [자리]가 깨지는 식을 돌려줌"""
    fn = set(re.findall(r'(?m)^\s*function\("([^"]+)"\)', script or ''))
    if not fn: return []
    ls = []
    for l in latexes:
        l = re.sub(r'\\left|\\right', '', l).replace('\\{', '{').replace('\\}', '}')
        l = re.sub(r'\\operatorname\{(\w+)\}|\\([A-Za-z]+)', lambda m: {'total': '#', 'length': '@'}.get(m[1] or m[2], '~'), l)
        ls.append(l.replace(' ', ''))
    defs, funs = {}, {}
    for l in ls:
        m = re.match('(' + N + r')(\([^()=]*\))?=(.*)', l)
        if m and m[1] not in fn: (funs if m[2] else defs)[m[1]] = (m[3], re.findall(N, m[2] or ''))
    dead = set(fn)                                   # 본문이 학생 함수뿐인 함수(H(x)=T(x)-1)도 상수가 됨
    for _ in funs:
        dead |= {k for k, (v, ps) in funs.items() if cut(v, dead) != v and not set(ps) & set(re.findall(N, cut(v, dead)))}
    def is_list(s, names):                           # total(…)·length(…)는 수 하나, V[3]도 수 하나
        while (m := re.search(r'[#@]\(', s)): s = s[:m.start()] + '0' + s[end(s, m.end() - 1) + 1:]
        s = re.sub('(?:' + N + r'|(?<=[)\]]))\[\w+\]', '0', s)
        return bool(re.search(r'\[', s)) or any(n in names for n in re.findall(N, s))
    def lists(kill):
        got, n = set(), -1
        while n != len(got):
            n = len(got)
            got |= {k for k, (v, _) in defs.items() if is_list(cut(v, dead) if kill else v, got)}
        return got
    var, con = lists(False), lists(True)             # 보통 때 리스트인 이름 / 상수를 써도 리스트인 이름
    def broken(l):
        for m in re.finditer(r'[#@]\(', l):
            a = l[m.end():end(l, m.end() - 1)]
            counts = ':' in a or m[0] == '@(' or ':' in defs.get(a, ('',))[0]      # total(U), U={…:1,0}도 봄
            if counts and is_list(a, var) and not is_list(cut(a, dead), con): return True
        return any(m[1] in var - con for m in re.finditer('(' + N + r')\[', l))
    return [o for o, l in zip(latexes, ls) if broken(l)]


GLUED = re.compile(r'\\(leq|geq|le|ge|cdot|pi|infty)([a-zA-Z]+)')
GLUED_OK = {'left', 'leq', 'leqslant', 'geq', 'geqslant', 'cdots', 'pitchfork', 'geqq', 'leqq', 'leadsto', 'leftarrow', 'leftrightarrow'}


def glued(o):
    """`\\le b`가 `\\leb`로 붙은 곳. 도형이 안 그려지는데 편집기 경고도 식 오류도 없음. 쉼표로 보이는 `\\,`도 함께 봄"""
    t = re.sub(r'\\+', lambda m: '\\', json.dumps(o, ensure_ascii=False))
    out = sorted({m.group(1) + m.group(2) for m in GLUED.finditer(t)} - GLUED_OK)
    return out + (['\\,'] if '\\,' in t else [])


def text_capture(script):                                # capture에 글을 담은 이름(수만 저장됨)
    out = []
    for m in re.finditer(r'(?m)^\s*capture\(\s*"([^"]+)"\s*\)\s*:(.*)$', script or ''):
        v = re.sub(r'(=|<|>)\s*"[^"$]*"', '', m[2])
        if re.search(r'(^|when .* )\s*\w+\.(cellContent\([^()]*\)|latex|content)\s*$', v.strip()): out.append(m[1]); continue
        w = None
        while w != v: w, v = v, re.sub(r'\w*\([^()]*\)', '', v)       # 함수에 넣은 글은 뺌
        if '"' in v: out.append(m[1])
    return out
def check(steps):
    out, seen = [], {}

    def add(i, who, msg):
        out.append(f'{i}번 화면 [{who}] {msg}')

    for i, s in enumerate(steps, 1):
        graded = False
        for kind, c in comps(s.get('root', {})):
            who = c.get('alias') or kind
            sc = c.get('script') or ''
            for g in glued(c):
                add(i, who, '수식의 \\, 가 학생 화면에 쉼표로 보임 → 뺌' if g == '\\,' else f'명령 뒤에 글자가 붙음: {g} → 빈칸을 넣음')
            flat = re.sub(r'\\+', lambda m: '\\', json.dumps(c, ensure_ascii=False))
            it = sorted(set(re.findall(r'\\operatorname\{[A-Z]{1,3}\}', flat)))
            if it:
                add(i, who, f'이탤릭으로 보임: {it[0]} → \\mathrm')
            if re.search(r'\$\{\s*\}', sc):
                add(i, who, '${}가 값 넣기로 읽혀 안내가 통째로 사라짐 → $를 뺌(역따옴표 안에 {}_{n})')
            a = c.get('alias')
            if a:
                if a in seen:
                    add(i, who, f'이름이 {seen[a]}번 화면과 겹침')
                seen[a] = i
            corr = sink(sc, 'correct')
            graded |= corr is not None
            if kind == 'input/graph' and c.get('exhibitMode'):
                if corr is not None:
                    add(i, who, '보기 전용 그래프의 correct는 대시보드가 무시함 → 답 칸에 걸기')
                if sink(sc, 'readOnly') is None and not c.get('_gallery'):   # 갤러리 안은 대시보드의 ●와 상관없음
                    add(i, who, '보기 전용 그래프에 readOnly: true 없음')
            if kind == 'multiple-choice' and c.get('enforceOptionSelected') and sink(sc, 'readOnly') is None:
                add(i, who, '처음부터 골라진 단추에 readOnly: true 없음 → 안 한 화면에도 ●')
            if kind == 'exhibit/text' and sink(sc, 'hidden') == 'true':
                add(i, who, '늘 숨긴 메모는 교사에게도 안 보임 → 답 칸의 warning')
            ph = sink(sc, 'placeholderLatex')
            if ph and HAN.search(ph):
                add(i, who, 'placeholderLatex에 한글 → 답으로 들어감')
            em = sink(sc, 'errorMessage')
            if em and 'isBlank' not in em:
                add(i, who, 'errorMessage가 빈칸일 때도 뜸 → when isBlank(this.latex) "" 먼저')
            if 'preventNextNavigationReason' in sc or 'playFeedback' in sc:
                add(i, who, '동작하지 않은 명령(preventNextNavigationReason·playFeedback)')
            if '**' in sc:
                add(i, who, 'CL 글에서는 **굵게**가 안 됨')
            for n in text_capture(sc):
                add(i, who, f'capture("{n}")에 글을 담음 → 수만 저장됨. 읽는 안내와 제출 막기가 통째로 깨짐')
            visible = ' '.join(re.findall(r'"([^"]*)"', sc))
            if kind == 'exhibit/text' and c.get('doc'):
                for t, v in texts(json.loads(c['doc'])):
                    visible += ' ' + v
                    if t == 'mq':
                        if not v.strip():
                            add(i, who, '빈 수식(편집기가 안 열릴 수 있음)')
                        for b in BAD_MQ:
                            if b in v:
                                add(i, who, f'수식에서 빈칸으로 나오는 명령 {b.strip()}')
                        if v.count('\\left') - v.count('\\leftarrow') - v.count('\\leftrightarrow') != v.count('\\right') - v.count('\\rightarrow'):
                            add(i, who, '\\left와 \\right 짝이 안 맞음')
            for b in bold_math([json.loads(c['doc']) if kind == 'exhibit/text' and c.get('doc') else None,
                                [ch.get('text', '') for ch in (c.get('choices') or {}).values()],
                                [str(ce.get('content', '')) for ce in (c.get('cells') or {}).values()]]):
                add(i, who, f'굵게 안의 수식 역따옴표는 글자 그대로 나옴 → 수식은 굵게 밖으로: {b[:30]}')
            for ch in (c.get('choices') or {}).values():
                visible += ' ' + ch.get('text', '')
            for ce in (c.get('cells') or {}).values():
                visible += ' ' + str(ce.get('content', ''))
            m = BAN and BAN.search(visible)
            if m:
                add(i, who, f'학생 화면에 쓰지 않기로 한 말: {m.group(0)}')
        bad = num_list(s.get('root', {}))
        if bad:
            add(i, '그래프', f'수 바로 뒤에 [ 가 와서 안 그려지는 식 {len(bad)}개(\\cdot을 넣기): {bad[0]}')
        for kind, c in comps(s.get('root', {})):
            bad = var_list(c)
            if bad:
                add(i, c.get('alias') or '그래프', f'수인 변수 바로 뒤에 [ 가 와서 안 그려지는 식 {len(bad)}개(\\cdot을 넣기): {bad[0]}')
        for l in graph_latex(s.get('root', {})):
            if re.search(r'\\ne(?![a-zA-Z])|\\neq|≠', l):
                add(i, '그래프', f'조건에 ≠를 씀 → 데스모스가 식 오류: {l[:50]}')
        ss = s.get('script') or ''
        if 'preventNextNavigationReason' in ss or 'playFeedback' in ss:
            add(i, '화면 CL', '동작하지 않은 명령(preventNextNavigationReason·playFeedback)')
        if BAN and BAN.search(s.get('title') or ''):
            add(i, '제목', '쓰지 않기로 한 말')
        tips = s.get('teacherTips') or {}
        tm = ''.join(v for _, v in texts(tips.get('teacher-moves', {})))
        if TIPS and not tm:
            add(i, '교사 팁', '교사 참고 사항이 없음')
        else:
            for w in TIPS:
                if w not in tm:
                    add(i, '교사 팁', f"'{w}'이 없음")
            if BOOKS and '쪽' in tm and not BOOKS.search(tm):
                add(i, '교사 팁', '쪽수가 어느 책인지 안 밝힘')
        if TIPS and graded and not tips.get('sample-responses'):
            add(i, '교사 팁', '채점하는 화면인데 예시 답변이 없음')
        for key, t in tips.items():
            for b in bold_math(t):
                add(i, '교사 팁', f'{key}의 굵게 안에 수식 역따옴표: {b[:30]}')
            for ty, v in texts(t):
                if ty == 'mq' and (not v.strip() or any(b in v for b in BAD_MQ)):
                    add(i, '교사 팁', f'{key}의 수식이 비었거나 안 되는 명령: {v[:30]}')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--ban')
    ap.add_argument('--tips', default='')
    ap.add_argument('--books')
    a = ap.parse_args()
    BAN, BOOKS = (re.compile(x) if x else None for x in (a.ban, a.books))
    TIPS = [w for w in a.tips.split(',') if w]
    n = 0
    for p in a.files:
        steps = json.load(open(p, encoding='utf8'))
        r = check(steps)
        n += len(r)
        print(f'{p}: {len(r)}건')
        for x in r:
            print('  -', x)
        for x in warn(steps):
            print('  경고', x)
    sys.exit(1 if n else 0)
