import re, sys
from pathlib import Path

MARK = (
    '<g class="s s0"><g transform="scale(0.03125)">'
    '<rect x="8" y="8" width="496" height="496" rx="104" fill="#5943C0"/>'
    '<g transform="translate(84 35) scale(1.72)">'
    '<path d="M45 10 L14 46 C10 51 8 57 8 64 L8 224 C8 234 14 242 24 242 L175 242 L147 222 C136 214 124 210 112 210 C80 210 50 215 14 227 C32 208 45 184 45 158 Z" fill="#FFFFFF"/>'
    '<path d="M14 227 Q77 142 145 83 Q106 162 14 227 Z" fill="#FFFFFF"/>'
    '<path d="M14 227 Q97 173 166 133 Q110 188 14 227 Z" fill="#D8D0FF"/>'
    '<path d="M14 227 Q96 190 178 168 Q106 208 14 227 Z" fill="#AFA3FF"/>'
    '</g></g></g>'
)

for path in map(Path, sys.argv[1:]):
    svg, n = re.subn(r'<rect class="s s0"[^>]*/>', MARK, path.read_text())
    if n != 1:
        sys.exit(f"{path}: expected one snake head, found {n}")
    path.write_text(svg)
