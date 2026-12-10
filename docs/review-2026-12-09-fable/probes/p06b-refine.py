# Leg-against-leg: aggregate the coarse 120 x 120 sweeps and refine the closest pose pairs of every part pair with
# exact sample-to-triangle distances (0.15 mm samples) and a winding-number penetration test.
# usage: python p06b_refine.py <pair 12|23|13|14> [topn]
import sys, glob; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
pair = sys.argv[1]; TOPN = int(sys.argv[2]) if len(sys.argv) > 2 else 3
fs = sorted(glob.glob(R + f"out/legleg_{pair}_*.npz"), key=lambda f: int(f.split("_")[-1][:-4]))
Z = [np.load(f, allow_pickle=True) for f in fs]; NA = [str(x) for x in Z[0]["NA"]]; NB = [str(x) for x in Z[0]["NB"]]
D = np.concatenate([z["D"] for z in Z], axis=0); print("pose pairs covered:", D.shape, "rows i0..", [int(z["i0"]) for z in Z])
if pair == "23":      # only j >= i was computed; mirror the table (and swap the part roles)
    for i in range(120):
        for j in range(i):
            D[i, j] = D[j, i].T
CFG = {"12": (("EndLegs", False), ("MidLegs", False)), "23": (("MidLegs", False), ("MidLegs", True)), "13": (("EndLegs", False), ("MidLegs", True)), "14": (("EndLegs", False), ("EndLegs", True))}[pair]
FRS = frames(); XM = 92.25
print("global minimum (coarse, 0.4 mm clouds): %.3f" % D.min())
tot = D.min(axis=(2, 3)); i, j = np.unravel_index(tot.argmin(), tot.shape); print("   at poses", i, j)
print("fraction of pose pairs with anything within 2.0: %.4f, within 1.0: %.4f, within 0.5: %.5f" % ((tot < 2).mean(), (tot < 1).mean(), (tot < 0.5).mean()))
# as-saved poses: legs 1, 2 at pose 0; legs 3, 4 at pose 30 (mirrored)
saved = {"12": (0, 0), "23": (0, 30), "13": (0, 30), "14": (0, 30)}[pair]; print("saved pose pair", saved, "coarse min %.3f" % tot[saved])
meshes = {}
def part_mesh(tag, p):
    k = "L__E_Horn" if p == "E" else f"L__{p}_{tag}_Shape"
    if k not in meshes:
        T = load_stl(R + "mesh/" + k + ".stl"); meshes[k] = (T, MeshDist(T, 0.25), thin(sample(T, 0.15)[0], cell=0.12))
    return meshes[k]
def world_xf(cfg, p, i):
    return xf(FRS[cfg[0]][i], p)
rows = []
for x, ka in enumerate(NA):
    for y, kb in enumerate(NB):
        M = D[:, :, x, y]
        if not np.isfinite(M).any(): continue
        mn = float(M.min())
        if mn > 5.0: continue
        order = np.argsort(M, axis=None)[:TOPN]; cands = [np.unravel_index(o, M.shape) for o in order]
        best = None
        if ka in "DGBFE" and kb in "DGBFE":
            for (i, j) in cands:
                Ta, mda, Pa = part_mesh(CFG[0][0], ka); Tb, mdb, Pb = part_mesh(CFG[1][0], kb)
                Xa, Xb = world_xf(CFG[0], ka, i), world_xf(CFG[1], kb, j)
                def wa(P): 
                    W = to_world(P, Xa); return W * [-1, 1, 1] + [XM, 0, 0] if CFG[0][1] else W
                def wb(P):
                    W = to_world(P, Xb); return W * [-1, 1, 1] + [XM, 0, 0] if CFG[1][1] else W
                def la(W):
                    return to_local(W * [-1, 1, 1] + [XM, 0, 0] if CFG[0][1] else W, Xa)
                def lb(W):
                    return to_local(W * [-1, 1, 1] + [XM, 0, 0] if CFG[1][1] else W, Xb)
                Wa, Wb = wa(Pa), wb(Pb)
                # a mirrored mesh has flipped normals: use unsigned distance, and the winding number's magnitude
                d1, c1, _ = mdb.query(lb(Wa), upper=8.0); d2, c2, _ = mda.query(la(Wb), upper=8.0)
                k1, k2 = int(np.argmin(d1)), int(np.argmin(d2)); d = min(float(d1[k1]), float(d2[k2])); at = Wa[k1] if d1[k1] <= d2[k2] else Wb[k2]
                near = d1 < 0.6; pen = 0
                if near.any(): pen = int((np.abs(winding(lb(Wa)[near], Tb)) > 0.5).sum())
                near2 = d2 < 0.6
                if near2.any(): pen += int((np.abs(winding(la(Wb)[near2], Ta)) > 0.5).sum())
                if best is None or d < best[0] or pen > best[4]: best = (d, int(i), int(j), np.round(at, 2).tolist(), pen)
        rows.append((mn, ka, kb, [(int(a), int(b), round(float(M[a, b]), 3)) for a, b in cands], best))
rows.sort(key=lambda r: (r[4][0] if r[4] else r[0]))
print("== closest part pairs, any timing (leg A part - leg B part): coarse min; exact refine (dist, poseA, poseB, where, penetrating samples)")
for mn, ka, kb, cands, best in rows:
    print(f"   {ka:6s}-{kb:6s} coarse {mn:.3f} at {cands[0][:2]}" + (f" | exact {best[0]:.3f} at poses ({best[1]},{best[2]}) at {best[3]} pen {best[4]}" if best else " | (fastener dummy: cloud distance)"))
json.dump([(r[0], r[1], r[2], r[3], r[4]) for r in rows], open(R + f"out/legleg_{pair}_summary.json", "w"))
