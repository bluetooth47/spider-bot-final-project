# ABDOMEN (review only): lid fit in the bowl, dovetail rail play, bay size, rim and slot walls, symmetry.
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
bowl = load_stl(R + "mesh/A__Abdomen_Bowl.stl"); lid = load_stl(R + "mesh/A__Abdomen_Lid.stl"); hg = load_stl(R + "mesh/A__Abdomen_Hourglass.stl")
hb = load_stl(R + "mesh/A__HalfB.stl"); ha = load_stl(R + "mesh/A__HalfA_placed.stl")
mdb = MeshDist(bowl, 0.3)
print("## lid in the bowl: distance from lid surface samples to the bowl, by lid face direction and height")
P, N = sample(lid, 0.3); P, N = thin(P, N, 0.25); d = mdb.query(P)[0]
side = np.abs(N[:, 2]) < 0.2
for z0, z1, lab in ((0.0, 2.0, "plate edge (z 0..2)"), (2.0, 5.01, "lip (z 2..5)")):
    m = side & (P[:, 2] >= z0) & (P[:, 2] < z1)
    # outward-facing side faces only (away from the lid's centre)
    c = P.mean(0); outw = ((P[:, :2] - c[:2]) * N[:, :2]).sum(1) > 0
    mm = m & outw
    if mm.any(): print(f"   {lab}: outward side faces to the bowl: min {d[mm].min():.3f}, median {np.median(d[mm]):.3f}, max {d[mm].max():.3f}")
up = N[:, 2] > 0.9; print(f"   lid faces looking up: z values {np.unique(np.round(P[up][:,2],2)).tolist()}, distance to the bowl min {d[up].min():.3f} (0 = seated on the recess)")
print(f"   lid extent x {lid[:,:,0].min():.2f}..{lid[:,:,0].max():.2f} y {lid[:,:,1].min():.2f}..{lid[:,:,1].max():.2f} z {lid[:,:,2].min():.2f}..{lid[:,:,2].max():.2f}; bowl bottom z {bowl[:,:,2].min():.2f}")
print("## dovetail rails (on the body halves, x < 0) in the bowl's slots")
for nm, T in (("HalfB", hb), ("HalfA_placed", ha)):
    P, N = sample(T, 0.25); P, N = thin(P, N, 0.2); m = P[:, 0] < -0.05; d = mdb.query(P[m])[0]
    print(f"   {nm} rail surface (x < -0.05, {m.sum()} samples): play to the bowl min {d.min():.3f}, median {np.median(d):.3f}, max {d.max():.3f}; rail z {P[m][:,2].min():.2f}..{P[m][:,2].max():.2f}, y {P[m][:,1].min():.2f}..{P[m][:,1].max():.2f}, x min {P[m][:,0].min():.2f}")
    mr = (np.abs(P[:, 0]) < 0.05) & (P[:, 2] > 1) ; dr = mdb.query(P[mr])[0] if mr.any() else np.array([np.nan]); print(f"      body rear face (x = 0): gap to the bowl front face min {np.nanmin(dr):.3f}")
print("## bay (battery pocket): interior extents by rays from the bay centre")
def ray(o, d_):
    o = np.array(o, float); d_ = np.array(d_, float); T = bowl
    e1 = T[:, 1] - T[:, 0]; e2 = T[:, 2] - T[:, 0]; pv = np.cross(d_, e2); det = (e1 * pv).sum(1); ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0); tv = o - T[:, 0]; u = (tv * pv).sum(1) * inv; qv = np.cross(tv, e1); v = (qv @ d_) * inv; t = (e2 * qv).sum(1) * inv
    h = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6); return np.sort(t[h])
c = [-41.8, 22.75, 12.0]
for lab, dd in (("+x (front)", (1, 0, 0)), ("-x (rear)", (-1, 0, 0)), ("+y", (0, 1, 0)), ("-y", (0, -1, 0)), ("+z (roof)", (0, 0, 1)), ("-z (open bottom)", (0, 0, -1))):
    t = ray(c, dd); print(f"   from the bay centre {c} toward {lab}: surfaces at {np.round(t[:4], 2).tolist()}" + (f" -> wall {t[1]-t[0]:.2f} thick" if len(t) >= 2 else " -> open"))
print("## hourglass on the roof")
P, N = sample(hg, 0.3); d = mdb.query(P)[0]; print(f"   hourglass to the bowl: min {d.min():.3f}; its underside sits on the roof; top stands {np.max(d):.2f} proud (plate thickness); a pocket would show the bowl surface above the plate's underside: none found if min is 0")
print("## bowl symmetry about y = 22.75 and bottom rim")
P, N = sample(bowl, 0.4); P = thin(P, cell=0.35); Pm = P * [1, -1, 1] + [0, 45.5, 0]; d = mdb.query(Pm)[0]
print(f"   mirrored bowl samples to the bowl: max {d.max():.3f} (0 = symmetric); worst at {np.round(P[d.argmax()], 2).tolist()}")
low = bowl[(bowl[:, :, 2].max(1) < 0.01)]; print(f"   bowl faces on z = 0 (what it stands on, and what the print file has on the bed): {tri_normals(low)[1].sum():.1f} mm2")
