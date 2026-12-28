# 화면 JSON(steps)을 만드는 함수 모음. 2026-12-22 실제 활동(8화면)과 시험 액티비티(11화면)를 이것으로 만들어 발행함.
# 쓰는 법: from steps_builder import * → S=[step('제목',[왼쪽 컴포넌트…],[오른쪽…],{'teacher-moves':'…','sample-responses':'…'})]
#          json.dump(S, open('steps.json','w',encoding='utf8'), ensure_ascii=False) → 화면마다 편집기에 paste (references/editor-automation.md 1절)
# 글 표기: **굵게**, `LaTeX`, 줄바꿈 = 새 문단. CL(script) 안의 **는 지운다(CL에서는 굵게가 안 됨)
# 한 화면만: right=None 이면 한 단. 두 단이면 cw='two-third'(왼쪽 2/3) 또는 'default'(반반)
# 반반 화면(cw='default')의 그래프·그림판은 ratio=1 을 준다(1.34는 two-third의 넓은 쪽. gotchas.md 8절)
# 답 칸의 막는 조건은 answer_guards.py, 누른 직후·새로 고친 직후 스치는 안내는 feedback_timing.py의 wait(S); ready(S)를 json.dump 앞에
# 2026-12-28에 더한 것: calculator()·slider()·memo()(calculator-activity.md), gallery()(challenge-creator.md)
# 2026-12-24에 더한 것: ratio, label(), hid(), table()의 왼쪽 위 빈 칸 막기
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
# 값만 계산하는 숨긴 식
def hid(latex): return ex(latex,hidden=True)
# 글자만 놓기: 점은 숨기고 이름표를 가운데에. 상자 안이 아니면 side='right' 등. 뜻이 있는 점에는 쓰지 않음
def label(latex,text,color=BLACK,side='center'): return ex(latex,color,label=text,showLabel=True,hidden=True,labelOrientation=side)
def state(exprs,w=8,nums=True,ratio=1.34):
    L=[]
    for i,e in enumerate(exprs,1): L.append({**e,'id':str(i)})
    g={'viewport':{'xmin':round(-ratio*w,2),'xmax':round(ratio*w,2),'ymin':-w,'ymax':w},'xAxisStep':1 if w<=8 else 2,'yAxisStep':1 if w<=8 else 2,'xAxisMinorSubdivisions':1,'yAxisMinorSubdivisions':1,'userLockedViewport':True}
    return {'version':11,'randomSeed':uuid.uuid4().hex,'graph':g,'expressions':{'list':L},'includeFunctionParametersInRandomSeed':True,'doNotMigrateMovablePointStyle':True}
def graph(alias,exprs,script,w=8,ratio=1.34):
    return {'input/graph':{'exhibitMode':True,'calculatorState':state(exprs,w,ratio=ratio),'alias':alias,'id':U(),'legacyActionsOverrideSinks':False,'script':(script+'\n' if script else '')+'readOnly: true'}}
def table(alias,rows,script='',types=None):
    rid=[f'r-{i}' for i in range(len(rows))];R={};C={}
    for i,r in enumerate(rows):
        R[rid[i]]=[]
        for j,c in enumerate(r):
            k=f'r-{i}-{j}';R[rid[i]].append(k);C[k]={'content':c}
    if rows and rows[0] and not str(rows[0][0]).strip() and 'cellEditable(0,1)' not in script:   # 왼쪽 위 빈 칸에 글자가 써짐
        script='cellEditable(0,1): false'+('\n'+script if script else '')
    return {'table':{'rowIds':rid,'rows':R,'cells':C,'columnTypes':types or [],'fullyEditable':False,'canAddRows':False,'columnHeaders':True,'rowHeaders':False,'id':U(),'alias':alias,'script':script}}
def button(alias,script): return {'action-button':{'resetOnNavigation':False,'id':U(),'alias':alias,'script':script}}
def expr(alias,script,peer=False): return {'input/expression':{'showPeerResponses':peer,'explainResponse':False,'id':U(),'alias':alias,'script':script}}
def text(alias,script='',peer=False): return {'input/text':{'showPeerResponses':peer,'shouldShowUploadAudioButton':False,'shouldShowUploadImageButton':False,'shouldShowTypeMathButton':True,'shouldShowLargeBoxButton':False,'shouldShowTextFormattingButton':False,'id':U(),'alias':alias,'script':script}}
def mc(alias,items,script='',seg=False,explain=False,peer=False):
    ids=[f'c-{i+1}' for i in range(len(items))]
    d={'choices':{i:{'id':i,'text':t} for i,t in zip(ids,items)},'choiceIds':ids,'multipleChoiceType':'simple','showExplanation':explain,'showPeerResponses':peer,'randomizeChoices':False,'id':U(),'alias':alias,'script':script}
    if seg:d.update({'choiceLayout':'segment','enforceOptionSelected':True,'hideFromDashboard':True,'script':(script+'\n' if script else '')+'readOnly: true'})
    return {'multiple-choice':d}
def sketch(alias,script,exprs=(),w=8,ratio=1.34):
    return {'sketch':{'version':2,'background':{'type':'graph'},'calculatorState':state(exprs,w,ratio=ratio),'enabledTools':{'points':False,'line':True,'pencil':True,'math':False,'text':False},'isColorPickerEnabled':False,'isClearEnabled':True,'isEraserEnabled':True,'id':U(),'alias':alias,'script':script}}
# ---------- 식 목록이 보이는 계산기 ----------
# shown: 학생에게 보일 것(memo, slider, ex), drawn: 비밀 폴더에 넣을 식. view=(x0,x1,y0,y1). 3D면 g3에 graph 설정을 통째로
def memo(text): return {'type':'text','text':text}
def slider(name,value,lo,hi,step,ms=14000,loop='PLAY_ONCE'):
    return ex(f'{name}={value}',slider={'hardMin':True,'hardMax':True,'min':str(lo),'max':str(hi),'step':str(step),'animationPeriod':ms,'loopMode':loop})
def calculator(alias,shown,drawn,view=(-10,10,-4.8,4.8),script='',square=False,g3=None):
    L=[{**e,'id':f's{i}'} for i,e in enumerate(shown,1)]
    L+=[{'type':'folder','id':'f','title':'그림','collapsed':True,'secret':True}]+[{**e,'id':f'e{i}','folderId':'f'} for i,e in enumerate(drawn,1)]
    g=g3 or {'viewport':dict(zip(('xmin','xmax','ymin','ymax'),view)),'userLockedViewport':True,'squareAxes':square}
    d={'exhibitMode':False,'aspectRatio':'16:9','id':U(),'alias':alias,'calculatorState':{'version':11,'randomSeed':uuid.uuid4().hex,'graph':g,'expressions':{'list':L}}}
    if script:d['script']=script
    return {'input/graph':d}
# ---------- Class Gallery ----------
# makes: 만들기 화면의 목록, solve: 풀기 화면 하나(모두 step()). script: creationAlias, preventChallengeCreationReason … step(제목,[gallery(…)],None,팁)으로 감싼다
def gallery(makes,solve,script,alias='cc',author_skips=False):
    d={'numResponseSteps':1,'createdAsClassGallery':True,'activityConfig':{'version':1,'steps':[*makes,solve]},'galleryThumbnail':{'type':'solid-color'},'responseThumbnail':{'type':'solid-color'},'id':U(),'alias':alias,'script':script}
    if author_skips:d['authorSkipsResponse']=True
    return {'challenge':d}
def step(title,left,right,tips,script='',cw='two-third'):
    rows=lambda c:{'linearlayout':{'mainType':'rows','components':c}}
    cols=[rows(left)]+([rows(right)] if right else [])
    s={'type':'two-column','id':U(),'title':title,'teacherTips':{k:tipdoc(v) for k,v in tips.items()},'root':{'linearlayout':{'mainType':'columns','components':cols}}}
    if right:s.update({'columnWidth':cw,'alignment':'default'})
    if script:s['script']=script
    return s
