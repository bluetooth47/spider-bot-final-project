# Print files vs CAD, pose-independent: align each STL to its CAD mesh by centroid + principal axes (4 proper and
# 4 mirrored candidates) and measure the exact surface deviation. Tells a current file from a stale one and a
# right-handed part from its mirror image. Also: which CAD face lies on the bed, and are the pin holes vertical.
import sys, os, glob; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
import itertools
PR = "/home/null/Projects/spider-bot/print/"
MAP = {"horn_E": "L__E_Horn", "servo_bar_A": "C__ServoBar_A", "servo_bar_B": "C__ServoBar_B", "body_halfA_rail": "C__HalfA_placed", "body_halfB_rail": "C__HalfB",
       "abdomen3_bowl": "C__Abdomen_Bowl", "abdomen3_lid": "C__Abdomen_Lid", "abdomen3_hourglass": "C__Abdomen_Hourglass"}
for p in "DBFG":
    for tag in ("EndLegs", "MidLegs"):
        for mir in ("", "_Mirror"): MAP[f"leg_{p}_{tag}{mir}"] = f"L__{p}_{tag}{mir}_Shape"
def inertia_axes(T):
    V, c, w = mesh_inertia(T); P = T - c
    v = np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2])) / 6.0; a, b, cc = P[:, 0], P[:, 1], P[:, 2]; s = a + b + cc
    C = (np.einsum("f,fi,fj->ij", v, a, a) + np.einsum("f,fi,fj->ij", v, b, b) + np.einsum("f,fi,fj->ij", v, cc, cc) + np.einsum("f,fi,fj->ij", v, s, s)) / 20.0
    w, E = np.linalg.eigh(C); return c, E
def align(S, C):
    """rigid/mirror map taking CAD mesh C onto STL mesh S; returns (best proper dev, best improper dev, R, t of the overall best)"""
    cs, Es = inertia_axes(S); cc, Ec = inertia_axes(C); out = {}
    Ps = thin(sample(S, 0.6)[0], cell=0.6); mdC = MeshDist(C, 0.3)
    for sg in itertools.product((1, -1), repeat=3):
        Rm = Es @ np.diag(sg) @ Ec.T                      # CAD -> STL
        # evaluate: STL samples mapped back into the CAD frame
        Q = (Ps - cs) @ Rm + cc
        d = mdC.query(Q)[0].max(); proper = np.linalg.det(Rm) > 0
        if proper not in out or d < out[proper][0]: out[proper] = (d, Rm, cs - cc @ Rm.T)
    return out
rows = []
for f in sorted(glob.glob(PR + "*.stl")):
    name = os.path.basename(f)[:-4]; S = load_stl(f); key = MAP.get(name)
    C = load_stl(R + "mesh/" + key + ".stl"); o = align(S, C)
    dp, dm = o[True][0], o[False][0]; best = o[True] if dp <= dm else o[False]
    # reverse direction for the best
    Rm, t = best[1], best[2]; Cw = (C.reshape(-1, 3) @ Rm.T + t).reshape(-1, 3, 3)
    back = MeshDist(S, 0.3).query(thin(sample(Cw, 0.6)[0], cell=0.6))[0].max()
    vS, vC = mesh_volume(S), mesh_volume(C)
    verdict = "CURRENT" if min(dp, dm) < 0.05 and back < 0.05 else "DIFFERENT GEOMETRY"
    hand = "same hand" if dp < 0.05 else ("MIRROR IMAGE of the CAD part" if dm < 0.05 else "-")
    if dp < 0.05 and dm < 0.05: hand = "symmetric part (either hand fits)"
    # what is on the bed: the CAD direction that points down in the STL
    down_cad = Rm.T @ np.array([0, 0, -1.0]); ax = "xyz"[np.abs(down_cad).argmax()]; sgn = "+" if down_cad[np.abs(down_cad).argmax()] > 0 else "-"
    print(f"{name:24s} vs {key[3:]:24s}: vol {vS:9.2f} / {vC:9.2f} ({100*(vS-vC)/vC:+.3f}%)  surface dev proper {dp:.4f}, mirrored {dm:.4f}, back {back:.4f} -> {verdict}; {hand}; bed side = CAD {sgn}{ax} (tilt {math.degrees(math.acos(min(1, np.abs(down_cad).max()))):.2f} deg)")
