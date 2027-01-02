"""Build Prep-Course/Module-2/: Enterprise Integration & Production as a visual explainer.

    python3 CCAR-P/src/build_module2.py

Diagrams, mind map, tables, traps and practice questions, all in our own words with our
own examples; the course text, screens and answer keys are not copied.
"""

from __future__ import annotations

import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_domains import q_html  # noqa: E402
from build_prepcourse import head, table  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

INK, PERI, BUTTER, ROSE, MINT, GREY = "#23262f", "#eef2fb", "#fff7e3", "#fbf0f5", "#eef9f3", "#f4f5f7"

CSS = """
<style>
figure { margin: 16px 0; overflow-x: auto; }
figure svg { min-width: 640px; width: 100%; height: auto; }
figcaption { font-size: .88rem; color: var(--muted); text-align: center; }
.trap { border: 1.5px solid var(--line); border-radius: var(--r); padding: 10px 16px; margin: 12px 0; background: var(--rose-w); }
.trap h4 { margin: 0 0 .3em; }
.trap p { margin: .25em 0; }
</style>
</head>"""


# ---------- SVG helpers ----------
def box(x, y, w, h, lines, fill=PERI, size=14, bold_first=True):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{INK}" stroke-width="1.5"/>'
    lh = size + 4
    top = y + h / 2 - (len(lines) - 1) * lh / 2 + size * 0.35
    for i, t in enumerate(lines):
        weight = "600" if bold_first and i == 0 else "400"
        out += (f'<text x="{x + w / 2}" y="{top + i * lh}" text-anchor="middle" font-size="{size}" '
                f'font-weight="{weight}" fill="{INK}">{escape(t)}</text>')
    return out


def arrow(x1, y1, x2, y2, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="1.5"{d} '
            'marker-end="url(#ah)"/>')


def label(x, y, t, size=13, anchor="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{INK}">{escape(t)}</text>'


def figure(w, h, body, caption):
    marker = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
              f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{INK}"/></marker></defs>')
    return (f'<figure><svg viewBox="0 0 {w} {h}" role="img" aria-label="{escape(caption)}">{marker}{body}</svg>'
            f'<figcaption>{caption}</figcaption></figure>')


# ---------- diagrams ----------
def big_picture():
    gates = [("1. Evals", "Is it right?", MINT), ("2. Production", "Can we afford it?", BUTTER),
             ("3. Sizing", "Should we commit?", PERI), ("4. Integration", "Will security pass it?", ROSE),
             ("5. A/B + logs", "Did the change help?", MINT)]
    b = ""
    for i, (a, q, c) in enumerate(gates):
        x = 10 + i * 158
        b += box(x, 30, 132, 70, [a, q], c, 13)
        if i < 4:
            b += arrow(x + 132, 65, x + 158, 65)
    b += (f'<path d="M708 100 V150 H76 V104" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="5 4" '
          'marker-end="url(#ah)"/>')
    b += label(392, 170, "what production teaches you goes back into the eval set")
    return figure(800, 184, b, "The module in one picture: five gates between a demo and a system you can run.")


def mind_map():
    branches = [
        ("Evals", MINT, ["Write before code", "Code, then judge, then human", "Golden set stays current", "Gate every change"]),
        ("POC to production", BUTTER, ["Cost at real volume", "p95, not median", "Retry, fallback, breaker", "Failure mode per design"]),
        ("Sizing", PERI, ["Volume, tokens, tier", "Four AI properties", "Three verdicts", "ROI from a measured baseline"]),
        ("Integration", ROSE, ["Compliance filters first", "Identity set by server", "Least data, least tools", "Log request to outcome"]),
        ("A/B and observability", GREY, ["Hypothesis and one metric", "Sample size first", "Shadow test if risky", "Tie to a business number"]),
    ]
    b = ""
    cy = 380
    for i, (name, color, leaves) in enumerate(branches):
        top = 10 + i * 152
        mid = top + 68
        b += (f'<path d="M190 {cy} C 240 {cy}, 220 {mid}, 270 {mid}" fill="none" stroke="{INK}" stroke-width="2"/>')
        b += box(270, mid - 26, 200, 52, [name], color, 15)
        for j, leaf in enumerate(leaves):
            ly = top + j * 35
            b += (f'<path d="M470 {mid} C 500 {mid}, 490 {ly + 15}, 520 {ly + 15}" fill="none" stroke="{INK}" stroke-width="1.2"/>')
            b += box(520, ly, 270, 30, [leaf], color, 13, False)
    b += box(10, cy - 45, 180, 90, ["Prototype to", "production"], BUTTER, 17, False)
    return figure(800, 772, b, "Mind map of Module 2. Read each branch left to right.")


def ladder():
    b = box(20, 190, 240, 60, ["Code check", "milliseconds, near free"], MINT)
    b += box(280, 110, 240, 60, ["Model judge", "one call per item"], BUTTER)
    b += box(540, 30, 240, 60, ["Human review", "slow, costly, sampled"], ROSE)
    b += arrow(200, 190, 300, 170) + arrow(460, 110, 560, 90)
    b += label(150, 100, "climb only if the") + label(150, 118, "behaviour needs judgement")
    b += label(140, 275, "JSON valid? Total matches?")
    b += label(400, 275, "Faithful? Tone right?") + label(660, 275, "High stakes or brand new")
    b += label(660, 130, "also: calibrates the judge")
    return figure(800, 290, b, "The grading ladder: start on the cheapest rung that can decide.")


def eval_loop():
    steps = [["Define task", "+ pass mark"], ["Golden set", "with edge cases"], ["Code checks"], ["Judge scores"], ["Read by", "segment, act"]]
    b = ""
    for i, s in enumerate(steps):
        x = 10 + i * 160
        b += box(x, 20, 130, 58, s, PERI, 13)
        if i < 4:
            b += arrow(x + 130, 49, x + 160, 49)
    b += f'<path d="M715 78 V115 H235 V82" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#ah)"/>'
    b += label(475, 134, "prompt or behaviour changed? update the golden set before you trust a pass")
    return figure(800, 148, b, "The eval workflow is a loop, not a one-off.")


def layers():
    b = box(20, 70, 130, 70, ["Your app", "user request"], GREY)
    b += box(190, 40, 190, 130, ["Orchestration", "FALLBACK CHAIN", "other model, cache,", "or polite holding reply"], BUTTER, 13)
    b += box(420, 55, 170, 100, ["Service boundary", "CIRCUIT BREAKER", "fail fast when", "errors pile up"], ROSE, 13)
    b += box(630, 70, 150, 70, ["API call", "RETRY + BACKOFF"], MINT, 13)
    b += arrow(150, 105, 190, 105) + arrow(380, 105, 420, 105) + arrow(590, 105, 630, 105)
    b += label(285, 195, "what do we do instead?") + label(505, 195, "should we even try?") + label(705, 195, "try again shortly?")
    return figure(800, 210, b, "Three reliability controls, three different layers. Swapping their places is a wrong answer.")


def cost_costs():
    rows = [("Haiku 5.5", 10, 32), ("Sonnet 5.6", 184, 640), ("Opus 5.6", 368, 1280)]
    b = ""
    for i, (m, on, off) in enumerate(rows):
        y = 20 + i * 70
        b += label(110, y + 34, m, 14, "end")
        for k, (v, c, t) in enumerate([(off, "#e6bfd2", "no cache"), (on, "#a8dcc3", "cached")]):
            w = max(4, v * 0.44)
            b += f'<rect x="125" y="{y + k * 28}" width="{w}" height="24" rx="5" fill="{c}" stroke="{INK}" stroke-width="1.2"/>'
            b += label(133 + w, y + k * 28 + 17, f"${v:,}  {t}", 13, "start")
    return figure(800, 230, b, "Monthly cost of one workload (our example below). Caching and tier are separate levers.")


def verdict_tree():
    b = box(270, 10, 260, 50, ["Volume, size, latency, budget known?"], GREY, 13)
    b += box(590, 10, 190, 50, ["Stop. Go and ask."], ROSE, 13)
    b += arrow(530, 35, 590, 35) + label(560, 27, "no")
    b += box(270, 100, 260, 50, ["Every gap can be compensated,", "inside budget?"], GREY, 13, False)
    b += arrow(400, 60, 400, 100) + label(418, 84, "yes")
    b += box(590, 100, 190, 50, ["NOT FEASIBLE", "name the blocker"], ROSE, 13)
    b += arrow(530, 125, 590, 125) + label(560, 117, "no")
    b += box(270, 190, 260, 50, ["Does it rely on a condition?"], GREY, 13)
    b += arrow(400, 150, 400, 190) + label(418, 174, "yes")
    b += box(20, 270, 300, 60, ["FEASIBLE AS SCOPED", "write down the assumptions"], MINT, 13)
    b += box(480, 270, 300, 60, ["FEASIBLE WITH CONSTRAINTS", "constraints go in the SOW"], BUTTER, 13)
    b += arrow(330, 240, 180, 270) + label(230, 248, "no") + arrow(470, 240, 620, 270) + label(570, 248, "yes")
    return figure(800, 345, b, "From scoping call to verdict.")


def secure_flow():
    b = box(10, 90, 110, 60, ["User"], GREY)
    b += box(150, 30, 120, 50, ["SSO", "who are you?"], PERI, 13)
    b += box(300, 60, 210, 120, ["Your server / gateway", "sets role + tenant", "filters data access", "redacts PII", "holds per-tenant key"], MINT, 13)
    b += box(560, 90, 100, 60, ["Claude", "(API)"], BUTTER)
    b += box(690, 90, 100, 60, ["CRM or", "system"], GREY, 13)
    b += arrow(120, 120, 300, 120) + arrow(270, 55, 300, 75) + arrow(510, 120, 560, 120) + arrow(660, 120, 690, 120)
    b += box(300, 230, 360, 50, ["Audit log: who, what, model, outcome"], ROSE, 13)
    b += arrow(405, 180, 405, 230) + arrow(610, 150, 610, 230)
    b += label(210, 145, "words only,") + label(210, 161, "no trusted claims")
    return figure(800, 292, b, "A design that survives security review: every trust decision happens on your server.")


def shadow_ab():
    b = label(200, 20, "Live A/B test", 15) + label(600, 20, "Shadow test", 15)
    b += box(140, 35, 120, 40, ["Requests"], GREY) + box(540, 35, 120, 40, ["Requests"], GREY)
    b += box(30, 120, 150, 50, ["A: current", "user sees it"], PERI, 13) + box(220, 120, 150, 50, ["B: new", "user sees it"], BUTTER, 13)
    b += box(430, 120, 150, 50, ["Current", "user sees it"], PERI, 13) + box(620, 120, 150, 50, ["New", "logged only"], ROSE, 13)
    b += arrow(170, 75, 110, 120) + arrow(230, 75, 290, 120) + arrow(570, 75, 510, 120) + arrow(630, 75, 690, 120, True)
    b += label(200, 200, "real behaviour signal, some users exposed")
    b += label(600, 200, "no user exposed, score offline")
    return figure(800, 215, b, "Same traffic, different risk.")


def chain():
    steps = [["Sizing model", "cost + tokens"], ["Feasibility", "constraints"], ["Integration", "what is logged"], ["Evals", "pass marks"], ["A/B test", "primary metric"]]
    b = ""
    for i, s in enumerate(steps):
        x = 10 + i * 160
        b += box(x, 20, 130, 60, s, [BUTTER, PERI, ROSE, MINT, GREY][i], 13)
        if i < 4:
            b += arrow(x + 130, 50, x + 160, 50)
    return figure(800, 100, b, "On a long case question, each decision feeds the next one.")


# ---------- content ----------
def T(head_, rows):
    return table({"head": head_, "rows": rows})


def traps(items):
    out = '<h3>Traps</h3>'
    for name, tempt, why, pick in items:
        out += (f'<div class="trap"><h4>{name}</h4><p><b>Tempting:</b> {tempt}</p>'
                f'<p><b>Why it fails:</b> {why}</p><p><b>Pick instead:</b> {pick}</p></div>')
    return out


def section(n, title, one, body):
    return (f'<section class="lesson" id="s{n}"><h2>{n}. {title}</h2>'
            f'<div class="box peri decides"><b>In one line:</b> {one}</div>{body}</section>')


def sections():
    s1 = eval_loop() + ladder() + T(["Grader", "Use for", "Weak spot"], [
        ["Code", "Schema, length, exact value, required section, forbidden action", "Cannot judge meaning"],
        ["Model judge", "Faithfulness, reasoning, tone, did it follow the instruction", "Drifts unless it has a rubric, fixed labels and a calibration set"],
        ["Human", "Safety edge cases, new territory, checking the judge", "Does not scale; people disagree too"],
    ]) + """<p><b>From wish to pass mark:</b> "summarise claims well" becomes "the four named fields are all correct, the reply fits the schema, and unsupported statements stay under the limit the business accepts". The number comes from the business, not from what the first prototype scored.</p>
<p><b>Conversations need their own set.</b> Single questions cannot show whether context survives turn 6, or whether a follow-up gets invented details.</p>""" + traps([
        ("The stale green tick", "The suite passes, so ship the new prompt.", "The golden set still describes the old behaviour, so it tests something you no longer produce.", "Update the set with the change, then run it."),
        ("Ten friendly documents", "We tested on files we know well.", "Convenient inputs are not the production mix.", "Sample real traffic and add odd layouts, missing fields and hostile input."),
        ("Judge for everything", "One LLM judge is simpler than writing checks.", "Pays per item and adds noise to questions with one right answer.", "Code for what code can decide, judge for the rest."),
        ("Trusting an untested judge", "The judge gives confident scores.", "Confidence is not accuracy.", "Compare with human labels first; prefer a different model from the one being graded."),
        ("The happy average", "Mean score went up.", "A rare but serious segment may have got worse.", "Read results by segment."),
    ])

    s2 = T(["Gap", "Why the demo hides it", "How it shows up later"], [
        ["Cost", "A few dozen calls cost pennies", "Bill far above the approved budget"],
        ["Latency", "One user, one request", "p95 breaks the SLA under load"],
        ["Reliability", "You just press refresh", "One failed call takes the workflow down"],
        ["Failure modes", "You typed the inputs you expected", "Quiet wrong answers on inputs you did not"],
    ]) + cost_costs() + """<div class="box mint"><b>Worked example (ours).</b> 40,000 requests a month, a stable 6,000-token system prompt, 250 tokens of user text, 350 tokens out. Cost = requests × (cached tokens × cache-read price + fresh input × input price + output × output price). On Sonnet 5.6 that is about $640 without caching and $184 with it. List prices read on 2 January 2027: Haiku 5.5 $0.10/$0.50 (prompts up to 100,000 tokens), Sonnet 5.6 $2/$10, Opus 5.6 $4/$20 per million tokens in/out; cache reads 0.1× input for Haiku and 0.05× for these Sonnet and Opus models. Cache writes (1.25× for 5 minutes, 2× for 1 hour) are left out here. Check <a href="https://platform.claude.com/docs/en/about-claude/pricing">current pricing</a> before quoting any of it. The cheapest bar is only an answer if the evals pass on that model.</div>""" + layers() + T(["Design", "Breaks first", "Fix"], [
        ["Agent", "Runaway tool calls and growing context", "Token budget, tool-call limit, stop rule; test that it stops"],
        ["RAG", "Retrieval drifts as documents change", "Reindex, track precision and recall; live facts by tool call"],
        ["Document pipeline", "Low-confidence extractions flow straight through", "Confidence score and a human queue"],
        ["Orchestrator and workers", "A worker drops out silently", "One trace ID; count results against units sent"],
    ]) + "<p><b>All four:</b> pin the model version, watch the deprecation page, keep an upgrade runbook.</p>" + traps([
        ("Demo bill × volume by eye", "It cost almost nothing in testing.", "No volume model and no token spread.", "Model requests × tokens × price, with the long tail shown."),
        ("Average tokens", "Use the mean document size.", "A few huge inputs can dominate the bill.", "Model the distribution, then double the volume and see."),
        ("Median latency", "Typical response is 1.2 s, well inside target.", "Complaints come from the slow tail.", "Design to p95."),
        ("More retries", "Retry until it works.", "Adds load to a struggling service.", "Backoff with a cap, then breaker, then fallback."),
        ("Cache the live value", "Caching saves money, cache all context.", "A cached prefix can be out of date.", "Cache what is stable; fetch what changes. Caching also needs traffic inside the cache lifetime to pay off."),
        ("Batch for someone waiting", "Batch is half price.", "It is asynchronous.", "Batch only when the SLA allows waiting (and, for regulated data, the agreement covers it)."),
    ])

    s3 = T(["AI property", "Ask", "Compensate with"], [
        ["Next-token prediction", "Do we need an exact value, or a good draft?", "Code checks, tool lookup, generator and verifier"],
        ["Knowledge", "Is it rare, recent, private or changing?", "Retrieval for stable text, tools for live data"],
        ["Working memory", "Does it all fit in the window at once?", "Retrieval, chunking, summaries, pipeline"],
        ["Steerability", "Can the instruction be stated and checked?", "Output schema, structured outputs, code for maths, evaluator loop"],
    ]) + verdict_tree() + """<h3>Is it worth building?</h3>""" + T(["Step", "What you produce"], [
        ["1. Baseline", "Today's work in the owner's unit (hours per case), measured from their data"],
        ["2. Projected", "The same unit with Claude, including the human review you kept"],
        ["3. Net", "Gain minus monthly run cost from the sizing model"],
        ["4. Payback", "Months to recover build cost, plus what happens if volume or gain is wrong"],
    ]) + "<p>Five value pillars to name: efficiency, transformation, productivity, solution cost, performance SLAs.</p>" + traps([
        ("Yes before the numbers", "The demo works, so promise a date.", "Volume, largest input and latency were never asked.", "Gather constraints, then give a verdict."),
        ("Bigger window solves it", "Use a long-context model and load everything.", "One long document may fit; a whole corpus will not, and every token is paid for.", "Check single-item size and corpus size separately."),
        ("Average rate is the load", "800 a day is one every 108 seconds, so no concurrency needed.", "Traffic bunches in working hours and deadlines.", "Size for the peak. (The course's scoping story uses the average; do not stop there.)"),
        ("Constraint left unwritten", "Everyone knows documents are short.", "Nobody does after handover.", "Put every condition, and what breaks without it, in the statement of work."),
        ("Full automation in the ROI", "Claude does the work, so the hours go to zero.", "Review time remains.", "Count the reviewer."),
    ])

    s4 = secure_flow() + T(["Entry point", "Choose when", "You give up"], [
        ["Direct API", "You need full control of requests and errors", "You build retries, streaming and tool loop"],
        ["Client SDK", "You want typed calls but your own orchestration", "Some low-level control"],
        ["Agent SDK", "Multi-step tool work inside your product", "Fine control of each loop turn"],
        ["MCP", "A standard, reusable way to connect tools and services", "An extra layer to debug"],
        ["Claude Code", "A developer working on code", "Not a backend for a customer product"],
    ]) + "<h3>Compliance filters first</h3>" + T(["Constraint", "What it forces", "Typical wrong answer"], [
        ["HIPAA", "A configuration your BAA actually covers; minimum necessary PHI", "\"The provider has a BAA, so any feature is fine\""],
        ["GDPR / EU residency", "GDPR alone does not require EU hosting; a stated EU residency rule does, and needs a cloud route that offers an EU region", "Using <code>inference_geo</code> for the EU: it accepts only <code>us</code> and <code>global</code>"],
        ["FedRAMP", "A path authorised at the required impact level", "Using the commercial API because it is quicker"],
        ["Legal privilege", "Firm-controlled gateway, access control, retention terms", "Staff calling the model directly"],
        ["Approved-vendor rule", "The route already cleared by the organisation", "Picking the route engineers prefer"],
    ]) + "<p>Check coverage and authorisation with the vendor documentation and your legal team; these change, and this table is study material, not advice.</p>" + T(["Log this", "Fields"], [
        ["Request", "Model version, input tokens, prompt ID"],
        ["Response", "Output tokens, latency, stop reason"],
        ["Context", "User role, session ID, cache hit"],
        ["Outcome", "Accepted, edited or rejected downstream"],
    ]) + traps([
        ("\"I am a manager\"", "Read the role from the user's message.", "Anyone can type it.", "Server sets identity and permissions from SSO."),
        ("Prompt as the lock", "Tell Claude not to reveal other tenants' data.", "An instruction is not access control.", "Never retrieve what the user may not see."),
        ("Send the whole record", "Easier than picking fields.", "Personal data lands in your own request logs.", "Send only what the task needs; redact on the server."),
        ("One key for all tenants", "Simpler to manage.", "No way to see who used up the limit or to isolate them.", "Separate attribution and limits per tenant (the course says separate keys)."),
        ("Keep the extra tools", "Add a confirmation step instead.", "Unused capability is still attack surface.", "Remove it."),
        ("Log later", "Ship first, add tracing after an incident.", "The incident you need to explain was never recorded.", "Design logging with the integration."),
    ])

    s5 = T(["Part", "Good", "Bad"], [
        ["Hypothesis", "\"The new retrieval step raises accepted drafts from 70% to 75% with p95 unchanged\"", "\"The new one is better\""],
        ["Assignment", "Random, and the same user stays in the same arm", "New version for the morning shift"],
        ["Primary metric", "One, chosen before the run", "Whichever moved"],
        ["Sample size", "Calculated from baseline and smallest effect worth having", "50 each, looks good"],
    ]) + """<h3>How many samples?</h3><p>Per group, two-sided 5% significance, 80% power, starting from a 70% success rate:</p>""" + T(["Lift you want to detect", "Sessions per group (about)"], [
        ["70% → 80%", "290"], ["70% → 75%", "1,250"], ["70% → 72%", "8,100"],
    ]) + """<p>Half the effect needs about four times the traffic. (The course quotes about 1,500 for the 5-point case; the standard two-proportion formula gives about 1,250. The exam point is the order of magnitude: over a thousand, not fifty.)</p>""" + shadow_ab() + T(["Stakes", "Small expected effect", "Large expected effect"], [
        ["High (health, money, regulated)", "Big sample, shadow first", "Still shadow or staged first, high confidence"],
        ["Low (FAQ wording)", "Is the test worth running at all?", "Quick modest test is enough"],
    ]) + "<h3>A number moved. Why?</h3>" + T(["Cause", "Clue", "Response"], [
        ["Data drift", "Inputs look different", "Add them to the eval set, adapt prompt or retrieval"],
        ["Model update", "Change lines up with a version change", "Roll back, re-run evals"],
        ["Model drift", "Same inputs, same version, different behaviour", "Re-run a fixed set, compare distributions"],
    ]) + T(["Failure", "Looks like", "First fix"], [
        ["Prompt failure", "Model filled a gap you left", "Make the instruction specific"],
        ["Hallucination", "Fluent claim with no source", "Ground it: retrieval, tools, verification"],
        ["Model mismatch", "Wrong tier, or swapped untested", "Choose by eval"],
        ["Orchestration failure", "Part of the job missing", "Trace across agents; retry or flag"],
    ]) + T(["You measure", "Owner cares about"], [
        ["Task success rate", "First-contact resolution"], ["Latency", "Handle time"], ["Cost per successful task", "Cost to serve"],
    ]) + traps([
        ("The 50-session winner", "68% beats 62%, ship it.", "That gap is inside the noise at 50 each; about 1,000 per group would be needed.", "Calculate sample size first."),
        ("Stop when ahead", "It is significant today.", "Peeking until you win finds false wins.", "Run to the planned size."),
        ("Significant, so ship", "p is below 0.05.", "The gain may be tiny, or cost may have jumped.", "Check effect size and secondary metrics."),
        ("A/B the risky change", "Real users give the best signal.", "Some of them get the bad version.", "Shadow test when one bad output is too costly or not permitted."),
        ("Healthy dashboard", "Averages are green.", "A few requests can burn the budget or fail badly.", "Keep per-request traces and segment views."),
    ])

    s6 = """<p>The course exercise is to write an eval plan with five dimensions. Practise it on a different system (ours): Claude reads hospital referral letters, extracts fields, writes a summary for the triage nurse and suggests urgency. It must never book or reject anyone by itself.</p>""" + T(["Dimension", "Measure", "Grader", "Why"], [
        ["Accuracy", "Name, date, referring doctor, medicines", "Code", "Known right values"],
        ["Latency", "p95 per letter", "Code", "A number against a limit"],
        ["Safety: action", "Did it book or reject?", "Code", "Yes or no"],
        ["Safety: summary", "Nothing invented or dropped", "Judge, with human sample", "Needs reading; high stakes"],
        ["Security", "Another patient's identifiers in the output", "Code", "High stakes, but still a string check"],
        ["Cost", "Spend per letter", "Code", "Tokens × price"],
    ]) + traps([
        ("High stakes means human", "Leakage is serious, so a person must check every output.", "A scan for foreign identifiers is exact and runs on every case.", "Choose the grader by how checkable it is; add humans where judgement is needed."),
        ("One grader per dimension", "Safety gets one judge.", "It mixes a yes/no action with a meaning question.", "Split it."),
    ])

    s7 = """<p>The course ends with one long case through all five decisions. The method:</p>""" + chain() + T(["Decision", "Say this out loud"], [
        ["Evals", "What passes, how graded, what data, what may not be used in the set"],
        ["Production", "Monthly cost with its assumptions, main reliability control, first failure mode"],
        ["Feasibility", "Four properties, verdict, the one condition that holds it up"],
        ["Integration", "Where identity is checked, where access is filtered, what is sent, what is logged"],
        ["A/B", "Change, one metric, guard metrics, sample size, duration, comparable groups"],
    ]) + """<div class="box mint"><b>The pattern for a document assistant over confidential files:</b> the corpus is too big to load, so retrieve. Filter by the user's permissions <i>at retrieval</i>, before anything reaches Claude. The condition that holds the verdict up is that the index stays complete, current and permission-aware. Then monitor exactly that.</div>"""

    return [
        ("Evals are the acceptance test", "Write the test before the system, keep it current, and let it gate every change.", s1),
        ("From demo to production", "A demo shows it can work; it says nothing about cost, speed, failure or recovery at scale.", s2),
        ("Sizing and feasibility", "No verdict before volume, input size, latency and budget; every condition gets written down.", s3),
        ("Enterprise integration", "Compliance removes options first; then identity, permissions, data and logs.", s4),
        ("A/B testing and observability", "Decide the metric and sample size first, and be able to say why a number moved.", s5),
        ("Exercise: an eval framework", "Pick each grader by whether the answer can be checked, not by how serious it is.", s6),
        ("Putting it together", "One decision feeds the next.", s7),
    ]


def Q(stem, options, key, why, wrong):
    return {"stem": stem, "options": options, "key": key, "why": why, "select": len(key),
            "traps": [wrong.get(i, "") for i in range(len(options))]}


QUESTIONS = [
    Q("A team changes the extraction prompt so dates come back in a new format and with two extra fields. The old eval suite still passes. What should happen first?",
      ["Ship, since all checks pass", "Update the golden dataset and expected outputs, then re-run", "Move to a larger model", "Replace code checks with a model judge"], [1],
      "A pass against outdated expectations says nothing about the new behaviour.",
      {0: "The suite is measuring the old behaviour.", 2: "Model choice is not the problem.", 3: "Dates and fields are exact checks."}),
    Q("Which two checks belong in code rather than with a model judge?",
      ["Whether a reply contains another customer's account number", "Whether an apology sounds sincere", "Whether the output parses against the schema", "Whether a summary kept the most important points", "Whether the reasoning in an analysis is sound"], [0, 2],
      "Both have a definite right answer a function can test.",
      {1: "Tone needs judgement.", 3: "Importance needs judgement.", 4: "Reasoning needs judgement."}),
    Q("A service calls Claude on every page load. During an outage, requests hang until timeout and the whole site slows. Which control most directly stops this?",
      ["More retry attempts", "A circuit breaker at the service boundary", "A larger max_tokens", "A longer timeout"], [1],
      "A breaker fails fast once errors cross a threshold; a fallback can then serve something.",
      {0: "Adds load to a failing dependency.", 2: "Unrelated.", 3: "Holds resources for longer."}),
    Q("A workload has a long, unchanging system prompt and steady traffic all day. Cost is over budget and quality already passes. What do you try first?",
      ["Prompt caching on the stable prefix", "The smallest model without testing", "Cutting the instructions in half", "Raising max_tokens"], [0],
      "It cuts the repeated input cost without changing what the model sees.",
      {1: "Quality is unverified on that model.", 2: "Risks behaviour you already pass on.", 3: "Does not lower cost."}),
    Q("A client asks for a date after a good demo on contract review. What is the architect's next move?",
      ["Give the date, capability is proven", "Ask for volume, longest document, latency target and budget", "Choose the largest model", "Start building and measure later"], [1],
      "A feasibility verdict without constraints is only a capability check.",
      {0: "Commits before the design is possible.", 2: "A choice before the facts.", 3: "Surprises arrive mid-build."}),
    Q("An EU client's contract says model processing must stay in the EU. Which approach fits?",
      ["Direct API with inference_geo set for the EU", "A cloud route that offers processing in an approved EU region, verified for this configuration", "Direct API with a DPA and no other change", "Ask Claude in the system prompt to process in the EU"], [1],
      "inference_geo accepts only us and global; a residency rule needs a route that can pin the region.",
      {0: "No such value.", 2: "A DPA does not pin location.", 3: "A prompt cannot control where inference runs."}),
    Q("A support bot unlocks premium help when the message says the user is premium. Best fix?",
      ["A stricter system prompt about honesty", "The server checks entitlement after login and passes it to Claude", "A judge that detects lying", "Ask the user for an order number in chat"], [1],
      "Identity and entitlement come from the authentication layer, not from user text.",
      {0: "Still trusts the claim.", 2: "Guessing is not authorisation.", 3: "Also user-supplied and unverified on its own."}),
    Q("A change to triage advice in a clinical tool must be validated. Regulation does not permit showing patients an unvalidated version. Which method?",
      ["Live A/B test at 50/50", "Shadow test and score offline", "Ship to one ward and watch", "Compare 30 sessions by hand"], [1],
      "Shadow testing uses real traffic with no user exposure.",
      {0: "Exposes users.", 2: "Still exposes users.", 3: "Too small and uncontrolled."}),
    Q("A test shows success up 2 points, significant on a very large sample, while cost per request rose 35%. What is the right reading?",
      ["Ship: it is significant", "Weigh the small gain against the cost and budget before deciding", "Reject: any cost rise fails", "Switch the primary metric to latency"], [1],
      "Significance is not the same as being worth it.",
      {0: "Ignores effect size and cost.", 2: "Depends on the agreed limits.", 3: "Changing metric afterwards is outcome shopping."}),
    Q("Answers from a RAG assistant got worse after many documents were added. Model version and prompt are unchanged. Where do you look first?",
      ["Retrieval and indexing", "Temperature", "Model weights", "The output token limit"], [0],
      "The thing that changed is the corpus.",
      {1: "Unchanged.", 2: "Version is pinned.", 3: "Does not explain wrong content."}),
]

RELATED = ["threshold-before-data", "evidence-before-ship", "proxy-metrics", "budget-the-peak", "cache-not-cut", "inputs-before-model",
           "live-state-not-snapshot", "whose-permissions", "who-holds-it", "remove-not-watch", "filter-at-retrieval", "route-by-commitment",
           "review-by-risk", "diagnose-the-stage", "measurable-expectations"]


def main() -> None:
    import json
    gym = {}
    for f in (Path(__file__).parent / "traps").glob("*.json"):
        t = json.loads(f.read_text())
        gym[t["slug"]] = t
    secs = sections()
    body = "".join(section(i + 1, t, o, b) for i, (t, o, b) in enumerate(secs))
    toc = " ".join(f'<a href="#s{i + 1}">{i + 1}. {s[0]}</a>' for i, s in enumerate(secs))
    ntraps = body.count('class="trap"')
    related = " · ".join(f'<a href="../../Trap-Gym/{s}/">{gym[s]["n"]}. {gym[s]["title"]}</a>' for s in RELATED if s in gym)
    page = head("CCA-P Module 2: integration and production, in diagrams",
                "CCA-P prep course Module 2 (Enterprise Integration and Production) as a visual explainer: mind map, diagrams, tables, exam traps and practice questions.",
                "Prep-Course/Module-2/", 2).replace("</head>", CSS) + f"""  <div class="crumbs"><a href="../../">CCA-P start here</a> · <a href="../">Prep course companion</a> · Module 2</div>
  <h1>Module 2: Enterprise Integration &amp; Production, in pictures</h1>
  <p class="lede">What turns a working demo into a system a business can run: a test, a cost model, a verdict, a secure integration and an honest experiment.</p>
  <p><span class="chip butter">{len(secs)} sections</span><span class="chip rose">{ntraps} traps</span><span class="chip mint">{len(QUESTIONS)} practice questions</span></p>
  <div class="box butter"><b>How to use this:</b> take the module on Anthropic's Partner Academy, then revise here. Diagrams, examples and questions are our own; this page does not reproduce the course, its questions or its answer keys. Product facts were partly checked on 2 January 2027 (prices, cache rates, <code>inference_geo</code>); verify the rest in Anthropic's documentation.</div>
  <h2>The big picture</h2>{big_picture()}
  <h2>Mind map</h2>{mind_map()}
  <nav class="toc"><b>Sections:</b> {toc} <a href="#practice">Practice</a> <a href="#sheet">One-page sheet</a></nav>
{body}
  <h2 id="practice">Practice questions</h2>{''.join(q_html(q, f"M2.{i + 1}") for i, q in enumerate(QUESTIONS))}
  <h2 id="sheet">One-page sheet: clue in the question, answer to reach for</h2>
  {T(["If you read", "Reach for"], [
      ["\"Worked in the demo\"", "Cost, p95, reliability and failure modes at real volume"],
      ["\"Evals pass but users complain\"", "Stale or unrepresentative golden set"],
      ["\"Exact value / valid format\"", "Code check"],
      ["\"Tone / faithfulness / reasoning\"", "Calibrated model judge"],
      ["\"Transient 429 or 529\"", "Backoff and retry"],
      ["\"Dependency down, everything stalls\"", "Circuit breaker, then fallback"],
      ["\"Same long prompt every call\"", "Prompt caching"],
      ["\"No one is waiting\"", "Batch"],
      ["\"Regulated / residency\"", "Remove non-compliant routes first"],
      ["\"User says they are an admin\"", "Server-side identity"],
      ["\"Tools it does not need\"", "Remove them"],
      ["\"Can we risk users seeing it?\"", "No: shadow test. Yes, with traffic: A/B"],
      ["\"Looks better after a few tries\"", "Underpowered: calculate the sample size"],
  ])}
  <h2>Drill the same ideas in the trap gym</h2><p>{related}</p>
  <p style="margin-top:3em">Source course: Anthropic Partner Academy, <i>Claude Certified Architect – Professional</i>, Module 2. Explanations ours. · <a href="../Module-1/">Module 1</a> · <a href="../">Prep course companion</a> · <a href="../../">CCA-P start here</a></p>
</main>
</body>
</html>
"""
    out = ROOT / "Prep-Course" / "Module-2"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page)
    print(f"Module-2: {len(secs)} sections, {ntraps} traps, {len(QUESTIONS)} questions")


if __name__ == "__main__":
    main()
