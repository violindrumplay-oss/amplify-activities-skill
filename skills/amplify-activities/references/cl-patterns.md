# 표준 화면 패턴

컴포넌트 CL은 `scripts/cl_screens.py`가 만든다. 이 문서는 **왜 그렇게 생겼는지**와, 문제마다 직접 써야 하는
지문(noteN)·그래프(gN) 작성법을 설명한다. 완성된 실제 예시는 `example-ellipse-unit.md`.

## 컴포넌트와 역할 (화면 번호 N)
| 이름 | 종류 | 핵심 동작 |
|---|---|---|
| noteN | 메모 | 그래프 값을 읽어 지문 표시 (직접 작성) |
| timerN | 그래프(**보임**) | 대기 막대. ticker가 `T_{left}`를 20→0으로 셈. CL: `number("P"): actN.pressCount`, `bounds: makeBounds(-1, 21, 0, 2)` |
| actN | 행동 버튼 | 새 예시. `timerN.number("T_{left}") > 0`이면 잠금(남은 초 `T_{c}` 표시), 정답 후 잠금 |
| tblN | 표 | 학생 입력. `3x`·`0x`·`y=3`도 못 읽는 칸으로 봄(answer-checking.md 1절). 형식 경고(`cellErrorMessage`), 칸별 ✅/❌(`cellSuffix`), 행 추가 금지, 어림값(≈) 숨김, 새 예시 때 비움(표의 `resetOnChange`) |
| chkN | 행동 버튼 | [정답 확인]. 누른 순간 표 값을 `capture("a1"..)`. 형식 오류면 비활성, 정답 후 잠금. 문제 번호도 `capture("n"): actN.pressCount`로 저장해, 새 예시 뒤에는 옛 답을 쓰지 않음(버튼의 `resetOnChange`로는 안 지워짐) |
| gN | 그래프(숨김) | 랜덤 값 생성(CL) + 정답 계산·판정(수식). 학생 답은 `s_{j}`로 들어옴. **판정 플래그 `I`(1/0)** |
| noteN_fb | 메모 | 정답 / ⚠️ 형식 경고 / 오답 피드백 |
| (연습장) | 그림판 | 풀이용, CL 없음 |
| 화면 CL | 화면 | (방탈출을 쓸 때만) `coverText`: 앞 화면 `g(N-1).number("I") = 1`이 아니면 가림. 단원 첫 화면엔 없음 |

데이터 흐름: `tblN 값 → chkN.capture → chkN.lastValue → gN의 s_{j} → gN의 I → (act/chk 잠금, 피드백, [잠금 사용 시] 다음 화면 cover, 점수)`
- "checked"(= 같은 문제에서 지금 표 값이 마지막으로 제출한 값과 같음)일 때만 ✅/❌를 보여 줘서, 학생이 답을 고치면 이전 판정 표시가 사라진다.
- `checked`에는 누른 횟수 되읽기(`gN.number("N_{0}") = chkN.pressCount`)도 들어 있어 누른 직후 반대 표시가 스치지 않는다(feedback-timing.md 1절). 생성기는 gN의 수식 끝에 `n_{0}=0`, `N_{0}=n_{0}`을 저절로 붙인다. 손으로 만들 때는 직접 넣는다

## 그래프 판정 패턴 (gN에 직접 작성)
기본값을 먼저 정의하고(CL이 덮어씀), 판정은 집합 표기 `\left\{조건:1,0\right\}`.

정수 답 1칸:
```
p=3
k=1
q=\operatorname{mod}\left(p-2+k,5\right)+2
L=2\max\left(p,q\right)
s=-1000
I=\left\{\left|s-L\right|<10^{-12}\left(1+\left|L\right|\right):1,0\right\}
```
※ 1칸 화면을 생성기로 만들면 학생 답 변수 이름은 `s_{1}`이다(위 타원 예시는 생성기 이전에 만들어 `s`를 씀).

여러 칸(칸별 판정 + 전체):
```
s_{1}=-1000
s_{2}=-1000
I_{1}=\left\{\left|s_{1}-X\right|<10^{-12}\left(1+\left|X\right|\right):1,0\right\}
I_{2}=\left\{\left|s_{2}-Y\right|<10^{-12}\left(1+\left|Y\right|\right):1,0\right\}
I=I_{1}I_{2}
```

무리수·분수 답(어림값은 오답. 크기에 비례하는 1e-12):
```
w=\left[30,45,60\right]\left[k\right]
K=L\cos\left(\frac{w\pi}{180}\right)
s_{1}=-1000
I=\left\{\left|s_{1}-K\right|<10^{-12}\left(1+\left|K\right|\right):1,0\right\}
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
- 교사 대시보드 ✓/✗가 필요하면 답을 쓰는 칸이 있어야 한다. 보기 전용 그래프의 `correct`는 대시보드가 무시한다(component-recipes.md 5절). 그래프가 답 칸인 화면은 시험하지 않았다.
- 점을 고르자마자 누르면 앞의 판정이 담길 수 있는지는 안 봤다(feedback-timing.md 7절).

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
(JSON이나 `setState`로 넣을 때는 `dt`를 `\operatorname{dt}`로 쓴다. 그냥 `dt`는 멈춰 있고 오류도 안 난다)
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
- 금지: `\circ`, `**굵게**`, `${}` 안의 `\{`. 곧은 글자는 `\\mathrm{A}`, 대문자 뒤의 프라임은 `F\\ '`. (gotchas.md 2절)

## 점수 화면
`cl_screens.py`의 `kind: "score"`: 숨김 그래프 `gt`가 각 `g{N}.number("I")`를 `x_{1..}`로 받아 `E=기본+배점(합)`을 계산하고,
note가 문항별 ✅/❌와 총점을 보여 준다. 학생이 앞 화면 답을 바꿔도 실시간으로 반영된다.

## spec 작성 예시 (한 화면)
```json
{"n": 5, "kind": "numeric", "cells": 1, "title": "정사영 – 선분의 정사영의 길이 구하기",
 "headers": ["정사영의 길이"], "cover_prev": 4,
 "random": ["number(\"l\"): rgen.int(1, 10)", "number(\"k\"): rgen.int(1, 3)"],
 "note": "L = g5.number(\"L\")\nw = g5.number(\"w\")\n\ncontent: \"선분 `AB`의 길이가 `${L}`이고 직선 `AB`와 평면 `\\\\alpha`가 이루는 각의 크기가 ${w}°일 때,\n선분 `AB`의 평면 `\\\\alpha` 위로의 정사영의 길이를 구하시오.\n\n루트는 `sqrt`를 입력하거나 √ 버튼을 쓰세요. (예: `5\\\\sqrt{2}`)\"",
 "graph": "l=5\nk=2\nL=2l\nw=\\left[30,45,60\\right]\\left[k\\right]\nK=L\\cos\\left(\\frac{w\\pi}{180}\\right)\ns_{1}=-1000\nI=\\left\\{\\left|s_{1}-K\\right|<10^{-12}\\left(1+\\left|K\\right|\\right):1,0\\right\\}",
 "warn": "숫자나 식으로 입력하세요. (예: 5sqrt2) 한글은 인식되지 않아요."}
```
JSON 안에서는 역슬래시가 한 번 더 겹친다(`\\\\alpha` → CL에서 `\\alpha`). 손으로 쓰기보다 Python dict로 만들어 `json.dump`하는 편이 안전하다.

