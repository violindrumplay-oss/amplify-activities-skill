# 메모·안내·표 머리글에 보통 글꼴로 쓴 낱글자를 수식 글꼴로 바꾼다: x좌표 → `x`좌표, 점 A → 점 `\mathrm{A}`, f(a) → `f(a)`
# 쓰는 법: from math_letters import fix; fix(steps)   (화면 JSON을 그 자리에서 고침). 역따옴표 안, ${ } 안, 단추·제출 안내(수식이 안 되는 곳)는 건드리지 않음
# 한계: 사람·팀 이름표로 쓴 A, B도 점으로 본다. 고친 뒤 학생 글을 뽑아 읽는다. 배열에 없는 글자는 PT에 더한다
import json, re
PT = re.compile(r'(?<![A-Za-z0-9\\])(AB|[ABPQ]|f\(a\)|[xypqkabmc])(?![A-Za-z0-9(])')
def one(s, bs):  # 역따옴표 밖의 글 한 토막
    return ''.join(p if i % 2 else PT.sub(lambda m: '`' + (bs + 'mathrm{' + m[1] + '}' if m[1].isupper() else m[1]) + '`', p) for i, p in enumerate(re.split(r'(\$\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})', s)))
def split(s):  # 역따옴표로 나누되 ${ } 안은 건너뜀
    o, cur, d = [], '', 0
    for i, c in enumerate(s):
        if c == '{' and (d or s[i-1] == '$'): d += 1
        elif c == '}' and d: d -= 1
        if c == '`' and not d: o.append(cur); cur = ''
        else: cur += c
    return o + [cur]
def lit(s): return s if not re.search('[가-힣]', s) else '`'.join(p if i % 2 else one(p, '\\\\') for i, p in enumerate(split(s)))
def script(t):  # CL의 따옴표 글만. "…${gC.number("a")}…"처럼 겹친 따옴표를 셈
    o, i = '', 0
    while i < len(t):
        if t[i] != '"': o += t[i]; i += 1; continue
        j, d = i + 1, 0
        while d or t[j] != '"':
            if t[j] == '\\': j += 1
            elif t[j] == '{' and (d or t[j-1] == '$'): d += 1
            elif t[j] == '}' and d: d -= 1
            j += 1
        o += '"' + lit(t[i+1:j]) + '"'; i = j + 1
    return o
def para(ns):
    r = []
    for n in ns:
        if n.get('type') != 'text' or n.get('marks'): r.append(n); continue
        for i, p in enumerate(one(n['text'], '\\').split('`')):
            if p: r.append({'type': 'mq', 'content': [{'type': 'text', 'text': p}]} if i % 2 else {'type': 'text', 'text': p})
    return r
def doc(d):
    if d.get('type') == 'paragraph' and d.get('content'): d['content'] = para(d['content'])
    else: [doc(c) for c in d.get('content', [])]
def fix(x):
    if isinstance(x, list): [fix(v) for v in x]
    elif isinstance(x, dict):
        if 'exhibit/text' in x:
            n = x['exhibit/text']; d = json.loads(n['doc']); doc(d); n['doc'] = json.dumps(d, ensure_ascii=False)
            if n.get('script'): n['script'] = script(n['script'])
        elif 'table' in x:
            t = x['table']
            for c in t['rows'][t['rowIds'][0]]:
                h = t['cells'][c]
                if '`' not in h['content']: h['content'] = one(h['content'], '\\')
        else: [fix(v) for v in x.values()]
    return x
