# 컴포넌트·CL 쓰는 법 모음 (2026-12-22 시험)

- ✅ = 시험 액티비티를 만들어 **학생 미리보기**(교사 로그인)에서 확인한 것. 5절은 실제 수업 세션(학생 2~4명)에서 확인한 것이다
- `[문서 없음]` = `cl_manual.txt`에 없는 명령. 편집기 lint와 미리보기로 확인하며 쓴다
- 4절은 안 되거나 시험하지 않은 것이다. 쓰기 전에 시험 화면부터 만든다
- 채점과 피드백을 어떻게 설계할지는 feedback-grading.md
- 화면 JSON을 만드는 파이썬 함수는 `scripts/steps_builder.py`

## 1. 그림판

### 그리는 대로 변환해 보여 주기 ✅
학생이 그린 그림을 대칭·평행이동·확대해 실시간으로 겹쳐 보인다. 그림판 CL(`ax1`은 같은 화면의 숨긴 빈 그래프, `pick1`은 객관식):
```
raw = mergeSketches(this.sketch, this.currentStroke)
fx = when pick1.isSelected(1) simpleFunction("y","x","y") otherwise simpleFunction("-1*x","x","y")
fy = when pick1.isSelected(1) simpleFunction("x","x","y") otherwise simpleFunction("y","x","y")
image = raw.transform(fx, fy)
previewCurrentStroke: false
bounds: makeBounds(-10.72, 10.72, -8, 8)
initialColor: colors.blue
background: layerStack(graphLayer(ax1.calculatorState), sketchLayer(image.setColor(colors.orange)), sketchLayer(raw))
```
- `transform(fx, fy)`의 두 함수는 모두 `x`, `y`의 함수다. (y, x)처럼 맞바꾸는 것도 된다
- `currentStroke`를 합쳐야 그리는 도중에도 움직인다. `previewCurrentStroke: false`는 [문서 없음]
- 변환 두 개를 잇는 것은 합성한 식을 직접 쓴다. 예: x축 → 직선 y=x는 (-y, x)

### 눈금 비율 ✅
- 2/3 칸(`two-third` 왼쪽) 그림판은 가로:세로 = 1.34. `makeBounds(-10.72, 10.72, -8, 8)`처럼 맞추지 않으면 도형이 찌그러진다
- 그래프 컴포넌트는 `squareAxes`가 켜져 있고 범위를 CL로 정하지 않으면 저절로 맞는다. `makeBounds`로 정하면 그 범위대로 늘어난다 → 반반 화면은 1:1, `two-third` 왼쪽은 1.34:1(gotchas.md 8절)

## 2. 학생이 쓴 것을 읽어 그래프로

### 방정식 → 도형 ✅
```
number("S"): when eq.submitted 1 otherwise 0
function("D"): parseEquation(eq.latex).differenceFunction("x","y")
```
그래프에는 처음 값 `D\left(x,y\right)=1`(숨김)과 그릴 줄 `D\left(x,y\right)\left\{S=1\right\}=0`을 둔다.
- y에 대하여 푼 식이 아니어도 된다. `x=(y-2)^2`도 그려진다
- 제출하기 전에는 `S=0`이라 안 보인다

### 순서쌍 ✅
```
pr = parseOrderedPair(this.latex)
fx = simpleFunction(pr.x, "p", "q")
fy = simpleFunction(pr.y, "p", "q")
```
값은 `fx.evaluateAt(3,-1)`. 형식 경고는 `isUndefined(parseOrderedPair(this.latex))`로 한다.

### 표 칸의 식 → 함수 ✅
```
function("X_{1}"): simpleFunction(tb.cellContent(1,2), "x", "y")
```
그래프에 처음 값 `X_{1}\left(x,y\right)=99`를 숨겨 두면 CL이 덮어쓴다. 여러 점에 한꺼번에 쓰려면 목록을 넣는다(`X_{1}\left(A,B\right)`).
식을 받는 칸에는 `cellDisableEvaluation(i,j): true`.

### 식 뜯어 읽기 ✅
| 읽을 것 | 쓰는 법 |
|---|---|
| 이차식(원·포물선 등) 계수 | `c = conic(e.latex)` → `c.getCoefficient(3,1)`=x², `(1,3)`=y², `(2,1)`=x, `(1,1)`=상수 |
| 합성함수 `f(g(3))` [문서 없음] | `p = patterns.functionCall.parse(e.latex)` → `p.identifier`(f), `p.nth(1)`(안쪽 식). 안쪽을 다시 `parse` |
| `2±√5` [문서 없음] | `replacePlusMinus(e.latex,"+")`, `replacePlusMinus(e.latex,"-")`를 `numericValue(...)`로. ± 개수는 `countPlusMinus(e.latex)` |

## 3. 그 밖의 컴포넌트

### 글 속 빈칸과 고르기 ✅ [문서 없음]
메모 `doc`의 문단 안에 노드를 넣는다. 증명 빈칸이나 문장 완성에 알맞다.
```json
{"type":"inlineMath","attrs":{"inlineId":"a1","isIdSet":true}}
{"type":"inlineDropdown","attrs":{"inlineId":"d1","isIdSet":true,"config":{
  "choiceIds":["c-1","c-2"],
  "choices":{"c-1":{"id":"c-1","text":"x축"},"c-2":{"id":"c-2","text":"y축"}},
  "multipleChoiceType":"simple","answerKey":{"choiceIds":{"c-2":true}}}}}
```
읽기(메모 이름이 `n1`일 때): `n1.inlineMathNumericValue("a1")`, `n1.inlineMathLatex("a1")`, `n1.inlineDropdownIsSelected("d1",2)`, `n1.inlineDropdownMatchesKey("d1")`

### 답에 따라 다음 화면 갈라지기 ✅ [문서 없음]
- 갈 화면의 JSON(화면 최상위)에 `"alias":"scrA"`를 넣는다
- 갈라지는 화면의 화면 CL: `nextNavigationTarget: when route.isSelected(1) scrA otherwise scrB`
- 시험한 것은 [다음] 단추로 가는 길이다

### 객관식 ✅
- 보기 글 바꾸기: `choiceContent(1): "내가 쓴 수의 두 배는 ${…}"`
- 보기 잠그기: `disableChoice(3): not(nm.submitted)` [문서 없음]
- 단추 줄 모양: 컴포넌트 JSON에 `choiceLayout:"segment"`, `enforceOptionSelected:true`, 대시보드에서 빼려면 `hideFromDashboard:true`. 화면 안의 모드 바꾸기 단추로 쓴다. 모양과 `isSelected`는 확인했고, 나머지 두 칸의 효과는 따로 시험하지 않았다

### 순서 놓기 → 그래프 ✅
그래프 CL에 `numberList("L"): ord.order`. 학생이 놓은 순서대로 막대나 점을 다시 그릴 수 있다.

### 반 전체 모으기 ✅ (세션, 학생 2명)
```
버튼 b:    capture("a"): q.numericValue
           disabled: isUndefined(q.numericValue)
그래프 CL: numberList("A"): aggregate(b.lastValue("a"))
```
- 버튼을 안 누른 학생은 안 들어간다. 화면의 지금 값을 바로 모으면 안 한 학생의 처음 값이 섞인다
- 모인 수: `aggregate(b.lastValue("a")).length`
- 그래프가 셈한 값(`g.number(…)`)을 `capture`하면 점이 조용히 빠질 수 있다. 쓴 답을 담고 셈은 모으는 그래프에서(gotchas.md 4절)

### 폴리패드 값으로 채점 ✅
빈칸 타일(`name:"question-blank"`)에 `exports:[{"name":"c1","fn":"correct","value":false}]`를 두고 `pp.value("c1")`로 읽는다. `solution`은 base64다(35 → `MzU=`). 자세한 것은 polypad.md.

### 3D 그래프 ✅ (PC)
- 그래프 상태의 `graph`에 `product:"graphing-3d"`와 `zmin`·`zmax`를 넣는다
- CL `number("k")`로 값을 바꾼다. 예: `z=k`로 구를 자르는 평면의 높이
- 크롬북에서 매끄러운지는 아직 확인하지 않았다

## 4. 안 되거나 시험하지 않은 것
| 것 | 상태 |
|---|---|
| `construction.points`, `construction.circles`(기하 도구의 작도 읽기) | 두 가지 꼴로 썼으나 값이 안 읽힘. 까닭 모름 |
| `playFeedback`(화면 피드백 캐릭터) | 캐릭터는 나오나 글이 비어 있음. 단계별 도움은 `submitCount`로 만든다(cl-patterns.md '제출 뒤 3단계 피드백') |
| `preventNextNavigationReason`(다음 화면 막기) | 미리보기에서도 수업 세션에서도 안 막힘. 막아야 하면 `coverText` |
| `sketch.yValuesAt(t)`, `hideSketch` | 공식 문서에는 있음. 우리 화면에서 시험 안 함. `sketchYValues`는 폐기 예정이라 쓰지 않음 |
| 그래프에서 `(식 with A=A+(1,2))` | 작도 시험에 함께 넣어서 되는지 가리지 못함 |
| 그래프의 `random`이 학생마다 다른지 | 두 학생이 같은 값이었으나 우연일 수 있음. 학생마다 달라야 하면 CL `randomGenerator()` |

## 5. 교사 대시보드에 제대로 보이게 하기 ✅ (수업 세션, 2026-12-22)
미리보기만으로는 알 수 없었던 것들이다. 자동 채점이 있는 활동은 단일 코드 세션에 학생 두 명으로 들어가 요약 탭을 꼭 본다.

| 증상 | 원인 | 고치는 법 |
|---|---|---|
| 정답인데 ✓가 아니라 ● | 보기 전용 그래프(`exhibitMode:true`)의 `correct`는 무시됨 | **학생이 답을 쓰는 칸**(표·수식 답변)에 `correct: btn.pressCount > 0 and g1.number("I") = 1`. 그래프에는 `readOnly: true` |
| 아무것도 안 한 화면에 ● | 처음부터 하나가 골라진 객관식(모드 바꾸기 단추)을 응답으로 셈 | 그 객관식에 `readOnly: true` |
| 교사용으로 숨긴 메모가 안 보임 | `hidden: true`는 교사 화면에서도 숨김 | 답 칸의 `warning: when 조건 "" otherwise "처음 쓴 답: …"`. 요약 탭에 ⚠, 마우스를 올리면 글이 나옴 |
| 맞게 고르고 까닭까지 썼는데 ● | 까닭 쓰기를 켠 객관식(`showExplanation:true`)에 `correct`. 맞은 학생이 모두 ●, 틀리면 ✕ | 까닭 쓰기를 끄고 `readOnly: true`인 글 칸을 따로 둠. 또는 객관식을 `readOnly: true`로 빼고 고른 것을 값 칸에: `correct: (값 조건) and mc.isSelected(2)`. 둘 다 ✓ 확인 |
| 채점 칸은 다 맞았는데 ● | 같은 화면에 `correct` 없는 글 칸이나, 고르기가 든 메모(`inlineDropdown`)가 있음 | 그 글 칸·메모에 `readOnly: true`(입력은 됨) |
| 틀린 학생이 ✕가 아니라 ● | 학생이 아직 그 화면에 있음(보고 있는 화면은 ●) | 학생을 채점하지 않는 화면으로 옮기고 봄 |
| 맞게 냈는데 ✕나 빈칸 | 버튼을 누르고 3초쯤에 창을 닫아 저장이 안 된 것으로 보임(한 번 봄) | 마지막 답 뒤에는 다른 화면으로 옮긴 다음 닫음 |
| 틀린 칸이 있는데 ⚠만 보임 | 맞은 칸의 `warning`이 다른 칸의 ✕를 가림 | `warning`은 그 화면의 답 칸이 **모두 맞을 때만** 뜨게 |

- ⚠는 ✓/✕ 대신 나온다. 꼭 봐야 할 학생에게만 뜨게 조건을 좁히고, '까닭을 안 냄' 같은 알림에는 쓰지 않는다
- 글 칸이나 객관식을 `readOnly`로 빼면 까닭을 안 써도 ✓가 된다 → 교사 참고 사항에 밝힌다. 답 칸이 모두 `readOnly`면 표시가 가로줄(—)
- 버튼을 여러 번 누른 기록: `btn.history("a1").elementAt(1)`이 처음 값. 버튼의 `resetOnChange`는 `timeSincePress`만 0으로 되돌리고 `pressCount`·`lastValue`·`history`는 남긴다(2026-12-22 확인). 옛 판정을 푸는 데는 안내 글과 다음 물음에서 '지금 값 = 마지막에 누른 값'을 견준다: `tb.cellNumericValue(1,2) = btn.lastValue("a1")`. `correct`에는 넣지 않는다(까닭은 feedback-grading.md 1절)
- 친구 답은 자기 답을 낸 뒤에 보이고 이름도 함께 나온다. 틀린 답을 내도 보이니 채점하는 칸에는 켜지 않는다(gotchas.md 9절)
- 여러 개 고르기는 요약 탭에 ✓·✕가 나오지만 교사 화면에서 '정답 여부 표시'를 켜도 보기마다는 안 붙는다(하나만 고르기에는 붙음)
- CL 난수는 학생마다 다르고 새로 고쳐도 그대로다
- 학생 시험은 로그아웃된 크롬이나 앱 안 브라우저에서 한다. 앱 안 브라우저의 수식 칸에는 `type`이 안 들어가니 `key`로 한 글자씩 보낸다: `( x - 2 ) ^ 2 Right = 4`(지수·분수에서 나올 때 `Right`, 표의 다음 칸은 `Tab`, 분수 뒤에는 `Right Tab`). 화면을 바로 열려면 학생 주소 끝 `#screenId=<화면 id>`를 바꾸고 새로 고친다
