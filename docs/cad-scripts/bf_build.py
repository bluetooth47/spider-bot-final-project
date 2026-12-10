import sys, math
sys.path.insert(0, '/home/null/Projects/spider-bot/docs/cad-scripts')
import importlib, bf_geom; importlib.reload(bf_geom)
import FreeCAD, Part
from FreeCAD import Vector, Matrix, Placement, Rotation
doc = FreeCAD.getDocument("spoide_legs")
RISER = {}
W = 7.5; HOLE = 1.4; HEAD_R, HEAD_D = 2.5, 0.5; NUT_R = 5.0/math.sqrt(3)
def basis(a, b):
    ux, uz = b[0]-a[0], b[1]-a[1]; L = math.hypot(ux, uz); ux, uz = ux/L, uz/L
    es, en, ed = Vector(ux, 0, uz), Vector(-uz, 0, ux), Vector(0, 1, 0)
    if es.cross(en).dot(ed) < 0: en = -en
    return es, en, ed, L
def local_pl(origin, es, en, ed, s, n, d, tilt=0.0):
    # tilt: rotate the local box about the local n axis so +s rises toward +d
    m = Matrix(es.x, en.x, ed.x, 0, es.y, en.y, ed.y, 0, es.z, en.z, ed.z, 0, 0, 0, 0, 1)
    base = Placement(Vector(origin[0], 0, origin[1]) + es*s + en*n + ed*d, Rotation(m))
    return base.multiply(Placement(Vector(), Rotation(Vector(0, 1, 0), -tilt)))
def build(k, which, name):
    J, segs, knuck, D = bf_geom.part(k, which)
    sol = []
    for a, b, secs in segs:
        es, en, ed, L = basis(J[a], J[b])
        flats = [x for x in secs if x[1] - x[0] > 1e-6]
        if len(flats) == 1:   # one flat run between two forks
            s0, s1, d0, d1, t = flats[0]
            box = Part.makeBox(s1 - s0, W, t, Vector(0, -W/2, -t/2)); box.Placement = local_pl(J[a], es, en, ed, s0, 0, d0); sol.append(box)
            continue
        (_, fl, d0, _, t0), _, (_, _, d1, _, t1) = secs
        sg = 1 if d1 > d0 else -1; A = L - W/2 - fl; e = A
        for _ in range(40):   # riser about 6 thick, measured square to its slope
            run = max(A - e, 0.0); phi = math.atan2(abs(d1 - d0), run)
            e_new = min(A, 6.0 / max(math.sin(phi), 1e-6))
            if abs(e_new - e) < 1e-4: break
            e = e_new
        q0 = fl + max(A - e, 0.0)
        lead, trail = sg, -sg   # the edge facing the jog's direction leaves first
        prof = [(0, d0 + trail*t0/2), (fl + e, d0 + trail*t0/2), (q0 + e, d1 + trail*t1/2), (L, d1 + trail*t1/2),
                (L, d1 + lead*t1/2), (q0, d1 + lead*t1/2), (fl, d0 + lead*t0/2), (0, d0 + lead*t0/2)]
        RISER[(which, k, a, b)] = (round(e, 2), round(math.degrees(math.atan2(abs(d1-d0), max(q0 - fl, 1e-9))), 1))
        pts = [local_pl(J[a], es, en, ed, sx, -W/2, dx).Base for sx, dx in prof]
        face = Part.Face(Part.makePolygon(pts + [pts[0]]))
        sol.append(face.extrude(en * W))
    for j, (d, t) in knuck.items():
        sol.append(Part.makeCylinder(W/2, t, Vector(J[j][0], d - t/2, J[j][1]), Vector(0, 1, 0)))
    shape = sol[0].fuse(sol[1:]).removeSplitter()
    for j, (d, t) in knuck.items():
        shape = shape.cut(Part.makeCylinder(HOLE, 200, Vector(J[j][0], -100, J[j][1]), Vector(0, 1, 0)))
    o, a, c = list(knuck)
    if which == "B":   # joint 2: B lies on the body block; screw head sunk in B's outer face
        d, t = knuck[c]; face = d + t/2
        shape = shape.cut(Part.makeCylinder(HEAD_R, HEAD_D + 1, Vector(J[c][0], face - HEAD_D, J[c][1]), Vector(0, 1, 0)))
    else:              # joint 4: nut on F's outer face, pocket 3.25 deep so a 12 mm screw ends flush
        d, t = knuck[c]; face = d + t/2
        hexw = Part.makePolygon([Vector(NUT_R*math.cos(math.radians(60*i)), 0, NUT_R*math.sin(math.radians(60*i))) for i in range(7)])
        nut = Part.Face(hexw).extrude(Vector(0, 3.25 + 1, 0)); nut.translate(Vector(J[c][0], face - 3.25, J[c][1]))
        shape = shape.cut(nut)
    shape = shape.removeSplitter()
    old = doc.getObject(name)
    if old:
        for f in list(old.Group): doc.removeObject(f.Name)
        doc.removeObject(name)
    body = doc.addObject("PartDesign::Body", name)
    base = doc.addObject("Part::Feature", name + "_Shape"); base.Shape = shape
    body.BaseFeature = base
    if hasattr(base, "Visibility"): base.Visibility = False
    return body
made = []
for k, tag in ((0, "EndLegs"), (1, "MidLegs")):
    for w in "BF":
        made.append(build(k, w, f"{w}_{tag}"))
doc.recompute()
offs = {"B_EndLegs": (0, 80), "B_MidLegs": (0, 110), "F_EndLegs": (60, 80), "F_MidLegs": (60, 110)}
for b in made:
    x, z = offs[b.Name]; b.Placement.Base = Vector(x, 0, z)
    s = b.Shape; print(b.Name, "valid", s.isValid(), "solids", len(s.Solids), "vol", round(s.Volume, 1), "y", round(s.BoundBox.YMin, 2), round(s.BoundBox.YMax, 2))
doc.recompute(); doc.save()
print('risers (horizontal width, slope deg):', RISER)
