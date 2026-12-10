# Servo horn E (2026-12-09, Juno's recommendation 2): a stepped printed crank that lifts F clear of the servo's own screw
# and traps the joint-4 nut, so no screw head sits in the 0.5 mm gap over the servo tower.
# Local frame: origin on the shaft axis at the horn's inner face (assembly y 55.0 on side B), +x toward joint 4,
# +y outward (depth), z in the leg plane. Place it with the leg frame pl(joint 1, joint 4) used for the leg parts.
#   plate  y 0..2.5   : hull of the hub disc r 4.18 and the joint-4 end r 4.5, 6.5 out (tip 11.0 from the shaft)
#   hub    y 0..4.5   : r 4.18; spline socket r 2.5, 3.0 deep (shaft tip at y 3.0); 1.5 cap; 2.3 hole for the servo screw
#                       (its head, about 4 x 1.5, tops out at y 6.0; F's pad is at 7.5)
#   boss   y 0..7.2   : r 3.0 at joint 4, 2.8 hole; hex pocket 5.0 across flats, 2.0 deep, in the inner face: the M2.5 nut
#                       is trapped before the horn goes on. F sits on the boss with a 0.3 gap (inner face y 7.5).
# Joint-4 stack: M2.5 x 12 button head from outside: washer 0.5 + F 4.0 + gap 0.3 + boss 7.2 = 12.0, tip flush with the
# horn's inner face. The socket is modelled as a plain r 2.5 bore (the reference servo's shaft); cut the real spline
# (MG90S, 25 teeth) or test-print a hub on a servo before printing all eight.
#
# Review fixes (Fable review, 2026-12-09):
# - The tip hit the abdomen bowl's r 3 front corner when the crank points back (leg 1, 0.1 deep; 0.5 with the bowl's
#   rail play). The abdomen is not to be changed, so the horn gets a RELIEF: a 45-degree cone about the SHAFT axis
#   trims the inner face beyond RELIEF_R0 from the shaft (the horn turns, so only distance from the shaft matters).
# - Nut pocket 5.2 across flats x 2.2 deep (was 5.0 x 2.0: no clearance for a 5.0 nut) and turned 30 degrees so flats,
#   not corners, face the socket and the tip (socket wall 1.11 -> 1.40).
import FreeCAD as App, Part, math
V = App.Vector
E, R_HUB, R_TIP, T_PLATE, H_HUB, H_BOSS, R_BOSS = 6.5, 4.18, 4.5, 2.5, 4.5, 7.2, 3.0
R_SHAFT, SOCKET, R_SCREW, R_J4 = 2.5, 3.0, 1.15, 1.4
HEX_AF, HEX_D, HEX_ROT = globals().get("HEX_AF", 5.2), globals().get("HEX_D", 2.2), globals().get("HEX_ROT", 30.0)
RELIEF_R0 = globals().get("RELIEF_R0", 9.5)       # cone starts this far from the shaft on the inner face, rises 45 deg
def hull2(r1, r2, d, y0, h):
    """plate outline: convex hull of circle r1 at the origin and r2 at (d, 0), extruded along y."""
    a = math.asin((r2 - r1) / d)                                   # tangent angle offset for unequal radii
    def p(cx, r, ang): return V(cx + r * math.cos(ang), y0, r * math.sin(ang))
    up, dn = math.pi / 2 + a, -math.pi / 2 - a
    e1 = Part.makeLine(p(0, r1, up), p(d, r2, up)); e3 = Part.makeLine(p(d, r2, dn), p(0, r1, dn))
    c2 = Part.Arc(p(d, r2, up), p(d, r2, 0), p(d, r2, dn)).toShape(); c1 = Part.Arc(p(0, r1, dn), p(0, r1, math.pi), p(0, r1, up)).toShape()
    return Part.Face(Part.Wire([e1, c2, e3, c1])).extrude(V(0, h, 0))
def build():
    s = hull2(R_HUB, R_TIP, E, 0, T_PLATE)
    s = s.fuse([Part.makeCylinder(R_HUB, H_HUB, V(0, 0, 0), V(0, 1, 0)), Part.makeCylinder(R_BOSS, H_BOSS, V(E, 0, 0), V(0, 1, 0))]).removeSplitter()
    # no edge fillets: the hub (r 4.18) and boss (r 3.0, 6.5 away) overlap by 0.68, so their top rims run into each
    # other's walls and a fillet there leaves a self-intersecting surface
    s = s.cut(Part.makeCylinder(R_SHAFT, SOCKET, V(0, 0, 0), V(0, 1, 0)))                   # spline socket
    s = s.cut(Part.makeCylinder(R_SCREW, H_HUB + 1, V(0, -0.5, 0), V(0, 1, 0)))             # servo screw through the cap
    s = s.cut(Part.makeCylinder(R_J4, H_BOSS + 1, V(E, -0.5, 0), V(0, 1, 0)))               # joint-4 screw
    rc = HEX_AF / math.sqrt(3)
    hexw = Part.makePolygon([V(E + rc * math.cos(math.radians(60 * i + HEX_ROT)), -0.5, rc * math.sin(math.radians(60 * i + HEX_ROT)))
                             for i in range(7)])
    s = s.cut(Part.Face(hexw).extrude(V(0, HEX_D + 0.5, 0)))                                 # trapped nut pocket
    if RELIEF_R0:                                                                             # relief cone, see top
        top = E + R_TIP + 1.0
        prof =Part.makePolygon([V(RELIEF_R0, -1, 0), V(RELIEF_R0, 0, 0), V(top, top - RELIEF_R0, 0), V(top, -1, 0), V(RELIEF_R0, -1, 0)])
        ring = Part.Face(prof).revolve(V(0, 0, 0), V(0, 1, 0), 360)
        s = s.cut(ring)
    return s.removeSplitter()
