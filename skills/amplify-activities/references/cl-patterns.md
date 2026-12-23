# 표준 화면 패턴

컴포넌트 CL은 `scripts/cl_screens.py`가 만든다. 이 문서는 **왜 그렇게 생겼는지**와, 문제마다 직접 써야 하는
지문(noteN)·그래프(gN) 작성법을 설명한다. 완성된 실제 예시는 `example-ellipse-unit.md`.

## 컴포넌트와 역할 (화면 번호 N)
| 이름 | 종류 | 핵심 동작 |
|---|---|---|
| noteN | 메모 | 그래프 값을 읽어 지문 표시 (직접 작성) |
| timerN | 그래프(**보임**) | 대기 막대. ticker가 `T_{left}`를 20→0으로 셈. CL: `number("P"): actN.pressCount`, `bounds: makeBounds(-1, 21, 0, 2)` |
| actN | 행동 버튼 | 새 예시. `timerN.number("T_{left}") > 0`이면 잠금(남은 초 `T_{c}` 표시), 정답 후 잠금 |
| tblN | 표 | 학생 입력. 형식 경고(`cellErrorMessage`), 칸별 ✅/❌(`cellSuffix`), 행 추가 금지, 어림값(≈) 숨김, 새 예시 때 비움(표의 `resetOnChange`) |
| chkN | 행동 버튼 | [정답 확인]. 누른 순간 표 값을 `capture("a1"..)`. 형식 오류면 비활성, 정답 후 잠금. 문제 번호도 `capture("n"): actN.pressCount`로 저장해, 새 예시 뒤에는 옛 답을 쓰지 않음(버튼의 `resetOnChange`로는 안 지워짐) |
| gN | 그래프(숨김) | 랜덤 값 생성(CL) + 정답 계산·판정(수식). 학생 답은 `s_{j}`로 들어옴. **판정 플래그 `I`(1/0)** |
| noteN_fb | 메모 | 정답 / ⚠️ 형식 경고 / 오답 피드백 |
| (연습장) | 그림판 | 풀이용, CL 없음 |
| 화면 CL | 화면 | (방탈출을 쓸 때만) `coverText`: 앞 화면 `g(N-1).number("I") = 1`이 아니면 가림. 단원 첫 화면엔 없음 |

데이터 흐름: `tblN 값 → chkN.capture → chkN.lastValue → gN의 s_{j} → gN의 I → (act/chk 잠금, 피드백, [잠금 사용 시] 다음 화면 cover, 점수)`
- "checked"(= 같은 문제에서 지금 표 값이 마지막으로 제출한 값과 같음)일 때만 ✅/❌를 보여 줘서, 학생이 답을 고치면 이전 판정 표시가 사라진다.

## 그래프 판정 패턴 (gN에 직접 작성)
기본값을 먼저 정의하고(CL이 덮어씀), 판정은 집합 표기 `\left\{조건:1,0\right\}`.

정수 답 1칸:
```
p=3
k=1
q=\operatorname{mod}\left(p-2+k,5\right)+2
L=2\max\left(p,q\right)
s=-1000
I=\left\{s=L:1,0\right\}
```
※ 1칸 화면을 생성기로 만들면 학생 답 변수 이름은 `s_{1}`이다(위 타원 예시는 생성기 이전에 만들어 `s`를 씀).

여러 칸(칸별 판정 + 전체):
```
s_{1}=-1000
s_{2}=-1000
I_{1}=\left\{s_{1}=X:1,0\right\}
I_{2}=\left\{s_{2}=Y:1,0\right\}
I=I_{1}I_{2}
```

무리수·분수 답(허용 오차):
```
w=\left[30,45,60\right]\left[k\right]
K=L\cos\left(\frac{w\pi}{180}\right)
s_{1}=-1000
I=\left\{\left|s_{1}-K\right|<0.001:1,0\right\}
```

순서 무관 글자 답(A=1 … H=8, letters 화면):
```
P\left(n\right)=\left\{n\le4:n+4,n\right\}
s_{1}=0
s_{2}=0
s_{3}=0
S=\operatorname{sort}\left(\left[s_{1},s_{2},s_{3}\right]\right)
T=\operatorname{sort}\left(\left[P\left(Q_{1}\left[i\right]\right),P\left(Q_{2}\left[i\right]\right),P\left(Q_{3}\left[i\right]\right)\right]\right)
I=\left\{\operatorname{total}\left(\left|S-T\right|\right)=0:1,0\right\}
```

문제은행:
```
X_{list}=\left[1,1,2,...\right]
i=1
x_{0}=X_{list}\left[i\right]
```
CL 쪽: `number("i"): rgen.int(1, N)`

부호 랜덤(음수 리터럴을 CL 조건문에 쓰지 않기 위해 그래프에서 변환):
```
e_{0}=1
h=2e_{0}-1
```
CL: `number("e_{0}"): rgen.int(0, 1)`

## 그래프에서 고르고 [확인]으로 판정하기 ✅검증 (2026-11-17)
학생이 그래프 위 점을 눌러 고른 뒤 [확인]을 눌렀을 때만 맞음·틀림을 보여 준다. 누를 때마다 판정이 바뀌면 이리저리 눌러 보며 답을 찾게 되니 버튼으로 끊는다. 점 누르기 자체(`clickableInfo`)는 editor-automation.md 9절.
그래프(`dots`) — 6×6 격자 점 36개 예. 아래 수식을 한 줄씩 넣고, 점 `(X,Y)`에 editor-automation.md 9절의 누르기 설정(`clickableInfo`)과 색을 준다.
```
i=[1...36]
X=\operatorname{mod}(i-1,6)+1
Y=\operatorname{floor}\left(\frac{i-1}{6}\right)+1
s=[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
T=\left\{X+Y=9:1,0\right\}
n=\operatorname{total}(s)
o_{k}=\left\{\operatorname{total}(\left|s-T\right|)=0:1,0\right\}
```
- `i`·`X`·`Y`는 같은 순서의 길이 36 목록(점 번호와 좌표), `s`는 고른 상태(점마다 0/1, 0을 36개 그대로 적는다), `T`는 정답 목록(조건식이라 점마다 0/1이 된다), `n`은 지금 고른 점 수, `o_k`는 고른 것이 정답과 똑같으면 1.

행동 버튼(`btn`):
```
label: "확인"
capture("ok"): dots.number("o_{k}")
```
아래 메모:
```
content: when btn.pressCount > 0 and btn.lastValue("ok") = 1 "마지막 확인: ✅ 맞아요! · 지금 고른 점 ${dots.number("n")}개 — 바꿨다면 [확인]을 다시 누르세요."
  when btn.pressCount > 0 "마지막 확인: ❌ 다시 살펴보세요. · 지금 고른 점 ${dots.number("n")}개"
  otherwise "지금 고른 점 ${dots.number("n")}개"
```
- `capture`는 누른 그 순간의 값을 저장하고 `lastValue`가 그것을 읽는다. 그래서 판정은 **마지막 [확인] 때의 선택**에 대한 결과이고, 그 뒤에 점을 바꿔도 다음 [확인]까지 그대로다. 메모에서 '마지막 확인' 결과와 '지금 고른 점 수'를 나눠 적어 헷갈리지 않게 한다. 고른 점 수(`n`)는 실시간으로 보여 주어 현재 몇 개를 골랐는지 확인하게 한다.
- 수식 답변의 `checked`처럼 제출할 때마다 판정하는 방식(위 '그래프 판정 패턴')과 달리, 이 방식은 버튼을 누를 때만 판정한다.
- 교사 대시보드 ✓/✗가 필요하면 `correct: btn.lastValue("ok") = 1`을 그래프 CL에 두는 방법을 생각할 수 있다(이 조합은 아직 시험하지 않음 — 넣으면 대시보드에서 확인).

## 대기 타이머 (timerN, 모든 화면 공통)
그래프 수식(블록 통째로):
```
P=0
P_{last}=0
T_{left}=0
T_{c}=\operatorname{ceil}\left(T_{left}\right)
\operatorname{polygon}\left(\left(0,0.6\right),\left(T_{left},0.6\right),\left(T_{left},1.4\right),\left(0,1.4\right)\right)
```
티커([+] → 티커) Run 칸:
```
P_{last}\to P,\ T_{left}\to\left\{P>P_{last}:20,\ T_{left}>0:\max\left(T_{left}-\frac{dt}{1000},0\right),0\right\}
```
→ "학생에게 이 티커 숨기기" 체크, 티커 아이콘을 눌러 재생 상태로. 새 예시를 누르면 P가 1 늘어 P>P_last → 20초 설정, 이후 매 틱 감소.

## 지문(noteN) 작성 요령
```
u = gN.number("u")
v = gN.number("v")

content: "타원 `\\frac{x^{2}}{${u}}+\\frac{y^{2}}{${v}}=1`의 장축의 길이를 구하시오.

아래 표에 답을 입력하고 [정답 확인]을 누르세요."
```
- 그래프에서 계산한 값만 읽어 표시한다(CL에서 계산하지 않기).
- 루트·분수 답이면 입력 방법을 적는다: "루트는 `sqrt`를 입력하거나 √ 버튼을 쓰세요. (예: `5\\sqrt{2}`)", "분수는 `/`를 입력하세요."
- 금지: `\circ`, `**굵게**`, `${}` 안의 `\{`. (gotchas.md 2절)

## 점수 화면
`cl_screens.py`의 `kind: "score"`: 숨김 그래프 `gt`가 각 `g{N}.number("I")`를 `x_{1..}`로 받아 `E=기본+배점(합)`을 계산하고,
note가 문항별 ✅/❌와 총점을 보여 준다. 학생이 앞 화면 답을 바꿔도 실시간으로 반영된다.

## spec 작성 예시 (한 화면)
```json
{"n": 5, "kind": "numeric", "cells": 1, "title": "정사영 – 선분의 정사영의 길이 구하기",
 "headers": ["정사영의 길이"], "cover_prev": 4,
 "random": ["number(\"l\"): rgen.int(1, 10)", "number(\"k\"): rgen.int(1, 3)"],
 "note": "L = g5.number(\"L\")\nw = g5.number(\"w\")\n\ncontent: \"선분 `AB`의 길이가 `${L}`이고 직선 `AB`와 평면 `\\\\alpha`가 이루는 각의 크기가 ${w}°일 때,\n선분 `AB`의 평면 `\\\\alpha` 위로의 정사영의 길이를 구하시오.\n\n루트는 `sqrt`를 입력하거나 √ 버튼을 쓰세요. (예: `5\\\\sqrt{2}`)\"",
 "graph": "l=5\nk=2\nL=2l\nw=\\left[30,45,60\\right]\\left[k\\right]\nK=L\\cos\\left(\\frac{w\\pi}{180}\\right)\ns_{1}=-1000\nI=\\left\\{\\left|s_{1}-K\\right|<0.001:1,0\\right\\}",
 "warn": "숫자나 식으로 입력하세요. (예: 5sqrt2) 한글은 인식되지 않아요."}
```
JSON 안에서는 역슬래시가 한 번 더 겹친다(`\\\\alpha` → CL에서 `\\alpha`). 손으로 쓰기보다 Python dict로 만들어 `json.dump`하는 편이 안전하다.

## 개념 탐구 화면 패턴 (2026-12-09, 미리보기 확인)
랜덤 없는 개념 수업이면 숨김 그래프 없이 CL만으로 판정·피드백·점수를 낸다. 쓰는 sink는 `content`·`hidden`·`correct` 셋이면 된다. 화면 JSON으로 만들 때(editor-automation.md 1절) 순서를 직접 정할 수 있어 편하다. 같은 판정 조건이 여러 곳(correct·피드백·점수)에 들어가니 **생성 코드에서 조건 문자열을 한 번 만들어 재사용**한다.

### 숫자 답 판정 (고정 답)
```
correct: this.numericValue > 2.999999 and this.numericValue < 3.000001
```
- 오차: 정확한 값만 받으려면 답×1e-6(답이 0이면 1e-6). 어림값(π, 표 값)을 받아 줄 때는 0.001~0.01. 1e-6·1e-9는 자릿수를 길게 쓴 계산기 어림수(`2.645751311`)를 통과시키니 막아야 하면 1e-12(gotchas.md 3절). 정수가 아닌 답에 1e-6을 쓰면 `0.33` 같은 어림 소수가 오답이니 문제에 "분수로 쓰세요"를 적는다.
- 분수·근호로 써도 값으로 비교되어 정답이 된다.
- 자기 값은 `this.`로 읽는다(자기 이름을 쓰면 복사할 때 깨진다). 다른 컴포넌트의 `correct` 결과를 읽는 source는 없다.

### 제출 뒤 3단계 피드백 메모 ✅검증
수식 답변 `ans1` 바로 아래에 빈 메모를 두고:
```
hidden: not(ans1.submitted)
content:
  when ans1.numericValue > 59.999999 and ans1.numericValue < 60.000001 "✅ 정답이에요!
📝 풀이: `{}_{5}C_{3}\\times3!=60`"
  when ans1.submitCount >= 2 "🤔 아직 아니에요. 풀이를 보고 어디서 달라졌는지 찾아보세요.
📝 풀이: `…`"
  otherwise "🤔 다시 생각해 보세요.
💡 힌트: …"
```
- 처음 틀리면 힌트, 두 번째부터 풀이. [답변 수정]을 누르면 사라진다. 줄바꿈은 문자열 안의 진짜 줄바꿈.
- 칸이 둘이면 `hidden: not(a.submitted and b.submitted)`. `submitCount`는 칸 하나만 보니 칸마다 메모를 따로 두는 편이 낫다.
- 주의: 아무 값이나 두 번 내면 풀이가 보이고, 풀이를 보고 낸 답도 `correct`는 참이다(대시보드에서 제출 횟수를 같이 본다). 찍기가 걱정되면 두 번째에도 힌트만 준다.
- 객관식·카드 정렬도 같다: `when ox1.matchesKey "✅ …" otherwise "🤔 …"`.

### 서술 답 제출 뒤 모범 문장 드러내기
```
hidden: not(gen.submitted)
content: "📘 모범 문장과 비교해 보세요.
…`\\frac{a}{\\sin A}=2R`…"
```
먼저 자기 말로 쓰게 한 뒤 비교한다. 자동 채점할 수 없는 서술 답에 가장 쉬운 피드백.

### CL만으로 만든 점수 화면 ✅검증
끝에서 두 번째 화면의 메모 하나가 앞 화면들의 답을 읽는다(다른 화면 컴포넌트도 이름으로 바로 읽힌다).
```
k1 = when ans1.submitted and (ans1.numericValue > 2.999999 and ans1.numericValue < 3.000001) 1 otherwise 0
r1 = when k1 = 1 "✅ 정답" when ans1.submitted "❌ 오답" otherwise "⬜ 미제출"
score = numericValue("${k1}+${k2}+${k3}")
content: "1. 문항 1 : ${r1}
2. 문항 2 : ${r2}
3. 문항 3 : ${r3}

점수: ${score} / 3"
```
- `numericValue("${k1}+…")`로 더한다(CL에 `+`가 없어서). ⬜ 미제출과 ❌ 오답을 나눠 보여 준다. 문항이 4~6개면 숨김 그래프 점수 화면보다 단순하다. 문항 이름은 번호로 단다(화면 제목을 쓰면 겹칠 수 있다).

### 그래프 미션 판정 (그래프 쪽 CL 없음) ✅검증
탐색 그래프를 다음 화면에 그대로 복사(`mg1`)하고, 옆 메모가 그래프 변수를 직접 읽는다.
```
content:
  when mg1.number("n") > 4.999999 and mg1.number("n") < 5.000001 and mg1.number("r") > 2.999999 and mg1.number("r") < 3.000001 "✅ 미션 완료! 이 상태에서 아래 문제를 풀어 보세요."
  otherwise "⏳ 아직이에요. 점을 끌어 조건을 맞춰 보세요."
```
- 슬라이더 간격이 0.05처럼 거칠면 ±0.01로 비교한다. 그래프 안에서 계산한 값(`A_{0}`)도 `number("A_{0}")`로 읽힌다.
- 미션을 끝내지 않아도 아래 답을 낼 수 있다. 막으려면 답 칸에 `readOnly`/`disableEdit` 같은 sink를 미션 조건으로 건다(cl_manual로 먼저 확인).

### 식 판정: 네 점 대입
```
f = simpleFunction(this.latex, "a", "b", "c")
correct: f.evaluateAt(1,2,3) = 36 and f.evaluateAt(2,5,7) = 196 and f.evaluateAt(3,1,4) = 64 and f.evaluateAt(4,6,2) = 144
```
점 몇 개로 하는 검사는 그 점에서만 맞는 틀린 식도 통과시킨다. 점수가 걸리면 feedback-grading.md 3절을 본다. 항 순서가 달라도 정답. 전개하지 않은 `(a+b+c)^2`도 정답이 되니, 꼴까지 보려면 `patterns`. 쓸 문자를 문제에 밝힌다.

