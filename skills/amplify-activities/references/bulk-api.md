# 액티비티·컬렉션 대량 처리 (편집기가 속으로 쓰는 API) ✅검증 2026-12-07

액티비티 수십~수백 개를 만들거나, 화면을 통째로 바꾸거나, 공유 설정·컬렉션을 한꺼번에 정리할 때 쓴다. 이 방법으로 교과서 8권, 액티비티 약 400개를 만들었다. 같은 방법으로 고쳐 다시 발행한 것이 약 190개이고, 공유 설정을 바꾼 것이 약 400개다.

**공식 기능이 아니다.** 편집기가 속으로 부르는 주소를 로그인한 사용자 계정으로 부른다. 사이트가 바뀌면 깨질 수 있다. 사용자 자기 계정과 자기 자료에만 쓴다. 발행은 사용자가 Claude에게 맡겼을 때만 한다. 이미 수업에 배정한 액티비티를 고치기 전에는 먼저 묻는다(배정한 세션에는 새 판이 들어가지 않는다 — platform-overview.md).

## 0. 언제 이 방법을 쓰나
- 화면이 몇 장이면 편집기 paste로 충분하다(editor-automation.md 1·5절).
- 액티비티가 여러 개이거나 화면이 수십 장을 넘으면 이 방법이 낫다. 편집기를 클릭해 가며 하면 이런 일이 생긴다.
  - `browser_batch` 한 번에 화면을 약 30장 넘게 붙이면 시간 초과가 난다. 작업 자체는 끝까지 진행된다.
  - JS 한 번 실행에 45초 제한이 있다.
  - 좌표 클릭이 자주 어긋난다.
- 대기열 코드는 페이지 안에서 `await` 하지 않고 돌려 둔다. 진행 기록은 `localStorage`에 남기고, 45초 안쪽 호출로 기록만 읽어 확인한다. 그동안 그 탭은 다른 페이지로 옮기지 않는다.

## 1. 액티비티 만들기·화면 채우기·발행 (`scripts/amplify_queue.js`의 `__qrun`)
1. `POST /activity/new`
   - 본문: `{meta:{permissionToShare:false}, doc:{title, blurb:'', themeId:'default', disableFallbackAudio:false, customMetadata:{}, grades:[]}}`
   - 응답 `{customId}`가 새 액티비티 ID다.
2. **editToken 잡기.**
   - 저장에는 `editToken`이 있어야 하는데, 편집기가 firestore로 받아 와서 직접 얻을 수 없다.
   - 그래서 숨긴 iframe에 `/activity/<id>/edit`를 연다. 화면 목록 `[role=option]`이 뜰 때까지 기다린다.
   - iframe의 `XMLHttpRequest.prototype.send`를 가로채 `/save`로 가는 본문을 붙잡아 둔다.
   - 화면 한 장을 paste해 편집기가 저장을 보내게 한다. 붙잡은 본문 `{editToken, data}`를 쓴다.
3. `POST /activity/<id>/save`
   - 본문: `{finish:true, editToken, data:{...잡은 data, steps:[화면…], thumb:<그림 주소>, permissionToShare}}`
   - `steps`는 화면 JSON의 `stepConfig.steps[0]`을 모은 배열이다(`scripts/amplify_page.js`의 `__mkScreen`).
4. `POST /activity/<id>/publish`, 본문 `{}`.
- 액티비티 하나에 약 30초 걸린다(그림 업로드 포함). 같은 탭에서 `__qrun`을 여러 개 동시에 돌려도 됐다. 4~6개를 함께 돌려 액티비티 160여 개를 약 1시간 반에 처리했다.
- **썸네일:** 교과서·단원마다 그림을 `/s3/uploadDataUrl`로 한 번만 올린다. 그 주소를 모든 액티비티의 `data.thumb`에 넣는다(정보 편집 창의 이미지 칸과 같은 결과).
- **화면 통째로 갈아 끼우기:** 대기열 항목에 `id`를 주면 새로 만들지 않고 그 액티비티의 steps 전체를 바꾼다. 제목·썸네일·공유 설정은 잡은 data 그대로 남는다. 업로드 기록 키는 새 키를 쓴다(`__uploadLocal`은 키에 이미 있는 이름을 건너뛴다).
- **⚠ 편집기를 닫을 때 나가는 저장:** 숨긴 iframe을 지우면 편집기가 마지막 저장을 한 번 더 보낼 때가 있다.
  - 이 저장이 우리 저장보다 늦게 도착하면, 붙인 그 한 장만 든 초안이 우리 내용을 덮는다. 드물게는 발행본까지 덮인다.
  - 실제로 약 400개 중 1개가 비공개로 되돌아갔고, 초안에 작업용 화면이 남았다.
  - 그래서 iframe을 지운 뒤 **4초 기다렸다가** save → publish 한다. 4초를 넣은 뒤로는 다시 생기지 않았다.

## 2. 그림을 로컬 파일에서 바로 올리기
- `scripts/serve_scenes.mjs`로 작업 폴더를 `127.0.0.1`에 연다.
  - 경로는 `/list?dir=`(PNG 이름을 사전순으로)와 `/file?p=`이다.
  - `Access-Control-Allow-Origin: https://classroom.amplify.com`과 `Access-Control-Allow-Private-Network: true`를 붙여 준다.
  - 루트 밖 경로는 403으로 막는다. 작업이 끝나면 끈다.
- 편집기 쪽에서는 `__uploadLocal(폴더, 키)`가 파일을 받아 `/s3/uploadDataUrl`로 원본 해상도 그대로 올린다(editor-automation.md 5절). 결과는 `localStorage[키] = {파일 이름: 주소}`에 남는다.
- `file_upload`에 경로를 늘어놓지 않아도 되어서 토큰이 크게 준다. 대기열 JSON도 같은 서버로 읽는다.
- **화면 순서는 파일 이름의 사전순이다.** 화면을 끼워 넣을 때는 `07_` 다음에 `07b_`처럼 정렬되는 이름을 쓴다(`_`가 `b`보다 앞).
- 바꾼 장면의 옛 PNG가 폴더에 남아 있으면 그대로 올라간다. 올리기 전에 PNG 이름 목록과 장면 목록이 같은지 맞춰 본다.

## 3. 발행본 점검
- `GET /activity/<id>`에 `accept: application/json`을 붙이면 `{version, content:{steps}}`가 온다.
  - 링크 공유된 다른 교사의 액티비티도 로그인 없이 이렇게 받힌다(curl로도 됨). 구조·기법을 배우는 분석용으로만 쓰고, 남의 화면을 그대로 옮겨 배포하지 않는다. 받은 JSON의 화면을 시험 액티비티에 넣어 볼 때는 컴포넌트 `id`를 새로 만들고, 여러 액티비티에서 가져온 화면을 섞으면 `alias`가 겹치지 않게 바꾼다(CL 참조도 함께).
  - save의 `data.steps`에는 화면의 `columnWidth`·`title`·`teacherTips`도 그대로 들어간다(2026-12-09 확인).
  - 제목·썸네일은 들어 있지 않다.
  - **링크로 공유된 액티비티만 200**이 나오고, 비공개는 오류가 난다. 그래서 공유가 바뀌었는지 확인하는 데도 쓴다.
- 점검할 것:
  - 화면 수가 장면 수와 같은지
  - 업로드 주소가 모두 들어 있고 순서대로인지(`JSON.stringify(steps).indexOf(주소)`가 커지는 순서)
  - 작업용 표식 화면이 남지 않았는지
- 커스텀 목록·컬렉션·액티비티 페이지에는 **발행된 판**이 보인다. 발행 전에는 제목을 바꿔도 옛 제목으로 보인다.

## 4. 공유 설정
- 액티비티 공유는 정보 편집 창의 '링크/비공개'다. 저장 데이터로는 `permissionToShare`이고, true가 링크 공유다.
- **컬렉션을 공개(링크)로 바꿔도 안에 든 비공개 액티비티는 열리지 않는다.** 동료와 나누려면 액티비티마다 링크 공유로 바꿔야 한다.
- 이미 있는 액티비티 여러 개를 바꿀 때는 `__srun(ids, true, 표식주소)`을 쓴다(amplify_queue.js).
  - 숨긴 편집기에 표식 그림 화면을 한 장 붙여 save 본문을 잡는다.
  - 표식 화면을 뺀 steps에 `permissionToShare`를 넣어 저장하고 발행한다.
- 확인은 로그아웃한 브라우저(앱 안 브라우저처럼 Amplify에 로그인하지 않은 것)로 한다. 컬렉션의 액티비티 수, 액티비티 화면, '복사 및 편집' 단추가 보이는지 본다.
- 링크를 아는 누구나 볼 수 있다. 사용자에게 닫힌 곳(교내 메신저 등)에서만 나누라고 알린다.

## 5. 컬렉션
- **목록:** `POST /collection/list-for-user`, 본문 `{lang:'ko'}`. `data.collections`와 `data.privateCollections`의 키가 컬렉션 ID다.
- **새 컬렉션(섹션까지 한 번에):** `POST /collection/new`, 응답 `_id`.
  ```js
  {title, color, sharing: 'private' /* 링크 공유는 'shared-link' */,
   description: {schemaKey:'document', version:3, content:{type:'doc', content:[{type:'paragraph'}]}},
   items: [섹션, 활동, 활동, …, 섹션, …]}
  ```
  - 섹션: `{type:'collection-section-divider', id:crypto.randomUUID(), heading:{schemaKey:'heading', version:1, content:{type:'doc', content:[{type:'heading', attrs:{level:1}, content:[{type:'text', text:'1. 다항식'}]}]}}}`
  - 활동: `{type:'collection-activity', activityId}`. 이 꼴로 new를 보내 컬렉션 5개를 만들었고, update로 7개를 고쳤다. 꼴이 바뀐 것 같으면 컬렉션 편집 화면에서 발행할 때 나가는 `update` 본문의 `items`를 한 번 잡아 따른다.
- **이미 있는 컬렉션 고치기:** `POST /collection/<id>/update`
  - 본문: `{update:{title, color, description, sharing, items}, editToken, finish:true, updateToLatestParentEdition:true}`
  - 여기 쓰는 editToken은 컬렉션 편집 화면을 열 때 나가는 `refresh-claim` 요청에 실려 있다(숨긴 iframe에서 XHR send를 가로채 잡음).
  - items 순서를 새로 짜서 보내면 섹션과 순서가 한 번에 정리된다. 드래그가 필요 없다.
  - **editToken을 꺼내지 않는 법** ✅ 2026-12-23: 컬렉션 편집 화면에서 XHR `send`를 가로채, [발행]이 보내는 `update` 본문의 `update.items`만 새 배열로 바꾸고 나머지(`seed` 등)는 그대로 보낸다. 무언가 하나 바꿔야(섹션 추가 등) [발행]이 켜진다. 바꾼 것은 새 items에 없으니 남지 않는다
- 소개 글: `description`의 paragraph에 `content:[{type:'text', text:'…'}]`를 넣는다. 활동이 많으면 순서(섹션 이름, 활동 ID)를 JSON 파일로 만들어 로컬 서버(2절)로 읽는다.
- **하나씩 넣기:** `POST /collection/set-parent-collections`
  - 본문: `{childItem:{type:'collection-activity', activityId}, updates:{[컬렉션ID]: true}}`
  - 맨 아래에 붙으므로 책 순서대로 하나씩 `await` 한다.
- 확인은 컬렉션 페이지의 글자(`document.body.innerText`)에서 제목 줄을 뽑아 순서를 보는 것으로 한다. 섹션 제목과 `a[href*="/activity/"]`의 순서를 만들 때 쓴 순서 파일과 견주면 이름이 같은 활동도 가려진다.

### 컬렉션 편집기 UI로 할 때 (API 전에 쓰던 방법)
- 커스텀 목록 행의 [+] → '새 컬렉션' 또는 컬렉션 체크박스.
  - 체크박스는 `div[role=checkbox]`라 JS `.click()`이 안 먹는다. `find`로 ref를 얻어 클릭한다.
  - 목록은 30개씩 쪽이 나뉜다.
- 컬렉션 편집 화면의 '액티비티나 컬렉션 추가'(URL 입력)는 비공개 액티비티 URL을 거절한다.
- 섹션이 있으면 새 항목은 첫 섹션 바로 위에 붙는다. 섹션·항목은 ⠿ 손잡이를 마우스로 끌어야만 움직인다(키보드 이동은 안 됨).
  - 많이 옮길 때는 `document.body.style.zoom='0.33'`으로 줄여 한 화면에 넣고 끈다.
  - 줄인 상태에서는 놓은 자리보다 2~3칸 더 가므로, 원래 크기로 되돌려 마지막 칸을 맞춘다.
  - 저장은 오른쪽 위 [발행]이다. 이 일이 번거로워서 5절 API로 바꿨다.

## 6. 화면 하나 지우기 (편집기 UI)
- 썸네일을 실제로 클릭해 선택한다.
- 배경 주소 등으로 지울 화면이 맞는지 확인한다.
- 썸네일 오른쪽 위 ✕를 실제로 클릭한 뒤, 확인 창의 '화면 삭제'를 누른다.
- 썸네일 줄이 스크롤되면 ✕ 위치가 바뀐다. 클릭 직전에 위치를 다시 구한다.
- 옛 화면을 지우는 일이라 사용자가 교체를 요청했을 때만 한다.

## 그림판 장면이 아닌 화면 올리기 (`scripts/make_activity.js`) ✅ 2026-12-22
- `steps_builder.py`로 만든 steps 배열(JSON 파일)을 `serve_scenes.mjs`로 열고, Amplify에 로그인된 탭에서 스크립트를 실행한 뒤 `await __make('<파일 경로>', '<제목>', <id 또는 null>, <링크 공유 true/false>)`
- id가 없으면 새로 만들고, 있으면 화면 전체를 갈아 끼운 뒤 **발행까지** 한다. 발행을 맡지 않았으면 쓰지 않는다
- 네 번째 값을 빼면 비공개가 된다. 링크 공유된 것을 고칠 때는 `true`를 꼭 넣는다
- 제목은 새로 만들 때만 쓰인다
