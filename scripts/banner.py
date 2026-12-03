"""Writes assets/banner-light.svg and assets/banner-dark.svg. Run: python3 scripts/banner.py"""
from pathlib import Path
import random

THEMES = {
    "light": dict(bg="#f3efe6", ink="#111418", muted="#616463", label="#5943c0", star="#5943c0",
                  edge="#6957d8", node="#2866f6", glow="#afa3ff", beam="#ffffff", prompt="#5943c0"),
    "dark": dict(bg="#0f1217", ink="#f3efe6", muted="#a7a9a8", label="#afa3ff", star="#afa3ff",
                 edge="#6957d8", node="#6ebcf0", glow="#5943c0", beam="#afa3ff", prompt="#afa3ff"),
}

HUB = (920, 140)
APPS = [
    ("LumiOS", 790, 52),
    ("BD Pulse", 1060, 48),
    ("Vector", 1130, 148),
    ("LumiLearn", 1050, 238),
    ("Beacon", 800, 236),
    ("Command Center", 700, 140),
]
PEERS = [(5, 0), (0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]
TAGLINES = [
    "building platforms at lumistlabs.ai",
    "cloud infra · data pipelines · AI services",
    "agents with Claude + MCP",
]

MARK = """
  <rect x="8" y="8" width="496" height="496" rx="104" fill="#5943C0"/>
  <g transform="translate(84 35) scale(1.72)">
    <path d="M45 10 L14 46 C10 51 8 57 8 64 L8 224 C8 234 14 242 24 242 L175 242 L147 222 C136 214 124 210 112 210 C80 210 50 215 14 227 C32 208 45 184 45 158 Z" fill="#FFFFFF"/>
    {rays}
  </g>"""
RAYS = [
    ("M14 227 Q77 142 145 83 Q106 162 14 227 Z", "#FFFFFF"),
    ("M14 227 Q97 173 166 133 Q110 188 14 227 Z", "#D8D0FF"),
    ("M14 227 Q96 190 178 168 Q106 208 14 227 Z", "#AFA3FF"),
]


def rays():
    # Rays fan out one after another from the mark's corner, hold, then reset: light leaving the mark.
    out = []
    for i, (d, fill) in enumerate(RAYS):
        a, b = 0.08 + i * 0.08, 0.16 + i * 0.08
        out.append(
            f'<path d="{d}" fill="{fill}" transform-origin="14 227">'
            f'<animateTransform attributeName="transform" type="scale" values="0;0;1;1;0" '
            f'keyTimes="0;{a:.2f};{b:.2f};0.9;1" dur="6s" repeatCount="indefinite"/></path>'
        )
    return "\n    ".join(out)


def stars(c):
    rng = random.Random(7)
    out = []
    for _ in range(46):
        x, y = rng.uniform(560, 1190), rng.uniform(10, 270)
        r = rng.choice([0.8, 1, 1.2, 1.6])
        dur, begin = rng.uniform(2.5, 6), rng.uniform(0, 5)
        out.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{c["star"]}" opacity="0.15">'
            f'<animate attributeName="opacity" values="0.1;0.6;0.1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
        )
    return "\n    ".join(out)


def constellation(c):
    hx, hy = HUB
    edges, pulses, nodes = [], [], []
    for a, b in PEERS:
        (_, x1, y1), (_, x2, y2) = APPS[a], APPS[b]
        edges.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["edge"]}" stroke-width="1" stroke-dasharray="2 5" opacity="0.35"/>')
    for i, (name, x, y) in enumerate(APPS):
        edges.append(f'<line x1="{hx}" y1="{hy}" x2="{x}" y2="{y}" stroke="{c["edge"]}" stroke-width="1.2" opacity="0.45"/>')
        # Alternate direction so signals both leave the hub and come back to it.
        path = f"M{hx} {hy} L{x} {y}" if i % 2 == 0 else f"M{x} {y} L{hx} {hy}"
        pulses.append(
            f'<circle r="3" fill="{c["node"]}" opacity="0"><animateMotion path="{path}" dur="2.4s" begin="{i * 0.7:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.8;1" dur="2.4s" begin="{i * 0.7:.1f}s" repeatCount="indefinite"/></circle>'
        )
        label_y = y - 16 if y < hy - 20 else y + 24
        nodes.append(
            f'<circle cx="{x}" cy="{y}" r="11" fill="{c["glow"]}" opacity="0.35">'
            f'<animate attributeName="r" values="8;14;8" dur="3s" begin="{i * 0.5:.1f}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{x}" cy="{y}" r="4.5" fill="{c["node"]}"/>'
            f'<text x="{x}" y="{label_y}" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="12" letter-spacing="1.5" fill="{c["label"]}">{name.upper()}</text>'
        )
    return "\n    ".join(edges + pulses + nodes)


def taglines(c):
    n, out = len(TAGLINES), []
    for i, text in enumerate(TAGLINES):
        start, end = i / n, (i + 1) / n
        on, off = start + 0.03, end - 0.03
        keys = sorted({0, start, on, off, end, 1})
        vals = ["1" if on <= k <= off else "0" for k in keys]
        out.append(
            f'<text x="64" y="196" opacity="0"><tspan fill="{c["prompt"]}">$</tspan> {text}'
            f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(f"{k:.3f}" for k in keys)}" '
            f'dur="12s" repeatCount="indefinite"/></text>'
        )
    return "\n      ".join(out)


def banner(c):
    hx, hy = HUB
    size = 76
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="280" viewBox="0 0 1200 280">
  <defs>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#2866f6"/>
      <stop offset="0.5" stop-color="#6957d8"/>
      <stop offset="1" stop-color="#6ebcf0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-0.5 0;0.5 0;-0.5 0" dur="10s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{c["beam"]}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{c["beam"]}" stop-opacity="0.35"/>
      <stop offset="1" stop-color="{c["beam"]}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="halo">
      <stop offset="0" stop-color="{c["glow"]}" stop-opacity="0.7"/>
      <stop offset="1" stop-color="{c["glow"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="card"><rect width="1200" height="280" rx="20"/></clipPath>
  </defs>

  <g clip-path="url(#card)">
    <rect width="1200" height="280" fill="{c["bg"]}"/>
    {stars(c)}

    <rect x="-300" y="-100" width="220" height="480" fill="url(#beam)" transform="rotate(18)">
      <animate attributeName="x" values="-400;1500" dur="7s" repeatCount="indefinite"/>
    </rect>

    {constellation(c)}

    <circle cx="{hx}" cy="{hy}" r="70" fill="url(#halo)">
      <animate attributeName="r" values="58;78;58" dur="6s" repeatCount="indefinite"/>
    </circle>
    <g transform="translate({hx - size / 2} {hy - size / 2}) scale({size / 512})">{MARK.format(rays=rays())}
    </g>

    <text x="64" y="122" font-family="Archivo, 'Helvetica Neue', Arial, sans-serif" font-size="64" font-weight="800" fill="{c["ink"]}" letter-spacing="-1.5">Dom Giordano</text>
    <rect x="66" y="144" width="360" height="5" rx="2.5" fill="url(#sweep)"/>
    <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="22" fill="{c["muted"]}">
      {taglines(c)}
    </g>
    <text x="64" y="244" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13" letter-spacing="3" fill="{c["label"]}">SENIOR SOFTWARE ENGINEER · LUMIST LABS</text>
  </g>
</svg>
"""


root = Path(__file__).resolve().parent.parent
for name, colors in THEMES.items():
    (root / "assets" / f"banner-{name}.svg").write_text(banner(colors))
