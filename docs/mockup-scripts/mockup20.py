"""Mock-up 20: tarantula-style cephalothorax over the servo block, brain in the hat, big abdomen.

Body print coordinates, mm: X forward, Y across (centre 22.75), Z up. Servo block X 0-61.5, Y 0-45.5, Z 0-43.
"""
import math, sys
sys.path.insert(0, "/tmp/spoide-mockup")
import renderlib as R
from renderlib import ellipsoid, tube, View, render, text, line, panel, clipped, out, DEFS, TITLES, ortho

YC = 22.75
def se(c, n):  # signed superellipse power
    return math.copysign(abs(c) ** (2 / n), c)

# ---------------------------------------------------------------- carapace: a low oval cap
CXc, CA, CB, CN = 31.0, 37.5, 32.5, 2.6       # plan: centre X, semi-axes, squareness
Z_RIM, H_CAP = 38.5, 8.5
def cap_z(r, th):
    z = Z_RIM + H_CAP * max(0.0, 1 - r ** 3) ** 0.55
    # fovea: a small dent just behind the middle
    x = CXc + CA * r * se(math.cos(th), CN); y = YC + CB * r * se(math.sin(th), CN)
    z -= 1.6 * math.exp(-(((x - 26) / 4) ** 2 + ((y - YC) / 2.5) ** 2))
    return z
def cap_xy(r, th):
    return CXc + CA * r * se(math.cos(th), CN), YC + CB * r * se(math.sin(th), CN)

def carapace():
    q = []
    NT, NR = 72, 14
    for i in range(NT):
        t0, t1 = 2 * math.pi * i / NT, 2 * math.pi * (i + 1) / NT
        for j in range(NR):
            r0, r1 = j / NR, (j + 1) / NR
            P = lambda r, t: (*cap_xy(r, t), cap_z(r, t))
            # faint radial grooves, like a tarantula's carapace
            groove = (i % 9 == 0) and 0.25 < r0 < 0.85
            q.append(([P(r0, t0), P(r1, t0), P(r1, t1), P(r0, t1)], "#2e2420" if groove else "#3d302a"))
        # rim: 3 mm thick edge band and a short underside
        a, b = (*cap_xy(1, t0), Z_RIM), (*cap_xy(1, t1), Z_RIM)
        q.append(([a, b, (b[0], b[1], Z_RIM - 3), (a[0], a[1], Z_RIM - 3)], "#33282a"))
        ia, ib = (*cap_xy(0.86, t0), Z_RIM - 3), (*cap_xy(0.86, t1), Z_RIM - 3)
        q.append(([(a[0], a[1], Z_RIM - 3), (b[0], b[1], Z_RIM - 3), ib, ia], "#1c1614"))
    return q

def box(a, b, col):
    (x0, y0, z0), (x1, y1, z1) = a, b
    f = [((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)),
         ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
         ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))]
    return [(list(f_), col) for f_ in f]

def block():
    """The servo block, shadowed under the cap: it should read as the underside, not the body."""
    return box((0.5, 0.5, 0), (61, 45, 36), "#241c18")

def disc(c, r, col, axis, n=30, rot=None):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        u, v = r * math.cos(a), r * math.sin(a)
        pts.append((c[0], c[1] + u, c[2] + v) if axis == "x" else (c[0] + u, c[1], c[2] + v))
    return [(pts, col)]

def cyl_y(c, r, y0, y1, col, n=20):
    q = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p = lambda a, y: (c[0] + r * math.cos(a), y, c[2] + r * math.sin(a))
        q.append(([p(a0, y0), p(a1, y0), p(a1, y1), p(a0, y1)], col))
    return q + disc((c[0], y0, c[2]), r, col, "y") + disc((c[0], y1, c[2]), r, col, "y")

SERVO_X = [2.5, 17.25, 32.0, 46.75]
SHAFT_Z = 13.5
def servos():
    q = []
    for x0 in SERVO_X:
        xc = x0 + 6.125
        for s in (-1, 1):
            wall = 0 if s < 0 else 45.5
            q += box((x0, min(wall, wall + s * 4.5), 7.5), (x0 + 12.25, max(wall, wall + s * 4.5), 30.5), "#2f5fa0")
            q += cyl_y((xc, 0, SHAFT_Z), 6, wall + s * 4.5, wall + s * 9, "#2f5fa0")
            q += cyl_y((xc, 0, SHAFT_Z), 3.6, wall + s * 9, wall + s * 11, "#f2f2f2")
    return q

def legs():
    """Placeholders in a tarantula pose: out from the horn, knee high, foot well out. Real legs = linkages."""
    q = []
    for k, x0 in enumerate(SERVO_X):
        xc = x0 + 6.125
        fan = [-38, -14, 12, 40][k]          # rear legs sweep back, front legs forward
        for s in (-1, 1):
            wall = 0 if s < 0 else 45.5
            y0 = wall + s * 12
            pts = [(xc, y0, SHAFT_Z), (xc + fan * 0.25, wall + s * 28, SHAFT_Z + 26),
                   (xc + fan * 0.75, wall + s * 52, SHAFT_Z + 30), (xc + fan * 1.15, wall + s * 72, -13.5)]
            q += tube(pts, [3.6, 3.4, 3.0, 2.0], "#3a3f52", nu=10)
    return q

def front():
    """Big tarantula fangs bulging forward under the cap's front edge, palps beside them, two LED eyes."""
    q = []
    for s in (-1, 1):
        q += ellipsoid((66.5, YC + s * 7.2, 22), (9.5, 7.6, 12.5), "#3a2d25", 18, 12)
        q += tube([(73, YC + s * 7.5, 12), (75.5, YC + s * 6, 7.5), (73.5, YC + s * 4, 4.5)], [1.6, 1.2, 0.5], "#141010", nu=8)
        y0 = YC + s * 17.5
        pts = [(62, y0, 24), (76, y0 + s * 3, 31), (86, y0 + s * 4, 14), (84, y0 + s * 3, -2)]
        q += tube(pts, [3.0, 2.8, 2.6, 2.4], "#3a3f52", nu=10)
        q += disc((68.6, YC + s * 5.5, 42.4), 4.2, "#0d0d0d", "x")
        q += disc((69.2, YC + s * 5.5, 42.4), 2.5, "#d0141e", "x")
        q += disc((69.4, YC + s * 5.5 - 0.8, 43.2), 0.8, "#ff9a9a", "x")
    # a small brow under the hat that carries the eyes
    q += ellipsoid((63.5, YC, 42.5), (5.5, 13, 4.6), "#3d302a", 16, 8)
    return q

ABD_C, ABD_R = (-50, YC, 29), (44, 37, 29)
def abdomen():
    q = []
    q += ellipsoid(ABD_C, ABD_R, "#4a372b", 30, 18)
    q += tube([(4, YC, 24), (-8, YC, 26)], [7.5, 7.5], "#2e2420", nu=14)          # pedicel
    return q
def hourglass():
    q = []
    c, r = ABD_C, ABD_R
    # pink hourglass inlay on top: two triangles tip to tip, along the body
    def on_top(x, y):
        u, v = (x - c[0]) / r[0], (y - c[1]) / r[1]
        return (x, y, c[2] + r[2] * math.sqrt(max(0.0, 1 - u * u - v * v)) + 0.6)
    for tri in (((-50, YC - 2.5), (-26, YC - 12), (-26, YC + 12), (-50, YC + 2.5)),
                ((-50, YC + 2.5), (-74, YC + 12), (-74, YC - 12), (-50, YC - 2.5))):
        pts = []
        for (x1, y1), (x2, y2) in zip(tri, tri[1:] + tri[:1]):
            for t in range(6):
                pts.append(on_top(x1 + (x2 - x1) * t / 6, y1 + (y2 - y1) * t / 6))
        q.append((pts, "#ff4fa3"))
    return q

# ---------------------------------------------------------------- hat with real felt thickness, brain inside
HX, HY = 55.0, YC
HZ = cap_z(0.65, 0.0) - 0.3          # brim sits on the cap
CRW, CRD, CRH = 12.5, 11.0, 15.5     # crown half-width (Y), half-depth (X), height
BRW, BRD, T = 26.0, 24.0, 1.8        # brim half-width, half-depth, felt thickness
def crown_xy(th, h):
    pinch = 1 - 0.2 * h * max(0.0, math.cos(th)) ** 2
    return HX + CRD * (1 - 0.06 * h) * math.cos(th), HY + CRW * (1 - 0.06 * h) * pinch * math.sin(th)
def brim_z(th, s):
    return HZ + 5.5 * math.sin(th) ** 2 * s ** 2.2 + 1.0 * math.sin(th) ** 2 * s ** 8 - 2.6 * math.cos(th) ** 2 * s ** 1.6
def hat():
    q = []
    NT = 56
    for i in range(NT):
        t0, t1 = 2 * math.pi * i / NT, 2 * math.pi * (i + 1) / NT
        for j in range(8):
            h0, h1 = j / 8, (j + 1) / 8
            P = lambda t, h: (*crown_xy(t, h), HZ + h * (CRH - 1.0 * math.cos(t)))
            q.append(([P(t0, h0), P(t1, h0), P(t1, h1), P(t0, h1)], "#9c2f66" if j == 0 else "felt"))
        for j in range(6):   # crown top with a crease
            r0, r1 = 1 - j / 6, 1 - (j + 1) / 6
            def T_(t, r):
                x1, y1 = crown_xy(t, 1.0)
                x, y = HX + (x1 - HX) * r, HY + (y1 - HY) * r
                z = HZ + CRH - 1.0 * math.cos(t) + 1.2 * (1 - r * r) - 2.6 * math.exp(-(((y - HY) / CRW) / 0.3) ** 2) * (1 - 0.5 * ((x - HX) / CRD) ** 2)
                return (x, y, z)
            q.append(([T_(t0, r0), T_(t1, r0), T_(t1, r1), T_(t0, r1)], "felt"))
        for j in range(9):   # brim: top sheet, underside and a rolled edge
            s0, s1 = j / 9, (j + 1) / 9
            B = lambda t, s, dz=0.0: (HX + (CRD + (BRD - CRD) * s) * math.cos(t), HY + (CRW + (BRW - CRW) * s) * math.sin(t), brim_z(t, s) + dz)
            q.append(([B(t0, s0), B(t1, s0), B(t1, s1), B(t0, s1)], "brimtop"))
            q.append(([B(t0, s0, -T), B(t1, s0, -T), B(t1, s1, -T), B(t0, s1, -T)], "brimunder"))
        B = lambda t, dz: (HX + BRD * math.cos(t), HY + BRW * math.sin(t), brim_z(t, 1.0) + dz)
        q.append(([B(t0, 0.4), B(t1, 0.4), B(t1, -T - 0.4), B(t0, -T - 0.4)], "#c2588f"))
    # lens out of the crown front
    lx = crown_xy(0, 0.45)[0] + 0.15
    lz = HZ + 0.45 * CRH
    q += disc((lx, HY, lz), 3.6, "#1d1d1d", "x") + disc((lx + 0.05, HY, lz), 2.4, "#3b4652", "x") + disc((lx + 0.1, HY, lz), 0.9, "#9fb3c8", "x")
    return q

def hat_colours(quads):
    res = []
    for p, c in quads:
        res.append((p, {"felt": "#e88cbc", "brimtop": "#ec96c3", "brimunder": "#b8578d"}.get(c, c)))
    return res

# XIAO stack standing upright in the hat, USB-C + SD at the bottom end
BRAIN = ((HX - 7, HY - 8.9, HZ - 7.5), (HX + 7, HY + 8.9, HZ - 7.5 + 21))

def scene(with_legs=True, with_abd=True, with_hat=True):
    g = []
    if with_abd: g += [abdomen(), hourglass()]
    g += [block(), servos()]
    if with_legs: g.append(legs())
    g += [carapace(), front()]
    if with_hat: g.append(hat_colours(hat()))
    return g

# ---------------------------------------------------------------- page
W = 2000
text(30, 40, "MOCK-UP 20 — TARANTULA-STYLE: SMALL LOW SHELL, BRAIN IN THE HAT, BIG ABDOMEN (2D, nothing built)", 24, weight="bold")
text(30, 66, "From the tarantula photos: a low oval shell that the legs radiate out from under, fat fangs bulging forward, a big egg-shaped abdomen on a short waist. "
             "Legs are placeholders (the real ones are your linkages).", 14, color="#444")

v_iso = View((0.9, -1.2, 0.95))
v_side = View((0, -1, 0))
v_top = View((0, 0, 1), up=(0, 1, 0), right=(1, 0, 0))
v_front = View((1, 0, 0))
v_iso2 = View((-0.9, -1.1, 1.0))

cid = panel(30, 85, 1180, 800, "from a top corner (front left)")
c0 = v_iso.p((5, YC, 25))
clipped(cid, lambda: render(v_iso, scene(), 30 + 600, 85 + 420, 5.0, out, origin=c0))

cid = panel(1230, 85, 740, 390, "from behind (pink hourglass on top)")
c1 = v_iso2.p((0, YC, 25))
clipped(cid, lambda: render(v_iso2, scene(), 1230 + 370, 85 + 215, 2.6, out, origin=c1))

cid = panel(1230, 495, 740, 390, "front: fangs, palps, LED eyes, lens in the hat")
c2 = v_front.p((70, YC, 28))
clipped(cid, lambda: render(v_front, scene(with_legs=True, with_abd=False), 1230 + 370, 495 + 215, 3.3, out, origin=c2))

S = 2.9
cid = panel(30, 905, 940, 400, "side — dashed: servo block (green), brain standing in the hat (orange)")
sorg = (-110, -80)
ms = ortho(v_side, sorg, 30, 905, S)
def side():
    render(v_side, scene(with_legs=False), 30, 905, S, out, origin=sorg)
    a, b = ms((0, 0, 0)), ms((61.5, 0, 43)); R.rect2(a[0], a[1], b[0], b[1], "#1e8449", dash="7 5")
    a, b = ms((BRAIN[0][0], 0, BRAIN[0][2])), ms((BRAIN[1][0], 0, BRAIN[1][2])); R.rect2(a[0], a[1], b[0], b[1], "#d35400", dash="5 3", w=2)
clipped(cid, side)
a = ms((BRAIN[0][0], 0, BRAIN[0][2]))
text(a[0] - 8, a[1] + 16, "USB-C + SD end", 12, "end", "#d35400")

cid = panel(990, 905, 980, 400, "from above")
torg = (-112, -95)
mt = ortho(v_top, torg, 990, 905, S * 0.95)
def top():
    render(v_top, scene(), 990, 905, S * 0.95, out, origin=torg)
clipped(cid, top)

ny = 1340
text(30, ny, "How it is laid out:", 16, weight="bold")
rows = [
    "Servo block unchanged. It now reads as the underside: a low oval shell (75 × 65, rim at 38.5, top 47) sits on it and overhangs the sides by up to 9.75 mm, above the servo cases only. Horns and legs are 9 mm or more out.",
    "Brain: the XIAO stack stands upright in the crown (camera flat on it, lens out the front). About 7 mm pokes down into the shell. USB-C and SD at the bottom end: lift the hat off and both are right there.",
    "Hat: one felt sheet with real thickness (1.8 mm), rolled edge, creased crown 22 × 25 × 15 tall, brim 48 × 52. Separate pink print.",
    "Front: two big fangs and leg-like palps cover the block's front face. Two 5 mm red LEDs on a small brow under the brim.",
    "Abdomen: 88 × 74 × 58 egg on a Ø15 waist, roomy for the 65 × 65 × 17 battery and the 62 × 25.5 driver board. Pink hourglass inlay on top (separate print).",
]
for i, r_ in enumerate(rows):
    text(30, ny + 24 * (i + 1), "• " + r_, 14)
qy = ny + 24 * (len(rows) + 2)
text(30, qy, "Tell me:", 16, weight="bold", color=R.ASK)
qs = ["1  Does this read as a spider now (and not bread)? What would you change first?",
      "2  Eyes on a brow under the brim, or up on the hat band, or on the shell beside the hat?",
      "3  Hat size: crown 22 × 25 × 15 is set by the board. Brim bigger or smaller?"]
for i, q_ in enumerate(qs):
    text(30, qy + 24 * (i + 1), q_, 14, color=R.ASK)

for (tx, ty, tt) in TITLES:
    out.append(f'<rect x="{tx - 6}" y="{ty - 17}" width="{len(tt) * 8.2 + 12:.0f}" height="24" fill="#f7f7f5" opacity="0.9"/>')
    text(tx, ty, tt, 14, weight="bold")
H = qy + 24 * (len(qs) + 1) + 10
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       '<defs>' + ''.join(DEFS) + '</defs>', f'<rect width="{W}" height="{H}" fill="white"/>'] + out + ["</svg>"]
open(sys.argv[1], "w").write("\n".join(svg))
