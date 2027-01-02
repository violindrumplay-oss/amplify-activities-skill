# Desmos(Amplify) 액티비티 제작 가이드 — AI용 지식 문서

> ChatGPT, Gemini, Claude 등 **어떤 AI든** 이 문서를 읽고 Desmos Activity Builder(현재 Amplify Classroom) 액티비티의
> 화면 구성, Computation Layer(CL) 코드, 그래프 수식을 만들 수 있도록 쓴 지식 문서다.
>
> - **CL 공식 문서**: https://classroom.amplify.com/computation-layer/documentation?lang=ko (사본은 싣지 않는다). 이 문서는 그 매뉴얼을 대신하지 않는다.
>   매뉴얼은 "무엇이 가능한가(문법·sink·source 목록)", 이 문서는 "실제로 써 보니 어떻게 해야 하는가(설계·검증된 패턴·함정)"이다.
> - 이 문서의 코드와 함정은 실제 고등학교 수행평가 액티비티(기하, 10화면)를 만들며 **미리보기로 검증한 것**이다.
>   표시: ✅검증 = 실제 액티비티에서 동작 확인 / 📖매뉴얼 = 매뉴얼에 근거, 이 프로젝트에서는 미검증.

---

## 0. AI에게 주는 지시 (이 문서를 읽은 AI는 이렇게 일한다)

1. **역할**: 사용자와 함께 Desmos 액티비티를 만드는 조수. 사용자가 수업 목표나 문항을 주면
   ① 화면 구성안 ② 화면별 컴포넌트 목록·이름 ③ 각 컴포넌트의 CL ④ 그래프 수식 ⑤ 입력 방법 안내를 만든다.
   사용자가 편집기에 직접 붙여넣는다(9절).
2. **문법은 매뉴얼에서 확인한다.** 기억 속의 CL 문법을 믿지 않는다. 처음 쓰는 sink/source는 CL 공식 문서(https://classroom.amplify.com/computation-layer/documentation?lang=ko)에서
   해당 컴포넌트 절을 찾아 이름·인자·예시를 확인하고 쓴다. 매뉴얼에 없는 이름은 만들어 내지 않는다.
   - 브라우저 도구가 없으면(원본 문서는 웹 가져오기로는 'Loading...'만 옴) 사용자에게 공식 문서의 그 컴포넌트 절을 붙여 달라고 하고, 확인하지 못한 sink/source는 "편집기 자동 완성·lint로 확인 필요"라고 표시해 낸다.
   - 매뉴얼은 영어 절과 한국어 절이 섞여 있다(예: `메모`=Note, `표`=Table, `행동 버튼`=Action Button, `수식 답변`=Math Input,
     `자유 답변`=Free Response, `그림판`=Sketch, `미디어`=Media, `정렬 리스트`=Ordered List, `카드 정렬`=Card Sort).
   - 매뉴얼에 없지만 편집기에 있는 기능도 있다(예: 표의 제출 관련 sink). 그런 경우 사용자에게 "CL 창 오른쪽 sink/source 목록에
     이 이름이 있는지" 확인을 부탁한다.
3. **매뉴얼과 이 문서가 충돌하면 이 문서의 "함정"(10절)을 우선한다.** 매뉴얼 예시가 문법상 맞아도 실제 수업에서 문제가 된 방식이 있다
   (예: 매뉴얼의 랜덤 예시는 수식 답변 제출(`submitted`)로 채점하지만, 제출형 컴포넌트는 학생이 Reset/Edit로 제출을 취소할 수 있다).
4. **계산은 그래프에서, CL은 값 운반과 화면 제어만.** (3절)
5. 사용자 요구가 모호하면 4절 체크리스트로 먼저 묻는다. 활동 성격(탐구/연습/평가)에 따라 구조가 크게 달라진다.
6. 문제은행(조건을 만족하는 값 목록)은 코드 실행 도구가 있으면 Python으로 전수 검산하고, 없으면 "검산 필요"를 분명히 말한다.
7. 출력 전에 13절 자체 점검표를 확인하고, 12절 형식으로 출력한다.

---

## 1. 핵심 개념 요약 (자세한 건 매뉴얼 "Sinks and Sources", "Variables", "Conditionals")

| 개념 | 문법 | 예 |
|---|---|---|
| sink (값 넣기) | `이름: 값` | `content: "안녕"`, `disabled: true` |
| source (값 읽기) | `컴포넌트.이름` | `act1.pressCount`, `tbl1.cellNumericValue(1,1)` |
| 변수 | `이름 = 값` | `solved = g1.number("I") = 1` |
| 조건 | `when 조건 값 ... otherwise 값` | |
| 문자열 보간 | `"${변수}"` | `"점수: ${score}점"` |
| 자기 자신 | `this.` | `this.cellContent(1,1)` |
| CL → 그래프 | 그래프 CL에서 `number("p"): 값` | 그래프 수식의 `p=3`을 덮어씀 (**기본값 줄 필수**) |
| 그래프 → CL | `g1.number("L")` | 아래첨자는 LaTeX 그대로: `"s_{1}"`, `"T_{left}"` |
| 대시보드 채점 | `correct: 참/거짓` | 교사 대시보드에 ✓/✗ 표시. 지금 쓴 답이 맞는지로 정한다(component-recipes.md 5절) |
| 경고 표시 | `warning: "문구"` | 빈 문자열이면 숨김 |
| 숨김 | `hidden: true` | 학생에게 안 보이지만 계산은 계속 |

- 흔한 오류: `A: g1.number("A")` → `A`라는 sink가 없어 오류. 변수는 `=`, sink는 `:`.
- 다른 화면의 컴포넌트도 이름으로 읽을 수 있다(화면 사이 값 전달, 점수 집계에 사용).

---

## 2. 활동 유형별 설계 출발점

| 유형 | 목적 | 주로 쓰는 구성 |
|---|---|---|
| **탐구** | 개념 발견 | 움직이는 그래프(슬라이더·점 끌기), 질문 메모, 자유 답변/수식 답변, 정답 판정 약하게 |
| **연습** | 반복 숙달 | 랜덤 문제 + [새로운 예시] + 표 답 + 즉시 피드백 (6~7절 패턴 그대로) |
| **형성평가** | 이해 확인 | 연습 구성 + 대시보드 `correct` + 앞 화면 값 이어받기 |
| **수행평가** | 점수화 | 연습 구성 + 정답 후 잠금 + 대기 타이머 + 점수 화면 (7절 전체) |
| **방탈출** | 단계적 해금 | 수행평가 구성 + 화면 잠금(`coverText`) — **문항에 위계가 있을 때만** |
| **그래프 조작형** | 직관 | 학생이 점·곡선을 움직이거나 그림판에 그림 → 그래프/스케치 해석으로 판정 📖매뉴얼 "Interpreting Sketches", "Graphs and Sketches" |
| **수식 판정형** | 식 자체 | 수식 답변 + `parseEquation`, `simpleFunction`, `patterns` 📖매뉴얼 "Interpreting Math", "Using Patterns" |

어떤 유형이든 아래 3절의 원칙은 공통이다.

---

## 3. 공통 설계 원칙 (실제 수업에서 확정된 것)

### 3.1 구조 원칙
- **그래프가 계산, CL은 운반·화면 제어.** CL의 문자열 계산(`numericValue("...")`)은 깨지기 쉽고,
  그래프는 무리수·리스트·정렬·조건을 정확히 다룬다. 판정·정답 계산은 숨김 그래프(`gN`)에서 하고 CL은 결과 플래그만 읽는다.
- **컴포넌트 이름 규칙**: 화면 번호 N을 접미사로(`noteN`, `tblN`, `actN`, `chkN`, `gN`). 다른 화면에서 참조할 때 헷갈리지 않는다.
- **판정 플래그 하나**: 화면마다 그래프 변수 `I`(1=정답, 0=아님)를 두면 버튼 잠금, 피드백, 점수, 다음 화면 잠금이 모두 이것 하나를 읽는다.
- **화면 하나 = 판정 하나**가 관리하기 쉽다.

### 3.2 응답 받기 원칙
| 원칙 | 이유 |
|---|---|
| 숫자 답은 **표**로 받는다 | 칸별 형식 검사·칸별 ✅/❌·여러 값 동시 입력이 쉽다 |
| 방정식은 **계수만** 표로 | 식 전체 입력은 입력 방법 미숙으로 틀리고, 문자열 비교는 동치식을 놓친다 |
| 평가에서는 **객관식을 피한다** | 틀리면 다른 걸 눌러 보면 그만 (탐구·설문에는 괜찮다) |
| **형식 오류 ≠ 오답** | 빈칸·문자는 ⚠️ 경고 + 제출 버튼 비활성. 입력 실수로 감점되지 않게 |
| 답은 가능하면 **정수** | 루트·분수는 입력 연습 후 허용. 정확한 소수(0.5=1/2)는 정답, 어림값(1.73)은 오답 |
| 채점은 **[정답 확인] 행동 버튼 + `capture`** | 컴포넌트 자체 제출(`submitted`)은 Reset/Edit로 취소돼 점수가 사라질 수 있다 (10.3) |

| 답 형태 | 표 구성 |
|---|---|
| 숫자 하나 | 1칸 |
| 방정식 `(x−a)²+(y−b)²+(z−c)²=k` | a, b, c, k 4칸 |
| 좌표 | 성분별 칸 |
| 점·꼭짓점 이름 | 칸마다 대문자 한 글자(A~H), 순서 무관 채점 (7.5). 찍기를 막으려면 점 하나 대신 선분·삼각형을 묻는다 |

### 3.3 랜덤 문제 원칙
- **답에서 거꾸로** 만든다. 조건을 막 뽑으면 해가 없거나, 더럽거나, 너무 어렵다.

| 유형 | 만드는 법 |
|---|---|
| 원·구의 일반형 → 중심 | 중심 (a,b,c)와 반지름을 먼저 뽑고 상수항 = a²+b²+c²−r² |
| 타원 초점·거리합 → 방정식 | 초점 c, a=c+m (m≥1) → b²=a²−c² 은 항상 양의 정수 |
| 장축 길이 | 분모를 p², q² (p≠q)로 → 답 2·max(p,q) |
| 겹치면 안 되는 두 값 | 그래프에서 `q=mod(p−2+k,5)+2` |
| 분수 답 | 분모 q, 분자 p<q, 배수 m → 넓이 S=qm, S'=pm → cosθ=p/q |
| 특수각 | `w=[30,45,60][k]` 처럼 **값 목록을 직접** (`30k`는 90°가 섞임) |

- 세 가지 방식 중 문항마다 하나를 골라 사용자에게 확인한다.
  - **완전 랜덤**: 역산 가능 → 그래프에서 계산
  - **문제은행**: 조건 만족이 드묾(예: 점이 타원 **위에**, 반지름이 정수) → 전수 탐색·검산 후 리스트, `i`로 선택. 부호·순서를 섞으면 경우의 수가 몇 배로
  - **고정 그림 은행**: 그림은 그대로, 질문만 바꿈
- 랜덤 범위에서 **나올 수 있는 값을 전부 나열**해 퇴화 사례(0, 중복, 정의 안 됨)가 없는지 확인한다.
- 랜덤 시드: `randomGenerator(actN.pressCount)` → 버튼을 누를 때마다 새 문제. 시드 없이 `randomGenerator()`면 학생마다 다르지만 고정 📖매뉴얼 "Random Numbers".
  그래프 계산기 자체의 `random()`도 쓸 수 있지만, 판정과 묶기 쉽도록 이 문서는 CL 생성기 → 그래프로 보내는 방식을 쓴다.

### 3.4 평가용이면 추가로
| 원칙 | 이유 |
|---|---|
| 정답 후 [새로운 예시]·[정답 확인] **잠금** | 안 잠그면 문제가 바뀌며 판정이 0 → 점수 소실 |
| [새로운 예시]에 **대기 시간**(예: 20초) | 쉬운 문제가 나올 때까지 연타 방지. 반드시 7.1의 타이머 방식으로 |
| 마지막 화면에 **실시간 점수** | 학생이 스스로 확인. 앞 화면을 다시 풀면 즉시 반영 |
| **화면 잠금은 문항에 위계가 있을 때만** | 독립 문항을 잠그면 한 문제에 막혀 나머지를 못 푼다 |

---

## 4. 작업 전에 사용자에게 확인할 것

1. 활동 유형(2절)과 대상·시간
2. 단원과 문항 목록(예시 문서·그림 파일)
3. 문항별 답 형태와 입력 칸 구성, 무리수·분수 허용 여부
4. (평가라면) 배점: 기본 점수, 문항당 점수. 예: 기본 12 + 2점×9 = 30점
5. (평가라면) 새 예시 대기 시간(기본 20초), 정답 후 잠금 여부
6. 문항 사이 위계 → 화면 잠금 여부
7. 교사 대시보드에서 무엇을 보고 싶은지(`correct` 기준)

---

## 5. 작업 순서
1. 4절 확인 → 화면 구성안과 문항별 랜덤 방식·답 형태를 표로 정리하고 사용자에게 확인받아 확정
2. 화면마다 **지문(noteN)** 과 **판정 그래프(gN)의 수식·랜덤 CL**을 새로 쓴다 (8절)
3. 입력·버튼·피드백 컴포넌트는 7절 템플릿에서 `N`과 칸 수만 바꿔 찍어 낸다
4. 평가라면 점수 화면(7.7)
5. 12절 형식으로 출력 → 사용자가 편집기에 입력(9절) → 미리보기 테스트(11절)
6. 테스트에서 고친 내용을 최종 코드 문서에 반영(다음 학기 재사용)

---

## 6. 표준 "문제 화면" 구성 (연습·형성평가·수행평가 공통, 화면 번호 N)

| 이름 | 종류 | 역할 | 필요한 유형 |
|---|---|---|---|
| `noteN` | 메모 | 문제 지문. 그래프 값을 읽어 표시 | 전부 |
| `actN` | 행동 버튼 | [새로운 예시] | 랜덤 문제 |
| `timerN` | 그래프(**보임**, 왼쪽 칸) | 대기 막대. ticker가 20→0 | 대기 시간 있을 때 |
| `tblN` | 표 | 학생 답 입력, 형식 경고, 칸별 ✅/❌ | 전부 |
| `chkN` | 행동 버튼(**tblN 바로 아래**) | [정답 확인]. 누른 순간 표 값을 `capture` | 전부 |
| `gN` | 그래프(**숨김**) | 랜덤 값 + 정답 계산 + 판정 `I` | 전부 |
| `noteN_fb` | 메모 | 정답 / ⚠️ 형식 / 오답 피드백 | 전부 |
| (이름 없음) | 그림판 | 풀이 연습장, CL 없음 | 선택 |

**데이터 흐름**
```
tblN 셀 값 → (chkN 누름) capture → chkN.lastValue → gN의 s_{j} → gN의 판정 I
   → 버튼 잠금, ✅/❌, 피드백, 대시보드 correct, 점수 화면, (선택) 다음 화면 잠금
```
- "checked" = 지금 표 값이 마지막으로 제출한 값과 같음. 이때만 ✅/❌를 보여 주므로 학생이 답을 고치면 이전 판정 표시가 사라진다.

**유형별로 빼는 법**
- 탐구·연습(점수 없음): `timerN` 빼고 `actN`의 `disabled`에서 `timeLeft > 0` 조건 제거. 정답 후 잠금도 빼도 된다(`disabled: false`).
- 고정 문제(랜덤 없음): `actN`, `timerN` 빼고, 템플릿에서 `actN.pressCount`가 든 것(tblN의 `resetOnChange` 줄, chkN의 `capture("n")` 줄, `checked`의 `and chkN.lastValue("n") = actN.pressCount`)과 gN의 `rgen`·`fresh` 줄, `and fresh`를 지운다.

---

## 7. 컴포넌트 템플릿 ✅검증

**사용법**: `N`을 화면 번호로 모두 바꾼다(`timerN`→`timer3`, `gN`→`g3` …). `${...}`, `"T_{left}"`의 중괄호는 그대로.

**새 예시 뒤에 옛 답이 남는 것 (2026-12-23 고침. 고친 코드는 아직 화면에서 확인하지 않음)**
- 버튼의 `resetOnChange`는 저장한 답(`lastValue`)을 지우지 않는다(10.4). 그래서 옛 코드에서는 새 문제의 답이 앞에서 낸 틀린 답과 같으면, 누르지 않아도 정답이 되고 버튼이 잠길 수 있었다
- 고친 꼴: chkN이 누를 때의 문제 번호를 `capture("n"): actN.pressCount`로 함께 저장하고, `checked`와 gN의 `fresh`가 지금 번호와 같을 때만 그 답을 쓴다
- tblN의 `resetOnChange`는 **입력 칸의 것**이라 그대로 둔다(새 예시 때 칸을 비움). 버튼의 것과 하는 일이 다르다. 위의 버튼 시험에서 표의 것은 따로 보지 않았으니, 새 예시 때 칸이 비는지는 미리보기로 확인한다

**2026-12-24에 더한 것 (낱낱의 꼴은 학생 화면에서 확인, 이 템플릿에 넣은 모습은 아직 안 봄)**
- `v1`의 긴 조건은 `3x`·`0x`·`y=3`·`1/0`을 막는다(answer-checking.md 1.1~1.2). 못 읽는 칸과 빈칸은 9999999999가 된다. 10억을 넘는 수가 답이면 경계를 키운다
- `checked`의 `gN.number("N_{0}") = chkN.pressCount`는 누른 직후 ❌가 잠깐 보이는 것을 막는다(feedback-timing.md 1절). **gN의 그래프 수식에 두 줄 `n_{0}=0`, `N_{0}=n_{0}`이 꼭 있어야 한다.** 없으면 ✅/❌가 영영 안 나온다
- tblN의 `correct: solved`는 **누른 답**으로 판정한다. 정답 뒤에 버튼이 잠기고 점수를 지키는 평가용이라 그렇다. 잠그지 않는 연습·수업 화면은 지금 쓴 답으로 판정한다(component-recipes.md 5절)
- 넣은 뒤 볼 것: 오답 5 제출 → 새 예시를 눌러 답이 5인 문제가 나올 때, 5를 쓰기 전에도 쓴 뒤에도 누르기 전에는 ✅가 안 뜨는지

### 7.1 timerN — 대기 막대 그래프

**그래프 수식** (블록 통째로 붙여넣기):
```
P=0
P_{last}=0
T_{left}=0
T_{c}=\operatorname{ceil}\left(T_{left}\right)
\operatorname{polygon}\left(\left(0,0.6\right),\left(T_{left},0.6\right),\left(T_{left},1.4\right),\left(0,1.4\right)\right)
```

**티커** (그래프 편집기 왼쪽 위 [+] → 티커 → Run 칸):
```
P_{last}\to P,\ T_{left}\to\left\{P>P_{last}:20,\ T_{left}>0:\max\left(T_{left}-\frac{dt}{1000},0\right),0\right\}
```
(JSON이나 `setState`로 넣을 때는 `dt`를 `\operatorname{dt}`로 쓴다. 그냥 `dt`는 멈춰 있고 오류도 안 난다)
- 대기 시간을 바꾸려면 `:20`과 아래 `makeBounds(-1, 21, ...)`의 21(=대기+1)을 바꾼다.
- **"학생에게 이 티커 숨기기" 체크**, 티커 아이콘을 눌러 **재생 상태로 저장**(꺼져 있으면 안 셈).

**CL**:
```
number("P"): actN.pressCount
bounds: makeBounds(-1, 21, 0, 2)
readOnly: true
```
- 원리: 새 예시를 누르면 P가 1 늘어 P>P_last → T_left=20, 이후 매 틱 감소.
- **숨기면(`hidden: true`) 티커가 멈춘다.** 반드시 보이게.
- `actN.timeSincePress(20)`로 만들지 않는다: 다른 화면에 갔다 오면 초기화되어 대기를 건너뛴다.

### 7.2 actN — 새로운 예시 버튼
```
timeLeft = timerN.number("T_{left}")
sec = timerN.number("T_{c}")
solved = gN.number("I") = 1

disabled: solved or timeLeft > 0
label:
  when solved "정답! 다음 화면으로 이동하세요 ✅"
  when timeLeft > 0 "새로운 예시 대기 중... (${sec}초) ⏳"
  otherwise "새로운 예시"
```
대기 없는 버전: 첫 두 줄과 `timeLeft` 조건을 지운다.

### 7.3 숫자 답 1칸

**tblN** — 머리글 1칸, 입력 행 1개
```
solved = gN.number("I") = 1
v1 = when not(isUndefined(parseEquation(this.cellContent(1,1)))) or isUndefined(this.cellNumericValue(1,1)) or isUndefined(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(this.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(this.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise this.cellNumericValue(1,1)
checked = gN.number("N_{0}") = chkN.pressCount and isDefined(chkN.lastValue("a1")) and chkN.lastValue("n") = actN.pressCount and v1 = chkN.lastValue("a1")

resetOnChange: "${actN.pressCount}"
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

**chkN**
```
solved = gN.number("I") = 1
v1 = when not(isUndefined(parseEquation(tblN.cellContent(1,1)))) or isUndefined(tblN.cellNumericValue(1,1)) or isUndefined(simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tblN.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tblN.cellNumericValue(1,1)
bad = not(v1 < 1000000000 and v1 > -1000000000)

capture("a1"): v1
capture("n"): actN.pressCount

disabled: solved or bad
label:
  when solved "정답 ✅"
  otherwise "정답 확인"
```

**noteN_fb**
```
solved = gN.number("I") = 1
v1 = when not(isUndefined(parseEquation(tblN.cellContent(1,1)))) or isUndefined(tblN.cellNumericValue(1,1)) or isUndefined(simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tblN.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tblN.cellNumericValue(1,1)
bad = (not(isBlank(tblN.cellContent(1,1))) and not(v1 < 1000000000 and v1 > -1000000000))
checked = gN.number("N_{0}") = chkN.pressCount and isDefined(chkN.lastValue("a1")) and chkN.lastValue("n") = actN.pressCount and v1 = chkN.lastValue("a1")

content:
  when solved "정답입니다! ✅ 다음 화면으로 이동하세요."
  when bad "⚠️ 숫자로 입력하세요. 한글이나 문자는 인식되지 않아요."
  when checked "오답입니다 ❌ 다시 시도해 보세요"
  otherwise ""
```

**gN (CL)** — `[랜덤 줄]`은 문항마다 작성(8절)
```
rgen = randomGenerator(actN.pressCount)
fresh = chkN.lastValue("n") = actN.pressCount
number("n_{0}"): chkN.pressCount
[랜덤 줄: 예) number("p"): rgen.int(2, 6)]

a1 = chkN.lastValue("a1")
number("s_{1}"):
  when isDefined(a1) and fresh a1
  otherwise -1000

hidden: true
readOnly: true
```

### 7.4 숫자 답 여러 칸 (2칸 예시, k칸이면 j=1..k로 늘림)

**tblN**
```
solved = gN.number("I") = 1
v1 = when not(isUndefined(parseEquation(this.cellContent(1,1)))) or isUndefined(this.cellNumericValue(1,1)) or isUndefined(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(this.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(this.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(this.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise this.cellNumericValue(1,1)
v2 = when not(isUndefined(parseEquation(this.cellContent(1,2)))) or isUndefined(this.cellNumericValue(1,2)) or isUndefined(simpleFunction(this.cellContent(1,2), "x").evaluateAt(1)) or not(simpleFunction(this.cellContent(1,2), "x").evaluateAt(1) = simpleFunction(this.cellContent(1,2), "x").evaluateAt(2)) or isUndefined(simpleFunction(this.cellContent(1,2), "u").evaluateAt(1)) 9999999999 otherwise this.cellNumericValue(1,2)
checked = gN.number("N_{0}") = chkN.pressCount and isDefined(chkN.lastValue("a1")) and chkN.lastValue("n") = actN.pressCount and v1 = chkN.lastValue("a1") and v2 = chkN.lastValue("a2")

resetOnChange: "${actN.pressCount}"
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
  when checked and gN.number("I_{1}") = 1 "✅"
  when checked "❌"
  otherwise ""
cellSuffix(1,2):
  when checked and gN.number("I_{2}") = 1 "✅"
  when checked "❌"
  otherwise ""

correct: solved
```

**chkN**
```
solved = gN.number("I") = 1
v1 = when not(isUndefined(parseEquation(tblN.cellContent(1,1)))) or isUndefined(tblN.cellNumericValue(1,1)) or isUndefined(simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tblN.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tblN.cellNumericValue(1,1)
v2 = when not(isUndefined(parseEquation(tblN.cellContent(1,2)))) or isUndefined(tblN.cellNumericValue(1,2)) or isUndefined(simpleFunction(tblN.cellContent(1,2), "x").evaluateAt(1)) or not(simpleFunction(tblN.cellContent(1,2), "x").evaluateAt(1) = simpleFunction(tblN.cellContent(1,2), "x").evaluateAt(2)) or isUndefined(simpleFunction(tblN.cellContent(1,2), "u").evaluateAt(1)) 9999999999 otherwise tblN.cellNumericValue(1,2)
bad = not(v1 < 1000000000 and v1 > -1000000000) or not(v2 < 1000000000 and v2 > -1000000000)

capture("a1"): v1
capture("a2"): v2
capture("n"): actN.pressCount

disabled: solved or bad
label:
  when solved "정답 ✅"
  otherwise "정답 확인"
```

**noteN_fb**
```
solved = gN.number("I") = 1
v1 = when not(isUndefined(parseEquation(tblN.cellContent(1,1)))) or isUndefined(tblN.cellNumericValue(1,1)) or isUndefined(simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(1)) or not(simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(1) = simpleFunction(tblN.cellContent(1,1), "x").evaluateAt(2)) or isUndefined(simpleFunction(tblN.cellContent(1,1), "u").evaluateAt(1)) 9999999999 otherwise tblN.cellNumericValue(1,1)
v2 = when not(isUndefined(parseEquation(tblN.cellContent(1,2)))) or isUndefined(tblN.cellNumericValue(1,2)) or isUndefined(simpleFunction(tblN.cellContent(1,2), "x").evaluateAt(1)) or not(simpleFunction(tblN.cellContent(1,2), "x").evaluateAt(1) = simpleFunction(tblN.cellContent(1,2), "x").evaluateAt(2)) or isUndefined(simpleFunction(tblN.cellContent(1,2), "u").evaluateAt(1)) 9999999999 otherwise tblN.cellNumericValue(1,2)
bad = (not(isBlank(tblN.cellContent(1,1))) and not(v1 < 1000000000 and v1 > -1000000000)) or (not(isBlank(tblN.cellContent(1,2))) and not(v2 < 1000000000 and v2 > -1000000000))
checked = gN.number("N_{0}") = chkN.pressCount and isDefined(chkN.lastValue("a1")) and chkN.lastValue("n") = actN.pressCount and v1 = chkN.lastValue("a1") and v2 = chkN.lastValue("a2")

content:
  when solved "정답입니다! ✅ 다음 화면으로 이동하세요."
  when bad "⚠️ 숫자로 입력하세요. 한글이나 문자는 인식되지 않아요."
  when checked "오답입니다 ❌ 다시 시도해 보세요"
  otherwise ""
```

**gN (CL)**
```
rgen = randomGenerator(actN.pressCount)
fresh = chkN.lastValue("n") = actN.pressCount
number("n_{0}"): chkN.pressCount
[랜덤 줄]

a1 = chkN.lastValue("a1")
number("s_{1}"):
  when isDefined(a1) and fresh a1
  otherwise -1000
a2 = chkN.lastValue("a2")
number("s_{2}"):
  when isDefined(a2) and fresh a2
  otherwise -1000

hidden: true
readOnly: true
```

### 7.5 글자 답 3칸 (꼭짓점 이름, 순서 무관)

CL이 글자를 숫자(A=1 … H=8)로 바꿔 그래프로 보낸다.

**tblN**
```
solved = gN.number("I") = 1
c1 = this.cellContent(1,1)
n1 = when c1="A" 1 when c1="B" 2 when c1="C" 3 when c1="D" 4 when c1="E" 5 when c1="F" 6 when c1="G" 7 when c1="H" 8 otherwise 0
c2 = this.cellContent(1,2)
n2 = when c2="A" 1 when c2="B" 2 when c2="C" 3 when c2="D" 4 when c2="E" 5 when c2="F" 6 when c2="G" 7 when c2="H" 8 otherwise 0
c3 = this.cellContent(1,3)
n3 = when c3="A" 1 when c3="B" 2 when c3="C" 3 when c3="D" 4 when c3="E" 5 when c3="F" 6 when c3="G" 7 when c3="H" 8 otherwise 0
checked = gN.number("N_{0}") = chkN.pressCount and isDefined(chkN.lastValue("a1")) and chkN.lastValue("n") = actN.pressCount and n1 = chkN.lastValue("a1") and n2 = chkN.lastValue("a2") and n3 = chkN.lastValue("a3")

resetOnChange: "${actN.pressCount}"
disableRowChanges: true
cellDisableEvaluation(1,1): true
cellDisableEvaluation(1,2): true
cellDisableEvaluation(1,3): true

cellErrorMessage(1,1):
  when isBlank(c1) or n1 > 0 ""
  otherwise "A~H 중 영어 대문자 한 글자"
cellErrorMessage(1,2):
  when isBlank(c2) or n2 > 0 ""
  otherwise "A~H 중 영어 대문자 한 글자"
cellErrorMessage(1,3):
  when isBlank(c3) or n3 > 0 ""
  otherwise "A~H 중 영어 대문자 한 글자"

cellSuffix(1,1):
  when solved and checked "✅"
  when checked "❌"
  otherwise ""
cellSuffix(1,2):
  when solved and checked "✅"
  when checked "❌"
  otherwise ""
cellSuffix(1,3):
  when solved and checked "✅"
  when checked "❌"
  otherwise ""

correct: solved
```

**chkN**
```
solved = gN.number("I") = 1
c1 = tblN.cellContent(1,1)
n1 = when c1="A" 1 when c1="B" 2 when c1="C" 3 when c1="D" 4 when c1="E" 5 when c1="F" 6 when c1="G" 7 when c1="H" 8 otherwise 0
c2 = tblN.cellContent(1,2)
n2 = when c2="A" 1 when c2="B" 2 when c2="C" 3 when c2="D" 4 when c2="E" 5 when c2="F" 6 when c2="G" 7 when c2="H" 8 otherwise 0
c3 = tblN.cellContent(1,3)
n3 = when c3="A" 1 when c3="B" 2 when c3="C" 3 when c3="D" 4 when c3="E" 5 when c3="F" 6 when c3="G" 7 when c3="H" 8 otherwise 0
bad = n1 = 0 or n2 = 0 or n3 = 0

capture("a1"): n1
capture("a2"): n2
capture("a3"): n3
capture("n"): actN.pressCount

disabled: solved or bad
label:
  when solved "정답 ✅"
  otherwise "정답 확인"
```

**noteN_fb**
```
solved = gN.number("I") = 1
c1 = tblN.cellContent(1,1)
n1 = when c1="A" 1 when c1="B" 2 when c1="C" 3 when c1="D" 4 when c1="E" 5 when c1="F" 6 when c1="G" 7 when c1="H" 8 otherwise 0
c2 = tblN.cellContent(1,2)
n2 = when c2="A" 1 when c2="B" 2 when c2="C" 3 when c2="D" 4 when c2="E" 5 when c2="F" 6 when c2="G" 7 when c2="H" 8 otherwise 0
c3 = tblN.cellContent(1,3)
n3 = when c3="A" 1 when c3="B" 2 when c3="C" 3 when c3="D" 4 when c3="E" 5 when c3="F" 6 when c3="G" 7 when c3="H" 8 otherwise 0
bad = (not(isBlank(c1)) and n1 = 0) or (not(isBlank(c2)) and n2 = 0) or (not(isBlank(c3)) and n3 = 0)
checked = gN.number("N_{0}") = chkN.pressCount and isDefined(chkN.lastValue("a1")) and chkN.lastValue("n") = actN.pressCount and n1 = chkN.lastValue("a1") and n2 = chkN.lastValue("a2") and n3 = chkN.lastValue("a3")

content:
  when solved "정답입니다! ✅ 다음 화면으로 이동하세요."
  when bad "⚠️ 꼭짓점 이름을 영어 대문자 한 글자로 입력하세요. (예: E) 소문자나 한글은 인식되지 않아요."
  when checked "오답입니다 ❌ 다시 시도해 보세요"
  otherwise ""
```

**gN (CL)** — 미입력 기본값 `0`
```
rgen = randomGenerator(actN.pressCount)
fresh = chkN.lastValue("n") = actN.pressCount
number("n_{0}"): chkN.pressCount
[랜덤 줄: 예) number("i"): rgen.int(1, 10)]

a1 = chkN.lastValue("a1")
number("s_{1}"):
  when isDefined(a1) and fresh a1
  otherwise 0
a2 = chkN.lastValue("a2")
number("s_{2}"):
  when isDefined(a2) and fresh a2
  otherwise 0
a3 = chkN.lastValue("a3")
number("s_{3}"):
  when isDefined(a3) and fresh a3
  otherwise 0

hidden: true
readOnly: true
```

### 7.6 화면 잠금 (방탈출) — 화면 CL
(방탈출 전체의 차례는 escape-room.md) 화면 N에 붙이고 `M`은 앞 화면 번호. 첫 화면에는 붙이지 않는다. 📖매뉴얼 "Screen" (`coverText`, `coverButtonLabel`)
```
coverText:
  when not(gM.number("I") = 1) "앞 화면의 정답을 맞히고 오세요! 🔒"
  otherwise ""
coverButtonLabel: ""
```

### 7.7 점수 화면 (예: 문항 9개, 기본 12점 + 문항당 2점)

컴포넌트: `noteZ`(메모) + `gt`(그래프, 숨김).

**gt 그래프 수식**
```
x_{1}=0
x_{2}=0
x_{3}=0
x_{4}=0
x_{5}=0
x_{6}=0
x_{7}=0
x_{8}=0
x_{9}=0
E=12+2\left(x_{1}+x_{2}+x_{3}+x_{4}+x_{5}+x_{6}+x_{7}+x_{8}+x_{9}\right)
```

**gt (CL)** — 출력할 땐 `...` 없이 모두 풀어 쓴다
```
number("x_{1}"): g1.number("I")
number("x_{2}"): g2.number("I")
...
number("x_{9}"): g9.number("I")

hidden: true
readOnly: true
```

**noteZ (CL)**
```
score = gt.number("E")
m1 = when g1.number("I") = 1 "✅ 2점" otherwise "❌ 0점"
...
m9 = when g9.number("I") = 1 "✅ 2점" otherwise "❌ 0점"

content: "[수행 결과]

1. 타원의 장축의 길이: ${m1}
...
9. 구의 중심: ${m9}

기본 점수: 12점 / 만점: 30점
▶ 최종 점수 = ${score}점

수고하셨습니다!"
```

---

## 8. 문항마다 직접 쓰는 부분

### 8.1 판정 그래프(gN) 수식 규칙
- **모든 변수에 기본값 줄**(CL이 덮어씀): `p=3`, `k=1`, `i=1`
- 학생 답은 `s_{1}, s_{2}, ...` (기본값 `-1000`, 글자 화면은 `0`)
- 누른 횟수를 되읽는 두 줄 `n_{0}=0`과 `N_{0}=n_{0}`을 늘 넣는다(아래 예시에는 적지 않음, 7절 앞머리)
- 답과 참값은 `=`가 아니라 차의 절댓값으로 비교한다(`√3·√3`이 3과 끝자리가 다름, answer-checking.md 4.3)
- 판정은 `\left\{조건:1,0\right\}`, 최종 플래그는 **`I`**, 여러 칸이면 `I_{1}..I_{k}` 와 `I=I_{1}I_{2}...`

**정수 답 1칸**
```
p=3
k=1
q=\operatorname{mod}\left(p-2+k,5\right)+2
u=p^{2}
v=q^{2}
L=2\max\left(p,q\right)
s_{1}=-1000
I=\left\{\left|s_{1}-L\right|<10^{-12}\left(1+\left|L\right|\right):1,0\right\}
```
CL 랜덤 줄: `number("p"): rgen.int(2, 6)`, `number("k"): rgen.int(1, 4)`

**여러 칸**
```
s_{1}=-1000
s_{2}=-1000
I_{1}=\left\{\left|s_{1}-X\right|<10^{-12}\left(1+\left|X\right|\right):1,0\right\}
I_{2}=\left\{\left|s_{2}-Y\right|<10^{-12}\left(1+\left|Y\right|\right):1,0\right\}
I=I_{1}I_{2}
```

**무리수·분수 답 (허용 오차)**
```
l=5
k=2
L=2l
w=\left[30,45,60\right]\left[k\right]
K=L\cos\left(\frac{w\pi}{180}\right)
s_{1}=-1000
I=\left\{\left|s_{1}-K\right|<10^{-12}\left(1+\left|K\right|\right):1,0\right\}
```
CL: `number("l"): rgen.int(1, 10)`, `number("k"): rgen.int(1, 3)` → `5sqrt3`, `1/2`, `0.5`처럼 정확한 값은 정답, 어림값(5√3에 8.66)은 오답. 어림값을 받는 물음만 오차를 0.001쯤으로 넓힌다.

**순서 무관 글자 답** (정육면체 ABCD-EFGH, 윗면 A~D=1~4, 아랫면 E~H=5~8. `Q_{1..3}`은 삼각형의 세 꼭짓점,
`P`는 아랫면으로의 정사영: 1~4는 +4, 아랫면은 그대로)
```
Q_{1}=\left[1,1,1,3,1,1,3,1,3,4\right]
Q_{2}=\left[3,3,4,4,3,4,4,7,6,6\right]
Q_{3}=\left[4,6,6,6,8,7,5,8,8,7\right]
i=1
P\left(n\right)=\left\{n\le4:n+4,n\right\}
s_{1}=0
s_{2}=0
s_{3}=0
S=\operatorname{sort}\left(\left[s_{1},s_{2},s_{3}\right]\right)
T=\operatorname{sort}\left(\left[P\left(Q_{1}\left[i\right]\right),P\left(Q_{2}\left[i\right]\right),P\left(Q_{3}\left[i\right]\right)\right]\right)
I=\left\{\operatorname{total}\left(\left|S-T\right|\right)=0:1,0\right\}
```

**문제은행 + 부호 랜덤** (타원 위 정수점에서의 접선 y절편, 32개 × 부호 4, 전수 검산 완료)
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
s_{1}=-1000
I=\left\{\left|s_{1}-K\right|<10^{-12}\left(1+\left|K\right|\right):1,0\right\}
```
CL: `number("i"): rgen.int(1, 32)`, `number("e_{0}"): rgen.int(0, 1)`, `number("f_{0}"): rgen.int(0, 1)`
- 부호(±1)는 CL이 0/1을 뽑고 그래프에서 `2e_{0}-1`로 변환(CL 조건문에 음수 리터럴을 쓰지 않기 위해).
- 아래첨자가 붙은 `e_{0}`는 괜찮다. 맨 글자 `e`가 안 된다.

### 8.2 지문(noteN) 작성 규칙
```
u = gN.number("u")
v = gN.number("v")

content: "타원 `\\frac{x^{2}}{${u}}+\\frac{y^{2}}{${v}}=1`의 장축의 길이를 구하시오.

아래 표에 답을 입력하고 [정답 확인]을 누르세요."
```
- 수식은 **백틱(`)** 으로 감싸고 LaTeX 역슬래시는 **두 번**: `\\frac`, `\\alpha`, `\\sqrt`, `\\ `(공백)
- 값은 그래프에서 계산해 읽기만 한다
- 좌표: `` `(${x0},\\ ${y0})` `` (음수는 `-3`으로 그대로 찍힘)
- 0인 항 생략·부호: `tx = when u > 0 "+${u}x" when u < 0 "${u}x" otherwise ""`
- 조건별 문구:
  ```
  foci =
    when d = 0 "`F(${c},\\ 0)`, `F\\ '(-${c},\\ 0)`"
    otherwise "`F(0,\\ ${c})`, `F\\ '(0,\\ -${c})`"
  ```
- 루트·분수 답이면 입력법 안내: "루트는 `sqrt`를 입력하거나 √ 버튼을 쓰세요. (예: `5\\sqrt{2}`) 분수는 `/`를 입력하세요."
- **금지**: `\\circ`(백틱 수식 전체가 사라짐 → 백틱 밖에 문자 `°`), 마크다운 `**굵게**`(별표가 그대로 보임), `${}`에 들어갈 문자열 안의 `\{ \}`(텍스트가 통째로 사라짐)

### 8.3 그 밖의 컴포넌트를 쓸 때 (📖매뉴얼에서 해당 절을 읽고 작성)
- **수식 답변(Math Input)**: 식 자체를 받아야 할 때만. 숫자만 받게 하려면 answer-checking.md 1.3의 조건을
  `errorMessage`·`submitDisabled`·칸 아래 메모에 함께 쓴다. 매뉴얼 "Random Numbers" 예시의 `patterns.number.matches(this.latex)`만으로 막으면 분수가 막히는 것으로 보인다(5.3). 계산값(`= 0.333…`)은 `disableEvaluation: true`로 끈다(학생 화면에서 확인).
  식 판정은 "Interpreting Math"(`parseEquation`, `simpleFunction`의 `evaluateAt`)으로 몇 점에서 값을 대입해 비교한다(문자열 비교 금지). `simpleFunction`은 `y=`를 떼고 읽고 대소문자를 가리지 않는다(answer-checking.md 2절).
  평가용이면 제출 대신 행동 버튼 `capture`를 쓰는 7절 구조를 응용한다(`capture("a1"): mathN.numericValue` 등).
- **그래프에서 학생 조작 읽기**: 학생이 움직인 점·슬라이더 값은 그래프 CL의 source `number("x_{1}")`로 읽는다. 판정은 그래프 안에서 하고 `I`만 내보낸다.
- **그림판(Sketch)**: 획 수, 점 좌표 등은 "Interpreting Sketches"·"sketch" 타입 절 참고.
- **객관식·체크박스**: 설문·탐구용. `isSelected(n)`, `matchesKey` 등은 매뉴얼 "Multiple Choice and Checkboxes".
- **정렬 리스트·카드 정렬**: 매뉴얼 해당 절. `matchesKey`로 채점.
- **애니메이션·화면 간 그래프 복사·레이어**: "Animating Graphs", "Layers and Transformations", `calculatorState`.
- **여러 학생 응답 모으기**: "Aggregate".

---

## 9. 편집기 입력 방법 (사용자에게 안내)

1. **화면 추가**: 화면 목록 오른쪽 끝 [+]는 *현재 선택된 화면 바로 뒤*에 넣는다 → 마지막 화면을 먼저 선택.
2. **컴포넌트 추가**(왼쪽 팔레트): 문제 화면이면 메모 → 행동 버튼 → 표 → 행동 버튼 → 메모 → 그래프 → 그림판, (대기 시간이 있으면) 그래프 하나 더.
   - 첫 그래프/미디어를 추가하면 왼쪽 칸이 생겨 2단 배치가 된다. 숨김 그래프는 ☰ 핸들로 오른쪽 칸에 끌어 넣고, 타이머는 왼쪽 칸에 둔다.
   - 그림 문항은 맨 처음 **미디어**를 추가해 왼쪽 칸에(그림 왼쪽, 문제 오른쪽).
   - `chkN`은 반드시 `tblN` **바로 아래**.
3. **이름**: 각 컴포넌트 위 이름칸("레이블 없는 …")에 `noteN` 등 입력.
4. **표**: 기본 2열. 열 머리글 ▼ → "오른쪽에 열 삽입" / "열 삭제". 머리글 입력, 입력 행은 1개.
5. **CL**: 컴포넌트의 `</>` → 붙여넣기 → [완료]. 그래프 수식을 넣기 전의 "can't find variable … in graph gN"은 정상. 그 밖의 오류는 AI에게 그대로 전달.
6. **그래프 수식**: "그래프 편집" → 첫 줄 클릭 → 블록 **통째로 Ctrl+V**(줄이 자동으로 나뉨) → [완료]. 슬라이더 줄을 잘못 건드리면 [변경 사항 취소].
7. **티커**: 타이머 그래프 편집기에서 [+] → 티커 → Run 칸에 붙여넣기 → "학생에게 이 티커 숨기기" 체크 → 티커 아이콘을 눌러 재생 → [완료].
8. **화면 CL**(잠금): 화면 왼쪽 위 `</>`.

---

## 10. 실제로 겪은 함정과 해결법 (구조를 바꾸기 전에 반드시 확인)

### 10.1 그래프 변수 이름
| 증상 | 원인 | 해결 |
|---|---|---|
| 좌표가 `5.4365…`처럼 엉뚱함 | `e`는 자연상수, `eX`도 e×X | `e` 금지 → `h` 등 |
| 원이 그려지고 값이 이상함 | `r=1`은 극좌표 방정식 | `r` 금지 → `n` 등 |
| CL `g.number("t")`가 못 읽음 | `t`는 매개변수 예약어 | `t` 금지 → `w` 등 |
| 여러 글자 변수 오류 | `sum`, `ans`는 s·u·m 곱 | 한 글자 + 아래첨자: `s_{1}`, `T_{left}` |

- 안전: `a b c d k l m n p q u v w h j`, 대문자 `A B K L S T U X Y`, 아래첨자 `x_{0} s_{1} I_{2}`
- 피함: `e r t x y θ` (`x`, `y`는 좌표축)
- 랜덤 범위의 실제 값을 전부 나열해 확인(`30k`, k=1~3 → 90°가 섞여 답이 0).

### 10.2 메모
- `\\circ` 미지원, `**굵게**` 미적용, `${}` 안 `\{` 금지 (8.2). 지문에 값이 비어 보이면 거의 항상 변수 이름 예약어나 지원 안 되는 LaTeX.

### 10.3 제출과 채점
- **컴포넌트 자체 제출(`submitted`)로 점수를 매기지 않는다.** 표에서 `submitted`를 참조하면 제출 버튼과 **Reset 링크**가 생기고,
  Reset을 누르면 제출이 취소되어 판정이 0 → 점수가 빠지고 잠긴 화면이 다시 잠겼다 ✅검증.
  수식 답변 등 다른 제출형 컴포넌트도 `resetLabel`/`clearOnReset`(📖매뉴얼)이 있어 제출 취소가 가능하다 → 평가용 채점은 행동 버튼 `capture`로.
- `readOnly`는 "입력 잠금"이 아니라 **"대시보드 채점에서 제외"**.
- 정답 후 `cellEditable(1,1): not(solved)`로 표를 잠그면 **순환 참조 오류**(판정 ← 표 값 ← 잠금 ← 판정). 평가 화면에서는 필요 없다(chk 버튼이 잠김). 꼭 잠그려면 단추의 기록만 읽는다: `bt1.pressCount = 0`.
- `disableRowChanges: true` → 행 추가(+) 제거. 첫 입력 행은 `(1, j)`, 머리글은 0행.
- 표 셀은 수식 셀: `sqrt` → √, `1/3` → 분수. `cellNumericValue`가 값을 계산하므로 무리수·분수도 숫자로 비교.
  왼쪽 위 빈 칸은 `cellEditable(0,1): false`로 막는다. 셀 옆 `≈1.732` 어림값은 `cellDisableEvaluation(1,j): true`로 숨김(채점 값은 그대로).

### 10.4 버튼과 타이머
- `timeSincePress`는 다른 화면에 갔다 오면 초기화 → 대기를 건너뜀. 보이는 그래프 + 티커(7.1)로.
- 티커는 **숨긴 그래프에서 돌지 않는다.** 화면을 나갔다 오면 20초가 다시 시작된다(건너뛰기 불가).
- 정답 후 새 예시 버튼을 안 잠그면 문제가 바뀌어 판정 0 → 점수 소실.
- **버튼의 `resetOnChange`는 `timeSincePress`만 0으로 되돌린다.** `pressCount`·`lastValue`·`history`는 남는다(미리보기와 학생 화면에서 확인). 새 예시 뒤의 옛 답은 문제 번호를 함께 저장해 거른다(7절 앞머리. 아직 화면에서 확인하지 않음).
- 형식 오류일 때 chk 버튼 `disabled` → 형식 실수가 오답으로 기록되지 않음.

### 10.5 CL 문법
- 조건 뒤 바로 음수 리터럴 금지: `when x = 0 -1` → `0-1`로 읽힐 수 있음. 그래프에서 `2e_{0}-1`로. (`otherwise -1000`은 안전)
- 랜덤은 생성기 하나에서 여러 번: `rgen = randomGenerator(...)` 후 `rgen.int(...)` 반복.
- `when this.isUndefined x ...` 같은 문법은 없다 → `when isUndefined(x) 0 otherwise x`.
- 무거운 계산은 CL `numericValue("...")` 말고 그래프에서.
- 정답을 LaTeX 문자열 조합으로 비교하지 않는다(동치식을 놓침).

---

## 11. 미리보기 테스트 체크리스트

화면 선택 → [미리보기] → 그 화면부터 열린다. 편집하면 미리보기 학생 상태가 초기화된다.

- [ ] 지문에 값이 다 보인다
- [ ] 한글·문자 입력 → ⚠️ 경고, [정답 확인] 비활성. `a`뿐 아니라 맞는 수에 x를 붙인 것, `0x`, `y=수`, `1/0`도
- [ ] 누른 직후 반대 표시(❌, ✅)가 스치지 않음
- [ ] 오답 → ❌(칸별), 답을 고치면 표시가 사라짐
- [ ] 정답 → ✅, (평가용) 버튼들 잠김
- [ ] 무리수·분수: `sqrt`, `/`, 정확한 소수는 정답 / 어림값은 오답
- [ ] (대기) [새로운 예시] → 20초 카운트다운, 다른 화면에 갔다 와도 대기 중
- [ ] 새 예시 후 표 비워짐, 이전 판정 사라짐. 새 문제의 답이 앞에 낸 답과 같아도 누르기 전에는 ✅가 안 뜸
- [ ] (잠금) 앞 화면 미해결 시 🔒
- [ ] 점수 합계, 실시간 반영
- [ ] 교사 대시보드에 `correct`가 의도대로 표시
- [ ] 마지막으로 **학생 계정**으로 처음부터 끝까지

---

## 12. AI의 출력 형식

먼저 **화면 구성안 표**(화면 번호, 제목, 유형, 답 형태, 랜덤 방식)를 보여 주고 사용자 확인을 받은 뒤 코드를 낸다.
코드는 화면마다 아래 순서로, 각각 별도 코드 블록(복사해 바로 붙일 수 있게, `N`은 실제 번호로).
```
## 화면 N: (제목)
- 컴포넌트 순서와 이름
- 표 머리글, 입력 행 수
- 랜덤 방식 + 답의 범위
### 화면 CL (잠금 쓸 때만)
### gN 그래프 수식
### timerN 그래프 수식 / 티커 / CL (대기 쓸 때만)
### noteN / actN / tblN / chkN / noteN_fb / gN(CL)
```
점수 화면이 있으면 마지막에.

---

## 13. 출력 전 자체 점검표

- [ ] 쓴 sink/source 이름이 매뉴얼(또는 이 문서의 검증 템플릿)에 있다
- [ ] 그래프 변수에 맨 글자 `e r t x y`가 없고, 여러 글자 변수가 없다
- [ ] gN의 모든 변수에 기본값 줄이 있고 CL `number("…")` 이름과 철자(아래첨자 포함)가 같다
- [ ] 최종 판정 `I`, 여러 칸이면 `I_{1}..I_{k}`
- [ ] `s_{j}` 기본값: 숫자 `-1000`, 글자 `0`
- [ ] 랜덤 범위의 모든 경우에 답이 정의되고 의도한 형태이며 퇴화 사례가 없다
- [ ] 메모의 LaTeX 역슬래시 두 번, `\\circ`·`**`·`${}` 안 `\{` 없음, 메모는 값을 읽기만
- [ ] CL 조건문 바로 뒤에 음수 리터럴 없음
- [ ] `N`이 전부 실제 화면 번호로 바뀜
- [ ] 평가용에서 `submitted` 채점, `timeSincePress` 대기, 표 값을 읽는 `cellEditable` 잠금, 객관식을 쓰지 않음
- [ ] 점수 화면의 문항 수·배점·만점이 사용자가 정한 값과 같음

---

## 부록. 완성 예시 — 수행평가 화면 1 (타원의 장축의 길이)

표 머리글 `장축의 길이`, 입력 행 1개. 완전 랜덤(p 2~6, q는 p와 다른 2~6), 답 2·max(p,q).

**g1 그래프 수식**
```
p=3
k=1
q=\operatorname{mod}\left(p-2+k,5\right)+2
u=p^{2}
v=q^{2}
L=2\max\left(p,q\right)
s_{1}=-1000
I=\left\{\left|s_{1}-L\right|<10^{-12}\left(1+\left|L\right|\right):1,0\right\}
n_{0}=0
N_{0}=n_{0}
```

**note1**
```
u = g1.number("u")
v = g1.number("v")

content: "타원 `\\frac{x^{2}}{${u}}+\\frac{y^{2}}{${v}}=1`의 장축의 길이를 구하시오.

아래 표에 답을 입력하고 [정답 확인]을 누르세요."
```

**g1 (CL)**
```
rgen = randomGenerator(act1.pressCount)
fresh = chk1.lastValue("n") = act1.pressCount
number("n_{0}"): chk1.pressCount
number("p"): rgen.int(2, 6)
number("k"): rgen.int(1, 4)

a1 = chk1.lastValue("a1")
number("s_{1}"):
  when isDefined(a1) and fresh a1
  otherwise -1000

hidden: true
readOnly: true
```
나머지(`timer1`, `act1`, `tbl1`, `chk1`, `note1_fb`)는 7.1~7.3의 `N`을 `1`로 바꾼 것.

### 예시 2 — 화면 2 (두 초점과 거리의 합 → 타원의 방정식, 2칸 `a`, `b`)
c 1~4, a=c+(1~3), d=0이면 초점이 x축, 1이면 y축.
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
**note2**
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
g2 랜덤 줄: `number("c"): rgen.int(1, 4)`, `number("m"): rgen.int(1, 3)`, `number("d"): rgen.int(0, 1)`. 나머지는 7.4의 `N`을 `2`로.
