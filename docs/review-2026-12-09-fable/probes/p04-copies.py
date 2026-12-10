# Assembly copies vs legs-file parts, mirrors vs originals, bodies vs _Shape, centre-body vs assembly copies.
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib import *
meta = json.load(open(R + "out/meta.json"))
def V(k): return np.array(meta[k]["verts"])
def S(k, h=0.25): return sample(load_stl(R + "mesh/" + k + ".stl"), h)[0]
print("## 1. PartDesign bodies and BaseFeatures vs *_Shape (legs file); body placement differs, so rigid fit")
for part in "DBFG":
    for tag in ("EndLegs", "MidLegs"):
        for mir in ("", "_Mirror"):
            n = f"{part}_{tag}{mir}"; a = V(f"L__{n}_Shape"); b = V(f"L__{n}")
            if len(a) != len(b): print("  ", n, "VERTEX COUNT DIFFERS", len(a), len(b)); continue
            Rm, t, det, res = kabsch(a, b, True)
            h = hausdorff(S(f"L__{n}_Shape") @ Rm.T + t, S(f"L__{n}"))
            print(f"   {n:20s} body vs _Shape: verts {len(a)} fit residual {res:.5f} det {det:+.0f} t=({t[0]:.2f},{t[1]:.2f},{t[2]:.2f}) surface hausdorff {h[0]:.4f}/{h[1]:.4f}  vol {meta['L__'+n]['vol']:.2f}/{meta['L__'+n+'_Shape']['vol']:.2f}")
print("## 2. mirrors vs originals (reflected z -> -z in the stored frame)")
for part in "DBFG":
    for tag in ("EndLegs", "MidLegs"):
        a = V(f"L__{part}_{tag}_Shape") * [1, 1, -1]; b = V(f"L__{part}_{tag}_Mirror_Shape")
        d1 = cKDTree(b).query(a)[0].max(); d2 = cKDTree(a).query(b)[0].max()
        h = hausdorff(S(f"L__{part}_{tag}_Shape") * [1, 1, -1], S(f"L__{part}_{tag}_Mirror_Shape"))
        print(f"   {part}_{tag}: verts {len(a)}/{len(b)} vertex NN max {d1:.5f}/{d2:.5f}; surface hausdorff {h[0]:.4f}/{h[1]:.4f}; vol {meta[f'L__{part}_{tag}_Shape']['vol']:.3f}/{meta[f'L__{part}_{tag}_Mirror_Shape']['vol']:.3f}")
print("## 3. assembly leg copies vs legs-file parts: which source, rigid fit, residual")
FR = frames()
res = {}
for leg in (1, 2, 3, 4):
    tag = "EndLegs" if leg in (1, 4) else "MidLegs"
    for side in "BA":
        for part in "DGBFE":
            k = f"A__Leg{leg}_{side}_{part}"; b = V(k)
            cands = ["L__E_Horn"] if part == "E" else [f"L__{part}_{tag}_Shape", f"L__{part}_{tag}_Mirror_Shape"]
            best = None
            for c in cands:
                a = V(c)
                if len(a) != len(b): continue
                Rm, t, det, r = kabsch(a, b, False)
                # vertex order may differ: fall back to NN check after fit
                nn = cKDTree(b).query(a @ Rm.T + t)[0].max()
                if best is None or nn < best[1]: best = (c, nn, Rm, t, det, r)
            if best is None: print("   ", k, "NO CANDIDATE with same vertex count", len(b)); continue
            c, nn, Rm, t, det, r = best
            h = hausdorff(S(c) @ Rm.T + t, S(k)) if nn < 0.05 else (9, 9)
            res[k] = dict(src=c, R=Rm.tolist(), t=t.tolist(), nn=nn)
            print(f"   {k:12s} <- {c[3:]:24s} ordered-fit residual {r:.5f} NN {nn:.5f} hausdorff {h[0]:.4f}/{h[1]:.4f}  y-axis->({Rm[0,1]:+.3f},{Rm[1,1]:+.3f},{Rm[2,1]:+.3f}) t=({t[0]:.3f},{t[1]:.3f},{t[2]:.3f})")
json.dump(res, open(R + "out/asm_fit.json", "w"))
print("## 4. side A = side B mirrored about y = 22.75 ?")
for leg in (1, 2, 3, 4):
    for part in "DGBFE":
        a = V(f"A__Leg{leg}_B_{part}") * [1, -1, 1] + [0, 45.5, 0]; b = V(f"A__Leg{leg}_A_{part}")
        d1 = cKDTree(b).query(a)[0].max(); d2 = cKDTree(a).query(b)[0].max()
        if max(d1, d2) > 1e-3: print(f"   Leg{leg} {part}: MISMATCH {d1:.4f}/{d2:.4f}")
        else: print(f"   Leg{leg} {part}: ok {max(d1,d2):.5f}", end=";")
print()
for a_, b_ in (("ServoBar_A", "ServoBar_B"), ("HalfA_placed", "HalfB"), ("ServoA1", "ServoB1"), ("ServoA2", "ServoB2"), ("ServoA3", "ServoB3"), ("ServoA4", "ServoB4")):
    a = V("A__" + b_) * [1, -1, 1] + [0, 45.5, 0]; b = V("A__" + a_)
    print(f"   {a_} vs mirrored {b_}: {cKDTree(b).query(a)[0].max():.5f}/{cKDTree(a).query(b)[0].max():.5f}")
print("## 5. legs 3/4 vs legs 2/1 mirrored about x = Xm: hub (horn) positions and best Xm")
for leg in (1, 2, 3, 4):
    k = f"A__Leg{leg}_B_E"; r = res[k]; t = np.array(r["t"])
    print(f"   Leg{leg}_B_E hub origin (shaft axis at inner face) at x {t[0]:.4f} y {t[1]:.4f} z {t[2]:.4f}; crank dir ({r['R'][0][0]:+.4f},{r['R'][2][0]:+.4f}) angle {math.degrees(math.atan2(r['R'][2][0], r['R'][0][0])):.2f}")
print("## 6. centre-body file vs assembly copies (same frame expected)")
for n in ("HalfA_placed", "HalfB", "Dome", "ServoBar_A", "ServoBar_B", "Abdomen_Bowl", "Abdomen_Lid", "Abdomen_Hourglass") + tuple(f"Servo{s}{i}" for s in "AB" for i in range(1, 5)):
    a = V("C__" + n); b = V("A__" + n)
    if len(a) != len(b): print("   ", n, "vertex count differs", len(a), len(b)); continue
    d = cKDTree(b).query(a)[0].max()
    print(f"   {n}: verts {len(a)} NN max {d:.5f} vol {meta['C__'+n]['vol']:.2f}/{meta['A__'+n]['vol']:.2f}")
for n in ("ServoBar_A", "ServoBar_B"):
    a = V("C__" + n); b = V("C__" + n + "_Shape"); print(f"   {n} body vs _Shape: {cKDTree(b).query(a)[0].max():.5f}")
