"""Mock-up 30: D and G as twin plates. Two cheeks run the whole length with an open gap between them,
so the arms of B and F can swing through; a bridge joins the cheeks only where no arm ever goes.
The grey areas are every place an arm reaches over a full turn (from the simulator's frames,
/tmp/legcfg/frames-final.json), counted only where the arm is in the gap's layer."""
import json, math, sys
D = json.load(open("/tmp/legcfg/frames-final.json"))
GAP, HALF, CHEEK, BAR = 5.4, 3.75, 3.5, 7.5
W, H = 1920, 1080
o = []
def T(x, y, s, sz=15, col="#1f2328", w="normal", a="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
def poly(pts, fill="none", st="#222", sw=1.5, op=1, dash=""):
    o.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{sw}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def rect(x, y, w, h, fill, op=1, st="none", sw=0):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" opacity="{op}" stroke="{st}" stroke-width="{sw}"/>')
def circ(c, r, fill="white", st="#222", sw=1.5):
    o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>')
def panel(x, y, w, h, title, sub=""):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e0da"/>'); T(x + 18, y + 30, title, 19, "#1f2328", "bold")
    if sub: T(x + 18, y + 52, sub, 13, "#5d6670")
def frame_of(a, b):
    ux, uz = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uz); ux, uz = ux / L, uz / L
    return lambda p: ((p[0] - a[0]) * ux + (p[1] - a[1]) * uz, -(p[0] - a[0]) * uz + (p[1] - a[1]) * ux)
def sweep(k, A, B, arms, thick=5.0):
    L = D[k]; dep = L["DEP"]; dA = dep[A]; occ = set(); Lm = 0
    for f in L["frames"]:
        tf = frame_of(f[A], f[B]); Lm = math.dist(f[A], f[B])
        for p, q in arms:
            P, Q = tf(f[p]), tf(f[q]); dp, dq = dep[p], dep[q]
            for i in range(61):
                t = i / 60; x = P[0] + (Q[0] - P[0]) * t; z = P[1] + (Q[1] - P[1]) * t; d = dp + (dq - dp) * t
                if abs(d - dA) >= GAP / 2 + thick / 2: continue
                for gx in range(int((x - HALF) * 4) - 1, int((x + HALF) * 4) + 2):
                    for gz in range(int((z - HALF) * 4) - 1, int((z + HALF) * 4) + 2):
                        if math.hypot(gx / 4 - x, gz / 4 - z) <= HALF: occ.add((gx, gz))
    return occ, Lm
def spans(occ, Lm):
    cols = [gx for gx in range(0, int(Lm * 4) + 1) if all((gx, gz) not in occ for gz in range(-15, 16))]
    runs = []
    for gx in cols:
        if runs and gx == runs[-1][1] + 1: runs[-1][1] = gx
        else: runs.append([gx, gx])
    return [(a / 4, b / 4) for a, b in runs if b > a]
o.append(f'<rect width="{W}" height="{H}" fill="#f3f2ee"/>')
T(36, 48, "Mock-up 30 — D and G as twin plates: the arms swing through the gap, a bridge sits where they never go", 27, "#1f2328", "bold")
T(36, 76, "Each panel is the part seen from the side, in its own frame (its first joint on the left). Grey: everywhere an arm of B or F reaches over a full turn, in the gap's layer. Green: where a bridge can join the two cheeks.", 15, "#5d6670")
CASES = [(0, "D", "6", "7", [("6", "2"), ("6", "8"), ("7", "4"), ("7", "9")], "D, legs 1 and 4", "B swings through at 6, F at 7"),
         (1, "D", "6", "7", [("6", "2"), ("6", "8"), ("7", "4"), ("7", "9")], "D, legs 2 and 3", "B swings through at 6, F at 7"),
         (0, "G", "8", "9", [("8", "6"), ("9", "7")], "G, legs 1 and 4", "B swings through at 8, F at 9 (foot part not shown)"),
         (1, "G", "8", "9", [("8", "6"), ("9", "7")], "G, legs 2 and 3", "B swings through at 8, F at 9 (foot part not shown)")]
S = 11.0
results = []
for i, (k, nm, A, B, arms, title, sub) in enumerate(CASES):
    px, py, pw, ph = 20 + (i % 2) * 630, 96 + (i // 2) * 330, 620, 320
    occ, Lm = sweep(k, A, B, arms); sp = spans(occ, Lm); results.append((title, Lm, sp))
    panel(px, py, pw, ph, title, sub)
    ox, oy = px + (pw - Lm * S) / 2, py + 190
    P = lambda x, z: (ox + x * S, oy - z * S)
    # arm sweep, merged into horizontal runs per row
    for gz in range(-40, 41):
        xs = sorted(gx for gx, z in occ if z == gz and -30 <= gx <= Lm * 4 + 30)
        run = None
        for gx in xs + [None]:
            if run and (gx is None or gx != run[1] + 1):
                a, b = P(run[0] / 4 - 0.125, gz / 4 + 0.125), P(run[1] / 4 + 0.125, gz / 4 - 0.125); rect(a[0], a[1], b[0] - a[0], b[1] - a[1], "#9aa3ad", 0.55); run = None
            if gx is not None: run = [run[0], gx] if run else [gx, gx]
    # twin-plate outline (a stadium), the bridge zones, holes
    pts = [P(Lm + HALF * math.cos(a), HALF * math.sin(a)) for a in [math.radians(t) for t in range(-90, 91, 10)]] + [P(HALF * math.cos(a), HALF * math.sin(a)) for a in [math.radians(t) for t in range(90, 271, 10)]]
    poly(pts, "none", "#1f2328", 2)
    for a, b in sp:
        p0, p1 = P(a, HALF), P(b, -HALF); rect(p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1], "#1d7a45", 0.75)
        T((p0[0] + p1[0]) / 2, p1[1] + 20, f"{b - a:.1f} mm", 13, "#1d7a45", "bold", "middle")
    for x in (0, Lm): circ(P(x, 0), 1.4 * S, "white", "#1f2328", 1.5)
    T(P(0, 0)[0], P(0, -HALF)[1] + 40, f"joint {A}", 12, "#5d6670", "normal", "middle"); T(P(Lm, 0)[0], P(Lm, -HALF)[1] + 40, f"joint {B}", 12, "#5d6670", "normal", "middle")
    best = max((b - a for a, b in sp), default=0)
    verdict = ("room for a solid bridge" if best >= 5 else "tight: a thin bridge only" if best >= 1.5 else "no room: needs another fix")
    T(px + 18, py + ph - 16, f"{Lm:g} mm between holes · widest clear span {best:.1f} mm — {verdict}", 13, "#1d7a45" if best >= 5 else "#8a5a00" if best >= 1.5 else "#b3261e", "bold")

# ---------------------------------------------------------------- what a twin-plate part looks like (corner view)
qx, qy, qw, qh = 1280, 96, 620, 650
panel(qx, qy, qw, qh, "What it looks like", "D for legs 1 and 4, with its bridge where the green is")
def iso(x, y, z, s=7.5, ox=qx + 200, oy=qy + 250):
    a = math.radians(30); return (ox + (x - y) * math.cos(a) * s, oy + (x + y) * math.sin(a) * s - z * s)
Lm = results[0][1]; bz = max(results[0][2], key=lambda r: r[1] - r[0])
def stadium(y0, y1, fill, st="#1d4f86"):
    # a plate between depths y0 and y1: its outline at both faces, plus the hull between them (drawn as two faces and a band)
    ring = [(Lm + HALF * math.cos(a), HALF * math.sin(a)) for a in [math.radians(t) for t in range(-90, 91, 15)]] + [(HALF * math.cos(a), HALF * math.sin(a)) for a in [math.radians(t) for t in range(90, 271, 15)]]
    back = [iso(x, y0, z) for x, z in ring]; front = [iso(x, y1, z) for x, z in ring]
    P_ = sorted(set((round(p[0], 2), round(p[1], 2)) for p in back + front)); cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    lo, up = [], []
    for q in P_:
        while len(lo) > 1 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(P_):
        while len(up) > 1 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    hullp = lo[:-1] + up[:-1]
    poly(hullp, fill, st, 1.2, 0.95); poly(front, fill, st, 1.4)
    for x in (0, Lm): c = iso(x, y1, 0); o.append(f'<ellipse cx="{c[0]:.1f}" cy="{c[1]:.1f}" rx="{1.4 * 7.5:.1f}" ry="{1.4 * 7.5 * 0.85:.1f}" fill="#f3f2ee" stroke="#1d4f86"/>')
stadium(-GAP / 2 - CHEEK, -GAP / 2, "#5f9bd3")                       # far cheek
# bridge block in the gap
bx0, bx1 = bz
for face in ([(bx0, -GAP / 2, -HALF), (bx1, -GAP / 2, -HALF), (bx1, GAP / 2, -HALF), (bx0, GAP / 2, -HALF)],
             [(bx0, GAP / 2, -HALF), (bx1, GAP / 2, -HALF), (bx1, GAP / 2, HALF), (bx0, GAP / 2, HALF)],
             [(bx0, -GAP / 2, HALF), (bx1, -GAP / 2, HALF), (bx1, GAP / 2, HALF), (bx0, GAP / 2, HALF)]):
    poly([iso(*p) for p in face], "#1d7a45", "#145a33", 1.2, 0.9)
stadium(GAP / 2, GAP / 2 + CHEEK, "#8fbde6")                          # near cheek
T(qx + 18, qy + qh - 150, "Two cheeks 3.5 thick, 5.4 apart (the tongue is 5, with 0.2 play each side),", 14)
T(qx + 18, qy + qh - 128, "joined by one bridge. Holes, head recess and nut pocket as before.", 14)
T(qx + 18, qy + qh - 96, "Catch: wherever B or F swings between the cheeks it must be", 14, "#8a5a00", "bold")
T(qx + 18, qy + qh - 74, "5 thick, not 7.5, so their tongues run longer than a stub.", 14, "#8a5a00", "bold")
T(qx + 18, qy + qh - 42, "Not checked yet: B against F inside the same gap (the simulator", 14, "#5d6670")
T(qx + 18, qy + qh - 20, "only checks one leg against another). That check comes next.", 14, "#5d6670")

# ---------------------------------------------------------------- summary
sx, sy, sw, sh = 1280, 756, 620, 304
panel(sx, sy, sw, sh, "Where a bridge fits")
for r, (title, Lm, sp) in enumerate(results):
    best = max(sp, key=lambda s: s[1] - s[0]) if sp else None
    y = sy + 74 + r * 34
    T(sx + 18, y, title, 15, "#1f2328", "bold")
    T(sx + 210, y, (f"{best[0]:.1f} to {best[1]:.1f} mm from the first joint ({best[1] - best[0]:.1f} long)" if best else "nowhere"), 15,
      "#1d7a45" if best and best[1] - best[0] >= 5 else "#8a5a00")
T(sx + 18, sy + 230, "End legs: room for a proper bridge on both parts.", 14, "#1d7a45", "bold")
T(sx + 18, sy + 254, "Middle legs: only a thin bridge (D 4 mm, G under 2 mm). Options there:", 14, "#8a5a00", "bold")
T(sx + 18, sy + 278, "a bridge outside the swing (a hoop past the edge), or shorten the arm's 5 mm stretch.", 14, "#5d6670")
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(o) + "</svg>")
