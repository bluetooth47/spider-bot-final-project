# Face list of a placed reference servo (ServoB1), the horn in place (Leg1_B_E), and the servo bar B: what is where.
import FreeCAD, Part, json
R = "/tmp/fable-review/"
def faces(key, lim=80):
    s = Part.read(R + "brep/" + key + ".brep"); print("==", key, "faces", len(s.Faces), "vol %.2f" % s.Volume)
    for i, f in enumerate(s.Faces[:lim]):
        bb = f.optimalBoundingBox(False) if hasattr(f, "optimalBoundingBox") else f.BoundBox; su = f.Surface; ex = ""
        if su.__class__.__name__ == "Cylinder": ex = "r=%.3f axis=(%.2f,%.2f,%.2f) c=(%.3f,%.3f,%.3f)" % (su.Radius, su.Axis.x, su.Axis.y, su.Axis.z, su.Center.x, su.Center.y, su.Center.z)
        if su.__class__.__name__ == "Plane": ex = "n=(%.2f,%.2f,%.2f)" % (su.Axis.x, su.Axis.y, su.Axis.z)
        print("   F%-3d %-10s area %8.2f bb x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f %s" % (i + 1, su.__class__.__name__, f.Area, bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax, ex))
faces("A__ServoB1"); faces("A__Leg1_B_E"); faces("A__ServoBar_B", 60)
