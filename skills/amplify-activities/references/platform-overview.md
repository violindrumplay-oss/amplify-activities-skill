# Amplify Classroom 플랫폼 구조와 화면 이름

CL·편집기 바깥의 구조. Amplify 도움말 센터(service.amplify.com/article/amplify-classroom, 2026-11-09 약 50편)를 읽고, 실제 한국어 화면(`?lang=ko`)과 맞춰 본 것이다. 도움말은 영어라 메뉴 이름이 화면과 다를 수 있다. 아래 표의 한국어가 실제 화면 표기다.

## 1. 큰 그림
```
교사 홈(Educator Home) ─ Stream(배정·세션 기록) / My Stuff(Custom Activities·Custom Collections·My Learning Sessions)
  └ 액티비티 페이지 ─ Screens / Sessions 탭, [수업 배정 ▾], [초안 수정], ⋮
        ├ 편집기(/edit) ─ 화면·컴포넌트·CL, [미리보기], [발행 ▾]
        └ 세션 ─ 학급에 배정 또는 단일 세션 코드 → 교사 대시보드(/dashboard/<세션 id>)
학급(Admin Portal: Manage Classes) ─ Amplify 학급(학급 코드) 또는 구글 클래스룸 학급
학생 ─ student.amplify.com/join/<코드> 또는 learning.amplify.com, 로그인하거나 "로그인 없이 계속하기"
```
- **발행한 판으로만 세션이 열린다.** 편집기에서 고친 것은 "초안"으로 남는다(액티비티 페이지에 "초안"과 [초안 수정]이 보임). 발행해야 새 판이 된다.
- **이미 배정한 세션에는 새 판이 들어가지 않는다.** 고쳐서 발행했으면 다시 배정하거나 새 단일 세션 코드를 만들어야 학생에게 보인다. 옛 세션과 대시보드는 옛 판 그대로 남고, 세션 목록에 "아래의 대시보드는 이 액티비티의 이전 버전의 대시보드입니다."가 붙는다(✅확인).

## 2. 배정과 세션
| 방법 | 쓰임 | 특징 |
|---|---|---|
| 수업 배정 ▾ → Assign to your students | 학급(명단)이 있을 때 | 학생 홈에 뜸. 같은 학급에 같은 액티비티는 한 번만. 시작·마감 예약(마감은 잠금이 아님) |
| 수업 배정 ▾ → 단일 세션 코드 생성 | 학급 밖 학생, 시험 | 로그인 필요 여부·소셜 기능 승인은 **만든 뒤 못 바꿈**. 기간 48시간/2주/1년. 관리자 보고에 안 잡힘 |
- **로그인 여부 = 데이터 보존 여부.** 로그인한 학생만 나갔다 와서 이어 풀고, 서면 피드백을 학생 홈 Past Work에서 본다. "로그인 없이 계속하기" 학생은 이어 풀 수 없고, 응답은 입력한 이름으로 교사에게만 남는다(실명 확인 불가).
- 학급 만들기: Admin Portal: Manage Classes → New class → Amplify class → 이름·Grade(s)·Subject(s). 학년을 안 정하면 학생 홈이 K–2 화면으로 뜬다(도움말). 학급 코드는 30일 뒤 만료(연장 가능). 구글 클래스룸 학급에는 학급 코드가 없다.
- 학생 입장 승인(Activity permissions)을 켜면 승인 전 학생은 다른 학생 응답을 못 보고, 자기 응답도 남에게 안 보인다(갤러리·aggregate 활동에 영향).
- 교사가 학생으로 시험하는 공식 방법은 단일 세션 코드로 참여하는 것(기록은 My Stuff → My Learning Sessions). 교사 계정으로 로그인한 브라우저는 교사 이름의 학생 한 명이 된다. 여러 학생이 필요하면 로그아웃하고 닉네임으로 들어간다(SKILL.md).

## 3. 교사 대시보드
- 탭: **스크린샷 / 요약 / 교사 / 학생**(Snapshots / Summary / Teacher / Student). 위쪽 "수업으로 가기", 학생 수, 세션 코드. 세션 이름 ▾: 액티비티 페이지 · 학생 링크 · 대시보드 전환.
- 진행 도구: **익명화**(Anonymize, 켜지면 "익명화됨") · **속도 조절**(Pace, 화면 범위로 모으고 밖 이동 막기) · **동기화**(Sync to Me) · **일시 중지**(Pause, 보이지만 조작 불가). 화면 ⋮ → **화면 숨기기**, 학생 ⋮ → **학생 숨기기**·셰플 이름. Lock은 도움말상 mCLASS Math·채점 가능한 활동에서만 된다. 직접 만든 액티비티에서 되는지는 미확인이라 Pause·Pace로 통제한다. 동기화는 학생을 교사 화면으로 데려가지만 학생이 벗어날 수 있고, 범위 밖 이동을 막는 것은 속도 조절이다.
- **화면을 숨기면 번호가 다시 매겨진다** → 지문에 "3번 화면에서"처럼 번호를 쓰지 않는다.
- 요약 탭 아이콘: 대시(할 것 없는 화면) / 체크(정답) / 엑스(오답) / 경고(질문을 잘못 이해) / 점(교사가 직접 봐야 함). **체크·엑스는 `correct` 싱크가 있는 컴포넌트에만** 뜬다. 메모·그림판만 있는 화면은 점. 그래서 점검할 화면에는 `correct:`를 건다(학생에게 보이는 표시는 별도 — editor-automation.md 6절).
- 교사 탭: 화면별 전체 응답(답변 / 오버레이), Show Correctness. **학생 한 명의 화면 머리말 Show Correctness는 컴포넌트별 정답까지 보이니 프로젝터에 띄울 때 조심.**
- 스크린샷 탭: 학생 화면에서 카메라 아이콘으로 찍어 앨범(1~4개)에 넣고 발표해야 학생 기기에 보인다. "이미지 추가"로 폰에서 종이 작품 사진도 올린다.
- 서면 피드백: 교사 탭에서 응답 → 피드백 아이콘 → Send. 청록=안 읽음, 회색=읽음. 로그인 안 한 학생에게는 사실상 전달되지 않는다.
- Companion Mode(폰으로 진행), Projector Mode(Labs에서 켜야 함), Sketch Everywhere(교사 판서, 저장 안 됨)도 있다.

## 4. 편집기 제약
- **한 번에 한 사람만 편집한다.** 다른 사람이 열고 있으면 "Someone Else Is Editing". Claude가 자동화하는 동안 사용자는 같은 액티비티 편집기를 열지 않는다. 공동 편집자는 ⋮ → 편집자 관리(삭제는 소유자만).
- **전체 화면 컴포넌트**(그래핑 계산기 · 구슬 굴리기 · 카드 정렬 · Class Gallery · Polygraph, 전체 화면 폴리패드)는 **빈 화면에만** 들어간다.
- **이름 붙은 컴포넌트를 같은 액티비티에 복사해 붙이면 이름이 겹쳐 CL 오류가 난다.** 붙인 쪽 이름을 바꾼다(CL도 같이 복사됨). 화면 JSON을 paste해 새 화면을 만들고 옛 화면을 지우는 동안에도 잠깐 이름이 겹치니, 옛 화면을 바로 지우거나 lint를 확인한다.
- 액티비티 정보 편집(제목 옆 연필): Subject·Grades, 익명 동물 이름, 공유(링크/비공개), 설명, **Activity Style**(Default / Grades K-1 / 2-3 / 4-5 — 색·글꼴 세부 조정은 없음, 중학생은 Default), **각도 계산법**(호도법/각도법 — 수식 입력·표·그래프·CL 전체 기본값, 기존 그래프 설정은 안 바뀜), **학생 화면에 계산기 활성화하기**(사칙 연산/공학용/그래핑).
- 교사용 팁: 화면 왼쪽 위 [교사용 팁](교사용 팁 편집). 대시보드 왼쪽 아래 Teacher Moves로 수업 중 본다. 예상 답·발문을 넣어 두면 좋다.
- 다른 화면 학생 그래프를 그대로 보여 주기(공식 패턴): 새 그래프 CL `background: graphLayer(graph1.calculatorState)`, `bounds: graph1.bounds`, 격자 끄기. 편집기에선 비어 보이고 학생 미리보기에서만 보인다.
- 공식 설계 원칙: 한 화면에 목표 하나, 보조 컴포넌트는 적게.
- 비상 대비: 액티비티 페이지 ⋮ → Generate PDF(베타)로 화면을 PDF로 받아 둔다(조작 요소는 제대로 안 나올 수 있음).

## 5. 한국어 화면 이름 (실제 확인, 번역이 반쯤만 되어 있음)
**영어 그대로인 것이 많다. 버튼은 영어·한국어 둘 다로 찾거나 `find`로 찾는다.**
| 영문(도움말) | 실제 화면 |
|---|---|
| Home / Content / My Stuff / Apps / Profile / Log out, Create An Activity | 영어 그대로 |
| Assign · Create single session code | 수업 배정 · 단일 세션 코드 생성 (드롭다운의 Assign to your students는 영어) |
| Edit draft / Copy and edit / Manage editors / Add to collection | 초안 수정 / 복사 및 편집 / 편집자 관리 / 컬렉션에 추가 |
| ⋮ 그 밖 | 샘플 수업 진행 · 발행 · 초안 삭제 · 액티비티 삭제 · Share with teachers · Generate PDF · Switch to old Activity Page(영어) |
| Screens / Sessions, Teacher Moves | 영어 그대로. 세션 줄 버튼은 "레슨 들어가기" |
| Activity details | 액티비티 정보 편집 (Subject·Grades·Activity Style은 영어) |
| Preview / Publish / Publish as presentation / Save draft | 미리보기 / 발행 / Publish as presentation / 초안 저장 |
| Add screen / Teacher tips / Screen script | 새 화면 / 교사용 팁 / 스크립트 열기 |
| 화면 ⋯ · 컴포넌트 ⋯ | 화면 복사·화면 삭제 · 구성 요소 삭제(이름칸 자리 글 "이 구성 요소 이름 바꾸기", 복사 "구성 요소 복사") |
| 팔레트 | 메모 · 자유 답변 · 수식 답변 · 객관식 문제 · 체크박스 · 정렬 리스트 · 그래프 · 기하학 · 그림판 · 미디어 · 표 · 행동 버튼 · Polypad / 전체 화면: 그래핑 계산기 · 구슬 굴리기 · 카드 정렬 · Class Gallery · Polygraph |
| 대시보드 | 1절·3절 참고 |

## 6. 알아 둘 변화 (2026 기준)
- 챌린지 크리에이터의 공식 이름이 **Class Gallery**로 바뀌었다(편집기 팔레트도 Class Gallery).
- 액티비티 페이지가 2026-07 개편됐다(⋮ → Switch to old Activity Page로 옛 화면). 버튼은 위치가 아니라 이름으로 찾는다.
- 2026-07-23 이후 만든 사본은 제목 옆에서 원본·사본을 오간다. 복사한 액티비티는 학교 보고에 안 잡힌다.
- Activity Builder에 3D 계산기·새 슬라이더 컴포넌트가 "곧 나온다"고 예고됨. 나오면 cl_manual로 싱크를 다시 확인한다.
- **동료와 나누기:** 액티비티마다 공유를 '링크'로 해야 한다. 컬렉션만 공개로 바꾸면 안의 비공개 액티비티는 열리지 않는다(2026-12-07 확인). 링크로 연 동료는 '수업 배정'·'복사 및 편집'을 쓸 수 있다. 여러 개를 한꺼번에 바꾸는 법은 bulk-api.md 4절.
- **컬렉션:** 대단원별로 '섹션'(제목 띠)을 넣을 수 있다. 컬렉션 페이지 왼쪽에 섹션 목차가 생긴다. 커스텀 목록·컬렉션에는 **발행된 판**이 보인다.
- Starter Screens 컬렉션: 체크인·이해 확인용 기성 화면 모음. 처음부터 만들기 전에 복사해 쓸 후보.
- 은퇴한 활동(Water Line, Tile Pile)은 링크가 안 열린다.
- 학교망 허용 주소: learning.amplify.com 하위 전체(하나씩이면 classroom.amplify.com, amplify.com/classroom, learning.amplify.com, student.amplify.com). 크롬북 URL 잠금 때 막지 않는다.
