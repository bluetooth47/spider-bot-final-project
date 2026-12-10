# Servo bar (side B; side A is its mirror): a rail over the tops of the four servos carrying the joint-2 pivots,
# held to the body by three tabs between the servos. Body coords: x along the body, y out (side B), z up.
import FreeCAD, Part, math
from FreeCAD import Vector
WALL, HORN0, BFACE_GAP = 45.5, 55.0, 0.3           # side wall; horn's inner face (depth 0)
# SX: servo shaft x (8.625 from each end of the 92.25 body, 25 apart). Was 7.375 + 25k until 2026-12-09: the centre of the
# mirrored servo's loose shaft-face bounding box, 1.25 behind the real shaft (Juno's review, finding 2).
J2Z, SERVO_TOP, SX = 13.5 + 25.0, 35.5, [8.625 + 25 * k for k in range(4)]
Y1 = HORN0 + 2.25 - BFACE_GAP                       # rail's outer face: B lies on it 0.3 off
Z0, Z1 = SERVO_TOP + 0.2, J2Z + 4.0                 # rail bottom just over the servos; top 4 above the pivot
X0, X1 = 0.5, 91.75
TAB_X, TAB_W, TAB_Y1, TAB_Z0, TAB_SCREW_Z = [21.125, 46.125, 71.125], 9.0, WALL + 4.5, 20.0, 27.0
def build():
    rail = Part.makeBox(X1 - X0, Y1 - WALL, Z1 - Z0, Vector(X0, WALL, Z0))
    tabs = [Part.makeBox(TAB_W, TAB_Y1 - WALL, Z0 - TAB_Z0 + 0.01, Vector(x - TAB_W / 2, WALL, TAB_Z0)) for x in TAB_X]
    s = rail.fuse(tabs).removeSplitter()
    # round the outer long edges of the rail and the tabs' outer vertical edges and bottoms
    edges = []
    for e in s.Edges:
        b = e.BoundBox
        long_x = b.XLength > 50 and b.YLength < 1e-6 and b.ZLength < 1e-6
        if long_x and abs(b.YMin - Y1) < 1e-6 and abs(b.ZMin - Z1) < 1e-6: edges.append(e)   # outer face, top edge
        if long_x and abs(b.ZMin - Z1) < 1e-6 and abs(b.YMin - WALL) < 1e-6: edges.append(e)   # top inner edge
        if b.ZLength > 5 and b.XLength < 1e-6 and b.YLength < 1e-6 and abs(b.YMin - TAB_Y1) < 1e-6: edges.append(e)
        if b.XLength > 5 and b.XLength < TAB_W + 0.1 and abs(b.ZMin - TAB_Z0) < 1e-6 and abs(b.YMin - TAB_Y1) < 1e-6: edges.append(e)
    try: s = s.makeFillet(1.2, edges)
    except Exception as ex: print("fillet skipped:", ex)
    # the outer face's bottom edge gets a 0.5 chamfer, not the 1.2 fillet: it runs under the joint-2 pivots, where the
    # fillet thinned the wall below the pilot to 0.5 (2026-12-09). Wall under the pilot now 1.7, 1.2 at the face.
    bot = [e for e in s.Edges if e.BoundBox.XLength > 50 and e.BoundBox.YLength < 1e-6 and e.BoundBox.ZLength < 1e-6
           and abs(e.BoundBox.YMin - Y1) < 1e-6 and abs(e.BoundBox.ZMin - Z0) < 1e-6]
    s = s.makeChamfer(0.5, bot)
    # rail ends rounded in plan (x-y): cut the outer corners with a radius
    for x0, sg in ((X0, 1), (X1, -1)):
        r = 3.0; cx = x0 + sg * r
        corner = Part.makeBox(r, r, 50, Vector(x0 if sg > 0 else x0 - r, Y1 - r, 0)).cut(Part.makeCylinder(r, 50, Vector(cx, Y1 - r, 0)))
        s = s.cut(corner)
    # joint-2 pivots: a plain 2.2 pilot right through the rail; the M2.5 x 12 threads straight into the plastic (7.2 mm of
    # thread). No insert pocket: the project uses no heat-set inserts, and the pocket left 1.05 mm of wall under it.
    for x in SX:
        s = s.cut(Part.makeCylinder(1.1, Y1 - WALL + 2, Vector(x, WALL - 1, J2Z), Vector(0, 1, 0)))
    # tab screws into the body: clearance 2.8, head counterbore 5.2 x 1.5 on the tab's outer face
    for x in TAB_X:
        s = s.cut(Part.makeCylinder(1.4, 10, Vector(x, WALL - 1, TAB_SCREW_Z), Vector(0, 1, 0)))
        s = s.cut(Part.makeCylinder(2.6, 1.6, Vector(x, TAB_Y1 - 1.5, TAB_SCREW_Z), Vector(0, 1, 0)))
    return s.removeSplitter()
