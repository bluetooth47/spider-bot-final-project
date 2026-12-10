"""Mock-up 31: lap joints in three layers instead of tongue-and-cheek.
B inside, D and G in the middle, F outside; every part flat where it meets another.
Geometry from /tmp/legcfg/frames-final.json, depths from leg-config/legs-2026-12-08.json."""
import json, math, sys
FR = json.load(open("/tmp/legcfg/frames-final.json"))
T_, G_, BAR, R = 4.0, 0.3, 7.5, 3.75
W, H = 1920, 1080
o = []
def T(x, y, s, sz=15, col="#1f2328", w="normal", a="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
def poly(pts, fill="none", st="#222", sw=1.5, op=1, dash=""):
    o.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{sw}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def line(a, b, st="#222", sw=1.5, dash=""):
    o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{st}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def rect(x, y, w, h, fill, st="#222", sw=1.2, op=1):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}" opacity="{op}"/>')
def circ(c, r, fill="white", st="#222", sw=1.5):
    o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>')
def panel(x, y, w, h, title, sub=""):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e0da"/>'); T(x + 18, y + 30, title, 19, "#1f2328", "bold")
    if sub: T(x + 18, y + 52, sub, 13, "#5d6670")
COL = {"B": "#d9822b", "D": "#3b7dd8", "G": "#2e9e6a", "F": "#8e5bd0", "body": "#9aa3ad"}
o.append(f'<rect width="{W}" height="{H}" fill="#f3f2ee"/>')
T(36, 48, "Mock-up 31: lap joints in three layers instead of tongue-and-cheek", 27, "#1f2328", "bold")
T(36, 76, "Each part is a plain flat bar. Two parts meet face to face at a joint, turning on a sleeve. B is the inside layer, D and G the middle, F the outside, so arms pass each other in different layers.", 15, "#5d6670")

# ------------------------------------------------ 1. the joint in section
px, py, pw, ph = 36, 96, 600, 470
panel(px, py, pw, ph, "One joint, cut along the screw", "Left: today. Right: the lap joint. Screw axis runs left to right; 1 mm = 14 px")
S = 14
def screw(x0, x1, yc):
    rect(x0 - 0.6 * S, yc - 2.5 * S, 0.6 * S, 5 * S, "#c9ced4", "#555")        # button head
    rect(x0, yc - 1.25 * S, x1 - x0, 2.5 * S, "#e7e9ec", "#777", 1, 0.9)       # shank
def section_tc(x, yc):
    parts = [("cheek", 3.5, COL["D"]), ("play", 0.2, None), ("tongue", 5, COL["B"]), ("play", 0.2, None), ("cheek", 3.5, COL["D"])]
    cx = x
    for nm, t, c in parts:
        if c: rect(cx, yc - R * S, t * S, 2 * R * S, c, "#222", 1.2, 0.85)
        cx += t * S
    screw(x, cx + 0.5 * S, yc); rect(cx - 2 * S, yc - 2.9 * S, 2 * S, 5.8 * S, "#b6bcc4", "#444")  # nut in pocket
    T((x + cx) / 2, yc + R * S + 24, "D cheek · B tongue · D cheek", 13, "#333", a="middle")
    T((x + cx) / 2, yc + R * S + 44, "12.4 across; the arm must stay 5 thick", 13, "#5d6670", a="middle")
    T((x + cx) / 2, yc + R * S + 62, "and flat wherever it's between cheeks", 13, "#5d6670", a="middle")
def section_lap(x, yc):
    cx = x
    rect(cx, yc - R * S, T_ * S, 2 * R * S, COL["B"], "#222", 1.2, 0.85); cx += (T_ + G_) * S
    rect(cx, yc - R * S, T_ * S, 2 * R * S, COL["D"], "#222", 1.2, 0.85); cx += T_ * S
    rect(x - 0.15 * S, yc - 1.75 * S, (2 * T_ + G_ + 0.3) * S, 3.5 * S, "#e9d8a6", "#8a6d1f", 1.2, 0.9)   # sleeve
    screw(x - 0.4 * S, cx + 2.6 * S, yc)
    rect(cx + 0.15 * S, yc - 2.4 * S, 0.5 * S, 4.8 * S, "#c9ced4", "#555")                 # washer
    rect(cx + 0.65 * S, yc - 2.9 * S, 2 * S, 5.8 * S, "#b6bcc4", "#444")                   # nut
    T((x + cx) / 2 + 20, yc + R * S + 24, "B · D, each 4 thick, 0.3 apart", 13, "#333", a="middle")
    T((x + cx) / 2 + 20, yc + R * S + 44, "both turn on a sleeve; the nut clamps", 13, "#5d6670", a="middle")
    T((x + cx) / 2 + 20, yc + R * S + 62, "the sleeve, never the parts", 13, "#5d6670", a="middle")
section_tc(px + 60, py + 210)
section_lap(px + 360, py + 210)
T(px + 18, py + 380, "Sleeve: a 4 mm brass tube (or printed), 8.6 long, through 4.1 holes;", 14)
T(px + 18, py + 402, "M2.5 × 12 through it, washer and nut. No slots, no bridges,", 14)
T(px + 18, py + 424, "no 5 mm stretches. A stub of 4 + 0.3 + 4 is thinner than the fork.", 14)
T(px + 18, py + 452, "Cost: each lap pulls a little sideways (one-sided), so keep the sleeve snug.", 14, "#8a5a00", "bold")

# ------------------------------------------------ 2. from above: the layers, real geometry
def profile(k):
    c = 15 if k == 0 else 30
    L0, L1, L2 = c - (T_ + G_), c, c + (T_ + G_)
    flatF = 8.5 if k == 0 else 7.9
    foot = 30 if k == 0 else 60
    return {"B": [("6", "8", [(0, 1, L0, L0)]), ("6", "2", [(0, 4.5, L0, L0), ("pad", 4.5, L0, 2.25 + T_ / 2)])],
            "D": [("6", "7", [(0, 1, L1, L1)])],
            "G": [("8", "9", [(0, 1, L1, L1)]), ("9", "foot", [(0, 5, L1, L1), ("pad", 0, L1, foot)])],
            "F": [("7", "9", [(0, 1, L2, L2)]), ("7", "4", [(0, flatF, L2, L2), ("pad", 4.5, L2, 3.25 + T_ / 2)])]}, (L0, L1, L2)
def depth_at(sec, s, Lseg):
    (_, a, d0, _), (_, pad, _, d1) = sec if len(sec) == 2 else (sec[0], ("pad", 0, sec[0][2], sec[0][3]))
    if len(sec) == 1: return sec[0][2]
    if s <= a: return d0
    if s >= Lseg - pad: return d1
    return d0 + (d1 - d0) * (s - a) / (Lseg - pad - a)
ax, ay, aw, ah = 656, 96, 600, 470
panel(ax, ay, aw, ah, "From above, at one moment: depth runs down the page", "Each bar drawn at its true depth along its length. Grey: the body side.")
def above(k, x0, y0, sc, title):
    f = FR[k]["frames"][0]; prof, layers = profile(k)
    xs = [f[j][0] for j in f]; xmin = min(xs) - 5; sc = min((aw - 210) / (max(xs) + 5 - xmin), (150 if k == 0 else 200) / (max(30, layers[2]) + 8 if k == 0 else 68))
    X = lambda p: x0 + (p - xmin) * sc
    Y = lambda d: y0 + d * sc
    rect(X(xmin) - 6, Y(0) - 10, (max(xs) - xmin) * sc + 12, 10, "#d6d9dd", "none")
    T(x0, y0 - 26, title, 15, "#1f2328", "bold")
    for part, segs in prof.items():
        for a, b, sec in segs:
            pa, pb = f[a], f[b]; Lseg = math.dist(pa, pb); n = 40
            top, bot = [], []
            for i in range(n + 1):
                s = Lseg * i / n; d = depth_at(sec, s, Lseg); xx = pa[0] + (pb[0] - pa[0]) * i / n
                top.append((X(xx), Y(d - T_ / 2))); bot.append((X(xx), Y(d + T_ / 2)))
            poly(top + bot[::-1], COL[part], "#222", 1, 0.8)
    for j in ("2", "4", "6", "7", "8", "9"):
        line((X(f[j][0]), Y(0)), (X(f[j][0]), Y(layers[2] + 6)), "#999", 0.8, "3,3")
        T(X(f[j][0]), Y(0) - 14, j, 11, "#666", a="middle")
    for i, (nm, L) in enumerate(zip(("B", "D + G", "F"), layers)):
        T(x0 + aw - 150, y0 + 14 + i * 18, f"{nm}  {L:.1f}", 12, COL[nm[0]], "bold")
above(0, ax + 30, ay + 100, 0, "End legs (1 and 4): layers at 10.7, 15, 19.3")
above(1, ax + 30, ay + 290, 0, "Middle legs (2 and 3): layers at 25.7, 30, 34.3")

# ------------------------------------------------ 3. isometric sketch of the loop
ix, iy, iw, ih = 1276, 96, 608, 470
panel(ix, iy, iw, ih, "Corner view, end leg", "Three layers, each part flat; G's foot and the arms to the body angle inward or outward only past the others")
f = FR[0]["frames"][0]; prof, layers = profile(0)
cx0 = sum(f[j][0] for j in "6789") / 4; cz0 = sum(f[j][1] for j in "6789") / 4
def iso(x, y, z, s=3.0):
    a = math.radians(30); X = (x - cx0); Z = (z - cz0); Y = y - 15
    return (ix + iw / 2 + (X - Y * 0.9) * math.cos(a) * s, iy + 225 + (X * 0.3 + Y * 0.9) * math.sin(a) * s - Z * s)
def slab(pa, pb, d0, d1, col):
    ux, uz = pb[0] - pa[0], pb[1] - pa[1]; L = math.hypot(ux, uz); ux, uz = ux / L, uz / L; nx, nz = -uz, ux
    ring = [(pa[0] + R * math.cos(t) * nx - R * math.sin(t) * ux, pa[1] + R * math.cos(t) * nz - R * math.sin(t) * uz, 0) for t in [math.radians(v) for v in range(0, 181, 20)]]
    ring += [(pb[0] - R * math.cos(t) * nx + R * math.sin(t) * ux, pb[1] - R * math.cos(t) * nz + R * math.sin(t) * uz, 1) for t in [math.radians(v) for v in range(0, 181, 20)]]
    for face in (-1, 1):
        pts = [iso(x, (d0 if e == 0 else d1) + face * T_ / 2, z) for x, z, e in ring]
        poly(pts, col, "#222", 1, 0.85 if face < 0 else 0.95)
order = [("B", "6", "8"), ("B", "6", "2"), ("D", "6", "7"), ("G", "8", "9"), ("G", "9", "foot"), ("F", "7", "9"), ("F", "7", "4")]
lay = {"B": layers[0], "D": layers[1], "G": layers[1], "F": layers[2]}
for part, a, b in order:
    d0 = lay[part]; d1 = d0
    if (a, b) == ("6", "2"): d1 = 2.25 + T_ / 2
    if (a, b) == ("7", "4"): d1 = 3.25 + T_ / 2
    if (a, b) == ("9", "foot"): d1 = 30
    slab(f[a], f[b], d0, d1, COL[part])
for j in "246789":
    c = iso(f[j][0], 15, f[j][1]); circ(c, 4, "#fff", "#222", 1.2)
for i, (nm, c) in enumerate((("B, inside", COL["B"]), ("D and G, middle", COL["D"]), ("F, outside", COL["F"]))):
    rect(ix + 20 + i * 190, iy + ih - 40, 16, 16, c, "#222", 1); T(ix + 42 + i * 190, iy + ih - 27, nm, 13)
T(ix + 20, iy + ih - 60, "Sketch: the arms to the body are drawn as straight slants here.", 12, "#5d6670")

# ------------------------------------------------ 4. verdicts
vx, vy, vw, vh = 36, 586, 1848, 470
panel(vx, vy, vw, vh, "What I checked, and what it means")
rows = [
 ("Your original depths (8 at 20 / 40, 9 at 25 / 50)", "Not workable as laps: the slanted bars cross each other's layers. Best layering still overlaps 2.1 mm (end legs) and 3.9 mm (middle legs).", "#b3261e"),
 ("Flat loop, three layers (6, 7, 8, 9 at 15 / 30)", "Clear. B and F are two layers apart, so they never meet. D and G share the middle layer and pass 1.9 mm apart at their closest (side view).", "#1d7a45"),
 ("B's arm to joint 2", "B is the inside layer, so it can angle in toward the body right after its joint-6 pad: nothing sits inside it.", "#1d7a45"),
 ("F's arm to joint 4", "F is the outside layer, so it has to cross the D and B layers. It stays flat for 8.5 mm (end) / 7.9 mm (middle) until it's clear of D, then steps in.", "#8a5a00"),
 ("", "On the middle legs that step is still a steep Z: 29 mm of depth in about 4 mm. That comes from the depths (horn near the body, joint 7 at 30), not the joint type.", "#8a5a00"),
 ("Stack per joint", "4 + 0.3 + 4 = 8.3 mm, against 12.4 for a fork. Parts are plain 7.5 × 4 bars: they print flat with no slots or bridges.", "#1f2328"),
 ("Not checked yet", "Leg against leg with the new layers (the simulator draws bars at joint depth; layers move them ±4.3). Joint loads on one-sided laps.", "#5d6670"),
]
for i, (h, t, c) in enumerate(rows):
    y = vy + 74 + i * 52
    T(vx + 18, y, h, 15, "#1f2328", "bold"); T(vx + 470, y, t, 15, c)
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(o) + "</svg>")
