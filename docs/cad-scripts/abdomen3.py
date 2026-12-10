# Abdomen v3 (2026-12-08): sloped look "C", flush to the body's rear face, lid underneath,
# twin straight dovetail rails (one per body half). Run inside FreeCAD; build() returns shapes.
# Frame = the assembly's: body x 0..92.25 (front +x), y 0..45.5, z 0..43; abdomen at x < 0.
import FreeCAD as App, Part
from FreeCAD import Vector as V

GAP, WALL, FRONT, TOP, LID = 0.3, 2.0, 6.0, 2.0, 2.0
BX, BY, BZ = 71.0, 61.0, 26.0          # bay (battery 70 x 60 x 25, oversized by the user, + 1 mm)
BEVEL = 3.5                              # interior edges; user allows up to 5, but 5 cuts into an r5-cornered battery
YC = 22.75
HF, HR = 40.0, 30.0                      # outer height at the front face and at the tail
RR, RT, RB = 6.5, 6.5, 1.5               # outer fillets: rear corners, top edges, bottom edges
LEDGE = 0.8                              # lid recess grows past the bay walls by this
LIP_H, LIP_T, LIP_CL = 3.0, 1.0, 0.15    # press-fit lip on the lid, just inside the bay walls
NOTCH_W, NOTCH_H = 14.0, 8.0             # wire notch in the front wall, under the body's cable arch
RAILS = [8.5, 37.0]                      # y of the two rails (body halves meet at y 22.7)
R_NECK, R_HEAD, R_DEPTH, R_Z0, R_Z1 = 7.0, 10.0, 3.5, 2.0, 34.0
# User (2026-12-08): printers do dovetails badly -> LOOSE fit and very aggressive bevels on the sharp
# corners, above all the top of the rail and the top of the slot. Glue is acceptable.
R_CL = 0.5          # play on every face of the slot (was 0.2)
R_CORNER = 1.0      # rail head corners chamfered in the profile
R_TOP = 2.5         # chamfer on the rail's top end (and the slot's closed top, grown by R_CL)
R_BOT = 1.0         # chamfer on the rail's bottom end
S_LIP = 1.0         # chamfer on the slot's lips at the abdomen's front face
S_MOUTH = 1.5       # 45-degree funnel at the slot's mouth (bottom), where the rail's top enters

x0 = -GAP
xb1 = x0 - FRONT; xb0 = xb1 - BX; x1 = xb0 - WALL
W = BY + 2 * WALL

def _isvert(e):
    d = e.Vertexes[-1].Point - e.Vertexes[0].Point
    return abs(d.x) < 1e-6 and abs(d.y) < 1e-6

def outer():
    prof = Part.Face(Part.makePolygon([V(x0, 0, 0), V(x0, 0, HF), V(x1, 0, HR), V(x1, 0, 0), V(x0, 0, 0)]))
    b = prof.extrude(V(0, W, 0)); b.translate(V(0, YC - W / 2, 0))
    b = b.makeFillet(RR, [e for e in b.Edges if _isvert(e) and abs(e.Vertexes[0].Point.x - x1) < 1e-6])
    b = b.makeFillet(3, [e for e in b.Edges if _isvert(e) and abs(e.Vertexes[0].Point.x - x0) < 1e-6])
    onfront = lambda e: abs(e.BoundBox.XMin - x0) < 1e-6 and abs(e.BoundBox.XMax - x0) < 1e-6
    b = b.makeFillet(RT, [e for e in b.Edges if e.BoundBox.ZMin > HR - 0.01 and not onfront(e)])
    return b.makeFillet(RB, [e for e in b.Edges if e.BoundBox.ZMax < 1e-6 and not onfront(e)])

def octagon(grow=0.0, z=0.0):
    c = BEVEL
    pts = [V(xb0 + c, YC - BY / 2, z), V(xb1 - c, YC - BY / 2, z), V(xb1, YC - BY / 2 + c, z), V(xb1, YC + BY / 2 - c, z),
           V(xb1 - c, YC + BY / 2, z), V(xb0 + c, YC + BY / 2, z), V(xb0, YC + BY / 2 - c, z), V(xb0, YC - BY / 2 + c, z)]
    f = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return f if abs(grow) < 1e-9 else f.makeOffset2D(grow, join=2)

def bay():
    p = octagon(z=LID).extrude(V(0, 0, BZ))
    top = [e for e in p.Edges if e.BoundBox.ZMin > LID + BZ - 1e-6]
    return p.makeChamfer(BEVEL, top)

def rail_profile(yc, grow=0.0, z=0.0):
    """Dovetail section in xy at height z: neck R_NECK at the body face (runs 0.4 into the body),
    head R_HEAD at depth R_DEPTH. grow = true offset outward (the slot's play)."""
    xd = -(GAP + R_DEPTH); n, h = R_NECK / 2, R_HEAD / 2
    pts = [V(0.4, yc - n, z), V(xd, yc - h, z), V(xd, yc + h, z), V(0.4, yc + n, z)]
    f = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return f if abs(grow) < 1e-9 else f.makeOffset2D(grow, join=2)

def _end_edges(s, z):
    # every edge of that end except the neck's back edge, which sits inside the body (x >= 0.4)
    return [e for e in s.Edges if abs(e.BoundBox.ZMin - z) < 1e-6 and abs(e.BoundBox.ZMax - z) < 1e-6 and e.BoundBox.XMin < 0.3]

def rail(yc, grow=0.0, z0=R_Z0, z1=R_Z1, top=R_TOP, bot=R_BOT, corner=R_CORNER):
    # order matters: OCC fails if the head corners are chamfered before the ends
    s = rail_profile(yc, grow, z0).extrude(V(0, 0, z1 - z0))
    if top: s = s.makeChamfer(top, _end_edges(s, z1))
    if bot: s = s.makeChamfer(bot, _end_edges(s, z0))
    xd = -(GAP + R_DEPTH) - grow
    if corner:
        s = s.makeChamfer(corner, [e for e in s.Edges if _isvert(e) and e.BoundBox.XMax < xd + 0.01])
    return s

def slot(yc):
    return rail(yc, grow=R_CL, z0=-1.0, z1=R_Z1 + R_CL, top=R_TOP + R_CL, bot=0)

def funnel(yc):
    # the slot section grown by S_MOUTH at the bottom face, narrowing at 45 degrees to the slot by z = S_MOUTH
    return rail(yc, grow=R_CL + S_MOUTH, z0=-1.0, z1=S_MOUTH, top=S_MOUTH, bot=0)

def _bevel_lips(s):
    es = []
    for e in s.Edges:
        b = e.BoundBox
        if abs(b.XMin - x0) < 1e-6 and abs(b.XMax - x0) < 1e-6 and b.ZMax - b.ZMin > 5 and _isvert(e) \
                and any(y - 7 < b.YMin and b.YMax < y + 7 for y in RAILS):   # +-7 keeps the wire notch out
            es.append(e)
    return s.makeChamfer(S_LIP, es) if es else s

def build():
    s = outer()
    s = s.cut(bay())
    s = s.cut(octagon(LEDGE, -0.01).extrude(V(0, 0, LID + 0.01)))
    s = s.cut(Part.makeBox(FRONT + 1.0, NOTCH_W, NOTCH_H, V(xb1 - 0.5, YC - NOTCH_W / 2, -0.01)))
    for y in RAILS:
        s = s.cut(slot(y)).cut(funnel(y))
    bowl = _bevel_lips(s.removeSplitter())
    plate = octagon(LEDGE - 0.15).extrude(V(0, 0, LID))
    lip = octagon(-LIP_CL, LID).extrude(V(0, 0, LIP_H)).cut(octagon(-LIP_CL - LIP_T, LID).extrude(V(0, 0, LIP_H)))
    lid = plate.fuse(lip).removeSplitter()
    return dict(bowl=bowl, lid=lid, railA=rail(RAILS[0]), railB=rail(RAILS[1]))

# Pink hourglass (user, 2026-12-08): a separate flat part glued on top; the abdomen is not changed.
HG_L, HG_W, HG_NECK, HG_T, HG_R = 36.0, 24.0, 3.0, 1.2, 1.0   # length along the top, width, waist, thickness, corner round

def hourglass_flat():
    """Flat on z = 0, centred on the origin, long axis along x. This is how it prints."""
    l, w, n = HG_L / 2, HG_W / 2, HG_NECK / 2
    pts = [V(-l, -w, 0), V(-l, w, 0), V(-0.6, n, 0), V(0.6, n, 0), V(l, w, 0), V(l, -w, 0), V(0.6, -n, 0), V(-0.6, -n, 0)]
    f = Part.Face(Part.makePolygon(pts + [pts[0]]))
    f = f.makeOffset2D(-HG_R, join=0).makeOffset2D(HG_R, join=0)      # round the convex corners
    return f.extrude(V(0, 0, HG_T))

def hourglass_placed():
    """Lying on the sloped top, centred on its flat part."""
    import math
    xs, xe = x1 + RR + 1.0, x0                    # flat stretch of the top (rear fillet to the front edge)
    xc = (xs + xe) / 2
    ang = math.degrees(math.atan2(HF - HR, x0 - x1))
    zc = HR + (xc - x1) * (HF - HR) / (x0 - x1)
    s = hourglass_flat()
    s.rotate(V(0, 0, 0), V(0, 1, 0), -ang)
    s.translate(V(xc, YC, zc))
    return s
