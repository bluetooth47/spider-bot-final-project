"""verify.py: independent re-check of an optimiser result at 720 frames.

Uses legsim.py's kinematics (finite-difference Newton, the simulator's twin) and its own
pure-Python rule checks, so it shares no rule code with legcore.py.

    .venv/bin/python verify.py            # checks results.json entry 0
    .venv/bin/python verify.py 2 --n 1440 # entry 2 at 1440 frames
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import legsim  # noqa: E402

SEG = {"B1": (2, 6), "B2": (6, 8), "D": (6, 7), "E": (1, 4), "F1": (4, 7), "F2": (7, 9),
       "G1": (8, 9), "G2": (9, "foot")}
PAIRS = [(a, b) for i, a in enumerate(SEG) for b in list(SEG)[i + 1:]
         if not set(SEG[a]) & set(SEG[b]) and {a[0], b[0]} != {"E", "F"}]


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def ccw(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def crosses(p1, p2, q1, q2):
    return ccw(q1, q2, p1) * ccw(q1, q2, p2) < 0 and ccw(p1, p2, q1) * ccw(p1, p2, q2) < 0


def pt_seg(p, a, b):
    abx, abz = b[0] - a[0], b[1] - a[1]
    L2 = abx * abx + abz * abz
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - a[0]) * abx + (p[1] - a[1]) * abz) / L2))
    return math.dist(p, (a[0] + t * abx, a[1] + t * abz))


def seg_dist(p1, p2, q1, q2):
    if crosses(p1, p2, q1, q2):
        return 0.0
    return min(pt_seg(p1, q1, q2), pt_seg(p2, q1, q2), pt_seg(q1, p1, p2), pt_seg(q2, p1, p2))


def full_pose(P, th, b, f):
    p = legsim.pose(P, th, b, f)
    p[1] = (0.0, 0.0)
    return p


def det_sign(P, th, b, f):
    h = 1e-7
    r = legsim.resid(P, th, b, f)
    rb, rf = legsim.resid(P, th, b + h, f), legsim.resid(P, th, b, f + h)
    d = ((rb[0] - r[0]) * (rf[1] - r[1]) - (rf[0] - r[0]) * (rb[1] - r[1])) / h / h
    return d


def step(P, th0, th1, b, f):
    for sub in (1, 4, 16, 64):
        bb, ff, ok = b, f, True
        for k in range(1, sub + 1):
            r = legsim.newton(P, th0 + (th1 - th0) * k / sub, bb, ff)
            if not r or abs(r[0] - bb) > 0.5 or abs(r[1] - ff) > 0.5:
                ok = False
                break
            bb, ff = r
        if ok:
            return bb, ff
    return None


def check(entry, target, n=720):
    s = entry["settings"]
    P = dict(s)
    out, fails = {}, []
    hard = target["hard"]
    def need(cond, msg):
        if not cond:
            fails.append(msg)
    need(abs(P["E"] - 6.5) < 1e-9, "E != 6.5")
    need(abs(P["p2x"]) < 1e-9, "p2x != 0")
    need(abs(P["bendG"]) < 1e-9, "bendG != 0")
    need(abs(P["B26"] - P["F47"]) < 1e-9, "B26 != F47")
    if "p2z" in hard:
        need(abs(P["p2z"] - hard["p2z"]) <= 0.0011, f"p2z {P['p2z']} != {hard['p2z']}")
    need(abs(P["bendB"]) >= hard["bendB_min_deg"], "|bendB| < 20")
    need(hard["D_range"][0] <= P["D"] <= hard["D_range"][1], f"D {P['D']:.2f} outside {hard['D_range']}")
    need(hard["G_range"][0] <= P["G"] <= hard["G_range"][1], f"G {P['G']:.2f} outside {hard['G_range']}")
    # start pose must be an assembly at horn 0 (settings are rounded to 0.001 mm, so re-solve)
    st = legsim.newton(P, 0.0, entry["beta0"], entry["phi0"])
    need(st is not None, "no assembly at horn 0 near beta0/phi0")
    if not st:
        return dict(fails=fails)
    need(abs(wrap(st[0] - entry["beta0"])) < 1e-3 and abs(wrap(st[1] - entry["phi0"])) < 1e-3,
         "assembly at horn 0 is not the optimiser's branch")
    b, f = st
    sgn = math.copysign(1, det_sign(P, 0, b, f))
    states = [(0.0, b, f)]
    for i in range(1, n + 1):
        th0, th1 = 2 * math.pi * (i - 1) / n, 2 * math.pi * i / n
        r = step(P, th0, th1, b, f)
        if not r:
            fails.append(f"jam at {math.degrees(th1):.1f} deg")
            return dict(fails=fails)
        if math.copysign(1, det_sign(P, th1, *r)) != sgn:
            fails.append(f"assembly flip at {math.degrees(th1):.1f} deg")
            return dict(fails=fails)
        b, f = r
        states.append((th1, b, f))
    # closure: both passive angles (mod 2 pi) and every joint
    need(abs(wrap(states[-1][1] - states[0][1])) < 1e-5 and abs(wrap(states[-1][2] - states[0][2])) < 1e-5,
         "passive angles do not close")
    fr = [full_pose(P, *x) for x in states]
    gap = max(math.dist(fr[0][k], fr[-1][k]) for k in (4, 6, 7, 8, 9, "foot"))
    need(gap < 1e-4, f"joints do not close (gap {gap:.2e})")
    fr = fr[:-1]                                          # drop the duplicate 360 deg frame
    # joint 6 a peak
    pk = min(min(p[6][1] - p[2][1], p[6][1] - p[8][1]) for p in fr)
    out["peak_min_mm"] = round(pk, 3)
    need(pk > hard["peak_mm"], f"joint 6 not a peak (min height over 2/8 = {pk:.2f})")
    # angle 6-8-9 never crosses straight (sign of the cross product never changes or vanishes)
    cr = [ccw(p[8], p[6], p[9]) for p in fr]
    side = math.copysign(1, cr[0])
    ang = []
    for p in fr:
        a1 = math.atan2(p[6][1] - p[8][1], p[6][0] - p[8][0]); a2 = math.atan2(p[9][1] - p[8][1], p[9][0] - p[8][0])
        ang.append(math.degrees(side * wrap(a2 - a1)))
    out["angle689_range_deg"] = [round(min(ang), 2), round(max(ang), 2)]
    need(all(c * side > 0 for c in cr) and 0 < min(ang) and max(ang) < 180, "angle 6-8-9 crosses straight")
    # bars: proper intersection at every frame, plus 8 substeps where a pair is close to moving through
    worst = 1e9; crossings = 0; refined = 0; refine_fail = 0
    for i, p in enumerate(fr):
        q = fr[(i + 1) % n]
        motion = max(math.dist(p[k], q[k]) for k in (4, 6, 7, 8, 9, "foot"))
        for a, bname in PAIRS:
            A, B = SEG[a], SEG[bname]
            if crosses(p[A[0]], p[A[1]], p[B[0]], p[B[1]]):
                crossings += 1
            d = seg_dist(p[A[0]], p[A[1]], p[B[0]], p[B[1]])
            worst = min(worst, d)
            dq = seg_dist(q[A[0]], q[A[1]], q[B[0]], q[B[1]])
            if min(d, dq) < 1.5 * motion:
                refined += 1
                th0, b0, f0 = states[i]
                bb, ff = b0, f0
                for k in range(1, 9):
                    r = step(P, th0 + 2 * math.pi / n * (k - 1) / 8, th0 + 2 * math.pi / n * k / 8, bb, ff)
                    if not r:                     # could not re-traverse the step: that fails
                        refine_fail += 1
                        break
                    bb, ff = r
                    m = full_pose(P, th0 + 2 * math.pi / n * k / 8, bb, ff)
                    if crosses(m[A[0]], m[A[1]], m[B[0]], m[B[1]]):
                        crossings += 1
                    worst = min(worst, seg_dist(m[A[0]], m[A[1]], m[B[0]], m[B[1]]))
    out["bar_min_clearance_mm"] = round(worst, 3); out["bar_intervals_refined"] = refined
    need(crossings == 0, f"bars cross ({crossings} frame/pair hits)")
    need(refine_fail == 0, f"bar refinement could not traverse {refine_fail} sub-steps")
    need(worst >= hard["bar_clearance_mm"], f"bar clearance {worst:.2f} < {hard['bar_clearance_mm']}")
    # foot loop
    foot = [p["foot"] for p in fr]
    # self-crossing and radius are judged over the WHOLE loop, swing included (user)
    zthr = math.inf
    inb = [True] * n
    seg = [inb[i] and inb[(i + 1) % n] for i in range(n)]
    nx = 0
    for i in range(n):
        if not seg[i]:
            continue
        for j in range(i + 2, n):
            if i == 0 and j == n - 1 or not seg[j]:
                continue
            if crosses(foot[i], foot[(i + 1) % n], foot[j], foot[(j + 1) % n]):
                nx += 1
    need(nx == 0, f"foot loop crosses itself ({nx})")
    def radius(a, b_, c):
        ab, bc, ca = math.dist(a, b_), math.dist(b_, c), math.dist(c, a)
        if ab < 1e-6 or bc < 1e-6:
            return math.inf
        area2 = abs(ccw(a, b_, c))
        if area2 < 1e-12:   # collinear: a straight run, or a cusp if the foot doubles back
            back = (b_[0] - a[0]) * (c[0] - b_[0]) + (b_[1] - a[1]) * (c[1] - b_[1]) < 0
            return 0.0 if back else math.inf
        return ab * bc * ca / (2 * area2)
    rr = [radius(foot[i - 1], foot[i], foot[(i + 1) % n]) if inb[i] else math.inf for i in range(n)]
    rmin = min(rr)
    # refine every local minimum below 2.5x the limit: 2 steps either side, 8x finer
    lim = hard["radius_min_mm"]; rad_fail = 0
    for i in range(n):
        if not (rr[i] <= rr[i - 1] and rr[i] <= rr[(i + 1) % n] and rr[i] < 2.5 * lim):
            continue
        th0, bb, ff = states[(i - 2) % n]
        th0 = 2 * math.pi * (i - 2) / n
        pts = [full_pose(P, th0, bb, ff)["foot"]]
        for k in range(1, 33):
            t0, t1 = th0 + 2 * math.pi / n * (k - 1) / 8, th0 + 2 * math.pi / n * k / 8
            r = step(P, t0, t1, bb, ff)
            if not r:
                rad_fail += 1
                break
            bb, ff = r
            pts.append(full_pose(P, t1, bb, ff)["foot"])
        for k in range(1, len(pts) - 1):
            if pts[k][1] < zthr:
                rmin = min(rmin, radius(pts[k - 1], pts[k], pts[k + 1]))
    need(rad_fail == 0, f"radius refinement could not traverse {rad_fail} sub-steps")
    out["min_radius_mm"] = round(rmin, 3)
    need(rmin >= hard["radius_min_mm"], f"min radius {rmin:.2f} < {hard['radius_min_mm']}")
    zs = [q[1] for q in foot]; xs = [q[0] for q in foot]
    zmin = min(zs); lift = max(zs) - zmin
    out["lift_mm"] = round(lift, 3)
    need(lift >= hard["lift_min_mm"], f"lift {lift:.2f} < {hard['lift_min_mm']}")
    # path metrics (stance = within FLAT_TOL of the lowest point)
    ft = target["FLAT_TOL"]
    stc = [z < zmin + ft for z in zs]
    out["duty"] = round(sum(stc) / n, 4)
    out["contacts"] = sum(1 for i in range(n) if stc[i] and not stc[i - 1]) or 1
    out["reach_mm"] = round(-zmin, 3)
    # longest continuous stance run (cyclic) by horizontal extent; touchdown = its first frame in time
    runs, cur = [], []
    k0 = next((i for i in range(n) if not stc[i]), None)
    order = list(range(n)) if k0 is None else [(k0 + i) % n for i in range(n)]
    for i in order:
        if stc[i]:
            cur.append(i)
        elif cur:
            runs.append(cur); cur = []
    if cur:
        runs.append(cur)
    best = max(runs, key=lambda r: max(xs[i] for i in r) - min(xs[i] for i in r))
    out["stride_in_band_mm"] = round(max(xs[i] for i in best) - min(xs[i] for i in best), 3)
    if "stride_min_mm" in hard:
        need(out["stride_in_band_mm"] >= hard["stride_min_mm"],
             f"distance in band {out['stride_in_band_mm']:.2f} < {hard['stride_min_mm']}")
    dxm = sum(xs[(i + 1) % n] - xs[i - 1] for i in best)
    direction = 1 if dxm < 0 else -1          # +1 anticlockwise: the stance foot moves backwards
    td = best[0] if direction > 0 else best[-1]
    out["dir"] = direction
    out["touchdown_mm"] = round(zs[td] - zmin, 3)
    return dict(fails=fails, **out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("index", nargs="?", type=int, default=0)
    ap.add_argument("--n", type=int, default=720)
    ap.add_argument("--results", default=os.path.join(HERE, "results.json"))
    a = ap.parse_args()
    data = json.load(open(a.results))
    target = data["meta"]["target"]
    entry = data["results"][a.index]
    r = check(entry, target, a.n)
    print(json.dumps(dict(name=entry["name"], frames=a.n, **r), indent=1))
    print("ALL HARD RULES HOLD" if not r["fails"] else "FAILED")
    sys.exit(0 if not r["fails"] else 1)


if __name__ == "__main__":
    main()
