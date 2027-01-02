# 편집기 자동화 고급 (화면 JSON · 그래프 상태 · 이미지 · 학생 피드백)

browser-automation.md(컴포넌트를 하나씩 추가하는 기본 절차)보다 빠르고 정확한 방법들. 수업용 액티비티 여러 개(화면 50여 장짜리 포함)를 만들며 확인했다(2026-11). 모두 Claude in Chrome `javascript_tool`로 편집기 탭에서 실행한다.

## 1. 화면을 JSON으로 통째로 읽고 붙이기 ✅검증 (가장 많이 쓰는 방법)

- 편집기 페이지에서 `copy` 이벤트를 보내면 **지금 선택된 화면 전체**가 JSON으로 나온다(형식 `vnd.desmos.ab.screen`).
  ```js
  document.activeElement && document.activeElement.blur();   // 입력칸에 포커스가 있으면 글자 복사가 됨
  const d = new DataTransfer();
  document.dispatchEvent(new ClipboardEvent('copy', {clipboardData: d, bubbles: true, cancelable: true}));
  const j = JSON.parse(d.getData('vnd.desmos.ab.screen'));   // j.stepConfig.steps[0] = 화면
  ```
- 고친 JSON을 `paste` 이벤트로 보내면 **지금 화면 바로 뒤에 새 화면**으로 들어가고, 선택이 새 화면으로 옮겨 간다. 그래서 여러 장을 차례로 paste하면 순서대로 이어진다. id는 새로 생긴다.
  ```js
  const dt = new DataTransfer(); dt.setData('vnd.desmos.ab.screen', JSON.stringify(j));
  document.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}));
  ```
- 쓰임: 화면 복제·순서 바꾸기(copy → 앞 화면 선택 → paste → 옛 화면 삭제), 메모·CL·그래프 상태를 한꺼번에 고친 화면 만들기, 현재 상태 기록(코드 문서 대신 JSON 저장).
- **맨 앞(1번 화면 앞)에는 넣을 수 없다.** 1번 뒤에 넣고 1번 화면을 뒤로 옮기는 드래그는 사용자에게 맡긴다.
- 상단 [+](새 화면)도 맨 끝이 아니라 지금 화면 바로 뒤에 넣는다.
- **지우기 전에 반드시 썸네일을 클릭하고 copy로 그 화면이 맞는지 확인한다.** `location.hash`로 화면을 바꾸는 건 잘 안 먹고, 노란 테두리만 보고 지우다 엉뚱한 화면을 지운 적이 있다. 삭제는 썸네일의 삭제 버튼 → 확인 창 "화면 삭제". Claude가 만든 화면(임시 화면 등)만 지운다.

### 화면 JSON 구조 메모
- 한 단: **`type:'two-column'` + 바깥 `mainType:'columns'` 안에 `rows` 하나**로 쓴다(2026-11-12 확인: `type:'single-column'`으로 paste하면 "화면 붙여넣기 실패" 토스트만 뜨고 안 들어감). 두 단: `two-column`, 바깥 `columns` 안에 `rows` 두 개.
- paste·copy 전에 **화면 썸네일을 한 번 클릭**해 포커스를 화면 목록에 둔다. 메모 글상자 등에 포커스가 있으면 copy가 빈 값(JSON.parse 오류)이고 paste도 안 먹는다.
- 결과 확인은 `document.querySelectorAll('[role=option]').length`(화면 수)가 1 늘었는지로 한다.
- 컴포넌트 키 예: `exhibit/text`(메모), `exhibit/image`(미디어), `input/expression`(수식 답변), `multiple-choice`, `sketch`, `graph`, `table`… '/'가 없는 키도 있으니 **linearlayout의 components를 따라 재귀로** 센다.
- 이미지 화면 예: `{type:'two-column', root:{linearlayout:{mainType:'columns', components:[{linearlayout:{mainType:'rows', components:[{'exhibit/text':…}, {'exhibit/image':{alt, img, id}}]}}]}}}`
- paste할 때 감싸는 꼴: `{version:3, stepConfig:{version:1, steps:[화면]}, licenses:[], retailAssetIds:[], copyType:'screen'}`. 화면·컴포넌트 `id`는 `crypto.randomUUID()`로 새로 만들어 넣으면 된다.
- **두 단 폭 = 화면의 `columnWidth`** ✅검증(2026-12-09): `'one-third'`·`'two-third'`·`'default'`, 함께 `alignment:'default'`. 빼고 paste하면 저장 뒤에도 키가 없고, 한 단 화면에서는 `one-third`와 같은 크기다.
  - `two-third` = 왼쪽 열이 2/3, `default` = 반반. 미리보기(1920px 창)에서 그림판 폭: 한 단 약 1,200px → two-third 왼쪽 약 650px → default 480px. **그림판·큰 그림을 두 단에 넣으면 절반 가까이 작아진다.**
- **교사용 팁 = 화면의 `teacherTips`** ✅검증(2026-12-09, paste로 남음): 편집기 '교사용 팁' 창의 탭과 키가 짝이다 — 교사 참고 사항 `teacher-moves`, 예시 답변 `sample-responses`, 학생 도움말 `student-support`(Standards 탭은 평가용 액티비티에서만). 값은 문서 객체이고 문단에 attrs를 넣지 않는다. 학생 화면에는 안 보이고, 교사 미리보기 아래 버튼과 대시보드에 나온다.
  ```js
  const tip = lines => ({schemaKey:'document', version:3, content:{type:'doc', content: lines.map(c => ({type:'paragraph', content:c}))}});
  step.teacherTips = {
    'teacher-moves':   tip([[{type:'text', text:'힌트: '}, {type:'mq', content:[{type:'text', text:'x^{2}-5x+6'}]}, {type:'text', text:'을 인수분해해 보세요.'}]]),
    'sample-responses': tip([[{type:'text', text:'정답: 5'}], [{type:'text', text:'풀이: '}, {type:'mq', content:[{type:'text', text:'\\alpha+\\beta=5'}]}]])};
  ```
  라벨 관행: `정답:`·`풀이:`·`힌트:`·`도달 목표:`. 같은 문장을 모든 화면에 복사해 넣지 않는다(교사에게 쓸모가 없다).
- 화면 제목(`title`)은 넣어도 된다. 다만 학생 화면에서 제목 한 줄만큼 아래 컴포넌트가 줄어든다(그림판 화면이면 폭이 약 8% 준다).
- **컴포넌트 JSON 꼴(2026-11-12 편집기에서 만든 것을 copy해 확인)**
  - CL은 컴포넌트 안의 **`script`** 문자열 칸(예: `"script":"correct: …\nsuffix: …"`. 수를 받는 칸의 `correct`는 answer-checking.md 1.3). 컴포넌트 이름(편집기 왼쪽 위 '레이블 없는 …' 칸)은 **`alias`**(영문·숫자만 남음 — 'BD의 길이'를 치면 'BD').
  - 메모 `exhibit/text`: `{text:'', background:{type:'blank'}, noteType:'note', id, doc: JSON.stringify(ProseMirror 문서)}` — 글은 `doc`에 들어간다. 문단 하나: `{type:'doc', content:[{type:'paragraph', attrs:{alignment:'left'}, content:[{type:'text', text:'…'}]}]}`(`indent:0`은 있어도 없어도 된다).
    - 메모 doc은 노드 `paragraph`·`text`·`mq`, 표시 `strong`·`link`만 쓴다. 줄바꿈 = 새 문단, 빈 줄 = `content` 없는 문단, 목록은 `①`·`1)`로 시작하는 문단.
    - 굵게 `{type:'text', text:'핵심 질문', marks:[{type:'strong'}]}` · 수식 `{type:'mq', content:[{type:'text', text:'(a+b)^{2}'}]}` · 링크 `{type:'text', text:'원본', marks:[{type:'link', attrs:{href:'https://…', title:null, target:'_blank'}}]}`. `mq` 안에서 안 되는 명령은 gotchas.md 2절.
    - 짧은 표기(`**굵게**`, `` `LaTeX` ``, `[글](주소)`, 한 줄 = 한 문단)로 만드는 생성기: `scripts/mkdoc.mjs`(`note()`, `noteDoc()`, `tipDoc()`).
    - CL `content:`로만 글을 넣는 메모는 doc을 빈 문단 하나로 둔다.
  - 수식 답변 `input/expression`: `{showPeerResponses:false, explainResponse:false, id, alias, script}`.
  - 객관식 `multiple-choice`: `{choices:{'c-1':{id:'c-1', text:'있다'}, …}, choiceIds:['c-1', …], multipleChoiceType:'simple', showExplanation:false, showPeerResponses:false, randomizeChoices:false, id, script}`. 정답 키 대신 CL `correct: this.isSelected(2)`로도 된다.
  - 자유 답변 `input/text`: `{showPeerResponses:true, shouldShowUploadAudioButton, shouldShowUploadImageButton, shouldShowTypeMathButton, shouldShowLargeBoxButton, shouldShowTextFormattingButton, id}`. 친구 응답 보기(`showPeerResponses`)는 생각을 나누는 질문(왜·논쟁·일반화)에서만 켜고, 예상·사실 확인·성찰에서는 끈다.
  - 객관식 정답 키: `answerKey:{choiceIds:{'<선택지 id>':true}}`(선택지 키는 uuid여도 됨). 판정은 `matchesKey`.
  - 순서 맞추기 `reorder`: `{items:{<id>:{text}}, itemIds:[…], hasAnswerKey:true, topString:'처음', bottomString:'끝', id, alias}`, 판정은 CL `x.matchesKey`.
  - 그림판 `sketch`: `{version:2, background:{type:'image', img:주소}, enabledTools:{points:false, line:true, pencil:true, math:true, text:true}, isColorPickerEnabled:true, isClearEnabled:true, isEraserEnabled:true, aspectRatio:'16:9', id, script?}`. 처음 고를 도구는 CL `initialTool: sketchTools.line`. 그림판 ⋯ 메뉴에는 도구 켜고 끄기·White background만 있고 비율 설정은 없다.

## 2. 이름 없는 컴포넌트의 CL 열기 ✅검증
- 화면 JSON의 컴포넌트 순서 = 편집기의 **"스크립트 열기" 버튼 순서**이고, **맨 앞 버튼은 화면 CL**이다. 그래서 이름이 없는 컴포넌트도 "n번째 스크립트 열기 버튼"으로 연다(`find`로 버튼 목록을 얻어 ref 클릭).
- CL 편집 창은 CodeMirror다. `getValue()` → 문자열 치환 → `setValue()` 후 [완료](`span.done-btn`)를 pointer 이벤트로 누른다(`__clickDone`, `.click()`은 안 닫힘).
- **이미 있는 CL을 고칠 땐 통째로 덮지 않는다.** `getValue → replace → setValue`로 필요한 줄만 바꿔 사용자가 손으로 고친 부분을 지킨다.
- 여러 화면을 한 번에 고칠 땐: 화면 선택 → copy로 컴포넌트 순서 확인 → n번째 버튼 열기 → 편집기 이름·내용 확인 → 고치기 → 완료. 화면 CL 버튼을 뺀 버튼 개수와 JSON 컴포넌트 수가 다르면 **멈춘다**(세는 방식이 틀린 것).

## 3. 그래프 상태를 통째로 넣기 (`setState`) ✅검증
그래프 편집 창을 연 상태에서 Desmos 컨트롤러를 찾아 수식·색·크기·라벨·드래그 설정까지 한 번에 넣는다.
```js
let el = document.querySelector('.dcg-expressionitem'), c = null;
while (el && !c) { for (const e of [el, ...el.querySelectorAll('*')]) {
  if (e._mountedDCGView && e._mountedDCGView.controller) { c = e._mountedDCGView.controller; break; } }
  el = el.parentElement; }
window.__C = c;   // c.getState(), c.setState(state)
```
- 컨트롤러는 2개(뒤 미리보기용 + 편집 창용). 위처럼 `.dcg-expressionitem`에서 거슬러 올라가야 편집 창 것이다.
- 슬라이더 형식: `"slider":{"hardMin":true,"hardMax":true,"min":"0","max":"20","step":"1"}` (`sliderBounds`는 안 됨).
- `setState` 직후 `getState`가 `reading 'slider'` 오류를 낼 때가 있다. 굳으면 [변경 사항 취소] 후 다시.
- **저장 함정:** `setState`만 하고 [완료]를 누르면 저장이 안 될 때가 있다. 그래프에서 실제 마우스 조작(점 끌기 등)을 한 번 한 뒤 [완료]해야 확실하다.
- 긴 상태 JSON은 직접 붙여넣지 말고 페이지에서 작은 JS 생성기를 실행해 만든다(토큰 절약).

## 4. 그래프 그리기 세부 (목록 편집 모드) ✅검증
- **점을 정수 점에 맞춰 끌게 하기**: 톱니(목록 편집) 모드에서 슬라이더 줄의 `□ ≤ a ≤ □  간격: □`에 간격 1. `round()`가 필요 없다.
- **점 이름표**: 점 줄 아래 "레이블" 체크 → 글자 입력. 비워 두면 좌표가 뜬다. 그래프 전체에서 좌표가 뜨는 걸 막으려면 CL에 `trace: false`(끄는 점과 누르는 점은 그대로 됨, 2026-12-23 학생 화면), 점 하나만이면 `showLabel:true, label:" "`(공백 라벨). 글자만 놓을 때는 `hidden:true, showLabel:true, labelOrientation:"center"`(screen-layout.md 7절).
- **끌기 끄기/방향**: 스타일 메뉴의 "드래그" 토글과 ↔ / ↕ / ✥ 아이콘. CL이 값을 넣는 점은 끌기를 끈다. 스타일 메뉴는 줄 위치에 따라 위·아래로 열려 좌표가 매번 다르다 → 열 때마다 스크린샷으로 확인(방향 아이콘을 잘못 누른 적 있음).
- **기존 그래프에 줄 추가**: 목록 맨 끝 빈 줄 클릭 후 수식 블록 붙여넣기. 긴 목록은 `scrollIntoView`.
- 미리보기는 학생 상태를 기억할 때가 있다(편집만으로 초기화된다고 믿지 않는다) → 그래프를 바꿨으면 페이지 새로고침 후 미리보기를 다시 열어 초기 상태를 확인한다.

## 4-1. 엉뚱한 컴포넌트가 생기는 실수
- 챌린지 크리에이터 개요의 사이드바 카드 좌표를 클릭했는데 이미 화면 안에 들어가 있으면 같은 자리의 팔레트 버튼(예: 체크박스)이 눌려 컴포넌트가 추가된다. 클릭 전 현재 화면을 확인하고, 끝나면 `__names()`로 컴포넌트 목록을 확인한다. 실수로 만든 것은 그 컴포넌트 ⋯ → "구성 요소 삭제"(Claude가 방금 만든 것만).

## 5. 이미지 넣기 ✅검증
### 그래프 그림 대신 이미지
- 그래프 컴포넌트는 창 크기에 따라 글자(꼭짓점 이름·각·길이)가 도형과 어긋난다. **보기만 하는 그림은 PNG로 바꾼다.**
- PNG는 편집기 탭에서 `<canvas>`로 그려 dataURL로 `window`에 둔다(로컬 파일·이미지 라이브러리 불필요). 한글 글꼴은 `"Malgun Gothic","Noto Sans KR",sans-serif`.
- 미디어 컴포넌트의 `input[type=file]`에 DataTransfer로 File을 넣고 `change` 이벤트를 보내면 올라간다.
  ```js
  const b = await (await fetch(window.__img.f1)).blob();
  const dt = new DataTransfer(); dt.items.add(new File([b], 'f1.png', {type: 'image/png'}));
  const inp = [...document.querySelectorAll('input[type=file]')].pop();
  inp.files = dt.files; inp.dispatchEvent(new Event('change', {bubbles: true}));
  ```
- 업로드가 끝나면 그 컴포넌트의 파일 입력이 사라지고 [Replace media]만 남는다. **[Replace media]는 누르지 않는다**(OS 파일 선택 창이 떠서 멈춤). 그림이 여러 장이면 미디어 컴포넌트를 새로 더해 가며 넣는다.
- 한 단 배치에서는 편집기에 이미지가 작은 썸네일로 보인다(편집기 표시만 그럼, 학생 화면 크기는 미리보기로 확인).
- 한 단 화면에서 [미디어]를 누르면 왼쪽 칸이 새로 생겨 두 단이 된다. 한 단으로 되돌리며 원하는 자리에 넣는 드래그는 사용자에게 맡긴다.

### 그림 화면 여러 장 한꺼번에
1. 임시 화면에서 미디어 컴포넌트를 하나씩 더하며 PNG를 올린다.
2. copy JSON의 `"img"` 주소를 모은다.
3. 그 주소로 화면 JSON(1절의 이미지 화면 예)을 만들어 원하는 화면 뒤에서 차례로 paste.
4. 임시 화면은 copy로 확인한 뒤 삭제.

### 슬라이드 장면을 수십 장 넣기 ✅검증 (2026-11-12, 63장)
슬라이드(HTML)로 만든 수업 장면을 학생 화면으로 옮길 때. 보기만 하는 장면은 **미디어**, 학생이 써넣는 장면은 **그림판 배경**으로.
1. **PNG 만들기(로컬):** 헤드리스 크롬으로 1920×1080 스크린샷. `npm i playwright-core && npx playwright-core install chromium`(약 126MB, 시스템 크롬 없이 됨) → `page.setContent(장면 HTML)` → `document.fonts.ready` → `screenshot({clip:{x:0,y:0,width:1920,height:1080}})`. 한글은 Google Fonts `Noto Sans KR`, 변수 이탤릭은 `Tinos`를 `<link>`로 불러 `display=block`.
2. **편집기 탭에 파일 넣기:** 페이지에 `<input type=file multiple>`을 하나 만들고 Claude in Chrome `file_upload`로 PNG를 한꺼번에(한 번에 10MB 미만) 넣는다.
3. **올리기:** 편집기의 올리기 칸을 쓴다. 보기만 하는 장면은 미디어, 써넣는 장면은 그림판의 '커스텀 이미지'.
   - 그림판 배경은 **1243×699로 줄어들었다**(검증 때 1920×1080 장면). 글자가 흐려지지 않게 장면의 글자를 크게 하고 선을 굵게 만든다. 올린 뒤 학생 미리보기에서 본다.
   - 올린 화면을 복사한 JSON에 이미지 주소가 들어 있다(1절).
   - 45초 제한이 있어 여러 장이면 나눠 올린다.
4. **화면 만들기:** 장면마다 한 단 화면 JSON(위 '컴포넌트 JSON 꼴')을 만들어 paste. 미디어 `{'exhibit/image':{alt, img, id}}`, 그림판 `sketch.background={type:'image', img}`. 예제에는 그림판 아래 메모 + 수식 답변(6절 suffix 피드백), 하나 고르기는 미디어 + 객관식.
5. **맨 앞 빈 화면:** 새 액티비티의 1번 빈 화면 뒤에 차례로 paste한 다음, 1번을 copy로 확인하고 지우면 표지가 1번이 된다(드래그 불필요).
- 화면 목록을 맨 앞으로 되돌릴 때 '왼쪽으로 화면 스크롤' 버튼은 JS `.click()`이 안 먹는다 → 실제 클릭(computer left_click)을 여러 번.
- 학생 미리보기에서 한 단 그림판은 화면 높이에 맞춰 세로로 길게 그려지고 16:9 장면은 폭에 맞춰 가운데에 놓인다(위아래 여백). 편집기에서는 배경이 작은 썸네일로 보인다(편집기 표시만 그럼).

### 수백 장·여러 액티비티일 때
- 편집기 paste는 한 번에 13장 이하로 한다. 16장은 45초 제한에 걸렸다. 그래도 끝까지 들어가긴 했다.
- `browser_batch` 하나에 액티비티 둘(합계 25장 안팎)이 알맞다. 30장을 넘으면 시간 초과가 난다. 그래도 작업은 끝까지 진행되니 `get_page_text`로 화면 수를 확인한다.
- 더 많으면 여러 번에 나눈다. 교과서 장면은 textbook-scenes.md.
- 썸네일을 편집기로 넣을 때: 왼쪽 위 제목 클릭(액티비티 정보 편집) → 이미지 칸의 file input에 `file_upload` → 저장 → 발행. 제목이 짧으면 제목 글자 위를 눌러야 열린다.
- 페이지에 임시 `<input type=file>`을 붙일 때는 화면 밖(`left:-9999px`)에 둔다. 왼쪽 위에 두었더니 제목을 누르다 OS '열기' 창이 떴다.

### 활동 여러 개를 화면의 단추와 붙여 넣기로 (2026-12)
- 도우미 `scripts/editor_batch.js`: 새 액티비티 창 채우기(`create`), 화면 붙여 넣기와 견주기(`build`, `same`), 다른 화면만 바꾸기(`sync`), 소개 글(`setBlurb`), 학생 계산기 켜기(`calcOn`), 갤러리째 바꾸기(`regalN`), CL 경고 세기(`warns`), 견주고 발행(`go`). 사이트가 속으로 쓰는 주소를 부르지 않는다. 다만 이런 자동 조작이 허용되는지는 Amplify에 확인하지 않았다(terms.md)
- **한 묶음(`browser_batch`)은 기다리는 시간의 합이 2분 반 안쪽으로.** 화면 하나를 바꾸는 활동은 넷(하나에 35초쯤), 화면 셋을 갤러리째 바꾸는 활동은 둘(하나에 60초쯤)까지 되었다. 일곱 개를 넣으니 응답이 끊긴 채 뒤에서 계속 돌아 다음 묶음과 겹쳤고, 다른 활동에 화면이 들어갔다. 끊기면 무엇이 끝났는지 본 뒤에 이어 간다
- **응답이 끊겨도 바로 다시 넣지 않는다.** 뒤에서 끝까지 돈다 → 1~2분 기다렸다가 주소와 '마지막 발행 일시'만 읽는다. 바로 끼어들었다가 활동 하나의 화면이 겹쳤다. 발행 표시가 없는 활동은 편집기에서 화면마다 `key()`로 파일과 견준 뒤 발행만 한다
- 올린 활동의 화면 몇 개만 바꿀 때: `go({title, steps, ch:[2]}, 'S', true)`. `ch`에 바꿀 화면 번호를 적으면 다른 화면이 파일과 다를 때 STOP으로 멈춘다(파일이 옛 판인 것을 막음)
- 화면을 지우거나 바꾸기 전에 copy로 제목을 확인한다. 뒤에서부터 바꾸면 번호가 밀리지 않는다
- 새 탭에서 처음 누르는 것이 안 먹을 때가 있다(발행 단추 포함) → 발행한 뒤 활동 페이지의 '마지막 발행 일시'로 확인한다
- 공개 범위는 편집기의 링크 표시로 확인한다. `create`로 만든 것은 링크 공유였다
- 올린 화면과 파일은 `script`, `latex`, `content`, `title`, `label`, `doc`, 교사 팁의 `text`까지 견준다. `key()`가 갤러리까지 모아 견준다. 2026-12-31부터는 티커, `dragMode`, `choiceLayout`, `pointStyle`, 친구 답 보기, `readonly`, 굵은 글씨도 본다(그 앞의 판은 티커만 고치면 "바뀐 화면 없음"이 나왔다). 슬라이더의 범위와 `hidden` 같은 값은 견주지 않으니 그것만 바꿨으면 눈으로 본다. **2026-12-28 앞의 판은 화면 제목을 견주지 않았다** → 제목만 고친 화면 셋이 올라가지 않았는데도 '모두 같음'이 나왔다. 견주는 도구를 새로 쓰면 일부러 한 곳을 바꾼 파일을 넣어 STOP이 나오는지부터 본다. **같아도 CL이 깨져 있을 수 있어** `warns()`가 0인지 함께 본다(gotchas.md 4절)
- 화면 셋을 바꾸는 데 50초쯤 걸려 javascript_tool의 45초 제한에 걸린다. 화면 안에서는 계속 돌고 있다 → `bg()`로 시작하고 wait로 기다린 뒤 `window.__res`를 읽는다. `browser_batch` 한 번은 3분 안쪽으로 나눈다
- [발행]을 누르면 활동 페이지로 넘어가 스크립트가 끊긴다 → `setTimeout`으로 누르고 기다렸다가 새 페이지에서 '마지막 발행 일시'를 읽는다
- **막 붙인 편집기에서 연 미리보기는 갤러리 안의 안내가 비어 보인다** **[미리보기]** → 편집기를 새로 연 뒤에 본다. 활동의 흠이 아니다
- 활동 정보 창이 스크립트로 안 열리면(`setBlurb`가 '기다리다 멈춤') 제목을 실제로 누른 뒤 `blurbOpen()`을 쓴다. 이름도 그 창에서 바꾼다
- 소개 글만 바꿔도 발행해야 활동 페이지에 나온다. 새 액티비티 창의 소개 글은 붙여 넣기로 문단은 되고 굵은 글씨는 안 된다 → 묶음 제목 앞에 `■`를 붙인다
- 커스텀 액티비티 목록은 한 쪽에 30개다. 컬렉션에 담는 단추는 `click()`이 안 되고 pointer 이벤트(`press`)가 된다
- 크롬이 여러 기기에 연결되어 있으면 도중에 다른 기기로 바뀔 수 있다 → `list_connected_browsers`의 `onThisComputer`를 본다. 화면 글을 통째로 읽다 BLOCKED가 나오면 돌아가지 말고 화면으로 본다.
- `sync`가 도는 동안 미리보기나 화면을 누르지 않는다. 고르기가 엉켜 옛 화면과 새 화면이 함께 남는다.
- 편집기가 다 뜨기 전에 코드를 넣으면 화면을 못 찾는다 → `opts().length`가 생길 때까지 기다린다.
- 소개 글이 전보다 짧아지면 옛 줄이 남는다 → 모두 고른 뒤 먼저 지우고 붙인다(`setBlurb`, `blurbOpen`에 넣음). 굵은 글씨나 링크가 든 소개 글은 문단을 골라 줄만 바꾼다.
- 가려진 탭에서는 발행이 되어도 페이지가 늦게 떠 실패로 보인다 → '마지막 발행 일시'로 판단한다. 끝난 뒤 발행된 페이지를 모두 열어 화면 제목과 소개 글을 견준다.
- 갤러리를 고른 채 지우면 편집기가 꼬인다 → 지운 뒤 새로 고치고 붙인다.
- 활동 페이지에서 화면 그림을 눌러 미리 보면 편집기를 열지 않아 초안이 안 생긴다.
- **글과 식만 견주면 못 알아채는 것이 있다:** 점 크기, 선 굵기, 색, 그래프의 `viewport`, 메모를 나눈 것(글의 차례가 같으면 같다고 나옴). 모양과 범위는 그 값까지 견주고, 마지막은 바꿀 화면을 번호로 정해 늘 바꾼다.
- 여러 활동의 한두 화면만 바꿀 때: **올라간 판이 옛 파일과 같은지 모든 화면을 먼저 보고**, 정한 화면만 바꾸고, 다시 모두 견준 뒤 발행한다. 도중에 브라우저가 꺼져도 끝난 것을 적어 두면 이어서 할 수 있다.
- 공용 틀을 고친 뒤 옛 활동을 다시 만들면 안 고치려던 화면의 글까지 바뀐다 → 올리기 전에 고치기 전 파일과 화면마다 견준다(id는 빼고).

### 이미 있는 화면 하나를 바꿔 끼우기 ✅검증
그림만 바꾸거나 컴포넌트 몇 개만 고친 새 화면으로 바꿀 때. 드래그 없이 자리를 지킨다. **옛 화면을 지우는 일이라 사용자가 교체를 요청했을 때만 한다.**
1. 바꿀 화면을 선택하고 copy해 JSON을 받는다(1절). 이 JSON을 파일로 남겨 둔다(되돌릴 때 쓰는 백업). 브라우저가 다른 컴퓨터에 있어 파일로 못 받으면 그 탭의 `localStorage`에 화면마다 키를 달리해 넣어 둔다(새로고침해도 남는다).
2. JSON에서 바꿀 것만 고친다(예: 이미지 주소 `img`). 메모·CL·컴포넌트 이름은 그대로 둔다. id는 paste할 때 새로 생기니 같다고 믿지 않는다.
3. 옛 화면을 선택한 채 paste하면 그 **바로 뒤**에 새 화면이 들어간다. 새 화면을 copy해 내용이 맞는지 먼저 확인한다.
4. **옛 화면 썸네일을 다시 클릭해 선택한 뒤** copy해서, 1단계 백업과 같은 화면인지 확인하고 지운다. paste 직후에는 새 화면이 선택돼 있으니, 그대로 지우면 새 화면이 사라진다.
5. 옛 화면이 지워진 뒤 새 화면이 원래 자리를 차지한다. 컴포넌트 이름이 겹쳐 생기는 CL 오류(lint)가 없는지, 다른 화면이 이 화면의 컴포넌트를 참조하면 그 화면이 제대로 도는지 미리보기로 확인한다.
- **손으로 넣은 설정 지키기:** 제대로 열리는 화면에서 copy한 JSON에는 편집기에서 손으로 넣은 설정(카드 정렬 정답 키 `answerKey`, 화면 제목 `title` 등)도 들어 있다. 그 JSON에서 이미지 주소만 바꿔 paste하면 그 설정이 그대로 남는다(2026-11-17, 카드 정렬 이미지 카드 3장 교체 뒤 정답 키 유지 확인). 생성 코드로 처음부터 다시 만들면 코드에 넣지 않은 설정은 빠지니, 이미 손본 화면은 copy한 JSON을 고치고 결과를 copy로 확인한다. 새 필드를 직접 써 넣는 것은 9절의 주의(`title`·`marks`로 편집기가 깨진 사례)를 따른다.

## 6. 학생에게 정답 여부 보여 주기 ✅검증
- `correct:` 싱크는 **교사 대시보드 ✓/✗만** 만든다. 학생에게는 아무것도 안 보인다.
- 수식 답변(`input/expression`):
  `suffix: when this.submitted and (판정) "✅ 정답이에요!" when this.submitted "❌ 다시 생각해 보세요" otherwise ""`
  제출해야 판정이 뜨고(입력 중 숫자 대입으로 찾기 방지), [답변 수정]하면 사라진다. `correct: this.submitted and (판정)`도 같이 둔다.
  `(판정)`을 `this.numericValue = N`으로만 쓰면 `3x`, `y=3`도 정답이 된다 → 막는 조건과 여유를 둔 비교(`scripts/answer_guards.py`의 `not_number()`, `near()`)를 쓴다. 잠글 때는 이유를 칸 아래 메모에도(answer-checking.md 1.3).
- 객관식: 컴포넌트를 늘리지 않고 객관식 자체의 `prompt` 싱크에 띄운다(질문은 따로 메모에 두는 경우).
  `prompt: when this.submitted and this.matchesKey "✅ 정답이에요!" when this.submitted "❌ 다시 생각해 보세요" otherwise ""`
  다중 선택도 `matchesKey`로 판정된다(정답 키는 편집기에서 체크).
- `errorMessage`는 글이 있으면 [제출]을 잠그면서 칸 오른쪽 ⚠ 아이콘만 보이고 문구는 마우스를 올려야 나온다 → 크롬북·태블릿에서 놓치기 쉬워 피드백 용도로 쓰지 않는다.
- [메모] 팔레트 버튼은 선택한 컴포넌트 뒤가 아니라 **맨 위**에 메모를 넣는다. 편집기 UI로 만들 때 피드백 메모를 따로 넣으면 드래그가 필요하니 위의 sink 방식을 쓴다.
- **화면을 JSON으로 만들면** 순서를 직접 정하므로 입력 바로 아래 메모에 피드백을 둘 수 있다. 힌트·풀이처럼 여러 줄이면 이쪽이 낫다. 짧은 ✅/❌만이면 suffix.

## 7. javascript_tool 쓰는 요령
- **여러 Claude 세션·서브에이전트가 같은 Claude in Chrome 확장을 쓰면 선택된 브라우저가 저절로 바뀐다**(2026-11-12: 작업 중 'Tab … is not in Claude's tab group' 오류가 되풀이됨). 긴 편집기 작업 전에는 다른 세션·에이전트가 크롬을 쓰지 않게 하고(서브에이전트 지시에 '크롬 도구 쓰지 말 것'), 바뀌면 `list_connected_browsers` → `select_browser`로 되돌린다. 페이지의 `window` 변수·localStorage는 탭에 그대로 남아 있다.
- 결과 문자열에 `=`·`&`·`?`가 섞인 긴 값(URL·base64)이 있으면 출력이 막힐 수 있다 → `replace(/[=&?]/g,' ')`로 바꿔 돌려받거나 길이만 받는다.
- `chrome://` 페이지에서는 JS가 안 돈다. 캔버스 그림 등은 편집기 탭에서 실행한다.
- 한 호출 45초 제한. 화면 여러 장 작업은 2~3장씩 나눈다.

## 8. 학생 화면 테스트 추가 요령
(전역 이름, 가려진 창, 저장되기 전의 새로 고침 같은 함정은 student-testing.md)
- 버튼은 `find`로 ref를 얻어 클릭한다(첫 좌표 클릭이 무시되는 일이 잦음). "로그인 없이 계속하기", 이름 칸("이름을 입력하세요:"), [다음 화면]도 ref로.
- 탭마다 화면 높이가 달라 그래프 픽셀 위치가 다를 수 있다 → 탭마다 스크린샷. 같은 크기면 `픽셀 = 원점 + 칸당픽셀×좌표`로 점을 정확히 끈다.
- `aggregate`는 새로고침 없이 반영되지만 열어 둔 화면에는 20~30초 늦게 더해진다(component-recipes.md '반 전체 모으기'). 챌린지 갤러리는 바로 안 뜰 때가 있다 → 학생 URL 새로고침.
- 활동 계산기: 상단 제목 옆 연필(활동 정보) → "학생 화면에 계산기 활성화하기"(사칙/공학/그래핑). 결과는 소수로 나온다.

## 9. 카드 정렬 JSON · 누르는 점 ✅검증 (2026-11-17)
- 카드 정렬(전체 화면 컴포넌트) JSON: `{cardsort:{cards:{'c-1':{type:'text', size:'default', doc:ProseMirror 문서 문자열, text:'…'}, 'c-2':{type:'image', size:'large', img:주소, alt:'…'}}, cardIds:['c-1','c-2'], id, alias}}`. `size:'large'`가 카드 ⋯ 메뉴의 '대형 카드'. 이미지 카드는 편집기로 올려도 원본 크기(1200×800) 그대로였다. 화면 안내는 화면 JSON의 `title`(제목 칸, 한 줄 — Enter로 줄이 안 나뉜다). 학생 화면에서 카드는 흩어져 놓인다.
- 그래프 점을 눌러 고르기: 점 목록 `(X,Y)`에 `clickableInfo:{enabled:true, latex:'s\\to\\left\\{i=\\operatorname{index}:1-s,s\\right\\}'}`, 색은 `colorLatex:'\\left\\{s=1:O,G\\right\\}'`(O, G는 rgb 변수). **고른 점 위에 ×표 같은 표시를 겹쳐 그리면 그 표시가 누름을 가로채 다시 풀 수 없다**(학생 화면에서 봄, 2026-12-23) → 표시에도 `clickableInfo`를 준다: `s\to\left\{i=i\left[s=1\right]\left[\operatorname{index}\right]:0,s\right\}`(×표 점은 `\left(X_{1}\left[s=1\right],Y_{1}\left[s=1\right]\right)`). 편집기 그래프 창에서 점을 누르면 `s`가 저장 상태에 들어가 버리니, 상태는 JS로 만든 calculatorState를 화면 JSON에 넣어 paste한다. 그래프 컴포넌트 키는 `input/graph`(`exhibitMode, calculatorState, aspectRatio, alias, legacyActionsOverrideSinks`), 행동 버튼 `action-button`(`resetOnNavigation, alias, script`).
- 화면 삭제는 JS 이벤트로 안 됐다(2026-11-17) → 썸네일 ✕를 실제 클릭 → 확인 창 '화면 삭제' 실제 클릭. 좌표는 `getBoundingClientRect × (스크린샷 폭 / innerWidth)`.
- **편집기가 아예 안 열리게 된 적(2026-11-17):** 메모 `doc`에 `marks:[{type:'bold'}]`를 넣고 화면 JSON에 `title`을 넣은 화면을 paste → 그 화면 메모가 "불러오는 중 알 수 없는 오류", 새로고침하면 편집기가 빈 화면(버전 기록 없음, '초안 삭제'는 발행본으로 되돌릴 뿐). 둘 다 빼면 정상. 새 꼴을 처음 넣을 땐 **시험용 액티비티**에서 paste → 새로고침으로 편집기가 열리는지 먼저 본다. (2026-12-09: 시험 화면은 `title`·`strong`·`mq`·`teacherTips`·`columnWidth`를 넣고 정상으로 열렸다. 원인은 잘못된 표시 이름 `bold`였을 가능성이 크다.) 빈 1번 화면에 paste하면 새 화면이 생기지 않고 1번이 채워진다(화면 수가 안 늘어 실패로 보임).
- 카드 정렬 정답 키(2026-11-17): 카드 정렬 선택 → 팔레트 [정답 수정] → 카드를 다른 카드 위로 끌면 묶음이 된다(`left_click_drag`, 놓을 때마다 배치가 바뀌니 카드 위치를 매번 DOM에서 읽음). 묶음 뒤에 다른 카드가 가려질 수 있다 → 묶음 아래 ⌃로 접으면 보인다. [완료] 뒤 JSON은 `cardsort.answerKey = {groupIds, groups:{'g-0':{id, cardIds:[…], x, y, collapsed}}, hadResponse}`. 정답 키가 있으면 교사 대시보드에 맞음·틀림이 뜬다(사용자 설명).
- **기준 카드로 분류하는 카드 정렬:** 묶음 이름 대신 '기준 카드'(무엇끼리 모으는지 적은 카드, 이미지 카드 `size:'large'`로 크게)를 함께 섞어 두고, 학생이 각 카드를 기준 카드 위로 모으게 할 수 있다. 정답 키를 넣을 때 **기준 카드도 그 묶음에 넣는다**(학생도 기준 카드를 끌어 모으므로). 이미지 카드에는 기준 글을 대체 텍스트(`alt`)로 그대로 적어 둔다(읽어 주기·대시보드용).
- 활동을 짜는 법, 색 카드, 카드의 수와 글은 card-sort.md
