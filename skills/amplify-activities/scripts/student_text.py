# 화면 JSON에서 학생에게 보이는 글만 화면마다 뽑는다(교사 팁과 소개 글은 뺌). wording-check.md 1절
# 쓰는 법: python -X utf8 student_text.py <출력.md> <활동.json>…   활동.json = [{"title":…, "steps":[화면 JSON…]}, …]
import json, re, sys
if len(sys.argv) < 3: print('쓰는 법: student_text.py 출력.md 활동.json …'); sys.exit(2)
OUT, SRC = sys.argv[1], sys.argv[2:]
def doc(o):
    if o.get('type') == 'mq': return '`' + ''.join(c['text'] for c in o['content']) + '`'
    if o.get('type') == 'text': return o['text']
    return ''.join(map(doc, o.get('content', []))) + ('\n' if o.get('type') == 'paragraph' else '')
out = []
def comp(c):
    for k, v in c.items():
        if k == 'exhibit/text':
            t = doc(json.loads(v['doc'])).strip()
            if t: out.append(t)
            for m in re.findall(r'"((?:[^"\\]|\\.)*[가-힣](?:[^"\\]|\\.)*)"', v.get('script', '')): out.append('  (상황에 따라 나오는 안내) ' + m)
            if 'xC.content' in v.get('script', ''): out.append('  (여기에 출제자가 쓴 글이 보임)')
        elif k == 'input/text': out.append('  [글 쓰는 칸]')
        elif k == 'table': out.append('  [표] ' + ' / '.join(' | '.join(v['cells'][x]['content'] or '(빈칸)' for x in v['rows'][r]) for r in v['rowIds']))
        elif k == 'input/graph': out.append('  [그림 속 이름표] ' + ', '.join(e['label'] for e in v['calculatorState']['expressions']['list'] if (e.get('label') or '').strip()))
        elif k == 'action-button': out.append('  [단추] ' + ''.join(re.findall(r'^label: "(.*)"', v.get('script', ''), re.M)))
        elif k == 'sketch': out.append('  [그림판]')
        elif k == 'challenge':
            for n, s in enumerate(v['activityConfig']['steps']): scr(s, ['출제자가 만드는 화면', '친구가 푸는 화면(출제자도 자기 글을 읽고 풂)'][n], '####')
def scr(s, h, lv='###'):
    out.append(f"\n{lv} {h}: {s['title']}")
    for col in s['root']['linearlayout']['components']:
        for c in col['linearlayout']['components']: comp(c)
for a in [a for f in SRC for a in json.load(open(f, encoding='utf8'))]:
    out.append(f"\n## {a['title']}")
    for i, s in enumerate(a['steps'], 1): scr(s, f'{i}번 화면')
open(OUT, 'w', encoding='utf8').write('\n'.join(out)); print(len('\n'.join(out)))
