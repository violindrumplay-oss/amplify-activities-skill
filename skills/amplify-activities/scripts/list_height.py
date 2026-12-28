# 식 목록이 보이는 계산기 화면에서, 목록이 키패드 단추에 가리는지 어림한다(1366×610 학생 화면, 1280×571 스크린샷의 세로 좌표)
# 쓰는 법: python -X utf8 list_height.py <steps.json 또는 [{title,steps}…]> …   502를 넘으면 '걸림'. 글자 폭으로 셈한 어림이라 눈으로 다시 본다
# 메모 = 28 + 24.4×줄 수, 슬라이더 76, 식 74, 시작 146 (2026-12-27 학생 화면에서 잰 수)
import json, sys

LIMIT = 502


def width(c):
    return 4 if c == ' ' else 12.9 if ord(c) > 0x2fff else 7.3


def lines(text):
    n = 0
    for p in text.split('\n'):
        x = 0
        n += 1
        for c in p:
            if x + width(c) > 300:
                n += 1
                x = 0
            x += width(c)
    return n


def graphs(o):
    if isinstance(o, dict):
        if 'calculatorState' in o:
            yield o
        for v in o.values():
            yield from graphs(v)
    elif isinstance(o, list):
        for v in o:
            yield from graphs(v)


def height(state):
    L = state['expressions']['list']
    secret = {e['id'] for e in L if e['type'] == 'folder' and e.get('secret')}
    y, items = 146, []
    for e in L:
        if e.get('secret') or e.get('folderId') in secret or e['id'] in secret:
            continue
        if e['type'] == 'text':
            n = lines(e.get('text', ''))
            h, k = 28 + 24.4 * n, f'메모 {n}줄'
        elif e.get('slider'):
            h, k = 76, '슬라이더 ' + e['latex']
        else:
            h, k = 74, e['type'] + ' ' + e.get('latex', '')[:30]
        y += h
        items.append((round(y), k))
    return round(y), items


def main(files):
    out = []
    for f in files:
        data = json.load(open(f, encoding='utf8'))
        acts = data if data and 'steps' in data[0] else [{'title': f, 'steps': data}]
        for a in acts:
            for i, s in enumerate(a['steps'], 1):
                for g in graphs(s):
                    if g.get('exhibitMode', True):   # 식 목록이 안 보이는 그래프
                        continue
                    out.append((*height(g['calculatorState']), a.get('title', ''), i))
    for y, items, title, i in sorted(out, key=lambda r: -r[0]):
        print(y, '걸림' if y > LIMIT else '', title, f'{i}번', items if y > LIMIT else '')
    return any(r[0] > LIMIT for r in out)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('쓰는 법: python -X utf8 list_height.py <steps.json> …')
    sys.exit(1 if main(sys.argv[1:]) else 0)
