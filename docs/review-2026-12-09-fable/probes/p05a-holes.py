# Every cylindrical face (any axis) with r < 3.2 on the leg parts, horn, servo bars, body halves:
# axis position, radius, extent along the axis. Feeds the stack-height and hole-size checks.
import FreeCAD, Part, json, math
R = "/tmp/fable-review/"
keys = json.load(open(R + "out/keys.json"))
res = {}
for key in keys["L"] + ["C__ServoBar_B", "C__ServoBar_A", "C__HalfB", "C__HalfA_placed", "C__ServoB1", "C__MG90S", "C__Abdomen_Bowl", "C__Abdomen_Lid"]:
    s = Part.read(R + "brep/" + key + ".brep"); rows = []
    for i, f in enumerate(s.Faces):
        su = f.Surface
        if su.__class__.__name__ != "Cylinder" or su.Radius > 3.2: continue
        ax = su.Axis; c = su.Center
        # extent along the axis from the face's vertices / edges
        ts = []
        for e in f.Edges:
            for p in e.discretize(12): ts.append((p - c).dot(ax))
        p0 = c + ax * min(ts); p1 = c + ax * max(ts)
        u0, u1, v0, v1 = f.ParameterRange
        # is the material outside the cylinder (a hole) or inside (a pin)? normal vs radial direction
        pm = f.valueAt((u0 + u1) / 2, (v0 + v1) / 2); n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
        rad = pm - c; rad = rad - ax * rad.dot(ax)
        hole = n.dot(rad) < 0
        rows.append(dict(face=i + 1, r=round(su.Radius, 4), axis=[round(ax.x, 4), round(ax.y, 4), round(ax.z, 4)], p0=[round(p0.x, 3), round(p0.y, 3), round(p0.z, 3)],
                         p1=[round(p1.x, 3), round(p1.y, 3), round(p1.z, 3)], len=round(max(ts) - min(ts), 3), sweep=round(math.degrees(u1 - u0), 1), hole=hole, area=round(f.Area, 3)))
    res[key] = rows
    print("==", key)
    for r in sorted(rows, key=lambda r: (r["p0"][0], r["p0"][2], r["p0"][1])):
        print("   F%-3d r %.3f %s axis %s from %s to %s len %.3f sweep %.0f" % (r["face"], r["r"], "HOLE" if r["hole"] else "pin ", r["axis"], r["p0"], r["p1"], r["len"], r["sweep"]))
json.dump(res, open(R + "out/holes.json", "w"))
