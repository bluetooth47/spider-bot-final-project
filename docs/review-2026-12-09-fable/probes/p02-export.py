# Export every solid of the three CAD copies as BREP + STL (deflection 0.03) + vertex list, so later probes
# need not reopen the FCStd files. Shapes keep their Placement (BREP location), i.e. each is in the frame the
# document shows it in (legs-file *_Shape objects: the part's stored frame).
import FreeCAD, Part, MeshPart, json, time, os
R = "/tmp/fable-review/"
meta = {}
t0 = time.time()
SKIP = ("App::Origin", "App::Line", "App::Plane", "App::Point", "Spreadsheet::Sheet", "Sketcher::SketchObject")
for fn, pre in (("spoide_legs", "L"), ("spoide_center_body", "C"), ("spoide_assembly", "A")):
    d = FreeCAD.openDocument(R + fn + ".FCStd")
    for o in d.Objects:
        if o.TypeId in SKIP or not hasattr(o, "Shape"): continue
        if o.TypeId == "PartDesign::FeatureBase" and fn == "spoide_legs" and not o.InList: continue   # orphans handled apart
        if fn == "spoide_center_body" and o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body" and o.TypeId != "PartDesign::FeatureBase": continue
        s = o.Shape
        if s.isNull() or not s.Solids: continue
        key = pre + "__" + o.Name
        s.exportBrep(R + "brep/" + key + ".brep")
        m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
        m.write(R + "mesh/" + key + ".stl")
        meta[key] = dict(type=o.TypeId, label=o.Label, vol=s.Volume, area=s.Area, nsol=len(s.Solids), nface=len(s.Faces),
                         nedge=len(s.Edges), nvert=len(s.Vertexes), verts=[(v.X, v.Y, v.Z) for v in s.Vertexes],
                         mesh_vol=m.Volume, mesh_area=m.Area, mesh_facets=m.CountFacets, mesh_points=m.CountPoints,
                         pl_base=list(o.Placement.Base), pl_q=list(o.Placement.Rotation.Q),
                         shape_pl_base=list(s.Placement.Base), shape_pl_q=list(s.Placement.Rotation.Q),
                         com=list(s.Solids[0].CenterOfMass), bb=[s.BoundBox.XMin, s.BoundBox.YMin, s.BoundBox.ZMin, s.BoundBox.XMax, s.BoundBox.YMax, s.BoundBox.ZMax])
        print(key, "%.1fs" % (time.time() - t0), flush=True)
    FreeCAD.closeDocument(d.Name)
json.dump(meta, open(R + "out/meta.json", "w"))
print("DONE", len(meta))
