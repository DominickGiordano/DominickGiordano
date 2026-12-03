"""Writes assets/phases-lumist-{light,dark}.svg: Discover → Empower → Build, each lighting up in turn.

Run: python3 scripts/phases.py. Copy is lumist-website's src/data/home.ts `whatWeDo`, shortened.
"""
import base64
from pathlib import Path

from theme import MONO, SANS, THEMES

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 360
CARD_W, CARD_H, GAP = 330, 236, 60
X0 = (W - 3 * CARD_W - 2 * GAP) / 2
Y0 = 80
CYCLE = 9.0

PHASES = [
    ("01", "Discover", ["Where AI stands vs.", "where you think it does"], "Vector", "vector"),
    ("02", "Empower", ["Strategy, governance,", "change and training"], "LumiLearn", "lumilearn"),
    ("03", "Build", ["Agents and systems in", "production, ROI tracked"], "LumiOS", "lumios"),
]


def icon(slug):
    return "data:image/png;base64," + base64.b64encode((ROOT / "assets" / "apps" / f"{slug}.png").read_bytes()).decode()


def card(i, num, name, lines, product, slug, t):
    x = X0 + i * (CARD_W + GAP)
    # Each phase holds the light for a third of the loop.
    a, b = i / 3, (i + 1) / 3
    keys = sorted({0, a, min(a + 0.04, b), max(b - 0.04, a), b, 1})
    on = lambda k: a + 0.04 <= k <= b - 0.04
    glow = ";".join("1" if on(k) else "0" for k in keys)
    kt = ";".join(f"{k:.3f}" for k in keys)
    body = "".join(f'<tspan x="{x + 28}" dy="{0 if j == 0 else 26}">{line}</tspan>' for j, line in enumerate(lines))
    return f"""<g>
      <rect x="{x - 6}" y="{Y0 - 6}" width="{CARD_W + 12}" height="{CARD_H + 12}" rx="24" fill="{t["glow"]}" opacity="0">
        <animate attributeName="opacity" values="{glow.replace("1", "0.45")}" keyTimes="{kt}" dur="{CYCLE}s" repeatCount="indefinite"/>
      </rect>
      <rect x="{x}" y="{Y0}" width="{CARD_W}" height="{CARD_H}" rx="20" fill="{t["tile"]}" stroke="{t["line"]}"/>
      <rect x="{x}" y="{Y0}" width="{CARD_W}" height="{CARD_H}" rx="20" fill="none" stroke="{t["accent"]}" stroke-width="2" opacity="0">
        <animate attributeName="opacity" values="{glow}" keyTimes="{kt}" dur="{CYCLE}s" repeatCount="indefinite"/>
      </rect>
      <text x="{x + 28}" y="{Y0 + 40}" font-family="{MONO}" font-size="15" letter-spacing="3" fill="{t["accent"]}">PHASE {num}</text>
      <text x="{x + 26}" y="{Y0 + 90}" font-family="{SANS}" font-size="46" font-weight="800" letter-spacing="-1" fill="{t["ink"]}">{name}</text>
      <text y="{Y0 + 126}" font-family="{SANS}" font-size="20" fill="{t["muted"]}">{body}</text>
      <line x1="{x + 28}" y1="{Y0 + 172}" x2="{x + CARD_W - 28}" y2="{Y0 + 172}" stroke="{t["line"]}"/>
      <image href="{icon(slug)}" x="{x + 28}" y="{Y0 + 186}" width="34" height="34" clip-path="inset(0 round 8px)"/>
      <text x="{x + 74}" y="{Y0 + 209}" font-family="{MONO}" font-size="16" letter-spacing="1" fill="{t["ink"]}">{product}</text>
    </g>"""


def link(i, t):
    x1 = X0 + (i + 1) * CARD_W + i * GAP + 8
    x2 = x1 + GAP - 16
    y = Y0 + CARD_H / 2
    # The spark leaves a card as its light hands over to the next one.
    s = (i + 1) / 3 - 0.08
    e = s + 0.1
    return f"""<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="3 5"/>
    <path d="M{x2 - 8} {y - 6} L{x2} {y} L{x2 - 8} {y + 6}" fill="none" stroke="{t["line"]}" stroke-width="2"/>
    <circle r="5" cx="{x1}" cy="{y}" fill="{t["accent"]}" opacity="0">
      <animate attributeName="cx" values="{x1};{x1};{x2};{x2}" keyTimes="0;{s:.3f};{e:.3f};1" dur="{CYCLE}s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{s:.3f};{s + 0.01:.3f};{e - 0.01:.3f};{e:.3f};1" dur="{CYCLE}s" repeatCount="indefinite"/>
    </circle>"""


def render(t):
    cards = "".join(card(i, *p, t) for i, p in enumerate(PHASES))
    links = "".join(link(i, t) for i in range(2))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <radialGradient id="light" cx="0.5" cy="0" r="0.8">
      <stop offset="0" stop-color="{t["glow"]}" stop-opacity="0.3"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{t["bg"]}"/>
    <rect width="{W}" height="{H}" fill="url(#light)"/>
    <text x="{W / 2}" y="46" text-anchor="middle" font-family="{MONO}" font-size="15" letter-spacing="3" fill="{t["accent"]}">HOW LUMIST WORKS</text>
    {links}
    {cards}
  </g>
</svg>
"""


for name, t in THEMES.items():
    (ROOT / "assets" / f"phases-lumist-{name}-v2.svg").write_text(render(t))
