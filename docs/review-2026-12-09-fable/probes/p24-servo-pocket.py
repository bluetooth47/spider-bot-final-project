# Servo in its body pocket: clearance from each servo face (by direction) to the body half, as modelled.
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
hb = load_stl(R + "mesh/A__HalfB.stl"); md = MeshDist(hb, 0.3)
print("HalfB extents", np.round(hb.reshape(-1, 3).min(0), 3).tolist(), np.round(hb.reshape(-1, 3).max(0), 3).tolist())
for k in (1, 2, 3, 4):
    T = load_stl(R + f"mesh/A__ServoB{k}.stl"); P, N = sample(T, 0.3); P, N = thin(P, N, 0.25)
    inside = P[:, 1] < 45.5 + 1e-6
    d = md.query(P[inside])[0]; Pn, Nn = P[inside], N[inside]
    print(f"== ServoB{k}: extents {np.round(T.reshape(-1,3).min(0),3).tolist()} .. {np.round(T.reshape(-1,3).max(0),3).tolist()}; samples within the body's depth (y <= 45.5): {inside.sum()}")
    for lab, ax, sg in (("-x side", 0, -1), ("+x side", 0, 1), ("back (-y)", 1, -1), ("flange front (+y)", 1, 1), ("bottom (-z)", 2, -1), ("top (+z)", 2, 1)):
        m = Nn[:, ax] * sg > 0.9
        if not m.any(): continue
        dd = d[m]; print(f"   {lab:18s}: {m.sum():6d} samples, clearance min {dd.min():.3f}, median {np.median(dd):.3f}, max {dd.max():.3f}; share touching (< 0.02): {(dd < 0.02).mean():.2f}; share under 0.15: {(dd < 0.15).mean():.2f}")
    if k == 1:
        # where exactly does it touch?
        t = d < 0.02; Q = Pn[t]; Nq = Nn[t]
        for lab, ax, sg in (("-x", 0, -1), ("+x", 0, 1), ("-y", 1, -1), ("+y", 1, 1), ("-z", 2, -1), ("+z", 2, 1)):
            m = Nq[:, ax] * sg > 0.9
            if m.any(): print(f"      touching, servo face {lab}: x {Q[m][:,0].min():.2f}..{Q[m][:,0].max():.2f} y {Q[m][:,1].min():.2f}..{Q[m][:,1].max():.2f} z {Q[m][:,2].min():.2f}..{Q[m][:,2].max():.2f}")
