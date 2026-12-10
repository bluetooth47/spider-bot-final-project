"""Mock-up 29: wider servo spacing. The body at today's 14.75 mm servo pitch beside 25 and 30 mm,
all at one scale, with today's body drawn dashed inside the bigger ones. From above, plus a corner view.
Leg motion comes from the simulator (/tmp/legcfg/frames.json, dumped from leg-sim.html)."""
import json, math, sys
D = json.load(open("/tmp/legcfg/frames.json"))
BODY_W, BODY_H, MARGIN = 45.5, 38.0, 8.625          # assembled body across, tall; servo centre to body end
SERVO_LEN, SERVO_OUT = 12.25, 12.5                   # MG90S along the body; how far it sticks out each side (approx.)
BARS = [("E", 1, 4, "#d0141e"), ("B", 2, 6, "#1e8449"), ("B", 6, 8, "#1e8449"), ("D", 6, 7, "#2471a3"),
        ("F", 4, 7, "#8e44ad"), ("F", 7, 9, "#8e44ad"), ("G", 8, 9, "#e67e22"), ("G", 9, "foot", "#e67e22")]
OPTIONS = [(14.75, "Old: 14.75 mm", "your legs hit: pairs 1–2 and 3–4 by 6.0 mm, 2–3 by 5.8", "#b3261e"),
           (25.0, "25 mm spacing (chosen)", "no collisions at any timing; closest 2.6 mm", "#1d7a45"),
           (30.0, "30 mm spacing", "no collisions at any timing", "#1d7a45")]
body_len = lambda p: 2 * MARGIN + 3 * p
W, H = 1920, 1080
o = []
def T(x, y, s, sz=18, col="#222", w="normal", a="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
def poly(pts, fill="none", st="#222", sw=1.5, op=1, dash=""):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    o.append(f'<polygon points="{d}" fill="{fill}" stroke="{st}" stroke-width="{sw}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def line(a, b, col, w, op=1, dash=""):
    o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="{w:.1f}" stroke-linecap="round" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def hull(P):
    P = sorted(set(P)); cr = lambda o_, a, b: (a[0] - o_[0]) * (b[1] - o_[1]) - (a[1] - o_[1]) * (b[0] - o_[0])
    lo, up = [], []
    for q in P:
        while len(lo) > 1 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(P):
        while len(up) > 1 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]
o.append(f'<rect width="{W}" height="{H}" fill="#f3f2ee"/>')
T(40, 52, "Mock-up 29 — wider servo spacing: how much bigger the body gets (your legs as of 2026-12-07)", 30, "#1f2328", "bold")
T(40, 84, "All drawings at one scale. Dashed grey = the old 14.75 mm body, for reference. Shaded = the space each leg sweeps over a full turn, seen from above.", 17, "#5d6670")

# ---------------------------------------------------------------- from above, three columns at one scale
S = 2.55                                             # px per mm, same for all three
COLW, TOP = 620, 120
FOOT_OUT = max(max(L["DEP"].values()) for L in D) + 6
for ci, (p, title, verdict, vcol) in enumerate(OPTIONS):
    x0 = 20 + ci * (COLW + 10); y0 = TOP
    o.append(f'<rect x="{x0}" y="{y0}" width="{COLW}" height="560" rx="10" fill="#ffffff" stroke="#e2e0da"/>')
    L_ = body_len(p); T(x0 + 18, y0 + 32, title, 22, "#1f2328", "bold")
    grow = L_ - body_len(14.75)
    T(x0 + 18, y0 + 58, f"body {L_:.2f} mm long" + (f"  ·  +{grow:.2f} mm (+{grow / body_len(14.75) * 100:.0f}%)" if grow else "  ·  reference"), 17, "#1f2328")
    T(x0 + 18, y0 + 82, verdict, 15, vcol, "bold")
    cx, cy = x0 + COLW / 2, y0 + 320                  # body centre on screen; x along the body (front right), y across
    bx = lambda x: cx + (x - L_ / 2) * S
    by = lambda y: cy + (y - BODY_W / 2) * S         # y 0 = side A (top), 38 = side B (bottom)
    sx = [MARGIN + k * p for k in range(4)]
    # swept space and one pose of each leg, both sides (side B mirrors side A)
    for side in (0, 1):
        out = (lambda d: -d) if side == 0 else (lambda d: BODY_W + d)
        for k, Lg in enumerate(D):
            pts = [(bx(sx[k] + f[j][0]), by(out(Lg["DEP"][str(j)]))) for f in Lg["frames"] for j in ["1", "2", "4", "6", "7", "8", "9", "foot"]]
            poly(hull(pts), "#2f6fb3", "#2f6fb3", 1, 0.10)
            fr = Lg["frames"][int(Lg["phase"] / 3) % len(Lg["frames"])]
            for _, a, b, col in BARS:
                a, b = str(a), str(b)
                line((bx(sx[k] + fr[a][0]), by(out(Lg["DEP"][a]))), (bx(sx[k] + fr[b][0]), by(out(Lg["DEP"][b]))), col, 7.5 * S, 0.85)
    # servos and body
    for k in range(4):
        for yA, yB in ((-SERVO_OUT, 0), (BODY_W, BODY_W + SERVO_OUT)):
            poly([(bx(sx[k] - SERVO_LEN / 2), by(yA)), (bx(sx[k] + SERVO_LEN / 2), by(yA)), (bx(sx[k] + SERVO_LEN / 2), by(yB)), (bx(sx[k] - SERVO_LEN / 2), by(yB))], "#2f6fb3", "#1d4f86", 1.2, 0.55)
    poly([(bx(0), by(0)), (bx(L_), by(0)), (bx(L_), by(BODY_W)), (bx(0), by(BODY_W))], "#c9c6bd", "#6b6860", 2, 0.9)
    if grow:
        r0 = body_len(14.75); g0 = lambda x: cx + (x - r0 / 2) * S
        poly([(g0(0), by(0)), (g0(r0), by(0)), (g0(r0), by(BODY_W)), (g0(0), by(BODY_W))], "none", "#3a3a3a", 2.2, 1, "8,6")
    T(cx, by(BODY_W / 2) + 6, "body", 15, "#3a3a3a", "bold", "middle")
    # length dimension under the drawing
    yd = y0 + 527
    line((bx(0), yd), (bx(L_), yd), "#1f2328", 1.6); line((bx(0), yd - 7), (bx(0), yd + 7), "#1f2328", 1.6); line((bx(L_), yd - 7), (bx(L_), yd + 7), "#1f2328", 1.6)
    T(cx, yd + 22, f"{L_:.2f} mm", 15, "#1f2328", "bold", "middle")
    # servo pitch dimension above
    ya = y0 + 108
    line((bx(sx[0]), ya), (bx(sx[1]), ya), "#5d6670", 1.4); T((bx(sx[0]) + bx(sx[1])) / 2, ya - 6, f"{p:g}", 14, "#5d6670", "normal", "middle")
    line((bx(sx[0]), ya - 5), (bx(sx[0]), ya + 5), "#5d6670", 1.4); line((bx(sx[1]), ya - 5), (bx(sx[1]), ya + 5), "#5d6670", 1.4)
    T(x0 + COLW - 18, y0 + 32, "front →", 15, "#5d6670", "normal", "end")

# ---------------------------------------------------------------- corner view: the three bodies side by side, today's dashed inside
def iso(x, y, z, ox, oy, s):
    a = math.radians(30)
    return (ox + (x - y) * math.cos(a) * s, oy + (x + y) * math.sin(a) * s - z * s)
def box(ox, oy, s, x0_, x1, y0_, y1, z0, z1, fill, st, op=1, dash=""):
    P = lambda x, y, z: iso(x, y, z, ox, oy, s)
    faces = [([P(x0_, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0_, y1, z1)], 0.85),      # front (y1)
             ([P(x1, y0_, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0_, z1)], 0.7),      # right end (x1)
             ([P(x0_, y0_, z1), P(x1, y0_, z1), P(x1, y1, z1), P(x0_, y1, z1)], 1.0)]    # top
    for f, shade in faces: poly(f, fill if not dash else "none", st, 1.4, op * (shade if not dash else 1), dash)
o.append(f'<rect x="20" y="694" width="1250" height="366" rx="10" fill="#ffffff" stroke="#e2e0da"/>')
T(38, 726, "Corner view, same scale for all three", 20, "#1f2328", "bold")
SI = 2.1
for ci, (p, title, _, _) in enumerate(OPTIONS):
    L_ = body_len(p); ox, oy = 140 + ci * 390, 820
    for k in range(4):                                # side A servos (back), body, side B servos (front)
        c = MARGIN + k * p; box(ox, oy, SI, c - SERVO_LEN / 2, c + SERVO_LEN / 2, -SERVO_OUT, 0, 2.5, 2.5 + 32.5 * 0.6, "#2f6fb3", "#1d4f86")
    box(ox, oy, SI, 0, L_, 0, BODY_W, 0, BODY_H, "#c9c6bd", "#6b6860")
    for k in range(4):
        c = MARGIN + k * p; box(ox, oy, SI, c - SERVO_LEN / 2, c + SERVO_LEN / 2, BODY_W, BODY_W + SERVO_OUT, 2.5, 2.5 + 32.5 * 0.6, "#2f6fb3", "#1d4f86")
    if L_ > body_len(14.75):
        r0 = body_len(14.75); sh = (L_ - r0) / 2
        box(ox, oy, SI, sh, sh + r0, 0, BODY_W, 0, BODY_H + 0.2, "none", "#1f2328", 1, "7,5")
    lx = iso(L_ / 2, BODY_W / 2, 0, ox, oy, SI)
    T(lx[0], 1040, f"{title}: {L_:.2f} mm", 17, "#1f2328", "bold", "middle")

# ---------------------------------------------------------------- the numbers
o.append(f'<rect x="1280" y="694" width="620" height="366" rx="10" fill="#ffffff" stroke="#e2e0da"/>')
T(1298, 726, "The numbers", 20, "#1f2328", "bold")
rows = [("servo spacing", "body length", "longer by", "collisions")]
for p, _, v, _ in OPTIONS:
    g = body_len(p) - body_len(14.75)
    rows.append((f"{p:g} mm", f"{body_len(p):.2f} mm", "—" if not g else f"+{g:.2f} mm (+{g / body_len(14.75) * 100:.0f}%)", ["3 pairs hit", "none", "none"][OPTIONS.index((p, _, v, _)) if False else [o_[0] for o_ in OPTIONS].index(p)]))
cols = [1298, 1430, 1560, 1740]
for ri, r in enumerate(rows):
    y = 770 + ri * 44
    if ri: o.append(f'<line x1="1298" y1="{y - 28}" x2="1882" y2="{y - 28}" stroke="#e2e0da"/>')
    for c, s in zip(cols, r): T(c, y, s, 16 if ri else 14, "#1f2328" if ri else "#5d6670", "bold" if ri and c == cols[2] else "normal")
T(1298, 940, "Every extra mm between servos adds 3 mm to the body (three gaps).", 15, "#5d6670")
T(1298, 964, "Width (45.5 mm) and height don't change. The legs and their", 15, "#5d6670")
T(1298, 988, "motion are the same in all three; only the servos move apart.", 15, "#5d6670")
T(1298, 1020, "Body numbers from spoide_center_body.FCStd; servos approximate.", 13, "#5d6670")
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(o) + "</svg>")
