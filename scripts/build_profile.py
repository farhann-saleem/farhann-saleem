"""Build every SVG used in README.md. Standard library only.

    python3 scripts/contributions.py   # refresh PR and issue counts (needs gh)
    python3 scripts/build_profile.py   # rebuild the SVGs in assets/
    scripts/encode_videos.sh           # rebuild the startup videos (needs ffmpeg)

To restyle, edit THEMES. To change startups, edit STARTUPS.
"""
import base64
import json
import math
import random
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "scripts" / "src"
OUT = ROOT / "assets"

NAME = "Farhan Saleem"
ROLES = ["Co-founder of RapidFetch", "CTO of Medigify, a startup for a cause",
         "Teaching machines to talk and edit video", "Open source contributor"]

# Greys come from the profile photo's backdrop, #4e515a.
THEMES = {
    "dark": dict(text="#eef0f4", muted="#a9adb8", dim="#767a87", card="#12161d", line="#3a3f49",
                 accent="#a9adb9", lit=("#ffffff", "#cdd0d9"), halo="#4e515a", glow=".95", glyph="#b4b8c4", issue="#35d0ba"),
    "light": dict(text="#1b1d22", muted="#565a65", dim="#8d919d", card="#ffffff", line="#c6cad2",
                  accent="#4e515a", lit=("#14161a", "#33363d"), halo="#4e515a", glow=".26", glyph="#4e515a", issue="#0b8577"),
}

STARTUPS = [
    dict(id="rapidfetch", height=281, name="RapidFetch", tag="Co-founder", url="rapidfetch.io", url_width=98, logo="rapidfetch.png",
         pitch=["Raw clip in,", "finished reel out."],
         about=["AI video editor for Claude and ChatGPT:", "cuts, captions, graphics and sound."]),
    dict(id="medigify", height=259, name="Medigify", tag="Medigify is a startup for a cause", url="medigify.com", url_width=103, logo="medigify.png",
         pitch=["Exam prep that medical", "students can afford."],
         about=["10,000+ past-paper questions. Start free,", "then Rs 299 a module for a whole year."]),
]

ALSO_BUILT = [
    ("checkmate", "CheckMate AI", "Finds security holes in AI-written code."),
    ("jmcp", "jmcp", "Debugs Jaeger traces from your terminal."),
    ("clipheist", "ClipHeist", "Turns a GTA 6 stream into ready-to-post clips."),
    ("kenjaku", "Kenjaku", "Learns a YouTube channel's editing style."),
]

PROJECTS = {  # repo -> (label, avatar)
    "hermetoproject/hermeto": ("Hermeto", "hermetoproject"),
    "meshery/meshery": ("Meshery", "meshery"),
    "jaegertracing/jaeger": ("Jaeger", "jaegertracing"),
    "vitessio/vitess": ("Vitess", "vitessio"),
    "traceroot-ai/traceroot": ("TraceRoot", "traceroot-ai"),
    "krkn-chaos/krkn": ("Krkn", "krkn-chaos"),
    "chatvector-ai/chatvector-ai": ("ChatVector", "chatvector-ai"),
    "kubeedge/ianvs": ("Ianvs", "kubeedge"),
    "aiondemand/aiondemand": ("AIoD", "aiondemand"),
    "pycaret/pycaret": ("PyCaret", "pycaret"),
}

SLOTS = [  # x, y, repo shown with pull requests, repo shown with issues
    (170, 168, "hermetoproject/hermeto", "hermetoproject/hermeto"),
    (670, 168, "meshery/meshery", "kubeedge/ianvs"),
    (110, 334, "traceroot-ai/traceroot", "traceroot-ai/traceroot"),
    (730, 334, "jaegertracing/jaeger", "jaegertracing/jaeger"),
    (280, 408, "vitessio/vitess", "aiondemand/aiondemand"),
    (560, 408, "krkn-chaos/krkn", "pycaret/pycaret"),
    (420, 156, "chatvector-ai/chatvector-ai", "chatvector-ai/chatvector-ai"),
]

# icon -> brand colour, (dark, light) pair, or None for the theme's text colour
TECH = dict(python=("#6fb0e6", "#2f6ea3"), typescript="#3178c6", go=("#2cc9ea", "#007d9c"), rust=None, cplusplus="#659ad2", pytorch="#ee4c2c",
            huggingface="#f5b800", langchain="#2f9e8f", fastapi="#009688", react="#39b5d6", nextdotjs=None,
            postgresql="#5b8fc7", supabase="#35b57a", docker="#2496ed", kubernetes="#4a7fe8",
            opentelemetry="#f5a800", jaeger="#60d0e4", cloudflare="#f38020", ffmpeg="#3fa34d",
            githubactions="#2088ff", linux=None)


def data_uri(path, mime):
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def image(name):
    path = SRC / "img" / name
    mime = {".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml"}[path.suffix]
    return data_uri(path, mime)


def font(family, name, weight=400):
    src = data_uri(SRC / "fonts" / f"{name}.woff2", "font/woff2")
    return f"@font-face{{font-family:'{family}';font-weight:{weight};src:url({src}) format('woff2')}}"


def icon_path(name):
    return re.search(r' d="([^"]+)"', (SRC / "icons" / f"{name}.svg").read_text()).group(1)


def display():
    return font("Display", "unbounded-600", 600)


def body():
    return font("Body", "outfit-400") + font("Body", "outfit-500", 600)


REDUCED = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(name, w, h, label, style, content):
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'aria-label="{escape(label)}"><title>{escape(label)}</title><style>{style}{REDUCED}</style>{content}</svg>\n')


def hero(mode, t):
    w, h, cx = 840, 218, 420
    rng = random.Random(7)
    kanji = "呪言共鳴羂索里香神威術式領域展開"
    rows = []
    for r in range(8):
        line = "".join(f'<tspan x="{24 + c * 22}">{rng.choice(kanji)}</tspan>'
                       for c in range(37) if rng.random() < .62)
        rows.append(f'<text y="{26 + r * 20}" opacity="{rng.uniform(.35, .8):.2f}">{line}</text>')
    step, cycle = 100 / len(ROLES), 3.2 * len(ROLES)
    show = (f"@keyframes role{{0%{{opacity:0;transform:translateY(10px)}}{step * .14:.2f}%,{step * .84:.2f}%"
            f"{{opacity:1;transform:none}}{step:.2f}%,100%{{opacity:0;transform:translateY(-10px)}}}}")
    roles = "".join(f'<text class="role" x="{cx}" y="196" style="animation-delay:{i * 3.2}s">{escape(r)}</text>'
                    for i, r in enumerate(ROLES))
    style = display() + body() + font("Kanji", "kanji") + f"""
.name{{font:600 66px Display,'Segoe UI',sans-serif;text-anchor:middle;letter-spacing:-1.5px}}
.role{{font:400 24px Body,'Segoe UI',sans-serif;text-anchor:middle;fill:{t['muted']};opacity:0;animation:role {cycle}s infinite both}}
.k text{{font:400 14px Kanji,sans-serif;fill:{t['glyph']}}}
.spot{{transform-origin:{cx}px 112px;animation:wander 15s ease-in-out infinite}}
@keyframes wander{{0%,100%{{transform:translate(-210px,-6px)}}25%{{transform:translate(-20px,14px) scale(1.08)}}
50%{{transform:translate(215px,-8px)}}75%{{transform:translate(40px,16px) scale(1.05)}}}}
{show}@media(prefers-reduced-motion:reduce){{.role:first-of-type{{opacity:1}}}}"""
    spot = f'<ellipse class="spot" cx="{cx}" cy="112" rx="230" ry="118" fill="url(#s)"/>'
    content = f"""<defs>
<radialGradient id="s"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<radialGradient id="g"><stop offset="0" stop-color="{t['halo']}" stop-opacity="{t['glow']}"/><stop offset=".55" stop-color="{t['halo']}" stop-opacity=".22"/><stop offset="1" stop-color="{t['halo']}" stop-opacity="0"/></radialGradient>
<linearGradient id="n" x2="0" y2="1"><stop offset="0" stop-color="{t['lit'][0]}"/><stop offset="1" stop-color="{t['lit'][1]}"/></linearGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">{spot}</mask></defs>
<ellipse class="spot" cx="{cx}" cy="106" rx="240" ry="84" fill="url(#g)"/>
<g class="k" mask="url(#m)"><g opacity=".32">{''.join(rows)}</g></g>
<text class="name" x="{cx}" y="134" fill="{t['dim']}">{NAME}</text>
<g mask="url(#m)"><text class="name" x="{cx}" y="134" fill="url(#n)">{NAME}</text></g>
<g>{roles}</g>"""
    svg(f"hero-{mode}", w, h, f"{NAME}. {', '.join(ROLES)}.", style, content)


def startup(mode, t, s):
    w, h = 336, s["height"]
    style = display() + body() + f"""
.n{{font:600 22px Display,sans-serif;fill:{t['text']}}}.g{{font:400 15px Body,sans-serif;fill:{t['muted']}}}
.p{{font:600 25px Body,sans-serif;fill:{t['text']}}}.b{{font:400 16.5px Body,sans-serif;fill:{t['muted']}}}
.u{{font:600 17px Body,sans-serif;fill:{t['accent']}}}
.go{{animation:go 2.6s ease-in-out infinite}}@keyframes go{{50%{{transform:translate(3px,-3px)}}}}"""
    y = (h - 222) / 2
    pitch = "".join(f'<text class="p" x="22" y="{y + 92 + i * 30}">{escape(line)}</text>' for i, line in enumerate(s["pitch"]))
    about = "".join(f'<text class="b" x="22" y="{y + 156 + i * 23}">{escape(line)}</text>' for i, line in enumerate(s["about"]))
    ux, uy = 22 + s["url_width"] + 9, y + 218
    content = f"""<defs><clipPath id="l"><rect x="22" y="{y}" width="46" height="46" rx="11"/></clipPath></defs>
<image x="22" y="{y}" width="46" height="46" clip-path="url(#l)" href="{image(s['logo'])}"/>
<text class="n" x="80" y="{y + 21}">{s['name']}</text><text class="g" x="80" y="{y + 42}">{escape(s['tag'])}</text>{pitch}{about}
<text class="u" x="22" y="{uy}">{s['url']}</text>
<path class="go" d="M{ux} {uy - 1}l10-10m-8 0h8v8" fill="none" stroke="{t['accent']}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>"""
    svg(f"{s['id']}-{mode}", w, h, f"{s['name']}. {' '.join(s['pitch'])} {' '.join(s['about'])}", style, content)


def also_built(mode, t):
    style = display() + f".h{{font:600 22px Display,sans-serif;fill:{t['text']};text-anchor:middle}}"
    svg(f"also-built-{mode}", 840, 56, "Also built", style, '<text class="h" x="420" y="36">Also built</text>')
    style = display() + body() + f"""
.n{{font:600 17px Display,sans-serif;fill:{t['text']}}}.b{{font:400 17px Body,sans-serif;fill:{t['muted']}}}"""
    for slug, name, about in ALSO_BUILT:
        svg(f"built-{slug}-{mode}", 412, 96, f"{name}. {about}", style,
            f'<rect x="1" y="5" width="410" height="86" rx="14" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
            f'<text class="n" x="22" y="43">{name}</text><text class="b" x="22" y="70">{escape(about)}</text>'
            f'<path d="M377 43l10-10m-8 0h8v8" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')


def graph(mode, t):
    """Contribution map that melts from merged pull requests into reported issues and back."""
    data = json.loads((SRC / "contributions.json").read_text())
    prs, issues = data["prs"], data["issues"]
    w, h, cx, cy, cr = 840, 492, 420, 294, 46
    style = display() + body() + f"""
.ti{{font:600 23px Display,sans-serif;text-anchor:middle;fill:{t['text']}}}
.p{{font:600 16px Body,sans-serif;fill:{t['text']}}}.c{{font:600 14px Body,sans-serif;fill:{t['card']};text-anchor:middle}}
.a,.b,.fa,.fb,.goo,.tf,.ts,.pop{{animation:5s ease-in-out infinite}}.b,.fb{{opacity:0}}
.a{{animation-name:a}}.b{{animation-name:b}}.fa,.fb,.pop{{transform-box:fill-box;transform-origin:center}}.fa{{animation-name:fa}}.fb{{animation-name:fb}}
.goo{{animation-name:goo;animation-timing-function:step-end}}.tf{{animation-name:tf}}.ts{{animation-name:ts}}.pop{{animation-name:pop}}
@keyframes a{{0%,42%{{opacity:1;filter:blur(0)}}48%,94%{{opacity:0;filter:blur(8px)}}100%{{opacity:1;filter:blur(0)}}}}
@keyframes b{{0%,42.5%{{opacity:0;filter:blur(8px)}}49%,92%{{opacity:1;filter:blur(0)}}98%,100%{{opacity:0;filter:blur(8px)}}}}
@keyframes goo{{0%{{filter:none}}42%{{filter:url(#goo)}}49%{{filter:none}}92%{{filter:url(#goo)}}99.6%{{filter:none}}}}
@keyframes fa{{0%,42%{{transform:scaleX(1);opacity:1}}45.4%{{transform:scaleX(0);opacity:1}}45.5%,96.4%{{transform:scaleX(0);opacity:0}}96.5%{{transform:scaleX(0);opacity:1}}100%{{transform:scaleX(1);opacity:1}}}}
@keyframes fb{{0%,45.4%{{transform:scaleX(0);opacity:0}}45.5%{{transform:scaleX(0);opacity:1}}49%,92%{{transform:scaleX(1);opacity:1}}96.4%{{transform:scaleX(0);opacity:1}}96.5%,100%{{transform:scaleX(0);opacity:0}}}}
@keyframes tf{{0%,42%{{fill:{t['accent']}}}49%,92%{{fill:{t['issue']}}}100%{{fill:{t['accent']}}}}}
@keyframes ts{{0%,42%{{stroke:{t['accent']}}}49%,92%{{stroke:{t['issue']}}}100%{{stroke:{t['accent']}}}}}
@keyframes pop{{0%,42%{{transform:none}}46%{{transform:scale(1.3)}}50%,92%{{transform:none}}96%{{transform:scale(1.3)}}100%{{transform:none}}}}
.flow{{fill:none;stroke:{t['text']};stroke-width:2.4;stroke-linecap:round;stroke-dasharray:14 400;animation:flow 4.5s linear infinite}}
@keyframes flow{{from{{stroke-dashoffset:14}}to{{stroke-dashoffset:-400}}}}
.ring{{transform-origin:{cx}px {cy}px;animation:ring 4s ease-out infinite,ts 5s ease-in-out infinite}}
@keyframes ring{{from{{opacity:.55;transform:scale(1)}}to{{opacity:0;transform:scale(1.55)}}}}
@media(prefers-reduced-motion:reduce){{.flow{{opacity:0}}}}"""

    def melt(first, second, cls, x, y):
        if first == second:
            return f'<text class="{cls}" x="{x}" y="{y}">{first}</text>'
        return (f'<g class="goo"><text class="{cls} a" x="{x}" y="{y}">{first}</text>'
                f'<text class="{cls} b" x="{x}" y="{y}">{second}</text></g>')

    defs, wires, plates = [], [], []

    def node(key, x, y, repo, number, cls=""):
        label, avatar = PROJECTS[repo]
        size = 48 + min(prs.get(repo, 0), 8) * 3
        s2, rx, pill = size / 2, size * .24, 9 * len(label) + 54
        py = y - s2 - 36 if y < 220 else y + s2 + 9
        bx = x + pill / 2 - 16
        defs.append(f'<clipPath id="{key}"><rect x="{x - s2 + 4}" y="{y - s2 + 4}" width="{size - 8}" height="{size - 8}" rx="{rx - 3:.1f}"/></clipPath>')
        return (f'<g class="{cls}"><rect x="{x - s2}" y="{y - s2}" width="{size}" height="{size}" rx="{rx:.1f}" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
                f'<image x="{x - s2 + 4}" y="{y - s2 + 4}" width="{size - 8}" height="{size - 8}" clip-path="url(#{key})" href="{image(f"av-{avatar}.jpg")}"/>'
                f'<rect x="{x - pill / 2:.1f}" y="{py}" width="{pill:.1f}" height="29" rx="14.5" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
                f'<text class="p" x="{x - pill / 2 + 14:.1f}" y="{py + 20}">{label}</text>'
                f'<g class="pop"><circle class="tf" cx="{bx:.1f}" cy="{py + 14.5}" r="10.5" fill="{t["accent"]}"/>'
                f'{melt(*number, "c", f"{bx:.1f}", py + 19.3)}</g></g>')

    for i, (x, y, pr_repo, issue_repo) in enumerate(SLOTS):
        d = math.hypot(x - cx, y - cy)
        ux, uy = (x - cx) / d, (y - cy) / d
        x1, y1 = cx + ux * cr, cy + uy * cr
        bend = 0 if x == cx else (-1 if (x < cx) == (y < cy) else 1) * d * .16
        mx, my = (x1 + x) / 2 - uy * bend, (y1 + y) / 2 + ux * bend
        path = f"M{x1:.1f} {y1:.1f}Q{mx:.1f} {my:.1f} {x} {y}"
        wires.append(f'<path class="ts" d="{path}" fill="none" stroke="{t["accent"]}" stroke-opacity=".6" stroke-width="2"/>'
                     f'<path class="flow" d="{path}" style="animation-delay:-{i * .9:.1f}s"/>')
        n, m = prs.get(pr_repo, 0), issues.get(issue_repo, 0)
        if pr_repo == issue_repo:
            plates.append(node(f"k{i}", x, y, pr_repo, (n, m)))
        else:
            plates.append(node(f"k{i}", x, y, pr_repo, (n, n), "fa") + node(f"j{i}", x, y, issue_repo, (m, m), "fb"))

    total_prs = sum(prs.get(s[2], 0) for s in SLOTS)
    total_issues = sum(issues.get(s[3], 0) for s in SLOTS)
    first, second = f"{total_prs} merged pull requests", f"{total_issues} issues reported"
    content = f"""<defs>{''.join(defs)}<clipPath id="me"><circle cx="{cx}" cy="{cy}" r="{cr - 4}"/></clipPath>
<filter id="goo" x="-20%" y="-60%" width="140%" height="220%"><feColorMatrix values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 20 -6"/></filter></defs>
{melt(first, second, "ti", cx, 42)}{''.join(wires)}
<circle class="ring ts" cx="{cx}" cy="{cy}" r="{cr}" fill="none" stroke="{t['accent']}" stroke-width="1.5"/>
<circle class="ts" cx="{cx}" cy="{cy}" r="{cr}" fill="{t['card']}" stroke="{t['accent']}" stroke-width="2"/>
<image x="{cx - cr + 4}" y="{cy - cr + 4}" width="{2 * cr - 8}" height="{2 * cr - 8}" clip-path="url(#me)" href="{image('av-farhann-saleem.jpg')}"/>{''.join(plates)}"""
    svg(f"graph-{mode}", w, h, f"{first}, {second}, across open source projects", style, content)


def tech(mode, t):
    w, h, size, step = 840, 60, 32, 78
    total = step * len(TECH)

    def fill(color):
        if isinstance(color, tuple):
            return color[mode == "light"]
        return color or t["text"]

    icons = "".join(
        f'<path transform="translate({i * step + off} 14) scale({size / 24:.4f})" fill="{fill(color)}" d="{icon_path(name)}"/>'
        for off in (0, total) for i, (name, color) in enumerate(TECH.items()))
    style = f".t{{animation:t {len(TECH) * 2}s linear infinite}}@keyframes t{{to{{transform:translateX(-{total}px)}}}}"
    content = f"""<defs><linearGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".07" stop-color="#fff"/><stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="url(#g)"/></mask></defs><g mask="url(#m)"><g class="t">{icons}</g></g>"""
    svg(f"tech-{mode}", w, h, "Works with " + ", ".join(TECH), style, content)


def social():
    mail = "M2 4h20a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H2a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1Zm1.9 2L12 12.4 20.1 6ZM3 8v10h18V8l-9 7Z"
    for name, label, d in (("linkedin", "LinkedIn", icon_path("linkedin")), ("email", "Email", mail)):
        svg(f"social-{name}", 28, 28, label, "", f'<path transform="translate(2 2)" fill="#8b949e" fill-rule="evenodd" d="{d}"/>')


if __name__ == "__main__":
    for mode, theme in THEMES.items():
        hero(mode, theme)
        graph(mode, theme)
        tech(mode, theme)
        also_built(mode, theme)
        for item in STARTUPS:
            startup(mode, theme, item)
    social()
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.stat().st_size / 1024:6.0f} KB  {f.name}")
