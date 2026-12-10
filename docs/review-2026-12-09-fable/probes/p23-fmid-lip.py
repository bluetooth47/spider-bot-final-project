# F parts: material standing proud of the joint-4 pad's inner face (stored-frame depth y < 7.5), where and how much.
import FreeCAD as App, Part, json, math
R = "/tmp/fable-review/"; V = App.Vector
FR = {e["tag"]: e["frames"] for e in json.load(open("/home/null/Projects/spider-bot/docs/leg-config/frames-from-cad.json"))}
for key, tag in (("L__F_EndLegs_Shape", "EndLegs"), ("L__F_MidLegs_Shape", "MidLegs"), ("L__F_EndLegs_Mirror_Shape", "EndLegs"), ("L__F_MidLegs_Mirror_Shape", "MidLegs")):
    s = Part.read(R + "brep/" + key + ".brep"); bb = s.BoundBox
    # joint 4 in the part's stored frame (7 at the origin, 9 on +x): from pose 0
    f = FR[tag][0]; p7, p9, p4 = f["7"], f["9"], f["4"]; ux, uz = p9[0] - p7[0], p9[1] - p7[1]; n = math.hypot(ux, uz); ux, uz = ux / n, uz / n
    dx, dz = p4[0] - p7[0], p4[1] - p7[1]; j4 = (ux * dx + uz * dz, -uz * dx + ux * dz)
    if "Mirror" in key: j4 = (j4[0], -j4[1])
    print("== %s: bbox y %.3f..%.3f; joint 4 at part-frame (x %.3f, z %.3f)" % (key, bb.YMin, bb.YMax, j4[0], j4[1]))
    box = Part.makeBox(400, 7.499 - (bb.YMin - 1), 400, V(-200, bb.YMin - 1, -200)); c = s.common(box)
    if c.Volume < 1e-9: print("   nothing below depth 7.499"); continue
    cb = c.BoundBox; print("   material below depth 7.499: %.3f mm3 in %d solid(s); x %.3f..%.3f, y %.3f..%.3f, z %.3f..%.3f" % (c.Volume, len(c.Solids), cb.XMin, cb.XMax, cb.YMin, cb.YMax, cb.ZMin, cb.ZMax))
    rs = [math.hypot(v.X - j4[0], v.Z - j4[1]) for v in c.Vertexes]; print("   its vertices lie %.2f..%.2f from the joint-4 axis" % (min(rs), max(rs)))
    for y in (7.4, 7.2, 7.0, 6.8, 6.6, 6.4):
        w = c.slice(V(0, 1, 0), y)
        if w:
            try: a = sum(abs(Part.Face(x).Area) for x in w if x.isClosed())
            except Exception as e: a = float("nan")
            print("      section at depth %.1f: %.2f mm2" % (y, a))
    # within the servo screw head's path: a ring 4.5..8.5 from joint 4 (the head r 2.0 sits 6.5 from joint 4)
    for hr, hh in ((2.0, 1.5), (2.25, 1.5), (2.5, 2.0), (2.0, 1.8), (2.0, 1.9)):
        ring = Part.makeCylinder(6.5 + hr, hh, V(j4[0], 4.5, j4[1]), V(0, 1, 0)).cut(Part.makeCylinder(6.5 - hr, hh, V(j4[0], 4.5, j4[1]), V(0, 1, 0)))
        cc = s.common(ring); d = s.distToShape(ring)[0]
        print("      servo screw head r %.2f x %.1f swept all round joint 4 (depth 4.5..%.1f): overlap %.4f mm3, gap %.3f" % (hr, hh, 4.5 + hh, cc.Volume, d))
print("DONE")
