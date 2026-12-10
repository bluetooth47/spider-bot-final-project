# ABDOMEN / horn: outline of the bowl's front corner at the horn's height, and the horn's sweep against it.
import FreeCAD as App, Part, json, math
R = "/tmp/fable-review/"; V = App.Vector
bowl = Part.read(R + "brep/A__Abdomen_Bowl.brep")
bb = bowl.BoundBox; print("bowl bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
for z in (9.0, 11.0, 13.5, 16.0, 18.0):
    print("## bowl outline at z = %.1f, edges touching x > -9 and y > 50:" % z)
    for w in bowl.slice(V(0, 0, 1), z):
        for e in w.OrderedEdges:
            p0 = e.valueAt(e.FirstParameter); p1 = e.valueAt(e.LastParameter)
            if max(p0.x, p1.x) > -9 and max(p0.y, p1.y) > 50:
                ex = ""
                if e.Curve.__class__.__name__ == "Circle": ex = " r=%.3f c=(%.3f, %.3f)" % (e.Curve.Radius, e.Curve.Center.x, e.Curve.Center.y)
                print("   %-9s (%.3f, %.3f) -> (%.3f, %.3f) len %.3f%s" % (e.Curve.__class__.__name__[:9], p0.x, p0.y, p1.x, p1.y, e.Length, ex))
# how far the bowl stands past the horn's inner face plane (y = 55.0) and where: the part of the bowl with y > 55
box = Part.makeBox(120, 5, 60, V(-100, 55.0, -5)); c = bowl.common(box)
cb = c.BoundBox; print("bowl material beyond y = 55.0 (the horn's inner face plane): volume %.2f mm3, x %.3f..%.3f, y to %.3f, z %.3f..%.3f" % (c.Volume, cb.XMin, cb.XMax, cb.YMax, cb.ZMin, cb.ZMax))
box = Part.makeBox(120, 5, 60, V(-100, 54.5, -5)); c = bowl.common(box); cb = c.BoundBox
print("bowl material beyond y = 54.5: x %.3f..%.3f" % (cb.XMin, cb.XMax))
# the horn's swept volume in plan: a disc r 4.5 about joint 4, joint 4 on a circle r 6.5 about (8.625, 13.5): reaches x = 8.625 - 11 = -2.375, z 13.5 +- ...
sweep = Part.makeCylinder(11.0, 2.5, V(8.625, 55.0, 13.5), V(0, 1, 0))
c = bowl.common(sweep); print("bowl inside the horn plate's swept disc (r 11.0 about the shaft, y 55..57.5): %.4f mm3" % c.Volume, "bbox", [round(x, 3) for x in (c.BoundBox.XMin, c.BoundBox.YMin, c.BoundBox.ZMin, c.BoundBox.XMax, c.BoundBox.YMax, c.BoundBox.ZMax)] if c.Volume > 0 else "")
for dy, dx in ((0.35, 0.0), (0.45, 0.0), (0.0, 0.3), (0.35, 0.3)):
    b2 = bowl.copy(); b2.translate(V(dx, dy, 0)); c = b2.common(sweep)
    print("   bowl shifted by its rail play dx %+.2f dy %+.2f: overlap with the swept disc %.4f mm3, y reach %.3f, x reach %.3f" % (dx, dy, c.Volume, c.BoundBox.YMax if c.Volume > 0 else 0, c.BoundBox.XMax if c.Volume > 0 else 0))
d, pts, _ = bowl.distToShape(sweep); print("distToShape bowl - swept disc: %.4f" % d)
# clearance needed: move the swept disc away in y until free
for off in (0.05, 0.1, 0.15, 0.25, 0.5):
    s2 = Part.makeCylinder(11.0, 2.5, V(8.625, 55.0 + off, 13.5), V(0, 1, 0)); print("   swept disc moved out by %.2f: overlap %.5f" % (off, bowl.common(s2).Volume))
print("DONE")
