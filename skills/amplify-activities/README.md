# 데스모스(Amplify) 액티비티 스킬 — 설치와 쓰는 법

Claude가 Amplify Classroom(구 데스모스 클래스룸) 액티비티를 설계하고, CL·그래프 수식을 만들어 편집기에 직접 넣고, 미리보기로 시험까지 하도록 돕는 스킬입니다. 수업 화면(메모·그림·답 입력), 연습·형성평가, 방탈출형 수행평가, Class Gallery(옛 챌린지 크리에이터), 폴리패드를 다룹니다. Desmos 계산기(2D·3D·행렬·공학용) 링크를 다른 학습 플랫폼의 활동에 붙여 학생이 조작한 화면을 스크린샷으로 내게 하는 방법(도구 고르기, 입력식 함정, 목록·난수·분포 함수, 미리 만든 2D·3D 그래프 저장·공유, 스크린샷 채점)도 들어 있습니다. 교과서 PDF 장면을 그림판 배경으로 잘라 교과서 한 권 전체를 액티비티로 만드는 방법도 있습니다. 실제 수업용 액티비티(방탈출형 수행평가, 화면 수십 장짜리 수업, Class Gallery·폴리그래프, 교과서 8권 약 400개, 컴포넌트 활동 약 340개)를 만들며 확인한 노하우를 담았습니다. 수학 교사가 아니어도, Amplify(데스모스) 액티비티를 만드는 누구나 쓸 수 있습니다.


> **주의:** Amplify 사용 정책(https://amplify.com/acceptable-use-policy/)은 스크립트로 자료를 모으는 것을 금지합니다. 이 스킬은 학생 응답이나 다른 사람의 활동을 스크립트로 받지 않고, 비공식 주소로 대량 작업을 하지 않습니다. 내 활동을 JSON으로 받는 일은 사용자가 직접 하도록 안내만 합니다. Claude in Chrome으로 편집기를 조작하는 것이 허용되는지는 Amplify에 확인하지 않았으니, 쓰기 전에 약관을 직접 확인해 주세요. 약관에 걸릴 수 있는 일을 부탁하면 Claude가 어느 조항 때문인지와 다른 방법을 설명합니다(`references/terms.md`).

## 설치

**claude.ai (웹·앱)**
1. 이 zip 파일을 풀지 말고 그대로 둡니다.
2. claude.ai → 설정 → 기능(Capabilities) → 스킬 → "스킬 업로드" → zip 선택.
3. 대화에서 "데스모스 액티비티 만들어 줘"처럼 말하면 스킬이 자동으로 쓰입니다.

**Claude Code (데스크톱 앱·터미널)**
- zip을 풀어 `amplify-activities` 폴더를 `~/.claude/skills/` 안에 넣습니다(Windows는 `C:\Users\<이름>\.claude\skills\`).

## 편집기에 직접 넣으려면

- 크롬 확장 **Claude in Chrome**을 설치하고, 그 크롬에서 Amplify에 로그인해 둡니다. Claude가 그 크롬의 새 탭에서 편집기를 엽니다.
- 확장이 없으면 Claude가 화면별 코드(CL, 그래프 수식)를 복사해 붙일 수 있게 내 줍니다.
- 작업 중에는 Claude 탭이 화면 앞에 보여야 하고, 클립보드가 덮어써질 수 있습니다.

## 지켜 두는 원칙

- 수업 세션 시작·발행·삭제는 Claude가 하지 않습니다(발행은 사용자가 분명히 맡기면 Claude가 점검 뒤 합니다). 진행 중인 수업의 액티비티를 고치기 전에는 먼저 묻습니다.
- 사용자가 손으로 고친 문구·코드는 통째로 덮어쓰지 않습니다.
- 화면 순서·배치 드래그는 잘 안 맞아서 사용자에게 맡깁니다(컬렉션 순서·섹션도 마찬가지).

## 들어 있는 것

- `SKILL.md` — 전체 흐름과 원칙(Claude가 먼저 읽음)
- `references/` — 약관 안내(`terms.md`), 편집기 자동화, 함정 목록, 방탈출·Class Gallery·폴리그래프·폴리패드 노하우, 식 목록과 슬라이더가 보이는 계산기 활동(`calculator-activity.md`), 계산기 링크 활동(`graphing-calculator.md`), 교과서 장면 대량 제작(`textbook-scenes.md`), 설명하고 친구가 고치는 활동(`explain-and-correct.md`), 컴포넌트별 CL 모음(`component-recipes.md`), 답 칸이 읽는 것과 막는 코드(`answer-checking.md`), 스치거나 남는 안내 고치기(`feedback-timing.md`), 낮은 크롬북 화면의 배치(`screen-layout.md`), 학생 화면에서 시험하기(`student-testing.md`), 개념 수업 화면에서 지킬 것(`lesson-flow.md`), 완성 예시. CL 공식 문서는 싣지 않습니다(https://classroom.amplify.com/computation-layer/documentation?lang=ko) 예상하고 해 보고 친구와 주고받는 활동 짜기(`predict-and-share.md`), 수준을 가르는 끝 화면(`level-screen.md`), 카드 정렬(`card-sort.md`), 활동 여럿을 나누어 만들기(`many-activities.md`)
- `scripts/` — CL 생성기, 편집기 도우미 함수, PDF 장면 렌더링(`scenes.mjs` 등, Node.js와 `npm i mupdf pngjs` 필요), 메모·교사 팁 문서 생성기(`mkdoc.mjs`), 화면 JSON 생성 함수(`steps_builder.py`), 활동 여러 개를 올리는 편집기 도우미(`editor_batch.js`), 3D의 점 이름(`letters3d.py`), 답 칸을 막는 조건(`answer_guards.py`)과 스치는 안내 막기(`feedback_timing.py`), 화면 JSON·그래프 식 점검(`check_steps.py`, `check_graphs.js`, `find_*.py`) 확인한 부품(`parts.py`), 물음 번호와 안내의 자리 맞추기(`number_place.py`)와 올리기 전 점검(`check_build.py`), 카드 정렬(`card_sort.py`)
- `local/`(있을 때만) — 이 스킬을 쓰는 사람의 개인 맥락(계정, 작업 폴더, 선호, 진행 중인 일). 공개판에는 들어가지 않습니다. 직접 쓰신다면 `local/README.md`를 만들어 Claude가 알아야 할 것을 적어 두세요.

Amplify 화면이 바뀌면 일부 자동화 방법이 안 맞을 수 있습니다. 이상하면 Claude에게 "미리보기로 확인해 줘"라고 하세요.
