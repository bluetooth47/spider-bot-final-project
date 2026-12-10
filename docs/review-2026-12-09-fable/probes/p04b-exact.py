# Follow-up to p04 where vertex matching was inconclusive: exact surface deviation (sample -> triangle mesh, both ways).
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
meta = json.load(open(R + "out/meta.json")); FR = frames()
def M(k): return load_stl(R + "mesh/" + k + ".stl")
def dev(A, B):
    """max distance from A's samples to mesh B and from B's samples to mesh A"""
    pa = thin(sample(A, 0.3)[0], cell=0.3); pb = thin(sample(B, 0.3)[0], cell=0.3)
    return MeshDist(B, 0.2).query(pa)[0].max(), MeshDist(A, 0.2).query(pb)[0].max()
print("## mirrors vs reflected originals, exact surface deviation (mesh deflection 0.03 each)")
for part in "DBFG":
    for tag in ("EndLegs", "MidLegs"):
        A = M(f"L__{part}_{tag}_Shape") * [1, 1, -1]; A = A[:, ::-1]; B = M(f"L__{part}_{tag}_Mirror_Shape")
        d = dev(A, B); print(f"   {part}_{tag}: {d[0]:.4f} / {d[1]:.4f}")
print("## side-A horns vs side-B horns mirrored about y = 22.75")
for leg in (1, 2, 3, 4):
    A = M(f"A__Leg{leg}_B_E") * [1, -1, 1] + [0, 45.5, 0]; A = A[:, ::-1]; B = M(f"A__Leg{leg}_A_E")
    d = dev(A, B); print(f"   Leg{leg}: {d[0]:.4f} / {d[1]:.4f}")
print("## assembly middle-leg D copies vs D_MidLegs_Shape placed by the frames (legs 2: pose 0; legs 3: mirror of pose p about x = 46.125)")
T = M("L__D_MidLegs_Shape"); Tm = M("L__D_MidLegs_Mirror_Shape")
f = FR["MidLegs"][0]
W = (T.reshape(-1, 3) @ xf(f, "D")[0].T + xf(f, "D")[1]).reshape(-1, 3, 3)
print("   Leg2_B_D vs pose 0: %.4f / %.4f" % dev(W, M("A__Leg2_B_D")))
print("   Leg2_A_D vs pose 0 mirrored y: %.4f / %.4f" % dev((W * [1, -1, 1] + [0, 45.5, 0])[:, ::-1], M("A__Leg2_A_D")))
# which pose are legs 3 and 4 at? find from the horn crank direction / joint 6 position
for leg, tag, part in ((3, "MidLegs", "D"), (4, "EndLegs", "D")):
    A = M(f"A__Leg{leg}_B_{part}"); best = None
    Ts = M(f"L__{part}_{tag}_Shape")
    for i, f in enumerate(FR[tag]):
        Mt = xf(f, part); c = (Ts.reshape(-1, 3).mean(0) @ Mt[0].T + Mt[1]) * [-1, 1, 1] + [92.25, 0, 0]
        e = np.linalg.norm(c - A.reshape(-1, 3).mean(0))
        if best is None or e < best[0]: best = (e, i)
    i = best[1]; Mt = xf(FR[tag][i], part)
    W = ((Ts.reshape(-1, 3) @ Mt[0].T + Mt[1]) * [-1, 1, 1] + [92.25, 0, 0]).reshape(-1, 3, 3)[:, ::-1]
    print(f"   Leg{leg}_B_{part}: nearest pose {i} (centroid error {best[0]:.4f}); surface vs mirror(x=46.125) of pose {i}: %.4f / %.4f" % dev(W, A))
    for p2 in "GBFE":
        Ts2 = M("L__E_Horn" if p2 == "E" else f"L__{p2}_{tag}_Shape"); Mt2 = xf(FR[tag][i], p2)
        W2 = ((Ts2.reshape(-1, 3) @ Mt2[0].T + Mt2[1]) * [-1, 1, 1] + [92.25, 0, 0]).reshape(-1, 3, 3)[:, ::-1]
        print(f"      Leg{leg}_B_{p2} vs mirror of pose {i}: %.4f / %.4f" % dev(W2, M(f"A__Leg{leg}_B_{p2}")))
print("## legs 1 and 2 (side B) vs pose 0 of the frames file")
for leg, tag in ((1, "EndLegs"), (2, "MidLegs")):
    for p2 in "DGBFE":
        Ts2 = M("L__E_Horn" if p2 == "E" else f"L__{p2}_{tag}_Shape"); Mt2 = xf(FR[tag][0], p2)
        W2 = (Ts2.reshape(-1, 3) @ Mt2[0].T + Mt2[1]).reshape(-1, 3, 3)
        print(f"   Leg{leg}_B_{p2} vs pose 0: %.4f / %.4f" % dev(W2, M(f"A__Leg{leg}_B_{p2}")))
