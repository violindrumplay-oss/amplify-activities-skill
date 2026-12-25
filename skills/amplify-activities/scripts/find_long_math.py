# 단의 너비를 넘어 오른쪽이 잘릴 수 있는 한 줄짜리 긴 수식 찾기(메모·표·보기·CL 글). steps.json을 읽기만 함
# 쓰는 법: python -X utf8 find_long_math.py <steps.json> … [--min 0.95]       까닭은 references/screen-layout.md 4절
# 너비는 글자 크기의 배수로 어림한 것. 크롬북 1024×768에서 반쪽 단은 18.3이 잘리고 16.9는 안 잘렸고, 1/3쪽 단은 12.1이 잘렸다
# 2/3쪽과 온폭의 값은 비례로 셈한 어림(확인 안 함). 표의 칸은 단 전체로만 견주니 칸이 좁으면 따로 본다. 후보일 뿐이라 화면으로 확인한다
import json,os,re,sys
sys.stdout.reconfigure(encoding='utf8')
FN={'log','sin','cos','tan','ln','lim'}
def grp(s,i):  # s[i]에서 묶음 하나: (안쪽, 다음 자리)
    if i>=len(s): return '',i
    if s[i]!='{':
        m=re.match(r'\\[A-Za-z]+|.',s[i:],re.S);return m[0],i+len(m[0])
    d=0
    for j in range(i,len(s)):
        d+=(s[j]=='{')-(s[j]=='}')
        if d==0: return s[i+1:j],j+1
    return s[i+1:],len(s)
def w(s):
    t=0;i=0
    while i<len(s):
        c=s[i]
        if c=='\\':
            m=re.match(r'\\([A-Za-z]+|.)',s[i:],re.S)
            if not m: break
            n=m[1];i+=len(m[0])
            if n in('frac','dfrac'): a,i=grp(s,i);b,i=grp(s,i);t+=0.9*max(w(a),w(b))+0.3
            elif n=='sqrt':
                if s[i:i+1]=='[': i=s.index(']',i)+1
                a,i=grp(s,i);t+=w(a)+0.8
            elif n in('left','right','displaystyle','mathrm','operatorname','overline','text'): pass
            elif n in('sum','int'):
                u=0
                while s[i:i+1] in('_','^') and i<len(s): a,i=grp(s,i+1);u=max(u,0.7*w(a))
                t+=max(1.4,u)+0.2
            elif n in FN: t+=0.5*len(n)+0.2
            elif n in('times','cdot','le','ge','ne','div','pm','leq','geq','neq'): t+=1.0
            elif n in('cdots','dots','ldots'): t+=1.2
            elif n in' ,;:!': t+=0.3
            else: t+=0.6
            continue
        if c in'^_': a,i=grp(s,i+1);t+=0.7*w(a);continue
        i+=1
        if c in'{} ': continue
        t+=1.0 if c in'+-=<>≤≥≠×·' else 1.2 if c in'⋯…' else 0.4 if c in'(),.|[]' else 1.0 if ord(c)>0x1100 else 0.52
    return t
def drop(s):  # CL 글의 ${…}를 수 하나로 봄. 안에 든 글은 따로 돌려줌
    out='';ins=[];i=0
    while i<len(s):
        if s.startswith('${',i):
            d=0;j=i+1
            while j<len(s):
                d+=(s[j]=='{')-(s[j]=='}');j+=1
                if d==0: break
            ins.append(s[i+2:j-1]);out+='000';i=j
        else: out+=s[i];i+=1
    return out,ins
def cl(s,out):
    t,ins=drop(s)
    for l in t.split('\n'): out+=[x.replace('\\\\','\\') for x in l.split('`')[1::2]]
    for x in ins:
        if '`' in x: cl(x,out)
def mq(o,out):
    if isinstance(o,dict):
        if o.get('type')=='mq':
            out.append(''.join(c.get('text','') for c in o.get('content',[]) or []) or str((o.get('attrs') or {}).get('latex','')));return
        for k,v in o.items():
            if k not in('calculatorState','teacherTips'): mq(v,out)
    elif isinstance(o,list):
        for v in o: mq(v,out)
    elif isinstance(o,str):
        if o.lstrip()[:1]=='{' and '"doc"' in o[:40]:
            try: return mq(json.loads(o),out)
            except ValueError: pass
        if '`' in o: cl(o,out)
LIM={'반쪽':17.0,'1/3쪽':10.8,'2/3쪽':23.0,'온폭':35.0}   # 단 하나에 들어가는 너비(어림)
def parts(o,out):  # (부품 이름, 부품)
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='linearlayout':
                for c in v['components']: parts(c,out)
            elif isinstance(v,dict): out.append((k,v))
    return out
if __name__=='__main__':
    A=sys.argv[1:];N=0.95
    if '--min' in A: k=A.index('--min');N=float(A[k+1]);del A[k:k+2]
    if not A: sys.exit('쓰는 법: python -X utf8 find_long_math.py <steps.json> … [--min 0.95]')
    R=[]
    for f in A:
        k=os.path.basename(os.path.dirname(os.path.abspath(f)))
        for i,s in enumerate(json.load(open(f,encoding='utf8')),1):
            C=s['root'].get('linearlayout',{}).get('components',[])   # 카드 정렬처럼 전체 화면 컴포넌트는 뺌
            P=['온폭'] if len(C)==1 else {'two-third':['2/3쪽','1/3쪽'],'one-third':['1/3쪽','2/3쪽']}.get(s.get('columnWidth'),['반쪽']*len(C))
            for q,c in zip(P,C):
                for kind,v in parts(c,[]):
                    out=[];mq(v,out);lim=LIM[q]-(2 if 'choice' in kind else 0)
                    for t in set(out): R.append((round(w(t)/lim,2),round(w(t),1),k,f'{i}번',q,kind,t[:170]))
    R.sort(reverse=True);H=[r for r in R if r[0]>=N]
    for r in H: print(*r)
    print(f'본 수식 {len(R)}, 볼 것 {len(H)} (단 너비의 {N}배 이상)')
