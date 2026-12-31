# 화면 JSON에서 학생에게 보이는 글만 화면마다, 읽는 차례대로 줄 번호를 붙여 뽑는다(교사 팁과 소개 글은 뺌). wording-check.md 1절, 1-1절
# 쓰는 법: python -X utf8 student_text.py <출력.md> <활동.json>…   활동.json = [{"title":…, "steps":[화면 JSON…]}, …]
# 글 속의 값은 ○, 조건에 따라 나오는 글은 '(누르거나 고르거나 쓴 뒤에 나옴)'으로 나온다. 검수자에게 이 뜻을 알려 준다. CL로 채우는 표의 글은 안 나온다
# 차례: 왼쪽 단 위→아래, 오른쪽 단 위→아래. 식 목록이 보이는 계산기는 메모와 식도 뽑는다(비밀 폴더 안은 뺌)
import json, re, sys


def doc(o):
    if o.get('type') == 'mq':
        return '`' + ''.join(c['text'] for c in o['content']) + '`'
    if o.get('type') == 'text':
        return o['text']
    return ''.join(map(doc, o.get('content', []))) + ('\n' if o.get('type') == 'paragraph' else '')


def lines(s):
    return [x for x in s.split('\n') if x.strip()]


def comp(c, o):
    for k, v in c.items():
        s = v.get('script') or '' if isinstance(v, dict) else ''
        s = re.sub(r'\$\{(?:[^{}"]|"[^"]*")*\}', '○', s)      # 글 속의 값은 ○로
        if k == 'exhibit/text':
            o += lines(doc(json.loads(v['doc'])))
            if 'xC.content' in s:
                o.append('(여기에 친구가 쓴 글이 보임)')
            o += ['(누르거나 고르거나 쓴 뒤에 나옴) ' + m.replace('\n', ' ') for m in re.findall(r'"((?:[^"\\]|\\.)*[가-힣](?:[^"\\]|\\.)*)"', s)]
        elif k == 'input/text':
            o.append('(글 쓰는 칸)')
        elif k == 'sketch':
            o.append('(그림판)')
        elif k == 'action-button':
            o.append('(단추) ' + ''.join(re.findall(r'^label: "(.*)"', s, re.M)))
        elif k == 'table':
            o.append('(표) ' + ' / '.join(' | '.join(v['cells'][x]['content'] or '빈칸' for x in v['rows'][r]) for r in v['rowIds']))
        elif isinstance(v, dict) and 'calculatorState' in v:
            E = v['calculatorState']['expressions']['list']
            hid = {e['id'] for e in E if e.get('type') == 'folder' and e.get('secret')}
            if v.get('exhibitMode') is False:
                for e in E:
                    if e.get('folderId') in hid or e.get('secret'):
                        continue
                    if e.get('type') == 'text':
                        o += ['(식 목록의 메모) ' + x for x in lines(e.get('text', ''))]
                    elif e.get('latex'):
                        o.append('(식 목록의 식) ' + e['latex'])
            la = [e['label'] for e in E if (e.get('label') or '').strip()]
            if la:
                o.append('(그림 속 이름표. 처음부터 다 보이는 것은 아님) ' + ', '.join(la))
        elif k == 'multiple-choice':
            o.append('(고르기) ' + ' / '.join(v['choices'][x].get('text', '') for x in v['choiceIds']))
        elif k == 'challenge':
            for n, s1 in enumerate(v['activityConfig']['steps']):
                o.append(['▼ 출제자가 만드는 화면: ', '▼ 친구가 푸는 화면(출제자도 자기 것을 풂): '][min(n, 1)] + s1['title'])
                body(s1, o)
        else:
            o.append(f'(다른 요소 {k})')


def body(s, o):
    cols = s['root']['linearlayout']['components']
    for i, col in enumerate(cols):
        if len(cols) > 1:
            o.append(f'〈{["왼쪽", "오른쪽"][i] if len(cols) == 2 else i + 1} 단〉')
        for c in (col['linearlayout']['components'] if 'linearlayout' in col else [col]):
            comp(c, o)


def main(out, src):
    r = []
    for i, a in enumerate((a for f in src for a in json.load(open(f, encoding='utf8'))), 1):
        r.append(f"\n## {i}. {a['title']}")
        if not a['steps']:
            print('화면이 없음(글이 안 뽑힘):', a['title'])
        for n, s in enumerate(a['steps'], 1):
            o = []
            body(s, o)
            r.append(f"### {n}번 화면 제목: {s['title']}")
            r += [f'{j}. {x}' for j, x in enumerate(o, 1)]
    open(out, 'w', encoding='utf8').write('\n'.join(r))
    print(len('\n'.join(r)), '글자')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('쓰는 법: student_text.py 출력.md 활동.json …')
        sys.exit(2)
    main(sys.argv[1], sys.argv[2:])
