#!/usr/bin/env python3
"""Desmos/Amplify 액티비티 JSON -> 화면별로 읽기 쉬운 Markdown 변환.
사용법: python3 scripts/extract_activity.py activity1.json [출력.md]
입력: 사용자가 직접 내려받은 자기 활동의 JSON (references/browser-automation.md 끝 절)
"""
import json, sys

def doc_text(doc):
    """노트의 리치텍스트(doc JSON 문자열)를 평문으로. 수식은 `...`로 감쌈."""
    try:
        d = json.loads(doc) if isinstance(doc, str) else doc
    except Exception:
        return str(doc)
    out = []
    def walk(n):
        t = n.get("type")
        if t == "text":
            out.append(n.get("text", ""))
        elif t == "mq":
            out.append("`" + "".join(c.get("text", "") for c in n.get("content", [])) + "`")
            return
        for c in n.get("content", []) or []:
            walk(c)
        if t in ("paragraph", "heading", "listItem"):
            out.append("\n")
    walk(d)
    return "".join(out).strip()

def graph_exprs(state):
    lines = []
    for e in (state or {}).get("expressions", {}).get("list", []):
        typ = e.get("type")
        if typ == "expression" and e.get("latex"):
            extra = []
            if e.get("hidden"): extra.append("hidden")
            if e.get("showLabel") and e.get("label"): extra.append(f"label: {e['label']}")
            if e.get("sliderBounds"): extra.append("slider")
            lines.append(e["latex"] + (f"    ({', '.join(extra)})" if extra else ""))
        elif typ == "folder":
            lines.append(f"[folder: {e.get('title','')}]")
        elif typ == "text" and e.get("text"):
            lines.append(f"[text: {e['text']}]")
        elif typ == "table":
            cols = [c.get("latex", "") + "=" + str(c.get("values", [])) for c in e.get("columns", [])]
            lines.append("[table] " + " | ".join(cols))
    t = (state or {}).get("expressions", {}).get("ticker") or (state or {}).get("ticker")
    if t and t.get("handlerLatex"):
        lines.append(f"[ticker] {t['handlerLatex']}" + (f"  (간격 {t['minStepLatex']}ms)" if t.get("minStepLatex") else "") + ("  (playing)" if t.get("playing") else ""))
    return lines

def components(node):
    """레이아웃 트리를 돌며 (종류, 데이터) 나열."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "linearlayout":
                for c in v.get("components", []):
                    yield from components(c)
            elif isinstance(v, dict) and ("id" in v or "alias" in v):
                yield k, v
            else:
                yield from components(v)
    elif isinstance(node, list):
        for c in node:
            yield from components(c)

def main():
    src = sys.argv[1]
    data = json.load(open(src, encoding="utf-8"))
    # 받은 때에 따라 customLesson이나 content 아래에 steps가 있다
    lesson = data.get("customLesson") or data.get("content") or data
    md = [f"# {lesson.get('title','(제목 없음)')}", ""]
    for i, step in enumerate(lesson.get("steps", []), 1):
        md.append(f"## 화면 {i}: {step.get('title','')}")
        if step.get("script"):
            md += ["", "**[화면 CL]**", "```", step["script"].rstrip(), "```"]
        for kind, c in components(step.get("root", {})):
            alias = c.get("alias", "(이름없음)")
            md += ["", f"### {alias}  — `{kind}`"]
            if c.get("doc"):
                md += ["내용:", "> " + doc_text(c["doc"]).replace("\n", "\n> ")]
            elif c.get("text"):
                md += ["내용:", "> " + c["text"].replace("\n", "\n> ")]
            if c.get("label"):
                md += [f"버튼 이름: {c['label']}"]
            if kind == "exhibit/image":
                md += [f"그림: {c.get('alt') or '(대체 텍스트 없음)'} — {c.get('img', '')}"]
            if kind == "sketch" and isinstance(c.get("background"), dict) and c["background"].get("img"):
                md += [f"그림판 배경: {c['background']['img']}" + (f"  (비율 {c['aspectRatio']})" if c.get("aspectRatio") else "")]
            if kind == "reorder" and c.get("itemIds"):
                md += ["정답 순서(itemIds): " + ", ".join(c["itemIds"]) + f"  (hasAnswerKey={c.get('hasAnswerKey')})"]
            if kind == "table":
                md += ["표 머리글: " + json.dumps(c.get("columnHeaders"), ensure_ascii=False),
                       "열 종류: " + json.dumps(c.get("columnTypes"), ensure_ascii=False),
                       "셀: " + json.dumps(c.get("cells", c.get("rows")), ensure_ascii=False)[:1500]]
            if c.get("prompt"):
                md += ["질문: " + str(c["prompt"])]
            for key in ("choices", "items", "cards"):
                if c.get(key):
                    md += [f"{key}: " + json.dumps(c[key], ensure_ascii=False)[:1500]]
            if c.get("calculatorState"):
                ex = graph_exprs(c["calculatorState"])
                if ex:
                    md += ["그래프 수식:", "```"] + ex + ["```"]
            if c.get("script"):
                md += ["CL:", "```", c["script"].rstrip(), "```"]
        md.append("")
    text = "\n".join(md)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w", encoding="utf-8").write(text)
    else:
        print(text)

if __name__ == "__main__":
    main()
