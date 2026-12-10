# Same-leg sweep on the CAD-solved motion: every pose, every part pair (D,G,B,F,E) plus fastener dummies.
# Distances: samples of one part (0.2 mm) against the exact triangle mesh of the other, both directions.
# Penetration: signed distance < -0.03 confirmed by the winding number.
# usage: python p05_sameleg.py <tag> <pose0> <pose1> <out.jsonl>
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib import *
import itertools, time
tag, i0, i1, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
FR = frames()[tag]; PS = PartSet(tag)
FORK = {"EndLegs": (8.7, 21.3), "MidLegs": (23.7, 36.3)}[tag]           # fork outer faces at joints 6, 7 (depth)
PAD89 = {"EndLegs": (20.85, 29.75), "MidLegs": (40.85, 49.75)}[tag]     # B/F pad inner face, G outer face at the hole
def stepped(y_face, sign, washer=0.6, r_w=3.0, r_h=2.25, h_h=2.5):
    """washer (incl. 0.1 of sleeve stand-off) then head/nut, growing from y_face in direction sign."""
    a = cyl_cloud([0, y_face if sign > 0 else y_face - washer, 0], [0, 1, 0], r_w, washer)
    b = cyl_cloud([0, y_face + washer if sign > 0 else y_face - washer - h_h, 0], [0, 1, 0], r_h, h_h)
    return np.concatenate([a, b])
NUT = dict(r_h=2.89, h_h=2.2)   # nut 5.0 AF (5.77 across corners) x 2.0 + 0.2 of screw tip
HEAD = dict(r_h=2.25, h_h=2.5)  # cap head 4.5 x 2.5 (a button head is lower: 1.5)
FAST = {  # name: (joint, cloud at the joint axis, parts it belongs to)
    "K6in": ("6", stepped(FORK[0], -1, **HEAD), "BD"), "K6out": ("6", stepped(FORK[1], +1, **NUT), "BD"),
    "K7in": ("7", stepped(FORK[0], -1, **HEAD), "FD"), "K7out": ("7", stepped(FORK[1], +1, **NUT), "FD"),
    "K8in": ("8", stepped(PAD89[0], -1, **HEAD), "BG"), "K8out": ("8", stepped(PAD89[1], +1, **NUT), "BG"),
    "K9in": ("9", stepped(PAD89[0], -1, **HEAD), "FG"), "K9out": ("9", stepped(PAD89[1], +1, **NUT), "FG"),
    "K4out": ("4", stepped(11.5, +1, washer=0.7, **HEAD), "FE"),         # sleeve 4.5 stands 0.2 proud of F
    "K2out": ("2", stepped(6.25, +1, washer=0.7, **HEAD), "B"),
    "K1": ("1", cyl_cloud([0, 4.5, 0], [0, 1, 0], 2.0, 1.5), "E"),        # the servo's own screw head on the horn cap
}
PAIRS = list(itertools.combinations("DGBFE", 2))
out = open(outp, "a")
for i in range(i0, i1):
    f = FR[i]; X = {p: xf(f, p) for p in "DGBFE"}; t0 = time.time()
    W = {p: to_world(PS.P[p], X[p]) for p in "DGBFE"}
    bb = {p: (W[p].min(0), W[p].max(0)) for p in "DGBFE"}
    for a, b in PAIRS:
        best = None; pen = 0; pen_depth = 0.0; inpl = (9e9, None)
        for s, o in ((a, b), (b, a)):
            Q = W[s]; m = np.all((Q > bb[o][0] - 8) & (Q < bb[o][1] + 8), axis=1)
            if not m.any(): continue
            Qw = Q[m]; Ql = to_local(Qw, X[o])
            d, cp, fi = PS.md[o].query(Ql, signed=True, upper=8.0)
            ok = np.isfinite(d)
            if not ok.any(): continue
            j = np.abs(np.where(ok, d, 9e9)).argmin()
            if best is None or abs(d[j]) < best[0]: best = (abs(float(d[j])), Qw[j].tolist(), s)
            neg = ok & (d < -0.03)
            if neg.any():
                w = winding(Ql[neg], PS.T[o]); inside = w > 0.5
                if inside.any(): pen += int(inside.sum()); pen_depth = max(pen_depth, float(-d[neg][inside].min()))
            # in-plane clearance: closest-point vector mostly across the depth axis excluded
            v = Ql - cp; dy = np.abs(v[:, 1]); ad = np.abs(d)
            ip = ok & (ad > 1e-9) & (dy < 0.7 * ad)
            if ip.any():
                jj = np.where(ip, ad, 9e9).argmin()
                if ad[jj] < inpl[0]: inpl = (float(ad[jj]), Qw[jj].tolist())
        r = dict(tag=tag, pose=i, pair=a + "-" + b, d=best[0] if best else None, at=best[1] if best else None, pen=pen, pen_depth=pen_depth, inplane=inpl[0] if inpl[1] else None, inplane_at=inpl[1])
        out.write(json.dumps(r) + "\n")
    for kn, (jn, cloud, own) in FAST.items():
        Kw = cloud + np.array([f[jn][0], 55.0, f[jn][1]])
        for p in "DGBFE":
            if p in own: continue
            if np.any(Kw.min(0) > bb[p][1] + 20) or np.any(Kw.max(0) < bb[p][0] - 20): continue
            Ql = to_local(Kw, X[p]); d, cp, fi = PS.md[p].query(Ql, signed=True, upper=20.0)
            ok = np.isfinite(d)
            if not ok.any(): continue
            j = np.where(ok, d, 9e9).argmin(); dm = float(d[j]); pen = 0
            if dm < 0:
                w = winding(Ql[ok & (d < 0)], PS.T[p]); pen = int((w > 0.5).sum())
                if pen == 0: dm = abs(dm)
            out.write(json.dumps(dict(tag=tag, pose=i, pair=kn + "-" + p, d=dm, at=Kw[j].tolist(), pen=pen)) + "\n")
    # fastener against fastener (different joints)
    names = list(FAST)
    for x in range(len(names)):
        for y in range(x + 1, len(names)):
            a, b = names[x], names[y]
            if FAST[a][0] == FAST[b][0]: continue
            A = FAST[a][1] + np.array([f[FAST[a][0]][0], 55.0, f[FAST[a][0]][1]]); B = FAST[b][1] + np.array([f[FAST[b][0]][0], 55.0, f[FAST[b][0]][1]])
            if np.any(A.min(0) > B.max(0) + 6) or np.any(A.max(0) < B.min(0) - 6): continue
            d = cKDTree(B).query(A)[0].min()
            out.write(json.dumps(dict(tag=tag, pose=i, pair=a + "-" + b, d=float(d), at=None, pen=0)) + "\n")
    out.flush(); print(tag, i, "%.1fs" % (time.time() - t0), flush=True)
