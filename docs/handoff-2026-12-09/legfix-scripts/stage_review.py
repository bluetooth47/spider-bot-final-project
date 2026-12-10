# Stage review fixes (Fable review, 2026-12-09) for apply_stage.py. Headless; reads the SAVED .FCStd files, writes only
# breps + manifest.json into breps/stage/<LABEL>/.
# Globals:
#   LABEL                  stage folder name
#   NEW = {legs_obj: Part.Shape}   new shape of a spoide_legs object in its raw frame (Placement identity), e.g.
#                          "E_Horn", "F_MidLegs_Shape". Mirrors: give the original only and set MIRROR = True; the mirror
#                          is made by exact reflection with mirror_xf.json (as mkmirror.py / stage_legs.py).
# Each legs object keeps its Placement. Every assembly object that is a copy of a changed legs object is found by
# fitting its CURRENT shape to the CURRENT legs shape (same vertex count, fit < 1e-4); the new shape is baked with the
# same transform and the copy keeps its Placement. Each fit is checked: the transform must reproduce the current copy.
import FreeCAD as App, Part, json, os, itertools, numpy as np, hashlib
V = App.Vector
HB = "/home/null/Projects/spider-bot/docs/handoff-2026-12-09/breps/"
CAD = globals().get("CADDIR", "/home/null/Projects/spider-bot/cad/")
XF = json.load(open("/home/null/Projects/spider-bot/docs/handoff-2026-12-09/legfix-scripts/mirror_xf.json"))
STAGE = HB + "stage/" + LABEL + "/"; os.makedirs(STAGE, exist_ok=True)
MIRROR = globals().get("MIRROR", True)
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
def raw(o):
    s = o.Shape.copy(); s.Placement = App.Placement(); return s
def axes(s):
    p = s.PrincipalProperties; return np.array([list(p[k]) for k in ("FirstAxisOfInertia", "SecondAxisOfInertia", "ThirdAxisOfInertia")]).T
def fit(G, T):
    pg, pt = P(G), P(T); cg = np.array(G.Solids[0].CenterOfMass); c0 = np.array(T.Solids[0].CenterOfMass)
    Ag, At = axes(G.Solids[0]), axes(T.Solids[0]); best = None
    for s3 in itertools.product([1, -1], repeat=3):
        R = Ag @ np.diag(s3) @ At.T; q = (pt - c0) @ R.T + cg
        err = nn(q, pg).max()
        if best is None or err < best[0]: best = (err, R)
    W = np.eye(4); W[:3, :3] = best[1]; W[:3, 3] = cg - best[1] @ c0
    return best[0], W
def toM(A): return App.Matrix(*A[0], *A[1], *A[2], *A[3])
def place(s, L):
    s = s.copy(); L = L.copy()
    if np.linalg.det(L[:3, :3]) < 0: s = s.mirror(V(0, 0, 0), V(0, 0, 1)); L[:3, :3] = L[:3, :3] @ np.diag([1, 1, -1])
    p0 = s.Placement; s.Placement = App.Placement(); s.transformShape(p0.toMatrix(), True)
    s.transformShape(toM(L), True); s.Placement = App.Placement(); return s
newraw = dict(NEW)
if MIRROR:
    for n, s in NEW.items():
        base = n.replace("_Shape", "")
        if base in XF: newraw[base + "_Mirror_Shape"] = mirror_of(base, s)
legs = App.openDocument(CAD + "spoide_legs.FCStd"); asm = App.openDocument(CAD + "spoide_assembly.FCStd")
man = []; cur = {}
for n, s in newraw.items():
    o = legs.getObject(n); pl = o.Placement; cur[n] = raw(o)
    assert s.isValid() and len(s.Solids) == 1, n
    f = STAGE + "legs__%s.brep" % n; s.exportBrep(f)
    man.append(dict(doc="spoide_legs", obj=n, brep=f, placement=[list(pl.Base), list(pl.Rotation.Q)], sig=sig(s)))
    print("   legs %s: volume %.2f -> %.2f" % (n, cur[n].Volume, s.Volume), flush=True)
for o in asm.Objects:
    if not o.Name.startswith("Leg") or not hasattr(o, "Shape") or o.Shape.isNull(): continue
    G = raw(o); best = None
    for n, T in cur.items():
        if len(T.Vertexes) != len(G.Vertexes) or abs(T.Volume - G.Volume) > 0.01 * T.Volume: continue
        e, W = fit(G, T)
        if best is None or e < best[0]: best = (e, n, W)
    if best is None or best[0] > 1e-4: continue
    e, n, W = best
    chk = place(cur[n], W); dd = nn(P(G), P(chk))
    assert dd.max() < 1e-4, (o.Name, dd.max())
    new = place(newraw[n], W); pl = o.Placement
    f = STAGE + "asm__%s.brep" % o.Name; new.exportBrep(f)
    man.append(dict(doc="spoide_assembly", obj=o.Name, brep=f, placement=[list(pl.Base), list(pl.Rotation.Q)], sig=sig(new),
                    src=n, fit=float(e), current_check_max=float(dd.max())))
    print("   asm %s <- %s: fit %.1e, current reproduced to %.1e, det %+.0f" % (o.Name, n, e, dd.max(), np.linalg.det(W[:3, :3])), flush=True)
json.dump(man, open(STAGE + "manifest.json", "w"), indent=1)
print("   staged %d entries in %s" % (len(man), STAGE))
