"""Generate the SVGs for the GitHub profile README, in dark and light themes.

Run:  python3 build/generate.py   (from the github-profile folder)
Writes assets/*.svg. All styling lives in THEMES so the set stays consistent.

Design: editorial restraint. A serif statement as the header, four project
cards, nothing else drawn. Everything else on the profile is plain prose.

Type scale note: a full-width 1200px SVG is shown at ~780px on a GitHub
profile (scale ~0.65), and a half-width 600px card at ~390px. Keep body text
at >= 18px in SVG units so it reads at >= 11.5px on screen.
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
# Bump when graphics change: GitHub caches images by path, so new names show at once.
VERSION = "ed"
OUT.mkdir(exist_ok=True)

SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "'Iowan Old Style','Palatino Linotype',Charter,'Source Serif Pro',Georgia,serif"
MONO = "'JetBrains Mono','SFMono-Regular',Menlo,Consolas,monospace"

THEMES = {
    "dark": dict(
        bg="#030E12", bg2="#061419", panel="#0A1D26",
        line="#FFFFFF", line_o=".09", line2_o=".16", grid_o=".04",
        ink="#F4F5FA", ink2="#C9CDDB", muted="#8F95A8",
        a1="#87CDDD", a2="#38ADFA", a0="#D5EFFF", glow1=".26", glow2=".16",
        live="#4FD8B8", proto="#87CDDD", oss="#38ADFA", deliv="#FFB35C",
        chip="#0E2630", chip_ink="#C9CDDB",
    ),
    "light": dict(
        bg="#FFFFFF", bg2="#F6FAFB", panel="#F7FBFC",
        line="#03141A", line_o=".10", line2_o=".16", grid_o=".045",
        ink="#03141A", ink2="#334155", muted="#5B6576",
        a1="#0E7490", a2="#1E7BE0", a0="#0B4F8A", glow1=".14", glow2=".10",
        live="#0F9F7A", proto="#0E7490", oss="#1E7BE0", deliv="#B45309",
        chip="#EEF6F8", chip_ink="#334155",
    ),
}

BASE_CSS = """
.pulse{animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
@media (prefers-reduced-motion: reduce){*{animation:none!important}}
"""


def tw(text, size, mono=False):
    """Rough rendered text width; generous so chips never clip."""
    return len(text) * size * (0.62 if mono else 0.515)


def defs(t, uid):
    return f"""
  <defs>
    <linearGradient id="ink{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t['a0']}"/><stop offset=".55" stop-color="{t['a1']}"/><stop offset="1" stop-color="{t['a2']}"/>
    </linearGradient>
    <linearGradient id="fade{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t['a1']}" stop-opacity="0"/><stop offset=".3" stop-color="{t['a1']}" stop-opacity=".35"/><stop offset="1" stop-color="{t['a2']}" stop-opacity=".5"/>
    </linearGradient>
    <radialGradient id="g1{uid}" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="{t['a2']}" stop-opacity="{t['glow1']}"/><stop offset="1" stop-color="{t['a2']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g2{uid}" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="{t['a1']}" stop-opacity="{t['glow2']}"/><stop offset="1" stop-color="{t['a1']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid{uid}" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="{t['line']}" stroke-opacity="{t['grid_o']}"/>
    </pattern>
  </defs>"""


def frame(w, h, t, body, uid, title, desc, extra_css="", bg=None):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t{uid} d{uid}">
  <title id="t{uid}">{escape(title)}</title>
  <desc id="d{uid}">{escape(desc)}</desc>{defs(t, uid)}
  <style>{BASE_CSS}{extra_css}</style>
  <clipPath id="c{uid}"><rect width="{w}" height="{h}" rx="18"/></clipPath>
  <g clip-path="url(#c{uid})">
    <rect width="{w}" height="{h}" fill="{bg or t['bg']}"/>
{body}
  </g>
  <rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="17.5" fill="none" stroke="{t['line']}" stroke-opacity="{t['line_o']}"/>
</svg>
"""


def chip(x, y, text, t, size=15, mono=True, color=None):
    w = tw(text, size, mono) + 26
    hgt = size + 17
    fam = MONO if mono else SANS
    return w, (
        f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{hgt}" rx="{hgt/2:.0f}" '
        f'fill="{t["chip"]}" stroke="{t["line"]}" stroke-opacity="{t["line_o"]}"/>'
        f'<text x="{x+13:.0f}" y="{y + hgt/2 + size*0.35:.1f}" font-family="{fam}" font-size="{size}" fill="{color or t["chip_ink"]}">{escape(text)}</text>'
    )


def status_pill(x, y, label, kind, t, size=14):
    col = t[kind]
    w = tw(label, size, True) * 1.04 + 44
    hgt = size + 18
    return w, (
        f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{hgt}" rx="{hgt/2:.0f}" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".45"/>'
        f'<circle class="pulse" cx="{x+17:.0f}" cy="{y+hgt/2:.0f}" r="4.5" fill="{col}"/>'
        f'<text x="{x+30:.0f}" y="{y + hgt/2 + size*0.35:.1f}" font-family="{MONO}" font-size="{size}" letter-spacing=".04em" fill="{col}">{escape(label.upper())}</text>'
    )


# ---------------------------------------------------------------- header
def heartbeat(x0, x1, y, beats):
    d = f"M{x0} {y}"
    for bx in beats:
        d += f" H{bx} l8 -6 l6 12 l8 -42 l10 68 l8 -34 l6 8"
    return d + f" H{x1}"


def hero(t, name):
    uid = "h" + name[0]
    w, h = 1200, 360
    base_y = 292
    trace = heartbeat(720, 1090, base_y, (790, 940))
    css = """
.trace{stroke-dasharray:18 900;animation:run 6s cubic-bezier(.45,0,.2,1) infinite}
@keyframes run{from{stroke-dashoffset:918}to{stroke-dashoffset:0}}
"""
    body = f"""
    <ellipse cx="1080" cy="30" rx="460" ry="280" fill="url(#g1{uid})"/>
    <ellipse cx="860" cy="400" rx="380" ry="200" fill="url(#g2{uid})"/>
    <text x="72" y="92" font-family="{MONO}" font-size="15" letter-spacing=".22em" fill="{t['muted']}">ANDREJ ANGELOVSKI</text>
    <rect x="72" y="110" width="36" height="2" fill="{t['a2']}"/>
    <text x="68" y="186" font-family="{SERIF}" font-size="62" font-weight="500" letter-spacing="-.012em" fill="{t['ink']}">I build AI systems</text>
    <text x="68" y="258" font-family="{SERIF}" font-size="62" font-weight="500" font-style="italic" letter-spacing="-.012em" fill="url(#ink{uid})">that have to be right.</text>
    <text x="72" y="312" font-family="{SANS}" font-size="18" fill="{t['muted']}">Applied AI  ·  knowledge graphs  ·  verification  ·  Skopje</text>
    <g fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="{trace}" stroke="url(#fade{uid})" stroke-width="1.8"/>
      <path class="trace" d="{trace}" stroke="{t['a0']}" stroke-width="2.6"/>
    </g>
    <circle cx="1112" cy="{base_y}" r="17" fill="{t['a2']}" fill-opacity=".10" stroke="{t['a2']}" stroke-opacity=".55"/>
    <path d="M1105 {base_y} l5 5 l10 -11" fill="none" stroke="{t['a0']}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>"""
    return frame(w, h, t, body, uid, "Andrej Angelovski",
                 "Andrej Angelovski. I build AI systems that have to be right. Applied AI, knowledge graphs, verification. Skopje.", css)


# ---------------------------------------------------------------- project cards
ICONS = {  # 40x40 line icons
    "shield": "M20 4 L34 9 V19 C34 28 28 34 20 37 C12 34 6 28 6 19 V9 Z M13 20 l5 5 l9 -10",
    "book": "M6 8 C12 6 17 7 20 10 C23 7 28 6 34 8 V33 C28 31 23 32 20 35 C17 32 12 31 6 33 Z M20 10 V35",
    "ecg": "M3 22 H12 l3 -6 l4 14 l4 -22 l4 18 l3 -4 H37",
    "grid": "M6 6 H34 V34 H6 Z M6 18 H34 M18 6 V34 M24 24 l6 6 M30 24 l-6 6",
}

PROJECTS = [
    dict(slug="verigate", icon="shield", kicker="VERIFICATION", title="verigate",
         status=("Open source", "oss"),
         lines=["A CI gate for AI-written Python. Proves code",
                "against its contracts with Z3, then checks",
                "the contracts aren't vacuous."],
         chips=["Z3 / SMT", "Hypothesis", "Mutation tests"]),
    dict(slug="makedonska", icon="book", kicker="KNOWLEDGE SYSTEMS", title="MakedonskaDrzava.com",
         status=("Live", "live"),
         lines=["Heritage library for a low-resource language.",
                "Embeddings plus author and period metadata,",
                "so every answer cites its source."],
         chips=["283 books", "12 languages", "RAG"]),
    dict(slug="holter", icon="ecg", kicker="CLINICAL AI", title="Holter ECG review",
         status=("Prototype", "proto"),
         lines=["24-hour ECG review workstation. Every machine",
                "finding stays a proposal until a clinician",
                "confirms it. Frozen, reproducible reports."],
         chips=["~320 tests", "React · Python", "Electron"]),
    dict(slug="airgo", icon="grid", kicker="OPERATIONS", title="AirGo Control Tower",
         status=("Prototype", "proto"),
         lines=["Airport-parking operations on one screen:",
                "event-sourced commands, a 3D twin of the lot,",
                "six server-scoped roles, offline-first."],
         chips=["54 checks green", "Three.js", "SQLite"]),
]


def card(p, t, name):
    uid = p["slug"][:3] + name[0]
    w, h = 600, 350
    col = t[p["status"][1]]
    pw, _ = status_pill(0, 0, p["status"][0], p["status"][1], t)
    _, pill = status_pill(w - 36 - pw, 40, p["status"][0], p["status"][1], t)
    text_lines = "".join(
        f'<text x="36" y="{206 + i*30}" font-family="{SANS}" font-size="21" fill="{t["ink2"]}">{escape(l)}</text>'
        for i, l in enumerate(p["lines"]))
    cx, chips = 36, []
    for c in p["chips"]:
        cw, csvg = chip(cx, 290, c, t, size=15)
        chips.append(csvg)
        cx += cw + 8
    body = f"""
    <ellipse cx="{w-30}" cy="-20" rx="280" ry="180" fill="url(#g1{uid})"/>
    <rect x="0" y="0" width="{w}" height="3" fill="{col}"/>
    <rect x="36" y="34" width="54" height="54" rx="14" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-opacity=".35"/>
    <g transform="translate(43 41)" fill="none" stroke="{col}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[p['icon']]}"/></g>
    {pill}
    <text x="36" y="128" font-family="{MONO}" font-size="14" letter-spacing=".16em" fill="{t['muted']}">{escape(p['kicker'])}</text>
    <text x="35" y="168" font-family="{SERIF}" font-size="37" font-weight="600" letter-spacing="-.01em" fill="{t['ink']}">{escape(p['title'])}</text>
    {text_lines}
    {''.join(chips)}
    <text x="{w-34}" y="314" text-anchor="end" font-family="{SANS}" font-size="28" fill="{col}">→</text>"""
    return frame(w, h, t, body, uid, p["title"], " ".join(p["lines"]), bg=t["panel"])


def main():
    keep = set()
    for name, t in THEMES.items():
        files = {f"hero-{name}-{VERSION}.svg": hero(t, name)}
        for p in PROJECTS:
            files[f"card-{p['slug']}-{name}-{VERSION}.svg"] = card(p, t, name)
        for fn, svg in files.items():
            (OUT / fn).write_text(svg, encoding="utf-8")
            keep.add(fn)
    stale = [p for p in OUT.glob("*.svg") if p.name not in keep]
    for p in stale:
        p.unlink()
    print("wrote", len(keep), "files to", OUT, "| removed stale:", sorted(p.name for p in stale))


if __name__ == "__main__":
    main()
