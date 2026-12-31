# 카드 정렬 화면의 JSON과 색 바탕 기준 카드 그림 (2026-12, 활동 27개). 짜는 법은 references/card-sort.md
# 쓰는 법: from card_sort import *
#   s, 정답 = card_step('경우의 수를 나타내는 식이 적힌 파란 카드에 상황 카드를 모으시오.', [('`_{5}\\mathrm{P}_{2}`', ['상황 1', …], ['이유 한 줄', …]), …], {'teacher-moves': '…'})
#   묶음 = (기준 카드, [카드, …], [카드마다 이유, …]). 글 속 수식은 `LaTeX`. 그래프 카드는 graph_card(식 목록, view, alt)
# 그림은 Edge나 Chrome의 창 없는 모드로 그린다(Windows의 PowerShell로 자름). 브라우저 자리는 환경 변수 CARD_BROWSER로 바꿈
import base64, hashlib, html, json, os, random, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps_builder import doc, ex, step, U
BLUE = '#1f4e9c'
BROWSERS = [os.environ.get('CARD_BROWSER', ''), 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe']
CSS = f'''body{{margin:0}}.c{{width:1200px;height:300px;margin-bottom:20px;background:{BLUE};color:#fff;display:flex;flex-direction:column;justify-content:center;align-items:center;font-family:'Malgun Gothic',sans-serif;font-weight:700;text-align:center;word-break:keep-all;text-wrap:balance;overflow:hidden}}
.t{{max-width:1110px;line-height:1.28}}.m{{font-family:'Cambria Math','Times New Roman';font-weight:400;white-space:nowrap}}.m b{{font-weight:400}}.m i{{font-style:italic;font-family:Cambria}}sub{{font-size:.68em;line-height:0}}'''
JS = '''document.querySelectorAll('.c').forEach(c=>{const t=c.querySelector('.t');for(let z=+c.dataset.z;z>=40;z-=2){t.style.fontSize=z+'px';const n=Math.round(t.offsetHeight/(z*1.28));if(t.scrollWidth<=1112&&n<=(z<=80?2:1)&&t.offsetHeight<=270)break}});'''


def _math(s):
    """아는 것만: \\mathrm{A}, \\Pi, \\times, 아래첨자, 소문자 변수. 모르는 명령이 있으면 멈춤"""
    s = re.sub(r'\\mathrm\{(\\Pi|[A-Z])\}', lambda m: '<b>' + m[1].replace('\\Pi', 'Π') + '</b>', s).replace(r'\times', ' × ')
    s = re.sub(r'_\{?(\w+)\}?', r'<sub>\1</sub>', s)
    assert '\\' not in s and '{' not in s, '기준 카드의 수식에 모르는 명령: ' + s
    return '<span class=m>' + re.sub(r'(?<![<\w/])([a-z])(?![\w>])', r'<i>\1</i>', s) + '</span>'


def big_card(t, folder=None):
    """기준 카드(색 바탕, 흰 글씨 1200×300 PNG). 같은 글은 folder에 둔 것을 다시 씀"""
    folder = folder or os.path.join(tempfile.gettempdir(), 'card_sort_png'); os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, hashlib.md5((t + CSS + JS).encode()).hexdigest()[:12] + '.png')
    if not os.path.exists(out):
        exe = next((b for b in BROWSERS if b and os.path.exists(b)), None); assert exe, 'Edge나 Chrome을 못 찾음. CARD_BROWSER에 자리를 적음'
        body = ''.join(_math(p) if k % 2 else html.escape(p) for k, p in enumerate(t.split('`')))
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            p = os.path.join(d, 'a.html'); shot = os.path.join(d, 'a.png')
            open(p, 'w', encoding='utf8').write(f'<!doctype html><meta charset=utf8><style>{CSS}</style><div class=c data-z={150 if re.fullmatch(r"`[^`]*`", t) else 96}><div class=t>{body}</div></div><script>{JS}</script>')
            subprocess.run([exe, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', '--window-size=1200,480', '--user-data-dir=' + os.path.join(d, 'u'), '--screenshot=' + shot, 'file:///' + p.replace('\\', '/')], capture_output=True, timeout=60)
            ps = "Add-Type -AssemblyName System.Drawing;$b=New-Object Drawing.Bitmap $env:CS_IN;$c=$b.Clone((New-Object Drawing.Rectangle 0,0,1200,300),[Drawing.Imaging.PixelFormat]::Format24bppRgb);$c.Save($env:CS_OUT);$c.Dispose();$b.Dispose()"
            subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True, env={**os.environ, 'CS_IN': shot, 'CS_OUT': out})
    return {'type': 'image', 'size': 'large', 'img': 'data:image/png;base64,' + base64.b64encode(open(out, 'rb').read()).decode(), 'alt': plain(t)}


def plain(c):
    """대시보드와 읽어 주기에 쓰일 글: 수식을 보통 글자로"""
    c = c.replace('`', '')
    for a, b in ((r'\\left|\\right|\\,|\\ ', ''), (r'\\(?:mathrm|vec|overline|operatorname|text)\{([^{}]*)\}', r'\1'), (r'\\sqrt\{([^{}]*)\}', r'√(\1)'), (r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'(\1)/(\2)'), (r'\\times', '×'), (r'\\Pi', 'Π'), (r'[\\{}_]', '')): c = re.sub(a, b, c)
    return c


def graph_card(exprs, view, alt, axes=True):
    """그래프 카드. view=(x0, x1, y0, y1), 가로:세로는 4:3. alt에는 정답을 적지 않음"""
    L = [{**e, 'id': str(i + 1)} for i, e in enumerate(exprs)]
    return {'graph': {'version': 11, 'graph': {'viewport': dict(zip(('xmin', 'xmax', 'ymin', 'ymax'), view)), 'showGrid': False, 'showXAxis': axes, 'showYAxis': axes, 'xAxisNumbers': False, 'yAxisNumbers': False, 'squareAxes': True}, 'expressions': {'list': L}}, 'alt': alt}


def _card(c, big):
    if isinstance(c, dict): return {'type': 'graph', 'size': 'large' if big else 'default', 'alt': c['alt'], 'calculatorState': c['graph']}
    if big: return big_card(c)
    bad = re.findall(r'\\(?:circ|cdots|ldots|cap|cup|subset|Leftrightarrow)(?![a-zA-Z])', c); assert not bad, ('화면에서 빈칸이 되는 기호', bad)
    return {'type': 'text', 'size': 'default', 'doc': json.dumps(doc(c), ensure_ascii=False), 'text': plain(c)}


def card_step(title, groups, tips, seed=1, alias='cs'):
    """돌려줌: (화면, 정답 글). title이 안내 글이 되므로 수식 없이 100자쯤까지"""
    assert '`' not in title and len(title) <= 122, '제목에는 수식을 못 쓰고 길면 잘림'
    cards, key, base, small, ans, n = {}, {'groupIds': [], 'groups': {}, 'hadResponse': True}, [], [], [], 0
    for g, (b, L, why) in enumerate(groups):
        assert len(L) == len(why), (b, '카드와 이유의 수가 다름')
        bi = f'b-{g}'; cards[bi] = _card(b, True); base.append(bi); ids = [bi]
        for c, w in zip(L, why):
            n += 1; i = f's-{n}'; cards[i] = _card(c, False); small.append(i); ids.append(i)
            ans.append(f'- {c["alt"] if isinstance(c, dict) else c} → {b["alt"] if isinstance(b, dict) else b}: {w}')
        key['groupIds'].append(f'g-{g}'); key['groups'][f'g-{g}'] = {'id': f'g-{g}', 'cardIds': ids, 'x': 20 + 210 * g, 'y': 20, 'collapsed': False}
    r = random.Random(seed); r.shuffle(base); r.shuffle(small)
    if len(cards) > 15: print('카드가', len(cards), '장. 14장 안팎이 알맞음')
    long = [c for _, L, _ in groups for c in L if isinstance(c, str) and len(c.replace('`', '')) > 60]
    if long: print('긴 카드', len(long), long[0][:40])
    s = step(title, [{'cardsort': {'cards': cards, 'cardIds': base + small, 'answerKey': key, 'id': U(), 'alias': alias}}], None, tips)
    return s, '\n'.join(ans)
