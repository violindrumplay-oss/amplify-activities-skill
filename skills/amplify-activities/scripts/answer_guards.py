#!/usr/bin/env python3
r"""답 칸을 막는 CL 조건을 문자열로 만들어 주는 함수. 까닭과 확인 정도는 references/answer-checking.md
쓰는 법 (steps_builder.py와 함께):
    from answer_guards import *
    c, v = cell('tb1', 1, 2)                                   # 표의 칸.  수식 답변은 field('eq1')
    button('btn1', f'a = {value(c, v)}\ncapture("a"): a\ndisabled: not({ok("a")})\nlabel: "확인"')
    table('tb1', rows, f'a = {value(c, v)}\ncorrect: {near("a", 3)}')
보기: python -X utf8 answer_guards.py      (조건을 몇 개 찍어 봄)

괄호 없는 함수 뒤의 곱(sin2x·x → sin(2x²))은 틀림으로 하지 않고 잠근 뒤 괄호를 쓰라고 한다: function_product. 두 가지로 막는다
  값(values)  맞는 답을 잘못 읽은 식의 값과 칸의 값이 같으면 잠금. 곱을 어떻게 써도 하나로 잡히므로 이것이 먼저
  글자(texts)  잘못 읽은 식이 학생이 정말 틀리게 쓸 만한 답(cos x, 3ln x, ln 49=2ln 7)과 값이 같을 때. 칸의 글자가 목록과 통째로 같을 때만 잠금. 답 하나에 꼴이 30~160개라 줄이 길어짐(분수를 곱하면 11KB쯤)
    import math
    p = function_product(c, values=[lambda x: math.sin(x**3)])                  # 식 칸: 맞는 답 sin2x·x²/2가 sin(x³)으로 읽힘
    p = function_product(c, texts=[r'-\cos2x\cdot \frac{1}{2}'])                # 글자로. 괄호·빈칸·역슬래시 꼴은 저절로 더함
    p = function_product(c, v=v, values=[math.log(8) + 1])                      # 수 칸: 잘못 읽은 값. 흔한 틀린 답과 값이 같으면(ln2·3 → ln 6) 그 답도 잠기니 texts로
    p = function_product(c, values=[lambda x, h: math.sin(h * x)], var='xh', at=((0.4, 1.1), (2.2, 0.7), (-1.3, 2.5)))
    button('btn1', f'{p}\ndisabled: isBlank({c}) or par or …')      이유 글:  when par "{PRODUCT_SAY}"      correct에도  not(par)
"""
import math as _m
import re as _re

BIG = 9999999999                # 못 읽는 칸과 빈칸을 나타내는 수. 답이 10억을 넘을 수 있으면 LIMIT과 함께 키움
LIMIT = 1000000000
INF = '1' + '0' * 30            # CL에 1e30이라고 쓰지 않음


def cell(table, i, j):
    """표의 칸: (글자, 값)"""
    return f'{table}.cellContent({i},{j})', f'{table}.cellNumericValue({i},{j})'


def field(alias):
    """수식 답변: (글자, 값). 자기 칸에서는 field('this')"""
    return f'{alias}.latex', f'{alias}.numericValue'


def not_number(c, v):
    """참이면 수가 아님(3x, 0x, y=3, 못 읽는 식, 빈칸). i를 받는 칸에는 쓰지 않음 [학생 화면]"""
    f = lambda x, at: f'simpleFunction({c}, "{x}").evaluateAt({at})'
    return (f'not(isUndefined(parseEquation({c}))) or isUndefined({v}) or isUndefined({f("x", 1)}) or '
            f'not({f("x", 1)} = {f("x", 2)}) or isUndefined({f("u", 1)})')


def value(c, v):
    """못 읽는 칸과 빈칸이면 BIG, 아니면 칸의 값. 이름 하나에 담아 잠금·이유 글·capture·correct에 함께 씀 [학생 화면]"""
    return f'when {not_number(c, v)} {BIG} otherwise {v}'


def ok(name):
    """value()를 담은 이름이 읽힌 수인지"""
    return f'{name} < {LIMIT} and {name} > -{LIMIT}'


def lock(c, v):
    """[제출] 칸: 비지 않았는데 수가 아님. errorMessage·submitDisabled·이유 메모가 함께 씀 [학생 화면]"""
    return f'not(isBlank({c})) and ({not_number(c, v)})'


def not_expression(c, var, at=(0.73, 2.6, -1.4, 7.3, -5.6)):
    """참이면 var에 대한 식이 아님(y=…, 다른 문자, 못 읽는 식). 넣어 본 수에서 모두 값이 없을 때만 [계산만], 등식 막기는 [학생 화면]"""
    return f'not(isUndefined(parseEquation({c}))) or (' + ' and '.join(f'isUndefined(simpleFunction({c}, "{var}").evaluateAt({a}))' for a in at) + ')'


def finite(expr, none='98765.432'):
    """evaluateAt의 값이 없거나 Infinity이면 none [학생 화면]"""
    return f'when isUndefined({expr}) or {expr} > {INF} or {expr} < -{INF} {none} otherwise {expr}'


def dec(x):
    """지수 꼴(1e-12) 없이 쓴 소수"""
    s = f'{x:.15f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def near(expr, answer, tol=1e-12):
    """참값과의 차가 tol·(1+|참값|)보다 작은지. answer는 파이썬 수(math.sqrt(7) 등)"""
    e = max(tol * (1 + abs(answer)), 2e-15 * (1 + abs(answer)))
    return f'({expr} > {dec(answer - e)} and {expr} < {dec(answer + e)})'


def same_text(c, forms):
    """칸의 글자가 문제의 식과 똑같은지. 역슬래시 한 번·두 번을 모두 봄(둘 다 참이라 한쪽만 있어도 됨 [학생 화면]) [크롬북]"""
    return ' or '.join(f'{c} = "{s}"' for s in dict.fromkeys(t for f in forms for t in (f, f.replace('\\', '\\\\'))))


def power_forms(base, exp):
    """밑과 지수에 괄호를 친 꼴까지. same_text에 넣음"""
    es = [f'{{{exp}}}', rf'{{\left({exp}\right)}}', f'{{({exp})}}'] + ([exp] if len(exp) == 1 else [])
    return [b + '^' + e for b in (base, rf'\left({base}\right)', f'({base})') for e in es]


def lower_only(c, low, up):
    """소문자만 쓰고 대문자는 없음. 물음이 대문자로 정한 칸에만 [학생 화면]"""
    has = lambda x: f'patterns.contains(patterns.literal("{x}")).matches({c})'
    return f'{has(low)} and not({has(up)})'


def degree_trig(c, v, calls=(), wrong=()):
    """도 단위 삼각비를 쓴 수 칸. calls: [('sin', 30), …] 문제에 나오는 함수와 각, wrong: 맞는 셈을 라디안으로 계산한 값들(예: 10*math.sin(30)) [학생 화면]
    맞는 답이 wrong과 겹치지 않는지 먼저 볼 것"""
    out = [f'patterns.contains(patterns.literal("{z}")).matches({c})' for f, a in calls for z in (rf'\\{f}\\left({a}\\right)', rf'\\{f}{a}')]
    out += [near(v, w, 1e-9) for w in wrong]
    if not out:
        raise ValueError('calls나 wrong 가운데 하나는 있어야 함')
    return ' or '.join(out)


AT = (0.7312, 2.6, -1.4, 7.3, -5.6)       # 식 칸에 넣어 보는 수
PRODUCT_SAY = '함수 뒤에 곱한 식이 함수 안의 식으로 읽히는 칸이 있다. `\\\\cos\\\\left(5x\\\\right)\\\\cdot x`처럼 함수에 괄호를 쓰시오.'          # CL의 글에 그대로 넣음. 예가 답이면 바꿀 것
NUMBER_PRODUCT_SAY = '함수 뒤에 곱한 수가 함수 안의 수로 읽히는 칸이 있다. `\\\\ln\\\\left(5\\\\right)\\\\cdot 3`처럼 함수에 괄호를 쓰시오.'      # 수 칸
_FUNC = _re.compile(r'\\(?:sin|cos|tan|sec|csc|cot|ln|log)(?![a-zA-Z])(?:_(?:\{[^{}]*\}|\w))?(?:\^(?:\{[^{}]*\}|\w))? *(?!\\left\(|\(| )')


def _end(s, i):
    """s[i:]에서 곱이 끝나는 자리: 같은 깊이의 +, -나 닫는 괄호 앞. 곱의 맨 앞과 · 바로 뒤의 부호는 곱에 듦"""
    d, k = 0, i
    while k < len(s):
        ch = s[k]
        if ch in '({[':
            d += 1
        elif ch in ')}]':
            if d == 0:
                return k - 6 if s[:k].endswith(r'\right') else k
            d -= 1
        elif ch in '+-' and d == 0 and k > i and not s[:k].rstrip().endswith(r'\cdot'):
            return k
        k += 1
    return k


def product_forms(text):
    r"""괄호 없는 함수 뒤의 곱을 쓴 답의 글자(LaTeX) 하나에서, 학생이 달리 칠 때의 글자를 모두 만듦. '\\sin2x\\cdot x'처럼 답 전체를 줌. 곱의 ·는 \\cdot으로
    곱한 식·분모·함수와 곱한 식·식 전체를 괄호로 묶은 꼴, · 없이 괄호만 쓴 꼴, \\cdot과 함수 이름 뒤의 빈칸이 있는 것과 없는 것, 역슬래시 한 번과 두 번
    함수에 괄호를 쓴 것(\\sin\\left(2x\\right)\\cdot x)은 바르게 읽히므로 받지 않음. 함수가 맨 뒤인 식(x\\ln x)도 넣지 말 것. 인수의 차례를 바꾼 답은 따로 넣음"""
    m = _FUNC.search(text)
    if not m:
        raise ValueError(f'괄호 없는 함수가 없음: {text}')
    wrap = lambda s: rf'\left({s}\right)'
    z = _end(text, m.start())
    head, prod, tail = text[:m.start()], text[m.start():z], text[z:]
    P = [prod]
    d, cut = 0, None
    for k, ch in enumerate(prod):                       # 함수 뒤, 괄호 밖의 첫 ·
        d += (ch in '({[') - (ch in ')}]')
        if d == 0 and prod.startswith(r'\cdot', k):
            cut = k
            break
    if cut is not None:
        f, b = prod[:cut], prod[cut + 5:].lstrip()
        B = [b, _re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', lambda q: rf'\frac{{{q[1]}}}{{{wrap(q[2])}}}', b)]
        B += [wrap(x) for x in B if not x.startswith(r'\left(')]
        P = [y for x in B for y in [rf'{f}\cdot {x}'] + ([f + x] if x.startswith(r'\left(') else [])]
    out = [text]
    for y in P:
        whole = head + y + tail
        out += [whole, head + wrap(y) + tail, wrap(whole)] + (['-' + wrap(whole[1:])] if whole[0] == '-' else []) + ([wrap(head + wrap(y) + tail)] if head + tail else [])
    more = []
    for t in out:
        for u in (_re.sub(r'\\cdot *(?![a-zA-Z ])', lambda q: r'\cdot', t), _re.sub(r'\\cdot *', lambda q: r'\cdot ', t)):
            more += [t, u, _re.sub(r'\\(sin|cos|tan|sec|csc|cot|ln|log) *(?=[\d\\])(?!\\left)', r'\\\1', u), _re.sub(r'\\(sin|cos|tan|sec|csc|cot|ln|log) *(?=[\d\\])(?!\\left)', r'\\\1 ', u)]
    return list(dict.fromkeys(w for t in dict.fromkeys(more) for w in (t, t.replace('\\', '\\\\'))))


def function_product(c, values=(), texts=(), var='x', at=AT, v=None, name='par'):
    r"""괄호 없는 함수 뒤의 곱을 함수 안으로 읽은 답이면 참인 이름 name을 만드는 CL 줄(들). 이 이름을 쓰는 스크립트마다 맨 앞에 넣음
    c: 칸의 글자(자기 칸에서는 'this.latex').  v: 수 칸이면 칸의 값.  한 컴포넌트에 칸이 둘이면 name을 다르게
    values: 맞는 답을 잘못 읽은 식(파이썬 함수). 수 칸이면 수. 맞는 답이나 흔한 틀린 답과 값이 같은 것은 넣지 않음 → texts로
    texts: 답 전체의 글자. product_forms가 달리 친 꼴을 더함
    var, at: 식의 문자와 넣어 볼 수. 문자가 둘이면 at에 쌍을 꼭 줌. 값이 있는 점이 둘은 되어야 함
    변수 하나인 식 칸과 수 칸의 값과 글자는 [학생 화면], 문자가 둘 이상인 칸의 값은 [계산만]. 식 칸의 sin2x(x)는 앱이 못 읽어 여기 안 걸리니 '읽을 수 없는 식'의 이유 글에도 괄호를 쓰라고 한다. 확인한 함수는 sin, cos, ln"""
    var = tuple(var)
    L, C, used = [], [], {}
    near_ = lambda e, a, tol: f'{e} > {a - tol:.12f} and {e} < {a + tol:.12f}'
    if v is not None:
        C += [f'({near_(v, a, 1e-9 * (1 + abs(a)))})' for a in values]
    elif values:
        pts = [p if isinstance(p, (tuple, list)) else (p,) for p in at]
        if any(len(p) != len(var) for p in pts):
            raise ValueError("문자가 둘이면 넣어 볼 쌍을 줄 것. 예: var='ab', at=((0.4, 1.1), (2.3, 0.7))")
        for f in values:
            V = []
            for i, p in enumerate(pts, 1):
                try:
                    a = f(*p)
                except (ValueError, ZeroDivisionError, OverflowError):
                    continue
                if isinstance(a, complex) or not _m.isfinite(a):
                    continue
                used[i] = ','.join(map(str, p))
                V.append(near_(f'{name}{i}', a, 1e-9 * (1 + abs(a))))
            if len(V) < 2:
                raise ValueError('값이 있는 점이 둘보다 적음. at을 답의 정의역 안의 수로')
            C.append('(' + ' and '.join(V) + ')')
        q = ', '.join(f'"{x}"' for x in var)
        for i, p in sorted(used.items()):
            e = f'simpleFunction({c}, {q}).evaluateAt({p})'
            L.append(f'{name}{i} = when {e} < {INF} and {e} > -{INF} {e} otherwise -98765')
    C += [f'{c} = "{t}"' for t in dict.fromkeys(t for s in texts for t in product_forms(s))]
    if not C:
        raise ValueError('values나 texts 가운데 하나는 있어야 함')
    return '\n'.join(L + [f'{name} = (' + ' or '.join(C) + ')'])


if __name__ == '__main__':
    c, v = cell('tb1', 1, 2)
    for name, s in (('수가 아님', not_number(c, v)), ('한 변수로', 'a = ' + value(c, v)), ('읽힘', ok('a')), ('√7', near('a', _m.sqrt(7))),
                    ('2^{-1} 그대로', same_text(c, power_forms('2', '-1'))), ('sin 30°', degree_trig(c, v, [('sin', 30)], [_m.sin(30)])),
                    ('x의 식이 아님', not_expression('eq1.latex', 'x')), ('sin2x·x²/2를 sin(x³)으로 읽음', function_product('eq1.latex', [lambda x: _m.sin(x ** 3)]))):
        print(f'# {name}\n{s}\n')
