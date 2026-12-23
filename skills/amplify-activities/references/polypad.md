# 폴리패드 컴포넌트 (2026-11-06 확인)

편집기에서 폴리패드 컴포넌트 인스턴스는 직접 잡히지 않는다. 대신 화면 JSON(editor-automation.md 1절)으로 읽고 고쳐서 paste한다.

- 컴포넌트 상태는 화면 JSON의 `...polypad.polypadState`(`options`, `tiles`). 확인한 사례(전체 화면)는 캔버스 800×600, 모눈 한 칸 50px. 도움말 기준 부분 화면은 혼자 있으면 4:3(16×12칸), 다른 컴포넌트와 같이 있으면 1:1(16×16칸)이고, 학생에게 타일 사이드바를 보이려면 전체 화면이어야 한다.
- 다각형 타일: `{name:'polygon', shape:'x y,x y,…'(중심 기준 px), x, y(중심), rot, color, zIndex}`.
  `custom-polygon`은 학생이 꼭짓점을 끌어 모양을 바꿀 수 있다 → 모양 고정은 `polygon`(편집기의 Lock vertices와 같음).
- 잠금: `locked:true, status:'locked', layer:'back'` (편집기 작성 모드 → ⋮ → 저작 → 상호 작용 "잠김", 층 "뒤").
- 전역 옵션: `resetState`(리셋 버튼), `noCopyPaste`, `noDeleting`, `noPinchPan`, `noMusic`, `noAudio`, `toolbar:'move,eraser'`(학생 도구는 선택만).
  학생 쪽 타일 버튼(자르기·크기 등)은 ⋮ → 활동 가시성 체크로 끄고, 결과는 `options.actionbar` 목록으로 저장된다.
- 편집 창 안의 드롭다운(층·상호 작용)은 클릭이 안 먹고 클릭 → 화살표 키 → Enter로 바뀐다.
- 폴리패드에서 바로 배정할 수도 있는데, 배정한 뒤 원본 폴리패드를 고쳐도 배정본에는 반영되지 않는다(도움말).
- 형식이 궁금하면 `window.Polypad.create`로 보이지 않는 판을 만들어 `serialize()`로 본다.

## CL에서 값 읽기 ✅검증 (2026-12-22, 미리보기)
- 타일의 `exports`로 값을 내보내고 CL에서 `<컴포넌트 이름>.value("<이름>")`으로 읽는다
- 빈칸 타일 예: `{name:'question-blank', mode:'question', solution:'MzU=', submitted:'', autoCheck:false, showMark:false, exports:[{name:'c1', fn:'correct', value:false}], …}` → `pp7.value("c1")`
- `solution`은 정답을 base64로 적은 것(35 → `MzU=`)
- `fn:"correct"`만 시험했다. 다른 `fn`은 시험하고 쓴다
