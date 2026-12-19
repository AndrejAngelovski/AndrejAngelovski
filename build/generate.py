"""Generate every SVG for the GitHub profile README, in dark and light themes.

Run:  python3 build/generate.py   (from the github-profile folder)
Writes assets/*.svg. All styling lives in THEMES so the set stays consistent.

Type scale note: a full-width 1200px SVG is shown at ~780px on a GitHub
profile (scale ~0.65), and a half-width 600px card at ~390px. Keep body text
at >= 18px in SVG units so it reads at >= 11.5px on screen.
"""
import os
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

SANS = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SFMono-Regular',Menlo,Consolas,monospace"

THEMES = {
    "dark": dict(
        bg="#030E12", bg2="#061419", panel="#0A1D26",
        line="#FFFFFF", line_o=".09", line2_o=".16", grid_o=".04",
        ink="#F4F5FA", ink2="#C9CDDB", muted="#8F95A8",
        a1="#87CDDD", a2="#38ADFA", a0="#D5EFFF", glow1=".30", glow2=".20",
        live="#4FD8B8", proto="#87CDDD", oss="#38ADFA", deliv="#FFB35C",
        chip="#0E2630", chip_ink="#C9CDDB",
    ),
    "light": dict(
        bg="#FFFFFF", bg2="#F6FAFB", panel="#F7FBFC",
        line="#03141A", line_o=".10", line2_o=".16", grid_o=".045",
        ink="#03141A", ink2="#334155", muted="#5B6576",
        a1="#0E7490", a2="#1E7BE0", a0="#0B4F8A", glow1=".16", glow2=".12",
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
      <stop offset="0" stop-color="{t['a1']}" stop-opacity="0"/><stop offset=".15" stop-color="{t['a1']}" stop-opacity=".35"/><stop offset="1" stop-color="{t['a2']}" stop-opacity=".45"/>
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


# ---------------------------------------------------------------- hero
def heartbeat(x0, x1, y, beats):
    d = f"M{x0} {y}"
    for bx in beats:
        d += f" H{bx} l9 -7 l7 14 l9 -48 l11 78 l9 -40 l7 9"
    return d + f" H{x1}"


def hero(t, name):
    uid = "h" + name[0]
    w, h = 1200, 430
    base_y = 376
    trace = heartbeat(64, 1094, base_y, (330, 640, 930))
    css = """
.trace{stroke-dasharray:20 2400;animation:run 7s cubic-bezier(.45,0,.2,1) infinite}
.halo{animation:halo 3.2s ease-in-out infinite;transform-origin:1124px 376px}
@keyframes run{from{stroke-dashoffset:2420}to{stroke-dashoffset:0}}
@keyframes halo{0%,100%{opacity:.35;transform:scale(1)}50%{opacity:1;transform:scale(1.12)}}
"""
    pw, pill = status_pill(64, 262, "Open to remote AI roles", "live", t, size=15)
    x, chips = 64 + pw + 12, []
    for label in ("Applied AI", "Knowledge graphs", "Verification"):
        cw, c = chip(x, 262, label, t, size=15)
        chips.append(c)
        x += cw + 10
    body = f"""
    <rect width="{w}" height="{h}" fill="url(#grid{uid})"/>
    <ellipse cx="1060" cy="40" rx="460" ry="300" fill="url(#g1{uid})"/>
    <ellipse cx="700" cy="470" rx="420" ry="220" fill="url(#g2{uid})"/>
    <g fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="{trace}" stroke="url(#fade{uid})" stroke-width="2"/>
      <path class="trace" d="{trace}" stroke="{t['a0']}" stroke-width="3"/>
    </g>
    <circle class="halo" cx="1124" cy="{base_y}" r="22" fill="{t['a2']}" fill-opacity=".12" stroke="{t['a2']}" stroke-opacity=".6"/>
    <path d="M1114 {base_y} l7 7 l13 -15" fill="none" stroke="{t['a0']}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="64" y="84" font-family="{MONO}" font-size="16" letter-spacing=".18em" fill="{t['a1']}">AI &amp; SOFTWARE ENGINEER  ·  SKOPJE  ·  CET</text>
    <text x="58" y="172" font-family="{SANS}" font-size="84" font-weight="800" letter-spacing="-.035em" fill="{t['ink']}">Andrej Angelovski</text>
    <text x="64" y="226" font-family="{SANS}" font-size="33" font-weight="600" letter-spacing="-.012em" fill="url(#ink{uid})">AI systems that hold up when the stakes are real.</text>
    {pill}
    {''.join(chips)}"""
    return frame(w, h, t, body, uid, "Andrej Angelovski",
                 "AI and software engineer in Skopje. AI systems that hold up when the stakes are real. Open to remote AI roles.", css)


# ---------------------------------------------------------------- project cards
ICONS = {  # 40x40 line icons
    "shield": "M20 4 L34 9 V19 C34 28 28 34 20 37 C12 34 6 28 6 19 V9 Z M13 20 l5 5 l9 -10",
    "book": "M6 8 C12 6 17 7 20 10 C23 7 28 6 34 8 V33 C28 31 23 32 20 35 C17 32 12 31 6 33 Z M20 10 V35",
    "ecg": "M3 22 H12 l3 -6 l4 14 l4 -22 l4 18 l3 -4 H37",
    "grid": "M6 6 H34 V34 H6 Z M6 18 H34 M18 6 V34 M24 24 l6 6 M30 24 l-6 6",
    "mail": "M5 10 H35 V31 H5 Z M5 11 L20 22 L35 11",
    "graph": "M10 10 m-4 0 a4 4 0 1 0 8 0 a4 4 0 1 0 -8 0 M30 12 m-4 0 a4 4 0 1 0 8 0 a4 4 0 1 0 -8 0 M20 30 m-4 0 a4 4 0 1 0 8 0 a4 4 0 1 0 -8 0 M13 12 L26 12 M12 13 L18 27 M28 15 L22 27",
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
    dict(slug="mailathon", icon="mail", kicker="AI PRODUCT", title="Mailathon",
         status=("Live", "live"),
         lines=["AI email platform with a brand brain that",
                "keeps every campaign on-message, at scale."],
         chips=["Live product", "Brand retrieval", "Next.js"]),
    dict(slug="guardian", icon="graph", kicker="UMANITEK · KNOWLEDGE GRAPHS", title="Guardian pipeline",
         status=("Delivered", "deliv"),
         lines=["Triage → analysis → review LLM pipeline with",
                "cross-provider fallback, RDF knowledge graphs",
                "and a 131-KPI observability layer."],
         chips=["RDF · SPARQL", "131 KPIs", "asyncio"]),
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
    <rect x="0" y="0" width="{w}" height="4" fill="{col}"/>
    <rect x="36" y="34" width="54" height="54" rx="14" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-opacity=".35"/>
    <g transform="translate(43 41)" fill="none" stroke="{col}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[p['icon']]}"/></g>
    {pill}
    <text x="36" y="128" font-family="{MONO}" font-size="14" letter-spacing=".16em" fill="{t['muted']}">{escape(p['kicker'])}</text>
    <text x="35" y="168" font-family="{SANS}" font-size="35" font-weight="750" letter-spacing="-.022em" fill="{t['ink']}">{escape(p['title'])}</text>
    {text_lines}
    {''.join(chips)}
    <text x="{w-34}" y="314" text-anchor="end" font-family="{SANS}" font-size="28" fill="{col}">→</text>"""
    return frame(w, h, t, body, uid, p["title"], " ".join(p["lines"]), bg=t["panel"])


# ---------------------------------------------------------------- principles (2x2)
PRINCIPLES = [
    ("01", "Evidence over claims", ["Every project states what is tested, what is", "live, and what isn't built yet."]),
    ("02", "Humans sign, models propose", ["In clinical and operational work, the model", "never gets the final word."]),
    ("03", "The audit row is the product", ["State, domain event and audit entry are", "written in one transaction."]),
    ("04", "Ground it or don't say it", ["Retrieval that cites its sources. Contracts", "that aren't vacuous. Gates that fail loudly."]),
]


def principles(t, name):
    uid = "p" + name[0]
    w, tile_w, tile_h, gap, m = 1200, 548, 156, 24, 40
    h = m * 2 + tile_h * 2 + gap
    tiles = []
    for i, (num, head, lines) in enumerate(PRINCIPLES):
        x = m + (i % 2) * (tile_w + gap)
        y = m + (i // 2) * (tile_h + gap)
        ls = "".join(f'<text x="{x+92}" y="{y+90+j*28}" font-family="{SANS}" font-size="19" fill="{t["muted"]}">{escape(l)}</text>'
                     for j, l in enumerate(lines))
        tiles.append(f"""
    <rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="16" fill="{t['panel']}" stroke="{t['line']}" stroke-opacity="{t['line_o']}"/>
    <rect x="{x+28}" y="{y+30}" width="44" height="44" rx="12" fill="{t['a2']}" fill-opacity=".10" stroke="{t['a2']}" stroke-opacity=".35"/>
    <text x="{x+50}" y="{y+58}" text-anchor="middle" font-family="{MONO}" font-size="16" fill="{t['a2']}">{num}</text>
    <text x="{x+92}" y="{y+59}" font-family="{SANS}" font-size="24" font-weight="700" letter-spacing="-.012em" fill="{t['ink']}">{escape(head)}</text>{ls}""")
    return frame(w, h, t, "".join(tiles), uid, "How I build",
                 "; ".join(f"{hd}: {' '.join(l)}" for _, hd, l in PRINCIPLES), bg=t["bg2"])


# ---------------------------------------------------------------- stack
STACK = [
    ("LANGUAGES", ["TypeScript", "Python", "SQL"]),
    ("PRODUCT", ["React", "Next.js", "Node", "FastAPI", "Three.js", "Electron"]),
    ("AI & DATA", ["LLM pipelines", "RAG & embeddings", "RDF / SPARQL", "Postgres", "SQLite", "Time-series ML"]),
    ("ASSURANCE", ["Z3 / SMT", "Hypothesis", "Playwright", "pytest", "Mutation testing"]),
    ("INFRA", ["Cloudflare Workers", "D1 / R2", "Vercel", "GitHub Actions"]),
]


def stack(t, name):
    uid = "s" + name[0]
    w, x_start, x_max, size, row_h, line_h = 1200, 246, 1160, 18, 64, 46
    y, parts = 44, []
    for i, (label, items) in enumerate(STACK):
        parts.append(f'<text x="44" y="{y+22}" font-family="{MONO}" font-size="15" letter-spacing=".16em" fill="{t["a1"]}">{escape(label)}</text>')
        x = x_start
        for it in items:
            cw = tw(it, size) + 26
            if x + cw > x_max:
                x, y = x_start, y + line_h
            _, c = chip(x, y, it, t, size=size, mono=False, color=t["ink2"])
            parts.append(c)
            x += cw + 10
        y += row_h
        if i < len(STACK) - 1:
            parts.append(f'<rect x="44" y="{y-15}" width="{w-88}" height="1" fill="{t["line"]}" fill-opacity="{t["line_o"]}"/>')
    h = y + 20
    return frame(w, h, t, "".join(parts), uid, "Stack",
                 "; ".join(f"{l}: {', '.join(i)}" for l, i in STACK), bg=t["panel"])


# ---------------------------------------------------------------- experience (vertical)
TIMELINE = [
    ("2026", "Umanitek", "AI & knowledge graph engineer · Zug, remote", False),
    ("2025–now", "Independent", "Founder & product builder · Mailathon, MakedonskaDrzava.com", True),
    ("2024", "Uniper Renewables", "AI engineering intern · Düsseldorf, German Government scholarship", False),
    ("2023", "MANU", "Machine learning intern · wind & solar power forecasting", False),
    ("2023", "Loka", "Data engineering intern · ETL pipelines", False),
    ("2022", "A1 Telekom Austria", "Data analysis intern · sales planning, digit OCR", False),
]


def timeline(t, name):
    uid = "t" + name[0]
    w, top, row = 1200, 48, 62
    n = len(TIMELINE)
    h = top * 2 + row * (n - 1) + 8
    lx = 176
    parts = [f'<line x1="{lx}" y1="{top}" x2="{lx}" y2="{top + row*(n-1)}" stroke="{t["line"]}" stroke-opacity="{t["line2_o"]}" stroke-width="2"/>']
    for i, (yr, org, rest, now) in enumerate(TIMELINE):
        y = top + i * row
        col = t["live"] if now else t["a1"]
        cls = 'class="pulse" ' if now else ""
        parts.append(f'<text x="{lx-30}" y="{y+6}" text-anchor="end" font-family="{MONO}" font-size="16" letter-spacing=".06em" fill="{t["muted"]}">{escape(yr)}</text>')
        parts.append(f'<circle cx="{lx}" cy="{y}" r="9" fill="{t["bg2"]}" stroke="{col}" stroke-width="2.5"/>')
        parts.append(f'<circle {cls}cx="{lx}" cy="{y}" r="3.6" fill="{col}"/>')
        parts.append(
            f'<text x="{lx+32}" y="{y+7}" font-family="{SANS}" font-size="21">'
            f'<tspan font-weight="700" fill="{t["ink"]}">{escape(org)}</tspan>'
            f'<tspan dx="14" fill="{t["muted"]}">{escape(rest)}</tspan></text>')
    return frame(w, h, t, "".join(parts), uid, "Experience",
                 "; ".join(f"{y} {o}: {r}" for y, o, r, _ in TIMELINE), bg=t["bg2"])


# ---------------------------------------------------------------- at a glance (metrics)
def contributions():
    """Last-year contribution total. CI passes it in; locally falls back to a floor."""
    raw = os.environ.get("PROFILE_CONTRIBUTIONS", "").strip()
    return f"{int(raw):,}" if raw.isdigit() and int(raw) >= 100 else "900+"


def metrics(t, name):
    uid = "m" + name[0]
    items = [("2", "live products"), ("37", "projects, 31 with real screens"),
             ("2", "published papers"), (contributions(), "contributions in the last year")]
    w, h, m = 1200, 150, 40
    col_w = (w - 2 * m) / len(items)
    parts = []
    for i, (num, label) in enumerate(items):
        x = m + i * col_w + 28
        if i:
            parts.append(f'<rect x="{m + i*col_w:.0f}" y="34" width="1" height="82" fill="{t["line"]}" fill-opacity="{t["line2_o"]}"/>')
        parts.append(f'<text x="{x:.0f}" y="84" font-family="{SANS}" font-size="50" font-weight="800" letter-spacing="-.03em" fill="url(#ink{uid})">{escape(num)}</text>')
        parts.append(f'<text x="{x:.0f}" y="114" font-family="{SANS}" font-size="17" fill="{t["muted"]}">{escape(label)}</text>')
    return frame(w, h, t, "".join(parts), uid, "At a glance",
                 "; ".join(f"{n} {l}" for n, l in items), bg=t["panel"])


# ---------------------------------------------------------------- research & recognition
RECOGNITION = [
    ("RESEARCH", [
        ("CIIT 2023 · published paper", ["Day-ahead solar and wind power", "forecasting with machine learning"]),
        ("CIIT 2018 · published paper", ["New Youth Initiative for Advanced", "STEM Education"]),
        ("Thesis, in progress", ["Wake-aware wind forecasting:", "3 wake models, 134 turbines"]),
    ]),
    ("AWARDS", [
        ("Techstars Startup Weekend", ["Winner · 2024"]),
        ("ADAC Automotive Challenge", ["2nd place · 2024"]),
        ("Primatijada 2023", ["Silver medal, best paper", "in informatics"]),
    ]),
    ("PROGRAMS", [
        ("HEC Paris Incubator", ["With biox-ai · 2024"]),
        ("Uniper, Düsseldorf", ["German Government scholarship,", "AI engineering · 2024"]),
        ("TUM.AI hackathon", ["Medical track"]),
    ]),
]


def recognition(t, name):
    uid = "r" + name[0]
    w, m, gap = 1200, 40, 20
    col_w = (w - 2 * m - 2 * gap) / 3
    top, item_h = 40, 104
    h = top + 62 + item_h * 3 + 46
    parts = []
    for c, (label, items) in enumerate(RECOGNITION):
        x = m + c * (col_w + gap)
        parts.append(f'<rect x="{x:.0f}" y="{top}" width="{col_w:.0f}" height="{h - top - 28}" rx="16" fill="{t["panel"]}" stroke="{t["line"]}" stroke-opacity="{t["line_o"]}"/>')
        parts.append(f'<text x="{x+28:.0f}" y="{top+42}" font-family="{MONO}" font-size="15" letter-spacing=".16em" fill="{t["a1"]}">{label}</text>')
        parts.append(f'<rect x="{x+28:.0f}" y="{top+54}" width="28" height="2" fill="{t["a2"]}"/>')
        for i, (head, sub) in enumerate(items):
            y = top + 96 + i * item_h
            parts.append(f'<circle cx="{x+33:.0f}" cy="{y-6}" r="4" fill="{t["a2"]}"/>')
            parts.append(f'<text x="{x+48:.0f}" y="{y}" font-family="{SANS}" font-size="19.5" font-weight="700" fill="{t["ink"]}">{escape(head)}</text>')
            for j, s in enumerate(sub):
                parts.append(f'<text x="{x+48:.0f}" y="{y+27+j*23}" font-family="{SANS}" font-size="16.5" fill="{t["muted"]}">{escape(s)}</text>')
    return frame(w, h, t, "".join(parts), uid, "Research and recognition",
                 "; ".join(f"{l}: " + ", ".join(f"{hd} ({' '.join(s)})" for hd, s in its) for l, its in RECOGNITION),
                 bg=t["bg2"])


def main():
    for name, t in THEMES.items():
        files = {f"hero-{name}.svg": hero(t, name),
                 f"metrics-{name}.svg": metrics(t, name),
                 f"recognition-{name}.svg": recognition(t, name),
                 f"principles-{name}.svg": principles(t, name),
                 f"stack-{name}.svg": stack(t, name),
                 f"timeline-{name}.svg": timeline(t, name)}
        for p in PROJECTS:
            files[f"card-{p['slug']}-{name}.svg"] = card(p, t, name)
        for fn, svg in files.items():
            (OUT / fn).write_text(svg, encoding="utf-8")
    print("wrote", len(list(OUT.glob("*.svg"))), "files to", OUT)


if __name__ == "__main__":
    main()
