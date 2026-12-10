# 3D styling study (mock-up 34): D as the tongue, B and F forks round it, G flat and deeper, round lofted bars,
# and G as a sculpted nail (flat inner lap face, domed outside, tapering to a point straight down).
import json, math, FreeCAD, Part
from FreeCAD import Vector as V
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
FR = _NoFrames()
T, GAP, PAD, R = 4.0, 0.3, 4.0, 3.75
OFF = T + GAP
DEPTH = {0: dict(c=15, d89=25, foot=35), 1: dict(c=30, d89=45, foot=60)}
def midstance(k):
    F = FR[k]["frames"]; zs = [f["foot"][1] for f in F]; zmin = min(zs)
    on = [i for i, z in enumerate(zs) if z <= zmin + 5]; runs, cur = [], [on[0]]
    for i in on[1:]:
        if i == cur[-1] + 1: cur.append(i)
        else: runs.append(cur); cur = [i]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == len(F) - 1: runs = [runs[-1] + runs[0]] + runs[1:-1]
    r = max(runs, key=len); return F[r[len(r) // 2]]
def P3(p, d): return V(p[0], d, p[1])
def ring(C, n, a, b, half=None, m=28, shift=0.0, up=None):
    """closed smooth section at C: a = half-width along in-plane normal n, b = half-thickness along depth.
    half='out' makes a D shape: flat face on the inner (-depth) side, dome outward."""
    pts = []
    for i in range(m):
        th = 2 * math.pi * i / m
        if half == "out":
            y = b * math.sin(th); y = y if y > 0 else 0.15 * y
        else: y = b * math.sin(th)
        pts.append(C + n * (a * math.cos(th) + shift) + (up if up is not None else V(0, 1, 0)) * y)
    c = Part.BSplineCurve(); c.interpolate(pts, PeriodicFlag=True); return Part.Wire(c.toShape())
def knuckle(p, d, t=T, r=R, fil=1.0):
    c = Part.makeCylinder(r, t, V(p[0], d - t / 2, p[1]), V(0, 1, 0))
    try: c = c.makeFillet(fil, c.Edges)
    except Exception: pass
    return c
def bar(pA, pB, d0, d1, pa=PAD, pb=PAD, w=7.0, t=4.6, mid_w=5.6, mid_t=4.0, ease=None):
    """a round-sectioned arm: upright sections every ~1 mm, thickened on the slope so the true thickness holds."""
    L = math.dist(pA, pB); u = ((pB[0] - pA[0]) / L, (pB[1] - pA[1]) / L); n = V(-u[1], 0, u[0])
    span = max(L - pa - pb, 1e-6)
    def dep(s):
        if s <= pa: return d0
        if s >= L - pb: return d1
        x = (s - pa) / span
        if ease == "late": return d0 + (d1 - d0) * x ** 2.5    # flat from pA, then a steep drop into pB: the arm's underside stays high until close to pB
        return d0 + (d1 - d0) * (x * x * (3 - 2 * x))   # smoothstep: no kink at the pads
    def slope(s, h=0.05): return (dep(min(L, s + h)) - dep(max(0, s - h))) / (min(L, s + h) - max(0, s - h))
    m = max(6, int(L / 1.0)); secs = []
    for i in range(m + 1):
        s = L * i / m; q = 1 - abs((s - L / 2) / (L / 2)); ww = w + (mid_w - w) * q
        e = min(s, L - s); g = max(0.0, min(1.0, (e - (pa if s < L / 2 else pb) - 1.0) / 4.0)); tt = t + (mid_t - t) * g
        y, ht = dep(s), tt / 2 * math.sqrt(1 + slope(s) ** 2)
        lo, hi = max(y - ht, min(d0, d1) - T / 2), min(y + ht, max(d0, d1) + T / 2)   # never past either end's lap faces
        secs.append(ring(P3((pA[0] + u[0] * s, pA[1] + u[1] * s), (lo + hi) / 2), n, ww / 2, (hi - lo) / 2, m=24))
    return Part.makeLoft(secs, True, True)
def holes(sh, pts):
    for p in pts: sh = sh.cut(Part.makeCylinder(2.05, 400, V(p[0], -200, p[1]), V(0, 1, 0)))
    return sh
def bez(P0, P1, P2, P3_, t):
    u = 1 - t; return tuple(u**3 * P0[i] + 3 * u * u * t * P1[i] + 3 * u * t * t * P2[i] + t**3 * P3_[i] for i in range(2))
STYLES = {
  "stiletto": dict(a=0.35, b=0.50, out=lambda t: 4.9 * (1 - t) ** 0.85 + 0.25 * t, inn=lambda t: 4.9 * (1 - t) ** 0.85 + 0.25 * t, th=lambda t: 4.6 * (1 - t) ** 0.7 + 0.3 * t),
  "almond":   dict(a=0.30, b=0.40, out=lambda t: 1.0 + 4.3 * (1 - t ** 1.7), inn=lambda t: 1.0 + 4.3 * (1 - t ** 1.7), th=lambda t: 1.1 + 3.6 * (1 - t ** 1.5)),
  "talon":    dict(a=0.55, b=0.70, out=lambda t: 5.8 * (1 - t) ** 0.8 + 0.25 * t, inn=lambda t: 4.0 * (1 - t) ** 1.3 + 0.2 * t, th=lambda t: 5.2 * (1 - t) ** 0.75 + 0.3 * t),
}
def nail(f, style, d89, foot):
    S = STYLES[style]; p8, p9, pf = f["8"], f["9"], f["foot"]
    u = ((p9[0] - p8[0]) / math.dist(p8, p9), (p9[1] - p8[1]) / math.dist(p8, p9)); L9f = math.dist(p9, pf)
    P1 = (p9[0] + u[0] * S["a"] * L9f, p9[1] + u[1] * S["a"] * L9f); P2 = (pf[0], pf[1] + S["b"] * L9f)
    y_in = d89 + GAP / 2                                  # G's inner (lap) face
    secs = []
    stations = [(p8, 0.0, -1)] + [(tuple(p8[i] + (p9[i] - p8[i]) * s for i in range(2)), 0.0, -1) for s in (0.5,)] + [(p9, 0.0, -1)]
    stations += [(bez(p9, P1, P2, pf, t), t, t) for t in [0.05 + 0.935 * (i / 17) ** 0.9 for i in range(18)]]
    side = 1 if (P2[0] - p9[0]) * u[1] - (P2[1] - p9[1]) * u[0] < 0 else -1
    for i, (c, t, tt) in enumerate(stations):
        a = stations[max(i - 1, 0)][0]; b = stations[min(i + 1, len(stations) - 1)][0]
        dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); n = V(-dz / L, 0, dx / L)
        if tt < 0: wo = wi = 4.6; th = 4.6
        else: wo, wi, th = S["out"](tt), S["inn"](tt), S["th"](tt)
        if side < 0: wo, wi = wi, wo
        depth = y_in + (foot - d89) * (0.5 - 0.5 * math.cos(math.pi * max(0, min(1, (tt - 0.15) / 0.85)))) if tt >= 0 else y_in
        secs.append(ring(P3(c, depth), n, (wo + wi) / 2, th, half="out", shift=(wo - wi) / 2))
    body = Part.makeLoft(secs, True, True)
    heel = Part.makeCylinder(4.6, T, V(p8[0], y_in, p8[1]), V(0, 1, 0))
    try: heel = heel.makeFillet(1.2, [e for e in heel.Edges if abs(e.BoundBox.YMin - (y_in + T)) < 1e-6 and e.BoundBox.YLength < 1e-6])
    except Exception: pass
    pad9 = Part.makeCylinder(4.6, T, V(p9[0], y_in, p9[1]), V(0, 1, 0))
    sh = body.fuse([heel, pad9]).removeSplitter()
    return holes(sh, [p8, p9])
def fork_bridge(f, j, c, centre_deg, span_deg, ref):
    """a curved web joining a fork's two cheeks round the side of the joint that D never sweeps."""
    base = math.atan2(f[ref][1] - f[j][1], f[ref][0] - f[j][0]); pts = []
    a0 = base + math.radians(centre_deg - span_deg / 2); a1 = base + math.radians(centre_deg + span_deg / 2)
    ro, ri = 7.2, 2.6
    sec = Part.Face(Part.makePolygon([V(f[j][0] + r * math.cos(a), c - OFF - T / 2, f[j][1] + r * math.sin(a)) for r, a in ((ri, a0), (ro, a0), (ro, a1), (ri, a1), (ri, a0))]))
    w = sec.extrude(V(0, 2 * OFF + T, 0))
    try: w = w.makeFillet(1.0, w.Edges)
    except Exception: pass
    w = w.cut(Part.makeCylinder(R + GAP, T + 2 * GAP, V(f[j][0], c - T / 2 - GAP, f[j][1]), V(0, 1, 0)))
    return w.cut(Part.makeCylinder(2.05, 400, V(f[j][0], -200, f[j][1]), V(0, 1, 0)))
def leg(k, style):
    f = midstance(k); D = DEPTH[0 if k in (0, 3) else 1]; c, d89, foot = D["c"], D["d89"], D["foot"]
    out = {}
    out["D"] = holes(bar(f["6"], f["7"], c, c, 0, 0, w=7.0, t=T, mid_w=6.0, mid_t=T).fuse([knuckle(f["6"], c), knuckle(f["7"], c)]).removeSplitter(), [f["6"], f["7"]])
    for nm, j, a, b, ref, body_end, bc in (("B", "6", "2", "8", "8", 2.25 + T / 2, (-90, 110)), ("F", "7", "4", "9", "9", 3.25 + T / 2, (65, 70))):
        inner = bar(f[j], f[a], c - OFF, body_end); outer = bar(f[j], f[b], c + OFF, d89 - OFF / 2)
        parts = [inner, outer, knuckle(f[j], c - OFF), knuckle(f[j], c + OFF), knuckle(f[a], body_end), knuckle(f[b], d89 - OFF / 2),
                 fork_bridge(f, j, c, bc[0], bc[1], ref)]
        sh = parts[0]
        for q in parts[1:]: sh = sh.fuse(q)
        try: sh = sh.removeSplitter()
        except Exception: pass
        out[nm] = holes(sh, [f[j], f[a], f[b]])
    out["G"] = nail(f, style, d89, foot)
    return out, f
