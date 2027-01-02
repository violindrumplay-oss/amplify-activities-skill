# 물음의 번호와 전체 안내의 자리를 맞춤 (2027-01). parts.마침이 부름. 여러 번 돌려도 같음. 까닭은 screen-layout.md 2절
#   ① 전체 안내("식과 그림은 오른쪽 그림판에 …", "(1)과 (2)에 모두 답한 뒤 …")는 그 단의 맨 위 메모로 따로 뺌
#   ② (1)에만 쓰는 상황이면 (1)을 상황보다 앞에 붙임 → 따로=[화면 번호](사람이 읽고 정함). 함께 쓰는 상황은 번호 앞에 그대로 둠
#   ③ (2), (3)은 늘 그 메모의 맨 앞에 붙임
# 쓰는 법: python -X utf8 number_place.py <활동.json> [따로 볼 화면 번호 …]   → 그 파일을 고치고 바뀐 화면을 알려 줌(옛 판은 .bak)
import json, re, sys, uuid
번호 = r'\((\d)\)(?!과|,|~|의|에)'
안내 = re.compile(r'각 물음 아래의 칸|모두 답한 뒤|그림판에 .*(쓰시오|쓴다|나타내|나타낸다|써도 된다)')


def 글(p):
    return p['text'] if p.get('type') == 'text' else ''.join(글(x) for x in p.get('content', []))


def 앞글(p, old, new):
    """문단의 첫 글자들을 바꿈"""
    c = p['content']
    if old:
        assert c[0]['type'] == 'text' and re.match(old, c[0]['text']), 글(p)[:40]
        c[0]['text'] = re.sub('^' + old, '', c[0]['text'])
        if not c[0]['text']: c.pop(0)
    if new:
        if c and c[0]['type'] == 'text' and not c[0].get('marks'): c[0]['text'] = new + c[0]['text']
        else: c.insert(0, {'type': 'text', 'text': new})


def 단고침(L, 따로):
    """L: 한 단의 구성 요소 목록. 바뀌면 True"""
    빼낸, 바뀜 = [], False
    for o in L:
        t = o.get('exhibit/text')
        if not t or 'doc' not in t: continue
        s = isinstance(t['doc'], str); d = json.loads(t['doc']) if s else t['doc']
        P = d.get('content', []); 줄 = [글(p).strip() for p in P]
        n = next((i for i, x in enumerate(줄) if re.match(번호, x)), None)
        if n is None: continue
        I = [i for i, x in enumerate(줄) if 안내.search(x) and not re.match(번호, x)]
        m = re.match(번호, 줄[n])[1]
        if n > 0 and (따로 or m != '1') and [i for i in range(n) if i not in I]:
            첫 = [i for i in range(n) if i not in I][0]
            앞글(P[n], r'\s*\(\d\)\s*', ''); 앞글(P[첫], '', f'({m}) '); 바뀜 = True
        if I:
            빼낸 += [P[i] for i in I]; d['content'] = [p for i, p in enumerate(P) if i not in I]; 바뀜 = True
        t['doc'] = json.dumps(d, ensure_ascii=False) if s else d
    if 빼낸:
        본 = next(o['exhibit/text'] for o in L if 'exhibit/text' in o and 'doc' in o['exhibit/text'])
        새 = {k: v for k, v in 본.items() if k not in ('script', 'alias', 'doc')}
        새['id'] = '@' if 본.get('id') == '@' else str(uuid.uuid4())
        d = {'type': 'doc', 'content': 빼낸}
        새['doc'] = json.dumps(d, ensure_ascii=False) if isinstance(본['doc'], str) else d
        L.insert(0, {'exhibit/text': 새})
    return 바뀜


def 고침(steps, 따로=()):
    """바뀐 화면의 번호를 돌려줌. 갤러리 안은 건드리지 않음"""
    out = []
    for i, s in enumerate(steps, 1):
        l = s['root']['linearlayout']
        C = [c['linearlayout']['components'] for c in l['components'] if 'linearlayout' in c] if l.get('mainType') == 'columns' else [l['components']]
        if any([단고침(c, i in 따로) for c in C]): out.append(i)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit('쓰는 법: number_place.py <활동.json> [따로 볼 화면 번호 …]')
    p = sys.argv[1]; t = open(p, encoding='utf8').read(); d = json.loads(t)
    for a in d if isinstance(d, list) else [d]: print(a.get('title', ''), '바뀐 화면', 고침(a['steps'], [int(x) for x in sys.argv[2:]]))
    open(p + '.bak', 'w', encoding='utf8').write(t); json.dump(d, open(p, 'w', encoding='utf8'), ensure_ascii=False)
