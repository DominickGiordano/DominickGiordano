"""Writes assets/stack-lumist-{light,dark}.svg: two belts of stack tiles sliding past each other.

Run: python3 scripts/stack.py. Glyphs are Simple Icons (CC0) in assets/stack/. Azure and MCP have no
Simple Icons glyph, so they get lettered tiles.
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

from theme import MONO, SANS, THEMES

ROOT = Path(__file__).resolve().parent.parent
W, H = 1040, 276
SIZE, PITCH = 92, 128
INK = None  # brand colour is black: draw it in the theme's ink so it shows on dark

ROWS = [
    [("TypeScript", "typescript", "#3178C6"), ("Python", "python", "#3776AB"), ("Elixir", "elixir", "#6E4A7E"),
     ("Go", "go", "#00ADD8"), ("Java", "openjdk", "#ED8B00"), ("SQL", "postgresql", "#4169E1"),
     ("Phoenix", "phoenixframework", "#FD4F00"), ("FastAPI", "fastapi", "#009688"), ("Next.js", "nextdotjs", INK)],
    [("React", "react", "#61DAFB"), ("Claude", "claude", "#D97757"), ("MCP", "MCP", INK),
     ("AWS", "amazonwebservices", "#FF9900"), ("Azure", "Az", "#0078D4"), ("Google Cloud", "googlecloud", "#4285F4"),
     ("Cloudflare", "cloudflare", "#F38020"), ("Terraform", "terraform", "#844FBA"), ("Docker", "docker", "#2496ED")],
]


def glyph(slug, colour):
    path = ROOT / "assets" / "stack" / f"{slug}.svg"
    if not path.exists():
        return (f'<text x="{SIZE / 2}" y="{SIZE / 2 + 4}" text-anchor="middle" font-family="{SANS}" font-size="24" '
                f'font-weight="800" fill="{colour}">{slug}</text>')
    d = re.search(r'<path d="([^"]+)"', path.read_text()).group(1)
    return f'<g transform="translate({SIZE / 2 - 20} {SIZE / 2 - 29}) scale({40 / 24})" fill="{colour}"><path d="{d}"/></g>'


def tile(i, name, slug, colour, t):
    colour = colour or t["ink"]
    return (
        f'<g transform="translate({i * PITCH} 0)">'
        f'<rect width="{SIZE}" height="{SIZE}" rx="16" fill="{t["tile"]}" stroke="{t["line"]}"/>'
        f'<rect width="{SIZE}" height="3" y="{SIZE - 3}" rx="1.5" fill="{colour}" opacity="0.8"/>'
        f"{glyph(slug, colour)}"
        f'<text x="{SIZE / 2}" y="{SIZE - 12}" text-anchor="middle" font-family="{MONO}" font-size="12.5" letter-spacing="0.3" fill="{t["muted"]}">{escape(name)}</text>'
        f"</g>"
    )


def row(items, y, reverse, t):
    span = len(items) * PITCH
    # Two copies back to back; sliding exactly one span makes the loop seamless.
    tiles = "".join(tile(i, *it, t) for i, it in enumerate(items + items))
    values = f"{-span} 0;0 0" if reverse else f"0 0;{-span} 0"
    return (
        f'<g transform="translate(0 {y})"><g>{tiles}'
        f'<animateTransform attributeName="transform" type="translate" values="{values}" dur="{len(items) * 2.6:.1f}s" repeatCount="indefinite"/>'
        f"</g></g>"
    )


def render(t):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <linearGradient id="edges" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.12" stop-color="#fff"/>
      <stop offset="0.88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="fade"><rect width="{W}" height="{H}" fill="url(#edges)"/></mask>
    <radialGradient id="light" cx="0.5" cy="0" r="0.8">
      <stop offset="0" stop-color="{t["glow"]}" stop-opacity="0.3"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{t["bg"]}"/>
    <rect width="{W}" height="{H}" fill="url(#light)"/>
    <text x="{W / 2}" y="32" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="3" fill="{t["accent"]}">BUILDING WITH</text>
    <g mask="url(#fade)">
      {row(ROWS[0], 52, False, t)}
      {row(ROWS[1], 162, True, t)}
    </g>
  </g>
</svg>
"""


for name, t in THEMES.items():
    (ROOT / "assets" / f"stack-lumist-{name}-v2.svg").write_text(render(t))
