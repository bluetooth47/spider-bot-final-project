# Legs (all four positions on side B, legs 3/4 as mirrors about x = 46.125; side A for the abdomen) against the static
# parts over the full turn: body halves, dome, servo bars, servos, abdomen. Exact sample-to-triangle distances.
# usage: python p07_static.py <leg 1..4> <i0> <i1> <out.jsonl>
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
import time
leg, i0, i1, outp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
tag = "EndLegs" if leg in (1, 4) else "MidLegs"; mirror = leg in (3, 4); XM = 92.25
FR = frames()[tag]; H = 0.25
STAT = {}
for n in ["HalfA_placed", "HalfB", "Dome", "ServoBar_A", "ServoBar_B", "Abdomen_Bowl", "Abdomen_Lid", "Abdomen_Hourglass"] + [f"Servo{s}{k}" for s in "AB" for k in (1, 2, 3, 4)]:
    T = load_stl(R + "mesh/A__" + n + ".stl")
    STAT[n] = (T, MeshDist(T, 0.3))
    if n.startswith("ServoB") and not n.startswith("ServoBar"):
        # the same servo without its output shaft (the horn sits ON the shaft, so that contact is intended)
        Tc = T[T[:, :, 1].max(1) <= 54.5 + 1e-3]; STAT[n + "_case"] = (Tc, MeshDist(Tc, 0.3))
loc = {}
for p in "DGBFE":
    k = "L__E_Horn" if p == "E" else f"L__{p}_{tag}_Shape"
    loc[p] = thin(sample(load_stl(R + "mesh/" + k + ".stl"), H)[0], cell=H * 0.8)
FORK = {"EndLegs": (8.7, 21.3), "MidLegs": (23.7, 36.3)}[tag]; PAD89 = {"EndLegs": (20.85, 29.75), "MidLegs": (40.85, 49.75)}[tag]
def stepped(y_face, sign, washer=0.6, r_w=3.0, r_h=2.25, h_h=2.5):
    a = cyl_cloud([0, y_face if sign > 0 else y_face - washer, 0], [0, 1, 0], r_w, washer, h=H)
    b = cyl_cloud([0, y_face + washer if sign > 0 else y_face - washer - h_h, 0], [0, 1, 0], r_h, h_h, h=H)
    return np.concatenate([a, b])
HEAD = dict(r_h=2.25, h_h=2.5)
FAST = {"K6in": ("6", stepped(FORK[0], -1, **HEAD)), "K7in": ("7", stepped(FORK[0], -1, **HEAD)), "K8in": ("8", stepped(PAD89[0], -1, **HEAD)),
        "K9in": ("9", stepped(PAD89[0], -1, **HEAD)), "K2out": ("2", stepped(6.25, +1, washer=0.7, **HEAD)),
        "J4tip": ("4", cyl_cloud([0, -0.5, 0], [0, 1, 0], 1.25, 0.5, h=0.15))}   # a joint-4 screw 0.5 too long: does its tip reach anything?
out = open(outp, "a"); t0 = time.time()
for i in range(i0, i1):
    f = FR[i]; W = {p: to_world(loc[p], xf(f, p)) for p in "DGBFE"}
    for kn, (jn, c) in FAST.items(): W[kn] = c + np.array([f[jn][0], 55.0, f[jn][1]])
    if mirror:
        for k in W: W[k] = W[k] * [-1, 1, 1] + [XM, 0, 0]
    for side in ("B", "A"):
        if side == "A": W = {k: w * [1, -1, 1] + [0, 45.5, 0] for k, w in W.items()}
        for p, Q in W.items():
            lo, hi = Q.min(0), Q.max(0); MG = 20.0 if p == "E" else 7.0          # measuring range (horn: wide, for the notes' figures)
            for n, (T, md) in STAT.items():
                if side == "A" and not n.startswith("Abdomen"): continue          # everything else is mirror-symmetric (checked in p04)
                if np.any(lo > md.bbmax + MG) or np.any(hi < md.bbmin - MG): continue
                m = np.all((Q > md.bbmin - MG) & (Q < md.bbmax + MG), axis=1)
                if not m.any(): continue
                d, cp, fi = md.query(Q[m], signed=True, upper=MG); ok = np.isfinite(d)
                if not ok.any(): continue
                j = np.abs(np.where(ok, d, 9e9)).argmin(); pen = 0; depth = 0.0
                neg = ok & (d < -0.02)
                if neg.any() and not n.endswith("_case"):
                    w = winding(Q[m][neg], T); ins = w > 0.5; pen = int(ins.sum()); depth = float(-d[neg][ins].min()) if pen else 0.0
                out.write(json.dumps(dict(leg=leg, side=side, pose=i, part=p, stat=n, d=abs(float(d[j])), at=Q[m][j].tolist(), pen=pen, depth=depth)) + "\n")
    out.flush(); print(leg, i, "%.0fs" % (time.time() - t0), flush=True)
