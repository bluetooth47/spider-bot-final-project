# Final legs (2026-12-08): almond G, D as the tongue, B and F forks round it, arms 7 x 5 mid, joint ends 9 across.
# Each part saved in its own frame (origin at its first joint, x toward its second, z in the leg plane, y = depth),
# the convention assembly_check.py uses. Legs 3 and 4 use the *_Mirror bodies.
import json, math, FreeCAD, Part
exec(open('/home/null/Projects/spider-bot/docs/cad-scripts/style3d.py').read())
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
FR = _NoFrames()
R = 4.5                                     # joint ends 9 across round 4.1 sleeve holes
ARM = dict(w=8.0, t=T, mid_w=7.0, mid_t=5.0)
_bar = bar
def bar(pA, pB, d0, d1, pa=PAD, pb=PAD, **kw):
    a = dict(ARM); a.update(kw); return _bar(pA, pB, d0, d1, pa, pb, **a)
def frame_pl(f, a, b):
    ux, uy = f[b][0] - f[a][0], f[b][1] - f[a][1]; n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    return FreeCAD.Placement(FreeCAD.Matrix(ux, 0, -uy, f[a][0], 0, 1, 0, 0, uy, 0, ux, f[a][1], 0, 0, 0, 1))
def build_type(k):
    f = midstance(k); D = DEPTH[0 if k in (0, 3) else 1]; c, d89, foot = D["c"], D["d89"], D["foot"]   # mid-stance: the nail's tip points straight down here
    parts = {}
    L67 = math.dist(f["6"], f["7"])
    dsh = Part.makeBox(L67, T, 7.0, FreeCAD.Vector(0, c - T / 2, -3.5)).fuse([Part.makeCylinder(R, T, FreeCAD.Vector(x, c - T / 2, 0), FreeCAD.Vector(0, 1, 0)) for x in (0, L67)]).removeSplitter()
    try: dsh = dsh.makeFillet(0.8, dsh.Edges)
    except Exception as ex: print("D fillet skipped", ex)
    for x in (0, L67): dsh = dsh.cut(Part.makeCylinder(2.05, 50, FreeCAD.Vector(x, -25, 0), FreeCAD.Vector(0, 1, 0)))
    dsh.transformShape(frame_pl(f, "6", "7").toMatrix())     # into leg coords, so it goes through the same path as the rest
    parts["D"] = (dsh, "6", "7")
    for nm, j, a, b, body_end, bc in (("B", "6", "2", "8", 2.25 + T / 2, (-90, 110)), ("F", "7", "4", "9", 3.25 + T / 2, (65, 70))):
        # middle legs' F: the neighbouring end leg's crank knuckle can come within 12 of this crank, right under this arm,
        # so the arm climbs straight out of its crank pad instead of easing out (found 2026-12-08: F1-F2 touched by 1.2 mm3)
        ease = "late" if (nm == "F" and k in (1, 2)) else None
        ps = [bar(f[j], f[a], c - OFF, body_end, ease=ease), bar(f[j], f[b], c + OFF, d89 - OFF / 2), knuckle(f[j], c - OFF, r=R), knuckle(f[j], c + OFF, r=R),
              knuckle(f[a], body_end, r=R), knuckle(f[b], d89 - OFF / 2, r=R), fork_bridge(f, j, c, bc[0], bc[1], b)]
        sh = ps[0]
        for q in ps[1:]: sh = sh.fuse(q)
        try: sh = sh.removeSplitter()
        except Exception: pass
        parts[nm] = (holes(sh, [f[j], f[a], f[b]]), j, b)
    g = nail(f, "almond", d89, foot)
    y_in = d89 + GAP / 2      # trim the lap face dead flat: the lofted dome dips a little below it
    g = g.cut(Part.makeBox(600, 200 + y_in, 600, FreeCAD.Vector(-300, -200, -300)))
    parts["G"] = (g, "8", "9")
    out = {}
    for nm, (sh, a, b) in parts.items():
        loc = sh.copy(); loc.transformShape(frame_pl(f, a, b).inverse().toMatrix()); out[nm] = loc   # kept as a placement
    return out
def save(doc):
    names = [o.Name for o in doc.Objects if o.Name.split("_")[0] in ("B", "D", "F", "G") and ("EndLegs" in o.Name or "MidLegs" in o.Name)]
    for n in names:
        if doc.getObject(n) is not None:
            try: doc.removeObject(n)
            except Exception: pass
    res = {}
    for k, tag in ((0, "EndLegs"), (1, "MidLegs")):
        parts = build_type(k)
        for nm, sh in parts.items():
            for suffix, shp in (("", sh), ("_Mirror", sh.mirror(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1)))):
                name = f"{nm}_{tag}{suffix}"
                body = doc.addObject("PartDesign::Body", name); base = doc.addObject("Part::Feature", name + "_Shape")
                base.Shape = shp; body.BaseFeature = base; base.Visibility = False
                res[name] = (shp.isValid(), len(shp.Solids), round(shp.Volume))
    doc.recompute()
    x = 0
    for o in doc.Objects:
        if o.TypeId == "PartDesign::Body" and ("EndLegs" in o.Name or "MidLegs" in o.Name):
            o.Placement.Base = FreeCAD.Vector((x % 4) * 70, 0, (x // 4) * 70); x += 1
    doc.recompute(); doc.save(); return res
