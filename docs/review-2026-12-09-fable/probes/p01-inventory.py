# Inventory of all three files: every object, type, shape facts.
import FreeCAD, Part, json
out = {}
for fn in ["spoide_legs", "spoide_center_body", "spoide_assembly"]:
    d = FreeCAD.openDocument(f"/tmp/fable-review/{fn}.FCStd")
    rows = []
    for o in d.Objects:
        r = dict(name=o.Name, label=o.Label, type=o.TypeId, touched=("Touched" in o.State), state=list(o.State),
                 inlist=[x.Name for x in o.InList], outlist=[x.Name for x in o.OutList])
        try:
            vo = None
            r["vis_prop"] = getattr(o, "Visibility", None)
        except Exception as e: pass
        if hasattr(o, "Shape"):
            s = o.Shape
            try:
                r.update(null=s.isNull())
                if not s.isNull():
                    bb = s.BoundBox
                    r.update(stype=s.ShapeType, nsol=len(s.Solids), nshell=len(s.Shells), nface=len(s.Faces), nedge=len(s.Edges),
                             vol=s.Volume, area=s.Area, valid=s.isValid(),
                             bb=[bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax],
                             pl=[list(o.Placement.Base), list(o.Placement.Rotation.Q)] if hasattr(o, "Placement") else None)
            except Exception as e:
                r["err"] = str(e)
        rows.append(r)
    out[fn] = rows
    print(fn, len(rows), "objects")
json.dump(out, open("/tmp/fable-review/inventory.json", "w"), indent=0)
