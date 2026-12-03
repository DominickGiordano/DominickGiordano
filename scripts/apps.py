"""Writes assets/tiles/<slug>-{light,dark}.svg: one animated card per Lumist app. Run: python3 scripts/apps.py

One image per app so each stays its own link in the README.
"""
import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
W, H = 400, 124
from theme import MONO, SANS, THEMES

APPS = [
    ("lumios", "LumiOS", "#6957d8", "AGENT PLATFORM", ["Multi-tenant AI agents and", "workflows, built to last."]),
    ("bd-pulse", "BD Pulse", "#2866f6", "AI CRM", ["Forward an email. That's", "the whole workflow."]),
    ("vector", "Vector", "#7c5cff", "READINESS DIAGNOSTIC", ["Where AI creates value and", "what it takes to get there."]),
    ("lumilearn", "LumiLearn", "#1b8fd0", "AI ENABLEMENT", ["The skills and habits that", "make AI capability stick."]),
    ("beacon", "Beacon", "#e0a526", "ISSUE HUB", ["Every app's bugs and asks,", "auto-triaged by Claude."]),
    ("command", "Command Center", "#4fa8e0", "DEV PORTAL", ["Fleet health and deploys", "across every app."]),
]


def tile(i, slug, name, colour, tag, lines, t):
    icon = "data:image/png;base64," + base64.b64encode((ROOT / "assets" / "apps" / f"{slug}.png").read_bytes()).decode()
    # Stagger every loop by the tile's index so a grid of them never pulses in unison.
    off = f"{-(i * 0.7) % 6:.1f}s"
    body = "".join(f'<tspan x="112" dy="{0 if j == 0 else 18}">{escape(line)}</tspan>' for j, line in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>
    <clipPath id="icon"><rect x="24" y="28" width="68" height="68" rx="16"/></clipPath>
    <radialGradient id="glow" cx="0.15" cy="0.5" r="0.6">
      <stop offset="0" stop-color="{colour}" stop-opacity="0.32"/><stop offset="1" stop-color="{colour}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.12"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{t["tile"]}"/>
    <rect width="{W}" height="{H}" fill="url(#glow)">
      <animate attributeName="opacity" values="0.55;1;0.55" dur="6s" begin="{off}" repeatCount="indefinite"/>
    </rect>
    <rect x="-120" y="0" width="90" height="{H}" fill="url(#sheen)" transform="skewX(-18)">
      <animate attributeName="x" values="-120;-120;{W + 80}" keyTimes="0;0.75;1" dur="8s" begin="{off}" repeatCount="indefinite"/>
    </rect>
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 2;0 -3;0 2" dur="4s" begin="{off}" repeatCount="indefinite"
        calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
      <rect x="22" y="26" width="72" height="72" rx="18" fill="{colour}" opacity="0.25"/>
      <image href="{icon}" x="24" y="28" width="68" height="68" clip-path="url(#icon)" preserveAspectRatio="xMidYMid slice"/>
    </g>
    <text x="112" y="44" font-family="{SANS}" font-size="20" font-weight="800" letter-spacing="-0.3" fill="{t["ink"]}">{escape(name)}</text>
    <text y="68" font-family="{SANS}" font-size="14" fill="{t["muted"]}">{body}</text>
    <text x="112" y="{H - 14}" font-family="{MONO}" font-size="10.5" letter-spacing="1.6" fill="{colour}">{escape(tag)}</text>
    <rect x="0" y="{H - 3}" width="{W}" height="3" fill="{colour}" opacity="0.7"/>
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{t["line"]}"/>
</svg>
"""


out = ROOT / "assets" / "tiles"
out.mkdir(exist_ok=True)
for i, app in enumerate(APPS):
    for name, t in THEMES.items():
        (out / f"{app[0]}-{name}.svg").write_text(tile(i, *app, t))
