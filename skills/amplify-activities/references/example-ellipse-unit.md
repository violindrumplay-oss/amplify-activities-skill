# 타원 단원 — 화면 3개  [v3: 잠금 없음, 티커 타이머]

이 예시는 문항이 서로 독립이라 방탈출 잠금(coverText)을 쓰지 않는다. 새 예시 대기는 보이는 타이머 그래프(timerN)의 ticker로 변경(timeSincePress는 다른 화면에 갔다 오면 대기가 풀림).

- **[직접 입력]** = 그래프 수식 (블록 전체를 복사해서 그래프 편집기에 한 번에 붙여넣으면 자동으로 줄이 나뉨)
- **[Claude 입력]** = 컴포넌트 추가 + 이름 + CL

**2026-12-23 고침 (고친 코드는 아직 화면에서 확인하지 않음):** 버튼의 `resetOnChange`가 저장한 답을 지운다고 보고 짠 부분을 바꿨다. chkN이 `capture("n"): actN.pressCount`로 문제 번호를 함께 저장하고, `checked`와 gN의 `fresh`가 지금 번호와 같은 답만 쓴다. 까닭은 desmos-activity-guide.md 7절. 아래 '테스트 완료' 표시는 고치기 전 코드의 것이다.

**2026-12-24 고침 (역시 아직 화면에서 안 봄):** `v1`이 `3x`·`0x`·`y=3`을 막고(answer-checking.md 1절), `checked`가 누른 횟수를 되읽어 반대 표시가 스치지 않게 하고(feedback-timing.md 1절, 그래프 수식의 `n_{0}`·`N_{0}`), 비교를 `=`에서 차의 절댓값으로 바꾸고, `F'`의 프라임 앞을 띄웠다.

## 화면 공통 구성 (위에서 아래 순서)

| 이름 | 종류 | 역할 |
|---|---|---|
| noteN | 메모 | 문제 지문 |
| timerN | 그래프(보임) | 대기 막대. ticker가 20초를 셈 |
| actN | 행동 버튼 | 새로운 예시 (누른 뒤 20초 대기, 정답 후 잠김) |
| tblN | 표 | 학생 답 입력 (표 자체 제출 기능은 쓰지 않음) |
| chkN | 행동 버튼 | 정답 확인 — 누르는 순간 표 값을 capture해서 채점 |
| noteN_fb | 메모 | 정답/오답 피드백 + 입력 형식 경고 |
| gN | 그래프 (숨김) | 랜덤 생성 + 정답 계산 + 판정 플래그 `I` |
| (연습장) | 그림판 | 풀이용 |

### v1에서 바뀐 점 (화면 1 테스트 결과 반영, 2026-10-15)
1. **표 제출(submitted) → 정답 확인 행동 버튼(capture)**: 표 제출 시 생기는 Reset 링크를 누르면 정답이 풀리고
   점수·다음 화면 잠금이 되돌아가는 문제가 있었음. 버튼 방식은 Reset이 없고, 정답 후 버튼이 잠겨 상태가 유지됨.
2. **대기 타이머**: `actN.timeSincePress(20)`를 잠시 썼으나, 다른 화면에 갔다 돌아오면 초기화되어 대기를 건너뛸 수 있었음
   → 2026-10-22 다시 **보이는 타이머 그래프(timerN) + ticker** 방식으로 되돌림. (숨긴 그래프에서는 ticker가 돌지 않음)
   화면을 나갔다 오면 20초가 다시 시작된다.
3. 표의 `readOnly`는 "입력 잠금"이 아니라 "대시보드 채점 제외"라서 제거. 표 잠금(`cellEditable`)은 판정과
   순환 참조가 생겨서 쓰지 않음 (정답 후 chk 버튼이 잠기므로 표를 고쳐도 점수에 영향 없음).
4. `disableRowChanges: true`로 표의 행 추가(+) 버튼 제거. `cellDisableEvaluation`으로 셀의 `≈어림값` 표시 숨김(채점 값은 그대로 계산됨).
5. 형식 오류(빈칸, 문자)일 때는 정답 확인 버튼이 비활성화되어 제출 자체가 안 됨.

---

## 화면 1: 타원의 장축의 길이  ✅ 입력·테스트 완료(2026-12-23에 고치기 전 코드)

### [직접 입력] g1 그래프 수식
```
p=3
k=1
q=\operatorname{mod}\left(p-2+k,5\right)+2
u=p^{2}
v=q^{2}
L=2\max\left(p,q\right)
s=-1000
I=\left\{\left|s-L\right|<10^{-12}\left(1+\left|L\right|\right):1,0\right\}
n_{0}=0
N_{0}=n_{0}
```

### [timer1] 보이는 대기 막대 그래프 (왼쪽 칸, 숨기지 말 것)
수식:
```
P=0
P_{last}=0
T_{left}=0
T_{c}=\operatorname{ceil}\left(T_{left}\right)
\operatorname{polygon}\left(\left(0,0.6\right),\left(T_{left},0.6\right),\left(T_{left},1.4\right),\left(0,1.4\right)\right)
```
티커(Run, '학생에게 이 티커 숨기기' 체크, 재생. JSON으로 넣을 때는 `dt`를 `\operatorname{dt}`로):
```
P_{last}\to P,\ T_{left}\to\left\{P>P_{last}:20,\ T_{left}>0:\max\left(T_{left}-\frac{dt}{1000},0\right),0\right\}
```
CL:
```
number("P"): act1.pressCount
bounds: makeBounds(-1, 21, 0, 2)
readOnly: true
```

### [Claude 입력] CL

**note1 (메모)**
```
u = g1.number("u")
v = g1.number("v")

content: "타원 `\\frac{x^{2}}{${u}}+\\frac{y^{2}}{${v}}=1`의 장축의 길이를 구하시오.

아래 표에 답을 입력하고 [정답 확인]을 누르세요."
```

**act1 (행동 버튼)**
```
timeLeft = timer1.number("T_{left}")
sec = timer1.number("T_{c}")
solved = g1.number("I") = 1

disabled: solved or timeLeft > 0
label:
  when solved "정답! 다음 화면으로 이동하세요 ✅"
  when timeLeft > 0 "새로운 예시 대기 중... (${sec}초) ⏳"
  otherwise "새로운 예시"
```

**tbl1 (표)** — 머리글 1칸: `장축의 길이`, 입력 행 1개
```
solved = g1.number("I") = 1
v1 = when not(isUndefined(parseEquation(this.cellContent(1,1)))) or isUndefined(this.cellNumericValue(1,1)) or isUndefined(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(this.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(this.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise this.cellNumericValue(1,1)
checked = g1.number("N_{0}") = chk1.pressCount and isDefined(chk1.lastValue("ans")) and chk1.lastValue("n") = act1.pressCount and v1 = chk1.lastValue("ans")

resetOnChange: "${act1.pressCount}"
disableRowChanges: true
cellDisableEvaluation(1,1): true

cellErrorMessage(1,1):
  when isBlank(this.cellContent(1,1)) or (v1 < 1000000000 and v1 > -1000000000) ""
  otherwise "숫자로 입력하세요."

cellSuffix(1,1):
  when solved and checked "✅"
  when checked "❌"
  otherwise ""

correct: solved
```

**chk1 (행동 버튼, tbl1 바로 아래)**
```
solved = g1.number("I") = 1
v1 = when not(isUndefined(parseEquation(tbl1.cellContent(1,1)))) or isUndefined(tbl1.cellNumericValue(1,1)) or isUndefined(simpleFunction(tbl1.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tbl1.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tbl1.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tbl1.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tbl1.cellNumericValue(1,1)
bad = not(v1 < 1000000000 and v1 > -1000000000)

capture("ans"): v1
capture("n"): act1.pressCount

disabled: solved or bad
label:
  when solved "정답 ✅"
  otherwise "정답 확인"
```

**note1_fb (메모)**
```
solved = g1.number("I") = 1
v1 = when not(isUndefined(parseEquation(tbl1.cellContent(1,1)))) or isUndefined(tbl1.cellNumericValue(1,1)) or isUndefined(simpleFunction(tbl1.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tbl1.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tbl1.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tbl1.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tbl1.cellNumericValue(1,1)
bad = not(isBlank(tbl1.cellContent(1,1))) and not(v1 < 1000000000 and v1 > -1000000000)
checked = g1.number("N_{0}") = chk1.pressCount and isDefined(chk1.lastValue("ans")) and chk1.lastValue("n") = act1.pressCount and v1 = chk1.lastValue("ans")

content:
  when solved "정답입니다! ✅ 다음 화면으로 이동하세요."
  when bad "⚠️ 숫자로 입력하세요. 한글이나 문자는 인식되지 않아요."
  when checked "오답입니다 ❌ 다시 시도해 보세요"
  otherwise ""
```

**g1 (그래프)**
```
rgen = randomGenerator(act1.pressCount)
fresh = chk1.lastValue("n") = act1.pressCount
number("n_{0}"): chk1.pressCount
number("p"): rgen.int(2, 6)
number("k"): rgen.int(1, 4)

ans = chk1.lastValue("ans")
number("s"):
  when isDefined(ans) and fresh ans
  otherwise -1000

hidden: true
readOnly: true
```

---

## 화면 2: 두 초점과 거리의 합으로 타원의 방정식 구하기

### 화면 CL
없음 (2026-10-22 방탈출 잠금 제거)

### [직접 입력] g2 그래프 수식
```
c=1
m=1
d=0
a=c+m
w=a^{2}-c^{2}
X=\left\{d=0:a^{2},w\right\}
Y=\left\{d=0:w,a^{2}\right\}
S=2a
s_{1}=-1000
s_{2}=-1000
I_{1}=\left\{\left|s_{1}-X\right|<10^{-12}\left(1+\left|X\right|\right):1,0\right\}
I_{2}=\left\{\left|s_{2}-Y\right|<10^{-12}\left(1+\left|Y\right|\right):1,0\right\}
I=I_{1}I_{2}
n_{0}=0
N_{0}=n_{0}
```
> c(초점 거리) 1~4, a = c + (1~3), d=0이면 초점이 x축 위, d=1이면 y축 위. 분모는 항상 양의 정수.

### [timer2] 보이는 대기 막대 그래프 (왼쪽 칸, 숨기지 말 것)
수식:
```
P=0
P_{last}=0
T_{left}=0
T_{c}=\operatorname{ceil}\left(T_{left}\right)
\operatorname{polygon}\left(\left(0,0.6\right),\left(T_{left},0.6\right),\left(T_{left},1.4\right),\left(0,1.4\right)\right)
```
티커(Run, '학생에게 이 티커 숨기기' 체크, 재생):
```
P_{last}\to P,\ T_{left}\to\left\{P>P_{last}:20,\ T_{left}>0:\max\left(T_{left}-\frac{dt}{1000},0\right),0\right\}
```
CL:
```
number("P"): act2.pressCount
bounds: makeBounds(-1, 21, 0, 2)
readOnly: true
```

### [Claude 입력] CL

**note2 (메모)**
```
c = g2.number("c")
d = g2.number("d")
S = g2.number("S")

foci =
  when d = 0 "`F(${c},\\ 0)`, `F\\ '(-${c},\\ 0)`"
  otherwise "`F(0,\\ ${c})`, `F\\ '(0,\\ -${c})`"

content: "두 초점 ${foci}에 이르는 거리의 합이 `${S}`인 타원의 방정식을
`\\frac{x^{2}}{a}+\\frac{y^{2}}{b}=1` 꼴로 나타낼 때, 아래 표에 `a`, `b`의 값을 입력하세요."
```

**act2 (행동 버튼)**
```
timeLeft = timer2.number("T_{left}")
sec = timer2.number("T_{c}")
solved = g2.number("I") = 1

disabled: solved or timeLeft > 0
label:
  when solved "정답! 다음 화면으로 이동하세요 ✅"
  when timeLeft > 0 "새로운 예시 대기 중... (${sec}초) ⏳"
  otherwise "새로운 예시"
```

**tbl2 (표)** — 머리글 2칸: `a`, `b`, 입력 행 1개
```
solved = g2.number("I") = 1
v1 = when not(isUndefined(parseEquation(this.cellContent(1,1)))) or isUndefined(this.cellNumericValue(1,1)) or isUndefined(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(this.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(this.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise this.cellNumericValue(1,1)
v2 = when not(isUndefined(parseEquation(this.cellContent(1,2)))) or isUndefined(this.cellNumericValue(1,2)) or isUndefined(simpleFunction(this.cellContent(1,2), "x").evaluateAt(1)) or not(simpleFunction(this.cellContent(1,2), "x").evaluateAt(1) = simpleFunction(this.cellContent(1,2), "x").evaluateAt(2)) or isUndefined(simpleFunction(this.cellContent(1,2), "u").evaluateAt(1)) 9999999999 otherwise this.cellNumericValue(1,2)
checked = g2.number("N_{0}") = chk2.pressCount and isDefined(chk2.lastValue("a")) and chk2.lastValue("n") = act2.pressCount and v1 = chk2.lastValue("a") and v2 = chk2.lastValue("b")

resetOnChange: "${act2.pressCount}"
disableRowChanges: true
cellDisableEvaluation(1,1): true
cellDisableEvaluation(1,2): true

cellErrorMessage(1,1):
  when isBlank(this.cellContent(1,1)) or (v1 < 1000000000 and v1 > -1000000000) ""
  otherwise "숫자로 입력하세요."
cellErrorMessage(1,2):
  when isBlank(this.cellContent(1,2)) or (v2 < 1000000000 and v2 > -1000000000) ""
  otherwise "숫자로 입력하세요."

cellSuffix(1,1):
  when checked and g2.number("I_{1}") = 1 "✅"
  when checked "❌"
  otherwise ""
cellSuffix(1,2):
  when checked and g2.number("I_{2}") = 1 "✅"
  when checked "❌"
  otherwise ""

correct: solved
```

**chk2 (행동 버튼, tbl2 바로 아래)**
```
solved = g2.number("I") = 1
v1 = when not(isUndefined(parseEquation(tbl2.cellContent(1,1)))) or isUndefined(tbl2.cellNumericValue(1,1)) or isUndefined(simpleFunction(tbl2.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tbl2.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tbl2.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tbl2.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tbl2.cellNumericValue(1,1)
v2 = when not(isUndefined(parseEquation(tbl2.cellContent(1,2)))) or isUndefined(tbl2.cellNumericValue(1,2)) or isUndefined(simpleFunction(tbl2.cellContent(1,2), "x").evaluateAt(1)) or not(simpleFunction(tbl2.cellContent(1,2), "x").evaluateAt(1) = simpleFunction(tbl2.cellContent(1,2), "x").evaluateAt(2)) or isUndefined(simpleFunction(tbl2.cellContent(1,2), "u").evaluateAt(1)) 9999999999 otherwise tbl2.cellNumericValue(1,2)
bad = not(v1 < 1000000000 and v1 > -1000000000) or not(v2 < 1000000000 and v2 > -1000000000)

capture("a"): v1
capture("b"): v2
capture("n"): act2.pressCount

disabled: solved or bad
label:
  when solved "정답 ✅"
  otherwise "정답 확인"
```

**note2_fb (메모)**
```
solved = g2.number("I") = 1
v1 = when not(isUndefined(parseEquation(tbl2.cellContent(1,1)))) or isUndefined(tbl2.cellNumericValue(1,1)) or isUndefined(simpleFunction(tbl2.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tbl2.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tbl2.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tbl2.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tbl2.cellNumericValue(1,1)
v2 = when not(isUndefined(parseEquation(tbl2.cellContent(1,2)))) or isUndefined(tbl2.cellNumericValue(1,2)) or isUndefined(simpleFunction(tbl2.cellContent(1,2), "x").evaluateAt(1)) or not(simpleFunction(tbl2.cellContent(1,2), "x").evaluateAt(1) = simpleFunction(tbl2.cellContent(1,2), "x").evaluateAt(2)) or isUndefined(simpleFunction(tbl2.cellContent(1,2), "u").evaluateAt(1)) 9999999999 otherwise tbl2.cellNumericValue(1,2)
bad1 = not(isBlank(tbl2.cellContent(1,1))) and not(v1 < 1000000000 and v1 > -1000000000)
bad2 = not(isBlank(tbl2.cellContent(1,2))) and not(v2 < 1000000000 and v2 > -1000000000)
checked = g2.number("N_{0}") = chk2.pressCount and isDefined(chk2.lastValue("a")) and chk2.lastValue("n") = act2.pressCount and v1 = chk2.lastValue("a") and v2 = chk2.lastValue("b")

content:
  when solved "정답입니다! ✅ 다음 화면으로 이동하세요."
  when bad1 or bad2 "⚠️ 숫자로 입력하세요. 한글이나 문자는 인식되지 않아요."
  when checked "오답입니다 ❌ 다시 시도해 보세요"
  otherwise ""
```

**g2 (그래프)**
```
rgen = randomGenerator(act2.pressCount)
fresh = chk2.lastValue("n") = act2.pressCount
number("n_{0}"): chk2.pressCount
number("c"): rgen.int(1, 4)
number("m"): rgen.int(1, 3)
number("d"): rgen.int(0, 1)

a = chk2.lastValue("a")
b = chk2.lastValue("b")
number("s_{1}"):
  when isDefined(a) and fresh a
  otherwise -1000
number("s_{2}"):
  when isDefined(b) and fresh b
  otherwise -1000

hidden: true
readOnly: true
```

---

## 화면 3: 타원 위의 점에서의 접선의 y절편 (문제은행 32개 × 부호 4가지)

### 화면 CL
없음 (2026-10-22 방탈출 잠금 제거)

### [직접 입력] g3 그래프 수식
```
X_{list}=\left[1,1,1,1,1,1,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,3,4,4,4,4,4,4\right]
Y_{list}=\left[2,2,3,3,4,4,1,1,2,2,2,3,3,3,3,3,4,1,1,2,2,2,2,2,4,4,1,1,1,2,3,3\right]
A_{list}=\left[2,3,2,4,3,5,6,8,5,6,12,6,7,8,10,16,12,12,18,11,12,15,18,27,21,27,18,20,24,24,24,28\right]
B_{list}=\left[8,6,18,12,24,20,3,2,20,12,6,27,21,18,15,12,24,4,2,22,16,10,8,6,28,24,9,5,3,12,27,21\right]
i=1
e_{0}=1
f_{0}=1
h=2e_{0}-1
f=2f_{0}-1
x_{0}=hX_{list}\left[i\right]
y_{0}=fY_{list}\left[i\right]
A=A_{list}\left[i\right]
B=B_{list}\left[i\right]
K=\frac{B}{y_{0}}
s=-1000
I=\left\{\left|s-K\right|<10^{-12}\left(1+\left|K\right|\right):1,0\right\}
n_{0}=0
N_{0}=n_{0}
```
> 32개 조합 모두 점이 타원 위에 있고 y절편이 정수인지 검산 완료. e_{0}, f_{0}는 0 또는 1, h, f는 점의 부호(±1). ⚠️ `e`는 데스모스에서 자연상수라 변수 이름으로 쓰면 안 됨 (2026-10-15 버그: x좌표가 2e=5.436…으로 표시됨).
> CL에서 음수 리터럴(`-1`)을 조건 뒤에 쓰지 않으려고 그래프에서 변환.

### [timer3] 보이는 대기 막대 그래프 (왼쪽 칸, 숨기지 말 것)
수식:
```
P=0
P_{last}=0
T_{left}=0
T_{c}=\operatorname{ceil}\left(T_{left}\right)
\operatorname{polygon}\left(\left(0,0.6\right),\left(T_{left},0.6\right),\left(T_{left},1.4\right),\left(0,1.4\right)\right)
```
티커(Run, '학생에게 이 티커 숨기기' 체크, 재생):
```
P_{last}\to P,\ T_{left}\to\left\{P>P_{last}:20,\ T_{left}>0:\max\left(T_{left}-\frac{dt}{1000},0\right),0\right\}
```
CL:
```
number("P"): act3.pressCount
bounds: makeBounds(-1, 21, 0, 2)
readOnly: true
```

### [Claude 입력] CL

**note3 (메모)**
```
A = g3.number("A")
B = g3.number("B")
x0 = g3.number("x_{0}")
y0 = g3.number("y_{0}")

content: "타원 `\\frac{x^{2}}{${A}}+\\frac{y^{2}}{${B}}=1` 위의 점 `(${x0},\\ ${y0})`에서의 접선의 `y`절편을 구하시오."
```

**act3 (행동 버튼)**
```
timeLeft = timer3.number("T_{left}")
sec = timer3.number("T_{c}")
solved = g3.number("I") = 1

disabled: solved or timeLeft > 0
label:
  when solved "정답! 다음 단원으로 이동하세요 ✅"
  when timeLeft > 0 "새로운 예시 대기 중... (${sec}초) ⏳"
  otherwise "새로운 예시"
```

**tbl3 (표)** — 머리글 1칸: `y절편`, 입력 행 1개
```
solved = g3.number("I") = 1
v1 = when not(isUndefined(parseEquation(this.cellContent(1,1)))) or isUndefined(this.cellNumericValue(1,1)) or isUndefined(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(this.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(this.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise this.cellNumericValue(1,1)
checked = g3.number("N_{0}") = chk3.pressCount and isDefined(chk3.lastValue("ans")) and chk3.lastValue("n") = act3.pressCount and v1 = chk3.lastValue("ans")

resetOnChange: "${act3.pressCount}"
disableRowChanges: true
cellDisableEvaluation(1,1): true

cellErrorMessage(1,1):
  when isBlank(this.cellContent(1,1)) or (v1 < 1000000000 and v1 > -1000000000) ""
  otherwise "숫자로 입력하세요."

cellSuffix(1,1):
  when solved and checked "✅"
  when checked "❌"
  otherwise ""

correct: solved
```

**chk3 (행동 버튼, tbl3 바로 아래)**
```
solved = g3.number("I") = 1
v1 = when not(isUndefined(parseEquation(tbl3.cellContent(1,1)))) or isUndefined(tbl3.cellNumericValue(1,1)) or isUndefined(simpleFunction(tbl3.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tbl3.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tbl3.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tbl3.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tbl3.cellNumericValue(1,1)
bad = not(v1 < 1000000000 and v1 > -1000000000)

capture("ans"): v1
capture("n"): act3.pressCount

disabled: solved or bad
label:
  when solved "정답 ✅"
  otherwise "정답 확인"
```

**note3_fb (메모)**
```
solved = g3.number("I") = 1
v1 = when not(isUndefined(parseEquation(tbl3.cellContent(1,1)))) or isUndefined(tbl3.cellNumericValue(1,1)) or isUndefined(simpleFunction(tbl3.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tbl3.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tbl3.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tbl3.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tbl3.cellNumericValue(1,1)
bad = not(isBlank(tbl3.cellContent(1,1))) and not(v1 < 1000000000 and v1 > -1000000000)
checked = g3.number("N_{0}") = chk3.pressCount and isDefined(chk3.lastValue("ans")) and chk3.lastValue("n") = act3.pressCount and v1 = chk3.lastValue("ans")

content:
  when solved "정답입니다! ✅ 다음 단원으로 이동하세요."
  when bad "⚠️ 숫자로 입력하세요. 한글이나 문자는 인식되지 않아요."
  when checked "오답입니다 ❌ 다시 시도해 보세요"
  otherwise ""
```

**g3 (그래프)**
```
rgen = randomGenerator(act3.pressCount)
fresh = chk3.lastValue("n") = act3.pressCount
number("n_{0}"): chk3.pressCount
number("i"): rgen.int(1, 32)
number("e_{0}"): rgen.int(0, 1)
number("f_{0}"): rgen.int(0, 1)

ans = chk3.lastValue("ans")
number("s"):
  when isDefined(ans) and fresh ans
  otherwise -1000

hidden: true
readOnly: true
```

---

## 점수 화면에서 쓸 판정값
- 화면 1: `g1.number("I")`
- 화면 2: `g2.number("I")`
- 화면 3: `g3.number("I")`
