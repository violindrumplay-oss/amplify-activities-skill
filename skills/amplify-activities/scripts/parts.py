# 학생 화면(PC)에서 확인한 꼴을 묶은 부품. 새로 짜지 말고 이것을 쓴다 (2026-12)
# build.py 첫 줄:  import sys; sys.path.insert(0, '<이 폴더>'); from parts import *
# steps_builder의 함수(step, note, text, mc, button, table, graph, gallery, ex, hid, label …)도 함께 들어온다
# 짜는 법은 references/predict-and-share.md, 점검은 check_build.py
import sys, json, re, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from steps_builder import *
import confirm_button as cb          # 갤러리 풀기의 [확인]
PUR, RED, LIGHT, PALE = '#6042a6', '#c92a2a', '#adb5bd', '#ff8787'
제출안내 = '(1)과 (2)에 모두 답한 뒤 맨 아래의 [제출]을 누르시오.'          # 친구 답이 안 보이는 칸(끝 화면). 마침이 맨 위 메모로 옮김
# 친구 답이 보이는 칸(peer=True)은 칸마다 [답변 공유]가 따로 있음(학생 화면에서 봄) → 안내를 쓰지 않음
설명칸안내 = '이 칸에 [제출]이 보여도 누르지 않아도 된다.'      # 갤러리의 글 칸(만들기, 풀기). [제출]은 때에 따라 보이기도 안 보이기도 함


def 말(script):
    """조건에 따라 바뀌는 글"""
    return note('', None, script)


def 그림판():
    """풀이용 흰 그림판. 무엇을 쓰라는 글을 꼭 함께 둠"""
    return {'sketch': {'version': 2, 'background': {'type': 'blank'}, 'enabledTools': {'points': False, 'line': True, 'pencil': True, 'math': True, 'text': True}, 'isColorPickerEnabled': True, 'isClearEnabled': True, 'isEraserEnabled': True, 'id': U()}}


def 바탕그림판(g):
    """그래프 부품(그림, graph)이 만든 것을 그림판의 바탕으로. 정사각형이라 낮은 화면에서는 아래가 처음에 안 보임 → ymin을 넉넉히"""
    o = g['input/graph']; k = 그림판()['sketch']
    k.update({'background': {'type': 'graph'}, 'calculatorState': o['calculatorState'], 'alias': o['alias']})
    return {'sketch': k}


def 고르기(alias, items, script=''):
    """가로로 놓인 고르기. 처음에는 아무것도 안 골라져 있음"""
    d = mc(alias, items, script)
    d['multiple-choice'].update({'choiceLayout': 'segment', 'enforceOptionSelected': False})
    return d


def 그림(alias, L, script, view, ticker=None):
    """보기 전용 그래프. 원이나 도형을 그릴 때는 돌려받은 것의 graph.squareAxes를 True로. view=(x0,x1,y0,y1). 축과 눈금을 끄므로 수직선()으로 그림"""
    c = graph(alias, L, script)
    s = c['input/graph']['calculatorState']
    s['graph'].update({'viewport': dict(zip(('xmin', 'xmax', 'ymin', 'ymax'), view)), 'showYAxis': False, 'showXAxis': False, 'showGrid': False, 'squareAxes': False})
    if ticker:
        s['expressions']['ticker'] = {'handlerLatex': ticker, 'minStepLatex': '50', 'playing': True, 'open': True}
    return c


def 수직선(lo, hi, step, y=0, h=.1, gap=.38, name='N'):
    """점이 실제로 가는 데까지만 그림. name은 그래프 안에서 겹치지 않게"""
    return [hid(rf'{name}=\left[{lo:g},{lo + step:g}...{hi:g}\right]'),
            ex(rf'\left({lo:g}+{hi - lo:g}t,{y:g}\right)', BLACK, lineWidth='2', parametricDomain={'min': '0', 'max': '1'}),
            ex(rf'x={name}\left\{{\left|y-{y:g}\right|<{h:g}\right\}}', BLACK, lineWidth='1.5'),
            label(rf'\left({name},{y - gap:g}\right)', '${%s}' % name, BLACK)]


def 고르는점(g, bt, lo, hi, step, y, view, 이름='내 예상: ${p}', up=.9, color=GREEN, half=True):
    """움직여서 예상을 정하는 점. 움직이기 전에는 [정하기]가 잠기고, 정한 뒤에는 제자리로 돌아옴. 이름표가 안 잘림.
    그래프 안에서 p, q, v를 씀(v=1이면 정한 뒤, q=정한 값). 정할 값은 0보다 커야 함(q>0으로 값이 왔는지 봄)
    돌려줌: 식(맨 끝에 붙임), 티커, CL(그래프 script에 붙임), 단추, 이유(단추 바로 아래에)"""
    assert lo > 0, 'lo가 0 이하이면 이 부품을 쓸 수 없음(q>0으로 값이 왔는지 봄)'
    s0 = round(lo - step, 6); gate = round(lo - step / 2, 6)
    x0, x1 = view[:2]
    assert s0 > x0, '처음 자리가 그림 밖. view의 왼쪽을 넓힘'
    txt = re.sub(r'\$\{[^}]*\}', '00', 이름)
    m = (sum(15 if ord(c) > 0x3000 else 8 for c in txt) / 2 + 6) / ((440 if half else 760) / (x1 - x0))
    L = [ex(f'p={s0:g}', slider={'hardMin': True, 'hardMax': True, 'min': f'{s0:g}', 'max': f'{hi:g}', 'step': f'{step:g}'}, hidden=True),
         hid('v=0'), hid('q=0'),
         ex(rf'\left(p,{y:g}\right)', color, pointSize='18', dragMode='X'),
         label(rf'\left(\min\left({x1 - m:.3g},\max\left(p,{x0 + m:.3g}\right)\right),{y + up:g}\right)\left\{{p>{gate:g}\right\}}', 이름, color)]
    ok = f'{g}.number("p") > {gate:g}'
    return {'식': L, '티커': r'\left\{v=1:\left\{q>0:p\to q\right\}\right\}',
            'CL': f'number("v"): when {bt}.pressCount > 0 1 otherwise 0\nnumber("q"): when {bt}.pressCount > 0 {bt}.lastValue("p") otherwise 0',
            '단추': button(bt, f'label: "정하기"\nhidden: this.pressCount > 0\ndisabled: not({ok})\ncapture("p"): {g}.number("p")'),
            '이유': 말(f'hidden: {bt}.pressCount > 0 or {ok}\ncontent: "점을 움직이면 [정하기]를 누를 수 있다."')}


def 세기(m, A, lo, hi, step):
    """자료 A(목록)를 step 간격의 자리에 모아 셈 → 목록 m"""
    k = round(1 / step)
    return hid(rf'{m}=\left[\operatorname{{total}}\left(\left\{{\operatorname{{round}}\left({k}{A}\right)=j:1,0\right\}}\right)\operatorname{{for}}j=\left[{round(lo * k)}...{round(hi * k)}\right]\right]')


def 쌓은점(m, y, color, lo, hi, step, 높이=3.2, 간격=.36, 아래='0', cond='', 함께=''):
    """세기()의 m을 자리마다 쌓아 그림. 학생이 많아도 높이를 넘지 않음. 아래: 이미 쌓인 수의 목록(그 위에 이어 쌓음)
    m과 아래는 'm' 또는 'm+n'처럼 목록의 식.
    **색이 다른 점을 이어 쌓을 때는 모두 같은 함께='m+n'(전부 더한 목록)을 줌.** 안 주면 색마다 간격이 달라 겹침"""
    assert 아래 == '0' or 함께, '색이 다른 점을 이어 쌓을 때는 함께= 를 줌'
    k = round(1 / step); n = round((hi - lo) * k) + 1
    at = lambda e: '+'.join(rf'{x}\left[i\right]' for x in e.split('+')) if e != '0' else '0'
    d = rf'\min\left({간격:g},\frac{{{높이:g}}}{{\max\left(\max\left({함께 or m}\right),1\right)}}\right)'
    return ex(rf'\left[\left(\frac{{i+{round(lo * k) - 1}}}{{{k}}},{y:g}+{d}\left(r-0.3\right)\right)\left\{{{at(아래)}<r\le {at(m)}\right\}}\operatorname{{for}}i=\left[1...{n}\right],r=\left[1...60\right]\right]{cond}', color, pointStyle='POINT', pointSize='9')


def 모집단(name, 도수, 첫값=0):
    """도수 목록 → 값의 목록(첫값, 첫값+1, …). 모두 10000개 안쪽으로"""
    n = sum(도수); assert n <= 10000
    c = [sum(도수[:i + 1]) for i in range(len(도수))]
    return hid(rf'{name}=\left[\operatorname{{total}}\left(\left\{{\left[{",".join(map(str, c))}\right]<i:1,0\right\}}\right)+{첫값}\operatorname{{for}}i=\left[1...{n}\right]\right]')


def 표본평균(a, M, n, 씨앗더하기=0):
    """학생마다 다른 비복원추출의 평균. 그래프 script에 씨앗CL을 넣음. 새로 고쳐도 그대로. 단추에는 disabled: not(g.number("a") > 0)"""
    return hid(rf'{a}=\left\{{s>0:\operatorname{{round}}\left(\operatorname{{mean}}\left(\operatorname{{shuffle}}\left({M},s+{씨앗더하기}\right)\left[1...{n}\right]\right),2\right),0\right\}}')


씨앗CL = 'number("s"): randomGenerator().int(1,1000000)'


def 모으기(name, bt, key, 처음만=True):
    """반의 값을 목록으로. 그래프에 hid(name=[98765])를 두고, 자기 답도 들어감을 글에 밝힘"""
    return f'numberList("{name}"): aggregate({bt}.' + (f'history("{key}").elementAt(1))' if 처음만 else f'lastValue("{key}"))')


def 그래프단추(x, y, 글, 동작, color=BLUE, side='below', size='34'):
    """그래프 안에서 누르는 단추. 동작: r'n\\to n+1,z\\to 3'. 누른 상태는 새로 고쳐도 남고 CL이 number로 읽음(학생 화면에서 봄).
    숨길 때는 자리를 그림 밖으로 보냄: y를 y-20\\left(1-o\\right)로(학생 화면에서 봄). 조건을 붙여 숨기는 것은 안 봄"""
    return ex(rf'\left({x},{y}\right)', color, pointSize=size, label=글, showLabel=True, labelOrientation=side, dragMode='NONE', clickableInfo={'enabled': True, 'latex': 동작})


def 묶기(W, 값, n, 많아야=7):
    """한 학생의 여러 값을 수 하나로 묶는 동작. 값은 1~99의 자연수(0이 있으면 1을 더해 묶음). n은 지금까지 묶은 수, 일곱까지.
    n을 늘리는 동작(n→n+1)은 따로 함께 적음. 묶은 수 W를 단추에 capture하고 모으기(…, 처음만=False)로 모음"""
    return rf'{W}\to\left\{{{n}<{많아야}:100{W}+{값},{W}\right\}}'


def 펼치기(A, P):
    """모으기로 받은 묶은 수의 목록 P → 값의 목록 A. 처음 값 98765가 세어지지 않게 함"""
    return hid(rf'{A}=\left[\operatorname{{mod}}\left(\operatorname{{floor}}\left(\frac{{\left\{{P\left[i\right]=98765:0,P\left[i\right]\right\}}}}{{100^{{j}}}}\right),100\right)\operatorname{{for}}i=\left[1...\operatorname{{length}}\left(P\right)\right],j=\left[0...6\right]\right]'.replace('P\\left', P + '\\left').replace('\\left(P\\right)', '\\left(' + P + '\\right)'))


def 수아님(칸, 값=None):
    """수만 쓴 칸이 아니면 참(빈칸, 등호, 문자, 못 읽음). 칸: 'tb.cellContent(1,2)'. 표 안의 칸에 씀"""
    v = 값 or 칸.replace('cellContent', 'cellNumericValue')
    f = lambda t: f'simpleFunction({칸}, "{t}").evaluateAt'
    return f'(not(isUndefined(parseEquation({칸}))) or isUndefined({v}) or isUndefined({f("x")}(1)) or not({f("x")}(1) = {f("x")}(2)) or isUndefined({f("u")}(1)))'


def 준비됨(*vals):
    """친구 카드의 값이 모두 왔는지. 글: when not(rdy) "불러오는 중이다." """
    return 'rdy = not(' + ' or '.join(f'isUndefined({v})' for v in vals) + ')\n'


def 소개글(한줄, 시간, 쓸때, 미리, 성취기준, 흐름, 수업=(), 답보기=(), 책=''):
    P = ['', '**수업 정보**', f'• 시간: {시간}분 (예상)', f'• 쓸 때: {쓸때}', f'• 미리 알 것: {미리}', *[f'• 성취기준: {s}' for s in ([성취기준] if isinstance(성취기준, str) else 성취기준)],
         '', '**활동의 흐름**', *[f'• {x}' for x in 흐름]]
    if 수업: P += ['', '**수업할 때**', *[f'• {x}' for x in 수업]]
    P += ['', '**학생 답 보기**', *[f'• {x}' for x in (답보기 or ['자동으로 채점하지 않는다. 글로 쓴 답을 읽고 판단한다. 예시 답변은 교사용 팁에 있다.'])]]
    P += ['', '**참고한 자료**', f'• {책}. 어느 교과서로 배워도 쓸 수 있다.', '• 화면, 글, 그래프는 새로 만들었다.']
    return '\n'.join([한줄] + P)


def 시도모으기(bt, key, n):
    """한 학생의 여러 시도를 반으로 모음. 돌려줌: (그래프 식, CL). J = 반의 시도를 모두 이은 목록. 안 온 자리는 98765라 쓸 때 거름"""
    P = [f'P_{{{k}}}' for k in range(1, n + 1)]
    return [hid(rf'{p}=\left[98765\right]') for p in P] + [hid(r'J=\operatorname{join}\left(' + ','.join(P) + r'\right)')], '\n'.join(f'numberList("{p}"): aggregate({bt}.history("{key}").elementAt({k}))' for k, p in enumerate(P, 1))


def 수만(칸):
    """수아님에 더해 6-2, 3+3처럼 더하거나 뺀 식이면 참. 쓴 글 뒤에 x를 곱해 x=2에서 값의 2배인지 봄. 2×3은 못 막음"""
    v = 칸.replace('cellContent', 'cellNumericValue'); g = f'simpleFunction("${{{칸}}}\\\\cdot x","x").evaluateAt(2)'
    d = r'simpleFunction("\\left|x-2y\\right|","x","y").evaluateAt(' + f'{g},{v})'
    return f'({수아님(칸)} or isUndefined({g}) or {d} > 0.000000001)'


def 여러개(alias, items, script=''):
    """여러 개 고르기를 단추 모양으로. 학생 화면에 '(해당하는 것을 모두 선택하세요.)'가 저절로 붙음"""
    d = mc(alias, items, script); d['multiple-choice'].update({'multipleChoiceType': 'multi', 'choiceLayout': 'buttons'})
    return d


def T(s):
    """짧게 쓴 식 → LaTeX. @이름은 \\operatorname, <<…>>는 조각식, |…|는 절댓값(겹치지 않게), *는 \\cdot"""
    s = re.sub(r'@(\w+)', r'\\operatorname{\1}', s).replace('*', r'\cdot ')
    for a, b in (('(', r'\left('), (')', r'\right)'), ('[', r'\left['), (']', r'\right]'), ('<<', r'\left\{'), ('>>', r'\right\}'), ('<=', r'\le '), ('>=', r'\ge ')): s = s.replace(a, b)
    return re.sub(r'\|([^|]*)\|', r'\\left|\1\\right|', s)


def 마침(no, title, blurb, steps, out='.', 따로=()):
    """활동.json과 학생글.md를 쓰고 점검을 돌림. '막음'이 있으면 올리지 않음. 따로: (1)의 상황을 (2)에서 쓰지 않는 화면 번호"""
    import number_place; number_place.고침(steps, 따로)
    import subprocess
    a = {'no': no, 'title': title, 'blurb': blurb, 'steps': steps}; p = os.path.join(out, '활동.json')
    json.dump([a], open(p, 'w', encoding='utf8'), ensure_ascii=False)
    subprocess.run([sys.executable, '-X', 'utf8', os.path.join(HERE, 'student_text.py'), os.path.join(out, '학생글.md'), p])
    return subprocess.run([sys.executable, '-X', 'utf8', os.path.join(HERE, 'check_build.py'), p]).returncode
