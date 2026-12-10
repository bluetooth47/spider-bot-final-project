# Printability of each print file in its exported orientation: bed contact, height, flat ceilings (bridges) as
# connected patches with their span, steep overhangs, and places where the part starts in mid-air.
import sys, os, glob; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
PR = "/home/null/Projects/spider-bot/print/"
for f in sorted(glob.glob(PR + "*.stl")):
    name = os.path.basename(f)[:-4]; T = load_stl(f); n, a = tri_normals(T)
    V = T.reshape(-1, 3); key = np.round(V / 1e-4).astype(np.int64); uniq, inv = np.unique(key, axis=0, return_inverse=True); F = inv.reshape(-1, 3)
    Z = np.zeros(len(uniq)); Z[inv] = V[:, 2]
    zmin, zmax = V[:, 2].min(), V[:, 2].max()
    onbed = T[:, :, 2].max(1) < zmin + 0.01; bed = a[onbed].sum()
    ceil_ = (n[:, 2] < -0.985) & ~onbed; steep = (n[:, 2] < -math.cos(math.radians(45))) & ~onbed & ~ceil_
    mild = (n[:, 2] < -math.cos(math.radians(60))) & ~onbed & ~ceil_ & ~steep
    print(f"== {name}: height {zmax - zmin:.2f}, bed contact {bed:.1f} mm2, flat ceilings {a[ceil_].sum():.1f}, overhang 45-80 deg from vertical {a[steep].sum():.1f}, 30-45 deg {a[mild].sum():.1f} mm2")
    # connected patches of flat ceiling
    idx = np.nonzero(ceil_)[0]
    if len(idx):
        loc = {v: i for i, v in enumerate(np.unique(F[idx]))}; Fi = np.vectorize(loc.get)(F[idx])
        r = np.concatenate([Fi[:, 0], Fi[:, 1]]); c = np.concatenate([Fi[:, 1], Fi[:, 2]])
        nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(len(loc), len(loc))), directed=False)
        fl = lab[Fi[:, 0]]; rows = []
        for k in range(nc):
            m = fl == k; ar = a[idx][m].sum()
            if ar < 1.0: continue
            P = T[idx][m].reshape(-1, 3); ext = P.max(0) - P.min(0)
            # span = the smaller in-plane extent of the patch (principal axes)
            q = P[:, :2] - P[:, :2].mean(0); w, E = np.linalg.eigh(q.T @ q); pr = q @ E; span = sorted(pr.max(0) - pr.min(0))
            rows.append((ar, P[:, 2].mean(), span[0], span[1]))
        for ar, z, s0, s1 in sorted(rows, reverse=True)[:8]: print(f"     ceiling patch {ar:7.1f} mm2 at z {z:6.2f}: {s0:.1f} x {s1:.1f} (bridge span about {s0:.1f})")
    # mid-air starts: vertices lower than all their neighbours and off the bed
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); nbmin = np.full(len(uniq), np.inf)
    np.minimum.at(nbmin, E[:, 0], Z[E[:, 1]]); np.minimum.at(nbmin, E[:, 1], Z[E[:, 0]])
    isl = (Z < nbmin - 1e-6) & (Z > zmin + 0.05)
    # merge nearby minima
    pts = uniq[isl] * 1e-4
    print(f"     mid-air starts (local low points off the bed): {int(isl.sum())}" + (": " + ", ".join(f"z {p[2]:.2f} at ({p[0]:.1f},{p[1]:.1f})" for p in pts[np.argsort(pts[:, 2])][:8]) if isl.any() else ""))
    # lowest-edge overhang check: flat ceiling area whose height above bed is small (cheap supports) vs high
