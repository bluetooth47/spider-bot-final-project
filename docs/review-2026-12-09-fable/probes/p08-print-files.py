# Print files vs CAD: volume / area / principal moments (pose-independent), bed contact, closed mesh, and a direct
# surface comparison after reproducing print_export's orientation (also tried mirrored, to catch a wrong hand).
import sys, os, glob; sys.path.insert(0, "/tmp/fable-review")
from rlib import *
PR = "/home/null/Projects/spider-bot/print/"
MAP = {  # stl -> CAD key(s)
    "horn_E": "L__E_Horn", "servo_bar_A": "C__ServoBar_A", "servo_bar_B": "C__ServoBar_B",
    "body_halfA_rail": "C__HalfA_placed", "body_halfB_rail": "C__HalfB",
    "abdomen3_bowl": "C__Abdomen_Bowl", "abdomen3_lid": "C__Abdomen_Lid", "abdomen3_hourglass": "C__Abdomen_Hourglass",
}
for p in "DBFG":
    for tag in ("EndLegs", "MidLegs"):
        for mir in ("", "_Mirror"):
            MAP[f"leg_{p}_{tag}{mir}"] = f"L__{p}_{tag}{mir}_Shape"
ROT = {"low": np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float), "high": np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float), "asis": np.eye(3)}
stls = sorted(glob.glob(PR + "*.stl")); seen = set()
print("files in print/:", len(stls))
for f in stls:
    name = os.path.basename(f)[:-4]; T = load_stl(f); seen.add(name)
    V = T.reshape(-1, 3); lo, hi = V.min(0), V.max(0); n, a = tri_normals(T)
    vol, c, mom = mesh_inertia(T); es = edge_stats(T); comps = components(T)
    zmin = lo[2]; bed = float(a[(T[:, :, 2].max(1) < zmin + 0.01)].sum())
    # overhang: downward faces steeper than 45 deg from vertical, not on the bed
    down = (n[:, 2] < -math.cos(math.radians(45))) & (T[:, :, 2].max(1) > zmin + 0.01)
    over = float(a[down].sum()); flat_down = float(a[(n[:, 2] < -0.99) & (T[:, :, 2].max(1) > zmin + 0.01)].sum())
    print(f"== {name}: {len(T)} facets, size {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f}, zmin {zmin:.4f}, xy centre ({(lo[0]+hi[0])/2:.2f},{(lo[1]+hi[1])/2:.2f})")
    print(f"   closed: open edges {es['open_edges']}, non-manifold {es['nonmanifold_edges']}, flipped {es['dup_directed']}, degenerate {es['degenerate']}, components {comps}; volume {vol:.2f}, area {mesh_area(T):.2f}")
    print(f"   bed contact {bed:.1f} mm2; overhang (>45 deg, off the bed) {over:.1f} mm2, of which flat ceilings {flat_down:.1f} mm2")
    key = MAP.get(name)
    if not key: print("   NO CAD COUNTERPART KNOWN"); continue
    C = load_stl(R + "mesh/" + key + ".stl"); cv, cc, cm = mesh_inertia(C)
    dv = 100 * (vol - cv) / cv; dm = np.abs(mom - cm).max() / cm.max() * 100
    print(f"   vs CAD {key[3:]}: volume {cv:.2f} ({dv:+.3f}%), area {mesh_area(C):.2f} ({100*(mesh_area(T)-mesh_area(C))/mesh_area(C):+.3f}%), principal moments differ {dm:.4f}%")
    best = None
    for on, Rm in ROT.items():
        for mir in (False, True):
            Cv = C.reshape(-1, 3) * ([1, 1, -1] if mir else [1, 1, 1]); Cr = Cv @ Rm.T
            # print_export centres by optimalBoundingBox; match by centroid instead (pose-independent), then compare
            Cr = Cr - (mesh_centroid(C) * ([1, 1, -1] if mir else [1, 1, 1])) @ Rm.T + c
            Ct = Cr.reshape(-1, 3, 3)
            if mir: Ct = Ct[:, ::-1]
            P = thin(sample(T, 0.5)[0], cell=0.5)
            d = MeshDist(Ct, 0.3).query(P, k=12)[0].max()
            if best is None or d < best[0]: best = (d, on, mir, Ct)
    d, on, mir, Ct = best
    P2 = thin(sample(Ct, 0.5)[0], cell=0.5); d2 = MeshDist(T, 0.3).query(P2, k=12)[0].max()
    print(f"   best orientation: '{on}'{' MIRRORED (wrong hand!)' if mir else ''}: max surface deviation STL->CAD {d:.4f}, CAD->STL {d2:.4f}")
print("## CAD parts expected in print/ but missing:")
for k in sorted(MAP):
    if k not in seen: print("   missing:", k)
print("## not exported at all: Dome (C__Dome)")
