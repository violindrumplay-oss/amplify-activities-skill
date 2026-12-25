# 계산으로 구한 값을 여유 없이 수와 비교하는 판정식의 후보를 찾는다(셈 오차로 경계에 놓인 맞는 답이 틀림이 될 수 있는 곳). steps.json을 읽기만 함
# 쓰는 법: python -X utf8 find_exact_boundaries.py <steps.json> …        까닭과 고친 꼴은 references/answer-checking.md 4.3
#   계산으로 구한 값 = 정의에 \frac, \sqrt, 곱, 거듭제곱, 함수 대입이 든 문자(다른 문자를 거쳐도). CL이 바로 보내는 수(정의가 수 하나)는 뺌
#   보는 곳: 그 그래프의 값을 CL이 number("…")로 읽는 문자와, 그 문자가 쓰는 문자의 정의에 든 { } 조건. 그림에만 쓰는 조건은 뺌
#   후보일 뿐임. 넘겨도 되는 것: 앞 갈래에서 |D|<…로 경계를 먼저 가른 것, 답의 개수나 표시 값을 비교한 것, 경계의 값이 답이 될 수 없는 것
import sys,os,json,re
from feedback_timing import comps
if len(sys.argv)<2: sys.exit('쓰는 법: python -X utf8 find_exact_boundaries.py <steps.json> …')
N=r'[A-Za-z](?:_\{\w+\}|_\w)?';num=r'-?\d+(?:\.\d+)?|-?\\frac\{\d+\}\{\d+\}'
DEF=re.compile(rf'^({N})(?:\\left\(({N}(?:,{N})*)\\right\))?=(.*)$',re.S)
CMP=re.compile(rf'(?:(?P<a>{num})(?P<o1><|>|\\le(?:q)?\s?|\\ge(?:q)?\s?))?(?<![\w}}|)])(?P<v>{N})(?P<o2><|>|\\le(?:q)?\s?|\\ge(?:q)?\s?)(?P<c>{num})(?![\w.^\\(])|(?P<a2>{num})(?P<o3><|>|\\le(?:q)?\s?|\\ge(?:q)?\s?)(?P<v2>{N})(?![\w^\\(<>{{])')
tot=0;seen=0
for f in sys.argv[1:]:
    k=os.path.basename(os.path.dirname(os.path.abspath(f)));seen+=1
    S=json.load(open(f,encoding='utf8'));CL='\n'.join(v.get('script') or '' for st in S for _,v in comps(st))
    for i,st in enumerate(S,1):
        for t,v in comps(st):
            L=[(e.get('latex') or '').replace(' ','') for e in (v.get('calculatorState') or {}).get('expressions',{}).get('list',[])]
            if not L or not v.get('alias'): continue
            D={}
            for l in L:
                m=DEF.match(l)
                if m and m[1] not in('x','y'): D[m[1]]=m[3]
            read=set(x.replace(' ','') for x in re.findall(rf'\b{v["alias"]}\.number\("([^"]+)"\)',CL)) & set(D)
            use=set();st2=list(read)
            while st2:
                q=st2.pop()
                if q in use: continue
                use.add(q);st2+=[w for w in set(re.findall(N,D[q])) if w in D]
            snap={w for l in L for w in re.findall(rf'^({N})\\left\({N},{N}\\right\)=\\left\\\{{\\left\|{N}\\right\|(?:<|\\le)',l)}
            safe=lambda q:any(D[q].startswith(w+'\\left(') for w in snap) or bool(re.fullmatch(r'\\operatorname\{total\}\\left\(\\left\\\{.*:1,0\\right\\\}\\right\)',D[q]))
            memo={}
            def calc(q,dep=0):
                if q in memo: return memo[q]
                memo[q]=False;d=D.get(q,'')
                r=bool(re.search(r'\\frac\{[^}]*[A-Za-z]|\\sqrt|\\cdot|\^|\\left\(',re.sub(r'\\left\\\{.*','',d) if d.startswith('\\left\\{') else d)) or bool(re.search(r':[^,]*(?:\\frac\{|\\sqrt|\\cdot)[^,]*[A-Za-z]',d))
                r=r or any(calc(w,dep+1) for w in set(re.findall(N,re.sub(r'(?:\\left\\\{|,)[^:,]*:','',d))) if w in D and w!=q)
                memo[q]=r;return r
            for q in sorted(use):
                hit=[]
                for m in CMP.finditer(D[q]):
                    w=m['v'] or m['v2'];lim=[float(x) for x in (m['a'],m['c'],m['a2']) if x and 'frac' not in x]
                    if not calc(w) or safe(w) or (lim and all(0<abs(x)<0.01 or abs(x)>5000 or re.fullmatch(r'-?\d+\.\d*?0*[1-9]\d{3,}',str(x)) for x in lim)): continue
                    hit.append(m[0]+f' ({w}={D[w][:60]})')
                if hit: tot+=1;print(k,f'{i}번',v['alias'],q,' | '.join(dict.fromkeys(hit))[:420])
print(f'본 활동 {seen}, 후보 {tot}')
print(r'CL에서 학생의 식·수를 정수와 바로 비교하는 곳은 셈식(근호의 곱 등)을 쓴 답에서만 문제가 됨 → 찾기: NumericValue\([^)]*\) ?(=|<|>) ?-?\d')
