# 컴포넌트·CL 쓰는 법 모음 (2026-12-22 시험)

- ✅ = 시험 액티비티를 만들어 **학생 미리보기**(교사 로그인)에서 확인한 것. 5절은 실제 수업 세션(학생 2~4명)에서 확인한 것이다
- **[계산만]**·**[짐작]** = 학생 화면에서는 안 봄
- `[문서 없음]` = CL 공식 문서에 없는 명령. 편집기 lint와 미리보기로 확인하며 쓴다
- 4절은 안 되거나 시험하지 않은 것이다. 쓰기 전에 시험 화면부터 만든다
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
- 그래프 컴포넌트는 `squareAxes`가 켜져 있고 범위를 CL로 정하지 않으면 저절로 맞는다. `makeBounds`로 정하면 그 범위대로 늘어난다 → 반반 화면은 1:1, `two-third` 왼쪽은 1.34:1(gotchas.md 8절). **그림판도 반반 화면이면 1:1**이다. 1.34:1로 두면 점 그림이 세로로 늘어난다(학생 화면에서 봄, 2026-12-23)

### 그린 뒤에만 결과 보이기 (학생 화면에서 봄, 2026-12-23)
```
단추 btd1:   disabled: not(sk1.sketch.strokeCount > 0) or btd1.pressCount > 0
그림판 sk1:  disableSketch: btd1.pressCount > 0
```
- 예상을 그려야 단추가 열리고, 누르면 그림이 잠긴다. 그림판도 그래프처럼 `number(…)`, `numberList(…): aggregate(…)`를 받아 배경에 반의 점을 겹칠 수 있다(배경 그래프는 JSON의 `sketch.calculatorState`). 학생이 그린 그림은 남는다
- `strokeCount`는 선의 수만 센다. 두 자리에 나누어 그렸는지는 못 가린다(크롬북에서 봄) → 발문으로 알리고, 더 그릴 수 있어야 하면 `disableSketch`를 넣지 않는다

### 그래프를 그림판의 바탕으로 (부품 `바탕그림판`)
- `sketch`에 `background: {"type": "graph"}`와 `calculatorState`를 넣는다. 그은 선이 새로 고쳐도 남는다 **[학생 화면]**.
- 정사각형으로 그려져 낮은 화면에서는 아래 15%쯤이 처음에 안 보인다 → `ymin`을 넉넉히 내린다.
- 눈으로 교점을 읽으면 안 되는 그림은 격자를 뺀다.

## 2. 학생이 쓴 것을 읽어 그래프로

칸을 막는 조건(`y=…`, `3x`, `Infinity`)과 부등식 칸은 answer-checking.md.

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

### 학생이 쓴 규칙을 되풀이하기 (학생 화면에서 봄, 2026-12-23)
```
rule1 = simpleFunction(tb1.cellContent(1,3), "p")
function("W_{1}"): when isBlank(tb1.cellContent(1,3)) simpleFunction("0", "p") when isUndefined(rule1.evaluateAt(1)) and isUndefined(rule1.evaluateAt(2)) simpleFunction("0", "p") otherwise rule1
그래프:  W_{1}\left(x\right)=0
         B_{1}=\left\{\left|W_{1}\left(A_{1}\right)\right|<1000000000000:W_{1}\left(A_{1}\right),98765.432\right\}        (다음 항도 앞 항을 넣어 이어 감)
```
`p+4`, `p^2`, `p/2+3000`으로 수열의 항이 만들어진다. 글 속 칸은 `simpleFunction(n1.inlineMathLatex("a1"), "k").evaluateAt(0.5)`로 읽는다.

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
- 보기 잠그기: `disableChoice(3): not(nm.submitted)` [문서 없음]. 여러 개 고르기에서도 된다: 보기마다 `disableChoice(1): btn1.pressCount > 0`을 두고, 단추는 정한 개수를 골라야 열리게 하면 고른 뒤 못 바꾼다(학생 화면에서 봄, 2026-12-23)
- 물음 글(`prompt`)에는 수식이 안 된다 → 물음은 바로 위 메모에(screen-layout.md 3절). 번호 여러 개를 한 줄 단추로 고르는 꼴도 그 절
- **한 번만 여는 단추**: `disabled: this.pressCount > 0 or not(chk1.number("Q") = 0)`. 번호가 알맞은지(`Q`)는 단추의 값을 받지 않는 **다른 숨긴 그래프**에서 본다. 이 꼴은 크롬북에서 됐다. 같은 그래프에서 보면 단추 → 그래프 → 단추로 물릴 것이다 **[짐작]**
- 단추 줄 모양: 컴포넌트 JSON에 `choiceLayout:"segment"`, `enforceOptionSelected:true`, 대시보드에서 빼려면 `hideFromDashboard:true`. 화면 안의 모드 바꾸기 단추로 쓴다. 모양과 `isSelected`는 확인했고, 나머지 두 칸의 효과는 따로 시험하지 않았다
- **답을 고르는 물음에는 `enforceOptionSelected`를 켜지 않는다** **[학생 화면]**: 첫 보기가 골라진 채 시작해 안 고른 학생도 답한 것이 되고, 첫 보기가 정답이면 맞은 것이 된다. 그림을 바꿔 보는 단추에만 켠다
- **앱이 이유 없이 잠그는 두 경우** **[학생 화면]**(앱의 동작)
  - 이유 칸을 켠 객관식(`showExplanation:true`)은 이유를 비우면 [답변 공유](`showPeerResponses`가 꺼져 있으면 [제출])가 잠긴다. 낸 뒤에 다음 물음이 열리는 화면이면 모르는 학생이 멈춘다 → `explainPrompt` 끝에 `잘 모르겠으면 모르는 점을 쓰시오.`(넣은 모습은 학생 화면에서는 안 봄)
  - 글 칸이 둘이고 단추가 맨 아래 하나인 화면은(친구 답을 끈 칸. 켠 칸은 칸마다 [답변 공유]가 따로 있다 → screen-layout.md 2절) ①을 비우고 ②만 쓰면 단추가 잠긴다 → 칸 가까운 메모에 `두 칸을 모두 쓴 후 맨 아래의 단추를 누르시오.`(화면에 보이는 단추 이름으로) ①만 비었으면 `위의 칸도 쓴 후 …`

### 순서 놓기 → 그래프 ✅
그래프 CL에 `numberList("L"): ord.order`. 학생이 놓은 순서대로 막대나 점을 다시 그릴 수 있다.
- 순서를 단추로 남길 때: 화면이 뜨자마자 누르면 순서를 못 읽어 기록이 비고 **[학생 화면]**, 옮기자마자 누르면 앞 순서가 남을 수 있다 → 단추 이름은 `pressCount`가 아니라 **기록이 있는지**로 바꾼다. 기록한 순서를 단추 아래에 보이고, 지금 카드와 다르면 다시 누르라고 한다 **[계산만]**(고친 꼴은 학생 화면에서는 안 봄)

### 반 전체 모으기 ✅ (세션, 학생 2명)
```
버튼 b:    capture("a"): q.numericValue
           disabled: isUndefined(q.numericValue)
그래프 CL: numberList("A"): aggregate(b.lastValue("a"))
```
- 위 코드는 `3x`도 3으로 담는다 → 막은 값을 담는다(answer-checking.md 1.2)
- 버튼을 안 누른 학생은 안 들어간다. 화면의 지금 값을 바로 모으면 안 한 학생의 처음 값이 섞인다
- 모인 수: 그래프에서 `\operatorname{length}\left(A\right)`. CL의 `aggregate(b.lastValue("a")).length`도 되지만 그래프의 수와 한 화면에 섞지 않는다(feedback-timing.md 4절)
- 그래프가 셈한 값(`g.number(…)`)을 `capture`하면 점이 조용히 빠질 수 있다. 쓴 답을 담고 셈은 모으는 그래프에서(feedback-timing.md 7절). 누르기 전에 이미 정해져 안 바뀌는 값이고 `disabled: not(g.number("a") > 0)`으로 값이 온 뒤에만 눌리게 하면 담아도 된다 **[학생 화면]**. 학생이 움직인 점의 자리(부품 `고르는점`)도 담는다. 다만 움직인 직후에는 앞의 자리가 담길 수 있으니 담길 값을 단추 위나 점 옆에 보인다(feedback-timing.md 7절)
- 아래는 2026-12-23~24에 학생 화면에서 본 것
  - **처음 낸 답만 모으기:** `numberList("U"): aggregate(btn1.history("u1").elementAt(1))`. `lastValue`를 모으면 자료를 본 뒤 고친 예측이 섞인다
  - **`aggregate`에는 자기 답도 들어간다** → 글을 '우리 반의 답(내 답도 있음)'으로 쓰거나 자기 점을 다른 모양으로 위에 그린다
  - **조건에 맞는 반의 그래프만:** 계수를 목록으로 모으고 `y=U\cdot V^{x}\left\{W=1\right\}\left\{0<V\right\}`처럼 조건을 이어 붙인다. 목록의 처음 값은 `U=\left[98765.4321\right]`
  - **같은 답은 하나로 모아 표에:** `U=\operatorname{sort}\left(\operatorname{unique}\left(P\left[F=1\right]\right)\right)`, `cellContent(1,2): when g1.number("n_{1}") = 1 "${g1.number("a_{1}")}" otherwise ""`, `cellEditable(1,2): false`
  - 반의 답은 자기 답을 낸 뒤에 보인다. 먼저 보이면 베껴 쓴다(혼자 시험하면 안 드러남). 점의 수를 말할 때는 `(겹친 점도 각각 셈)`을 붙인다
  - 반의 답을 보고 하는 말은 누를 때 보인 반의 수를 `capture("seen")`으로 남기고 0보다 클 때만 쓴다. 앞 화면의 답을 알려 주는 단추는 막고 이유를 보이되, 끝내 못 찾은 학생도 열리게 앞 화면을 세 번 누르면 연다
- **열어 둔 화면에는 친구의 새 답이 20~26초 뒤에 더해진다** **[학생 화면]**. 앱이 30초쯤마다 가져오는 듯하다 **[짐작]**. 화면을 새로 열면 바로 보인다 → 화면 글이나 교사 팁에 `친구가 새로 낸 답은 30초쯤 뒤에 저절로 더해진다.` 시험할 때도 30초를 기다린다. [답변 공유]로 낸 친구의 글도 20초 넘게 안 나올 때가 있고, 새로 고치거나 앞 화면에 갔다 오면 나온다 **[학생 화면]**
- 새로 고친 직후 내 것만 센 수가 스치는 것과 `모으는 중`은 feedback-timing.md 4절
- 창을 닫은 학생의 자료는 목록에 남는다(20초쯤 봄) **[학생 화면]**. 교사가 내보낸 때는 안 봤다
- 앞 화면을 건너뛰어 0명이면 그래프가 텅 빈다 **[학생 화면]** → 예시 비율로 그리고 어느 자료인지 글로 밝힌다
- **답 칸이 여러 줄이면 맞힌 줄의 답만** 모아 보인다. 한 줄만 맞혀도 반의 답이 모두 보이면 다른 줄의 답이 읽힌다 **[학생 화면]**
- 모으는 쪽이 '곡선 위인가'만 보면 자기 문제와 상관없는 점도 들어간다 → 자기 문제에 대해 맞을 때만 값을 남긴다 **[계산만]**(틀린 점이 빠지는 것은 학생 화면에서는 안 봄). 그래프의 판정을 담으면 feedback-timing.md 7절의 잠금을 함께
- 혼자면 반의 선이 내 굵은 선에 가린다 **[학생 화면]** → 내 선을 먼저 그려 가는 선이 위에 오게 하고, 글에 내 것도 수에 든다고 쓴다 **[계산만]**(고친 꼴은 학생 화면에서는 안 봄)
- 앞 화면을 맞히거나 여러 번 눌러야 열리는 화면은 교사 팁에 **앞 화면도 함께 열어 두라**고 적는다. 교사가 한 화면씩만 열면 막힌다 **[학생 화면]**
- **한 학생의 여러 시도를 모으기** **[학생 화면]**: 누를 때마다 `capture("c")` → 다음 화면의 그래프에 `numberList("P_{1}"): aggregate(bt.history("c").elementAt(1))`을 시도마다 두고 `J=\operatorname{join}(P_{1},…)`. 덜 누른 학생이 섞여도 된다. 꺼내 쓸 때는 있을 수 없는 처음 값(98765)을 거른다. 부품 `시도모으기`
- 그래프 안의 단추로 쌓은 여러 값은 수 하나로 묶어 보낸다: 1~99의 값 일곱까지 `W\to 100W+값`, 다음 화면에서 `mod(floor(P/100^j),100)`. 부품 `묶기`, `펼치기` **[학생 화면]**
- 미리보기에서는 `aggregate(그래프.number())`가 안 나온다 → 단추의 `capture`를 모은다.
- 자리마다 쌓아 그리면 학생이 많아도 넘치지 않는다(부품 `세기`, `쌓은점`). **색이 다른 점을 이어 쌓을 때는 간격을 모두 더한 목록에서** 정한다. 색마다 따로 정하면 학생이 많아질 때만 겹친다.
- 반의 점이 없는 자리에만 보기 점 두기: `K`는 보기 점의 자리, `U`는 반의 점. `W=\left[\operatorname{min}\left(\left|k-U\right|\right)\operatorname{for}k=K\right]`, `K_{1}=K\left[W>0.25K\right]`. `0.25K`는 가깝다고 볼 거리(자리가 모두 양수일 때)이고, 꼭 같은 자리만 빼려면 `W>0`. `U`의 끝에 먼 수를 하나 이어 빈 목록을 막는다.
- 모은 것으로 "만들 수 없는 것"을 물을 때는 만들 수 있는 것이 모두 나온 뒤에만 물음을 연다. 모자라면 컴퓨터가 채운다.
- 점마다 다른 값은 목록을 이름표로 쓴다(`${D_{3}}`). 첨자가 붙은 목록도 된다 **[학생 화면]**.

### 친구가 낸 값 하나 받기 (갤러리 없이) **[학생 화면]**
- 숨긴 그래프가 반의 목록에서 내 것과 다른 값 하나를 고르고(`shuffle(Q,s)[1]`), 받기 단추가 `capture`한다 → 새로 고쳐도 같다. 친구 것이 아직 없으면 컴퓨터의 값을 주고 그렇다고 밝힌다. 값이 오기 전에는 잠그고 "불러오는 중이다."
- 학생마다 다른 과제: 단추의 스크립트에서 `rn = randomGenerator().int(1,8)`, `capture("p"): …`. 갤러리에서 친구가 풀 때도 낸 학생의 과제가 그대로 온다.

### 예상을 정하는 점 **[학생 화면]** (부품 `고르는점`)
- **움직이기 전에는 [정하기]를 잠근다:** 점을 축 바로 밖(축이 2부터면 1.9)에 두고 `disabled: not(g.number("p") > 1.95)`. 단추 아래에 이유를 보인다.
- 정한 뒤에는 티커로 되돌린다: `number("v")`(눌렀으면 1), `number("q"): bt.lastValue("p")`, `\left\{v=1:\left\{q>0:p\to q\right\}\right\}`. `q>0`은 새로 고친 직후 값이 아직 안 왔을 때를 막는다.
- 이름표는 따로 둔 숨긴 점에 붙여 끝에서 안 잘리게 자리를 누른다: `\min(4.5,\max(p,2.5))`.
- 수직선은 점이 실제로 가는 데까지만 그린다. 눈금이 더 넓으면 거기로 옮기려 한다 **[AI 학생]**.
- 처음 자리의 값은 예상으로 정할 수 없다 → 정답이나 학생이 고를 만한 답의 자리를 피한다 **[학생 화면]**.
- 처음 자리를 범위 바로 밖에 두면, 끝 너머로 움직일 때 처음 자리에 붙어 [정하기]가 다시 잠긴다 → 티커로 "한 번 움직였음"을 적고 그 뒤로는 끝값으로 본다 **[학생 화면]**. 부품 `고르는점`에는 아직 없다.

### 숨기고 보이기 **[학생 화면]**
- 그래프 컴포넌트를 `hidden`으로 숨겼다가 보여도 그림이 제대로 나온다. 숨긴 그래프도 값은 낸다(티커만 멈춤).
- 그래프 안의 단추를 숨길 때는 자리를 그림 밖으로 보낸다: `y-20\left(1-o\right)`.
- 정해진 몇 가지 결과만 나오는 표는 그래프의 셈을 담지 않고, **고른 것만 담아** CL에서 미리 셈한 값을 고른다. 늦게 온 값이 담길 자리가 없다.

### 누르고 움직이는 것 (따로 적은 것 말고는 **[학생 화면]**)
- **글 칸에 쓰면 다음 물음을 여는 단추:** `disabled: this.pressCount > 0 or isBlank(tx3.content)`. (2)의 글이 (1)의 답을 비칠 때 쓴다. 연 뒤 (1)을 지워도 (2)는 남고, (1)이 비면 [제출]이 잠긴다.
- **단계를 `bt.pressCount`로 세지 않는다.** 빨리 두 번 누르면 숨기 전에 2가 된다 → 단계마다 다른 단추를 두고 `pressCount > 0`만 본다.
- 빨리 두 번 누르면 같은 값이 두 번 담긴다 → 그래프에서 `history` 목록의 바로 앞과 같은 것을 빼고 센다. 다른 단추 `ck1`을 누른 뒤 2초 동안 잠그는 데는 `timeSincePress`를 써도 된다: `disabled: … or (ck1.timeSincePress(2) > 0 and ck1.timeSincePress(2) < 2)`. 저절로 풀리고, 새로 고친 뒤에도 눌린다. **이 짧은 막기에만 쓴다**(대기 시간으로 쓰면 화면을 오갈 때 풀린다).
- 좌표가 식인 점 `(a, e^{a})`을 움직이면 곡선을 따라 움직인다.
- 그래프의 원 위에 이름표를 얹어도 원이 눌린다. 원소마다 점을 두고 누르면 다음 원소로 가는 대응 그림도 된다.
- 단계가 넘어갈 때 점을 처음 높이로 한 번만 되돌리기: 티커 `\left\{m<c: p\to 5\right\}, \left\{m<c: m\to c\right\}`(`c`는 CL이 보내는 지금 단계, `m`은 그래프가 기억하는 앞 단계로 처음 0, `p`는 점의 높이)
- 티커의 움직임은 새로 고치면 처음부터 다시 나오고 그동안 끝 글이 숨는다 → "… 중이다"를 보인다. 쓴 글 답은 남는다.
- 쓴 수만큼 가지가 그려지는 수형도: 목록이 든 매개변수 식으로 그린다(쓴 활동이 있음).

### 그래프를 기다리지 않는 셈 **[학생 화면]**
- CL의 `simpleFunction("\\log\\left(x\\right)","x").evaluateAt(…)`에서 `\\log`, `\\operatorname{floor}`, `\\operatorname{mod}`가 된다. 문자를 넷, 다섯 써도 된다. 간단한 판정은 그래프 없이 CL에서 바로 한다.
- 계수로 다항식을 꾸며 보이기(0, 1, -1, 소수): 부호와 계수를 나눈 CL로 한다. 긴 식은 수식 둘이나 셋으로 나눈다(이어진 자리에 틈이 보이지만 읽는 데 지장 없음).

### 반의 답이 적을 때 [예시 답 보기] (크롬북에서 봄, 2026-12-23)
```
그래프 식(숨김):  E=0        C=(그래프에 보이는 반 답의 수)
그래프 CL:        number("E"): when add1.pressCount > 0 1 otherwise 0
단추 add1:        hidden: btn1.pressCount = 0 or this.pressCount > 0 or not(g1.number("C") < 6)
                  label: "예시 답 보기"
예시 식:          끝에 \left\{E=1\right\}, 회색 점선(lineStyle DASHED)
```
- 기준은 6개와 '한 학생이 내는 답의 수×3' 가운데 큰 것. 세는 값도 모든 자리의 답을 더한 수로 맞춘다. `aggregate(…).length`는 틀린 답도 세니 **그래프에 보이는 수**로 정한다. 두 모임 가운데 하나가 비었으면 0으로 본다
- 예시는 그래프 식으로만 두고 반 목록에 섞지 않는다. 반이 이미 낸 자리에는 그리지 않는다: `Z_{1}=\operatorname{total}\left(\left\{\left|V-\left(-8\right)\right|<0.4:1,0\right\}\right)`를 두고 점에 `\left\{Z_{1}=0\right\}`
- 찾아야 할 특별한 답은 예시에서 뺀다. 글: `회색 점선: 활동을 위해 만든 예시 답. 우리 반의 답이 아니다.`
- 될 수 있는 답이 두 자리뿐이면 기준을 6으로 두지 않는다 → **점이 있는 자리의 수**를 세어 2보다 적을 때만 **[계산만]**
- 예시는 색과 모양을 모두 다르게 **[학생 화면]**. 예시를 보이는 동안은 `모인 사람 수`를 말하는 글도 `지금 보이는 수는 예시 답의 수이다.`로 바꾼다 **[계산만]**
- 예시가 뒤 화면의 답을 보이면 넣지 않고 까닭을 교사 팁에 적는다
- 학생이 글을 쓰기 시작하면 잠근다: `disabled: not(isBlank(글칸.content))`. 쓴 뒤에 누르면 수가 바뀌어 자기 글이 틀려 보인다 **[학생 화면]**

### 난수와 표본 (학생 화면에서 봄, 2026-12-24)
- **비복원추출:** 난수를 여러 개 뽑으면 같은 번호가 겹친다 → 난수 z 하나만 `capture`로 남기고, 대상마다 정한 큰 수 M을 곱해 번호표를 만든 뒤 가장 작은 다섯을 고른다. 새로 고쳐도 표본이 그대로다
```
K=\operatorname{mod}\left(zM,999983\right)
R=\left[\operatorname{total}\left(\left\{K\le K\left[i\right]:1,0\right\}\right)\operatorname{for}i=\left[1...60\right]\right]        C=N\left[R\le 5\right]
```
- **난수가 오기 전에 눌리지 않게:** `disabled: this.pressCount > 0 or not(s1.number("z_{0}") > 0)`
- 모든 학생에게 같은 결과를 넣었으면 그림 밑에 `모의실험 한 번의 결과이고 다시 하면 달라진다. 우리 반의 자료가 아니다.`
- **짧은 꼴(비복원추출의 평균)** **[학생 화면]**: CL `number("s"): randomGenerator().int(1,1000000)`, 그래프 `\operatorname{mean}\left(\operatorname{shuffle}\left(M,s\right)\left[1...100\right]\right)`. 새로 고쳐도 그대로다. 골라낸 것의 자리를 알아야 할 때만 번호표 방법을 쓴다. 부품 `모집단`, `표본평균`
- 8000개짜리 목록을 만들고 섞는 화면이 뜨는 데 1초쯤(PC). 크롬북은 안 봤다. 되풀이한 결과는 미리 셈한 목록을 넣고 컴퓨터의 결과라고 밝힌다.
- 우연이 드는 자료는 몇천 번 돌려 반전이 드물게라도 뒤집히지 않는지 본다.

### 폴리패드 값으로 채점 ✅
빈칸 타일(`name:"question-blank"`)에 `exports:[{"name":"c1","fn":"correct","value":false}]`를 두고 `pp.value("c1")`로 읽는다. `solution`은 base64다(35 → `MzU=`). 자세한 것은 polypad.md.

### 3D 그래프 ✅ (PC, 크롬북 하나)
- 그래프 상태의 `graph`에 `product:"graphing-3d"`와 `zmin`·`zmax`를 넣는다
- CL `number("k")`로 값을 바꾼다. 예: `z=k`로 구를 자르는 평면의 높이
- **안 뜨는 기기가 있다:** 크롬북의 앱 안 브라우저에서는 안 뜬다. 크롬북의 보통 크롬에서는 잘 떴고(활동 하나, 2026-12) 노트북에서는 2~5초에 뜬다 **[크롬북]**·**[학생 화면]** → 평면 그림과 단추를 함께 두면 3D 없이도 끝까지 풀렸다 **[크롬북]**. 글: `이름이나 그림이 보이지 않으면 위의 그림과 단추를 사용하시오.` 소개 글에도 밝힌다
- **점선:** 3D에서는 `lineStyle`이 안 듣는다 → 짧은 선분의 목록으로 그린다. 3D에서는 `\operatorname{segment}`가 된다(2D에서는 안 됨) **[학생 화면]**
```
T_{1}=\left[0,0.12,0.23,…\right]        T_{2}=\left[0.08,0.19,0.31,…\right]        (토막마다 시작과 끝의 비율)
\operatorname{segment}\left(\left(a_{1}+T_{1}\left(a_{2}-a_{1}\right),b_{1}+T_{1}\left(b_{2}-b_{1}\right),c_{1}+T_{1}\left(c_{2}-c_{1}\right)\right),\left(a_{1}+T_{2}\left(a_{2}-a_{1}\right),…\right)\right)
```
- 겹치는 점의 이름은 보는 방향마다 한 이름표(`A(B)`)로 묶는다 **[학생 화면]**
- **식 목록과 슬라이더가 보이는 3D**(`exhibitMode:false`)와 ▶가 된다 **[미리보기]**, 크롬북에서도 뜬다 **[크롬북]**. 짜임은 calculator-activity.md
- **점의 이름표(`showLabel`)가 안 나온다** **[계산기]** → 짧은 선분으로 글자를 그려 점을 따라 움직이게 한다: `scripts/letters3d.py`의 `letter()`. 처음 방향에서만 바로 읽히고 많이 돌리면 납작해진다. 글에서 부르는 점은 그림에도 이름을 넣는다
- **반투명은 저장되지 않는다:** 학생이 렌치 → 옵션 더 보기 → 반투명 표면을 직접 켜야 하고, 화면을 옮기면 풀린다. 식마다의 `fillOpacity`도 안 먹는다 → 구는 굵기 0.25의 위선 35개와 경선 30개로 그렸다(PC에서 초당 60장, 크롬북의 속도는 안 봄)
- 칠한 바닥과 면은 뒤와 아래를 가린다 → 테두리와 가는 줄로 나타낸다. 바닥에 색을 쓰면 아주 옅게, 도형보다 0.03 아래에 둔다
- 매개변수로 나타낸 곡선(`parametricDomain`)과 그 목록이 된다
- 켜고 끄는 평면은 `((x,y,z)-A)·n=0`, `|(x,y,z)-A|=|(x,y,z)-B|`로 쓴다. `f(x,y,z)=0`은 함수의 정의로 읽혀 ○가 안 생긴다
- 상자(보기 범위) 밖의 글자는 잘린다 → 축의 끝보다 1쯤 크게. 점의 크기는 여럿이면 3~5, 이름 붙는 점은 8쯤
- 처음 보는 방향(`worldRotation3D`)을 꼭 눈으로 확인한다. 바닥 밑에서 보고 있던 적이 있다. `scripts/letters3d.py`의 `rotation(방위각, 올려본각)`이 수 9개를 만든다
- **고르는 잣대:** 한 방향에서는 틀리게 보이고 돌려 봐야 보이는 것. 3D가 안 떠도 물음에 답할 수 있게 글과 수를 함께 둔다

### 기하학 도구와 행렬 (2026-12)
- 기하학: `input/graph`의 `calculatorState.graph.product`를 `"geometry-calculator"`로 둔다. `geometryToolbar`로 학생에게 보일 도구를 고르고, 점을 미리 놓아 둘 수 있다. 작도한 것을 CL로 읽을 수 없다(`undefined`) **[미리보기]** → 자동 채점은 기대하지 않고, 작도한 뒤 이유를 쓰게 한다
- 안 본 것: 크롬북에서 손가락으로 작도하기, 새로 고친 뒤 작도가 남는지, 대시보드에 보이는 모습
- 행렬 계산기는 넣을 수 없다(편집기의 목록에도 학생 화면의 계산기에도 없음)
- **학생이 못 지우게 식마다 `readonly: true`**(도형, 메모, 폴더, 슬라이더). 안 잠그면 원 하나를 지울 때 중심과 원 위의 점까지 지워진다. 잠가도 점 움직이기, ▶, ○는 된다. 계산기 활동의 메모와 슬라이더도 같다 **[미리보기]**
- **점 가두기:** `F=(p,q)`로 두고 p, q의 슬라이더에 `hardMin`, `hardMax`. 끝값에 식을 쓰면 원 안에 갇힌다. 뜻이 깨지는 자리로도 못 가게 한다.
- 만드는 꼴: 비밀 폴더의 id는 `**dcg_geo_folder**`, 식은 `circle(O,5)`, `glider(C,0.13)`, `segment`, `midpoint`, `perpendicular(선분,점)`, `line`, `intersection`, `distance`. 도구는 `geometryToolbar:{toolbar:'custom', toolbarState:{point:{visible:true},…}}`에 준 것만 나온다. 벡터를 쓰려면 `vector`도 켠다 **[계산기]**. `q(x,y)=0`처럼 함수 이름으로 쓴 식은 안 그려진다. 보이는 폴더에는 `y=h_{1}(x)`만 두고 뜻은 비밀 폴더에 둔다.
- 자유로운 점은 둘레가 연한 큰 점, 교점과 중점은 작은 점으로 보인다(교사 팁에 적는다).
- 활동 안의 말은 중점이 '중심점', 직선이 '선', 수선이 '수직'이다(desmos.com과 다름). 안내는 활동 안의 말로. 도구 안내의 차례가 작도 순서와 같으면 답이 된다.
- 그림 칸은 납작하고(1366×610에서 가로가 세로의 2.4배쯤) 위쪽은 도구 막대가 덮는다. 점이 도형에 안 붙고 따로 찍히면 마우스를 올리고 잠깐 뒤에 누른다. 자취 도구가 없다.
- 의미가 있는지 먼저 본다. 다섯을 만들어 둘만 썼다(predict-and-share.md 1절).

## 4. 안 되거나 시험하지 않은 것
| 것 | 상태 |
|---|---|
| `construction.points`, `construction.circles`(기하 도구의 작도 읽기) | 두 가지 꼴로 썼으나 값이 안 읽힘. 까닭 모름 |
| `playFeedback`(화면 피드백 캐릭터) | 캐릭터는 나오나 글이 비어 있음. 단계별 도움은 `submitCount`로 만든다 |
| `preventNextNavigationReason`(다음 화면 막기) | 미리보기에서도 수업 세션에서도 안 막힘. 막아야 하면 `coverText` |
| `sketch.yValuesAt(t)`, `hideSketch` | 공식 문서에는 있음. 우리 화면에서 시험 안 함. `sketchYValues`는 폐기 예정이라 쓰지 않음 |
| 그래프에서 `(식 with A=A+(1,2))` | 작도 시험에 함께 넣어서 되는지 가리지 못함 |
| 그래프의 `random`이 학생마다 다른지 | 두 학생이 같은 값이었으나 우연일 수 있음. 학생마다 달라야 하면 CL `randomGenerator()` |

## 5. 교사 대시보드에 제대로 보이게 하기 ✅ (수업 세션, 2026-12-22)
미리보기만으로는 알 수 없었던 것들이다. 자동 채점이 있는 활동은 단일 코드 세션에 학생 두 명으로 들어가 요약 탭을 꼭 본다.

| 증상 | 원인 | 고치는 법 |
|---|---|---|
| 정답인데 ✓가 아니라 ● | 보기 전용 그래프(`exhibitMode:true`)의 `correct`는 무시됨 | **학생이 답을 쓰는 칸**(표·수식 답변)에 `correct: (지금 답이 맞음)`. 그래프에는 `readOnly: true` |
| 아무것도 안 한 화면에 ● | 처음부터 하나가 골라진 객관식(모드 바꾸기 단추)을 응답으로 셈 | 그 객관식에 `readOnly: true` |
| 교사용으로 숨긴 메모가 안 보임 | `hidden: true`는 교사 화면에서도 숨김 | 답 칸의 `warning: when 조건 "" otherwise "처음 쓴 답: …"`. 요약 탭에 ⚠, 마우스를 올리면 글이 나옴 |
| 맞게 고르고 까닭까지 썼는데 ● | 이유 칸을 켠 객관식(`showExplanation:true`)에 `correct`. 맞은 학생이 모두 ●, 틀리면 ✕ | 이유 칸을 끄고 `readOnly: true`인 글 칸을 따로 둠. 또는 객관식을 `readOnly: true`로 빼고 고른 것을 값 칸에: `correct: (값 조건) and mc.isSelected(2)`. 둘 다 ✓ 확인(학생 셋). 표만 맞고 안 고르고 넘어가면 ✕. 같은 화면에 표나 수식 칸이 없으면 앞의 방법만 됨 |
| 채점 칸은 다 맞았는데 ● | 같은 화면에 `correct` 없는 글 칸이나, 고르기가 든 메모(`inlineDropdown`)가 있음 | 그 글 칸·메모에 `readOnly: true`(입력은 되나 글 칸에 [제출]이 안 나온다. 고장이 아님. 갤러리 안에서는 보일 수 있다. `submitted`를 조건으로 쓰는 칸에는 넣지 않는다. 쓴 글이 교사에게 저장되는지는 안 봄) |
| 틀린 학생이 ✕가 아니라 ● | 학생이 아직 그 화면에 있음(보고 있는 화면은 ●) | 학생을 채점하지 않는 화면으로 옮기고 봄 |
| 맞게 냈는데 ✕나 빈칸 | 버튼을 누르고 3초쯤에 창을 닫아 저장이 안 된 것으로 보임(한 번 봄) | 마지막 답 뒤에는 다른 화면으로 옮긴 다음 닫음 |
| 틀린 칸이 있는데 ⚠만 보임 | 맞은 칸의 `warning`이 다른 칸의 ✕를 가림 | `warning`은 그 화면의 답 칸이 **모두 맞을 때만** 뜨게 |

- **✓의 뜻: 지금 쓴 답이 맞음.** 단추를 눌렀는지와 다르다. `correct`에 `btn.pressCount > 0`이나 '누른 값 = 지금 값'을 넣지 않는다. 맞게 고치면 ✓, 틀리게 고치면 ✕로 바뀐다(대시보드에서 봄. 한 번도 안 누른 학생의 ✓는 코드로만 봄). ●는 채점하지 않는 답이 있거나 아직 그 화면에 있다는 뜻
  - 그래프의 판정을 읽으면 그 그래프가 **지금 값**을 받아야 한다. `lastValue`를 받으면 다시 누르기 전까지 안 바뀐다
  - `pressCount > 0`을 뺄 때는 그것이 대신 막던 것을 넣는다: 객관식을 고름, 빈칸 없음, 범위 조건, 칸이 읽힘(`3x`로 고친 답이 ✓로 남지 않게. answer-checking.md 1.2)
  - 예외 둘은 `correct`를 `lastValue`로 판정하고, 고쳤으면 다시 누르게 안내한다 **[계산만]**(대시보드에서는 안 봄): ① `history`로 '한 번 맞히면 ✓'를 보는 화면 ② 친구에게 **보내는 것까지가 할 일**인 화면(고치기만 하면 친구에게는 틀린 것이 간다)
- ⚠는 ✓/✕ 대신 나온다. 꼭 봐야 할 학생에게만 뜨게 조건을 좁히고, '까닭을 안 냄' 같은 알림에는 쓰지 않는다
- 글 칸이나 객관식을 `readOnly`로 빼면 까닭을 안 써도 ✓가 된다 → 교사 참고 사항에 밝힌다. 답 칸이 모두 `readOnly`면 표시가 가로줄(—). 같은 화면에 `correct`를 받을 표가 없으면 객관식을 `readOnly`로 빼지 말고 `correct: this.isSelected(정답)`을 둔다 **[계산만]**(대시보드에서는 안 봄). 여러 개 고르기의 `correct`는 ✓가 된다 **[대시보드]**
- 버튼을 여러 번 누른 기록: `btn.history("a1").elementAt(1)`이 처음 값. 버튼의 `resetOnChange`는 `timeSincePress`만 0으로 되돌리고 `pressCount`·`lastValue`·`history`는 남긴다(2026-12-22 확인). 옛 판정을 푸는 데는 안내 글과 다음 물음에서 '지금 값 = 마지막에 누른 값'을 견준다: `a1 = btn.lastValue("a1")`(a1은 막은 값. answer-checking.md 1.2). `correct`에는 넣지 않는다
- 처음 값은 반으로도 모을 수 있다(3절 '반 전체 모으기')
- 친구 답은 자기 답을 낸 뒤에 보이고 이름도 함께 나온다. 틀린 답을 내도 보이니 채점하는 칸에는 켜지 않는다(gotchas.md 9절)
- 여러 개 고르기는 요약 탭에 ✓·✕가 나오지만 교사 화면에서 '정답 여부 표시'를 켜도 보기마다는 안 붙는다(하나만 고르기에는 붙음)
- CL 난수는 학생마다 다르고 새로 고쳐도 그대로다
- 학생 시험은 로그아웃된 크롬이나 앱 안 브라우저에서 한다. 앱 안 브라우저의 수식 칸에는 `type`이 안 들어가니 `key`로 한 글자씩 보낸다: `( x - 2 ) ^ 2 Right = 4`(지수·분수에서 나올 때 `Right`, 표의 다음 칸은 `Tab`, 분수 뒤에는 `Right Tab`). 화면을 바로 열려면 학생 주소 끝 `#screenId=<화면 id>`를 바꾸고 새로 고친다. 답을 쓴 뒤에는 [이전]·[다음]으로 옮기고 10초쯤 기다린 다음 주소를 바꾼다(student-testing.md 4절)
- 대시보드를 열면 참여 코드 창이 가린다. X를 좌표로 눌러도 안 닫히면 Escape **[대시보드]**
