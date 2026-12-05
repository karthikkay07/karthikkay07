#!/usr/bin/env python3
"""Render self-hosted stats cards for the profile README.

Writes two SVGs into OUT_DIR:
  training-curve.svg  headline numbers + weekly contributions line chart
  languages.svg       share of code by language across public repos

Data comes from the GitHub GraphQL API (needs GITHUB_TOKEN), or from a JSON
file with the same normalised shape via --from-json (for local previews).

Usage:  python3 scripts/profile_stats.py OUT_DIR [--user LOGIN] [--from-json FILE]
No third-party dependencies.
"""
import argparse, datetime as dt, json, os, urllib.request
from xml.sax.saxutils import escape as esc

SANS = "'SF Pro Display','SF Pro Text',-apple-system,BlinkMacSystemFont,Inter,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'SF Mono',ui-monospace,SFMono-Regular,Menlo,'JetBrains Mono',Consolas,monospace"

# Surface and text inks, shared with the rest of the profile artwork.
# Black and grey, with purple as the single highlight.
SURFACE, BORDER = "#0a0a0b", "#27272a"
TEXT_1, TEXT_2, TEXT_3 = "#fafafa", "#a1a1aa", "#71717a"
GRID = "#ffffff0d"
LINE = "#a78bfa"          # single series: purple
PURPLE = "#8b5cf6"
# Language slots, checked on #0a0a0b: adjacent pairs separate under normal
# and colour-blind vision, and all clear 3:1 contrast. Every segment is also
# labelled by name in the legend. Fixed order, never cycled.
SLOTS = ["#8b5cf6", "#d4d4d8", "#a1a1aa", "#6d6d78"]
OTHER = None              # drawn as an outline, not a fifth grey
# Colour follows the language, not its rank.
LANG_SLOT = {"TypeScript": 0, "Python": 1, "Go": 2, "HTML": 3}

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GraphQL error: {body['errors']}")
    u = body["data"]["user"]
    cc = u["contributionsCollection"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {
        "days": [[d["date"], d["contributionCount"]]
                 for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]],
        "total": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "repos": u["repositories"]["totalCount"],
        "languages": langs,
    }


def streaks(days):
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    # Current streak may end today or yesterday (today is often still empty).
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1
    cur = 0
    while i >= 0 and counts[i] > 0:
        cur += 1
        i -= 1
    return cur, longest


def nice_max(v):
    for m in (4, 8, 10, 20, 40, 50, 100, 200, 400, 500, 1000):
        if v <= m:
            return m
    return ((v // 500) + 1) * 500


def fmt(n):
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


# ------------------------------------------------------------------ training curve
def training_curve(d):
    W, H = 1200, 470
    days = d["days"]
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    pts = [sum(c for _, c in w) for w in weeks]
    cur, longest = streaks(days)
    active = sum(1 for _, c in days if c > 0)

    tiles = [("contributions", fmt(d["total"]), "last 12 months"),
             ("commits", fmt(d["commits"]), f"{d['prs']} PR{'s' * (d['prs'] != 1)} · {d['issues']} issue{'s' * (d['issues'] != 1)}"),
             ("active days", f"{active}", "days with a contribution"),
             ("current streak", f"{cur}d", f"longest {longest}d"),
             ("stars earned", fmt(d["stars"]), f"across {d['repos']} repos")]
    tw, tg, tx0, ty = 212, 15, 40, 92
    tile_svg = []
    for i, (label, value, sub) in enumerate(tiles):
        x = tx0 + i * (tw + tg)
        tile_svg.append(
            f'<g class="rise" style="animation-delay:{.1 + i * .08:.2f}s">'
            f'<rect x="{x}" y="{ty}" width="{tw}" height="92" rx="12" fill="#ffffff06" stroke="{BORDER}"/>'
            f'<text x="{x + 18}" y="{ty + 26}" class="k">{esc(label.upper())}</text>'
            f'<text x="{x + 18}" y="{ty + 62}" class="v">{esc(value)}</text>'
            f'<text x="{x + 18}" y="{ty + 80}" class="s">{esc(sub)}</text></g>')

    # Plot area
    px0, px1, py0, py1 = 88, W - 40, 232, H - 56
    ymax = nice_max(max(pts) if pts else 1)
    n = max(len(pts) - 1, 1)
    X = lambda i: px0 + (px1 - px0) * i / n
    Y = lambda v: py1 - (py1 - py0) * v / ymax

    grid = []
    for k in range(5):
        v = ymax * k / 4
        y = Y(v)
        grid.append(f'<line x1="{px0}" x2="{px1}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}"/>'
                    f'<text x="{px0 - 12}" y="{y + 4:.1f}" text-anchor="end" class="ax">{v:g}</text>')
    seen = set()
    for i, w in enumerate(weeks):
        m =dt.date.fromisoformat(w[-1][0])
        key = (m.year, m.month)
        if m.day <= 7 and key not in seen and 0 < i < len(weeks) - 1:
            seen.add(key)
            grid.append(f'<text x="{X(i):.1f}" y="{py1 + 24}" text-anchor="middle" class="ax">{m.strftime("%b")}</text>')

    # Smooth path (Catmull-Rom → cubic Bézier), clamped so it never dips below 0.
    P = [(X(i), Y(v)) for i, v in enumerate(pts)]
    def smooth(points):
        if len(points) < 2:
            return ""
        s = f"M{points[0][0]:.1f},{points[0][1]:.1f}"
        for i in range(len(points) - 1):
            p0 = points[max(i - 1, 0)]; p1 = points[i]; p2 = points[i + 1]; p3 = points[min(i + 2, len(points) - 1)]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(py1, p1[1] + (p2[1] - p0[1]) / 6))
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(py1, p2[1] - (p3[1] - p1[1]) / 6))
            s += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
        return s
    line = smooth(P)
    area = f"{line} L{px1:.1f},{py1} L{px0},{py1} Z" if line else ""

    peak_i = max(range(len(pts)), key=lambda i: pts[i]) if pts else 0
    pk_x, pk_y = P[peak_i] if P else (px0, py1)
    peak_week = dt.date.fromisoformat(weeks[peak_i][0][0]).strftime("%-d %b") if weeks else ""
    anchor = "end" if pk_x > px1 - 160 else "start"
    lx = pk_x - 14 if anchor == "end" else pk_x + 14
    last_x, last_y = P[-1] if P else (px1, py1)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Training curve: {d['total']} contributions in the last 12 months, {d['commits']} commits, current streak {cur} days, longest {longest} days. Weekly contributions peaked at {pts[peak_i] if pts else 0} in the week of {peak_week}.">
<defs>
  <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LINE}" stop-opacity=".28"/><stop offset="1" stop-color="{LINE}" stop-opacity="0"/></linearGradient>
  <radialGradient id="glow" cx="1" cy="0" r=".7"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".14"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
  <linearGradient id="top" x1="0" x2="1"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0"/><stop offset=".5" stop-color="#8b5cf6"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></linearGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>
</defs>
<style>
  .t{{font:700 22px {SANS};fill:{TEXT_1}}}
  .st{{font:500 13px {MONO};fill:{TEXT_3}}}
  .k{{font:600 11px {MONO};fill:{TEXT_3};letter-spacing:1.2px}}
  .v{{font:700 30px {SANS};fill:{TEXT_1}}}
  .s{{font:400 12.5px {SANS};fill:{TEXT_2}}}
  .ax{{font:500 11.5px {MONO};fill:{TEXT_3}}}
  .pk{{font:600 12.5px {SANS};fill:{TEXT_1}}}
  .rise{{opacity:0;animation:rise .7s ease-out forwards}}
  @keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
  .draw{{stroke-dasharray:100;stroke-dashoffset:100;animation:draw 2.2s .5s cubic-bezier(.4,0,.2,1) forwards}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  .fade{{opacity:0;animation:fade 1s 1.6s ease-out forwards}}
  @keyframes fade{{to{{opacity:1}}}}
</style>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="{SURFACE}"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <rect width="{W}" height="2" fill="url(#top)"/>
  <text x="40" y="50" class="t">Training curve</text>
  <text x="40" y="72" class="st">contributions per week · last 52 weeks · updated {dt.date.today().strftime("%-d %b %Y")}</text>
  {"".join(tile_svg)}
  {"".join(grid)}
  <line x1="{px0}" x2="{px1}" y1="{py1}" y2="{py1}" stroke="#3f3f46"/>
  <path d="{area}" fill="url(#fill)" class="fade"/>
  <path d="{line}" fill="none" stroke="{LINE}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" pathLength="100" class="draw"/>
  <g class="fade">
    <circle cx="{pk_x:.1f}" cy="{pk_y:.1f}" r="5" fill="{LINE}" stroke="{SURFACE}" stroke-width="2"/>
    <text x="{lx:.1f}" y="{pk_y + 4:.1f}" text-anchor="{anchor}" class="pk">peak · {pts[peak_i] if pts else 0} in week of {peak_week}</text>
    <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="5" fill="{SURFACE}" stroke="{LINE}" stroke-width="2"/>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{BORDER}"/>
</g>
</svg>'''


# ------------------------------------------------------------------ languages
def languages(d):
    W, H = 1200, 190
    items = sorted(d["languages"].items(), key=lambda kv: -kv[1])
    total = sum(v for _, v in items) or 1
    named, other = [], 0
    used = set()
    for name, v in items:
        slot = LANG_SLOT.get(name)
        if slot is None:
            free = [i for i in range(len(SLOTS)) if i not in used and i not in LANG_SLOT.values()]
            free = free or [i for i in range(len(SLOTS)) if i not in used]
            slot = free[0] if free and len(named) < len(SLOTS) else None
        if slot is None or slot in used or v / total < 0.01:
            other += v
            continue
        used.add(slot)
        named.append((name, v, SLOTS[slot]))
    if other:
        named.append(("Other", other, OTHER))

    bx0, bx1, by, bh, gap = 40, W - 40, 88, 14, 2
    avail = bx1 - bx0 - gap * (len(named) - 1)
    segs, legend, x = [], [], bx0
    for i, (name, v, col) in enumerate(named):
        w = max(avail * v / total, 3)
        delay = .2 + i * .12
        paint = f'fill="{col}"' if col else 'fill="none" stroke="#71717a" stroke-width="1.5"'
        segs.append(f'<rect x="{x:.1f}" y="{by}" width="{w:.1f}" height="{bh}" rx="4" {paint} '
                    f'style="transform-origin:{x:.1f}px {by}px;animation:grow .9s {delay:.2f}s cubic-bezier(.4,0,.2,1) both"/>')
        x += w + gap
    lx = 40
    for name, v, col in named:
        pct = f"{100 * v / total:.1f}%"
        dot = f'fill="{col}"' if col else 'fill="none" stroke="#71717a" stroke-width="1.5"'
        legend.append(f'<circle cx="{lx + 5}" cy="140" r="5" {dot}/>'
                      f'<text x="{lx + 18}" y="145"><tspan class="ln">{esc(name)}</tspan>'
                      f'<tspan class="lp" dx="8">{pct}</tspan></text>')
        lx += 18 + len(name) * 9 + 8 + len(pct) * 8 + 36
    summary = ", ".join(f"{n} {100 * v / total:.0f}%" for n, v, _ in named)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Languages across public repositories: {esc(summary)}.">
<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  <linearGradient id="top" x1="0" x2="1"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0"/><stop offset=".5" stop-color="#8b5cf6"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></linearGradient></defs>
<style>
  .t{{font:700 22px {SANS};fill:{TEXT_1}}}
  .st{{font:500 13px {MONO};fill:{TEXT_3}}}
  .ln{{font:600 14px {SANS};fill:{TEXT_1}}}
  .lp{{font:500 13px {MONO};fill:{TEXT_2}}}
  @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
</style>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="{SURFACE}"/>
  <rect width="{W}" height="2" fill="url(#top)"/>
  <text x="40" y="50" class="t">Languages</text>
  <text x="40" y="72" class="st">share of code across public repos</text>
  {"".join(segs)}
  {"".join(legend)}
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{BORDER}"/>
</g>
</svg>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "karthikkay07"))
    ap.add_argument("--from-json")
    a = ap.parse_args()
    if a.from_json:
        with open(a.from_json) as f:
            data = json.load(f)
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set")
        data = fetch(a.user, token)
    os.makedirs(a.out, exist_ok=True)
    for name, svg in (("training-curve.svg", training_curve(data)), ("languages.svg", languages(data))):
        with open(os.path.join(a.out, name), "w") as f:
            f.write(svg)
    print(f"wrote stats for {a.user}: {data['total']} contributions, {len(data['languages'])} languages")


if __name__ == "__main__":
    main()
