# Abdomen v2 ("butt"), assembly frame: x along the body (rear face x = 0, abdomen at x < 0), y across (centre 22.75), z up (body underside z 0).
# A rounded egg (superellipse n=3 everywhere), 4 mm walls, hollow, with a flat floor holding a 72 x 62 bay (a 70 x 60 x 25 battery
# fits past the corner rounds), split for a domed lid with a locating lip, a narrow waist (pedicel) to the body, the body's
# 10 mm pointed-arch wire groove carried centred through the waist into the bay, and the tail.
import math, FreeCAD, Part
from FreeCAD import Vector as V
CY = 22.75
XC, ZC = -74.0, 13.5            # egg centre
AF, AB, B, C = 63.0, 66.0, 48.0, 27.0   # plan: an egg of two half-ellipses (front, back) by half-width B; half-height C
N, WALL = 3.0, 4.0              # vertical profile: plan scale (1 - |dz/C|^N)^(1/N), a full dome rounding over at the rim
ZF = 1.0                        # bay floor (flat), bay top for the battery ZF + 25
ZS = ZF + 28.0                  # lid split: 3 above the battery so the lid's lip clears it
BAY = (72.0, 62.0, 25.0)
def se_wire(xc, yc, zc, b, c, n=N, m=48):
    pts = []
    for i in range(m):
        th = 2 * math.pi * i / m; co, si = math.cos(th), math.sin(th)
        pts.append(V(xc, yc + b * math.copysign(abs(co) ** (2 / n), co), zc + c * math.copysign(abs(si) ** (2 / n), si)))
    bs = Part.BSplineCurve(); bs.interpolate(pts, PeriodicFlag=True); return Part.Wire(bs.toShape())
def plan_wire(z, af, ab, b, m=64, ph=0.0):
    pts = []
    for i in range(m):
        th = 2 * math.pi * (i + ph) / m; co, si = math.cos(th), math.sin(th)
        pts.append(V(XC + (af if co > 0 else ab) * co, CY + b * si, z))
    bs = Part.BSplineCurve(); bs.interpolate(pts, PeriodicFlag=True); return Part.Wire(bs.toShape())
def _unit_dome(c, m=61):
    """solid of revolution about z: radius 1 at mid-height, a superellipse (n=N) profile of half-height c."""
    pts = []
    for i in range(m):
        th = -math.pi / 2 + math.pi * i / (m - 1); co, si = math.cos(th), math.sin(th)
        pts.append(V(abs(co) ** (2 / N), 0, c * math.copysign(abs(si) ** (2 / N), si)))
    pts[0] = V(0, 0, -c); pts[-1] = V(0, 0, c)
    bs = Part.BSplineCurve(); bs.interpolate(pts)
    w = Part.Wire([bs.toShape(), Part.makeLine(V(0, 0, c), V(0, 0, -c))])
    return Part.Face(w).revolve(V(0, 0, 0), V(0, 0, 1), 360)
def egg(dw=0.0):
    """plan: two half-ellipses (front AF, back AB) by B; side: the dome profile. Scaled from one revolved solid."""
    af, ab, b, c = AF - dw, AB - dw, B - dw, C - dw
    u = Part.Solid(Part.Shell(_unit_dome(c).Faces)) if True else None
    halves = []
    for sx, x0 in ((af, 0.0), (ab, -1.0)):
        h = u.common(Part.makeBox(1.0, 4, 4 * c, V(x0, -2, -2 * c)))
        m = FreeCAD.Matrix(); m.scale(sx, b, 1.0); h = h.transformGeometry(m)
        halves.append(h)
    e = halves[0].fuse(halves[1]).removeSplitter()
    e.translate(V(XC, CY, ZC)); return e
def waist():
    sec = [(0.5, 18.0, 13.0, 13.0), (-7.0, 13.5, 12.0, 14.0), (-13.0, 13.0, 11.5, 14.5), (-24.0, 20.0, 11.0, 15.0)]   # top at z 26, under the lid split (29), so the lid is only the egg's dome; belly 3 below the body   # belly 3 below the body: meat under the wire tunnel
    return Part.makeLoft([se_wire(x, CY, zc, b, c) for x, b, zc, c in sec], True, False)
def _arch(x1, x0, z0):
    """the body's wire path in section: a 10 mm round channel with a pointed (45 deg) top, centred on y = CY, axis at height z0."""
    L = x0 - x1
    cyl = Part.makeCylinder(5.0, L, V(x1, CY, z0), V(1, 0, 0))
    sq = Part.makeBox(L, 5.0, 5.0, V(x1, 0, 0)); sq.rotate(V(x1, 0, 0), V(1, 0, 0), 45); sq.translate(V(0, CY, z0))
    return cyl.fuse(sq)
def groove():
    # under the waist: open underneath, exactly like the body's groove it continues
    open_part = _arch(-14.0, 0.6, 0.0)
    # into the egg: a closed tunnel, flat bottom level with the bay floor, entering through the front wall (no trench in the floor)
    tun = _arch(-26.0, -12.0, ZF).common(Part.makeBox(14.0, 20, 20, V(-26.0, CY - 10, ZF)))
    return open_part.fuse(tun)
def tail():
    secs = []
    for i in range(9):
        t = i / 8; x = XC - AB + 6 - 30 * t; z = ZC + 2 + 11 * t ** 1.6     # tip stays under the lid split (z 29): the whole tail is on the bowl
        bw, ch = 13.0 * (1 - t) ** 1.1 + 0.4, 9.0 * (1 - t) ** 1.1 + 0.4
        w = se_wire(0, 0, 0, bw, ch, n=2.2)
        ang = math.degrees(math.atan2(11 * 1.6 * max(t, 0.05) ** 0.6, 30))
        w.rotate(V(0, 0, 0), V(0, 1, 0), ang); w.translate(V(x, CY, z)); secs.append(w)   # +ang keeps each section square to the rising path (Codex review)
    return Part.makeLoft(secs, True, False)
def plan_at(z, dw):
    """the egg(dw)'s plan outline at height z, as a face (the egg is a scaled solid of revolution, so this is exact)."""
    c = C - dw; r = (1 - min(abs(z - ZC) / c, 1.0) ** N) ** (1 / N)
    return Part.Face(plan_wire(z, (AF - dw) * r, (AB - dw) * r, (B - dw) * r))
def lid_lip(inner=None):
    # a straight ring hanging 3 below the split, sized from the bowl's opening AT the split (its narrowest point, since the
    # egg narrows going up): 0.3 clearance, 1.8 thick, with a 0.8 lead-in chamfer at the bottom. Codex review 2026-12-08:
    # a lip that followed the egg outward going down was wider than the opening by ~2 mm a side and could not go in.
    o1, o2 = plan_at(ZS, WALL + 0.3), plan_at(ZS, WALL + 2.1)
    ring = o1.cut(o2).extrude(V(0, 0, -3.0))
    lead = o1.cut(plan_at(ZS, WALL + 1.1)).extrude(V(0, 0, -0.8)); lead.translate(V(0, 0, -2.2))
    ring = ring.cut(lead.cut(Part.makeBox(400, 200, 0.0001, V(-300, -100, ZS - 3.0))))
    # a collar above the split, overlapping the lid's own wall by 0.5, so the lip is one piece with the lid
    collar = plan_at(ZS, WALL - 0.5).cut(o2).extrude(V(0, 0, 2.5))
    collar = collar.common(egg(WALL - 0.5))
    return ring.fuse(collar)
def smooth_join(o, xr, radii, tail_join=False):
    """fillet the intersection loop of two fused lofts (picked by x range and size)."""
    if tail_join: jn = [e for e in o.Edges if xr[0] < e.BoundBox.XMin and e.BoundBox.XMax < xr[1] and e.BoundBox.ZLength > 4 and e.BoundBox.XLength < 12]
    else: jn = [e for e in o.Edges if e.BoundBox.XMin > xr[0] and e.BoundBox.XMax < xr[1] and e.BoundBox.YLength > 10]
    for r in radii:
        try:
            f = o.makeFillet(r, jn)
            if f.isValid(): print("smooth_join r", r, "edges", len(jn)); return f
        except Exception: pass
    print("smooth_join: no fillet held, edges", len(jn)); return o
def build():
    outer = smooth_join(egg().fuse(waist()), (-30, -5), (6.0, 5.0, 4.0, 3.0))     # no crease where the waist meets the egg
    outer = smooth_join(outer.fuse(tail()), (XC - AB - 10, XC - AB + 12), (3.0, 2.0, 1.5), tail_join=True)
    inner = egg(WALL)                                          # hollow, 4 mm walls
    hollow = inner.common(Part.makeBox(400, 200, 200, V(-300, -100, ZF)))     # below ZF stays solid: the flat floor
    shell = outer.cut(hollow).cut(groove())
    up = Part.makeBox(400, 200, 200, V(-300, -100, ZS)); dn = Part.makeBox(400, 200, 200, V(-300, -100, ZS - 200))
    bowl = shell.common(dn)
    lid = shell.common(up).fuse(lid_lip(inner))
    out = []
    for s in (bowl, lid):
        try: s = s.removeSplitter()
        except Exception: pass
        out.append(s)
    return out[0], out[1], inner
def bay_box(): return Part.makeBox(*BAY, V(XC - 36, CY - 31, ZF))
def battery(): return Part.makeBox(70, 60, 25, V(XC - 35, CY - 30, ZF))
