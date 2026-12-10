"""Mock-up 26: the leg in 3D. Each joint sits some distance out from the body; bars are straight lines
between joints, so from above they run diagonally. Side view, view from above, and a corner view."""
import math, sys
# simulator defaults, bends 0
P = dict(E=6.5, p2x=0, p2z=25, B26=19.09, B68=14.0, D=30.86, F47=8.2, F79=14.87, G=38.64, Gfoot=36.86)
def pose(th, b, f):
    j = {1: (0, 0), 2: (P["p2x"], P["p2z"]), 4: (P["E"] * math.cos(th), P["E"] * math.sin(th))}
    j[6] = (j[2][0] + P["B26"] * math.cos(b), j[2][1] + P["B26"] * math.sin(b))
    j[8] = (j[6][0] + P["B68"] * math.cos(b), j[6][1] + P["B68"] * math.sin(b))
    j[7] = (j[4][0] + P["F47"] * math.cos(f), j[4][1] + P["F47"] * math.sin(f))
    j[9] = (j[7][0] + P["F79"] * math.cos(f), j[7][1] + P["F79"] * math.sin(f))
    g = math.atan2(j[9][1] - j[8][1], j[9][0] - j[8][0])
    j["foot"] = (j[9][0] + P["Gfoot"] * math.cos(g), j[9][1] + P["Gfoot"] * math.sin(g))
    return j
def res(th, b, f):
    j = pose(th, b, f); return (math.dist(j[6], j[7]) - P["D"], math.dist(j[8], j[9]) - P["G"])
def solve(th):
    best = None
    for bi in range(24):
        for fi in range(24):
            b, f = 2 * math.pi * bi / 24, 2 * math.pi * fi / 24
            for _ in range(60):
                r = res(th, b, f); h = 1e-7
                rb, rf = res(th, b + h, f), res(th, b, f + h)
                a, c, d_, e = (rb[0] - r[0]) / h, (rf[0] - r[0]) / h, (rb[1] - r[1]) / h, (rf[1] - r[1]) / h
                det = a * e - c * d_
                if abs(det) < 1e-12: break
                db, df = (e * r[0] - c * r[1]) / det, (-d_ * r[0] + a * r[1]) / det
                b -= max(-.3, min(.3, db)); f -= max(-.3, min(.3, df))
            if max(map(abs, res(th, b, f))) < 1e-6:
                j = pose(th, b, f)
                if j[9][0] > j[7][0] and j[6][0] > j[7][0] and j[6][1] > j[7][1] and (best is None or j["foot"][1] < best["foot"][1]): best = j
    return best
J = solve(math.radians(20))
# how far out from the body each joint sits (mm), example values: B and F step out at joints 6 and 7
Y = {1: 2, 2: 2, 4: 6, 6: 52, 7: 56, 8: 52, 9: 56, "foot": 60}
BARS = [("E", 1, 4, "#d0141e"), ("B", 2, 6, "#1e8449"), ("B", 6, 8, "#1e8449"), ("D", 6, 7, "#2471a3"),
        ("F", 4, 7, "#8e44ad"), ("F", 7, 9, "#8e44ad"), ("G", 8, 9, "#e67e22"), ("G", 9, "foot", "#e67e22")]
W, H = 1600, 900
o = []
def T(x, y, s, sz=18, col="#222", w="normal", a="start"):
    o.append(f'<text x="{x:.0f}" y="{y:.0f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
def L(a, b, col, w, dash="", op=1):
    o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"' + (f' stroke-dasharray="{dash}"' for _ in [0]).__next__() + "/>")
def dot(p, r=6, fill="white", st="#222"):
    o.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{fill}" stroke="{st}" stroke-width="2.5"/>')
def num(p, k, dx, dy):
    o.append(f'<rect x="{p[0]+dx-11:.0f}" y="{p[1]+dy-13:.0f}" width="22" height="19" rx="3" fill="#222"/>'); T(p[0] + dx, p[1] + dy + 2, str(k), 14, "white", "bold", "middle")
def panel(x, y, w, h, title):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fafaf8" stroke="#ddd"/>'); T(x + 16, y + 28, title, 19, "#222", "bold")
xs = [p[0] for p in J.values()] + [-9, 52.5]; zs = [p[1] for p in J.values()] + [24.5]
S = min(700 / (max(xs) - min(xs)), 330 / (max(zs) - min(zs))); x0 = (min(xs) + max(xs)) / 2
# ---- side view (top left)
panel(20, 100, 760, 420, "1. Side view (as now) — front to the right")
SX, SY = 400 - x0 * S, 150 + max(zs) * S
sv = lambda k: (SX + J[k][0] * S, SY - J[k][1] * S)
o.append(f'<rect x="{SX-9*S:.0f}" y="{SY-24.5*S:.0f}" width="{61.5*S:.0f}" height="{38*S:.0f}" fill="#888" opacity="0.08"/>')
for n, a, b, c in BARS: L(sv(a), sv(b), c, 9)
for k in J: dot(sv(k), 7 if k != "foot" else 8, "white" if k != "foot" else "#e67e22")
for k, (dx, dy) in {1: (-20, 12), 2: (-20, -6), 4: (20, 14), 6: (0, -18), 7: (-22, 8), 8: (20, -10), 9: (22, 12)}.items(): num(sv(k), k, dx, dy)
T(SX + J["foot"][0] * S + 14, SY - J["foot"][1] * S + 6, "foot", 15, "#c0650f", "bold")
T(40, 505, "Lengths you set here are the lengths you see from the side. Motion is decided here, unchanged.", 14, "#555")
# ---- top view (bottom left), same x as the side view
panel(20, 535, 760, 345, "2. View from above — same left-right as above; outward is DOWN")
TY = 610; S2 = 3.6
tv = lambda k: (SX + J[k][0] * S, TY + Y[k] * S2)
o.append(f'<rect x="{SX-9*S:.0f}" y="{TY-40:.0f}" width="{61.5*S:.0f}" height="{40+2*S2:.0f}" fill="#888" opacity="0.10"/>')
L((SX - 9 * S, TY), (SX + 52.5 * S, TY), "#999", 2)
T(SX - 9 * S + 8, TY - 10, "body side", 13, "#666")
for n, a, b, c in BARS: L(tv(a), tv(b), c, 9, op=0.9)
for k in J: dot(tv(k), 7 if k != "foot" else 8, "white" if k != "foot" else "#e67e22")
for k, (dx, dy) in {1: (-22, -2), 2: (-22, 18), 4: (20, -8), 6: (-20, 18), 7: (0, 22), 8: (22, -6), 9: (22, 16)}.items(): num(tv(k), k, dx, dy)
# depth marks
for d in (0, 20, 40, 60):
    yy = TY + d * S2; L((SX + 52.5 * S, yy), (SX + 54.5 * S, yy), "#999", 1.5); T(SX + 55.5 * S, yy + 5, f"{d} mm out", 12, "#888")
T(40, 868, "Every bar is a straight line from one joint to the next, so from above most of them run diagonally.", 14, "#555")
# ---- corner (isometric) view, right
panel(800, 100, 780, 560, "3. Corner view — how it sits in 3D")
c30, s30, S3 = math.cos(math.radians(30)), math.sin(math.radians(30)), 5.0
raw = lambda x, y, z: ((x - y) * c30, (x + y) * s30 - z)
pts3 = [raw(J[k][0], Y[k], J[k][1]) for k in J] + [raw(-9, 0, -13.5), raw(52.5, 0, 24.5), raw(52.5, 0, -13.5), raw(-9, 0, 24.5)]
bx0, bx1 = min(p[0] for p in pts3), max(p[0] for p in pts3); by0, by1 = min(p[1] for p in pts3), max(p[1] for p in pts3)
S3 = min(700 / (bx1 - bx0), 440 / (by1 - by0))
IX, IY = 1190 - (bx0 + bx1) / 2 * S3, 390 - (by0 + by1) / 2 * S3
iso = lambda x, y, z: (IX + (x - y) * c30 * S3, IY + ((x + y) * s30 - z) * S3)
iv = lambda k: iso(J[k][0], Y[k], J[k][1])
# body side as a flat plate at y = 0
bp = [iso(-9, 0, -13.5), iso(52.5, 0, -13.5), iso(52.5, 0, 24.5), iso(-9, 0, 24.5)]
o.append('<polygon points="' + " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in bp) + '" fill="#888" fill-opacity="0.12" stroke="#aaa"/>')
T((bp[2][0] + bp[3][0]) / 2, (bp[2][1] + bp[3][1]) / 2 + 40, "body side", 14, "#666", "normal", "middle")
# pins: short rods along the outward direction, through each joint
for k in [1, 2, 4, 6, 7, 8, 9]:
    L(iso(J[k][0], Y[k] - 4, J[k][1]), iso(J[k][0], Y[k] + 7, J[k][1]), "#333", 4)
# ground shadow of the foot path direction and drop lines to show depth
for k in [6, 7, 9, "foot"]:
    L(iv(k), iso(J[k][0], 0, J[k][1]), "#bbb", 1.5, "4 5")
for n, a, b, c in sorted(BARS, key=lambda t: -(Y[t[1]] + Y[t[2]])): L(iv(a), iv(b), c, 9)
for k in J: dot(iv(k), 6 if k != "foot" else 8, "white" if k != "foot" else "#e67e22")
for k, (dx, dy) in {1: (-22, 6), 2: (-22, -4), 4: (22, 10), 6: (-4, -20), 7: (24, 4), 8: (22, -12), 9: (24, 12)}.items(): num(iv(k), k, dx, dy)
ax = (1480, 600); L(ax, (ax[0] + 40 * c30, ax[1] + 40 * s30), "#222", 3); T(ax[0] + 40 * c30 + 4, ax[1] + 40 * s30 + 5, "front", 14, "#222", "bold")
L(ax, (ax[0] - 40 * c30, ax[1] + 40 * s30), "#222", 3); T(ax[0] - 40 * c30 - 4, ax[1] + 40 * s30 + 5, "out", 14, "#222", "bold", "end")
T(816, 640, "Grey dashes: how far each joint is from the body side. Black rods: the pins, all parallel.", 14, "#555")
# ---- the proposal
panel(800, 675, 780, 205, "How you would set it in the simulator")
lines = ["• One number per JOINT, not per bar: how far out from the body that joint sits.",
         "• Drag a joint up or down in the view from above to set it; it shows its number while you drag.",
         "• Joints 1 and 2 sit at the body. Each bar's true length is a little longer than from the side.",
         f"• Example here: 1 and 2 at 2 mm, 4 at 6, 6 and 8 at 52, 7 and 9 at 56, foot at 60.",
         "• A table lists each bar's true 3D length and each pin's length."]
for i, s in enumerate(lines): T(816, 735 + i * 27, s, 16, "#333")
T(30, 46, "MOCK-UP 26 — the leg in 3D: joints step out from the body, bars run diagonally between them", 25, "#222", "bold")
T(30, 78, "Simulator's default leg at horn 20°. Is this what you mean? Should each joint get its own distance out, set by dragging in the view from above?", 16, "#b3261e", "bold")
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="white"/>' + "\n".join(o) + "</svg>")
