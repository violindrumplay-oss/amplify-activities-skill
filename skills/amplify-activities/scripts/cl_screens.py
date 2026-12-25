#!/usr/bin/env python3
"""방탈출 화면용 CL 생성기.

화면 사양(JSON)을 받아 컴포넌트별 CL과 그래프 수식을 만들고, 사람이 읽을 Markdown 문서도 쓴다.
표준 화면 구성: timerN(대기 막대, ticker) / noteN(지문) → actN(새 예시, 20초 대기) → tblN(답 표) → chkN(정답 확인) → gN(숨김 그래프) → noteN_fb(피드백)

사용법:
    python cl_screens.py spec.json out_cl.json out_doc.md

spec.json 예시 (screens 배열의 각 항목):
{
  "title": "기하 수행평가",
  "delay": 20,
  "screens": [
    {
      "n": 5,                              # 화면 번호 = 컴포넌트 접미사
      "title": "정사영 – 선분의 정사영",
      "kind": "numeric",                   # numeric | letters | score
      "cells": 1,                          # 표 칸 수 (numeric: 1~4, letters: 2~3)
      "headers": ["정사영의 길이"],
      "cover_prev": 4,                     # 방탈출 잠금: 앞 화면 번호 (잠금 없으면 생략/null)
      "last_in_unit": false,               # 단원 마지막 화면이면 true (문구가 "다음 단원으로")
      "random": ["number(\"l\"): rgen.int(1, 10)", "number(\"k\"): rgen.int(1, 3)"],
      "note": "L = g5.number(\"L\")\n...content: \"...\"",   # 지문 CL (문제마다 직접 작성)
      "graph": "l=5\nk=2\nL=2l\n...\nI=...",                # 그래프 수식 (문제마다 직접 작성)
      "warn": "숫자나 식으로 입력하세요. (예: 5sqrt2)"         # 선택: 형식 경고 문구
    },
    { "n": 10, "kind": "score", "title": "최종 점수", "base": 12, "per": 2,
      "items": [[1, "타원 1. 장축의 길이"], [2, "..."]] }
  ]
}

그래프 쪽 약속(gN):
  - numeric: 학생 답은 s_{1}..s_{k}로 들어온다(미제출 -1000). 칸별 판정 I_{1}..I_{k}(k≥2일 때)와 전체 판정 I(1/0)를 만든다.
  - letters: 칸별 글자를 A=1..H=8 숫자로 바꿔 s_{1}..s_{k}로 보낸다(미입력 0). 순서 무관 판정은 그래프에서 sort로.

새 예시 뒤의 옛 답: 버튼의 resetOnChange는 lastValue를 지우지 않으므로, chkN이 문제 번호를 capture("n")으로 함께 저장하고
지금 번호와 같은 답만 채점한다(2026-12-23 고침. 고친 CL은 아직 화면에서 확인하지 않음).

2026-12-24 고침(낱낱의 꼴은 학생 화면에서 확인, 이 생성기에 넣은 모습은 아직 안 봄):
  - 숫자 칸은 3x·0x·y=3·1/0을 못 읽는 칸으로 본다(answer_guards.py, references/answer-checking.md 1절). 답은 10억보다 작아야 한다.
  - 누른 직후 반대 표시가 스치지 않게 누른 횟수를 되읽는다(references/feedback-timing.md 1절). gN의 수식 끝에 n_{0}=0, N_{0}=n_{0}을 저절로 붙인다.
    수식이 이미 그 이름을 쓰면 n_{1}, n_{2} …로 바꾼다.
"""
import json
import sys

from answer_guards import cell, ok, value

LETTERS = "ABCDEFGH"


def act(n, delay=20, last=False):
    """새 예시 버튼. 대기 시간은 보이는 타이머 그래프(timerN)의 ticker가 센다.
    (timeSincePress는 다른 화면에 갔다 오면 초기화되어 대기를 건너뛸 수 있음)"""
    nxt = "다음 단원으로" if last else "다음 화면으로"
    return f'''timeLeft = timer{n}.number("T_{{left}}")
sec = timer{n}.number("T_{{c}}")
solved = g{n}.number("I") = 1

disabled: solved or timeLeft > 0
label:
  when solved "정답! {nxt} 이동하세요 ✅"
  when timeLeft > 0 "새로운 예시 대기 중... (${{sec}}초) ⏳"
  otherwise "새로운 예시"'''


def timer_cl(n):
    return f'''number("P"): act{n}.pressCount
bounds: makeBounds(-1, 21, 0, 2)
readOnly: true'''


TIMER_GRAPH = r"""P=0
P_{last}=0
T_{left}=0
T_{c}=\operatorname{ceil}\left(T_{left}\right)
\operatorname{polygon}\left(\left(0,0.6\right),\left(T_{left},0.6\right),\left(T_{left},1.4\right),\left(0,1.4\right)\right)"""

# 그래프 편집기 [+] → 티커 → Run 칸에 붙여넣기, "학생에게 이 티커 숨기기" 체크, 티커 아이콘 눌러 재생 상태로
TICKER = r"""P_{last}\to P,\ T_{left}\to\left\{P>P_{last}:DELAY,\ T_{left}>0:\max\left(T_{left}-\frac{dt}{1000},0\right),0\right\}"""


def cover(prev):
    return f'''coverText:
  when not(g{prev}.number("I") = 1) "앞 화면의 정답을 맞히고 오세요! 🔒"
  otherwise ""
coverButtonLabel: ""'''


def _checked(n, k, var="v"):
    parts = [f'g{n}.number("N_{{0}}") = chk{n}.pressCount', f'isDefined(chk{n}.lastValue("a1"))', f'chk{n}.lastValue("n") = act{n}.pressCount'] + [f'{var}{j} = chk{n}.lastValue("a{j}")' for j in range(1, k + 1)]
    return " and ".join(parts)


def _g_sinks(n, k, empty):
    return "\n".join(f'''a{j} = chk{n}.lastValue("a{j}")
number("s_{{{j}}}"):
  when isDefined(a{j}) and fresh a{j}
  otherwise {empty}''' for j in range(1, k + 1))


def numeric_screen(n, k, random_lines, last=False, warn="숫자로 입력하세요. 한글이나 문자는 인식되지 않아요."):
    nxt = "다음 단원으로" if last else "다음 화면으로"
    vs_this = "\n".join(f"v{j} = {value(*cell('this', 1, j))}" for j in range(1, k + 1))
    vs_tbl = "\n".join(f"v{j} = {value(*cell(f'tbl{n}', 1, j))}" for j in range(1, k + 1))
    errs = "\n".join(f'''cellErrorMessage(1,{j}):
  when isBlank(this.cellContent(1,{j})) or ({ok(f"v{j}")}) ""
  otherwise "숫자로 입력하세요."''' for j in range(1, k + 1))
    if k == 1:
        sufs = '''cellSuffix(1,1):
  when solved and checked "✅"
  when checked "❌"
  otherwise ""'''
    else:
        sufs = "\n".join(f'''cellSuffix(1,{j}):
  when checked and g{n}.number("I_{{{j}}}") = 1 "✅"
  when checked "❌"
  otherwise ""''' for j in range(1, k + 1))
    bad_any = " or ".join(f"not({ok(f'v{j}')})" for j in range(1, k + 1))
    bad_fmt = " or ".join(f"(not(isBlank(tbl{n}.cellContent(1,{j}))) and not({ok(f'v{j}')}))" for j in range(1, k + 1))
    caps = "\n".join(f'capture("a{j}"): v{j}' for j in range(1, k + 1))
    return {
        f"act{n}": act(n, last=last),
        f"tbl{n}": f'''solved = g{n}.number("I") = 1
{vs_this}
checked = {_checked(n, k)}

resetOnChange: "${{act{n}.pressCount}}"
disableRowChanges: true
{chr(10).join(f"cellDisableEvaluation(1,{j}): true" for j in range(1, k + 1))}

{errs}

{sufs}

correct: solved''',
        f"chk{n}": f'''solved = g{n}.number("I") = 1
{vs_tbl}
bad = {bad_any}

{caps}
capture("n"): act{n}.pressCount

disabled: solved or bad
label:
  when solved "정답 ✅"
  otherwise "정답 확인"''',
        f"note{n}_fb": f'''solved = g{n}.number("I") = 1
{vs_tbl}
bad = {bad_fmt}
checked = {_checked(n, k)}

content:
  when solved "정답입니다! ✅ {nxt} 이동하세요."
  when bad "⚠️ {warn}"
  when checked "오답입니다 ❌ 다시 시도해 보세요"
  otherwise ""''',
        f"g{n}": f'''rgen = randomGenerator(act{n}.pressCount)
fresh = chk{n}.lastValue("n") = act{n}.pressCount
number("n_{{0}}"): chk{n}.pressCount
{chr(10).join(random_lines)}

{_g_sinks(n, k, -1000)}

hidden: true
readOnly: true''',
    }


def _letter_map(src, k):
    out = []
    for j in range(1, k + 1):
        whens = " ".join(f'when c{j}="{L}" {i + 1}' for i, L in enumerate(LETTERS))
        out.append(f"c{j} = {src}.cellContent(1,{j})\nn{j} = {whens} otherwise 0")
    return "\n".join(out)


def letters_screen(n, k, random_lines, last=False):
    """꼭짓점 이름(A~H 대문자) 입력 화면. 소문자·한글은 경고, 판정은 그래프에서."""
    nxt = "다음 단원으로" if last else "다음 화면으로"
    checked = _checked(n, k, var="n")
    errs = "\n".join(f'''cellErrorMessage(1,{j}):
  when isBlank(c{j}) or n{j} > 0 ""
  otherwise "A~H 중 영어 대문자 한 글자"''' for j in range(1, k + 1))
    sufs = "\n".join(f'''cellSuffix(1,{j}):
  when solved and checked "✅"
  when checked "❌"
  otherwise ""''' for j in range(1, k + 1))
    bad_any = " or ".join(f"n{j} = 0" for j in range(1, k + 1))
    bad_fmt = " or ".join(f"(not(isBlank(c{j})) and n{j} = 0)" for j in range(1, k + 1))
    caps = "\n".join(f'capture("a{j}"): n{j}' for j in range(1, k + 1))
    return {
        f"act{n}": act(n, last=last),
        f"tbl{n}": f'''solved = g{n}.number("I") = 1
{_letter_map("this", k)}
checked = {checked}

resetOnChange: "${{act{n}.pressCount}}"
disableRowChanges: true
{chr(10).join(f"cellDisableEvaluation(1,{j}): true" for j in range(1, k + 1))}

{errs}

{sufs}

correct: solved''',
        f"chk{n}": f'''solved = g{n}.number("I") = 1
{_letter_map(f"tbl{n}", k)}
bad = {bad_any}

{caps}
capture("n"): act{n}.pressCount

disabled: solved or bad
label:
  when solved "정답 ✅"
  otherwise "정답 확인"''',
        f"note{n}_fb": f'''solved = g{n}.number("I") = 1
{_letter_map(f"tbl{n}", k)}
bad = {bad_fmt}
checked = {checked}

content:
  when solved "정답입니다! ✅ {nxt} 이동하세요."
  when bad "⚠️ 꼭짓점 이름을 영어 대문자 한 글자로 입력하세요. (예: E) 소문자나 한글은 인식되지 않아요."
  when checked "오답입니다 ❌ 다시 시도해 보세요"
  otherwise ""''',
        f"g{n}": f'''rgen = randomGenerator(act{n}.pressCount)
fresh = chk{n}.lastValue("n") = act{n}.pressCount
number("n_{{0}}"): chk{n}.pressCount
{chr(10).join(random_lines)}

{_g_sinks(n, k, 0)}

hidden: true
readOnly: true''',
    }


def score_screen(n, items, base=12, per=2, graph_name="gt"):
    """items: [(화면번호, "표시 이름"), ...]"""
    xs = [f"x_{{{i}}}" for i in range(1, len(items) + 1)]
    graph = "\n".join(f"{x}=0" for x in xs) + f"\nE={base}+{per}\\left(" + "+".join(xs) + "\\right)"
    sinks = "\n".join(f'number("x_{{{i}}}"): g{scr}.number("I")' for i, (scr, _) in enumerate(items, 1))
    marks = "\n".join(f'm{i} = when g{scr}.number("I") = 1 "✅ {per}점" otherwise "❌ 0점"' for i, (scr, _) in enumerate(items, 1))
    lines = "\n".join(f"{name}: ${{m{i}}}" for i, (_, name) in enumerate(items, 1))
    full = base + per * len(items)
    return {
        graph_name: f"{sinks}\n\nhidden: true\nreadOnly: true",
        f"note{n}": f'''score = {graph_name}.number("E")
{marks}

content: "[수행 결과]

{lines}

기본 점수: {base}점 / 만점: {full}점
▶ 최종 점수 = ${{score}}점

이상이 없다면 제출을 마무리하세요. 수고하셨습니다!"''',
    }, {graph_name: graph}


def add_echo(cl, graph, n):
    """gN 수식에 되읽기 두 줄을 붙이고, 이름이 겹치면 다른 번호로 바꾼다"""
    q = next(c for c in range(10) if f"n_{{{c}}}" not in graph and f"N_{{{c}}}" not in graph)
    for k in (f"g{n}", f"tbl{n}", f"note{n}_fb"):
        cl[k] = cl[k].replace('number("n_{0}"): chk', f'number("n_{{{q}}}"): chk').replace('number("N_{0}") = chk', f'number("N_{{{q}}}") = chk')
    return graph.rstrip("\n") + f"\nn_{{{q}}}=0\nN_{{{q}}}=n_{{{q}}}"


def build(spec):
    cl, graphs, order = {}, {}, []
    for s in spec["screens"]:
        n, kind = s["n"], s["kind"]
        if kind == "score":
            items = [tuple(x) for x in s["items"]]
            c, g = score_screen(n, items, s.get("base", 12), s.get("per", 2))
            cl.update(c); graphs.update(g)
            order.append((s, [f"note{n}", "gt"], "gt"))
            continue
        if kind == "numeric":
            kw = {"warn": s["warn"]} if s.get("warn") else {}
            cl.update(numeric_screen(n, s["cells"], s["random"], s.get("last_in_unit", False), **kw))
        elif kind == "letters":
            cl.update(letters_screen(n, s["cells"], s["random"], s.get("last_in_unit", False)))
        else:
            raise ValueError(f"unknown kind {kind}")
        cl[f"note{n}"] = s["note"]
        graphs[f"g{n}"] = add_echo(cl, s["graph"], n)
        cl[f"timer{n}"] = timer_cl(n)
        graphs[f"timer{n}"] = TIMER_GRAPH
        graphs[f"ticker{n}"] = TICKER.replace("DELAY", str(spec.get("delay", 20)))
        if s.get("cover_prev"):
            cl[f"screen{n}"] = cover(s["cover_prev"])
        order.append((s, [f"timer{n}", f"note{n}", f"act{n}", f"tbl{n}", f"chk{n}", f"note{n}_fb", f"g{n}"], f"g{n}"))
    return cl, graphs, order


def to_markdown(spec, cl, graphs, order):
    L = [f"# {spec.get('title', '방탈출 수행평가')}", "",
         "컴포넌트 순서(위→아래): noteN, actN, tblN, chkN(표 바로 아래), gN(숨김), noteN_fb, 연습장(그림판) / 왼쪽 칸: timerN(보이는 대기 막대)", ""]
    for s, comps, g in order:
        n = s["n"]
        L += ["---", "", f"## 화면 {n}: {s.get('title', '')}", ""]
        if s.get("headers"):
            L += [f"표 머리글: {', '.join(s['headers'])} (입력 행 1개)", ""]
        if f"screen{n}" in cl:
            L += ["### 화면 CL", "```", cl[f"screen{n}"], "```", ""]
        L += [f"### {g} 그래프 수식 (블록 통째로 붙여넣기)", "```", graphs[g], "```", ""]
        if f"timer{n}" in graphs:
            L += [f"### timer{n} 그래프 수식 (보이는 그래프, 숨기지 말 것)", "```", graphs[f"timer{n}"], "```",
                  "티커([+] → 티커) Run 칸, '학생에게 이 티커 숨기기' 체크, 아이콘 눌러 재생:", "```", graphs[f"ticker{n}"], "```", ""]
        for c in comps:
            L += [f"**{c}**", "```", cl[c], "```", ""]
    return "\n".join(L)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    cl, graphs, order = build(spec)
    json.dump({"CL": cl, "GRAPH": graphs}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if len(sys.argv) > 3:
        open(sys.argv[3], "w", encoding="utf-8").write(to_markdown(spec, cl, graphs, order))
    print(f"CL {len(cl)}개, 그래프 {len(graphs)}개 생성")
