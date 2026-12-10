# Apply staged changes to the GUI documents and save them (run INSIDE the FreeCAD GUI, e.g. via MCP execute_code):
#   STAGES = [".../breps/stage/1-crescents", ".../2-fpad-horn", ".../3-servobar-shift"]; WHAT = "legfix2"
#   exec(open(".../apply_stage.py").read())
# (STAGE = one folder still works.) Stages are applied in the order given; later entries override earlier ones for the
# same object. Order matters: 3-servobar-shift sets absolute placements, so it goes last.
# manifest.json entries: {doc, obj, brep, placement [base, quaternion], sig[, create]} for shapes, or
#                        {doc, obj, placement} alone for a placement-only change (e.g. the +1.25 leg shift).
#   "create": true makes a Part::Feature of that name if the document has none (the new E_Horn in the legs file).
# 1. back up each touched file on disk ONCE to cad/old-versions/<file>.before-<WHAT>.FCStd (refuses to overwrite one);
# 2. set Shape (baked, identity placement) then Placement, as the voice session did;
# 3. verify every touched object at the end against its LAST staged state: world vertices equal the staged shape under
#    the final placement (max < 1e-6), else stop without saving;
# 4. recompute and save each touched document from the GUI (keeps colours and visibility).
# DRY = True, CADDIR = <folder of copies>: the same run headless without backups or saving (a test).
import FreeCAD as App, Part, json, os, shutil
CADDIR = globals().get("CADDIR", "/home/null/Projects/spider-bot/cad/")
DRY = globals().get("DRY", False)          # headless test on copies: no backups, no save
_stages = globals().get("STAGES") or [STAGE]
man = []
for st in _stages: man += json.load(open(os.path.join(st, "manifest.json")))
docs = sorted({e["doc"] for e in man})
for d in docs:
    if d not in App.listDocuments(): App.openDocument(CADDIR + d + ".FCStd")
    bk = CADDIR + "old-versions/%s.before-%s.FCStd" % (d, WHAT)
    if os.path.exists(bk) and not DRY: raise SystemExit("backup %s exists already: pick another WHAT" % bk)
for d in ([] if DRY else docs):
    fn = App.getDocument(d).FileName; bk = CADDIR + "old-versions/%s.before-%s.FCStd" % (d, WHAT)
    shutil.copy2(fn, bk); print("backup", bk)
def pts(s): return sorted((round(v.X, 5), round(v.Y, 5), round(v.Z, 5)) for v in s.Vertexes)
final = {}                                   # (doc, obj) -> (brep or None, placement): the last state staged
for e in man:
    doc = App.getDocument(e["doc"]); o = doc.getObject(e["obj"])
    if o is None:
        if not e.get("create"): raise SystemExit("no object %s in %s" % (e["obj"], e["doc"]))
        o = doc.addObject("Part::Feature", e["obj"]); print("created", e["doc"], e["obj"])
    pl = App.Placement(App.Vector(*e["placement"][0]), App.Rotation(*e["placement"][1]))
    key = (e["doc"], e["obj"])
    if "brep" in e:
        s = Part.read(e["brep"]); assert s.Placement.isIdentity()
        o.Shape = s; o.Placement = pl; final[key] = (e["brep"], pl)
    else:
        o.Placement = pl; final[key] = (final.get(key, (None, None))[0], pl)
worst = 0.0
for (d, n), (brep, pl) in final.items():
    o = App.getDocument(d).getObject(n)
    if not o.Placement.isSame(pl, 1e-9): raise SystemExit("placement not kept on %s/%s" % (d, n))
    if brep is None: continue
    ref = Part.read(brep); ref.Placement = pl
    a, b = pts(o.Shape), pts(ref)
    if len(a) != len(b): raise SystemExit("vertex count differs on %s/%s" % (d, n))
    dv = max(max(abs(x - y) for x, y in zip(p, q)) for p, q in zip(a, b)); worst = max(worst, dv)
for d in docs: App.getDocument(d).recompute()
print("written %d entries on %d objects, worst vertex deviation %.2e" % (len(man), len(final), worst))
if worst > 1e-6: raise SystemExit("verification failed: not saving")
if DRY: raise SystemExit("dry run OK: nothing saved")
for d in docs: App.getDocument(d).save(); print("saved", d)
