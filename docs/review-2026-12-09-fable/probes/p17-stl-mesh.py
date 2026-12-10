# FreeCAD mesh checks on the print files themselves (not on a re-mesh of the CAD).
import FreeCAD, Mesh, glob, os, time, json
out = open("/tmp/fable-review/out/stl_mesh.jsonl", "a")
for f in sorted(glob.glob("/home/null/Projects/spider-bot/print/*.stl")):
    t = time.time(); m = Mesh.Mesh(f); r = dict(file=os.path.basename(f), facets=m.CountFacets, points=m.CountPoints, solid=m.isSolid(), nonmanifold=m.hasNonManifolds(),
             nonuniform=m.countNonUniformOrientedFacets(), comps=m.countComponents(), vol=round(m.Volume, 3), area=round(m.Area, 3),
             bb=[round(x, 3) for x in (m.BoundBox.XMin, m.BoundBox.YMin, m.BoundBox.ZMin, m.BoundBox.XMax, m.BoundBox.YMax, m.BoundBox.ZMax)])
    out.write(json.dumps(dict(r, stage="pre")) + "\n"); out.flush()
    hs = m.hasSelfIntersections(); r["selfint"] = 0
    if hs:
        si = m.getSelfIntersections(); r["selfint"] = len(si); r["selfint_at"] = [[round(x, 2) for x in it[2]] for it in si[:6]]
    r["t"] = round(time.time() - t, 1); out.write(json.dumps(r) + "\n"); out.flush()
print("DONE")
