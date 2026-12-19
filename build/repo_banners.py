"""Banners for individual repositories, in the profile's design system.

Run:  python3 build/repo_banners.py
Writes extras/verigate-banner-{dark,light}.svg (README header) and
extras/verigate-social.svg (1280x640, rendered to PNG for the social preview).
The terminal lines are verbatim verdicts from verigate's own README demo output.
"""
from pathlib import Path
from html import escape
from generate import THEMES, SANS, MONO, frame, chip

OUT = Path(__file__).resolve().parent.parent / "extras"
OUT.mkdir(exist_ok=True)

ROWS = [  # (function, verdict, theme colour key, detail)
    ("clamp", "PROVED", "live", "all 3 paths satisfy the contract"),
    ("mean_floor", "COUNTEREXAMPLE", "deliv", "count=0 → ZeroDivisionError"),
    ("apply_discount", "VACUOUS", "deliv", "post holds for any return value"),
    ("max_of_three", "WEAK", "a2", "3 of 6 mutants still pass"),
]


def terminal(t, x, y, w, scale=1.0):
    s = scale
    row_h = 46 * s
    h = 64 * s + row_h * len(ROWS) + 18 * s
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h:.0f}" rx="{14*s:.0f}" fill="{t["bg"]}" stroke="{t["line"]}" stroke-opacity="{t["line2_o"]}"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{40*s:.0f}" rx="{14*s:.0f}" fill="{t["panel"]}"/>',
        f'<rect x="{x}" y="{y+26*s:.0f}" width="{w}" height="{14*s:.0f}" fill="{t["panel"]}"/>',
    ]
    for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        parts.append(f'<circle cx="{x + (22 + i*18)*s:.0f}" cy="{y + 20*s:.0f}" r="{5*s:.1f}" fill="{c}" fill-opacity=".85"/>')
    parts.append(f'<text x="{x + 88*s:.0f}" y="{y + 25*s:.0f}" font-family="{MONO}" font-size="{14*s:.1f}" fill="{t["muted"]}">$ verigate check ai_generated.py</text>')
    for i, (fn, verdict, key, detail) in enumerate(ROWS):
        ry = y + 76 * s + i * row_h
        col = t[key]
        parts.append(f'<text x="{x + 24*s:.0f}" y="{ry:.0f}" font-family="{MONO}" font-size="{16*s:.1f}" fill="{t["ink"]}">{escape(fn)}</text>')
        parts.append(f'<text x="{x + 196*s:.0f}" y="{ry:.0f}" font-family="{MONO}" font-size="{16*s:.1f}" font-weight="700" fill="{col}">{escape(verdict)}</text>')
        parts.append(f'<text x="{x + 24*s:.0f}" y="{ry + 20*s:.0f}" font-family="{MONO}" font-size="{12.5*s:.1f}" fill="{t["muted"]}">{escape(detail)}</text>')
    return "".join(parts), h


def banner(t, name, w=1200, h=340, social=False):
    uid = ("vs" if social else "vb") + name[0]
    k = 1.15 if social else 1.0
    term_w = int(430 * k)
    term_svg, term_h = terminal(t, w - term_w - 56, 0, term_w, scale=k)
    term_y = (h - term_h) / 2
    term_svg = f'<g transform="translate(0 {term_y:.0f})">{term_svg}</g>'
    top = 70 if not social else 196
    x, chips = 64, []
    for c in ("Z3 / SMT", "Hypothesis", "Loop invariants", "Mutation testing"):
        cw, csvg = chip(x, int(top + 206 * k), c, t, size=int(15 * k))
        chips.append(csvg)
        x += cw + 10
    body = f"""
    <rect width="{w}" height="{h}" fill="url(#grid{uid})"/>
    <ellipse cx="{w-200}" cy="20" rx="520" ry="300" fill="url(#g1{uid})"/>
    <ellipse cx="300" cy="{h+60}" rx="460" ry="220" fill="url(#g2{uid})"/>
    <text x="64" y="{top}" font-family="{MONO}" font-size="{15*k:.0f}" letter-spacing=".18em" fill="{t['a1']}">CI GATE FOR AI-WRITTEN PYTHON</text>
    <text x="58" y="{top + 84*k:.0f}" font-family="{SANS}" font-size="{84*k:.0f}" font-weight="800" letter-spacing="-.035em" fill="{t['ink']}">verigate</text>
    <text x="64" y="{top + 132*k:.0f}" font-family="{SANS}" font-size="{25*k:.0f}" font-weight="600" fill="url(#ink{uid})">Prove the code meets its contract.</text>
    <text x="64" y="{top + 166*k:.0f}" font-family="{SANS}" font-size="{25*k:.0f}" font-weight="600" fill="url(#ink{uid})">Prove the contract isn't vacuous.</text>
    {''.join(chips)}
    {term_svg}"""
    return frame(w, h, t, body, uid, "verigate",
                 "A CI gate for AI-written Python: proves code against its contracts with Z3 and checks the contracts are not vacuous.")


def main():
    for name, t in THEMES.items():
        (OUT / f"verigate-banner-{name}.svg").write_text(banner(t, name), encoding="utf-8")
    (OUT / "verigate-social.svg").write_text(banner(THEMES["dark"], "dark", 1280, 640, social=True), encoding="utf-8")
    print("wrote", sorted(p.name for p in OUT.glob("verigate-*")))


if __name__ == "__main__":
    main()
