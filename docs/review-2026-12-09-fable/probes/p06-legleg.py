# Leg against leg at ANY relative timing: all 120 x 120 pose pairs of two neighbouring legs (side B), every part pair,
# horns and fastener dummies included. Coarse pass on 0.4 mm point clouds with per-part bounding-box pruning.
# usage: python p06_legleg.py <pair: 12 | 23 | 13 | 14> <i0> <i1> <out.npz>
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
import time, pickle
pair, i0, i1, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
H = 0.4; XM = 92.25           # mirror plane x = 46.125 (legs 3, 4 are legs 2, 1 mirrored)
FRS = frames()
def fasteners(tag):
    FORK = {"EndLegs": (8.7, 21.3), "MidLegs": (23.7, 36.3)}[tag]; PAD89 = {"EndLegs": (20.85, 29.75), "MidLegs": (40.85, 49.75)}[tag]
    def stepped(y_face, sign, washer=0.6, r_w=3.0, r_h=2.25, h_h=2.5):
        a = cyl_cloud([0, y_face if sign > 0 else y_face - washer, 0], [0, 1, 0], r_w, washer, h=H)
        b = cyl_cloud([0, y_face + washer if sign > 0 else y_face - washer - h_h, 0], [0, 1, 0], r_h, h_h, h=H)
        return np.concatenate([a, b])
    NUT = dict(r_h=2.89, h_h=2.2); HEAD = dict(r_h=2.25, h_h=2.5)
    return {"K6in": ("6", stepped(FORK[0], -1, **HEAD)), "K6out": ("6", stepped(FORK[1], +1, **NUT)),
            "K7in": ("7", stepped(FORK[0], -1, **HEAD)), "K7out": ("7", stepped(FORK[1], +1, **NUT)),
            "K8in": ("8", stepped(PAD89[0], -1, **HEAD)), "K8out": ("8", stepped(PAD89[1], +1, **NUT)),
            "K9in": ("9", stepped(PAD89[0], -1, **HEAD)), "K9out": ("9", stepped(PAD89[1], +1, **NUT)),
            "K4out": ("4", stepped(11.5, +1, washer=0.7, **HEAD)), "K2out": ("2", stepped(6.25, +1, washer=0.7, **HEAD)),
            "K1": ("1", cyl_cloud([0, 4.5, 0], [0, 1, 0], 2.0, 1.5, h=H))}
class Leg:
    def __init__(self, tag, mirror):
        self.tag, self.mirror = tag, mirror; self.loc = {}
        for p in "DGBFE":
            k = "L__E_Horn" if p == "E" else f"L__{p}_{tag}_Shape"
            self.loc[p] = thin(sample(load_stl(R + "mesh/" + k + ".stl"), H)[0], cell=H * 0.8)
        self.fast = fasteners(tag); self.names = list("DGBFE") + list(self.fast)
    def world(self, i):
        f = FRS[self.tag][i]; W = {}
        for p in "DGBFE": W[p] = to_world(self.loc[p], xf(f, p))
        for kn, (jn, c) in self.fast.items(): W[kn] = c + np.array([f[jn][0], 55.0, f[jn][1]])
        if self.mirror:
            for k in W: W[k] = W[k] * [-1, 1, 1] + [XM, 0, 0]
        return W
CFG = {"12": (("EndLegs", False), ("MidLegs", False)), "23": (("MidLegs", False), ("MidLegs", True)),
       "13": (("EndLegs", False), ("MidLegs", True)), "14": (("EndLegs", False), ("EndLegs", True))}[pair]
LA, LB = Leg(*CFG[0]), Leg(*CFG[1])
t0 = time.time()
WB = [LB.world(j) for j in range(120)]
BB = [{k: (w.min(0), w.max(0)) for k, w in W.items()} for W in WB]
TR = {}
def tree(j, k):
    if (j, k) not in TR: TR[(j, k)] = cKDTree(WB[j][k])
    return TR[(j, k)]
NA, NB = LA.names, LB.names
LIM = 6.0
D = np.full((i1 - i0, 120, len(NA), len(NB)), np.inf, dtype=np.float32)     # min distance per pose pair and part pair (inf = more than LIM apart)
for i in range(i0, i1):
    WA = LA.world(i); ba = {k: (w.min(0), w.max(0)) for k, w in WA.items()}
    for j in range(120):
        if pair == "23" and j < i: continue                                 # symmetric: d(L2_i, L3_j) = d(L2_j, L3_i)
        for x, ka in enumerate(NA):
            for y, kb in enumerate(NB):
                lo = np.maximum(ba[ka][0], BB[j][kb][0]); hi = np.minimum(ba[ka][1], BB[j][kb][1])
                if np.any(lo - hi > LIM): continue
                Q = WA[ka]; m = np.all((Q > BB[j][kb][0] - LIM) & (Q < BB[j][kb][1] + LIM), axis=1)
                if not m.any(): continue
                d = tree(j, kb).query(Q[m], distance_upper_bound=LIM)[0].min()
                D[i - i0, j, x, y] = d
    print(pair, i, "%.0fs" % (time.time() - t0), "min so far %.3f" % D[: i - i0 + 1].min(), flush=True)
np.savez_compressed(outp, D=D, NA=np.array(NA), NB=np.array(NB), i0=i0, i1=i1)
