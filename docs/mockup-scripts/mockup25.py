"""Mock-up 25: the target foot path, a 'smirk' banana with the high end at the front."""
import math, sys
W, H, S, OX, OY = 1600, 900, 22, 800, 640
m = lambda x, z: (OX + x * S, OY - z * S)
o = []
def T(x, y, s, sz=20, col="#222", w="normal", a="start"):
    o.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
low = lambda x: 0.012 * (x + 8) ** 2           # bottom edge: lowest a little behind the middle, rising most at the front
xs = [-22 + 44 * i / 200 for i in range(201)]
bottom = [(x, low(x)) for x in xs]
top = [(x, low(x) + 15 * math.sin(math.pi * (x + 22) / 44) ** 0.8) for x in xs]
path = bottom + top[::-1]
d = "M" + " L".join(f"{m(*p)[0]:.1f},{m(*p)[1]:.1f}" for p in path) + " Z"
# ground band
g0, g1 = m(0, 0)[1], m(0, 5)[1]
o.append(f'<rect x="0" y="{g1}" width="{W}" height="{g0 - g1}" fill="#1d7a45" opacity="0.08"/>')
o.append(f'<line x1="0" y1="{g0}" x2="{W}" y2="{g0}" stroke="#999" stroke-dasharray="4 6"/>')
T(W - 30, g1 + 26, "ground band: within 5 mm of the lowest point", 16, "#1d7a45", "normal", "end"); T(W - 30, g1 + 48, "(the spring 7-9 takes it up)", 16, "#1d7a45", "normal", "end")
o.append(f'<path d="{d}" fill="#f0913a" fill-opacity="0.12" stroke="#e67e22" stroke-width="5" stroke-linejoin="round"/>')
st = [p for p in bottom if p[1] < 5]
o.append('<polyline points="' + " ".join(f"{m(*p)[0]:.1f},{m(*p)[1]:.1f}" for p in st) + '" fill="none" stroke="#1d7a45" stroke-width="9" stroke-linecap="round"/>')
# arrows: stance moves backward along the bottom, swing returns over the top
def arrow(p, q, col):
    (x1, y1), (x2, y2) = m(*p), m(*q); a = math.atan2(y2 - y1, x2 - x1)
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="4"/>')
    for s_ in (2.6, -2.6):
        o.append(f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{x2 - 18 * math.cos(a + s_ / 6):.1f}" y2="{y2 - 18 * math.sin(a + s_ / 6):.1f}" stroke="{col}" stroke-width="4"/>')
arrow((6, low(6) - 2.2), (-6, low(-6) - 2.2), "#1d7a45")
arrow((-6, low(-6) + 17), (6, low(6) + 17.5), "#e67e22")
T(*m(-4, -3.2), "stance: foot on the ground, pushing back — about 1/3 of the turn", 18, "#1d7a45", "bold", "middle")
T(*m(0, 20.5), "swing: lifted, carried forward — about 2/3", 18, "#c0650f", "bold", "middle")
fx, fz = m(22, low(22)); T(fx + 16, fz + 6, "front tip: the HIGH end", 18, "#222", "bold")
bx, bz = m(-22, low(-22)); T(bx - 16, bz + 6, "back tip: low", 18, "#222", "bold", "end")
T(W - 40, 60, "FRONT →", 22, "#222", "bold", "end")
T(30, 46, "MOCK-UP 25 — target foot path: a smirk-shaped banana, high end at the front", 26, "#222", "bold")
T(30, 78, "Seen from the side, front to the right. Rough size: 44 mm long, about 17 mm tall. Bottom edge curves up like a smile, more at the front.", 17, "#444")
T(30, H - 60, "Tell me: is this the shape? Should the front tip rise more or less, and should the lowest point sit nearer the back (as here) or the middle?", 18, "#b3261e", "bold")
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="white"/>' + "\n".join(o) + "</svg>")
