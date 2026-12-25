# amplify-activities — Amplify(데스모스) 액티비티 스킬

Claude가 **Amplify Classroom(구 데스모스 클래스룸) Activity Builder** 액티비티를 설계하고, Computation Layer(CL)·그래프 수식을 짜서 편집기에 직접 넣고, 미리보기로 시험까지 하도록 돕는 스킬입니다.

- 수업 화면(메모·그림·답 입력), 연습·형성평가, 방탈출형 수행평가(앞 화면을 맞혀야 다음 화면, 랜덤 문제, 표 채점)
- Class Gallery(옛 챌린지 크리에이터), 폴리그래프, 폴리패드, aggregate 모아 보기
- 화면 JSON 복사·붙여넣기, 그림 업로드, 학생 여러 명 시험 같은 편집기 자동화
- Desmos 계산기(2D·3D·행렬·공학용) 링크를 다른 플랫폼 활동에 붙이는 법

실제 수업용 액티비티를 만들며 확인한 노하우를 모았습니다. 수학 교사가 아니어도 Amplify 액티비티를 만드는 누구나 쓸 수 있습니다.

## 설치

**Claude Code**
```
/plugin marketplace add violindrumplay-oss/amplify-activities-skill
/plugin install amplify-activities@amplify-activities-skill
```
또는 `skills/amplify-activities` 폴더를 `~/.claude/skills/` 안에 복사합니다.

**claude.ai (웹·앱)**
[Releases](../../releases)에서 `amplify-activities.zip`을 받아, 풀지 말고 설정 → 기능 → 스킬 → "스킬 업로드"로 올립니다.

편집기에 직접 넣으려면 크롬 확장 **Claude in Chrome**을 설치하고 그 크롬에서 Amplify에 로그인해 두세요. 자세한 쓰는 법은 [skills/amplify-activities/README.md](skills/amplify-activities/README.md)에 있습니다.

## 주의

- [Amplify 사용 정책](https://amplify.com/acceptable-use-policy/)은 스크립트로 자료를 모으는 것을 금지합니다. 이 스킬은 학생 응답이나 다른 사람의 활동을 스크립트로 받지 않고, 비공식 주소로 대량 작업을 하지 않습니다. Claude in Chrome으로 편집기를 조작하는 것이 허용되는지는 Amplify에 확인하지 않았으니, 쓰기 전에 약관을 직접 확인해 주세요. 자세한 것은 [references/terms.md](skills/amplify-activities/references/terms.md)에 있습니다.
- CL 공식 문서는 저작권 때문에 사본을 넣지 않았습니다. Claude가 필요할 때 [원본](https://classroom.amplify.com/computation-layer/documentation?lang=ko)을 엽니다.
- 도형 그림은 [수능 도형 생성기](https://suneung-figure-generator.pages.dev/)를 씁니다(제작자 허락을 받아 사용법을 넣었습니다).
- Amplify·Desmos와 관계없는 개인이 만든 비공식 스킬입니다.

## 라이선스

MIT — 자유롭게 쓰고 고쳐 나눠도 됩니다. 저작권 문구만 남겨 주세요. 단, 수능 도형 생성기 사이트 자체는 이 라이선스에 들어가지 않습니다.
