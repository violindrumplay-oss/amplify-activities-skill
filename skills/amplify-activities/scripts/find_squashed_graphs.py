# 그래프의 가로세로 눈금이 달라 원·정사각형·y=x가 눌려 보일 수 있는 화면을 찾는다. steps.json을 읽기만 한다.
# 쓰는 법: python -X utf8 find_squashed_graphs.py <steps.json> … [--all]   (--all은 눈금이 같은 그래프도 보임)
# 수 = 가로 눈금 1칸의 길이 / 세로 눈금 1칸의 길이. 1보다 작으면 세로로 길쭉, 크면 가로로 납작. 8% 넘게 다르면 보임
# 눈금이 달라도 되는 그래프(함수의 그래프, 통계)가 훨씬 많이 걸린다 → 모양이 중요한 화면만 사람이 고름. 고치는 법은 references/gotchas.md 8절
# 셈하는 법
#  - makeBounds가 있으면 그 범위 그대로 그려짐(squareAxes가 켜져 있어도. 학생 화면에서 봄)
#  - 없고 squareAxes가 false가 아니면 계산기가 눈금을 같게 맞춤 → 1
#  - 없고 squareAxes가 false면 저장된 viewport 그대로
#  - 늘 숨긴 그래프(hidden: true)와 3D 그래프는 뺌
import json, os, re, sys

# (배치, 몇째 칸) → 그림 틀의 가로:세로. 1366×768 학생 화면
FRAME = {('default', 0): 1.0, ('default', 1): 1.0,      # 478×478
         ('two-third', 0): 1.34}                        # 왼쪽 2/3 칸. 그림판과 그래프에서 잰 값
LIMIT = 0.08


def walk(o, col=0):
    """화면 안의 컴포넌트를 (종류, 내용, 몇째 칸)으로"""
    for k, v in (o or {}).items():
        if k == 'linearlayout':
            for i, c in enumerate(v.get('components', [])):
                yield from walk(c, i if v.get('mainType') == 'columns' else col)
        elif isinstance(v, dict):
            yield k, v, col


def calls(script):
    """script 안의 makeBounds(…)의 인수 넷씩"""
    script = re.sub(r'(?m)^\s*#.*$', '', script)
    for m in re.finditer(r'makeBounds\(', script):
        d, args, cur = 1, [], ''
        for ch in script[m.end():]:
            d += (ch in '([') - (ch in ')]')
            if d == 0:
                break
            if ch == ',' and d == 1:
                args.append(cur.strip())
                cur = ''
            else:
                cur += ch
        yield args + [cur.strip()]


def ratio(b):
    try:
        x0, x1, y0, y1 = map(float, b)
        return (x1 - x0) / (y1 - y0)
    except (ValueError, ZeroDivisionError, TypeError):
        return None


def look(p):
    """활동 하나의 그래프마다 한 줄: 화면, 이름, 배치, 칸, 틀, 범위들[(범위, 눌린 정도)]"""
    for i, s in enumerate(json.load(open(p, encoding='utf8')), 1):
        for kind, c, col in walk(s.get('root')):
            if kind not in ('input/graph', 'sketch'):
                continue
            sc, st = c.get('script') or '', c.get('calculatorState') or {}
            g = st.get('graph') or {}
            if re.search(r'(?m)^\s*hidden\s*:\s*true\s*$', sc) or 'threeDMode' in g or st.get('product') == 'graphing-3d' or g.get('product') == 'graphing-3d':
                continue
            lay = s.get('columnWidth') or '적히지 않음'
            v = g.get('viewport') or {}
            vp = [v.get(k) for k in ('xmin', 'xmax', 'ymin', 'ymax')]
            f = FRAME.get((lay, col))
            if kind == 'sketch' and lay != 'two-third':
                f = None        # 반반 화면의 그림판은 잰 기록이 없음
            bs = list(calls(sc))
            square = not bs and g.get('squareAxes') is not False and kind != 'sketch'
            out = []
            for b in bs or [vp]:
                r = ratio(b)
                # 가로 1칸 = 틀 너비/가로 범위, 세로 1칸 = 틀 높이/세로 범위
                out.append((b, 1.0 if square else r and (f / r if f else None), r))
            yield {'화면': i, '제목': s.get('title') or '', '이름': c.get('alias') or kind, '종류': kind, '배치': lay, '칸': col, '틀': f,
                   '범위': out, '맞춤': square, '그래프': c, '화면내용': s}


def off(r):
    return r is not None and max(r, 1 / r) > 1 + LIMIT


if __name__ == '__main__':
    n = {'본 그래프': 0, '눌림': 0, '바뀜': 0, '틀 비율 모름': 0}
    for p in (a for a in sys.argv[1:] if not a.startswith('--')):
        key = os.path.basename(os.path.dirname(os.path.abspath(p))) or p
        for d in look(p):
            n['본 그래프'] += 1
            tags = []
            for b, r, vr in d['범위']:
                if d['맞춤']:
                    continue
                b = [str(x) for x in b]
                if vr is None:
                    tags.append('바뀜 (' + ', '.join(b)[:110] + ')')
                elif d['틀'] is None:
                    tags.append(f"틀 비율 모름 (범위 {vr:.2f}:1)")
                elif off(r):
                    tags.append(f"{r:.2f} ({', '.join(b)})")
            tags = list(dict.fromkeys(tags))
            n['눌림'] += any(off(r) for _, r, _ in d['범위'])
            n['바뀜'] += any(t.startswith('바뀜') for t in tags)
            n['틀 비율 모름'] += any(t.startswith('틀') for t in tags)
            if tags or '--all' in sys.argv:
                print(f"{key} {d['화면']}번 [{d['이름']}] {d['배치']}/{d['칸'] + 1}째 칸: {' | '.join(tags) or '같음'}")
    print(' · '.join(f'{k} {v}' for k, v in n.items()))
