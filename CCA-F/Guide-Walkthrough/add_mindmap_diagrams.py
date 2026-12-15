"""Adds a drawn mind map above each "Mind map: which answer wins when" table in index.html.

    python3 add_mindmap_diagrams.py

The drawing is built from that line's own table: a hub with the deciding question, one amber box per "when the
stem says" signal, an arrow, and a green box with the answer that wins. It replaces any diagram it added before,
so it can be run again after the walkthrough is regenerated. Text is wrapped to fit its box.
"""
import html
import re
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"

# the question each mind map answers (short)
HUB = {
    "1.1": "What ends the loop?", "1.2": "Who coordinates, and how?", "1.3": "What does a subagent know?",
    "1.4": "Prompt, or enforced in code?", "1.5": "Where does a hook go?", "1.6": "Fixed steps, or adaptive?",
    "1.7": "Resume, fork or start fresh?", "2.1": "Why was the wrong tool picked?", "2.2": "What does a failed tool return?",
    "2.3": "Which tools for which agent?", "2.4": "Where does the MCP config go?", "2.5": "Which built-in tool?",
    "3.1": "Where does an instruction live?", "3.2": "Command or skill?", "3.3": "Path rule or folder file?",
    "3.4": "Plan mode or just do it?", "3.5": "How should we iterate?", "3.6": "How do we run it in CI?",
    "4.1": "How do we cut false positives?", "4.2": "When do examples help?", "4.3": "How do we get valid JSON?",
    "4.4": "When does a retry help?", "4.5": "Batch or now?", "4.6": "Who should review it?",
    "5.1": "What do we keep in context?", "5.2": "When do we escalate?", "5.3": "How should an error travel?",
    "5.4": "How do we explore a big codebase?", "5.5": "Who reviews, and how often?", "5.6": "How do we keep the sources?",
}

SIG, PICK, HUBC = "#fff4d6", "#eaf6ef", "#eef3fb"
ARROW = ('<defs><marker id="mma" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker></defs>')
CSS = ("<style>.mm{margin:14px 0 8px}.mm svg{display:block;width:100%;height:auto}.mm text{font-family:system-ui,-apple-system,"
       "'Segoe UI',Roboto,sans-serif;font-weight:600}.mm p{font-size:.85rem;color:var(--muted);text-align:center;margin:4px 0 0}</style>")
MARK = "<!--mm-->"


def clean(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).replace("’", "'").strip().rstrip(".")


def wrap(s, n):
    return textwrap.wrap(s, n, break_long_words=False) or [s]


def text_lines(x, y, h, lines, size, anchor="middle"):
    lh = size + 5
    y0 = y + h / 2 - (len(lines) - 1) * lh / 2 + size * 0.35
    return "".join(f'<text x="{x}" y="{y0 + i * lh:.0f}" text-anchor="{anchor}" font-size="{size}">{html.escape(t)}</text>' for i, t in enumerate(lines))


def drawing(id_, rows):
    sig_w, pick_w, sx, px, size = 330, 354, 232, 640, 18
    items = []
    for sig, pick in rows:
        a, b = wrap(sig, 32), wrap(pick, 34)
        h = max(len(a), len(b)) * (size + 5) + 22
        items.append((a, b, h))
    gap = 14
    total = sum(h for *_, h in items) + gap * (len(items) - 1) + 44 + 10
    hub_y = (total - 54) / 2 + 44
    out = [f'<svg viewBox="0 0 1000 {total:.0f}" role="img" aria-label="Mind map for {id_}: ' +
           html.escape(HUB[id_] + " " + " ".join(f"When the stem says {clean(s)}, pick {clean(p)}." for s, p in rows)) + '">', ARROW]
    out.append(f'<text x="{sx}" y="26" font-size="19" fill="#555">When the stem says</text><text x="{px}" y="26" font-size="19" fill="#555">Pick</text>')
    hub = wrap(HUB[id_], 13)
    hh = len(hub) * 26 + 34
    out.append(f'<rect x="6" y="{hub_y - hh / 2:.0f}" width="196" height="{hh}" rx="18" fill="{HUBC}" stroke="#111" stroke-width="2"/>')
    out.append(text_lines(104, hub_y - hh / 2, hh, hub, 21))
    y = 44
    for a, b, h in items:
        mid = y + h / 2
        out.append(f'<path d="M204,{hub_y:.0f} C222,{hub_y:.0f} 214,{mid:.0f} {sx - 4},{mid:.0f}" fill="none" stroke="#111" stroke-width="1.6"/>')
        out.append(f'<rect x="{sx}" y="{y}" width="{sig_w}" height="{h}" rx="10" fill="{SIG}" stroke="#111" stroke-width="1.6"/>')
        out.append(text_lines(sx + sig_w / 2, y, h, a, size))
        out.append(f'<line x1="{sx + sig_w + 2}" y1="{mid:.0f}" x2="{px - 4}" y2="{mid:.0f}" stroke="#111" stroke-width="2" marker-end="url(#mma)"/>')
        out.append(f'<rect x="{px}" y="{y}" width="{pick_w}" height="{h}" rx="10" fill="{PICK}" stroke="#111" stroke-width="1.6"/>')
        out.append(text_lines(px + pick_w / 2, y, h, b, size))
        y += h + gap
    out.append("</svg>")
    return "".join(out)


def main():
    s = PAGE.read_text()
    s = re.sub(re.escape(MARK) + r'<div class="mm">.*?</div>' + re.escape(MARK), "", s, flags=re.S)
    if CSS not in s:
        s = s.replace("</head>", CSS + "</head>", 1)
    done = 0

    def sub(m):
        nonlocal done
        id_, block = m.group(1), m.group(0)
        mm = re.search(r"(<h4>Mind map: which answer wins when</h4>)(<div class=\"tablewrap\"><table>.*?</table></div>)", block, flags=re.S)
        rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td><td>.*?</td></tr>", mm.group(2), flags=re.S)
        rows = [(clean(a), clean(b)) for a, b in rows]
        fig = (f'{MARK}<div class="mm">{drawing(id_, rows)}<p>The same map as the table below: the stem signal on the left, the answer that wins on the right.</p></div>{MARK}')
        done += 1
        return block.replace(mm.group(0), mm.group(1) + fig + mm.group(2), 1)

    s = re.sub(r'<div class="line" id="l(\d\.\d)">.*?(?=<div class="line" id="l|<h2 id="d|<p><a href="\.\./D)', sub, s, flags=re.S)
    PAGE.write_text(s)
    print("diagrams:", done)


if __name__ == "__main__":
    main()
