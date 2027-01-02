# 올리기 전 점검: 활동 여럿을 만들며 되풀이된 실수를 찾는다 (2026-12). 안에서 check_steps.py도 돌린다
# 쓰는 법: python -X utf8 check_build.py <활동.json> …     활동.json = [{"title", "blurb", "steps"}]
#   막음 = 고치기 전에는 올리지 않음(끝 코드 1) / 봄 = 사람이 보고 괜찮으면 넘어감. 넘어간 까닭을 기록에 적음
# 자기 규칙: --words <json> 또는 스킬 폴더의 local/check_words.json = {"ban": {"쓰지 않는 말": "바꿀 말"}, "names": ["가상 학생 이름", …]}. 없으면 말과 이름은 안 봄
# 여기서 0건이어도 화면을 눌러 보는 시험은 한다. 못 잡는 것은 many-activities.md 3절에
import sys, json, re, subprocess, os
SK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SK)
from number_place import 번호, 안내
_w = sys.argv[sys.argv.index('--words') + 1] if '--words' in sys.argv else os.path.join(SK, '..', 'local', 'check_words.json')
_r = json.load(open(_w, encoding='utf8')) if os.path.exists(_w) else {}
NAMES, BAN = _r.get('names', []), _r.get('ban', {})
KINDS = ('exhibit/text', 'input/graph', 'table', 'action-button', 'input/expression', 'input/text', 'multiple-choice', 'sketch', 'challenge')


def cols(root):
    """화면을 단으로 나눠 단마다 (종류, 내용)을 위에서부터"""
    def rows(o):
        if 'linearlayout' in o:
            return [x for c in o['linearlayout']['components'] for x in rows(c)]
        return [(k, o[k]) for k in KINDS if k in o]
    l = root['linearlayout']
    return [rows(c) for c in l['components']] if l.get('mainType') == 'columns' else [rows(root)]


def screens(steps):
    """(이름, 화면, 갤러리 안인지: ''·'만들기'·'풀기')"""
    for i, s in enumerate(steps, 1):
        yield f'{i}번', s, ''
        for c in cols(s['root']):
            for k, o in c:
                if k == 'challenge':
                    ss = o['activityConfig']['steps']
                    for j, t in enumerate(ss):
                        yield f'{i}번 갤러리 {"풀기" if j == len(ss) - 1 else "만들기"}', t, '풀기' if j == len(ss) - 1 else '만들기'


def doctext(d):
    if isinstance(d, str):
        d = json.loads(d)
    if d.get('type') == 'text':
        return d['text']
    t = ''.join(doctext(x) for x in d.get('content', []))
    return t + ('\n' if d.get('type') == 'paragraph' else '')


def sinks(script):
    """CL을 이름마다 나눔(글 속 줄바꿈은 이어 붙임)"""
    out, cur, q = [], '', False
    for ln in (script or '').split('\n'):
        new = not q and re.match(r'\s*([A-Za-z_]\w*(?:\([^)]*\))?)\s*(:|=)(?!=)', ln)
        if new:
            out.append(cur); cur = ln
        else:
            cur += '\n' + ln
        q ^= len(re.findall(r'(?<!\\)"', ln)) % 2 == 1
    out.append(cur)
    d = {}
    for x in out:
        m = re.match(r'\s*([A-Za-z_]\w*(?:\([^)]*\))?)\s*[:=]\s*(.*)', x, re.S)
        if m:
            d[m[1]] = m[2]
    return d


def strings(v):
    return re.findall(r'"((?:[^"\\]|\\.)*)"', v or '')


def student_text(cs):
    t = ''
    for c in cs:
        for k, o in c:
            if k == 'exhibit/text':
                t += doctext(o['doc']) + ' '.join(strings(sinks(o.get('script')).get('content'))) + '\n'
            elif k == 'action-button':
                t += ' '.join(strings(sinks(o.get('script')).get('label'))) + '\n'
            elif k == 'multiple-choice':
                t += ' '.join(x.get('text', '') for x in o['choices'].values()) + '\n'
            elif k == 'table':
                t += ' '.join(str(x.get('content', '')) for x in o['cells'].values()) + '\n'
    return t


def tips(s, k):
    t = s.get('teacherTips', {}).get(k)
    return doctext({'type': 'doc', 'content': t['content']['content']}) if t else ''


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def grams(t):
    t = re.sub(r'\d+', '#', re.sub(r'[^가-힣0-9]', '', t.replace('앞의 항에 더하는 수', '')))
    return {t[i:i + 5] for i in range(len(t) - 4)}


def graphs(where, cs, no, see):
    scripts = [(k, o) for c in cs for k, o in c]
    al = {o.get('alias') for _, o in scripts if o.get('alias')}
    for k, o in scripts:
        if k in ('input/graph', 'sketch'):
            for n in re.findall(r'(?m)^\s*(?:number|numberList|function|simpleFunction)\("(x|y|r|e|i|t|dt|\\\\theta|\\\\pi)"\)', o.get('script') or ''):
                (no if n in 'xyei' or 'pi' in n else see).append(f'{where} {o.get("alias", "")}: 그래프로 보내는 이름 {n}은 좌표나 상수로 읽힘 → 다른 이름으로')
    for _, o in scripts:
        for n in re.findall(r'(?m)^\s*(\w+)\s*=(?!=)', o.get('script') or ''):
            if n in al:
                no.append(f'{where} {o.get("alias", "")}: CL에서 지은 이름 {n}이 다른 것의 별명과 겹침 → 이름을 바꿈')
    for k, o in scripts:
        if k not in ('input/graph', 'sketch') or 'calculatorState' not in o:
            continue
        st = o['calculatorState']; L = st['expressions']['list']; vp = st['graph'].get('viewport') or {}
        sl = {}
        for e in L:
            m = re.match(r'([A-Za-z](?:_\{?\w+\}?)?)=(-?[\d.]+)$', e.get('latex', ''))
            if m and e.get('slider'):
                sl[m[1]] = (num(m[2]), num(e['slider'].get('min')), num(e['slider'].get('max')))
        half = len(cs) > 1
        if re.search(r'(?<!operatorname\{)\bdt\b', (st['expressions'].get('ticker') or {}).get('handlerLatex', '')):
            no.append(f'{where}: 티커의 dt가 안 읽힘 → \\operatorname{{dt}}로 씀(시간이 안 흘러 멈춰 있음. 식 오류로 안 나옴)')
        for e in L:
            lx = e.get('latex', '')
            m = re.search(r'(\\right\)|(?<![A-Za-z\\])t)\\left\[(?!1\.\.\.)', lx)
            if m:
                no.append(f'{where}: 괄호나 t 바로 뒤에 목록이 옴 → 목록에서 꺼내기로 읽혀 식 오류. 사이에 \\cdot을 씀 — {lx[max(0, m.start() - 20):m.end() + 12]}')
            pt = re.match(r'\\left\((.*),(.*)\\right\)(.*)$', lx)
            drag = e.get('dragMode') in ('X', 'Y', 'XY') and not e.get('hidden')
            if drag and (r'\left\{' in lx or r'\{' in lx):
                no.append(f'{where}: 움직일 점에 조건이 붙음 → 끌 수 없음. 조건을 떼고 티커로 되돌림(parts.고르는점) — {lx[:50]}')
            if drag and pt and e.get('showLabel') and e.get('label') and vp:
                v = pt[1] if pt[1] in sl else None
                if v:
                    w = 440 if half else 760
                    px = w / (vp['xmax'] - vp['xmin'])
                    txt = re.sub(r'\$\{[^}]*\}', '00', re.sub(r'`[^`]*`', 'AA', e['label']))
                    hw = sum(15 if ord(ch) > 0x3000 else 8 for ch in txt) * (num(e.get('labelSize')) or 1) / 2
                    for nm, val in zip(('처음 자리', '왼쪽 끝', '오른쪽 끝'), sl[v]):
                        if val is None:
                            continue
                        if (val - vp['xmin']) * px < hw - 4 or (vp['xmax'] - val) * px < hw - 4:
                            (no if nm == '처음 자리' else see).append(f'{where}: 움직이는 점의 이름표 "{e["label"]}"이 {nm}({val:g})에서 그림 밖으로 잘림 → parts.고르는점')
                            break
        for nm, (v0, a, b) in sl.items():       # 눈금은 넓은데 점은 못 가는 곳
            m = [re.match(r'N=\\left\[(-?[\d.]+)(?:,(-?[\d.]+))?\.\.\.(-?[\d.]+)\\right\]', e.get('latex', '')) for e in L]
            m = [x for x in m if x]
            dr = [e for e in L if e.get('dragMode') in ('X', 'XY') and e.get('latex', '').startswith(r'\left(' + nm + ',')]
            if m and dr and b is not None and (num(m[0][3]) > b or num(m[0][1]) < a):
                see.append(f'{where}: 눈금은 {m[0][1]}~{m[0][3]}인데 점은 {a:g}~{b:g}만 움직임')


def check(a):
    steps, no, see = a['steps'], [], []
    samples = {}
    for where, s, gal in screens(steps):
        cs = cols(s['root']); flat = [x for c in cs for x in c]; txt = student_text(cs)
        # 말
        for w, to in BAN.items():
            if w in txt or w in s.get('title', '') or (not gal and w in tips(s, 'teacher-moves') + tips(s, 'sample-responses')):
                no.append(f'{where}: 쓰지 않는 말 "{w}" → {to}')
        for m in re.finditer(r'(?m)^\s*(?:\(\d\) )?([가-힣]{2,3})[:：] ?[“"]', txt):
            if NAMES and m[1] not in NAMES:
                no.append(f'{where}: 가명 목록에 없는 이름 "{m[1]}"')
        if re.search(r'앞 화면|\d번 화면|앞에서 (?:구한|본)', txt):
            see.append(f'{where}: 앞 화면을 가리키는 말이 있음 → 이 화면만 읽어도 뜻이 서는지 봄')
        # 칸과 단추
        for c in cs:
            for i, (k, o) in enumerate(c):       # 물음의 번호와 전체 안내의 자리 → number_place.py
                t = doctext(o['doc']) if k == 'exhibit/text' else ''
                if re.search(r'(?m)^\s*' + 번호, t) and any(안내.search(x) and not re.match(r'\s*' + 번호, x) for x in t.split('\n')):
                    no.append(f'{where}: 전체 안내가 번호 붙은 물음과 같은 메모에 있음 → 맨 위 메모로 따로')
                if re.search(r'\n\s*' + 번호, t) and not re.match(r'\s*' + 번호, t) and i + 1 < len(c) and c[i + 1][0] == 'input/text':
                    see.append(f'{where}: 물음의 번호가 메모 중간에 있음 → 그 물음에만 쓰는 것이면 번호를 맨 앞으로, 함께 쓰는 상황이면 맨 위 메모로')
            tx = [o for k, o in c if k == 'input/text']
            if len(cs) > 1 and any(k == 'input/text' and o.get('showPeerResponses') for k, o in c[:-1]):
                no.append(f'{where}: 두 단 화면에서 친구 답이 보이는 글 칸은 단의 맨 아래에 있어야 함(아니면 저장되면서 친구 답이 꺼짐) → 뒤의 것을 칸 위로 옮김')
            own = [o for o in tx if not o.get('showPeerResponses')]
            if len(own) > 1 and not gal and '[제출]' not in txt:
                no.append(f'{where}: 한 단에 글 칸이 {len(own)}개인데 [제출]은 맨 아래 하나 → 맨 위 메모에 parts의 제출안내')
            if re.search(r'맨 아래의 \[답변 공유\]', txt):
                no.append(f'{where}: [답변 공유]는 칸마다 따로 있음 → "맨 아래의 [답변 공유]"라는 안내를 뺌')
            ch = next((o for cc in cols(steps[int(re.match(r'\d+', where)[0]) - 1]['root']) for k, o in cc if k == 'challenge'), None) if gal else None
            if gal == '만들기' and ch and not ch.get('authorSkipsResponse') and '[Submit' in txt:
                no.append(f'{where}: 낸 학생이 먼저 푸는 갤러리에서는 만들기의 단추가 [Submit …]이 아니라 [다음]')
            if gal == '풀기' and re.search(r'\[제출\](?!이 보여도)', txt):
                no.append(f'{where}: 풀기 화면의 글 칸에는 [제출]이 때에 따라 보임 → parts의 설명칸안내')
        if any(k == 'sketch' and (o.get('background') or {}).get('type') == 'blank' for k, o in flat) and '그림판' not in txt:
            no.append(f'{where}: 그림판이 있는데 무엇을 쓰라는 글이 없음')
        if gal == '만들기' and any(k == 'input/text' for k, o in flat) and '누르지 않아도' not in txt:
            no.append(f'{where}: 만들기의 글 칸에 [제출]이 따로 보일 수 있음 → parts의 설명칸안내')
        graphs(where, cs, no, see)
        # 단추
        al = {o.get('alias'): k for k, o in flat if o.get('alias')}
        for k, o in flat:
            if k != 'action-button':
                continue
            sk = sinks(o.get('script')); caps = {n: v for n, v in sk.items() if n.startswith('capture')}
            dis = sk.get('disabled', '')
            for n, v in caps.items():
                g = re.fullmatch(r'\s*(\w+)\.number\("([^"]+)"\)\s*', v)
                if g and f'{g[1]}.number("{g[2]}")' not in dis:
                    drag = '정하기' in sk.get('label', '')
                    (no if drag else see).append(f'{where} 단추 {o["alias"]}: 그래프의 값 {g[2]}을 담는데 ' + ('움직이지 않아도 눌림 → disabled에 움직였는지를 넣고 이유를 보임' if drag else '값이 왔는지 안 봄 → 학생이 쓴 답이면 쓴 칸에서 담고, 정해진 값이면 disabled에 넣음'))
        # 고르기에 따라 바뀌는 글의 길이
        for c in cs:
            for i, (k, o) in enumerate(c):
                if k != 'exhibit/text':
                    continue
                v = sinks(o.get('script')).get('content', '')
                ss = [x for x in strings(re.sub(r'\w+\.\w+\("[^"]*"\)', 'N', v)) if len(x) > 25]
                if 'isSelected' in v and len(ss) > 1 and any(q in ('action-button', 'multiple-choice') for q, _ in c[i + 1:]):
                    per = 38 if len(cs) > 1 else 60
                    n = [sum(-(-len(re.sub(r'\$\{[^}]*\}|`', '', p)) // per) or 1 for p in x.split('\\n')) for x in ss]
                    if max(n) != min(n):
                        see.append(f'{where}: 고르기에 따라 글이 {min(n)}~{max(n)}줄로 바뀌어 아래 단추가 오르내림 → 줄 수를 맞춤')
                far = [x for x in re.findall(r'(\w+)\.(?:number|cellNumericValue|cellContent|content)\b', v + ' '.join(sinks(o.get('script')).values())) if x not in {y.get('alias') for _, y in flat}]
                if gal == '풀기' and far and 'isUndefined' not in (o.get('script') or ''):
                    if re.search(r'\$\{', v) and 'pressCount' not in sinks(o.get('script')).get('hidden', ''):
                        see.append(f'{where}: 친구 카드를 연 직후 글에 undefined가 스칠 수 있음 → 값이 오기 전에는 "불러오는 중이다."')
        # 수준을 가르는 화면
        mv = tips(s, 'teacher-moves')
        if '이르렀는지 볼 수 있는 화면' in mv and not gal:
            if any(o.get('showPeerResponses') for _, o in flat):
                no.append(f'{where}: 수준을 가르는 화면인데 친구의 답이 보임')
            if '볼 답' not in mv or not re.search('머무는 답|어려운 답', mv):
                no.append(f'{where}: 수준을 가르는 화면의 팁에 "볼 답"과 "머무는 답(아직 어려운 답)"이 모두 있어야 함')
        if not gal:
            if not mv:
                no.append(f'{where}: 교사 팁이 없음')
            sm = tips(s, 'sample-responses')
            if not sm:
                see.append(f'{where}: 예시 답변이 없음')
            samples[where] = grams(sm)
    sys.path.insert(0, SK)
    from check_steps import arith
    for where, s, gal in screens(steps):
        for c in cols(s['root']):
            for k, o in c:
                cl = re.sub(r'"(?:[^"\\]|\\.)*"', '""', o.get('script') or '') if isinstance(o, dict) else ''
                if re.search(r'\b(when\s+when|otherwise\s+otherwise|and\s+and|or\s+or|and\s+or|not\s+not)\b', cl):
                    no.append(f'{where} {o.get("alias", "")}: CL에 같은 말이 겹침(when when 따위) → 편집기에서 오류')
                if isinstance(o, dict) and arith(o.get('script') or ''):
                    no.append(f'{where} {o.get("alias", "")}: CL에 + - * /를 그대로 씀 → 셈은 그래프에서 하거나 numericValue("${{a}}+${{b}}")')
    BADMQ = re.compile(r'\\(circ|cdots|ldots|cap|cup|subset|Leftrightarrow)(?![A-Za-z])')
    for where, s, gal in screens(steps):
        def deep(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ('label', 'script', 'text', 'content') and isinstance(v, str):
                        for m in re.findall(r'`([^`]*)`', v):
                            if re.search(r'\\int(?![_a-z])', m): no.append(f'{where}: 위끝과 아래끝이 없는 적분 기호는 회색 네모로 보임 → \\int_{{\\ }}^{{\\ }} — {m[:40]}')
                            if BADMQ.search(m):
                                no.append(f'{where}: 이 수식은 통째로 빈칸이 됨(∪, ∩, ∘은 글자로 씀) — {m[:40]}')
                    elif k == 'doc' and isinstance(v, str):
                        if BADMQ.search(v.replace('\\\\', '\\')):
                            no.append(f'{where}: 글의 수식에 빈칸이 되는 명령이 있음 — {BADMQ.search(v.replace(chr(92) * 2, chr(92)))[0]}')
                    else:
                        deep(v)
            elif isinstance(o, list):
                [deep(v) for v in o]
        deep(s['root'])
    # 같은 답을 두 번 쓰게 하는가: 예시 답변이 얼마나 겹치는지
    ks = list(samples)
    for i, p in enumerate(ks):
        for q in ks[i + 1:]:
            A, B = samples[p], samples[q]
            if min(len(A), len(B)) > 25:
                r = len(A & B) / min(len(A), len(B))
                if r > .2:
                    see.append(f'{p}과 {q}: 예시 답변이 {r:.0%} 겹침 → 같은 이유를 두 번 쓰게 하는지 봄')
    if not any('이르렀는지 볼 수 있는 화면' in tips(s, 'teacher-moves') for s in steps):
        see.append('수준을 가르는 화면이 없음(일부러면 기록에 적음)')
    return no, see


if __name__ == '__main__':
    bad = 0
    args = sys.argv[1:]
    if '--words' in args: k = args.index('--words'); del args[k:k + 2]
    if not args: sys.exit('쓰는 법: check_build.py <활동.json> … [--words <json>]')
    for p in args:
        acts = json.load(open(p, encoding='utf8'))
        for a in acts if isinstance(acts, list) else [acts]:
            no, see = check(a)
            print(f'■ {a["title"]}: 막음 {len(no)}, 봄 {len(see)}')
            for x in no: print('  막음', x)
            for x in see: print('  봄  ', x)
            bad += len(no)
            import tempfile
            with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf8') as f:
                json.dump(a['steps'], f, ensure_ascii=False)
            r = subprocess.run([sys.executable, '-X', 'utf8', SK + '/check_steps.py', f.name], capture_output=True, text=True, encoding='utf8')
            os.unlink(f.name); out = r.stdout.split('\n')
            print('  스킬 점검' + out[0].split('.json')[-1]); [print('  ' + x) for x in out[1:] if x.strip()]
            bad += r.returncode
    sys.exit(1 if bad else 0)
