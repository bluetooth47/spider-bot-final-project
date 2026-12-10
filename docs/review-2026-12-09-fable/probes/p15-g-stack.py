# G's thickness around the joint-8 and joint-9 holes (the outer face is the domed nail): what a washer / nut sits on
# and how long the sleeve and screw really need to be. Rays along +y (depth) on rings round each hole.
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
def hits_y(T, x, z):
    """all crossings of the line (x, *, z) with mesh T, sorted y"""
    o = np.array([x, -100.0, z]); d = np.array([0, 1.0, 0])
    e1 = T[:, 1] - T[:, 0]; e2 = T[:, 2] - T[:, 0]; pv = np.cross(d, e2); det = (e1 * pv).sum(1); ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0); tv = o - T[:, 0]; u = (tv * pv).sum(1) * inv; qv = np.cross(tv, e1); v = (qv @ d) * inv; t = (e2 * qv).sum(1) * inv
    h = ok & (u >= 0) & (v >= 0) & (u + v <= 1)
    ys = np.unique(np.round(t[h] - 100.0, 3)); return ys
for tag, L in (("EndLegs", 26.0), ("MidLegs", 27.0)):
    T = load_stl(R + f"mesh/L__G_{tag}_Shape.stl")
    for jn, x0 in (("8", 0.0), ("9", L)):
        print(f"== G_{tag} joint {jn} (hole at x {x0}):")
        for r in (2.1, 2.5, 3.0, 3.5):
            th = []; top = []
            for a in range(0, 360, 10):
                ys = hits_y(T, x0 + r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
                if len(ys) >= 2: th.append(ys[-1] - ys[0]); top.append((ys[-1], a, ys[0], len(ys)))
                else: th.append(float("nan")); top.append((float("nan"), a, float("nan"), len(ys)))
            th = np.array(th); tp = np.array([t[0] for t in top]); lo = np.array([t[2] for t in top])
            print(f"   ring r {r}: lap face y {np.nanmin(lo):.3f}..{np.nanmax(lo):.3f}; outer surface y {np.nanmin(tp):.3f}..{np.nanmax(tp):.3f}; thickness {np.nanmin(th):.3f}..{np.nanmax(th):.3f} (min at {top[int(np.nanargmin(th))][1]} deg, max at {top[int(np.nanargmax(th))][1]} deg); rays missing material {int(np.isnan(th).sum())}")
# same for B and F pads at 8 / 9 and the D, horn boss, for the stack table
for key, pts in (("L__B_EndLegs_Shape", {"2": (-22.627, 22.627), "6": (0, 0), "8": (30, 0)}), ("L__B_MidLegs_Shape", {"2": (-19.799, 19.799), "6": (0, 0), "8": (24, 0)}),
                 ("L__F_EndLegs_Shape", {"4": (-15.556, 15.556), "7": (0, 0), "9": (38, 0)}), ("L__F_MidLegs_Shape", {"4": (-11.314, 11.313), "7": (0, 0), "9": (28, 0)}),
                 ("L__D_EndLegs_Shape", {"6": (0, 0), "7": (25, 0)}), ("L__D_MidLegs_Shape", {"6": (0, 0), "7": (24, 0)}), ("L__E_Horn", {"1": (0, 0), "4": (6.5, 0)})):
    T = load_stl(R + "mesh/" + key + ".stl")
    for jn, (x0, z0) in pts.items():
        segs = set()
        for r in (2.3, 2.9):
            for a in range(0, 360, 15):
                ys = hits_y(T, x0 + r * math.cos(math.radians(a)), z0 + r * math.sin(math.radians(a)))
                segs.add(tuple(np.round(ys, 2)))
        allv = sorted(segs, key=len)
        print(f"{key[3:]:18s} joint {jn}: material along the pin axis at r 2.3 / 2.9 (y crossings): {sorted(set(allv))[:4]}")
