"""Mock-up 19: head and centre body as ONE piece (cephalothorax), two options. SVG to argv[1].

Body print coordinates, mm: X forward (spider front is +X), Y across (centre 22.75), Z up.
The servo block (X 0-61.5, Y 0-45.5, Z 0-43) is kept as it is; the new shape is shell added
around it: a head in front, a carapace over the top, a taper to the waist behind.
"""
import math, sys
sys.path.insert(0, "/tmp/spoide-mockup")
import renderlib as R
from renderlib import catmull, ellipsoid, tube, View, render, text, line, panel, clipped, out, DEFS, TITLES, ortho

YC = 22.75

def section(x, P, n=34):
    """Rounded-box section: flat walls up to the shoulder, a carapace arc over the top."""
    hw, bot, sh, top, nt, lip = (catmull(P["x"], P[k], x) for k in ("hw", "bot", "sh", "top", "nt", "lip"))
    rb = min(4.0, (sh - bot) * 0.45)
    pts = []
    # right half going up, then left half going down (closed ring)
    def arc_bottom(sign, rev):
        a = [(-math.pi / 2 + (math.pi / 2) * i / 5) for i in range(6)]
        if rev: a = a[::-1]
        return [(x, YC + sign * (hw - rb + rb * math.cos(t)), bot + rb + rb * math.sin(t)) for t in a]
    def arc_top(sign, rev):
        ts = [i / 12 for i in range(13)]
        if rev: ts = ts[::-1]
        res = []
        for t in ts:                       # t=0 at the shoulder, 1 at the crown
            th = t * math.pi / 2
            c, s = math.cos(th), math.sin(th)
            y = (hw + lip) * c ** (2 / nt); z = sh + 2.2 + (top - sh - 2.2) * s ** (2 / nt)
            res.append((x, YC + sign * y, z))
        return res
    pts += arc_bottom(1, False) + [(x, YC + hw, (bot + rb + sh) / 2), (x, YC + hw, sh - lip * 0.6), (x, YC + hw + lip, sh)] + arc_top(1, False)[:-1]
    pts += arc_top(-1, True) + [(x, YC - hw - lip, sh), (x, YC - hw, sh - lip * 0.6), (x, YC - hw, (bot + rb + sh) / 2)] + arc_bottom(-1, True)
    return pts

def shell(P, col="#4a3a30", band=None):
    xs = []
    x = P["x"][0]
    while x < P["x"][-1]:
        xs.append(x); x += 1.2
    xs.append(P["x"][-1])
    rings = [section(x, P) for x in xs]
    N = len(rings[0])
    quads = []
    for a, b in zip(rings, rings[1:]):
        for k in range(N):
            q = [a[k], a[(k + 1) % N], b[(k + 1) % N], b[k]]
            c = col
            zm = sum(p[2] for p in q) / 4
            if band and band(q[0][0], zm, abs(sum(p[1] for p in q) / 4 - YC)): c = "#d9cbb4"
            quads.append((q, c))
    quads.append((rings[-1], "#3e3129"))      # face
    quads.append((rings[0][::-1], "#3e3129"))  # back (waist) cap
    return quads, rings[-1]

def disc_x(c, r, col, n=30):
    return [([(c[0], c[1] + r * math.cos(2 * math.pi * k / n), c[2] + r * math.sin(2 * math.pi * k / n)) for k in range(n)], col)]
def disc_y(c, r, col, n=30):
    return [([(c[0] + r * math.cos(2 * math.pi * k / n), c[1], c[2] + r * math.sin(2 * math.pi * k / n)) for k in range(n)], col)]
def box(a, b, col):
    (x0, y0, z0), (x1, y1, z1) = a, b
    f = [((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)),
         ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
         ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))]
    return [(list(q), col) for q in f]
def cyl_y(c, r, y0, y1, col, n=20):
    q = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p = lambda a, y: (c[0] + r * math.cos(a), y, c[2] + r * math.sin(a))
        q.append(([p(a0, y0), p(a1, y0), p(a1, y1), p(a0, y1)], col))
    return q + disc_y((c[0], y0, c[2]), r, col) + disc_y((c[0], y1, c[2]), r, col)

SERVO_X = [2.5, 17.25, 32.0, 46.75]
SHAFT_Z = 13.5
def servos_and_legs(legs=True):
    """What sticks out of the sides: servo case, tower, horn, and a placeholder leg."""
    q = []
    for x0 in SERVO_X:
        xc = x0 + 6.125
        for side in (-1, 1):
            wall = 0 if side < 0 else 45.5
            s = side
            q += box((x0, min(wall, wall + s * 4.5), 7.5), (x0 + 12.25, max(wall, wall + s * 4.5), 30.5), "#2f5fa0")
            q += cyl_y((xc, 0, SHAFT_Z), 6, wall + s * 4.5, wall + s * 9, "#2f5fa0")
            q += cyl_y((xc, 0, SHAFT_Z), 3.6, wall + s * 9, wall + s * 11, "#f2f2f2")    # horn hub
            if legs:
                y1 = wall + s * 12
                spread = (xc - 30.75) * 0.6
                pts = [(xc, y1, SHAFT_Z), (xc + spread * 0.5, wall + s * 30, SHAFT_Z + 16),
                       (xc + spread, wall + s * 52, SHAFT_Z + 4), (xc + spread * 1.3, wall + s * 64, -22)]
                q += tube(pts, [3.0, 2.8, 2.4, 1.6], "#5b4a3e", nu=10)
    return q

def face_parts(face_ring, P, ame_r, ame_z, ame_dy, ale):
    fx = P["x"][-1] + 0.05
    q = []
    for s in (-1, 1):
        q += disc_x((fx, YC + s * ame_dy, ame_z), ame_r, "#0d0d0d")
        q += disc_x((fx + 0.6, YC + s * ame_dy, ame_z), 2.5, "#d0141e")
        q += disc_x((fx + 0.8, YC + s * ame_dy - 0.8, ame_z + 0.9), 0.8, "#ff9a9a")
        q += disc_x((fx - 0.3, YC + s * ale[0], ale[1]), ale[2], "#0d0d0d")
    # pale hair fringe under the big eyes
    band = []
    zb = ame_z - ame_r - 2.5
    for k in range(25):
        y = YC - ame_dy * 2.2 + ame_dy * 4.4 * k / 24
        band.append((fx + 0.02, y, zb + 1.5 * math.cos((y - YC) / (ame_dy * 2.2) * math.pi / 2)))
    for k in range(25):
        y = YC + ame_dy * 2.2 - ame_dy * 4.4 * k / 24
        band.append((fx + 0.02, y, zb - 1.8 + 0.6 * math.cos((y - YC) / (ame_dy * 2.2) * math.pi / 2)))
    q.append((band, "#e8dcc4"))
    return q

def jaws(P, z, size):
    fx = P["x"][-1]
    q = ellipsoid((fx - 1.5, YC - size * 0.95, z), (size * 0.8, size * 0.95, size * 1.4), "#3a2d25")
    q += ellipsoid((fx - 1.5, YC + size * 0.95, z), (size * 0.8, size * 0.95, size * 1.4), "#3a2d25")
    for s in (-1, 1):
        y0 = YC + s * size * 2.6
        pts = [(fx - 2, y0, z + size * 0.6), (fx + size * 1.6, y0 + s, z + size * 0.5), (fx + size * 1.9, y0, z - size * 1.1), (fx + size * 1.4, y0 - s * 0.5, z - size * 2.0)]
        q += tube(pts, [size * 0.55, size * 0.5, size * 0.5, size * 0.55], "#4a3a30")
        q += ellipsoid((fx + size * 1.4, y0 - s * 0.5, z - size * 2.0), (size * 0.65, size * 0.7, size * 0.6), "#cdbfa6")
    return q

def abdomen(x_back):
    return ellipsoid((x_back - 34, YC, 24), (34, 30, 25), "#dcdcdc", 22, 14)

# ---------------------------------------------------------------- the two options
A = {"name": "A — SMOOTH SHIELD",
     "x":   [-12, -8, -3, 0, 10, 30, 50, 61.5, 70, 80, 88, 92.5, 95],
     "hw":  [8, 14, 19.5, 22.75, 22.75, 22.75, 22.75, 23.5, 24.5, 24.5, 23.5, 21, 18.5],
     "bot": [18, 10, 3, 0, 0, 0, 0, 0, 0.5, 2, 4, 7, 9],
     "sh":  [24, 27, 31, 33, 33, 33, 33.5, 34, 35, 35, 34, 32, 30],
     "top": [29, 36, 42, 45, 47.5, 50, 52, 53, 53.5, 53.5, 52, 48, 43],
     "lip": [0, 1.5, 3, 4, 4, 4, 4, 4, 3.5, 3, 2.5, 1.5, 0.5],
     "nt":  [1.9] * 8 + [2.1, 2.3, 2.3, 2.3, 2.3],
     "eyes": dict(ame_r=6.0, ame_z=26.0, ame_dy=7.0, ale=(15.5, 30.5, 3.0)), "jaw": (8.5, 3.6)}
B = {"name": "B — BIG HEAD, STEP BEHIND THE EYES",
     "x":   [-12, -8, -3, 0, 10, 30, 46, 52, 58, 64, 72, 82, 90, 95, 98],
     "hw":  [8, 14, 19.5, 22.75, 22.75, 22.75, 22.75, 23, 25, 26.5, 27, 27, 26, 23, 20],
     "bot": [18, 10, 3, 0, 0, 0, 0, 0, 0, 0, 0.5, 2, 4, 7, 9],
     "sh":  [24, 27, 31, 33, 33, 33, 33.5, 35, 38, 41, 42.5, 42.5, 41, 38, 35],
     "top": [29, 35, 40, 43, 45, 46.5, 48, 51, 55, 57.5, 58.5, 58.5, 57, 53, 47],
     "lip": [0, 1.5, 3, 4, 4, 4, 4, 4, 3.5, 2.5, 2, 2, 1.5, 1, 0.5],
     "nt":  [1.9] * 7 + [2.0, 2.2, 2.4, 2.5, 2.5, 2.5, 2.5, 2.5],
     "eyes": dict(ame_r=7.5, ame_z=29.0, ame_dy=8.6, ale=(19.0, 35.0, 3.6)), "jaw": (10, 4.2)}

def band_rule(x, z, ay):   # pale stripe low along each side of the head, like Phidippus / Plexippus
    return False

def groups(P, legs=True, abd=True):
    sh, ring = shell(P, band=band_rule)
    g = []
    if abd: g.append(abdomen(P["x"][0]))
    g += [servos_and_legs(legs), sh, face_parts(ring, P, **P["eyes"]), jaws(P, P["jaw"][0], P["jaw"][1])]
    return g

# ---------------------------------------------------------------- page
W = 2000
text(30, 40, "MOCK-UP 19 — HEAD AND CENTRE BODY AS ONE PIECE (2D drawings, nothing built)", 24, weight="bold")
text(30, 66, "The servo block is untouched inside (dashed). Shell is added around it: a big head in front, a carapace over the top, a taper to the waist behind. "
             "Blue = servos sticking out the sides, white = horns. Legs and abdomen are placeholders.", 14, color="#444")

v_side = View((0, -1, 0))
v_top = View((0, 0, 1), up=(0, 1, 0), right=(1, 0, 0))
v_front = View((1, 0, 0))
v_iso = View((0.95, -1.15, 0.85))

def block_xray(m):
    a, b = m((0, 0, 0)), m((61.5, 45.5, 43))
    R.rect2(a[0], a[1], b[0], b[1], "#1e8449", dash="7 5", w=1.6)

def row(P, y0):
    text(30, y0 + 20, "OPTION " + P["name"], 20, weight="bold", color="#7a1f4d")
    # corner view
    cid = panel(30, y0 + 34, 820, 640, "from a top corner")
    c0 = v_iso.p((40, YC, 25))
    clipped(cid, lambda: render(v_iso, groups(P), 30 + 430, y0 + 34 + 340, 4.3, out, origin=c0))
    # side
    S = 2.55
    cid = panel(870, y0 + 34, 560, 310, "side")
    org = (-84, -72)
    m = ortho(v_side, org, 870, y0 + 34, S)
    def side():
        render(v_side, groups(P, legs=False), 870, y0 + 34, S, out, origin=org)
        a, b = m((0, 0, 0)), m((61.5, 0, 43)); R.rect2(a[0], a[1], b[0], b[1], "#1e8449", dash="7 5")
    clipped(cid, side)
    # top
    cid = panel(870, y0 + 364, 560, 310, "from above")
    torg = (-84, -73)
    mt = ortho(v_top, torg, 870, y0 + 364, S)
    def top():
        render(v_top, groups(P, legs=True), 870, y0 + 364, S, out, origin=torg)
        a, b = mt((0, 0, 0)), mt((61.5, 45.5, 0)); R.rect2(a[0], a[1], b[0], b[1], "#1e8449", dash="7 5")
    clipped(cid, top)
    # front
    cid = panel(1450, y0 + 34, 520, 640, "front — the face")
    forg = (-45, -75)
    clipped(cid, lambda: render(v_front, groups(P, legs=False, abd=False), 1450, y0 + 34 + 60, 5.0, out, origin=forg))
    # numbers
    L = P["x"][-1] - P["x"][0]
    Wd = 2 * max(P["hw"]); H = max(P["top"])
    text(1460, y0 + 650, f"one piece: {L:.0f} long (waist to face), {Wd:.0f} wide at the head, {H:.0f} tall", 14, color=R.DIM)

row(A, 90)
row(B, 790)

ny = 1500
text(30, ny, "What stays exactly as it is:", 16, weight="bold")
keep = ["All eight servo pockets, flanges, Ø1.75 screw holes, cable exits and the arched cable channel underneath (the dashed green box).",
        "The walls where the servos mount stay flat. The new carapace rim overhangs them by 4 mm, over the servo cases only: the horns and legs sit 9 mm or more out, so the rim never touches them.",
        "Printed the same way up, cable channel down. The head and the carapace print on top of the block; the overhanging face and jaws will need supports."]
for i, k in enumerate(keep):
    text(30, ny + 24 * (i + 1), "• " + k, 14)
qy = ny + 24 * 5
text(30, qy, "Tell me:", 16, weight="bold", color=R.ASK)
qs = ["1  A or B, or somewhere between? (B: head wider and taller than the body, with a step down behind the eyes, like the museum specimens.)",
      "2  The rim makes the legs look like they come out from under the shell, like a real spider. Keep it at 4 mm, bigger, or none?",
      "3  How big will the abdomen be, and where does it join: a peg at the back, middle height, as drawn?",
      "4  Both options leave room for the XIAO board lying flat in the head; the hat goes on the flat top above the eyes, designed after this."]
for i, q in enumerate(qs):
    text(30, qy + 24 * (i + 1), q, 14, color=R.ASK)

for (tx, ty, tt) in TITLES:
    out.append(f'<rect x="{tx - 6}" y="{ty - 17}" width="{len(tt) * 8.2 + 12:.0f}" height="24" fill="#f7f7f5" opacity="0.9"/>')
    text(tx, ty, tt, 14, weight="bold")
H = qy + 24 * 6
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       '<defs>' + ''.join(DEFS) + f'<marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,2 L10,5 L0,8 z" fill="{R.DIM}"/></marker></defs>',
       f'<rect width="{W}" height="{H}" fill="white"/>'] + out + ["</svg>"]
open(sys.argv[1], "w").write("\n".join(svg))
