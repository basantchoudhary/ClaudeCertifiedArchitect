"""Build the prep-course companion (Prep-Course/) and the RAG study page (RAG/).

    python3 CCAR-P/src/build_prepcourse.py

Reads src/prepcourse/m1-*.json (one object per course lesson) and src/rag/rag.json.
Explanations are ours, in plain words; the course text itself is never copied.
Trap links come from src/traps/*.json (a slug with no file is skipped, with a warning).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_domains import CSS as DCSS, q_html  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = "https://cleandataengineering.ai/certifications/claude-certified-architect/CCAR-P/"

CSS = DCSS + """
.lesson { border-top: 2px dashed #d9dce3; margin-top: 2.4em; padding-top: .6em; }
.decides { font-size: 1.08rem; }
.cp { border: 1.5px solid var(--line); border-radius: var(--r); padding: 12px 16px; margin: 12px 0; background: #fff; }
.cp h4 { margin: 0 0 .3em; }
.cp p { margin: .35em 0; }
.cp .lbl { font-weight: 600; }
.screens span { display: inline-block; border: 1.5px solid var(--line); border-radius: 8px; padding: 2px 8px; margin: 2px 4px 2px 0; font-size: .85rem; background: #fff; }
.gloss td:first-child { white-space: nowrap; font-weight: 600; }
.stage { border-top: 2px dashed #d9dce3; margin-top: 2.2em; padding-top: .6em; }
"""


def head(title: str, desc: str, canon: str, depth: int) -> str:
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600&family=Patrick+Hand&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}../CCA-F/Trap-Gym/assets/gym.css">
<style>{CSS}</style>
<link rel="canonical" href="{BASE}{canon}">
</head>
<body>
<main>
"""


def table(t: dict, cls: str = "") -> str:
    h = "".join(f"<th>{x}</th>" for x in t["head"])
    rows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in t["rows"])
    return f'<div class="tablewrap"><table class="{cls}"><tr>{h}</tr>{rows}</table></div>'


def flow(items: list[str]) -> str:
    parts = '<span class="a">→</span>'.join(f'<span class="b">{b}</span>' for b in items)
    return f'<div class="flow">{parts}</div>'


def trap_links(slugs: list[str], traps: dict, prefix: str) -> str:
    out = []
    for s in slugs or []:
        if s in traps:
            out.append(f'<a href="{prefix}Trap-Gym/{s}/">Trap {traps[s]["n"]}: {traps[s]["title"]}</a>')
        else:
            print(f"  warn: no trap file for '{s}'")
    return ("<p><b>Practise the traps:</b> " + " · ".join(out) + "</p>") if out else ""


def lesson_html(L: dict, traps: dict) -> str:
    extra = ""
    if L["n"] == 8:
        L["traps"] = list(dict.fromkeys(L.get("traps", []) + ["layer-the-context", "budget-the-peak", "who-holds-it"]))
        extra = '<div class="box mint"><a href="Model-Context-Map/"><b>Mind map and four worked examples for this lesson</b></a>: model tier, window size, context strategy and the change gate, as one map.<br><a href="Compare-Two-Models/"><b>Comparing two model runs</b></a>: every measure, and what delta, regression signature and variance mean.</div>'
    plain = "".join(f"<p>{p}</p>" for p in L["plain"])
    words = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in L["words"])
    rules = "".join(f"<li>{r}</li>" for r in L["rules"])
    screens = "".join(f"<span>{s}</span>" for s in L["screens"])
    cps = ""
    for c in L.get("checkpoints", []):
        cps += f"""<div class="cp"><h4>{c['name']}</h4>
<p><span class="lbl">What it asks:</span> {c['asks']}</p>
<p><span class="lbl">How to read it:</span> {c['how']}</p>
<p><span class="lbl">The answer:</span> {c['answer']}</p>
<p><span class="lbl">The tempting mistake:</span> {c['trap']}</p></div>"""
    watch = f'<div class="box butter"><b>The failure story, in short:</b> {L["watchout"]}</div>' if L.get("watchout") else ""
    fl = flow(L["flow"]) if L.get("flow") else ""
    return f"""<section class="lesson" id="l{L['n']}">
<h2>Lesson {L['n']:02d} · {L['title']}</h2>
<p class="screens"><b>Course screens:</b> {screens} · {L['minutes']} min in the course · <i>feeds guide lines {', '.join(L['guide'])}</i></p>
<div class="box peri decides"><b>The question this lesson trains:</b> {L['decides']}</div>
{plain}
{fl}
<h3>Words, in plain terms</h3><div class="tablewrap"><table class="gloss">{words}</table></div>
{watch}
{('<h3>The checkpoints, decoded</h3>' + cps) if cps else ''}
<div class="box butter"><b>Rules to carry:</b><ul class="know">{rules}</ul></div>
{extra}
{trap_links(L.get('traps'), traps, '../../')}
</section>"""


def build_module(traps: dict) -> None:
    lessons = []
    for f in sorted((HERE / "prepcourse").glob("m1-*.json")):
        lessons += json.loads(f.read_text())
    lessons.sort(key=lambda x: x["n"])
    toc = " ".join(f'<a href="#l{L["n"]}">{L["n"]:02d} {L["title"]}</a>' for L in lessons)
    mins = sum(L["minutes"] for L in lessons)
    all_slugs = sorted({s for L in lessons for s in L.get("traps", []) if s in traps}, key=lambda s: traps[s]["n"])
    body = "\n".join(lesson_html(L, traps) for L in lessons)
    page = head("CCA-P prep course, Module 1 explained plainly",
                "Anthropic's CCA-P prep course Module 1 (Claude Platform and Solution Design) explained in plain words: what each lesson decides, the checkpoints decoded, and linked exam traps.",
                "Prep-Course/Module-1/", 2) + f"""  <div class="crumbs"><a href="../../">CCA-P start here</a> · <a href="../">Prep course companion</a> · Module 1</div>
  <h1>Module 1: Claude Platform &amp; Solution Design, in plain words</h1>
  <p class="lede">A companion to Anthropic's partner prep course for the Claude Certified Architect – Professional exam. The course is dense and its checkpoint screens are terse, so this page says, lesson by lesson, <b>what decision is being asked</b>, which words carry the clue, and the rule to carry into the exam.</p>
  <p><span class="chip butter">{len(lessons)} lessons</span><span class="chip peri">{mins} course minutes</span><span class="chip mint">{len(all_slugs)} linked exam traps</span></p>
  <div class="box butter"><b>How to use this:</b> open the lesson in the course, then read the matching section here. Everything below is written in our own words. It explains the ideas and does not reproduce the course, its questions or its answer keys. Anthropic's course is the source: take it on the Partner Academy, and check anything that changes against Anthropic's documentation.</div>
  <nav class="toc"><b>Lessons:</b> {toc}</nav>
{body}
  <h2 style="margin-top:2.4em">All the traps this module feeds</h2>
  <p>{' · '.join(f'<a href="../../Trap-Gym/{s}/">{traps[s]["n"]}. {traps[s]["title"]}</a>' for s in all_slugs)}</p>
  <p style="margin-top:3em">Source: Anthropic Partner Academy, <i>Claude Certified Architect – Professional</i>, Module 1. Explanations ours. More modules will be added here as they are studied. · <a href="../">Prep course companion</a> · <a href="../../">CCA-P start here</a></p>
</main>
</body>
</html>
"""
    out = ROOT / "Prep-Course" / "Module-1"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    print(f"Module-1: {len(lessons)} lessons")


def build_hub() -> None:
    mods = [
        ("Module-1/", "Module 1 · Claude Platform & Solution Design", "Four decisions before you build: who owns the work, which pattern, which reference architecture, which entry point. 11 lessons, decoded.", True),
        ("Module-2/", "Module 2 · Enterprise Integration & Production", "Evals, production cost and reliability, sizing, integration, A/B testing. Mind map, diagrams, traps and practice questions.", True),
        (None, "Module 3 · Responsible AI, Safety & Risk", "Not yet studied here.", False),
        (None, "Module 4 · Stakeholder Engagement, Lifecycle & Go-to-Market", "Not yet studied here.", False),
        (None, "Module 5 · Team Enablement & Operational Productivity", "Not yet studied here.", False),
    ]
    rows = "".join(
        f'<tr><td>{"<a href=" + chr(34) + href + chr(34) + "><b>" + t + "</b></a>" if ok else t}</td><td>{d}</td><td>{"Live" if ok else "Planned"}</td></tr>'
        for href, t, d, ok in mods)
    page = head("CCA-P prep course companion", "Plain-words companion to Anthropic's CCA-P prep course, module by module, with exam traps and a RAG study page.",
                "Prep-Course/", 1) + f"""  <div class="crumbs"><a href="../">CCA-P start here</a> · Prep course companion</div>
  <h1>Prep course companion</h1>
  <p class="lede">Anthropic's partner course for the Claude Certified Architect – Professional exam is one module at a time. For each module this section gives a plain-words explanation of every lesson, the checkpoint screens decoded, and links into the exam trap gym.</p>
  <div class="tablewrap"><table><tr><th>Module</th><th>What it covers</th><th>Status</th></tr>{rows}</table></div>
  <h2>Also</h2>
  <ul><li><a href="../RAG/"><b>RAG for the architect</b></a>: the whole retrieval pipeline from zero, with a chooser, a symptom table and practice questions.</li>
  <li><a href="../Trap-Gym/"><b>Trap gym</b></a>: change one fact and watch the winning answer move.</li></ul>
  <p style="margin-top:3em">Explanations ours, written in plain words. Source course: Anthropic Partner Academy. · <a href="../">CCA-P start here</a></p>
</main>
</body>
</html>
"""
    (ROOT / "Prep-Course").mkdir(exist_ok=True)
    (ROOT / "Prep-Course" / "index.html").write_text(page)


def build_rag(traps: dict) -> None:
    f = HERE / "rag" / "rag.json"
    if not f.exists():
        print("rag.json missing, skipped")
        return
    d = json.loads(f.read_text())
    intro = "".join(f"<p>{p}</p>" for p in d["intro"])
    toc = " ".join(f'<a href="#{s["id"]}">{i + 1}. {s["title"]}</a>' for i, s in enumerate(d["stages"]))
    stages = ""
    for i, s in enumerate(d["stages"]):
        plain = "".join(f"<p>{p}</p>" for p in s["plain"])
        fails = ""
        if s.get("fails"):
            fails = "<h3>What it looks like when this stage fails</h3>" + table(
                {"head": ["What you see", "Usual cause here", "Fix"], "rows": s["fails"]})
        opts = ("<h3>Choices</h3>" + table(s["options"])) if s.get("options") else ""
        stages += f"""<section class="stage" id="{s['id']}">
<h2>{i + 1}. {s['title']}</h2>
<div class="box peri decides"><b>The question this stage answers:</b> {s['decides']}</div>
{plain}{opts}{fails}
<div class="box butter"><b>How the exam asks it:</b> {s['exam']}</div>
{trap_links(s.get('traps'), traps, '../')}
</section>"""
    metrics = "".join(f"<li>{m}</li>" for m in d["metrics"])
    qs = "".join(q_html(q, f"R.{i + 1}") for i, q in enumerate(d["questions"]))
    page = head("RAG for the architect: CCA-P study page",
                "Retrieval-augmented generation taught from zero for the Claude Certified Architect – Professional exam: every pipeline stage, a chooser, a symptom table, metrics and practice questions.",
                "RAG/", 1) + f"""  <div class="crumbs"><a href="../">CCA-P start here</a> · RAG</div>
  <h1>{d['title']}</h1>
  <p><span class="chip butter">Guide lines 3.5 and 3.6</span><span class="chip peri">{len(d['stages'])} stages</span><span class="chip mint">{len(d['questions'])} practice questions</span></p>
  {intro}
  <h2>The whole pipeline in one line</h2>{flow(d['pipeline'])}
  <nav class="toc"><b>Stages:</b> {toc}</nav>
{stages}
  <h2 style="margin-top:2.4em">Should it be RAG? The chooser</h2>{table(d['chooser'])}
  <h2>Symptom to stage: where to look first</h2>{table(d['diagnose'])}
  <h2>Measuring it</h2><ul class="know">{metrics}</ul>
  <h2>Practice</h2>{qs}
  <h2>Worked design exercise</h2>
  <p><a href="Design-Exercise/"><b>Mind map: design a RAG pipeline for contracts, a handbook and write-ups</b></a>, with four worked examples.</p>
  <h2>RAG traps in the gym</h2>
  <p>{' · '.join(f'<a href="../Trap-Gym/{s}/">{traps[s]["n"]}. {traps[s]["title"]}</a>' for s in ["retrieval-fit", "live-state-not-snapshot", "chunk-by-structure", "context-before-retrieval", "diagnose-the-stage", "filter-at-retrieval", "cite-or-abstain"] if s in traps)}</p>
  <p style="margin-top:3em">Explanations and questions ours, written fresh. · <a href="../">CCA-P start here</a> · <a href="../Prep-Course/">Prep course companion</a></p>
</main>
</body>
</html>
"""
    (ROOT / "RAG").mkdir(exist_ok=True)
    (ROOT / "RAG" / "index.html").write_text(page)
    print(f"RAG: {len(d['stages'])} stages, {len(d['questions'])} questions")


MAPCSS = """
.mm-root { text-align: center; margin: 18px 0; }
.mm-root span { display: inline-block; border: 2px solid var(--line); border-radius: 16px 22px 14px 20px; padding: 10px 18px; background: var(--butter-w); font-family: 'Patrick Hand', cursive; font-size: 1.25rem; }
.mm-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 16px; align-items: start; }
.mm-br h3 { margin: 0 0 8px; padding: 8px 12px; border: 2px solid var(--line); border-radius: 14px 18px 12px 16px; font-family: 'Patrick Hand', cursive; font-size: 1.15rem; }
.mm-br.peri h3 { background: #e4eaf8; } .mm-br.mint h3 { background: var(--mint-w); } .mm-br.butter h3 { background: var(--butter-w); }
.mm-node { border: 1.5px solid var(--line); border-radius: 12px; padding: 8px 12px; margin: 8px 0; background: #fff; font-size: .93rem; }
.mm-node .h { font-weight: 600; } .mm-node .c { color: var(--muted); font-size: .85rem; }
.mm-node .p { display: inline-block; background: #fff3d6; border-radius: 6px; padding: 1px 8px; margin: 3px 0; font-weight: 600; }
.ex { border: 1.5px solid var(--line); border-radius: var(--r); padding: 12px 16px; margin: 16px 0; }
.ex .doc { background: #f7f8fb; border-radius: 8px; padding: 8px 12px; margin: 8px 0; }
.ex .blk { border-left: 4px solid #a3b5df; padding: 4px 12px; margin: 10px 0; }
.ex .blk .lb { font-weight: 600; } .ex .blk .nt { color: var(--muted); font-size: .9rem; }
.ex .les { background: var(--mint-w); border-radius: 8px; padding: 6px 12px; margin-top: 8px; }
"""


def build_map(traps: dict, jsonname: str, outrel: str, depth: int, crumbs: str, related: list, desc: str, closing: str) -> None:
    f = HERE / "rag" / jsonname
    d = json.loads(f.read_text())
    prem = "".join(f"<p>{p}</p>" for p in d["premise"])
    cols = ""
    for b in d["branches"]:
        nodes = "".join(
            f'<div class="mm-node"><div class="h">{n["head"]}</div>'
            + (f'<div class="c">Clue: {n["clue"]}</div>' if n["clue"] else "")
            + f'<div class="p">{n["pick"]}</div><div>{n["why"]}</div></div>' for n in b["nodes"])
        cols += f'<div class="mm-br {b["color"]}"><h3>{b["name"]}</h3>{nodes}</div>'
    exs = ""
    for e in d["examples"]:
        blks = "".join(f'<div class="blk"><div class="lb">{b["label"]}</div><div>{b["text"]}</div><div class="nt">{b["note"]}</div></div>' for b in e["blocks"])
        exs += f'<div class="ex"><h3>{e["title"]}</h3><p>{e["intro"]}</p><div class="doc">{e["doc"]}</div>{blks}<div class="les"><b>So:</b> {e["lesson"]}</div></div>'
    tpl = "".join(f"<li>{t}</li>" for t in d["template"])
    page = head(d["title"], desc, outrel + "/", depth).replace("</style>", MAPCSS + "</style>") + f"""  <div class="crumbs">{crumbs}</div>
  <h1>{d['title']}</h1>
  <p class="lede">{d['lede']}</p>
  <h2>The idea first</h2>{prem}
  <h2>The map</h2>
  <div class="mm-root"><span>{d['root']}</span></div>
  <div class="mm-grid">{cols}</div>
  <h2>Four examples, so it sticks</h2>{exs}
  <h2>If one fact changed</h2>{table(d['flip'])}
  <h2>How to write the answer in the exam</h2><ol>{tpl}</ol>
  <div class="box butter"><b>Rule to remember:</b> {d['rule']}</div>
  <p>Related traps: {' · '.join(f'<a href="{"../" * depth}Trap-Gym/{t}/">{traps[t]["n"]}. {traps[t]["title"]}</a>' for t in related if t in traps)}</p>
  <p style="margin-top:3em">{closing}</p>
</main>
</body>
</html>
"""
    out = ROOT / outrel
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    print(outrel, "built")


def build_compare(traps: dict) -> None:
    d = json.loads((HERE / "rag" / "compare-models.json").read_text())
    first = "".join(f"<p>{x}</p>" for x in d["first"])
    secs = "".join(f'<h2>{x["title"]}</h2><p>{x["intro"]}</p>{table({"head": x["head"], "rows": x["rows"]})}' for x in d["sections"])
    w = d["worked"]
    steps = "".join(f"<li>{x}</li>" for x in w["steps"])
    exam = "".join(f"<li>{x}</li>" for x in d["exam"])
    toc = " ".join(f'<a href="#sec{i}">{x["title"].split(". ", 1)[-1]}</a>' for i, x in enumerate(d["sections"]))
    secs = "".join(f'<h2 id="sec{i}">{x["title"]}</h2><p>{x["intro"]}</p>{table({"head": x["head"], "rows": x["rows"]})}' for i, x in enumerate(d["sections"]))
    rel = ["threshold-before-data", "bigger-is-not-better", "proxy-metrics", "evidence-before-ship", "measure-fairness"]
    page = head(d["title"], "Every measure used to compare two model runs, in plain words: delta, regression, regression signature, variance, noise floor, cost per success, tail latency, and a worked A versus B example.",
                "Prep-Course/Module-1/Compare-Two-Models/", 3) + f"""  <div class="crumbs"><a href="../../../">CCA-P start here</a> · <a href="../../">Prep course companion</a> · <a href="../">Module 1</a> · Comparing two models</div>
  <h1>{d['title']}</h1>
  <p class="lede">{d['lede']}</p>
  {first}
  <nav class="toc"><b>Sections:</b> {toc} <a href="#worked">Worked example</a> <a href="#exam">On the exam</a></nav>
{secs}
  <h2 id="worked">{w['title']}</h2><p>{w['intro']}</p><ol>{steps}</ol>
  <div class="box mint"><b>So:</b> {w['lesson']}</div>
  <h2 id="exam">How the exam words it</h2><ul class="know">{exam}</ul>
  <div class="box butter"><b>Rule to remember:</b> {d['rule']}</div>
  <p>Related traps: {' · '.join(f'<a href="../../../Trap-Gym/{t}/">{traps[t]["n"]}. {traps[t]["title"]}</a>' for t in rel if t in traps)}</p>
  <p style="margin-top:3em">Explanations ours, in plain words. Figures are illustrative. Topic from Anthropic's partner prep course, Module 1. · <a href="../Model-Context-Map/">Model and context map</a> · <a href="../">Module 1 explained</a></p>
</main>
</body>
</html>
"""
    out = ROOT / "Prep-Course" / "Module-1" / "Compare-Two-Models"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    print("Compare-Two-Models built")


def main() -> None:
    traps = {}
    for f in (HERE / "traps").glob("*.json"):
        t = json.loads(f.read_text())
        traps[t["slug"]] = t
    build_module(traps)
    build_hub()
    build_rag(traps)
    build_map(traps, "design-map.json", "RAG/Design-Exercise", 2,
              '<a href="../../">CCA-P start here</a> · <a href="../">RAG</a> · Design exercise',
              ["chunk-by-structure", "retrieval-fit"],
              "A mind map and four worked examples for designing a RAG pipeline over contracts, handbooks and write-ups: chunk by the document, index by the question.",
              "Explanations and examples ours, in plain words. Exercise idea from Anthropic's partner prep course. · <a href=\"../\">RAG for the architect</a> · <a href=\"../../\">CCA-P start here</a>")
    build_compare(traps)
    build_map(traps, "model-context-map.json", "Prep-Course/Module-1/Model-Context-Map", 3,
              '<a href="../../../">CCA-P start here</a> · <a href="../../">Prep course companion</a> · <a href="../">Module 1</a> · Model and context map',
              ["threshold-before-data", "layer-the-context", "budget-the-peak", "who-holds-it", "bigger-is-not-better", "technique-lightest"],
              "A mind map and four worked examples for choosing a model tier, sizing the context window, picking a context strategy and gating a model change.",
              "Explanations and examples ours, in plain words. Topic from Anthropic's partner prep course, Module 1. · <a href=\"../\">Module 1 explained</a> · <a href=\"../../../\">CCA-P start here</a>")


if __name__ == "__main__":
    main()
