---
name: "amplify-activities"
description: "Desmos Activity Builder(Amplify Classroom) 액티비티를 설계하고, Computation Layer(CL)와 그래프 수식을 작성해 Claude in Chrome으로 편집기에 직접 넣고 미리보기·학생 여러 명 테스트까지 하는 스킬. 개념 수업용 화면(메모·그림·수식 답변·객관식), 연습·형성평가, 방탈출형 수행평가(앞 화면을 맞혀야 다음 화면, 랜덤 문제/문제은행, 표 채점, 새 예시 버튼, 점수 화면), Class Gallery(옛 챌린지 크리에이터), 폴리그래프, aggregate 모아 보기, 폴리패드, 그래프 드래그 활동과 배정·세션·교사 대시보드 같은 플랫폼 구조를 다룬다. 화면을 JSON으로 통째로 복사·붙여넣기, 그래프 setState, 캔버스로 그린 그림 업로드, 학생에게 정답 여부 보여 주기 같은 편집기 자동화 노하우가 들어 있다. Desmos 계산기(2D·3D·행렬·공학용) 링크로 학생이 조작해 스크린샷을 내는 활동도 다룬다. 사용자가 데스모스·Desmos·Amplify·액티비티 빌더·CL·Computation Layer·방탈출 수행평가·랜덤 문제·정답 판정 CL·챌린지 크리에이터·Class Gallery·폴리그래프·폴리패드·교사 대시보드를 언급하거나, 데스모스 액티비티 링크(classroom.amplify.com, teacher.desmos.com)를 주거나, 문항(한글/PDF/이미지)을 데스모스 활동으로 바꿔 달라고 하면 반드시 이 스킬을 사용한다. CL 코드 한 조각만 물어봐도 함정 목록(references/gotchas.md)이 필요하므로 사용한다. Use for any Desmos/Amplify Classroom Activity Builder task: designing screens, writing Computation Layer, automating the editor with Claude in Chrome, Class Gallery, Polygraph, and testing with multiple students."
---

# Amplify(데스모스) 액티비티 만들기

사용자의 Amplify 계정에 있는 액티비티를 설계하고, CL·그래프·그림을 넣고, 직접 풀어 보며 검증한다.
실제 수업용 액티비티(방탈출형 수행평가, 화면 수십 장짜리 수업 액티비티, Class Gallery·폴리그래프 등)를 만들며 확인한 것과 Amplify 도움말 센터를 정리한 것을 함께 담았다. ✅검증 표시는 미리보기나 학생 화면에서 직접 확인한 것이고, "도움말" 표시는 공식 설명만 본 것.


**공식 기능이 아닌 부분:** 그림 올리기(`/s3/uploadDataUrl`), 액티비티 내보내기(`GET /activity/<id>`), 대량 처리 API(references/bulk-api.md: 만들기·저장·발행·공유·컬렉션)는 편집기가 속으로 쓰는 주소를 로그인한 사용자 계정으로 부르는 것이다. 사이트가 바뀌면 깨질 수 있고, Amplify 이용약관 안에서 사용자 자기 계정·자기 자료에만 쓴다.

## 0. 먼저 확인
- **사용자 맥락은 `local/`에서:** 이 스킬 폴더에 `local/`이 있으면 먼저 `local/README.md`를 읽는다. 사용자의 계정·학교·사람 이름·작업 폴더·선호·액티비티 ID·진행 중인 일 같은 **개인 맥락은 `local/`에만** 있고, `SKILL.md`·`README.md`·`references/`·`scripts/`는 누구나 쓰는 일반 내용만 담는다(검증 시점처럼 다른 사용자에게도 쓸모 있는 날짜는 괜찮다). 새 노하우를 넣을 때도 일반화할 수 있는 것은 references/에, 특정 사용자·수업에 매인 것은 local/에 나눠 적는다. 공개판(zip)은 `scripts/make_public_zip.sh`로 만들며 local/을 뺀다.
- **권한:** 수업 세션 시작·발행·삭제는 사용자가 한다. Claude는 자기가 실수로 만든 컴포넌트·임시 화면만 지운다(사용자가 화면 교체를 요청한 경우에는 백업 후 옛 화면을 지운다 — editor-automation.md 5절). **진행 중인 세션의 액티비티를 고치기 전에는 먼저 묻는다.** 사용자가 손으로 고친 문구·CL은 덮어쓰지 않고 필요한 부분만 바꾼다.
- **드래그(화면 순서·컴포넌트 배치)는 사용자에게 맡긴다.** 자동 드래그는 잘 안 맞는다. 순서는 가능하면 paste 위치로 해결한다. 컬렉션의 순서·섹션은 드래그 대신 API로 한 번에 정리한다(bulk-api.md 5절).
- **발행을 사용자가 맡기면**("발행 마음껏 해" 같은 분명한 말) Claude가 미리보기·발행본 점검 뒤 발행한다. 그래도 이미 수업에 배정한 액티비티를 고치기 전에는 묻는다.
- **도구:** Claude in Chrome이 있으면 편집기에 직접 넣는다(아래 "Claude in Chrome 연결 메모"). 없으면(Claude.ai 등) 화면별 코드(CL, 그래프 수식, 표 머리글, 컴포넌트 순서와 이름)를 복사해 붙일 코드 블록으로 내고 입력 방법(desmos-activity-guide.md 9절)을 안내한다. `scripts/`를 실행할 수 없으면 템플릿은 desmos-activity-guide.md 7절에서 가져온다.
- **플랫폼 구조를 먼저 안다.** 발행해야 새 판이 되고, 이미 배정한 세션에는 새 판이 안 들어가 다시 배정해야 한다. 한 번에 한 사람만 편집한다. 화면 이름은 한국어·영어가 섞여 있다 → `references/platform-overview.md`.
- **Activity Builder가 아니라 desmos.com 계산기 링크를 다른 플랫폼 활동에 붙이는 일이면** `references/graphing-calculator.md`부터 읽는다. 편집기·CL 절차는 필요 없다.
- **CL은 기억이 아니라 문서로.** 처음 쓰는 컴포넌트·싱크는 `references/cl_manual.txt`에서 그 절(한국어 이름도 됨)을 grep한다(파일이 없으면 80줄 아래 원본 링크). 문서에 없는 기능도 있으니 편집기 오른쪽 sink/source 목록과 lint로 확인한다.

## 1. 활동 유형 고르기

| 유형 | 언제 | 먼저 읽을 것 |
|---|---|---|
| 개념 수업 화면 (메모·그림·수식 답변·객관식) | 교사 진행과 함께 넘기는 수업 슬라이드형 | 아래 2~4절, editor-automation.md |
| 연습·형성평가 (랜덤 문제, 표 채점, 새 예시) | 같은 유형을 여러 번 | escape-room.md(잠금만 빼고), cl-patterns.md |
| 방탈출 수행평가 | 문항에 위계가 있고 점수가 필요 | escape-room.md, design-principles.md |
| Class Gallery(옛 챌린지 크리에이터) | 학생이 문제를 내고 서로 풂 | challenge-creator.md |
| 모아 보기 (aggregate) | 반 전체 답을 한 그래프에 | challenge-creator.md 끝 예시, cl_manual(aggregate) |
| 그래프 조작 활동 (점·막대 끌기) | 탐구·발견 | editor-automation.md 3~4절, gotchas.md 1·8절 |
| 그림판·식 입력에 바로 반응하는 탐구 활동 | 학생이 그린 그림·쓴 규칙이나 식을 실행해 결과를 보여 줄 때 | component-recipes.md, feedback-grading.md |
| 폴리패드 | 타일·도형 조작 | polypad.md, component-recipes.md 3절(값으로 채점) |
| 폴리그래프 | 짝과 예/아니오 질문으로 카드 찾기 | polygraph.md (16장 JSON 생성, 카드 계산기 제한과 그림 카드, 학생 진행, 대시보드 기록, 카드 설계·'쉬운 카드' 막기, 성찰 질문 기본 영어 → 한국어로 바꾸는 법) |
| 그 밖의 컴포넌트 (카드 정렬, 그림판 등) | | desmos-activity-guide.md, cl_manual |
| 교과서·슬라이드 장면을 그림판 배경으로 (교과서 한 권 전체 등) | 학생이 교과서 장면 위에 직접 풀이 | textbook-scenes.md (화면 규칙·소문항 떼어 놓기·PDF 벡터 렌더링·일 나누기), bulk-api.md |
| 액티비티·컬렉션 수십~수백 개 만들기·고치기·공유 바꾸기 | 편집기 클릭으로는 너무 많을 때 | bulk-api.md (대기열 만들기·화면 갈아 끼우기·발행본 점검·링크 공유·컬렉션 섹션) |
| 계산기 링크 활동 (Activity Builder 밖) | 다른 학습 플랫폼 활동에 Desmos 그래핑·3D·행렬·공학용 계산기·기하학 도구 링크를 주고, 학생이 조작한 화면을 스크린샷으로 내게 할 때 | graphing-calculator.md (도구 고르기, 입력식 함정, 목록·난수·분포 함수, 미리 만든 2D·3D 그래프 저장·공유, 학습 안내 본보기, 스크린샷 채점 설계, 브라우저 시험) |

## 2. 설계 (사용자와 정할 것)
- 화면 목록(화면마다 무엇을 보고 무엇을 답하는지), 답 형태(정수·분수·식·글자·선택), 학생에게 정답 여부를 보여 줄지, 계산기 허용, 작업할 액티비티 링크.
- **학생에게 보이는 지문:** 의미 단위로 끊고 빈 줄로 띄운다(기호식 / 대상 / 묻는 말). 용어는 교과서 수준으로 정확하게 쓴다("세 변" 말고 "세 변의 길이"). 한 화면에 도형이 여럿이면 도형마다 다른 문자를 쓴다.
- 힌트·몸풀기 같은 장치는 사용자가 원할 때만 넣는다. 많이 붙일수록 좋은 게 아니다(화면이 길어지고 핵심이 흐려진다).
- 그림이 필요한 화면은 그래프로 그릴지(학생이 조작) 이미지로 넣을지(보기만) 정한다.

## 3. 만들기 — 방법 고르기
1. **화면 JSON paste (가장 빠름, 여러 장일 때):** 비슷한 화면 하나를(없으면 3번 방법으로 하나 만든 뒤) copy → JSON 고치기 → 원하는 화면 뒤에 차례로 paste. 메모·CL·그래프 상태·이미지 주소까지 한 번에 들어간다(editor-automation.md 1절).
2. **기존 화면 고치기:** CL은 "스크립트 열기" 버튼 순서로 열어 `getValue → 치환 → setValue`(editor-automation.md 2절), 그래프는 `setState`(같은 문서 3절), 그림은 캔버스 PNG 업로드(같은 문서 5절).
3. **처음부터 하나씩:** 팔레트로 컴포넌트 추가 → 이름 → CL(`scripts/editor_helpers.js`의 `__apply`) → 그래프 수식(진짜 클립보드 + Ctrl+V) → browser-automation.md. 그 문서의 "컴포넌트 8개" 구성은 방탈출·연습 화면용이니 활동에 필요한 컴포넌트만 추가한다.
- 방탈출·연습 화면의 CL은 `scripts/cl_screens.py` 생성기로 만든다(escape-room.md 3단계).
- 고친 결과는 작업 폴더에 남긴다(화면 JSON이나 화면별 코드 문서). 다음 수정의 기준이 된다.

## 4. 시험
- 화면 JSON이 있으면 먼저 `scripts/check_steps.py`, 그래프가 있으면 `check_graphs.js`(계산기에 넣어 식 오류 찾기)를 돌린다. 0건이어도 아래 시험은 한다.
- 자동 채점이 있으면 feedback-grading.md 3절의 허점을 대조하고, 끝의 '만든 뒤 넣어 볼 답'을 모두 넣어 본다. 만들지 않은 쪽(다른 AI나 사람)에게 틀린 답으로 통과해 보라고 시키면 허점이 잘 드러난다.
- 교사 대시보드의 ✓/✕는 미리보기로 다 확인되지 않는다. 자동 채점이 있으면 수업 세션에서 본다(component-recipes.md 5절).
- 화면을 선택하고 [미리보기]로 직접 본다. 메모·그림 화면은 표시와 읽기 쉬움(글자·그림 크기, 줄바꿈), 조작 화면은 초기 상태와 조작 범위(끌기 막힘·스냅), 응답 화면은 형식 경고 → 오답 → 정답(✅ 표시), 잠금·새 예시·점수 화면이 있으면 그것까지.
- 그래프를 바꾼 뒤에는 페이지 새로고침 → 미리보기(미리보기가 학생 상태를 기억함).
- 지문에 값이 비어 보이면 거의 항상 변수 이름 예약어나 지원 안 되는 LaTeX다(gotchas.md 1·2절).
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
- **그래프가 계산, CL은 운반·화면 제어.** CL 문자열 계산은 깨지기 쉽고, 그래프는 무리수·리스트·정렬을 정확히 다룬다.
- **CL에는 산술 연산자가 없다.** `gS.number("a") + gS.number("b")`는 `Syntax Error: Unexpected token "+"`. 합·비율은 그래프에 `S=a+b+c`처럼 만들고 `gS.number("S")`로 읽는다 ✅검증. (문자열 비교 `cellContent(1,1) = ""`와 `numericValue("...")`는 동작한다.)
- 아래 세 가지(표 채점·정답 후 잠금·대기 타이머)는 **점수·잠금을 유지하는 평가·연습 화면**에 적용한다.
- **표 + [정답 확인] 행동 버튼(capture)으로 채점.** 표 자체 제출은 Reset 링크로 정답이 풀려 점수·잠금이 되돌아간다.
- **정답 후 새 예시·정답 확인 버튼 잠금.** 안 잠그면 문제가 바뀌며 점수가 사라진다.
- **새 예시 대기는 보이는 그래프의 ticker로.** `timeSincePress`는 화면을 옮기면 초기화되고, 숨긴 그래프의 ticker는 멈춘다.
- **잠금(방탈출)은 문항에 위계가 있을 때만.** 독립 문항이면 잠그지 않는다.
- **정답 여부를 보여 주기로 한 화면은 학생이 스스로 확인할 수 있게 한다.** `correct:`는 교사 대시보드에만 보인다 → 수식 답변은 `suffix`, 객관식은 `prompt`에 "✅ 정답이에요! / ❌ 다시 생각해 보세요"(editor-automation.md 6절).
- **보기만 하는 그림은 이미지로.** 그래프로 그린 그림은 창 크기에 따라 글자가 도형과 어긋난다. 교과서 꼴의 도형 그림은 '수능 도형 생성기'로 그려 PNG로 올리면 깔끔하다(references/figure-generator.md).
- **슬라이드 장면을 학생 화면으로 옮길 때:** 보기만 하는 장면은 미디어, 써넣는 장면은 그림판 배경. 그림판 배경은 편집기 UI로 올리면 1243×699로 줄어들었으니(검증 때) 업로드 API(`/s3/uploadDataUrl`)로 원본 해상도를 올린다(editor-automation.md 5절 '슬라이드 장면을 원본 해상도로').
- **형식 오류는 경고만, 오답 처리하지 않음.** 입력 방법 때문에 감점되면 평가 취지에 어긋난다.
- **객관식·수식 입력란으로 식 전체 받기는 피한다.** 찍기와 입력 미숙 문제.
- **CL은 기억이 아니라 문서로 확인.** `references/cl_manual.txt`(CL 공식 문서 모음, 4,400줄)를 grep한다. 이 파일이 없으면(공개판에는 저작권 때문에 넣지 않음) 원본 https://classroom.amplify.com/computation-layer/documentation?lang=ko 을 브라우저로 열어 확인한다.
  단, 이 문서에 없는 기능도 있다(표의 `submitted`, `disableRowChanges` 등). 편집기 오른쪽 sink/source 목록과 lint로 확인한다.
  **원본은 실제 브라우저로만 읽힌다.** 문서 페이지가 열린 뒤 JS로 그려져서 웹 가져오기(WebFetch 등)로는 'Loading...' 한 줄만 온다(2026-12-07 확인). Claude in Chrome·앱 안 브라우저처럼 페이지를 실제로 띄우는 도구로 연다. 브라우저 도구가 없으면 cl-patterns.md·gotchas.md·desmos-activity-guide.md로 쓰고, 처음 쓰는 sink/source는 사용자에게 공식 문서의 그 컴포넌트 절을 복사해 붙여 달라고 하거나, 편집기에 넣은 뒤 자동 완성·lint로 확인해 달라고 한다.

## Claude in Chrome 연결 메모
- Claude는 **자기 탭 그룹 안의 탭만** 다룬다. 사용자가 띄워 둔 탭은 못 쓰므로 편집 URL을 받아 자기 탭에서 연다. 같은 액티비티를 두 탭에서 동시에 편집하지 않게 안내한다.
- 확장이 다시 연결되면 탭 그룹이 새로 바뀌어 예전 탭 id가 무효가 된다("not in Claude's tab group"). `tabs_context_mcp(createIfEmpty: true)`로 새 그룹을 만들고 **바로** 이동한다.
- 브라우저가 여러 개 연결돼 있으면 `list_connected_browsers` → 사용자가 말한 브라우저를 `select_browser`. 편집용과 학생 테스트용을 오갈 때도 이걸로 바꾼다.
- 발행·삭제·수업 시작은 하지 않는다. 수업 중인 액티비티를 고치기 전에는 사용자에게 먼저 묻는다.
- 작업 탭이 화면 앞에 보여야 클립보드·입력이 동작한다. 그래프 수식을 클립보드로 넣으면 사용자 클립보드가 덮어써진다는 것을 미리 알린다.
- 연결된 브라우저가 없으면(`list_connected_browsers`가 빈 목록) 사용자에게 그 기기 크롬의 Claude 확장을 눌러 연결해 달라고 한다. Amplify 로그인이 안 된 브라우저면 로그인도 사용자가 한다.

## 참고 파일
| 파일 | 언제 읽나 |
|---|---|
| references/bulk-api.md | 액티비티·컬렉션을 많이 만들거나 고칠 때: `/activity/new`·save(editToken 잡기)·publish, 화면 통째로 갈아 끼우기, 편집기 닫을 때의 늦은 저장(4초 대기), 로컬 파일 서버 업로드, 발행본 점검, 링크 공유(컬렉션만 공개로는 안 열림), 컬렉션 new/update·섹션 |
| references/textbook-scenes.md | 교과서 PDF 장면을 그림판 배경 화면으로 대량 제작: 화면 규칙(제목 없음, 소문항 2개 떼어 놓기, 예제 두 화면), scenes.json 꼴(stack/row/split, noimg), 좌표 잡기, 하위 에이전트로 나누기, 일괄 점검 |
| references/platform-overview.md | 교사 홈·배정·세션·대시보드 구조, 진행 도구, 편집기 제약, 한국어↔영어 화면 이름 |
| references/editor-automation.md | 화면 JSON copy/paste·컴포넌트 JSON 꼴(`script`·`alias`·메모 `doc`의 `strong`·`mq`·`link`), 두 단 폭 `columnWidth`, 교사용 팁 `teacherTips`, 이름 없는 컴포넌트 CL 열기, 그래프 setState, 이미지 업로드·원본 해상도 업로드 API, 장면 수십 장 넣기, 학생 정답 피드백 |
| references/browser-automation.md | 컴포넌트를 하나씩 추가·입력하는 기본 절차, 타이머 티커, 미리보기 |
| references/gotchas.md | 무엇이든 이상할 때, 새 화면 설계 전, 채점하는 칸을 만들 때(3절 수를 받는 칸, 4절 `resetOnChange`, 8절 그래프 식) |
| references/graphing-calculator.md | desmos.com 계산기(2D·3D·행렬·공학용·기하학 도구)를 링크로 다른 플랫폼 활동에 붙일 때: 값만 구하면 공학용 계산기, 학생에게 줄 입력식 쓰는 법(한 글자씩 치기와 붙여 넣기 차이, `x=k` 슬라이더 순서), 목록·난수·분포 함수와 ⤨ 다시 뽑기, 슬라이더·점 좌표·3D 화면, 미리 만든 그래프(`Calc.setState`, 폴더·제한·보기 각도, 고정 모집단, 저장 단추가 꺼질 때, 저장·공유 링크), 학습 안내 문구, 스크린샷 답안 채점, 브라우저로 미리 시험하기 |
| references/challenge-creator.md | Class Gallery(옛 챌린지 크리에이터)·aggregate 모아 보기 |
| references/polypad.md | 폴리패드 |
| references/polygraph.md | 폴리그래프 |
| references/escape-room.md | 방탈출·연습 화면 작업 흐름(요구사항 → 랜덤 설계 → CL 생성 → 입력 → 테스트) |
| references/design-principles.md | 방탈출 구조, 응답 방식, 역산·문제은행 설계 |
| references/cl-patterns.md | 컴포넌트 역할, 그래프 판정 패턴, 그래프에서 고르고 [확인]으로 판정하기, spec 예시, 개념 탐구 화면 패턴(숫자 판정·제출 뒤 3단계 피드백·모범 문장 드러내기·CL만으로 점수 화면·그래프 미션 판정·식 판정) |
| references/component-recipes.md | 그림판 실시간 변환, 학생 식·순서쌍·표 칸을 그래프로, 글 속 빈칸·고르기, 화면 갈라지기, 순서 놓기, 반 모으기, 3D 그래프의 CL과 JSON(미리보기 확인), 안 되거나 시험 안 한 명령 목록 |
| references/feedback-grading.md | 정답 판정·피드백을 설계할 때와 만든 뒤 점검할 때: 답을 실행해 보여 주기, 도움의 크기, 채점 허점과 고치는 법, 넣어 볼 답 |
| references/lesson-flow.md | 개념 수업 한 차시 화면 틀(예상 → 탐색 → 개념화 → 적용 → 채점 → 성찰), 친구 응답 켜고 끄는 원칙, 피할 것, 그림판 액티비티에 컴포넌트 더하기 |
| references/graph-panel.md | 그래프 안 조작 패널(흰 사각형 + 숨긴 슬라이더 + 끌기 손잡이 좌표식), 탭·스위치·난수 seed·투명 이미지 손잡이, 3D 투영·화살표·분포·급수 그리기 |
| references/example-ellipse-unit.md | 완성된 실제 단원(타원 3화면) 예시 |
| references/desmos-activity-guide.md | 컴포넌트 템플릿, 브라우저 도구 없는 환경의 출력 형식 |
| references/figure-generator.md | 보기만 하는 도형 그림(교과서 꼴, 길이·직각·평행 표시)을 '수능 도형 생성기'로 그려 PNG로 받기 — 명세 JSON 문법 요점, 받는 법, 지킬 것(사이트 코드 로컬 실행 금지) |
| references/cl_manual.txt | CL sink/source 확인 (grep으로 필요한 부분만). 원본: https://classroom.amplify.com/computation-layer/documentation?lang=ko |
| scripts/cl_screens.py | 방탈출·연습 화면 CL 생성기 |
| scripts/editor_helpers.js | 편집기 자동화 함수(`__apply`, `__openFor`, `__clickDone`, `__clipGraph` 등) |
| scripts/extract_activity.py | 액티비티 JSON → 화면별 Markdown |
| scripts/polygraph_cards.js | 폴리그래프 카드 16장 생성·붙여넣기(도형만) |
| scripts/polygraph_image_cards.js | 폴리그래프 카드 16장을 그림(PNG) 카드로 넣기(글자가 필요한 카드) |
| scripts/amplify_page.js · amplify_queue.js | 그림판 장면 화면 만들기·붙이기(`__mkScreen`, `__pasteRange`, `__uploadLocal`), 대기열(`__qrun`)·공유 바꾸기(`__srun`) |
| scripts/scenes.mjs · lines.mjs · find_subitems.mjs · thumb.mjs · serve_scenes.mjs | PDF 장면 렌더링(mupdf·pngjs), 글줄 좌표, 소문항 붙은 장면 찾기, 표지 썸네일, 로컬 파일 서버 |
| scripts/mkdoc.mjs | 짧은 표기(`**굵게**`, `` `LaTeX` ``, `[글](주소)`) → 메모 doc·교사 팁 문서 |
| scripts/steps_builder.py · make_activity.js | 메모·그래프·표·버튼·답 칸·객관식·그림판·교사 팁이 든 화면 JSON을 파이썬으로 만들고(`step()`), 편집기 탭에서 `__make(파일, 제목, id, 공유)`로 저장·발행 |
| scripts/check_steps.py · check_graphs.js | 만든 화면 JSON의 알려진 실수 찾기(`--ban`·`--tips`는 자기 규칙), 그래프 식을 데스모스 계산기에 넣어 오류 찾기 |
| scripts/find_loose_number_cells.py · find_covered_points.py · find_lagging_captures.py · find_squashed_graphs.py | `26x`가 26으로 통과할 수 있는 칸, 흰 동그라미에 가려질 수 있는 점, 반 모으기에서 빠질 수 있는 값, 눌려 보이는 그래프 찾기(후보라 사람이 봄) |
| scripts/make_public_zip.sh | 공개 공유용 zip 만들기(`local/` 빼고, 개인 흔적 검사) |
| scripts/bmp_to_png.py | 한글 문서 그림 변환 |
| scripts/sfg_draw_snippet.js · sfg_raw2png.py | 수능 도형 생성기 탭에서 그리기·SVG 받기 → PNG(figure-generator.md 3절) |
