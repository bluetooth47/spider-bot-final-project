"""Mock-up 33: G styled like a press-on nail, the point stabbing straight down at the foot.
Joints 8 and 9 and the foot point stay exactly where the linkage puts them, so the motion is unchanged.
Legs from leg-config/legs-2026-12-08-wide.json, motion from /tmp/legcfg/frames-wide.json."""
import json, math, sys
FR = json.load(open("/tmp/legcfg/frames-wide.json"))
W, H = 1920, 1080; o = []
def T(x, y, s, sz=15, col="#1f2328", w="normal", a="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{s}</text>')
def poly(pts, fill="none", st="#222", sw=1.5, op=1, dash="", close=True):
    tag = "polygon" if close else "polyline"
    o.append(f'<{tag} points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{sw}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def circ(c, r, fill="white", st="#222", sw=1.2):
    o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>')
def line(a, b, st="#222", sw=1.5, dash=""):
    o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{st}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def panel(x, y, w, h, title, sub=""):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#e2e0da"/>'); T(x + 18, y + 30, title, 19, "#1f2328", "bold")
    if sub: T(x + 18, y + 52, sub, 13, "#5d6670")
def midstance(k):
    F = FR[k]["frames"]; zs = [f["foot"][1] for f in F]; zmin = min(zs)
    on = [i for i, z in enumerate(zs) if z <= zmin + 5]
    runs, cur = [], [on[0]]
    for i in on[1:]:
        if i == cur[-1] + 1: cur.append(i)
        else: runs.append(cur); cur = [i]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == len(F) - 1: runs = [runs[-1] + runs[0]] + runs[1:-1]
    r = max(runs, key=len); return F[r[len(r) // 2]], r
def add(a, b, s=1): return (a[0] + b[0] * s, a[1] + b[1] * s)
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def nrm(v): L = math.hypot(*v); return (v[0] / L, v[1] / L)
def bez(P0, P1, P2, P3, t):
    u = 1 - t; return (u**3 * P0[0] + 3 * u * u * t * P1[0] + 3 * u * t * t * P2[0] + t**3 * P3[0], u**3 * P0[1] + 3 * u * u * t * P1[1] + 3 * u * t * t * P2[1] + t**3 * P3[1])
STYLES = {
  "stiletto": dict(a=0.35, b=0.50, out=lambda t: 4.9 * (1 - t) ** 0.85 + 0.35 * t, inn=lambda t: 4.9 * (1 - t) ** 0.85 + 0.35 * t, tip=0.35),
  "almond":   dict(a=0.30, b=0.40, out=lambda t: 1.1 + 4.2 * (1 - t ** 1.7), inn=lambda t: 1.1 + 4.2 * (1 - t ** 1.7), tip=1.1),
  "talon":    dict(a=0.55, b=0.70, out=lambda t: 5.6 * (1 - t) ** 0.8 + 0.35 * t, inn=lambda t: 4.3 * (1 - t) ** 1.25 + 0.3 * t, tip=0.35),
}
def outline(f, style):
    """G's outline in world (x, z) at frame f: a heel round joint 8, the nail body from 8 through 9, curving to the tip at the foot."""
    S = STYLES[style]; p8, p9, pf = f["8"], f["9"], f["foot"]
    u = nrm(sub(p9, p8)); L9f = math.dist(p9, pf)
    P1 = add(p9, u, S["a"] * L9f); P2 = add(pf, (0, 1), S["b"] * L9f)      # tangent at the tip: straight down
    cl = [add(p8, u, s * math.dist(p8, p9)) for s in [i / 8 for i in range(8)]] + [bez(p9, P1, P2, pf, i / 40) for i in range(41)]
    n = len(cl); L = [0.0]
    for i in range(1, n): L.append(L[-1] + math.dist(cl[i], cl[i - 1]))
    side = 1 if (P2[0] - p9[0]) * u[1] - (P2[1] - p9[1]) * u[0] < 0 else -1  # which side is the outside of the curve
    left, right = [], []
    for i in range(n):
        a = cl[max(i - 1, 0)]; b = cl[min(i + 1, n - 1)]; tdir = nrm(sub(b, a)); nv = (-tdir[1], tdir[0])
        t = max(0.0, (L[i] - L[8]) / (L[-1] - L[8])) if i >= 8 else 0.0
        heel = 4.3 + 0.6 * (i / 8) if i < 8 else None
        wo = heel if heel else S["out"](t); wi = heel if heel else S["inn"](t)
        if side < 0: wo, wi = wi, wo
        left.append(add(cl[i], nv, wo)); right.append(add(cl[i], nv, -wi))
    back = sub(cl[0], cl[1]); bn = nrm(back); nv0 = (-bn[1], bn[0])
    heel_arc = [add(p8, (math.cos(th) * nv0[0] * -1 + math.sin(th) * bn[0], math.cos(th) * nv0[1] * -1 + math.sin(th) * bn[1]), 4.3) for th in [math.radians(v) for v in range(0, 181, 15)]]
    return left + right[::-1] + heel_arc, cl
def plain_g(f):
    p8, p9, pf = f["8"], f["9"], f["foot"]; pts = []
    for a, b in ((p8, p9), (p9, pf)):
        u = nrm(sub(b, a)); nv = (-u[1], u[0])
        pts.append((add(a, nv, 3.75), add(b, nv, 3.75), add(b, nv, -3.75), add(a, nv, -3.75)))
    return pts
def d_clearance(k, style):
    """closest the G outline gets to D (same layer, a 7.5 bar 6-7) over the turn, in mm."""
    best = 99
    for f in FR[k]["frames"][::2]:
        pts, _ = outline(f, style); a, b = f["6"], f["7"]
        ab = sub(b, a); L2 = ab[0] ** 2 + ab[1] ** 2
        for p in pts[::2]:
            t = max(0, min(1, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / L2)); q = add(a, ab, t)
            best = min(best, math.dist(p, q) - 3.75)
    return best
o.append(f'<rect width="{W}" height="{H}" fill="#f3f2ee"/>')
T(36, 48, "Mock-up 33: G shaped like a press-on nail, its point straight down at the foot", 27, "#1f2328", "bold")
T(36, 76, "Joints 8 and 9 and the foot point don't move, so the walk is unchanged. Each leg is drawn at the middle of its stance. Dashed: today's plain G.", 15, "#5d6670")
COLG = {"stiletto": "#2e9e6a", "almond": "#3a8fb7", "talon": "#b5652b"}
NAMES = {"stiletto": "A. Stiletto: long taper to a needle point", "almond": "B. Almond: fuller, a small rounded point", "talon": "C. Talon: strong hook, fat outside edge"}
def leg_view(k, x0, y0, w, h, style, label, close=False):
    f, run = midstance(k); P = [f[j] for j in (("8", "9", "foot") if close else f)]
    xs = [p[0] for p in P]; zs = [p[1] for p in P]
    sc = min((w - 30) / (max(xs) - min(xs) + 14), (h - 40) / (max(zs) - min(zs) + 14))
    cx = (max(xs) + min(xs)) / 2; cz = (max(zs) + min(zs)) / 2
    X = lambda p: (x0 + w / 2 + (p[0] - cx) * sc, y0 + h / 2 + 10 - (p[1] - cz) * sc)
    gz = min(fr["foot"][1] for fr in FR[k]["frames"])
    line(X((min(xs) - 10, gz)), X((max(xs) + 10, gz)), "#8a7a5a", 2)
    if not close:
        path = [X(fr["foot"]) for fr in FR[k]["frames"]]; poly(path, "none", "#c9c4b8", 1, 1, "4,3")
    for a, b, c in () if close else (("1", "4", "#555"), ("2", "6", "#d9822b"), ("6", "8", "#d9822b"), ("4", "7", "#8e5bd0"), ("7", "9", "#8e5bd0"), ("6", "7", "#3b7dd8")):
        line(X(f[a]), X(f[b]), c, 7.5 * sc * 0.55); 
    for q in plain_g(f): poly([X(p) for p in q], "none", "#999", 1, 1, "4,3")
    pts, cl = outline(f, style); poly([X(p) for p in pts], COLG[style], "#1f2328", 1.4, 0.9)
    for j in ("8", "9"): circ(X(f[j]), 2.05 * sc, "#fff", "#1f2328")
    if not close:
        for j in ("2", "4", "6", "7"): circ(X(f[j]), 1.6 * sc, "#fff", "#555")
    T(x0 + 14, y0 + 16, label, 13, "#5d6670", "bold")
# panels: three styles on the end leg (top row) and the middle leg (bottom row)
pw, ph = 452, 400
for c, st in enumerate(STYLES):
    x = 36 + c * (pw + 16)
    panel(x, 96, pw, 470, NAMES[st])
    leg_view(0, x, 132, pw * 0.42, 210, st, "End legs")
    leg_view(0, x + pw * 0.42, 132, pw * 0.58, 210, st, "close-up", close=True)
    leg_view(1, x, 350, pw * 0.42, 210, st, "Middle legs")
    leg_view(1, x + pw * 0.42, 350, pw * 0.58, 210, st, "close-up", close=True)
# isometric of the three end-leg Gs, foot slanting out
ix, iy, iw, ih = 1440, 96, 444, 470
panel(ix, iy, iw, ih, "Corner view, end leg G", "4 thick, outside layer; the nail angles out to the foot")
def iso(x, y, z, s=3.2, ox=0, oy=0):
    a = math.radians(30); return (ox + (x - y) * math.cos(a) * s, oy + (x + y) * math.sin(a) * s - z * s)
f, _ = midstance(0); LAY, FOOT = 17.15, 30.0
for n, st in enumerate(STYLES):
    pts, cl = outline(f, st)
    p9 = f["9"]; Ltot = max(math.dist(p9, f["foot"]), 1e-6)
    def dep(p):
        dd = math.dist(p, p9); along = (p[0] - p9[0]) * (f["foot"][0] - p9[0]) + (p[1] - p9[1]) * (f["foot"][1] - p9[1])
        t = max(0.0, min(1.0, along / Ltot ** 2)) if dd > 5 else 0.0
        return LAY + (FOOT - LAY) * t
    ox = ix + 90 + n * 130; oy = iy + 175 + n * 30
    cx0 = f["9"][0]; cz0 = f["9"][1]
    back = [iso(p[0] - cx0, dep(p) - 2 - LAY, p[1] - cz0, ox=ox, oy=oy) for p in pts]
    front = [iso(p[0] - cx0, dep(p) + 2 - LAY, p[1] - cz0, ox=ox, oy=oy) for p in pts]
    poly(back, COLG[st], "#1f2328", 1, 0.55)
    for i in range(0, len(pts), 3): line(back[i], front[i], "#1f2328", 0.5)
    poly(front, COLG[st], "#1f2328", 1.2, 0.95)
    T(ox - 30, oy + 215, st, 13, COLG[st], "bold")
# notes
nx, ny, nw, nh = 36, 586, 1848, 470
panel(nx, ny, nw, nh, "What changes and what to watch")
ce = min(d_clearance(0, st) for st in STYLES); cm = min(d_clearance(1, st) for st in STYLES)
rows = [("Clear of D", f"All three clear D (the only other part in G's layer) by {ce:.1f} mm on the end legs and {cm:.1f} mm on the middle legs. The closest point is the heel at joint 8, the same for all three.", "#1d7a45" if min(ce, cm) > 0.5 else "#b3261e")]
rows += [
 ("Why G is free to style", "G sits in the outside layer and only D shares it, so B and F (inside layer) can never touch it. Only joints 8 and 9 have to stay; everything else is shape.", "#1f2328"),
 ("The point", "Its tangent is straight down at mid-stance, so the leg stands on the tip. A bare PLA point skids on hard floors and chips: a TPU cap or a printed tip pocket keeps the look and gives grip.", "#8a5a00"),
 ("Strength", "The thinnest part is the last few millimetres. Printed flat on its side, the layers run along the nail, which is the strong way for a bending load.", "#1f2328"),
 ("Still to do", "Pick a style (or a mix). Then I remake all the legs from your new dimensions, check leg against leg with the new outline, and style D to match if you like.", "#5d6670"),
]
for i, (h_, t_, c_) in enumerate(rows):
    y = ny + 74 + i * 52; T(nx + 18, y, h_, 15, "#1f2328", "bold"); T(nx + 260, y, t_, 15, c_)
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + "".join(o) + "</svg>")
