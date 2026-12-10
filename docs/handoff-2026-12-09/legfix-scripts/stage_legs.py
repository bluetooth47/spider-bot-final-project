# Stage new B/F leg shapes for writing into spoide_legs.FCStd and spoide_assembly.FCStd from the GUI.
# Headless, read-only on the .FCStd files. Inputs: NEW = {base: brep} for B_EndLegs, B_MidLegs, F_EndLegs, F_MidLegs,
# raw frame (the frame of breps/src, i.e. Placement reset). LABEL names the stage folder.
# - mirrors: exact reflection of the new original with the fitted transform in mirror_xf.json (as mkmirror.py)
# - legs file: object <base>[_Mirror]_Shape gets the raw shape, keeps its Placement (the part's stored frame)
# - assembly: each Leg*_B/F copy is fitted against old-versions/spoide_assembly.before-legfix.FCStd (world vertices of
#   the original part = W @ src raw), then the new shape is baked with L = inv(current placement) @ W.
# Each fit is checked against the CURRENT file: the current shape must equal W @ (the version written today), median 0.
import FreeCAD as App, Part, json, os, itertools, numpy as np, hashlib
V = App.Vector
HB = "/home/null/Projects/spider-bot/docs/handoff-2026-12-09/breps/"
CAD = "/home/null/Projects/spider-bot/cad/"
XF = json.load(open("/home/null/Projects/spider-bot/docs/handoff-2026-12-09/legfix-scripts/mirror_xf.json"))
STAGE = HB + "stage/" + LABEL + "/"; os.makedirs(STAGE, exist_ok=True)
CURRENT = globals().get("CURRENT", {})     # name -> brep of the version in the files now (default: breps/out)
def P(s): return np.array([[v.X, v.Y, v.Z] for v in s.Vertexes])
def nn(a, b):
    out = np.empty(len(a))
    for i in range(0, len(a), 400): out[i:i+400] = np.sqrt(((a[i:i+400, None] - b[None]) ** 2).sum(-1)).min(1)
    return out
def mirror_of(base, s):
    R = np.array(XF[base]["R"]); t = XF[base]["t"]; Pm = np.diag([1, 1, -1]) @ R
    s1 = s.copy(); s1.Placement = App.Placement(App.Matrix(*Pm[0], 0, *Pm[1], 0, *Pm[2], 0, 0, 0, 0, 1))
    s2 = s1.mirror(V(0, 0, 0), V(0, 0, 1)); s2.translate(V(*t))
    s2 = Part.Shape(s2.Solids[0]) if s2.Solids else s2
    p0 = s2.Placement; s2.Placement = App.Placement(); s2.transformShape(p0.toMatrix(), True); s2.Placement = App.Placement()
    return s2
def sig(s): return hashlib.md5(repr(sorted((round(v.X, 3), round(v.Y, 3), round(v.Z, 3)) for v in s.Vertexes)).encode()).hexdigest()[:12]
man = []; raw = {}
for base, path in NEW.items():
    s = Part.read(path); m = mirror_of(base, s)
    raw[base + "_Shape"] = s; raw[base + "_Mirror_Shape"] = m
    old_m = Part.read(HB + "out/%s_Mirror_Shape.brep" % base); d = nn(P(old_m), P(m))
    print("   %s_Mirror: valid %s solids %d; old repaired mirror vertices kept %d/%d (median %.6f)" % (base, m.isValid(), len(m.Solids), (d < 1e-4).sum(), len(d), np.median(d)), flush=True)
legs = App.openDocument(CAD + "spoide_legs.FCStd")
for name, s in raw.items():
    o = legs.getObject(name); pl = o.Placement
    f = STAGE + "legs__%s.brep" % name; s.exportBrep(f)
    man.append(dict(doc="spoide_legs", obj=name, brep=f, placement=[list(pl.Base), list(pl.Rotation.Q)], sig=sig(s)))
App.closeDocument(legs.Name)
# assembly
ba = App.openDocument(CAD + "old-versions/spoide_assembly.before-legfix.FCStd")
src = {n: Part.read(HB + "src/%s.brep" % n) for n in raw}
cur_ver = {n: Part.read(CURRENT.get(n, HB + "out/%s.brep" % n)) for n in raw}
def axes(s):
    p = s.PrincipalProperties; return np.array([list(p[k]) for k in ("FirstAxisOfInertia", "SecondAxisOfInertia", "ThirdAxisOfInertia")]).T
def fit(G, T):
    pg, pt = P(G), P(T); cg = np.array(G.Solids[0].CenterOfMass); c0 = np.array(T.Solids[0].CenterOfMass)
    Ag, At = axes(G.Solids[0]), axes(T.Solids[0]); best = None
    for s3 in itertools.product([1, -1], repeat=3):
        R = Ag @ np.diag(s3) @ At.T; q = (pt - c0) @ R.T + cg
        if len(q) != len(pg): continue
        err = nn(q, pg).max()
        if best is None or err < best[0]: best = (err, R)
    return best[0], best[1], cg - best[1] @ c0
def M4(m): return np.array([[m.A11, m.A12, m.A13, m.A14], [m.A21, m.A22, m.A23, m.A24], [m.A31, m.A32, m.A33, m.A34], [0, 0, 0, 1]])
def toM(A): return App.Matrix(*A[0], *A[1], *A[2], *A[3])
def place(s, L):
    s = s.copy(); L = L.copy()
    if np.linalg.det(L[:3, :3]) < 0: s = s.mirror(V(0, 0, 0), V(0, 0, 1)); L[:3, :3] = L[:3, :3] @ np.diag([1, 1, -1])
    p0 = s.Placement; s.Placement = App.Placement(); s.transformShape(p0.toMatrix(), True)
    s.transformShape(toM(L), True); s.Placement = App.Placement(); return s
asm = App.openDocument(CAD + "spoide_assembly.FCStd")
for o in asm.Objects:
    if not (o.Name.startswith("Leg") and o.Name[-1] in "BF" and o.Name.split("_")[-1] in ("B", "F")): continue
    G = ba.getObject(o.Name).Shape; best = None
    for n, T in src.items():
        if n[0] != o.Name[-1] or len(T.Vertexes) != len(G.Vertexes): continue
        e, R, t = fit(G, T)
        if best is None or e < best[0]: best = (e, n, R, t)
    if best is None: continue                # a part type not in NEW (e.g. B when only F is staged)
    e, n, R, t = best
    W = np.eye(4); W[:3, :3] = R; W[:3, 3] = t
    pl = o.Placement; L = np.linalg.inv(M4(pl.toMatrix())) @ W
    chk = place(cur_ver[n], L); chk.Placement = pl
    dd = nn(P(o.Shape), P(chk))
    new = place(raw[n], L)
    f = STAGE + "asm__%s.brep" % o.Name; new.exportBrep(f)
    man.append(dict(doc="spoide_assembly", obj=o.Name, brep=f, placement=[list(pl.Base), list(pl.Rotation.Q)], sig=sig(new), src=n, fit=float(e), current_check_median=float(np.median(dd)), current_check_max=float(dd.max())))
    print("   %s <- %s: fit %.2e, current file reproduced: median %.5f max %.4f; det %+.0f" % (o.Name, n, e, np.median(dd), dd.max(), np.linalg.det(R)), flush=True)
json.dump(man, open(STAGE + "manifest.json", "w"), indent=1)
print("   staged %d objects in %s" % (len(man), STAGE))
