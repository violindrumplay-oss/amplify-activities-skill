---
name: "amplify-activities"
description: "Desmos Activity Builder(Amplify Classroom) 액티비티를 설계하고, Computation Layer(CL)와 그래프 수식을 작성해 Claude in Chrome으로 편집기에 직접 넣고 미리보기·학생 여러 명 테스트까지 하는 스킬. 개념 수업용 화면(메모·그림·수식 답변·객관식), 연습·형성평가, 방탈출형 수행평가(앞 화면을 맞혀야 다음 화면, 랜덤 문제/문제은행, 표 채점, 새 예시 버튼, 점수 화면), Class Gallery(옛 챌린지 크리에이터), 폴리그래프, aggregate 모아 보기, 폴리패드, 그래프 드래그 활동과 배정·세션·교사 대시보드 같은 플랫폼 구조를 다룬다. 화면을 JSON으로 통째로 복사·붙여넣기, 그래프 setState, 캔버스로 그린 그림 업로드, 학생에게 정답 여부 보여 주기 같은 편집기 자동화 노하우가 들어 있다. 식 목록과 슬라이더가 보이는 계산기 활동(2D·3D)과 Desmos 계산기 링크 활동도 다룬다. 사용자가 데스모스·Desmos·Amplify·액티비티 빌더·CL·Computation Layer·방탈출 수행평가·랜덤 문제·정답 판정 CL·챌린지 크리에이터·Class Gallery·폴리그래프·폴리패드·교사 대시보드를 언급하거나, 데스모스 액티비티 링크(classroom.amplify.com, teacher.desmos.com)를 주거나, 문항(한글/PDF/이미지)을 데스모스 활동으로 바꿔 달라고 하면 반드시 이 스킬을 사용한다. CL 코드 한 조각만 물어봐도 함정 목록(references/gotchas.md)이 필요하므로 사용한다. 약관 질문도. Use for any Desmos/Amplify Classroom Activity Builder task: designing screens, writing Computation Layer, automating the editor with Claude in Chrome, Class Gallery, Polygraph, and testing with multiple students."
---

# Amplify(데스모스) 액티비티 만들기

사용자의 Amplify 계정에 있는 액티비티를 설계하고, CL·그래프·그림을 넣고, 직접 풀어 보며 검증한다.
실제 수업용 액티비티(방탈출형 수행평가, 화면 수십 장짜리 수업 액티비티, Class Gallery·폴리그래프 등)를 만들며 확인한 것과 Amplify 도움말 센터를 정리한 것을 함께 담았다. ✅검증·**[학생 화면]**(PC)·**[크롬북]**·**[대시보드]**·**[편집기]**·**[계산기]**(데스모스 계산기) 표시는 거기서 직접 확인한 것, **[AI 학생]**은 시킨 성격대로 풀어 본 AI의 결과(진짜 학생이 아님), **[계산만]**·**[코드]**·**[짐작]**은 화면에서 안 본 것, "도움말"은 공식 설명만 본 것.

**Amplify 약관:** 사용 정책(https://amplify.com/acceptable-use-policy/)은 스크립트로 자료를 모으는 것과 콘텐츠를 AI의 입력·학습에 쓰는 것을 금지한다. **사용자의 요구가 여기에 걸릴 것 같으면 `references/terms.md`를 먼저 읽고, 어느 조항 때문에 할 수 없는지와 대신 할 수 있는 것을 설명한다.** 해석이 갈리는 것은 단정하지 않는다. 이 스킬은
- 사이트가 속으로 쓰는 주소를 스크립트로 부르지 않는다(대량 만들기·저장·발행, 활동 내려받기, 그림 올리기 모두).
- 대시보드의 학생 응답을 스크립트로 모으지 않는다.
- 다른 사람의 활동을 내려받아 읽지 않는다. 고쳐 쓰려면 [복사 및 편집]을 쓴다.
- 내 활동의 JSON이 필요하면 **사용자가 직접** 받게 안내한다(browser-automation.md 끝 절).
- 편집기에 붙여 넣고 누르는 자동 조작이 허용되는지는 Amplify에 확인하지 않았다. 처음 쓰는 사용자에게 이 점을 알린다.

## 0. 먼저 확인
- **사용자 맥락은 `local/`에서:** 이 스킬 폴더에 `local/`이 있으면 먼저 `local/README.md`를 읽는다. 사용자의 계정·학교·사람 이름·작업 폴더·선호·액티비티 ID·진행 중인 일 같은 **개인 맥락은 `local/`에만** 있고, `SKILL.md`·`README.md`·`references/`·`scripts/`는 누구나 쓰는 일반 내용만 담는다(검증 시점처럼 다른 사용자에게도 쓸모 있는 날짜는 괜찮다). 새 노하우를 넣을 때도 일반화할 수 있는 것은 references/에, 특정 사용자·수업에 매인 것은 local/에 나눠 적는다. 공개판(zip)은 `scripts/make_public_zip.sh`로 만들며 local/을 뺀다.
- **권한:** 수업 세션 시작·발행·삭제는 사용자가 한다. Claude는 자기가 실수로 만든 컴포넌트·임시 화면만 지운다(사용자가 화면 교체를 요청한 경우에는 백업 후 옛 화면을 지운다 — editor-automation.md 5절). **진행 중인 세션의 액티비티를 고치기 전에는 먼저 묻는다.** 사용자가 손으로 고친 문구·CL은 덮어쓰지 않고 필요한 부분만 바꾼다.
- **드래그(화면 순서·컴포넌트 배치)는 사용자에게 맡긴다.** 자동 드래그는 잘 안 맞는다. 순서는 가능하면 paste 위치로 해결한다. 컬렉션에 담기와 순서는 방향키로 할 수 있다(platform-overview.md 4절). 사용자가 맡겼을 때만 한다.
- **발행을 사용자가 맡기면**("발행 마음껏 해" 같은 분명한 말) Claude가 미리보기로 점검한 뒤 편집기의 [발행]으로 발행한다. 그래도 이미 수업에 배정한 액티비티를 고치기 전에는 묻는다.
- **도구:** Claude in Chrome이 있으면 편집기에 직접 넣는다(아래 "Claude in Chrome 연결 메모"). 없으면(Claude.ai 등) 화면별 코드(CL, 그래프 수식, 표 머리글, 컴포넌트 순서와 이름)를 복사해 붙일 코드 블록으로 내고 입력 방법(desmos-activity-guide.md 9절)을 안내한다. `scripts/`를 실행할 수 없으면 템플릿은 desmos-activity-guide.md 7절에서 가져온다.
- **플랫폼 구조를 먼저 안다.** 발행해야 새 판이 되고, 이미 배정한 세션에는 새 판이 안 들어가 다시 배정해야 한다. 한 번에 한 사람만 편집한다. 화면 이름은 한국어·영어가 섞여 있다 → `references/platform-overview.md`.
- **Activity Builder가 아니라 desmos.com 계산기 링크를 다른 플랫폼 활동에 붙이는 일이면** `references/graphing-calculator.md`부터 읽는다. 편집기·CL 절차는 필요 없다.
- **CL은 기억이 아니라 문서로.** 처음 쓰는 컴포넌트·싱크는 CL 공식 문서에서 확인한다. 문서에 없는 기능도 있으니(표의 `submitted`, `disableRowChanges` 등) 편집기 오른쪽 sink/source 목록과 lint로 확인한다.
  - 공식 문서 https://classroom.amplify.com/computation-layer/documentation?lang=ko 는 사용자가 보거나, 필요한 절만 **실제 브라우저로** 연다. JS로 그려지는 페이지라 웹 가져오기(WebFetch 등)로는 'Loading...'만 온다. 브라우저 도구가 없으면 cl-patterns.md·gotchas.md·desmos-activity-guide.md로 쓰고, 처음 쓰는 것은 사용자에게 문서의 그 절을 붙여 달라고 하거나 편집기의 자동 완성·lint로 확인해 달라고 한다.

## 1. 활동 유형 고르기

| 유형 | 언제 | 먼저 읽을 것 |
|---|---|---|
| 개념 수업 화면 (메모·그림·수식 답변·객관식) | 교사 진행과 함께 넘기는 수업 슬라이드형 | 아래 2~4절, editor-automation.md |
| 답을 써서 자동으로 채점하는 화면 (표·수식 답변) | 수, 식, 방정식, 부등식을 받을 때 | answer-checking.md(수 1절, 식 2절, 방정식·부등식 3절, 허용 오차 4절) → 안내는 feedback-timing.md 2·3·5절 → 대시보드는 component-recipes.md 5절 |
| **예상 → 해 보기 → 친구와 비교 → 혼자 설명** | 글만 읽고 쓰는 활동이 되지 않게 할 때. 새 활동의 구성안을 짜거나 후보를 고를 때 | predict-and-share.md, 갤러리면 challenge-creator.md도 |
| 성취수준을 가르는 끝 화면 | 배운 뒤 혼자 써서 어느 수준인지 볼 때, 교사 팁의 "볼 답·머무는 답" | level-screen.md |
| 연습·형성평가 (랜덤 문제, 표 채점, 새 예시) | 같은 유형을 여러 번 | escape-room.md(잠금만 빼고), cl-patterns.md |
| 방탈출 수행평가, 앞 화면을 맞혀야 열리는 화면 | 문항에 위계가 있을 때 | escape-room.md, design-principles.md(구조, 응답 방식, 역산·문제은행). 잠그는 코드만이면 desmos-activity-guide.md 7.6(`coverText`), 화면 안의 다음 물음만 열려면 feedback-timing.md 6절 |
| 계산기 활동 (액티비티 안) | 식 목록의 슬라이더와 ▶를 움직이며 관찰하고 물음에 답할 때, 3D 포함 | calculator-activity.md, 3D는 component-recipes.md '3D 그래프' |
| Class Gallery(옛 챌린지 크리에이터) | 학생이 문제를 내고 서로 풂. 한 문제의 여러 풀이를 견주거나, **학생이 글로 쓴 문제를 친구가 풀며 비평하고 검수할 때**(잘못 낸 문제가 과제가 됨) | challenge-creator.md ('먼저 고를 것: 두 가지 갤러리'부터) |
| **설명 → 친구의 첨삭 → 반박** | 이유를 쓰는 것이 핵심이라 글 칸만 남는 내용을 친구와 주고받게 할 때. 자동 채점 없이 토의로 이어짐 | explain-and-correct.md |
| 모아 보기 (aggregate) | 반 전체 답을 한 그래프에 | component-recipes.md 3절 '반 전체 모으기'·'반의 답이 적을 때', feedback-timing.md 4절 '반의 수'·7절(빠지는 값) |
| 그래프 조작 활동 (점·막대 끌기) | 탐구·발견 | editor-automation.md 3~4절, gotchas.md 1·8절 |
| 그림판·식 입력에 바로 반응하는 탐구 활동 | 학생이 그린 그림·쓴 규칙이나 식을 실행해 결과를 보여 줄 때 | component-recipes.md |
| 폴리패드 | 타일·도형 조작 | polypad.md, component-recipes.md 3절(값으로 채점) |
| 폴리그래프 | 짝과 예/아니오 질문으로 카드 찾기 | polygraph.md (16장 JSON 생성, 카드 계산기 제한과 그림 카드, 학생 진행, 대시보드 기록, 카드 설계·'쉬운 카드' 막기, 성찰 질문 기본 영어 → 한국어로 바꾸는 법) |
| 카드 정렬 | 한 낱말만 다른 상황이나 문장을 기준 카드로 가를 때 | card-sort.md, editor-automation.md 9절 |
| 활동 여럿을 나누어 만들기 | 하위 에이전트와 함께 여러 개를 만들고 검수·시험할 때 | many-activities.md |
| 그 밖의 컴포넌트 (그림판 등) | | desmos-activity-guide.md, CL 공식 문서 |
| 교과서·슬라이드 장면을 그림판 배경으로 (교과서 한 권 전체 등) | 학생이 교과서 장면 위에 직접 풀이 | textbook-scenes.md (화면 규칙·소문항 떼어 놓기·PDF 벡터 렌더링·일 나누기) |
| 계산기 링크 활동 (Activity Builder 밖) | 다른 학습 플랫폼 활동에 Desmos 그래핑·3D·행렬·공학용 계산기·기하학 도구 링크를 주고, 학생이 조작한 화면을 스크린샷으로 내게 할 때 | graphing-calculator.md (도구 고르기: 값만 구하면 공학용, 입력식 함정, 목록·난수·분포 함수, 미리 만든 2D·3D 그래프 저장·공유, 학습 안내 본보기, 스크린샷 채점 설계, 브라우저 시험) |

## 2. 설계 (사용자와 정할 것)
- 화면 목록(화면마다 무엇을 보고 무엇을 답하는지), 답 형태(정수·분수·식·글자·선택), 학생에게 정답 여부를 보여 줄지, 계산기 허용, 작업할 액티비티 링크.
- **학생에게 보이는 지문:** 의미 단위로 끊고 빈 줄로 띄운다(기호식 / 대상 / 묻는 말). 용어는 교과서 수준으로 정확하게 쓴다("세 변" 말고 "세 변의 길이"). 한 화면에 도형이 여럿이면 도형마다 다른 문자를 쓴다.
- 힌트·몸풀기 같은 장치는 사용자가 원할 때만 넣는다. 많이 붙일수록 좋은 게 아니다(화면이 길어지고 핵심이 흐려진다).
- **글로만 묻지 않는다.** 후보 목록 → 추리기 → 하나를 만들어 사용자가 만져 보게 한 뒤 넓힌다. 글만으로는 판단하기 어렵다.
- 활동에 붙는 것이 늘면 처음 보는 검수자(다른 에이전트)에게 "뺄 것만 찾아 달라"고 맡긴다. 새 기능은 제안하지 말라고 하고, 만들지 않는 편이 낫다는 답도 받는다. 후보를 찾는 에이전트에게는 '없으면 없음이 가장 좋은 답'이라고 적고, 임시 파일의 폴더를 나누게 한다(이름이 겹쳐 덮어쓴 일이 있다).
- 그림이 필요한 화면은 그래프로 그릴지(학생이 조작) 이미지로 넣을지(보기만) 정한다.

## 3. 만들기 — 방법 고르기
1. **화면 JSON paste (가장 빠름, 여러 장일 때):** 비슷한 화면 하나를(없으면 3번 방법으로 하나 만든 뒤) copy → JSON 고치기 → 원하는 화면 뒤에 차례로 paste. 메모·CL·그래프 상태·이미지 주소까지 한 번에 들어간다(editor-automation.md 1절).
2. **기존 화면 고치기:** CL은 "스크립트 열기" 버튼 순서로 열어 `getValue → 치환 → setValue`(editor-automation.md 2절), 그래프는 `setState`(같은 문서 3절), 그림은 캔버스 PNG 업로드(같은 문서 5절).
3. **처음부터 하나씩:** 팔레트로 컴포넌트 추가 → 이름 → CL(`scripts/editor_helpers.js`의 `__apply`) → 그래프 수식(진짜 클립보드 + Ctrl+V) → browser-automation.md. 그 문서의 "컴포넌트 8개" 구성은 방탈출·연습 화면용이니 활동에 필요한 컴포넌트만 추가한다.
- 방탈출·연습 화면의 CL은 `scripts/cl_screens.py` 생성기로 만든다(escape-room.md 3단계).
- **파이썬으로 만들 때:** `steps_builder.py`(화면)와 `parts.py`(예상하는 점, 반 모으기, 수만 받는 칸처럼 학생 화면에서 확인한 꼴)로 짜고 `check_build.py`로 점검한다. 부품에 있는 것은 새로 짜지 않는다. 물음 번호와 전체 안내의 자리는 `number_place.py`가 맞춘다(screen-layout.md 2절).
- 고친 결과는 작업 폴더에 남긴다(화면 JSON이나 화면별 코드 문서). 다음 수정의 기준이 된다.

## 4. 시험
- 차례: `check_build.py`(안에서 `check_steps.py`도 돌림)·`check_graphs.js` → 미리보기 → 발행한 판으로 새 세션(시작은 사용자) → 학생 화면에서 답 넣기(student-testing.md) → 대시보드. 고친 판은 다시 발행하고 새 세션을 열어야 보인다
- **시험용 JS는 `(() => { … })()` 안에 가둔다.** `window.B`를 덮어쓰면 정수는 되는데 `4/2`, `√4`가 잠긴다(활동의 흠이 아님). 이상하면 코드 없는 새 페이지에서 다시 본다(student-testing.md 먼저).
- 화면 JSON이 있으면 먼저 `scripts/check_steps.py`, 그래프가 있으면 `check_graphs.js`(계산기에 넣어 식 오류 찾기)를 돌린다. CL이 보내는 값이 비어서 나는 오류가 섞이고 그림판의 배경은 안 본다. 0건이어도 아래 시험은 한다.
- 자동 채점이 있으면 answer-checking.md 7절의 답(맞는 답의 여러 꼴, `3x`·`0x`·`y=3`·`1/0`, `sin2x·x`)을 모두 넣어 본다. 채점하지 않는 칸에도 `1/0`을 넣는다. 셈에서만 나온 흠은 고치기 전에 학생 화면에 먼저 넣어 본다(student-testing.md 6절).
- **발문은 활동을 모르는 사람에게 글만 뽑아 보이고, 첫 줄부터 읽는 순서로 한 번 더 보이고, 용어는 교과서와 지도서에서 세어 맞춘다**(wording-check.md). 발행한 뒤에는 코드만 받은 AI 학생에게 해 보게 한다(student-testing.md 8절 블라인드 테스트).
- 올린 뒤에는 파일과 같은지와 함께 편집기의 CL 경고가 0인지 본다(gotchas.md 4절). 깨진 제출 막기는 제출을 열어 둔다.
- **본 것만 확인했다고 적는다.** 같은 문장을 여러 활동에 쓰면 틀린 것도 함께 퍼진다 → 처음 쓸 때 직접 눌러 확인한다(student-testing.md 5절).
- 만들지 않은 쪽(다른 AI나 사람)에게 틀린 답으로 통과해 보라고 시키면 허점이 잘 드러난다.
- 교사 대시보드의 ✓/✕는 미리보기로 다 확인되지 않는다. 자동 채점이 있으면 수업 세션에서 본다(component-recipes.md 5절).
- 화면을 선택하고 [미리보기]로 직접 본다. 메모·그림 화면은 표시와 읽기 쉬움(글자·그림 크기, 줄바꿈), 조작 화면은 초기 상태와 조작 범위(끌기 막힘·스냅), 1366×610과 1024×768에서 첫 단추가 보이는지(학생용 크롬북은 낮고 느리다, screen-layout.md), 응답 화면은 형식 경고 → 오답 → 정답(✅ 표시), 잠금·새 예시·점수 화면이 있으면 그것까지.
- 그래프를 바꾼 뒤에는 페이지 새로고침 → 미리보기(미리보기가 학생 상태를 기억함). 지문에 값이 비어 보이면 거의 항상 변수 이름 예약어나 지원 안 되는 LaTeX다(gotchas.md 1·2절).
- 여러 학생이 필요한 활동(Class Gallery, 폴리그래프, aggregate)은 아래 "학생 여러 명 테스트".
- 끝으로 사용자에게 학생 계정으로 한 번 풀어 볼 것을 권한다(크롬북 등 실제 기기에서). 접근성도 본다: 미디어·카드의 대체 텍스트, 글자 30% 확대에서 깨지지 않는지(읽어 주기는 메모 컴포넌트만 읽는다 — 도움말).

## 학생 여러 명 테스트 ✅검증(학생 4명)
- **먼저 브라우저가 Amplify에서 로그아웃돼 있어야 한다.** 교사 계정으로 로그인된 브라우저는 학생 링크로 들어가도 교사 이름 학생 한 명이 된다. 로그아웃은 사용자 확인 후, 끝나면 다시 로그인을 부탁한다.
- 교사 계정에 로그인되지 않은 **별도 브라우저**(다른 크롬 프로필, 앱에 딸린 브라우저 등)를 쓸 수 있으면 로그아웃할 필요가 없다. 그 브라우저의 탭 여러 개로 학생을 만든다. 뒤에 깔린 탭은 화면 갱신이 늦으니 조작할 탭을 앞으로 가져온다.
- 수업 세션 시작은 **사용자가 한다**(계정에 수업 기록이 남는 일). "학생 로그인 필요"는 끄고, 학생 링크 `https://student.amplify.com/join/<코드>`를 받는다.
- 사용자가 학생용으로 다른 크롬 프로필을 열어 주면 `list_connected_browsers`로 새로 연결된 브라우저를 고르고 `select_browser`.
- **같은 프로필의 새 탭이라도 "로그인 없이 계속하기" + 서로 다른 닉네임이면 서로 다른 학생이 된다**(URL의 student id가 다름).
- 탭마다: 링크 이동 → **5~7초 기다린 뒤** "로그인 없이 계속하기" → 이름 칸 클릭 → 닉네임 → Enter. 로딩 전에 클릭하면 조용히 실패하므로 스크린샷으로 들어갔는지 확인한다.
- 끝나면 교사 대시보드에서 학생 수와 체크 표시로 확인한다. 테스트 중 코드를 고치면, 이미 제출된 응답은 예전 모습 그대로 남는다(새 모습은 새 세션이나 미리보기에서).

## 꼭 지킬 원칙과 이유
- **그래프가 계산, CL은 운반·화면 제어.** CL 문자열 계산은 깨지기 쉽고, 그래프는 무리수·리스트·정렬을 잘 다룬다. 단, 그래프의 값은 늦게 와서 누른 직후와 새로 고친 직후에 **반대 안내가 스친다** → 간단한 판정은 CL에서 바로, 그래프로 하면 되읽기와 값 기다림을 넣는다(feedback-timing.md). 학생의 식을 그래프로 보내 그 수로 단추를 잠그면 맞는 답이 앞 식의 이유로 잠길 수 있다(feedback-timing.md 3.1).
- **CL에는 산술 연산자가 없다.** `gS.number("a") + gS.number("b")`는 `Syntax Error: Unexpected token "+"`. 합·비율은 그래프에 `S=a+b+c`처럼 만들고 `gS.number("S")`로 읽는다 ✅검증. (문자열 비교 `cellContent(1,1) = ""`와 `numericValue("...")`는 동작한다.)
- 아래 세 가지(표 채점·정답 후 잠금·대기 타이머)는 **점수·잠금을 유지하는 평가·연습 화면**에 적용한다.
- **표 + [정답 확인] 행동 버튼(capture)으로 채점.** 표 자체 제출은 Reset 링크로 정답이 풀려 점수·잠금이 되돌아간다.
- **정답 후 새 예시·정답 확인 버튼 잠금.** 안 잠그면 문제가 바뀌며 점수가 사라진다.
- **새 예시 대기는 보이는 그래프의 ticker로.** `timeSincePress`는 화면을 옮기면 초기화되고, 숨긴 그래프의 ticker는 멈춘다.
- **잠금(방탈출)은 문항에 위계가 있을 때만.** 독립 문항이면 잠그지 않는다.
- **정답 여부를 보여 주기로 한 화면은 학생이 스스로 확인할 수 있게 한다.** `correct:`는 교사 대시보드에만 보인다 → 수식 답변은 `suffix`, 객관식은 `prompt`에 "✅ 정답이에요! / ❌ 다시 생각해 보세요"(editor-automation.md 6절).
- **보기만 하는 그림은 이미지로.** 그래프로 그린 그림은 창 크기에 따라 글자가 도형과 어긋난다. 교과서 꼴의 도형 그림은 '수능 도형 생성기'로 그려 PNG로 올리면 깔끔하다(references/figure-generator.md).
- **슬라이드 장면을 학생 화면으로 옮길 때:** 보기만 하는 장면은 미디어, 써넣는 장면은 그림판 배경. 그림판 배경은 편집기 UI로 올리면 1243×699로 줄어들었으니(검증 때) 글자를 크게 만든다(editor-automation.md 5절 '슬라이드 장면을 수십 장 넣기').
- **형식 오류는 경고만, 오답 처리하지 않음.** 입력 방법 때문에 감점되면 평가 취지에 어긋난다. 잠글 때는 이유가 늘 함께 보이게 한다.
- **안내를 글자 그대로 따라 하면 맞게 되는지** 틀린 답마다 해 본다.
- **수 칸은 `3x`를 3, `0x`를 0, `y=3`을 3으로 읽는다.** 막는 조건을 처음부터 넣되 맞는 답(`1/2`, `√8/2`)이 막히지 않는 것이 먼저다(answer-checking.md).
- **식 칸은 `sin2x·x`를 sin(2x·x)로 읽는다.** 답이 (함수)×(식)이면 맞는 답이 틀림이 된다(answer-checking.md 2.6).
- **`correct`는 지금 쓴 답이 맞는지만 본다.** `pressCount`를 더하지 않는다(점수를 지키는 평가 화면은 예외. component-recipes.md 5절).
- **평가에서 객관식·수식 입력란으로 식 전체 받기는 피한다.** 찍기와 입력 미숙 문제. 수업용이면 answer-checking.md 2·3절로 읽는다.

## Claude in Chrome 연결 메모
- Claude는 **자기 탭 그룹 안의 탭만** 다룬다. 사용자가 띄워 둔 탭은 못 쓰므로 편집 URL을 받아 자기 탭에서 연다. 같은 액티비티를 두 탭에서 동시에 편집하지 않게 안내한다.
- 확장이 다시 연결되면 탭 그룹이 새로 바뀌어 예전 탭 id가 무효가 된다("not in Claude's tab group"). `tabs_context_mcp(createIfEmpty: true)`로 새 그룹을 만들고 **바로** 이동한다.
- 브라우저가 여러 개 연결돼 있으면 `list_connected_browsers` → 사용자가 말한 브라우저를 `select_browser`. 편집용과 학생 테스트용을 오갈 때도 이걸로 바꾼다.
- 삭제·수업 시작은 하지 않는다. 발행은 사용자가 맡겼을 때만 한다(0절). 수업 중인 액티비티를 고치기 전에는 사용자에게 먼저 묻는다.
- 작업 탭이 화면 앞에 보여야 클립보드·입력이 동작한다. 그래프 수식을 클립보드로 넣으면 사용자 클립보드가 덮어써진다는 것을 미리 알린다.
- 연결된 브라우저가 없으면(`list_connected_browsers`가 빈 목록) 사용자에게 그 기기 크롬의 Claude 확장을 눌러 연결해 달라고 한다. Amplify 로그인이 안 된 브라우저면 로그인도 사용자가 한다.

## 참고 파일
1절 표에 적은 파일(textbook-scenes, graphing-calculator, challenge-creator, polypad, polygraph, escape-room, design-principles)은 거기서 본다.

| 파일 | 언제 읽나 |
|---|---|
| references/terms.md | 응답·활동 내려받기, 자동화, AI 분석, 판매, 끼워 넣기처럼 약관에 걸릴 수 있는 요구가 왔을 때: 요구별 판단, 조항 요약, 설명하는 법, Amplify에 묻는 법 |
| references/platform-overview.md | 배정·세션·대시보드 구조, 진행 도구, 편집기 제약, 한국어↔영어 화면 이름 |
| references/editor-automation.md | 화면 JSON copy/paste와 꼴(`script`·`alias`·메모 `doc`), `columnWidth`, `teacherTips`, 그래프 setState, 이미지 넣기(수십 장), 학생에게 정답 여부 보여 주기, 카드 정렬 |
| references/browser-automation.md | 컴포넌트를 하나씩 추가·입력하는 기본 절차, 타이머 티커, 미리보기, 내 활동을 JSON으로 직접 내려받는 안내 |
| references/gotchas.md | 무엇이든 이상할 때, 새 화면 설계 전: 증상으로 찾는 목록 |
| references/answer-checking.md | 답 칸을 만들거나 채점이 틀릴 때: 수·식·방정식·부등식 칸이 읽는 것과 막는 코드, 허용 오차와 셈 오차, `patterns`, 넣어 볼 답 |
| references/feedback-timing.md | 안내가 스치거나 남을 때: 누른 횟수 되읽기, 새로 고침, [제출], 식 칸이 앞 식의 이유로 잠길 때, 답을 고치면 다시 누르게 하기, 물음을 여는 조건, `capture` 늦음 |
| references/screen-layout.md | 잘림·겹침: 낮은 크롬북 화면, 표의 너비와 칸에 드는 글자(넘으면 Tab이 안 됨), 긴 식, 눈금과 이름표 |
| references/student-testing.md | 학생 화면에서 시험하기 전: 전역 이름, 가려진 창, 저장, 학생 셋의 역할, 활동을 모르는 AI 학생의 블라인드 테스트 |
| references/wording-check.md | 발문을 쓰거나 검수할 때: 화면마다 뜻이 정해지는가, 첫 줄부터 읽을 때 통하는 차례인가, 교과서·지도서의 용어와 표기, 수식 글꼴 |
| references/cl-patterns.md | 컴포넌트 역할, 그래프 판정 패턴, 그래프에서 고르고 [확인]으로 판정하기, spec 예시 |
| references/component-recipes.md | 그림판 실시간 변환, 학생 식·순서쌍·표 칸을 그래프로, 글 속 빈칸·고르기, 화면 갈라지기, 순서 놓기, 반 모으기(늦게 더해짐), 난수와 표본, 3D 그래프(이름, 칠, 보는 방향), 기하학 도구, 안 되거나 시험 안 한 명령 목록 |
| references/lesson-flow.md | 개념 수업 화면의 글과 순서에서 피할 것, 실생활 자료와 열린 물음, 그림판 액티비티에 컴포넌트 더하기 |
| references/calculator-activity.md | 식 목록·슬라이더·▶를 학생에게 보이는 그래프 화면: JSON, 식의 함정, 키패드에 가리는 높이, 관찰과 물음의 짜임, 학생 계산기 켜기 |
| references/example-ellipse-unit.md | 완성된 실제 단원(타원 3화면) 예시 |
| references/desmos-activity-guide.md | 컴포넌트 템플릿(7절), 화면 잠금(7.6), 브라우저 도구 없는 환경의 출력 형식 |
| references/figure-generator.md | 보기만 하는 도형 그림(교과서 꼴, 길이·직각·평행 표시)을 '수능 도형 생성기'로 그려 PNG로 받기 — 명세 JSON 문법 요점, 받는 법, 지킬 것(사이트 코드 로컬 실행 금지) |
| scripts/cl_screens.py | 방탈출·연습 화면 CL 생성기 |
| scripts/editor_helpers.js | 편집기 자동화 함수(`__apply`, `__openFor`, `__clickDone`, `__clipGraph` 등) |
| scripts/editor_batch.js | 화면의 단추와 붙여 넣기만으로 활동 만들기·견주기·바꾸기, 소개 글, 학생 계산기 켜기, 갤러리째 바꾸기, CL 경고 세기. 한 묶음은 2분 반 안쪽으로(editor-automation.md 5절) |
| scripts/parts.py | 학생 화면에서 확인한 부품: `고르는점`, `수직선`, `세기`·`쌓은점`, `모으기`·`시도모으기`·`묶기`·`펼치기`, `표본평균`, `그래프단추`, `수아님`·`수만`, `준비됨`, `여러개`, 짧은 식 `T()`, `소개글`, `마침` |
| scripts/number_place.py | 화면 JSON에서 전체 안내를 맨 위 메모로 빼고 (2), (3)을 물음의 맨 앞으로 옮김. (1)만의 상황인 화면은 번호로 알려 줌. `parts.마침`이 부름 |
| scripts/check_build.py | 올리기 전 점검. 티커의 `dt`, 빈칸이 되는 수식, 친구 답 칸의 자리, 움직이지 않고 눌리는 [정하기], 겹친 이름, 되풀이되는 예시 답변 |
| scripts/card_sort.py | 카드 정렬 JSON과 색 바탕 기준 카드 그림 만들기(card-sort.md) |
| scripts/confirm_button.py | 갤러리 풀기 화면의 [확인] 단추, 안내, 제출 막기. 처음 확인한 답을 남김(challenge-creator.md) |
| scripts/student_text.py | 화면 JSON에서 학생 글만 읽는 차례대로 줄 번호를 붙여 뽑기(검수용, 계산기의 메모와 갤러리 안까지) |
| scripts/term_count.py | 교과서·지도서 글에서 낱말을 세고 앞뒤 문장 보기 |
| scripts/math_letters.py | 보통 글꼴로 쓴 `x`좌표, 점 이름, 표 머리글을 수식 글꼴로 |
| scripts/list_height.py | 식 목록이 키패드 단추에 가리는 화면 찾기(어림) |
| scripts/letters3d.py | 3D의 보는 방향(`rotation`)과 선분으로 그린 점 이름(`letter`) |
| scripts/extract_activity.py | 사용자가 직접 내려받은 자기 활동의 JSON → 화면별 Markdown |
| scripts/polygraph_cards.js | 폴리그래프 카드 16장 넣기(도형만. 글자가 필요하면 polygraph.md의 그림 카드) |
| scripts/scenes.mjs · lines.mjs · find_subitems.mjs · thumb.mjs · serve_scenes.mjs | PDF 장면 렌더링(mupdf·pngjs), 글줄 좌표, 소문항 붙은 장면 찾기, 표지 썸네일, 로컬 파일 서버 |
| scripts/mkdoc.mjs | 짧은 표기(`**굵게**`, `` `LaTeX` ``, `[글](주소)`) → 메모 doc·교사 팁 문서 |
| scripts/steps_builder.py | 메모·그래프·표·버튼·답 칸·객관식·그림판·교사 팁이 든 화면 JSON을 파이썬으로 만들기(`step()`). 계산기 화면은 `calculator()`, Class Gallery는 `gallery()`. 편집기에 paste해 넣음 |
| scripts/check_steps.py · check_graphs.js | 만든 화면 JSON의 알려진 실수 찾기(`--ban`·`--tips`는 자기 규칙), 그래프 식을 데스모스 계산기에 넣어 오류 찾기 |
| scripts/answer_guards.py · feedback_timing.py | 답 칸을 막는 조건을 만드는 함수(괄호 없는 함수 뒤의 곱은 `function_product`), 스치는 안내를 막는 코드를 화면 JSON에 넣기(식 칸이 앞 식의 이유로 잠기는 것은 `slow_expression`) |
| scripts/find_loose_number_cells.py · find_exact_boundaries.py · find_long_math.py · find_covered_points.py · find_lagging_captures.py · find_squashed_graphs.py | `3x`·`0x`·`y=3`이 통과할 수 있는 칸, 여유 없이 비교한 경계, 잘리는 긴 식, 가려지는 점, 반 모으기에서 빠지는 값, 눌려 보이는 그래프 찾기(후보라 사람이 봄) |
| scripts/make_public_zip.sh | 공개 공유용 zip 만들기(`local/` 빼고, 개인 흔적 검사) |
| scripts/bmp_to_png.py · sfg_draw_snippet.js · sfg_raw2png.py | 한글 문서 그림 변환, 수능 도형 생성기 탭에서 그리기·SVG 받기 → PNG(figure-generator.md 3절) |
