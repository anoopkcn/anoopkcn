"""Generate the SVG figures for the hay post.

Run from anywhere:  python3 make_figures.py
The figures are written next to this script, in the terminal style of the zenv post.
The times were measured on 2026-11-24 on an Apple M6 with 12 cores, on a file of
1,000,000 file paths (111 MB): hay 0.2.1 and fzf 0.75.0 in filter mode, and
"zig build bench" from the hay repository for the search alone.
"""

from pathlib import Path

OUT = Path(__file__).parent

BG = "#0d1117"
TXT = "#8b949e"       # comments, labels
BRIGHT = "#f0f6fc"    # hay's rows
RULE = "#21262d"
HAY = "#3fb950"
OTHER = "#6e7681"
MONO = "'JetBrains Mono', 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace"
W = 760

# query, hay ms, fzf ms: whole runs of "-f <query>", fastest of 7
SPEED = [
    ("m", 20.3, 644.2),
    ("main", 19.4, 466.2),
    ("srcmain", 15.3, 266.5),
    ("zig std mem", 13.6, 262.6),
    ("README", 6.4, 43.2),
    ("qzxjkv", 5.9, 41.6),
]

# query, plain, hay on 1 thread, hay on 12 threads: one search keeping the best 100 hits
LAYERS = [
    ("main", 279.91, 9.28, 1.41),
    ("srcmain", 242.52, 28.05, 4.00),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def text(x, y, s, fill=None, weight=None):
    f = f' fill="{fill}"' if fill else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.0f}" y="{y:.1f}"{f}{w}>{esc(s)}</text>'


def bar(x, y, w, color):
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{max(w, 2):.0f}" height="14" fill="{color}"/>'


def ms(v):
    return f"{v:,.1f} ms" if v < 100 else f"{v:,.0f} ms"


def svg(name, h, body, title):
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<rect width="{W}" height="{h}" rx="10" fill="{BG}"/>
<g font-family="{MONO}" font-size="13" fill="{TXT}">
{body}
</g>
</svg>
"""
    (OUT / name).write_text(doc)


def fig_speed():
    x0, span, vmax = 250, 360, 650
    out = [text(40, 52, "# rank every match of 1,000,000 paths, whole run, fastest of 7")]
    y = 86
    for q, hay, fzf in SPEED:
        for tool, v, color, bright in (("hay", hay, HAY, True), ("fzf", fzf, OTHER, False)):
            fill = BRIGHT if bright else None
            out.append(text(40, y + 11.5, f"$ {tool} -f '{q}'", fill, 500 if bright else None))
            w = v / vmax * span
            out.append(bar(x0, y, w, color))
            out.append(text(x0 + max(w, 2) + 10, y + 11.5, ms(v), fill, 700 if bright else None))
            y += 22
        y += 10
    svg("fig-speed.svg", y + 14, "\n".join(out),
        "Whole runs in filter mode on 1,000,000 paths: hay takes 5.9 to 20.3 ms, "
        "fzf takes 41.6 to 644.2 ms, for the same six queries")


def fig_layers():
    x0, span, vmax = 330, 300, 290
    out = []
    y = 52
    for q, plain, one, all_ in LAYERS:
        out.append(text(40, y, f"# one search for '{q}', best 100 kept"))
        y += 22
        rows = (
            ("byte loop, scalar scoring, 1 core", plain, OTHER, False),
            ("hay, 1 core", one, HAY, True),
            ("hay, 12 cores", all_, HAY, True),
        )
        for label, v, color, bright in rows:
            fill = BRIGHT if bright else None
            out.append(text(56, y + 11.5, label, fill))
            w = v / vmax * span
            out.append(bar(x0, y, w, color))
            out.append(text(x0 + max(w, 2) + 10, y + 11.5, ms(v), fill, 700 if bright else None))
            y += 26
        y += 22
    svg("fig-layers.svg", y - 8, "\n".join(out),
        "One search over 1,000,000 paths: for main, 280 ms with a byte loop and scalar scoring, "
        "9.3 ms for hay on one core and 1.4 ms on 12; for srcmain, 243, 28 and 4.0 ms")


if __name__ == "__main__":
    fig_speed()
    fig_layers()
