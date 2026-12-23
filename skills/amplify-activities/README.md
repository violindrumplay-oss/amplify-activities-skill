# 데스모스(Amplify) 액티비티 스킬 — 설치와 쓰는 법

Claude가 Amplify Classroom(구 데스모스 클래스룸) 액티비티를 설계하고, CL·그래프 수식을 만들어 편집기에 직접 넣고, 미리보기로 시험까지 하도록 돕는 스킬입니다. 수업 화면(메모·그림·답 입력), 연습·형성평가, 방탈출형 수행평가, Class Gallery(옛 챌린지 크리에이터), 폴리패드를 다룹니다. Desmos 계산기(2D·3D·행렬·공학용) 링크를 다른 학습 플랫폼의 활동에 붙여 학생이 조작한 화면을 스크린샷으로 내게 하는 방법(도구 고르기, 입력식 함정, 목록·난수·분포 함수, 미리 만든 2D·3D 그래프 저장·공유, 스크린샷 채점)도 들어 있습니다. 교과서 PDF 장면을 그림판 배경으로 잘라 교과서 한 권 전체를 액티비티로 만드는 방법과, 액티비티·컬렉션 수백 개를 한꺼번에 만들고 고치고 공유하는 방법도 있습니다. 실제 수업용 액티비티(방탈출형 수행평가, 화면 수십 장짜리 수업, Class Gallery·폴리그래프, 교과서 8권 약 400개)를 만들며 확인한 노하우를 담았습니다. 수학 교사가 아니어도, Amplify(데스모스) 액티비티를 만드는 누구나 쓸 수 있습니다.


> **주의:** 편집기 자동화 일부(그림 올리기 `/s3/uploadDataUrl`, 액티비티 내보내기 `GET /activity/<id>`, 액티비티·컬렉션 대량 처리 `references/bulk-api.md`)는 공식 API가 아니라 편집기가 속으로 쓰는 주소를 로그인한 자기 계정으로 부르는 방식입니다. Amplify가 사이트를 바꾸면 깨질 수 있고, Amplify 이용약관 안에서 자기 계정·자기 자료에만 쓰세요.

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
- 화면 순서·배치 드래그는 잘 안 맞아서 사용자에게 맡깁니다(컬렉션 순서·섹션은 API로 정리).

## 들어 있는 것

- `SKILL.md` — 전체 흐름과 원칙(Claude가 먼저 읽음)
- `references/` — 편집기 자동화, 함정 목록, 방탈출·Class Gallery·폴리그래프·폴리패드 노하우, 계산기 링크 활동(`graphing-calculator.md`), 교과서 장면 대량 제작(`textbook-scenes.md`), 대량 처리 API(`bulk-api.md`), 컴포넌트별 CL 모음(`component-recipes.md`), 피드백·채점 설계(`feedback-grading.md`), 개념 수업 화면 틀(`lesson-flow.md`), 그래프 안 조작 패널(`graph-panel.md`), 완성 예시, CL 공식 문서는 공개판에 사본이 없음(원본 https://classroom.amplify.com/computation-layer/documentation?lang=ko)
- `scripts/` — CL 생성기, 편집기 도우미 함수, 대기열(`amplify_queue.js`), PDF 장면 렌더링(`scenes.mjs` 등, Node.js와 `npm i mupdf pngjs` 필요), 메모·교사 팁 문서 생성기(`mkdoc.mjs`), 화면 JSON 생성 함수(`steps_builder.py`)와 올리기(`make_activity.js`), 화면 JSON·그래프 식 점검(`check_steps.py`, `check_graphs.js`, `find_*.py`)
- `local/`(있을 때만) — 이 스킬을 쓰는 사람의 개인 맥락(계정, 작업 폴더, 선호, 진행 중인 일). 공개판에는 들어가지 않습니다. 직접 쓰신다면 `local/README.md`를 만들어 Claude가 알아야 할 것을 적어 두세요.

Amplify 화면이 바뀌면 일부 자동화 방법이 안 맞을 수 있습니다. 이상하면 Claude에게 "미리보기로 확인해 줘"라고 하세요.
