# Lap-joint legs (mock-up 32): two layers, B and F inside, D and G outside. Plain bars 7.5 wide x 4 thick,
# sleeve holes 4.1 at every joint, B 2->6 and F 4->7 straight diagonals after 4 mm pads.
# Each part in its own frame: origin at its first joint, x toward its second joint, z in the leg plane, y = depth out from the body.
import json, math, FreeCAD, Part
from FreeCAD import Vector, Placement, Rotation, Matrix
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
FR = _NoFrames()
CFG = json.load(open('/home/null/Projects/spider-bot/docs/leg-config/legs-2026-12-08.json'))
W, T, G, PAD, HOLE = 7.5, 4.0, 0.3, 4.0, 4.1 / 2
BLOCK, HORN, FOOTFLAT = 2.25, 3.25, 5.0
doc = FreeCAD.getDocument("spoide_legs")
def frame(k, o, a):
    f = FR[k]['frames'][0]; p0, p1 = f[o], f[a]
    u = (p1[0]-p0[0], p1[1]-p0[1]); n = math.hypot(*u); u = (u[0]/n, u[1]/n); v = (-u[1], u[0])
    return lambda p: ((p[0]-p0[0])*u[0]+(p[1]-p0[1])*u[1], (p[0]-p0[0])*v[0]+(p[1]-p0[1])*v[1])
def seg_solid(A, B, d0, d1, pa, pb):
    """bar from A to B (in-plane x,z), depth d0 at A and d1 at B, flat for pa at A and pb at B, straight between."""
    ux, uz = B[0]-A[0], B[1]-A[1]; L = math.hypot(ux, uz); ux, uz = ux/L, uz/L
    es, en, ed = Vector(ux, 0, uz), Vector(-uz, 0, ux), Vector(0, 1, 0)
    if es.cross(en).dot(ed) < 0: en = -en
    m = Matrix(es.x, en.x, ed.x, A[0], es.y, en.y, ed.y, 0, es.z, en.z, ed.z, A[1], 0, 0, 0, 1)
    P = Placement(m); out = []
    def box(s0, s1, d, tilt=0.0, length=None):
        ln = length if length is not None else s1 - s0
        b = Part.makeBox(ln, W, T, Vector(0, -W/2, -T/2))
        b.Placement = P.multiply(Placement(Vector(s0, 0, d), Rotation(Vector(0, 1, 0), -tilt)))
        return b
    def elbow(s, d):
        c = Part.makeCylinder(T/2, W, Vector(0, -W/2, 0), Vector(0, 1, 0)); c.Placement = P.multiply(Placement(Vector(s, 0, d), Rotation())); return c
    if abs(d1 - d0) < 1e-6:
        out.append(box(0, L, d0)); return out
    s0, s1 = pa, L - pb
    if s0 > 0: out.append(box(0, s0, d0))
    if s1 < L: out.append(box(s1, L, d1))
    ln = math.hypot(s1 - s0, d1 - d0); tilt = math.degrees(math.atan2(d1 - d0, s1 - s0))
    out.append(box(s0, None, d0, tilt, ln))
    if s0 > 0: out.append(elbow(s0, d0))
    if s1 < L: out.append(elbow(s1, d1))
    return out, tilt
def build(k, name, j0, j1, segs, knuckles, mirror=False):
    tf = frame(k, j0, j1); f = FR[k]['frames'][0]; J = {j: tf(f[j]) for j in f}
    sol = []; info = []
    for a, b, d0, d1, pa, pb in segs:
        r = seg_solid(J[a], J[b], d0, d1, pa, pb)
        if isinstance(r, tuple): sol += r[0]; info.append(f"{a}->{b} {abs(r[1]):.0f} deg")
        else: sol += r
    for j, d in knuckles.items():
        sol.append(Part.makeCylinder(W/2, T, Vector(J[j][0], d - T/2, J[j][1]), Vector(0, 1, 0)))
    sh = sol[0].fuse(sol[1:]).removeSplitter()
    for j, d in knuckles.items():
        if j == "foot": continue
        sh = sh.cut(Part.makeCylinder(HOLE, 300, Vector(J[j][0], -150, J[j][1]), Vector(0, 1, 0)))
    sh = sh.removeSplitter()
    old = doc.getObject(name)
    if old:
        for o in list(old.Group): doc.removeObject(o.Name)
        doc.removeObject(old.Name)
    oldf = doc.getObject(name + "_Shape")
    if oldf: doc.removeObject(oldf.Name)
    body = doc.addObject("PartDesign::Body", name)
    base = doc.addObject("Part::Feature", name + "_Shape"); base.Shape = sh; body.BaseFeature = base; base.Visibility = False
    return body, info
def make_all():
    made = {}
    for k, tag in ((0, "EndLegs"), (1, "MidLegs")):
        D = CFG[k]['DEP']; c = D['6']; IN, OUT = c - (T + G)/2, c + (T + G)/2
        made["D_" + tag] = build(k, "D_" + tag, '6', '7', [('6', '7', OUT, OUT, 0, 0)], {'6': OUT, '7': OUT})
        made["G_" + tag] = build(k, "G_" + tag, '8', '9', [('8', '9', OUT, OUT, 0, 0), ('9', 'foot', OUT, D['foot'], FOOTFLAT, 0)], {'8': OUT, '9': OUT, 'foot': D['foot']})
        made["B_" + tag] = build(k, "B_" + tag, '6', '8', [('6', '8', IN, IN, 0, 0), ('6', '2', IN, BLOCK + T/2, PAD, PAD)], {'6': IN, '8': IN, '2': BLOCK + T/2})
        made["F_" + tag] = build(k, "F_" + tag, '7', '9', [('7', '9', IN, IN, 0, 0), ('7', '4', IN, HORN + T/2, PAD, PAD)], {'7': IN, '9': IN, '4': HORN + T/2})
    doc.recompute()
    lay = {"D_EndLegs": (0, 0), "G_EndLegs": (0, 40), "B_EndLegs": (0, 80), "F_EndLegs": (60, 80),
           "D_MidLegs": (60, 0), "G_MidLegs": (60, 40), "B_MidLegs": (0, 120), "F_MidLegs": (60, 120)}
    for nm, (body, info) in made.items():
        x, z = lay[nm]; body.Placement.Base = Vector(x, 0, z)
        s = body.Shape; print(nm, "valid", s.isValid(), "solids", len(s.Solids), "vol", round(s.Volume, 1), "depth", round(s.BoundBox.YMin, 2), "to", round(s.BoundBox.YMax, 2), *info)
    doc.recompute(); doc.save()
