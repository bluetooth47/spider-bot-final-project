"""Mock-up 26 (redone 2026-12-07): the whole robot with the user's four legs, servos 25 mm apart.
Side view of one side, the robot from above, a corner view, and the numbers per leg.
Legs from the simulator (/tmp/legcfg/frames.json, dumped from leg-sim.html with the user's settings).
The old one-leg version is mockup26-oneleg-old.py."""
import json, math, sys
D = json.load(open("/tmp/legcfg/frames.json"))
PITCH, END = 25.0, 8.625
SX = [END + k * PITCH for k in range(4)]
BL, BW, BH, SHAFT, DOME = 2 * END + 3 * PITCH, 45.5, 38.0, 13.5, 20.0   # body length, across, tall; shaft height; dome
BAR = 7.5
BARS = [("E", "1", "4"), ("B", "2", "6"), ("B", "6", "8"), ("D", "6", "7"), ("F", "4", "7"), ("F", "7", "9"), ("G", "8", "9"), ("G", "9", "foot")]
COL = dict(E="#d0141e", B="#1e8449", D="#2471a3", F="#8e44ad", G="#e67e22")
W, H = 1920, 1080
o = []
def T(x, y, s, sz=16, col="#1f2328", w="normal", a="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
def line(a, b, col, w, op=1, dash="", cap="round"):
    o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="{w:.1f}" stroke-linecap="{cap}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def poly(pts, fill="none", st="#222", sw=1.5, op=1, dash=""):
    o.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{sw}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def path(pts, col, w, op=1, dash=""):
    o.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def dot(p, r, fill="white", st="#222", w=1.5):
    o.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{fill}" stroke="{st}" stroke-width="{w}"/>')
def panel(x, y, w, h, title, sub=""):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e0da"/>'); T(x + 18, y + 30, title, 20, "#1f2328", "bold")
    if sub: T(x + 18, y + 52, sub, 14, "#5d6670")
pose = lambda k: D[k]["frames"][int(round(D[k]["phase"] / 3)) % len(D[k]["frames"])]   # each leg at its own timing, leg 1 at 0°
def world(k, j, f, side):   # x along the body (front +), y across (side A at 0, side B at BW), z up from the body's base
    d = D[k]["DEP"][j]
    return (SX[k] + f[j][0], -d if side == 0 else BW + d, SHAFT + f[j][1])
o.append(f'<rect width="{W}" height="{H}" fill="#f3f2ee"/>')
T(36, 48, "Mock-up 26 — the whole robot with your four legs, servos 25 mm apart", 28, "#1f2328", "bold")
T(36, 76, "Each leg drawn at its own timing (starts at 0°, 90°, 180°, 270°). Bars at their real 7.5 mm width. Front is to the right.", 16, "#5d6670")

# ---------------------------------------------------------------- 1. side view of one side
px, py, pw, ph = 20, 96, 940, 560
panel(px, py, pw, ph, "1. Side view (side B, the near side)", "dashed: each foot's path over a turn · green line: the ground at the lowest foot point")
allz = [SHAFT + f[j][1] for L in D for f in L["frames"] for j in L["frames"][0]]
allx = [SX[k] + f[j][0] for k, L in enumerate(D) for f in L["frames"] for j in L["frames"][0]]
zmin, zmax = min(allz + [0]), max(allz + [BH + DOME])
xmin, xmax = min(allx + [0]), max(allx + [BL])
S1 = min((pw - 60) / (xmax - xmin), (ph - 110) / (zmax - zmin))
v1 = lambda x, z: (px + 30 + (x - xmin) * S1, py + 80 + (zmax - z) * S1)
poly([v1(0, 0), v1(BL, 0), v1(BL, BH), v1(0, BH)], "#d6d3ca", "#6b6860", 1.5)
dm = [v1(BL * t, BH + DOME * math.sin(math.pi * t) ** 0.6) for t in [i / 40 for i in range(41)]]
path(dm, "#6b6860", 1.5)
gz = min(SHAFT + q["foot"][1] for L in D for q in L["frames"])
line(v1(xmin - 5, gz), v1(xmax + 5, gz), "#1d7a45", 2)
for k, L in enumerate(D):
    path([v1(SX[k] + q["foot"][0], SHAFT + q["foot"][1]) for q in L["frames"]], COL["G"], 1.5, 0.7, "5,4")
for k, L in enumerate(D):
    f = pose(k)
    for name, a, b in BARS:
        line(v1(SX[k] + f[a][0], SHAFT + f[a][1]), v1(SX[k] + f[b][0], SHAFT + f[b][1]), COL[name], BAR * S1, 0.85)
    for j in f: dot(v1(SX[k] + f[j][0], SHAFT + f[j][1]), 3 if j != "foot" else 5, "white" if j != "foot" else COL["G"], "#222", 1.2)
    sx_, sy_ = v1(SX[k], SHAFT); dot((sx_, sy_), 4, "#1f2328", "#1f2328")
    T(sx_, v1(0, BH + DOME)[1] - 10, f"leg {k + 1}", 14, "#1f2328", "bold", "middle")
yb = py + ph - 18
for x in (0, BL): line((v1(x, 0)[0], yb - 6), (v1(x, 0)[0], yb + 6), "#1f2328", 1.4)
line((v1(0, 0)[0], yb), (v1(BL, 0)[0], yb), "#1f2328", 1.4)
T(v1(BL, 0)[0] + 10, yb + 5, f"body {BL:.2f} mm", 14, "#1f2328", "bold")

# ---------------------------------------------------------------- 2. from above, both sides
qx, qy, qw, qh = 970, 96, 930, 560
panel(qx, qy, qw, qh, "2. From above, both sides", "shaded: the space each leg sweeps over a turn · side A mirrors side B")
ally = [d for L in D for d in L["DEP"].values()]; out = max(ally) + BAR
S2 = min((qw - 60) / (xmax - xmin), (qh - 110) / (BW + 2 * out))
OX2 = qx + (qw - (xmax - xmin) * S2) / 2
v2 = lambda x, y: (OX2 + (x - xmin) * S2, qy + 80 + (y + out) * S2)
def hull(P):
    P = sorted(set(P)); cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    lo, up = [], []
    for q in P:
        while len(lo) > 1 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(P):
        while len(up) > 1 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]
for side in (0, 1):
    for k, L in enumerate(D):
        pts = [v2(*world(k, j, f, side)[:2]) for f in L["frames"] for j in f]
        poly(hull(pts), "#2f6fb3", "#2f6fb3", 0.8, 0.09)
poly([v2(0, 0), v2(BL, 0), v2(BL, BW), v2(0, BW)], "#d6d3ca", "#6b6860", 1.5)
T(v2(BL / 2, BW / 2)[0], v2(BL / 2, BW / 2)[1] + 5, "body", 15, "#3a3a3a", "bold", "middle")
for side in (0, 1):
    for k, L in enumerate(D):
        f = pose(k)
        for name, a, b in BARS:
            line(v2(*world(k, a, f, side)[:2]), v2(*world(k, b, f, side)[:2]), COL[name], BAR * S2, 0.8)
        dot(v2(*world(k, "foot", f, side)[:2]), 4, COL["G"], "#222", 1)
T(qx + qw - 18, qy + 30, "front →", 14, "#5d6670", "normal", "end")
fo = max(L["DEP"]["foot"] for L in D)
T(qx + 18, qy + qh - 16, f"feet reach {fo:g} mm out each side: about {BW + 2 * fo:.0f} mm across, foot to foot", 14, "#1f2328")

# ---------------------------------------------------------------- 3. corner view
rx, ry, rw, rh = 20, 666, 940, 394
panel(rx, ry, rw, rh, "3. Corner view")
def iso(x, y, z, ox, oy, s):
    a = math.radians(30); return (ox + (x - y) * math.cos(a) * s, oy + (x + y) * math.sin(a) * s - z * s)
S3 = 1.4; ox, oy = rx + 470, ry + 135
P3 = lambda p: iso(p[0], p[1], p[2], ox, oy, S3)
items = []
for side in (0, 1):
    for k, L in enumerate(D):
        f = pose(k)
        for name, a, b in BARS:
            A, B = world(k, a, f, side), world(k, b, f, side)
            items.append(((A[0] + B[0] + A[1] + B[1]) / 2, "bar", (P3(A), P3(B), COL[name])))
def boxfaces():
    c = lambda x, y, z: P3((x, y, z))
    return [[c(0, BW, 0), c(BL, BW, 0), c(BL, BW, BH), c(0, BW, BH)], [c(BL, 0, 0), c(BL, BW, 0), c(BL, BW, BH), c(BL, 0, BH)], [c(0, 0, BH), c(BL, 0, BH), c(BL, BW, BH), c(0, BW, BH)]]
items.append((BL / 2 + BW / 2, "body", None))
for _, kind, d in sorted(items, key=lambda t: t[0]):
    if kind == "bar": line(d[0], d[1], d[2], BAR * S3, 0.9)
    else:
        for fc, sh in zip(boxfaces(), ("#cfccc2", "#bdbab0", "#e2dfd6")): poly(fc, sh, "#6b6860", 1.2)
T(rx + 18, ry + rh - 16, "legs drawn as round-ended rods at real width; the body as a plain box (dome left off)", 13, "#5d6670")

# ---------------------------------------------------------------- 4. the numbers
tx, ty, tw, th_ = 970, 666, 930, 394
panel(tx, ty, tw, th_, "4. The four legs (from your simulator)")
cols = ["", "leg 1 (back)", "leg 2", "leg 3", "leg 4 (front)"]
rows = [("B 2→6 / 6→8, bend", lambda L: f"{L['P']['B26']:g} / {L['P']['B68']:g}, {L['P']['bendB']:g}°"),
        ("D", lambda L: f"{L['P']['D']:g}"),
        ("F 4→7 / 7→9, bend", lambda L: f"{L['P']['F47']:g} / {L['P']['F79']:g}, {L['P']['bendF']:g}°"),
        ("G 8→9 / 9→foot", lambda L: f"{L['P']['G']:g} / {L['P']['Gfoot']:g}"),
        ("out: 4, 6–7, 8, 9, foot", lambda L: f"{L['DEP']['4']:g}, {L['DEP']['6']:g}, {L['DEP']['8']:g}, {L['DEP']['9']:g}, {L['DEP']['foot']:g}"),
        ("starts at", lambda L: f"{L['phase']:g}°")]
meas = {"stride": ["41.0", "43.1", "43.1", "41.0"], "lift": ["42.0", "34.5", "34.5", "42.0"], "foot below shaft": ["65.4", "65.7", "65.7", "65.4"]}
cx = [tx + 18, tx + 250, tx + 420, tx + 590, tx + 760]
for i, c in enumerate(cols): T(cx[i], ty + 72, c, 14, "#5d6670", "bold")
for r, (name, fn) in enumerate(rows):
    y = ty + 100 + r * 28; o.append(f'<line x1="{tx + 18}" y1="{y - 19}" x2="{tx + tw - 18}" y2="{y - 19}" stroke="#eceae4"/>')
    T(cx[0], y, name, 14, "#1f2328")
    for k, L in enumerate(D): T(cx[k + 1], y, fn(L), 14, "#1f2328")
for r, (name, vals) in enumerate(meas.items()):
    y = ty + 100 + (len(rows) + r) * 28; o.append(f'<line x1="{tx + 18}" y1="{y - 19}" x2="{tx + tw - 18}" y2="{y - 19}" stroke="#eceae4"/>')
    T(cx[0], y, name + " (mm)", 14, "#1f2328")
    for k, v in enumerate(vals): T(cx[k + 1], y, v, 14, "#1f2328")
T(tx + 18, ty + th_ - 42, "All four: full turn, the six rules kept, no collisions at any timing (closest 2.6 mm, legs 1–2 and 3–4).", 14, "#1d7a45", "bold")
T(tx + 18, ty + th_ - 18, "Legs 1–2 mirror legs 4–3 (bends flipped). Body 92.25 × 45.5 × 38 mm plus dome.", 14, "#5d6670")
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(o) + "</svg>")
