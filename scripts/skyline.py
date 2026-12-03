"""Writes dist/skyline-{light,dark}.svg: the last year of contributions as an isometric city.

Run: GH_TOKEN=... python3 scripts/skyline.py <login>
"""
import json
import math
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

from theme import MONO, SANS, THEMES

LOGIN = sys.argv[1]
ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 460
S = 12
C, HALF = S * math.cos(math.radians(30)), S * 0.5
OX, OY = 500, 404
CYCLE = 14.0
DROP = 0.06  # fraction of the loop one tower takes to land

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { contributionCount date } } } } } }"""


def calendar():
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def point(w, d, z=0.0):
    return OX + (w + d) * C, OY + (d - w) * HALF - z


def poly(points, fill):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}"/>'


def cube(w, d, z, faces):
    # Inset so neighbours keep a hairline gap.
    k = 0.12
    a, b, e, f = w + k, w + 1 - k, d + k, d + 1 - k
    top = [point(a, e, z), point(b, e, z), point(b, f, z), point(a, f, z)]
    left = [point(a, e, z), point(a, f, z), point(a, f), point(a, e)]
    right = [point(a, f, z), point(b, f, z), point(b, f), point(a, f)]
    return poly(left, faces[1]) + poly(right, faces[2]) + poly(top, faces[0])


def drop_start(w, d):
    """Loop fraction when the tower for week w, weekday d starts to fall: a wave sweeping front to back."""
    return 0.02 + w * 0.0085 + d * 0.0012


def counter(weeks, fill, x, y):
    """Stopwatch-style total that tracks the towers: each frame shows the commits that have landed so far.
    ~40ms frames, discrete because SVG can't tween text."""
    per_week = [sum(d["contributionCount"] for d in wk["contributionDays"]) for wk in weeks]
    total, frames, steps = sum(per_week), [], 4
    # A week counts as landed when its last tower settles; frames step evenly between landings.
    landed, times, start = 0, [], drop_start(0, 0)
    for w, n in enumerate(per_week):
        done = drop_start(w, 0) + DROP * 0.5 + 0.0085
        for s in range(steps):
            times.append((start + (done - start) * (s + 1) / steps, landed + n * (s + 1) / steps))
        landed, start = landed + n, done
    times[-1] = (times[-1][0], total)
    # Frame i holds from the previous frame's time until its own, so exactly one number shows at a time.
    prev = 0.0001
    for i, (t, value) in enumerate(times):
        end = t if i + 1 < len(times) else 0.95
        frames.append(
            f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="84" font-weight="800" letter-spacing="-3" fill="{fill}" opacity="0">'
            f'{round(value):,}<animate attributeName="opacity" values="0;1;0" keyTimes="0;{prev:.4f};{end:.4f}" calcMode="discrete" '
            f'dur="{CYCLE}s" repeatCount="indefinite"/></text>'
        )
        prev = t
    return "".join(frames)


def streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


def render(cal, t):
    weeks = cal["weeks"]
    days = [d for wk in weeks for d in wk["contributionDays"]]
    counts = sorted(d["contributionCount"] for d in days if d["contributionCount"])
    cap = counts[int(len(counts) * 0.95)] if counts else 1
    busiest = max(days, key=lambda d: d["contributionCount"])

    floor, towers, marker = [], [], ""
    cells = [(w, d, day) for w, wk in enumerate(weeks) for d, day in enumerate(wk["contributionDays"])]
    floor = [cube(w, d, 1.5, (t["floor"], t["line"], t["line"])) for w, d, _ in sorted(cells, key=lambda c: (c[1] - c[0], c[0]))]
    # Far to near: higher week index is further back, higher weekday is closer.
    for w, d, day in sorted(cells, key=lambda c: (c[1] - c[0], c[0])):
        n = day["contributionCount"]
        if not n:
            continue
        ratio = min(n / cap, 1)
        z = 5 + 62 * ratio ** 0.6
        t0 = drop_start(w, d)
        towers.append(
            f'<g opacity="0">{cube(w, d, z, t["levels"][min(int(ratio * 4), 3)])}'
            f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t0:.4f};{t0 + DROP * 0.5:.4f};0.95;1" dur="{CYCLE}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 -36;0 -36;0 0;0 0;0 0" '
            f'keyTimes="0;{t0:.4f};{t0 + DROP:.4f};0.95;1" dur="{CYCLE}s" repeatCount="indefinite" calcMode="spline" '
            f'keySplines="0 0 1 1;0.16 1 0.3 1;0 0 1 1;0 0 1 1"/></g>'
        )
        if day is busiest:
            x, y = point(w + 0.5, d + 0.5, z)
            lift = min(100, y - 14)
            t1 = t0 + DROP
            # Appears once its tower has landed, and clears with the rest at the end of the loop.
            marker = (
                f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t1:.3f};{t1 + 0.02:.3f};0.95;1" '
                f'dur="{CYCLE}s" repeatCount="indefinite"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="none" stroke="{t["accent"]}" stroke-width="2">'
                f'<animate attributeName="r" values="4;22" dur="1.6s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.9;0" dur="1.6s" repeatCount="indefinite"/></circle>'
                f'<line x1="{x:.1f}" y1="{y - 6:.1f}" x2="{x:.1f}" y2="{y - lift + 24:.1f}" stroke="{t["accent"]}" stroke-dasharray="2 3"/>'
                f'<rect x="{x - 58:.1f}" y="{y - lift:.1f}" width="116" height="24" rx="12" fill="{t["bg"]}" stroke="{t["accent"]}"/>'
                f'<text x="{x:.1f}" y="{y - lift + 17:.1f}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{t["accent"]}">'
                f"{n} IN A DAY</text></g>"
            )

    busy_day = date.fromisoformat(busiest["date"]).strftime("%b %-d")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <radialGradient id="light" cx="0.68" cy="0.1" r="0.7">
      <stop offset="0" stop-color="{t["glow"]}" stop-opacity="0.3"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="num" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t["ink"]}"/><stop offset="0.5" stop-color="{t["accent"]}"/><stop offset="1" stop-color="{t["ink"]}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="5s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{t["bg"]}"/>
    <rect width="{W}" height="{H}" fill="url(#light)"/>
    {"".join(floor)}
    {"".join(towers)}
    {marker}
    <text x="56" y="118" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{t["accent"]}">THE LAST YEAR, IN COMMITS</text>
    {counter(weeks, "url(#num)", 52, 200)}
    <text x="56" y="236" font-family="{SANS}" font-size="20" fill="{t["muted"]}">contributions and counting…</text>
    <g font-family="{MONO}" font-size="14" fill="{t["ink"]}">
      <text x="56" y="300"><tspan fill="{t["accent"]}">▲</tspan>  busiest day · {busy_day} · {busiest["contributionCount"]}</text>
      <text x="56" y="330"><tspan fill="{t["accent"]}">▲</tspan>  longest streak · {streak(days)} days</text>
      <text x="56" y="360"><tspan fill="{t["accent"]}">▲</tspan>  {cal["totalContributions"] / len(days):.0f} a day, on average</text>
    </g>
  </g>
</svg>
"""


cal = calendar()
(ROOT / "dist").mkdir(exist_ok=True)
for name, t in THEMES.items():
    (ROOT / "dist" / f"skyline-{name}.svg").write_text(render(cal, t))
