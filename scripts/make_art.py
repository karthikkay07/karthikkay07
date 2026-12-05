#!/usr/bin/env python3
"""Generate the static profile artwork in assets/.

Palette: black and grey, with purple as the single highlight.
Usage:  python3 scripts/make_art.py assets
"""
import os, random, sys
from xml.sax.saxutils import escape as esc

# Fonts: SF Pro / SF Mono on Apple devices, closest system font elsewhere.
# (SF can't be embedded in the SVGs: Apple's licence forbids redistribution.)
SANS = "'SF Pro Display','SF Pro Text',-apple-system,BlinkMacSystemFont,Inter,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'SF Mono',ui-monospace,SFMono-Regular,Menlo,'JetBrains Mono',Consolas,monospace"

# Palette
BG = "#0a0a0b"        # surface
RAISED = "#111113"    # title bars, node fill
LINE = "#27272a"      # borders
GREY_4 = "#3f3f46"
GREY_5 = "#52525b"
MUTED = "#71717a"     # muted text
SEC = "#a1a1aa"       # secondary text
TEXT = "#fafafa"      # primary text
TEXT_2 = "#e4e4e7"
P = "#8b5cf6"         # purple
P_LIGHT = "#c4b5fd"
P_MID = "#a78bfa"
P_DEEP = "#5b3bc4"

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
random.seed(7)


def write(name, s):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(s)


# ---------------------------------------------------------------- HERO
def hero():
    W, H = 1200, 380
    layers = [(760, 4), (880, 6), (1000, 6), (1110, 3)]
    nodes = []
    for x, n in layers:
        gap = 230 / (n - 1)
        nodes.append([(x, H / 2 - 115 + i * gap) for i in range(n)])
    edges, signals = [], []
    for a, b in zip(nodes, nodes[1:]):
        for p in a:
            for q in b:
                edges.append(f'<line x1="{p[0]}" y1="{p[1]:.1f}" x2="{q[0]}" y2="{q[1]:.1f}"/>')
    hot = set()
    for _ in range(9):
        path = [random.choice(l) for l in nodes]
        hot.update(path)
        d = "M" + " L".join(f"{x},{y:.1f}" for x, y in path)
        col = random.choice(["url(#sig)", P, P_MID, P_LIGHT])
        signals.append(
            f'<path d="{d}" stroke="{col}" pathLength="100" stroke-dasharray="8 92" stroke-dashoffset="100">'
            f'<animate attributeName="stroke-dashoffset" values="100;0" dur="{random.uniform(2.4, 3.6):.2f}s" '
            f'begin="{random.uniform(0, 3):.2f}s" repeatCount="indefinite"/></path>')
    circles = []
    for li, l in enumerate(nodes):
        for i, (x, y) in enumerate(l):
            d = 1.6 + ((li * 7 + i * 3) % 10) / 10
            stroke = P if (x, y) in hot and (li + i) % 3 == 0 else GREY_5
            core = P_LIGHT if stroke == P else SEC
            circles.append(
                f'<circle cx="{x}" cy="{y:.1f}" r="7" fill="{RAISED}" stroke="{stroke}" stroke-width="2">'
                f'<animate attributeName="r" values="6;8.5;6" dur="{d:.1f}s" repeatCount="indefinite"/></circle>'
                f'<circle cx="{x}" cy="{y:.1f}" r="2.6" fill="{core}"/>')
    labels = "".join(f'<text x="{x}" y="{H - 34}" text-anchor="middle" class="lab">{t}</text>'
                     for (x, _), t in zip(layers, ["input", "attn", "mlp", "logits"]))
    chips = ["LLM Inference", "RAG & Evals", "Semantic Routing", "GPU Benchmarking"]
    cx, chip_svg = 64, []
    for i, c in enumerate(chips):
        w = len(c) * 8.2 + 30
        hi = i == 0
        chip_svg.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.9 + i * 0.15:.2f}s" dur=".5s" fill="freeze"/>'
            f'<rect x="{cx}" y="282" width="{w:.0f}" height="30" rx="15" fill="{P if hi else "#ffffff"}" fill-opacity="{.14 if hi else .04}" '
            f'stroke="{P_DEEP if hi else GREY_4}"/>'
            f'<text x="{cx + w / 2:.0f}" y="302" text-anchor="middle" class="chipt" fill="{P_LIGHT if hi else SEC}">{esc(c)}</text></g>')
        cx += w + 10
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Karthik, AI and ML engineer. An animated neural network with purple signals flowing through it.">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{RAISED}"/></linearGradient>
  <radialGradient id="glow" cx=".84" cy=".4" r=".42"><stop offset="0" stop-color="{P}" stop-opacity=".22"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></radialGradient>
  <linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="{TEXT}"/><stop offset=".55" stop-color="{P_LIGHT}"/><stop offset="1" stop-color="{P}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-0.25 0;0.25 0;-0.25 0" dur="9s" repeatCount="indefinite"/></linearGradient>
  <linearGradient id="sig" x1="0" x2="1"><stop offset="0" stop-color="{SEC}"/><stop offset="1" stop-color="{P}"/></linearGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{SEC}" opacity=".1"/></pattern>
  <filter id="blur"><feGaussianBlur stdDeviation="3"/></filter>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<style>
  .lab{{font:500 12px {MONO};fill:{MUTED};letter-spacing:1px}}
  .chipt{{font:600 13px {SANS}}}
  .rise{{opacity:0;animation:rise .9s ease-out forwards}}
  @keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
  .cur{{animation:blink 1.05s steps(1) infinite}}
  @keyframes blink{{50%{{opacity:0}}}}
</style>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <g stroke="{SEC}" stroke-opacity=".09" stroke-width="1">{"".join(edges)}</g>
  <g fill="none" stroke-width="3" stroke-linecap="round" filter="url(#blur)" opacity=".6">{"".join(signals)}</g>
  <g fill="none" stroke-width="2.2" stroke-linecap="round">{"".join(signals)}</g>
  {"".join(circles)}
  {labels}
  <g class="rise" style="animation-delay:.1s">
    <rect x="64" y="58" width="236" height="30" rx="8" fill="#ffffff08" stroke="{LINE}"/>
    <text x="80" y="78" style="font:500 14px {MONO}" fill="{SEC}"><tspan fill="{P_MID}">~</tspan> $ python -m karthik<tspan class="cur" fill="{TEXT_2}">▍</tspan></text>
  </g>
  <text x="60" y="176" class="rise" style="animation-delay:.3s;font:700 84px {SANS};letter-spacing:-2.5px" fill="url(#name)">Hi, I'm Karthik</text>
  <text x="64" y="222" class="rise" style="animation-delay:.5s;font:600 26px {SANS};letter-spacing:-.3px" fill="{TEXT_2}">AI / ML Engineer</text>
  <text x="64" y="256" class="rise" style="animation-delay:.7s;font:400 17px {SANS}" fill="{SEC}">I build and benchmark LLM systems: inference, routing and evaluation.</text>
  {"".join(chip_svg)}
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{LINE}"/>
</g>
</svg>'''


# ---------------------------------------------------------------- PROJECT CARDS
def card(slug, title, desc, lang, tags, glyph):
    W, H = 460, 230
    words, desc_lines, cur = desc.split(), [], ""
    for w_ in words:
        if len(cur) + len(w_) + 1 > 52:
            desc_lines.append(cur); cur = w_
        else:
            cur = (cur + " " + w_).strip()
    desc_lines.append(cur)
    dl = "".join(f'<tspan x="28" dy="{0 if i == 0 else 21}">{esc(l)}</tspan>' for i, l in enumerate(desc_lines))
    tx, tag_svg = 28, []
    for tg in tags:
        tw = len(tg) * 7.2 + 20
        tag_svg.append(f'<rect x="{tx:.0f}" y="178" width="{tw:.0f}" height="24" rx="12" fill="#ffffff" fill-opacity=".04" stroke="{GREY_4}"/>'
                       f'<text x="{tx + tw / 2:.0f}" y="194" text-anchor="middle" style="font:600 11.5px {SANS}" fill="{SEC}">{esc(tg)}</text>')
        tx += tw + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(desc)}">
<defs>
  <linearGradient id="bd" x1="0" x2="1"><stop offset="0" stop-color="{P}" stop-opacity="0"/><stop offset=".5" stop-color="{P}"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></linearGradient>
  <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="gl" cx="1" cy="0" r=".9"><stop offset="0" stop-color="{P}" stop-opacity=".16"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></radialGradient>
  <clipPath id="cl"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#cl)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect width="{W}" height="{H}" fill="url(#gl)"/>
  <rect x="-200" width="160" height="{H}" fill="url(#sh)" transform="skewX(-20)">
    <animate attributeName="x" values="-260;{W + 160};{W + 160}" keyTimes="0;.45;1" dur="6s" repeatCount="indefinite"/></rect>
  <rect x="0" y="0" width="{W}" height="2" fill="url(#bd)"/>
  <g transform="translate(28 30)">
    <rect x=".5" y=".5" width="43" height="43" rx="12" fill="{P}" fill-opacity=".12" stroke="{P_DEEP}"/>
    <text x="22" y="30" text-anchor="middle" style="font:700 20px {MONO}" fill="{P_LIGHT}">{glyph}</text>
  </g>
  <text x="86" y="50" style="font:700 22px {SANS};letter-spacing:-.3px" fill="{TEXT}">{esc(title)}</text>
  <text x="86" y="70" style="font:500 12px {MONO}" fill="{MUTED}">karthikkay07/{esc(slug)}</text>
  <text x="28" y="110" style="font:400 14.5px {SANS}" fill="{SEC}">{dl}</text>
  {"".join(tag_svg)}
  <circle cx="{W - 100}" cy="190" r="5" fill="none" stroke="{SEC}" stroke-width="2"/>
  <text x="{W - 88}" y="195" style="font:500 13px {SANS}" fill="{TEXT_2}">{esc(lang)}</text>
  <text x="{W - 28}" y="50" text-anchor="end" style="font:600 18px {SANS}" fill="{P_MID}">↗</text>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{LINE}"/>
</g>
</svg>'''


# ---------------------------------------------------------------- DIVIDER + FOOTER
def divider():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="12" viewBox="0 0 1200 12" role="img" aria-label="">
<defs><linearGradient id="d" x1="0" x2="1"><stop offset="0" stop-color="{GREY_4}" stop-opacity="0"/><stop offset=".3" stop-color="{GREY_4}"/><stop offset=".5" stop-color="{P}"/><stop offset=".7" stop-color="{GREY_4}"/><stop offset="1" stop-color="{GREY_4}" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-.3 0;.3 0;-.3 0" dur="7s" repeatCount="indefinite"/></linearGradient></defs>
<rect x="0" y="5" width="1200" height="2" rx="1" fill="url(#d)"/>
</svg>'''


def footer():
    W, H = 1200, 160
    waves = []
    for i, (col, op, amp, dur) in enumerate([(GREY_4, .45, 18, 8), (GREY_5, .35, 24, 10), (P, .38, 14, 7)]):
        base = 70 + i * 22
        a = f"M0 {base} C300 {base - amp} 600 {base + amp} 900 {base} S1200 {base - amp} 1200 {base} V{H} H0Z"
        b = f"M0 {base} C300 {base + amp} 600 {base - amp} 900 {base} S1200 {base + amp} 1200 {base} V{H} H0Z"
        waves.append(f'<path fill="{col}" fill-opacity="{op}" d="{a}"><animate attributeName="d" values="{a};{b};{a}" dur="{dur}s" repeatCount="indefinite"/></path>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Thanks for visiting">
<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>{"".join(waves)}
<text x="{W / 2}" y="52" text-anchor="middle" style="font:600 20px {SANS};letter-spacing:-.2px" fill="{TEXT_2}">loss <tspan fill="{P_MID}">↓</tspan> · throughput <tspan fill="{P_MID}">↑</tspan> · thanks for stopping by</text>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{LINE}"/></g>
</svg>'''


CARDS = [
    ("semantic-router", "Semantic Router", "Go service that classifies query intent with an LLM and routes it to the right model, with fallbacks, guardrails and metrics.",
     "Go", ["LLM routing", "Prometheus", "REST"], "⇄"),
    ("gpu-aware-optimiser", "GPU-Aware Optimiser", "Benchmarks llama.cpp on CPU vs GPU across threads, batch size and quantisation, and tunes configs with Bayesian optimisation.",
     "Python", ["llama.cpp", "Optuna", "Benchmarking"], "⚡"),
    ("EvalAI", "EvalAI", "RAG pipeline over Wikipedia and arXiv, scored by an LLM judge for faithfulness, relevancy and hallucination.",
     "Python", ["RAG", "ChromaDB", "LLM-as-judge"], "✓"),
    ("pixel-buddies", "Pixel Buddies", "Animated pixel-art companions that live above your prompt in Claude Code and react to your work through hooks.",
     "TypeScript", ["Claude Code", "Pixel art", "Plugin"], "◆"),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    write("hero.svg", hero())
    write("divider.svg", divider())
    write("footer.svg", footer())
    for c in CARDS:
        write(f"card-{c[0].lower()}.svg", card(*c))
    print(f"wrote artwork to {OUT}")
