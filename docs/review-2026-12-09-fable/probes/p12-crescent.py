# Knee crescents on B (joint 6) and F (joint 7) against D's real swing (frames-from-cad.json), all 120 poses.
# Crescent = the fork part's material inside the gap layer between its two cheeks (where D runs).
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
FRS = frames()
def ang(a): return math.degrees(math.atan2(a[1], a[0]))
def wrap(a): return (a + 180) % 360 - 180
for tag in ("EndLegs", "MidLegs"):
    FR = FRS[tag]; lo, hi = {"EndLegs": (12.7, 17.3), "MidLegs": (27.7, 32.3)}[tag]; c = (lo + hi) / 2
    TD = load_stl(R + f"mesh/L__D_{tag}_Shape.stl"); PD = thin(sample(TD, 0.2)[0], cell=0.16)
    Dlen = {"EndLegs": 25.0, "MidLegs": 24.0}[tag]
    for fork, (ja, jb, jd) in (("B", ("6", "8", "7")), ("F", ("7", "9", "6"))):
        T = load_stl(R + f"mesh/L__{fork}_{tag}_Shape.stl")
        # triangles of the fork lying strictly inside the gap layer and outside the knuckle radius
        V = T.reshape(-1, 3); r = np.hypot(V[:, 0], V[:, 2]).reshape(-1, 3)
        # inside the gap layer, not lying on a cheek's gap-facing plane, and beyond D's knuckle radius
        ingap = (T[:, :, 1].min(1) > lo - 1e-3) & (T[:, :, 1].max(1) < hi + 1e-3) & (r.max(1) < 12) & (r.min(1) > 4.6) & ~((np.ptp(T[:, :, 1], axis=1) < 1e-6) & ((np.abs(T[:, 0, 1] - lo) < 1e-3) | (np.abs(T[:, 0, 1] - hi) < 1e-3)))
        Tc = T[ingap]; Vc = Tc.reshape(-1, 3); rc = np.hypot(Vc[:, 0], Vc[:, 2]); ac = np.degrees(np.arctan2(Vc[:, 2], Vc[:, 0]))
        mid = np.abs(Vc[:, 1] - c) < 1.0
        # angular extent: unwrap around the crescent's mean direction
        a0 = math.degrees(math.atan2(np.sin(np.radians(ac)).mean(), np.cos(np.radians(ac)).mean())); rel = wrap(ac - a0)
        print(f"== {fork}_{tag}: crescent web in the gap layer y {lo}..{hi}: {len(Tc)} facets, r {rc.min():.3f}..{rc.max():.3f}, angles {a0+rel.min():.1f}..{a0+rel.max():.1f} (centre {a0+(rel.min()+rel.max())/2:.1f}, span {rel.max()-rel.min():.1f}); y extent {Vc[:,1].min():.3f}..{Vc[:,1].max():.3f}")
        rr = rc[(rc > 4.85)]; aa = wrap(ac[rc > 4.85] - a0)
        print(f"   material beyond r 4.85: angles {a0+aa.min():.1f}..{a0+aa.max():.1f}; outer radius max {rc.max():.3f}")
        # D's swing in this part's frame (0 = toward jb, + toward +z), from the frames
        sw = [wrap(ang((f[jd][0] - f[ja][0], f[jd][1] - f[ja][1])) - ang((f[jb][0] - f[ja][0], f[jb][1] - f[ja][1]))) for f in FR]
        print(f"   D swing in the {fork} frame: {min(sw):+.2f} .. {max(sw):+.2f} deg (poses {sw.index(min(sw))}, {sw.index(max(sw))})")
        # angular margin between the crescent's r > 4.85 material and D's edge at that radius
        md = MeshDist(Tc, 0.15)
        res = []
        for i, f in enumerate(FR):
            XD = xf(f, "D"); XF = xf(f, fork)
            Q = to_local(to_world(PD, XD), XF)
            # D's local frame: origin at joint 6, +x to 7. Distance of each D point from this fork's knee axis (local origin)
            rq = np.hypot(Q[:, 0], Q[:, 2])
            d, cp, fi = md.query(Q, upper=12.0)
            j = np.argmin(d)
            bar = rq > 4.6                                    # D's bar beyond its own r 4.5 knuckle
            jb_ = np.where(bar, d, 9e9).argmin()
            res.append((float(d[j]), float(d[jb_]), i, Q[j].tolist(), Q[jb_].tolist(), float(rq[j])))
        dm = min(res, key=lambda x: x[0]); db = min(res, key=lambda x: x[1])
        print(f"   D (whole part) to the crescent web: min {dm[0]:.3f} at pose {dm[2]} (D point at r {dm[5]:.2f} from the knee axis, part-frame {np.round(dm[3],2).tolist()})")
        print(f"   D's bar (r > 4.6 from the knee axis) to the crescent web: min {db[1]:.3f} at pose {db[2]} (part-frame {np.round(db[4],2).tolist()})")
        # whole fork part vs D in-plane (already in the same-leg sweep); here: D vs fork material OUTSIDE the gap layer in the radial sense is the lap (0.3)
