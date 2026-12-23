# 화면 JSON(steps)을 만드는 함수 모음. 2026-12-22 실제 활동(8화면)과 시험 액티비티(11화면)를 이것으로 만들어 발행함.
# 쓰는 법: from steps_builder import * → S=[step('제목',[왼쪽 컴포넌트…],[오른쪽…],{'teacher-moves':'…','sample-responses':'…'})]
#          json.dump(S, open('steps.json','w',encoding='utf8'), ensure_ascii=False) → scripts/make_activity.js 로 올림
# 글 표기: **굵게**, `LaTeX`, 줄바꿈 = 새 문단. CL(script) 안의 **는 지운다(CL에서는 굵게가 안 됨)
# 한 화면만: right=None 이면 한 단. 두 단이면 cw='two-third'(왼쪽 2/3) 또는 'default'(반반)
# graph()와 mc(seg=True)는 readOnly: true를 넣어 대시보드 채점에서 뺀다. 정답 판정은 답 칸(표·수식)에 건다
import json,uuid,re
U=lambda:str(uuid.uuid4())
BLUE,ORANGE,GRAY,BLACK,GREEN='#2d70b3','#e8590c','#868e96','#000000','#388c46'
# ---------- 글 ----------
def inl(s):
    out=[]
    for p in re.split(r'(`[^`]+`|\*\*[^*]+\*\*)',s):
        if not p: continue
        if p[0]=='`': out.append({'type':'mq','content':[{'type':'text','text':p[1:-1]}]})
        elif p[:2]=='**': out.append({'type':'text','text':p[2:-2],'marks':[{'type':'strong'}]})
        else: out.append({'type':'text','text':p})
    return out
def doc(s,attrs=True):
    r=[]
    for l in s.strip('\n').split('\n'):
        d={'type':'paragraph'}
        if attrs: d['attrs']={'alignment':'left'}
        if l.strip(): d['content']=inl(l)
        r.append(d)
    return {'type':'doc','content':r}
def note(s='',alias=None,script=''):
    d={'text':'','background':{'type':'blank'},'noteType':'note','id':U(),'doc':json.dumps(doc(s),ensure_ascii=False)}
    if alias:d['alias']=alias
    if script:d['script']=script.replace('**','')
    return {'exhibit/text':d}
tipdoc=lambda s:{'schemaKey':'document','version':3,'content':doc(s,False)}
# ---------- 그래프 ----------
def ex(latex,color=BLACK,**k): return {'type':'expression','color':color,'latex':latex,**k}
def state(exprs,w=8,nums=True):
    L=[]
    for i,e in enumerate(exprs,1): L.append({**e,'id':str(i)})
    g={'viewport':{'xmin':round(-1.34*w,2),'xmax':round(1.34*w,2),'ymin':-w,'ymax':w},'xAxisStep':1 if w<=8 else 2,'yAxisStep':1 if w<=8 else 2,'xAxisMinorSubdivisions':1,'yAxisMinorSubdivisions':1,'userLockedViewport':True}
    return {'version':11,'randomSeed':uuid.uuid4().hex,'graph':g,'expressions':{'list':L},'includeFunctionParametersInRandomSeed':True,'doNotMigrateMovablePointStyle':True}
def graph(alias,exprs,script,w=8):
    return {'input/graph':{'exhibitMode':True,'calculatorState':state(exprs,w),'alias':alias,'id':U(),'legacyActionsOverrideSinks':False,'script':(script+'\n' if script else '')+'readOnly: true'}}
def table(alias,rows,script='',types=None):
    rid=[f'r-{i}' for i in range(len(rows))];R={};C={}
    for i,r in enumerate(rows):
        R[rid[i]]=[]
        for j,c in enumerate(r):
            k=f'r-{i}-{j}';R[rid[i]].append(k);C[k]={'content':c}
    return {'table':{'rowIds':rid,'rows':R,'cells':C,'columnTypes':types or [],'fullyEditable':False,'canAddRows':False,'columnHeaders':True,'rowHeaders':False,'id':U(),'alias':alias,'script':script}}
def button(alias,script): return {'action-button':{'resetOnNavigation':False,'id':U(),'alias':alias,'script':script}}
def expr(alias,script,peer=False): return {'input/expression':{'showPeerResponses':peer,'explainResponse':False,'id':U(),'alias':alias,'script':script}}
def text(alias,script='',peer=False): return {'input/text':{'showPeerResponses':peer,'shouldShowUploadAudioButton':False,'shouldShowUploadImageButton':False,'shouldShowTypeMathButton':True,'shouldShowLargeBoxButton':False,'shouldShowTextFormattingButton':False,'id':U(),'alias':alias,'script':script}}
def mc(alias,items,script='',seg=False,explain=False,peer=False):
    ids=[f'c-{i+1}' for i in range(len(items))]
    d={'choices':{i:{'id':i,'text':t} for i,t in zip(ids,items)},'choiceIds':ids,'multipleChoiceType':'simple','showExplanation':explain,'showPeerResponses':peer,'randomizeChoices':False,'id':U(),'alias':alias,'script':script}
    if seg:d.update({'choiceLayout':'segment','enforceOptionSelected':True,'hideFromDashboard':True,'script':(script+'\n' if script else '')+'readOnly: true'})
    return {'multiple-choice':d}
def sketch(alias,script):
    return {'sketch':{'version':2,'background':{'type':'graph'},'calculatorState':state([]),'enabledTools':{'points':False,'line':True,'pencil':True,'math':False,'text':False},'isColorPickerEnabled':False,'isClearEnabled':True,'isEraserEnabled':True,'id':U(),'alias':alias,'script':script}}
def step(title,left,right,tips,script='',cw='two-third'):
    rows=lambda c:{'linearlayout':{'mainType':'rows','components':c}}
    cols=[rows(left)]+([rows(right)] if right else [])
    s={'type':'two-column','id':U(),'title':title,'teacherTips':{k:tipdoc(v) for k,v in tips.items()},'root':{'linearlayout':{'mainType':'columns','components':cols}}}
    if right:s.update({'columnWidth':cw,'alignment':'default'})
    if script:s['script']=script
    return s
