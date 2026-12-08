# 그래프 안 조작 패널 (CL 없이 학생이 점을 끌어 값 바꾸기)

그래프 컴포넌트에 CL을 하나도 쓰지 않고, 그래프만으로 '조작 도구'를 만든다. 미리보기에서 손잡이 끌기, `${}` 라벨, 미션 판정이 동작하는 것을 확인했다.

## 1. 왜 패널인가
- 학생 화면의 그래프에는 식 목록이 없다. 그래서 슬라이더를 그대로 줄 수 없다.
- 해결책: 슬라이더는 숨긴다. 그래프 안 오른쪽에 흰 사각형으로 '패널'을 만들고, 그 안에 끌기 손잡이와 값 글 줄을 둔다.
- 화면 배치는 `two-third`로 한다(editor-automation.md 1절). 왼쪽 열에는 그래프 하나만, 오른쪽 열에는 안내·질문·입력을 둔다.

## 2. 좌표식 (생성기로 계산해 숫자로 넣는다)
기호: 수학 영역 x0~x1, 보기 폭 W=xmax−xmin, 높이 H=ymax−ymin, 패널 왼쪽 a=x1, 패널 폭 P=xmax−a.

| 요소 | 식 / 설정 |
|---|---|
| 보기 폭 | W=(x1−x0)/0.52 (수학 영역 52%, 패널 48%). 정사각 축이면 H=W/1.351 |
| 흰 사각형 | `a\le x\le a+W\left\{ymin-H\le y\le ymax+H\right\}`, `#ffffff`, fillOpacity 1, lineOpacity 0. **그림 식들보다 목록 뒤에** 둔다(그래야 그림을 덮는다). 보기보다 한 화면씩 크게 그려 화면 비율이 달라도 빈틈이 없다 |
| 구분선 | `x=a`, `#cccccc`, 굵기 1 |
| 제목 줄 | 점 `(a+0.04P, ymax−0.0315H)`, label "◀▶ 점을 끌어 조절", pointSize 1, labelOrientation right |
| i번째 행 높이 | Yi = ymax−(0.1005+0.0766·i)H (i=0,1,…) |
| 트랙 | `y=Yi\left\{T_1\le x\le T_2\right\}`, T1=a+0.5P, T2=a+0.93P, 점선, lineOpacity 0.4, 굵기 2 |
| 값 글 | 점 `(a+0.04P, Yi)`, label `"v = ${v}"`, pointSize 1, right |
| 손잡이 | 점 `(T_1+(v-min)\frac{T_2-T_1}{max-min}, Yi)`를 숫자로 풀어 쓴다(예 `\left(13.92+1.1907p,7.3231\right)`). dragMode `X`, pointSize 14 |
| 슬라이더 | `v=1`, `hidden:true`, `slider:{hardMin:true, hardMax:true, min, max, step}` |
| 정보 구분선 | 마지막 행 −0.0644H, `#dddddd` |
| 정보 줄 j | 구분선 −(0.0304+0.0608·j)H, 숨긴 계산식 + `${}` 라벨 |

- 트랙·값 글·손잡이는 같은 색으로 한다. 순서: `#c74440` → `#2d70b3` → `#388c46` → `#6042a6` → `#fa7e19`.
- 학생이 손잡이를 끌면 Desmos가 거꾸로 풀어 `v`를 바꾼다. hardMin·hardMax 밖으로는 못 끌고, step 간격으로 걸린다.
- `userLockedViewport:true`로 학생이 확대·이동하지 못하게 한다.
- 패널 글은 픽셀 크기다. 작은 화면에서는 넘칠 수 있으니 한 줄을 20자 안팎으로 쓴다.

## 3. 쓸모 있는 변형
- **스위치:** 0~1, step 1. 값 글은 `{u=1}` 조건 라벨로 '켜짐/꺼짐'을 보여 주면 숫자보다 낫다.
- **탭(보기 고르기):** 정수 슬라이더 `w`를 쓴다. 고르는 법은 세 가지다.
  - 그림 식 끝에 `\left\{w=2\right\}`를 붙인다.
  - 조각식으로 함수를 정의한다: `f\left(x\right)=\left\{w=1:…,w=2:…\right\}`.
  - 같은 자리에 글 줄 점을 여러 개 겹치고, 조건으로 하나만 보이게 한다.
- **진행 단계:** 0~1이나 0~31 같은 슬라이더로 조각 합치기, 하노이 탑 단계를 보여 준다. ticker 없이 학생이 끌어 애니메이션을 본다.
- **XY 점:** `(a_{1},a_{2})`에 dragMode XY를 준다. x 슬라이더 max를 패널 경계 a로 두면(hardMax, step `""` = 연속) 패널로 못 들어간다.
- **곡선 위 점:** `(u,f(u))`에 dragMode X를 준다.
- **라벨 줄바꿈:** 라벨은 줄바꿈이 안 된다. 긴 글은 점 두 개로 나눠 다음 줄에 둔다. 소수 자리는 숨긴 식에서 `\operatorname{round}(E,5)`로 맞춘다.
- **움직이는 점의 라벨:** 점을 위치 조건별로 몇 벌 복제해 labelOrientation을 바꾼다. 그래야 라벨이 가장자리에서 잘리지 않는다. 모든 복제본에 `\{x\le a\}\{ymin\le y\le ymax\}`를 붙인다. 점과 라벨은 흰 칠 위에 그려지기 때문이다(gotchas.md 8절).
- **난수 실험:** `\operatorname{random}(n,s)`의 seed `s`(1~50)를 손잡이로 준다. 학생은 끌 때마다 '다시 실험'을 하는 셈이다. 독립 난수는 seed를 `s+100`, `10000s+j`처럼 바꿔 쓴다.
- **투명 이미지 손잡이:** 조각을 통째로 끌게 할 때 쓴다. 이미지 식 `{type:'image', image_url, center:'C_{1}', width, height, opacity:'0', draggable:true, foreground:true}`를 둔다. 중심 `C_{1}`을 다각형 좌표에 더하면 다각형이 따라온다. `opacity:'1'`로 두면 그림 조각 자체를 끌 수 있다.

## 4. 과목별 그림 기법
- **선분·화살표:**
  - 선분은 `\left(A_x+t\left(B_x-A_x\right),…\right)`로 그린다.
  - 화살촉은 `\operatorname{polygon}(B, B-0.35\hat u-0.18\hat n, B-0.35\hat u+0.18\hat n)`다. û는 방향 단위벡터, n̂는 그 수직 단위벡터다.
- **3D를 2D에 투영(격자·축 끔):**
  ```
  c_{q}=\cos\left(\frac{\pi q_{r}}{180}\right),\ s_{q}=\sin\left(\frac{\pi q_{r}}{180}\right)
  X_{3}\left(x,y,z\right)=xc_{q}-ys_{q}
  Y_{3}\left(x,y,z\right)=0.42\left(xs_{q}+yc_{q}\right)+0.9z
  ```
  - 회전 손잡이 q_r은 25°~40°, 5°씩이다.
  - 모서리는 매개변수 선분, 평면은 polygon 네 꼭짓점을 투영해 그린다.
  - 꼭짓점 이름은 중심에서 바깥으로 민 자리 `P+0.3(P−C)/(|P−C|+0.05)`에 크기 1인 점을 두어 붙인다.
- **분포(내장 분포 함수 없이):**
  - 막대: `\operatorname{polygon}((K-0.4,0),(K+0.4,0),(K+0.4,H),(K-0.4,H))`에 리스트 K, H를 넣는다. 예: H=`\operatorname{nCr}(n,K)p^{K}(1-p)^{n-K}`.
  - 정규 넓이: `0\le y\le f(x)\{a\le x\le b\}`로 칠하고, 확률은 `\operatorname{erf}(k/\sqrt2)`로 낸다.
  - 1000회 실험: `[\operatorname{total}(\{\operatorname{random}(n,10000s+j)<p:1,0\})\operatorname{for}j=[1...1000]]`.
- **수열·급수·적분:**
  - 부분합: `S=[\sum_{j=1}^{k}a(j)\operatorname{for}k=K]`
  - 수렴 띠: `L-d\le y\le L+d`로 칠하고, 띠 안팎 점은 리스트 필터로 나눈다.
  - 구분구적: `X=h[0...n-1]`과 polygon 리스트, 합은 `h\operatorname{total}(H)`
  - 적분 변수는 `t_{0}`처럼 바꾼다.

## 5. 다른 컴포넌트와 잇기
- 그래프 자체에는 CL이 필요 없다. 탐색 화면의 그래프는 혼자 도는 도구로 둔다.
- 판정이 필요하면 그 그래프를 다음 화면에 복사(`mg1`)하고, 메모 CL이 `mg1.number("v")`를 읽는다. 이것이 '미션' 화면이다(cl-patterns.md '그래프 미션 판정').
- 랜덤 문제처럼 CL이 그래프로 값을 보내야 할 때는 기존 판정 패턴(cl-patterns.md 앞 절)을 쓴다.

## 6. 만들 때
- 식이 60~100줄이 되므로 손으로 쓰지 말고 생성 코드로 만든다. 입력 사양은 `{보기 범위, 슬라이더[{이름,min,max,step,처음값,라벨}], 정보 줄, 그림 식}`이면 충분하다.
- 만든 calculatorState는 화면 JSON의 `input/graph`(`exhibitMode:true, calculatorState, alias`)에 넣어 paste하거나 save API로 넣는다(editor-automation.md 1·9절, bulk-api.md).
- 새 꼴은 시험용 액티비티 미리보기에서 손잡이를 실제로 끌어 본다.
