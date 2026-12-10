"""Build the hat (mock-up 46) headless: Hat_Base, Hat_Shell, reference parts, BREPs, FCStd, STLs, checks C1/C2.

Run (only like this):
  systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=8G -p CPUWeight=20 \
      freecadcmd /home/null/Projects/spider-bot/docs/cad-scripts/hat_build.py

Environment switches (pass with systemd-run --setenv=NAME=value):
  HAT_OVERWRITE=1   allow overwriting cad/spoide_hat.FCStd and print/hat_*.stl (default: refuse if any exists)
  HAT_TMP_ONLY=1    write everything to /tmp/hat/out only (FCStd, STLs, check text); project files untouched
  HAT_BRIM_POLY=1   build the brim profile as a polyline instead of a BSpline (fallback)
  HAT_NO_CHECKS=1   skip C1/C2
Every number comes from hat_params.py next to this file.
"""
import os
import math
import traceback

import FreeCAD as App
import Part
import Mesh
import MeshPart

V = App.Vector
PROJECT = os.environ.get("HAT_PROJECT", "/home/null/Projects/spider-bot")
PARAMS = os.path.join(PROJECT, "docs/cad-scripts/hat_params.py")
OUT = "/tmp/hat/out"

_ns = {}
exec(open(PARAMS).read(), _ns)


class _P:
    pass


P = _P()
for _k, _v in _ns.items():
    if not _k.startswith("__"):
        setattr(P, _k, _v)

OVERWRITE = os.environ.get("HAT_OVERWRITE") == "1"
TMP_ONLY = os.environ.get("HAT_TMP_ONLY") == "1"
BRIM_POLY = os.environ.get("HAT_BRIM_POLY") == "1"
NO_CHECKS = os.environ.get("HAT_NO_CHECKS") == "1"

if TMP_ONLY:
    FCSTD = os.path.join(OUT, "spoide_hat.FCStd")
    STL_BASE = os.path.join(OUT, "hat_base.stl")
    STL_SHELL = os.path.join(OUT, "hat_shell.stl")
    CHECKS = os.path.join(OUT, "A-c1-c2.txt")
else:
    FCSTD = os.path.join(PROJECT, "cad/spoide_hat.FCStd")
    STL_BASE = os.path.join(PROJECT, "print/hat_base.stl")
    STL_SHELL = os.path.join(PROJECT, "print/hat_shell.stl")
    CHECKS = os.path.join(PROJECT, "docs/handoff-2026-12-09/hat-checks/A-c1-c2.txt")

LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def f3(v):
    return "%.4f" % v


# ====================================================================== primitives
def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def prism_xz(pts, y0, y1):
    """Polygon (x, z) in the plane y = y0, extruded to y1."""
    w = Part.makePolygon([V(x, y0, z) for x, z in pts] + [V(pts[0][0], y0, pts[0][1])])
    return Part.Face(w).extrude(V(0, y1 - y0, 0))


def prism_yz(pts, x0, x1):
    """Polygon (y, z) in the plane x = x0, extruded to x1."""
    w = Part.makePolygon([V(x0, y, z) for y, z in pts] + [V(x0, pts[0][0], pts[0][1])])
    return Part.Face(w).extrude(V(x1 - x0, 0, 0))


def cyl_x(r, x0, x1, y, z):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def one_solid(s, name):
    s = s.removeSplitter()
    if len(s.Solids) != 1:
        log("WARNING %s has %d solids" % (name, len(s.Solids)))
        return s
    return s.Solids[0]


# ====================================================================== base
def build_base():
    b = box(P.BASE_X[0], P.BASE_X[1], P.BASE_Y[0], P.BASE_Y[1], P.BASE_Z[0], P.BASE_Z[1])
    b = b.cut(box(P.CAV_X[0], P.CAV_X[1], P.CAV_Y[0], P.CAV_Y[1], P.CAV_Z[0], P.CAV_Z[1] + 1.0))
    adds = [box(x0, x1, P.RIB_Y[0], P.RIB_Y[1], P.RIB_Z[0] - 0.1, P.RIB_Z[1]) for x0, x1 in P.RIB_XS]
    # lips: profile in x-z with the 0.6 chamfer on the top outer edge; foot sunk 0.5 into the rim (same result)
    c, zt, zb = P.LIP_CHAMFER, P.LIP_Z[1], P.LIP_Z[0] - 0.5
    r0, r1 = P.LIP_REAR_X
    adds.append(prism_xz([(r0, zb), (r0, zt - c), (r0 + c, zt), (r1, zt), (r1, zb)], P.LIP_Y[0], P.LIP_Y[1]))
    f0, f1 = P.LIP_FRONT_X
    adds.append(prism_xz([(f0, zb), (f0, zt), (f1 - c, zt), (f1, zt - c), (f1, zb)], P.LIP_Y[0], P.LIP_Y[1]))
    # crush ribs, 0.2 proud of the lip's outer face, overlapping 0.1 into the lip, foot sunk into the rim
    for yc in P.CRUSH_Y:
        y0, y1 = yc - P.CRUSH_W / 2, yc + P.CRUSH_W / 2
        adds.append(box(r0 - P.CRUSH_PROUD, r0 + 0.1, y0, y1, P.CRUSH_Z[0] - 0.5, P.CRUSH_Z[1]))
        adds.append(box(f1 - 0.1, f1 + P.CRUSH_PROUD, y0, y1, P.CRUSH_Z[0] - 0.5, P.CRUSH_Z[1]))
    b = b.fuse(adds)
    cuts = [box(P.WINDOW_X[0] - 0.5, P.WINDOW_X[1] + 0.3, P.WINDOW_Y[0], P.WINDOW_Y[1], P.WINDOW_Z[0], P.WINDOW_Z[1])]
    for y, z in P.EYE_CENTRES:
        cuts.append(cyl_x(P.EYE_D / 2, P.CAV_X[1] - 0.5, P.BASE_X[1] + 0.5, y, z))
    cx, cy = P.CABLE_XY
    cuts.append(Part.makeCylinder(P.CABLE_D / 2, P.CABLE_CUT_Z[1] - P.CABLE_CUT_Z[0], V(cx, cy, P.CABLE_CUT_Z[0]), V(0, 0, 1)))
    b = b.cut(cuts)
    return one_solid(b, "Hat_Base")


# ====================================================================== shell pieces
def build_brim(poly=False):
    n = P.BRIM_NPTS
    x0, x1 = P.BRIM_EXTRUDE_X
    us = [-P.BRIM_U_RANGE + 2 * P.BRIM_U_RANGE * i / (n - 1) for i in range(n)]
    under = [V(x0, P.CL_Y + P.BRIM_B * u, P.brim_under_z(P.CL_Y + P.BRIM_B * u)) for u in us]
    top = [p + V(0, 0, P.BRIM_T) for p in under]
    if poly:
        pts = under + list(reversed(top)) + [under[0]]
        face = Part.Face(Part.makePolygon(pts))
    else:
        c1 = Part.BSplineCurve()
        c1.interpolate(under)
        c2 = Part.BSplineCurve()
        c2.interpolate(list(reversed(top)))
        edges = [c1.toShape(), Part.makeLine(under[-1], top[-1]), c2.toShape(), Part.makeLine(top[0], under[0])]
        face = Part.Face(Part.Wire(edges))
    slab = face.extrude(V(x1 - x0, 0, 0))
    ell = Part.Ellipse(V(P.BRIM_C[0], P.BRIM_C[1], P.BRIM_CYL_Z[0]), P.BRIM_A, P.BRIM_B)
    ecyl = Part.Face(Part.Wire([ell.toShape()])).extrude(V(0, 0, P.BRIM_CYL_Z[1] - P.BRIM_CYL_Z[0]))
    return one_solid(slab.common(ecyl), "brim")


def build_crown_outer():
    a = prism_xz(P.CROWN_SIDE, *P.CROWN_SIDE_SWEEP_Y)
    b = prism_yz(P.CROWN_FRONT, *P.CROWN_FRONT_SWEEP_X)
    return one_solid(a.common(b), "crown_outer")


def build_cavity():
    a = prism_xz(P.CROWN_SIDE_IN, *P.CROWN_SIDE_SWEEP_Y)
    b = prism_yz(P.CROWN_FRONT_IN, *P.CROWN_FRONT_SWEEP_X)
    return one_solid(a.common(b), "cavity")


def build_fork(cavity):
    f = box(P.FORK_X[0], P.FORK_X[1], -10, 60, P.SEAT_Z, 80).common(cavity)
    return one_solid(f, "fork")


def build_plate(cavity):
    p = box(P.PLATE_X[0], P.PLATE_X[1], -10, 60, P.SEAT_Z, 80).common(cavity)
    return one_solid(p, "plate")


def build_concho():
    # starts 0.35 inside the front wall (x 91.9) so the fuse has overlap; outside x 92.25 it is the brief's cylinder
    c = cyl_x(P.CONCHO_R, P.CONCHO_X[0] - 0.35, P.CONCHO_X[1], P.LENS_AXIS[0], P.LENS_AXIS[1])
    rim = [e for e in c.Edges if isinstance(e.Curve, Part.Circle) and abs(e.Curve.Center.x - P.CONCHO_X[1]) < 1e-6]
    return c.makeChamfer(P.CONCHO_CHAMFER, rim)


def slot_tools():
    xa, xb = P.FORK_X[0] - 0.25, P.FORK_X[1]      # behind the fork is open cavity; front stops at the fork face
    y0, y1 = P.SLOT_Y
    yc, zc = P.SLOT_TOP_C
    z0 = P.SLOT_CUT_Z0
    h = P.LEADIN_H
    t = [box(xa, xb, y0, y1, z0, zc),
         cyl_x(P.SLOT_R, xa, xb, yc, zc)]
    # 45 deg lead-in: line (y0 - h, 52) -> (y0, 52 + h), carried below the seat along the same line
    d = P.SEAT_Z - z0
    t.append(prism_yz([(y0 - h - d, z0), (y0, P.SEAT_Z + h), (y0 + 0.5, P.SEAT_Z + h), (y0 + 0.5, z0)], xa, xb))
    t.append(prism_yz([(y1 - 0.5, z0), (y1 - 0.5, P.SEAT_Z + h), (y1, P.SEAT_Z + h), (y1 + h + d, z0)], xa, xb))
    return t


def notch_tool():
    return box(P.PLATE_X[0] - 0.25, P.PLATE_X[1] + 0.25, P.NOTCH_Y[0], P.NOTCH_Y[1], P.SLOT_CUT_Z0, P.NOTCH_TOP_Z)


def lens_cone_tool():
    (xa, xb), (ra, rb), e = P.LENS_CONE_X, P.LENS_CONE_R, P.LENS_CONE_EXT
    k = (rb - ra) / (xb - xa)
    return Part.makeCone(ra - k * e, rb + k * e, (xb - xa) + 2 * e, V(xa - e, P.LENS_AXIS[0], P.LENS_AXIS[1]), V(1, 0, 0))


def rabbet_tools():
    return [prism_xz(P.RABBET_REAR, *P.RABBET_Y), prism_xz(P.RABBET_FRONT, *P.RABBET_Y)]


def build_shell():
    brim_mode = "polyline" if BRIM_POLY else "bspline"
    pieces = {}
    pieces["brim"] = build_brim(BRIM_POLY)
    pieces["crown_outer"] = build_crown_outer()
    pieces["cavity"] = build_cavity()
    pieces["fork"] = build_fork(pieces["cavity"])
    pieces["plate"] = build_plate(pieces["cavity"])
    concho = build_concho()
    s = pieces["brim"].fuse(pieces["crown_outer"])
    s = s.cut(pieces["cavity"])
    s = s.fuse([pieces["fork"], pieces["plate"], concho])
    s = s.cut(slot_tools() + [notch_tool(), lens_cone_tool()] + rabbet_tools())
    shell = one_solid(s, "Hat_Shell")
    ok = shell.isValid() and len(shell.Solids) == 1
    if not ok and not BRIM_POLY:
        log("BSpline brim gave an invalid shell: falling back to the polyline brim")
        pieces["brim"] = build_brim(True)
        brim_mode = "polyline (fallback)"
        s = pieces["brim"].fuse(pieces["crown_outer"]).cut(pieces["cavity"])
        s = s.fuse([pieces["fork"], pieces["plate"], concho])
        s = s.cut(slot_tools() + [notch_tool(), lens_cone_tool()] + rabbet_tools())
        shell = one_solid(s, "Hat_Shell")
    return shell, pieces, brim_mode


# ====================================================================== references
def tf_matrix(rows):
    m = App.Matrix()
    m.A11, m.A12, m.A13, m.A14 = rows[0]
    m.A21, m.A22, m.A23, m.A24 = rows[1]
    m.A31, m.A32, m.A33, m.A34 = rows[2]
    return m


def baked(obj, rows):
    s = obj.Shape.copy()
    s.Placement = App.Placement()
    s.transformShape(tf_matrix(rows).multiply(obj.getGlobalPlacement().toMatrix()), True)
    return s


def build_refs():
    xdoc = App.openDocument(P.XIAO_FILE)
    try:
        top = xdoc.getObject(P.XIAO_TOP)
        board = []
        excluded = []

        def count_excl(o):
            kids = list(getattr(o, "Group", []) or [])
            if kids:
                for k in kids:
                    count_excl(k)
            elif hasattr(o, "Shape") and not o.Shape.isNull():
                excluded.append(len(o.Shape.Solids))

        def walk(o):
            if o.Name in P.XIAO_EXCLUDE:
                count_excl(o)
                return
            kids = list(getattr(o, "Group", []) or [])
            if kids:
                for k in kids:
                    walk(k)
            elif hasattr(o, "Shape") and not o.Shape.isNull() and o.Shape.Solids:
                board.append(baked(o, P.BOARD_TF))

        walk(top)
        ref_board = Part.makeCompound(board)
        ref_camera = Part.makeCompound([baked(xdoc.getObject(n), P.CAMERA_TF) for n in P.CAMERA_OBJS])
        cam_body = baked(xdoc.getObject(P.CAMERA_OBJS[0]), P.CAMERA_TF)
        cam_lens = baked(xdoc.getObject(P.CAMERA_OBJS[1]), P.CAMERA_TF)
        ref_tail = baked(xdoc.getObject(P.TAIL_OBJ), P.BOARD_TF)
    finally:
        App.closeDocument(xdoc.Name)     # never saved
    leds = []
    r = P.LED_D / 2
    back = P.LED_TIP_X - P.LED_LEN
    for y, z in P.LED_CENTRES:
        body = cyl_x(r, back, P.LED_TIP_X - r, y, z)
        tip = Part.makeSphere(r, V(P.LED_TIP_X - r, y, z))
        fl = cyl_x(P.LED_FLANGE_D / 2, back, back + P.LED_FLANGE_T, y, z)
        leds.append(one_solid(body.fuse([tip, fl]), "LED"))
    ref_leds = Part.makeCompound(leds)
    return {"ref_board": ref_board, "ref_camera": ref_camera, "ref_tail": ref_tail, "ref_leds": ref_leds,
            "_cam_body": cam_body, "_cam_lens": cam_lens, "_nboard": len(board), "_nexcl": sum(excluded)}


# ====================================================================== measuring helpers
def ray(shape, p, d, L):
    """Intervals (t0, t1) along p + t d, t in 0..L, that lie inside the solid."""
    d = V(d).normalize()
    seg = Part.LineSegment(p, p + d * L).toShape()
    out = []
    for e in shape.common(seg).Edges:
        a = (e.Vertexes[0].Point - p).dot(d)
        b = (e.Vertexes[-1].Point - p).dot(d)
        out.append((min(a, b), max(a, b)))
    out.sort()
    # merge touching pieces
    m = []
    for a, b in out:
        if m and a - m[-1][1] < 1e-7:
            m[-1] = (m[-1][0], max(b, m[-1][1]))
        else:
            m.append((a, b))
    return m


def ray_abs(shape, p, d, L, axis):
    """Intervals in absolute coordinate 'axis' (0 x, 1 y, 2 z) for an axis-aligned ray from p."""
    iv = ray(shape, p, d, L)
    s = 1 if [d.x, d.y, d.z][axis] > 0 else -1
    base = [p.x, p.y, p.z][axis]
    res = [tuple(sorted((base + s * a, base + s * b))) for a, b in iv]
    res.sort()
    return res


def gap_around(iv, c):
    """The open gap (a, b) between consecutive solid intervals that contains coordinate c."""
    for i in range(len(iv) - 1):
        if iv[i][1] <= c <= iv[i + 1][0]:
            return iv[i][1], iv[i + 1][0]
    return None


def fmt_iv(iv):
    return "[" + ", ".join("%.4f..%.4f" % ab for ab in iv) + "]"


def planes(shape, axis):
    """Planar faces with normal along axis: sorted list of (position, area, bbox string)."""
    ax = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)][axis]
    res = []
    for f in shape.Faces:
        if isinstance(f.Surface, Part.Plane) and abs(abs(f.Surface.Axis.dot(ax)) - 1) < 1e-9:
            pos = [f.Surface.Position.x, f.Surface.Position.y, f.Surface.Position.z][axis]
            res.append((round(pos, 6), f.Area, f.BoundBox))
    res.sort(key=lambda r: r[0])
    return res


def plane_positions(shape, axis):
    seen = {}
    for pos, area, bb in planes(shape, axis):
        seen[pos] = seen.get(pos, 0.0) + area
    return ", ".join("%.4f(%.2f)" % (k, v) for k, v in sorted(seen.items()))


def cylinders(shape, axis_vec):
    res = []
    for f in shape.Faces:
        su = f.Surface
        if isinstance(su, Part.Cylinder) and abs(abs(su.Axis.dot(axis_vec)) - 1) < 1e-9:
            res.append((su.Radius, su.Center, f))
    return res


def bbs(b):
    return "x %.4f..%.4f  y %.4f..%.4f  z %.4f..%.4f" % (b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax)


def check_line(label, measured, expected, tol=0.01):
    ok = abs(measured - expected) <= tol
    log("  %-58s measured %10.4f  expected %10.4f  %s" % (label, measured, expected, "ok" if ok else "MISMATCH"))
    return ok


def inside(shape, p):
    return shape.isInside(p, 1e-7, True)


# ====================================================================== C1
def c1_shape(name, s):
    log("C1 %s" % name)
    log("  isValid %s" % s.isValid())
    log("  solids %d  shells %d  shell closed %s" % (len(s.Solids), len(s.Shells), [sh.isClosed() for sh in s.Shells]))
    log("  volume %.4f  area %.4f  faces %d" % (s.Volume, s.Area, len(s.Faces)))
    try:
        r = s.check(True)
        log("  check(True): no error raised (returned %r)" % (r,))
    except Exception as e:
        log("  check(True) EXCEPTION: %s" % str(e).replace("\n", " | "))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=P.MESH_LIN, AngularDeflection=P.MESH_ANG, Relative=False)
    log("  mesh 0.03: facets %d  isSolid %s  hasNonManifolds %s  self-intersections %d  volume %.4f" % (
        m.CountFacets, m.isSolid(), m.hasNonManifolds(), len(m.getSelfIntersections()), m.Volume))


def c1_stl(name, path, cad_volume, cad_bb, dz):
    m = Mesh.Mesh(path)
    b = m.BoundBox
    log("C1 STL %s (%s, %d bytes)" % (name, path, os.path.getsize(path)))
    log("  facets %d  closed(isSolid) %s  hasNonManifolds %s  self-intersections %d" % (
        m.CountFacets, m.isSolid(), m.hasNonManifolds(), len(m.getSelfIntersections())))
    log("  volume %.4f vs CAD %.4f  diff %.4f = %.4f percent" % (m.Volume, cad_volume, m.Volume - cad_volume,
                                                                  100 * (m.Volume - cad_volume) / cad_volume))
    log("  bbox %s" % bbs(b))
    log("  CAD bbox moved by z %.2f: x %.4f..%.4f  y %.4f..%.4f  z %.4f..%.4f" % (
        dz, cad_bb.XMin, cad_bb.XMax, cad_bb.YMin, cad_bb.YMax, cad_bb.ZMin + dz, cad_bb.ZMax + dz))
    log("  lowest z %.6f (expect 0)" % b.ZMin)


# ====================================================================== C2 base
def c2_base(b):
    log("C2 Hat_Base (read from the solid)")
    bb = b.BoundBox
    log("  bbox %s   (expect x 62.80..92.25 y 0.25..45.25 z 38..53.5 incl. lips)" % bbs(bb))
    for lab, m, e in [("bbox x min", bb.XMin, 62.8), ("bbox x max", bb.XMax, 92.25), ("bbox y min", bb.YMin, 0.25),
                      ("bbox y max", bb.YMax, 45.25), ("bbox z min", bb.ZMin, 38.0), ("bbox z max (lip top)", bb.ZMax, 53.5)]:
        check_line(lab, m, e)
    log("  planar faces normal x at: %s" % plane_positions(b, 0))
    log("  planar faces normal y at: %s" % plane_positions(b, 1))
    log("  planar faces normal z at: %s" % plane_positions(b, 2))
    px = set(pl[0] for pl in planes(b, 0)); py = set(pl[0] for pl in planes(b, 1)); pz = set(pl[0] for pl in planes(b, 2))
    for lab, a, c, e, ps in (("rear wall from faces x 62.80 / 64.60", 62.8, 64.6, 1.8, px),
                             ("front wall from faces x 89.85 / 92.25", 89.85, 92.25, 2.4, px),
                             ("side wall from faces y 0.25 / 2.05", 0.25, 2.05, 1.8, py),
                             ("side wall from faces y 43.45 / 45.25", 43.45, 45.25, 1.8, py),
                             ("floor from faces z 38.0 / 39.6", 38.0, 39.6, 1.6, pz)):
        if a in ps and c in ps:
            check_line(lab, c - a, e)
        else:
            log("  %s: face missing (found %s)" % (lab, sorted(ps)))
    iv = ray_abs(b, V(60, 5, 45), V(1, 0, 0), 40, 0)
    log("  ray +x at (y 5, z 45): %s" % fmt_iv(iv))
    check_line("rear wall (ray)", iv[0][1] - iv[0][0], 1.8)
    check_line("front wall (ray)", iv[-1][1] - iv[-1][0], 2.4)
    iv = ray_abs(b, V(75, -2, 45), V(0, 1, 0), 50, 1)
    log("  ray +y at (x 75, z 45): %s" % fmt_iv(iv))
    check_line("side wall y- (ray)", iv[0][1] - iv[0][0], 1.8)
    check_line("side wall y+ (ray)", iv[-1][1] - iv[-1][0], 1.8)
    iv = ray_abs(b, V(75, 22.75, 30), V(0, 0, 1), 30, 2)
    log("  ray +z at (x 75, y 22.75): %s" % fmt_iv(iv))
    check_line("floor (ray)", iv[0][1] - iv[0][0], 1.6)
    # ribs
    iv = ray_abs(b, V(70.05, 15, 30), V(0, 0, 1), 30, 2)
    log("  ray +z at (70.05, 15) through rear rib: %s" % fmt_iv(iv))
    check_line("rear rib top z", iv[0][1], 42.1)
    iv = ray_abs(b, V(88.05, 15, 30), V(0, 0, 1), 30, 2)
    log("  ray +z at (88.05, 15) through front rib: %s" % fmt_iv(iv))
    check_line("front rib top z", iv[0][1], 42.1)
    iv = ray_abs(b, V(60, 15, 41), V(1, 0, 0), 40, 0)
    log("  ray +x at (y 15, z 41): %s   (expect rib x 69.05..71.05, 87.05..89.05)" % fmt_iv(iv))
    check_line("rear rib x0", iv[1][0], 69.05); check_line("rear rib x1", iv[1][1], 71.05)
    check_line("front rib x0", iv[2][0], 87.05); check_line("front rib x1", iv[2][1], 89.05)
    iv = ray_abs(b, V(88.05, 5, 41), V(0, 1, 0), 35, 1)
    log("  ray +y at (x 88.05, z 41) front rib: %s" % fmt_iv(iv))
    check_line("front rib y0", iv[0][0], 13.35); check_line("front rib y1", iv[0][1], 32.15)
    iv = ray_abs(b, V(70.05, 5, 41), V(0, 1, 0), 35, 1)
    hc = math.sqrt(3.0 ** 2 - (70.05 - 71.0) ** 2)
    log("  ray +y at (x 70.05, z 41) rear rib: %s  (expect 13.35..%.4f, %.4f..32.15: cut by the cable hole)" % (
        fmt_iv(iv), 22.75 - hc, 22.75 + hc))
    check_line("rear rib y0", iv[0][0], 13.35); check_line("rear rib y1", iv[-1][1], 32.15)
    # window
    iv = ray_abs(b, V(63.7, -2, 46), V(0, 1, 0), 50, 1)
    log("  ray +y at (x 63.7, z 46) rear wall: %s" % fmt_iv(iv))
    check_line("window y0", iv[0][1], 16.25); check_line("window y1", iv[1][0], 29.25)
    iv = ray_abs(b, V(63.7, 22.75, 30), V(0, 0, 1), 30, 2)
    log("  ray +z at (63.7, 22.75) rear wall: %s" % fmt_iv(iv))
    check_line("window z0", iv[0][1], 41.0); check_line("window z1", iv[1][0], 51.0)
    iv = ray_abs(b, V(60, 22.75, 46), V(1, 0, 0), 10, 0)
    log("  ray +x at (y 22.75, z 46) through window: %s (expect nothing before x 64.6 cavity)" % fmt_iv(iv))
    # eye holes
    cx = cylinders(b, V(1, 0, 0))
    log("  cylinders axis x: %s" % ["r %.4f at (y %.4f, z %.4f)" % (r, c.y, c.z) for r, c, f in cx])
    for (ye, ze) in P.EYE_CENTRES:
        hit = [r for r, c, f in cx if abs(c.y - ye) < 1e-6 and abs(c.z - ze) < 1e-6]
        log("  eye hole at (%.2f, %.2f): %s" % (ye, ze, "r %.4f ok" % hit[0] if hit and abs(hit[0] - 2.5) < 1e-6 else "MISMATCH %s" % hit))
        iv = ray_abs(b, V(85, ye, ze), V(1, 0, 0), 10, 0)
        log("    ray +x along the eye axis: %s (expect empty: open through the front wall)" % fmt_iv(iv))
    cz = cylinders(b, V(0, 0, 1))
    log("  cylinders axis z: %s" % ["r %.4f at (x %.4f, y %.4f) z %.3f..%.3f" % (r, c.x, c.y, f.BoundBox.ZMin, f.BoundBox.ZMax) for r, c, f in cz])
    ok = [1 for r, c, f in cz if abs(r - 3.0) < 1e-6 and abs(c.x - 71) < 1e-6 and abs(c.y - 22.75) < 1e-6]
    log("  cable hole r 3.0 axis z at (71, 22.75): %s" % ("ok" if ok else "MISMATCH"))
    for z in (38.8, 41.0):
        log("  point (71, 22.75, %.1f) inside solid: %s (expect False)" % (z, inside(b, V(71, 22.75, z))))
    iv = ray_abs(b, V(71, 22.75, 30), V(0, 0, 1), 30, 2)
    log("  ray +z along the cable axis: %s (expect empty)" % fmt_iv(iv))
    # lips
    iv = ray_abs(b, V(60, 18, 52.5), V(1, 0, 0), 40, 0)
    log("  ray +x at (y 18, z 52.5): %s  (expect rear lip 63.60..64.60, front 89.85..90.85)" % fmt_iv(iv))
    check_line("rear lip x0", iv[0][0], 63.6); check_line("rear lip x1", iv[0][1], 64.6)
    check_line("front lip x0", iv[1][0], 89.85); check_line("front lip x1", iv[1][1], 90.85)
    iv = ray_abs(b, V(60, 18, 53.3), V(1, 0, 0), 40, 0)
    log("  ray +x at (y 18, z 53.3) through the chamfers: %s  (expect 64.00..64.60, 89.85..90.45)" % fmt_iv(iv))
    check_line("rear lip at z 53.3 x0 (chamfer)", iv[0][0], 64.0); check_line("front lip at z 53.3 x1 (chamfer)", iv[1][1], 90.45)
    for xl, xt, lab in ((64.1, 64.4, "rear"), (90.35, 90.05, "front")):
        iv = ray_abs(b, V(xl, 0, 53.0), V(0, 1, 0), 46, 1)
        log("  ray +y at (x %.2f, z 53.0) %s lip: %s" % (xl, lab, fmt_iv(iv)))
        check_line("%s lip y0" % lab, iv[0][0], 11.65); check_line("%s lip y1" % lab, iv[0][1], 33.85)
        iv = ray_abs(b, V(xt, 13.0, 30), V(0, 0, 1), 30, 2)
        log("  ray +z at (%.2f, 13.0) (flat top of the %s lip, outside the chamfer): %s" % (xt, lab, fmt_iv(iv)))
        check_line("%s lip top z" % lab, iv[-1][1], 53.5)
        check_line("%s lip height above rim 52" % lab, iv[-1][1] - 52.0, 1.5)
    # crush ribs
    for xr, lab, face_x in ((63.5, "rear", 63.4), (90.95, "front", 91.05)):
        iv = ray_abs(b, V(xr, 0, 52.5), V(0, 1, 0), 46, 1)
        log("  ray +y at (x %.2f, z 52.5) %s crush ribs: %s" % (xr, lab, fmt_iv(iv)))
        log("    %s crush rib count %d (expect 3), widths %s" % (lab, len(iv), ["%.4f" % (b1 - a1) for a1, b1 in iv]))
        fx = [pl for pl in planes(b, 0) if abs(pl[0] - face_x) < 1e-6]
        log("    planar faces at x %.2f: %d, z ranges %s" % (face_x, len(fx), ["%.3f..%.3f" % (q[2].ZMin, q[2].ZMax) for q in fx]))
    for yc in P.CRUSH_Y:
        iv = ray_abs(b, V(60, yc, 52.5), V(1, 0, 0), 40, 0)
        log("  ray +x at (y %.2f, z 52.5): %s" % (yc, fmt_iv(iv)))
        check_line("  rear rib proud (63.60 - start)", 63.6 - iv[0][0], 0.2)
        check_line("  front rib proud (end - 90.85)", iv[-1][1] - 90.85, 0.2)
        iv = ray_abs(b, V(63.5, yc, 50), V(0, 0, 1), 6, 2)
        log("    ray +z at (63.5, %.2f) through rear rib: %s (rib top expect 52.9)" % (yc, fmt_iv(iv)))


# ====================================================================== C2 shell
def nearest_face_normal(shape, p, zmin=None):
    best = None
    vx = Part.Vertex(p)
    for f in shape.Faces:
        if zmin is not None and f.BoundBox.ZMax < zmin:
            continue
        d = f.distToShape(vx)[0]
        if best is None or d < best[0]:
            best = (d, f)
    f = best[1]
    u, v = f.Surface.parameter(p)
    return f.normalAt(u, v), best[0]


def c2_shell(s, pieces):
    log("C2 Hat_Shell (read from the solid)")
    bb = s.BoundBox
    ob = s.optimalBoundingBox(True, False)
    log("  bbox (BoundBox)        %s" % bbs(bb))
    log("  bbox (optimal, exact)  %s" % bbs(ob))
    tip_top = P.brim_under_z(P.CL_Y - P.BRIM_B) + P.BRIM_T
    log("  (brim tips reach z %.4f at y -3.25/48.75, below the crown top 70.5, so z max is the crown)" % tip_top)
    log("  (both bbox calls are approximate: optimal pads ~0.02; BoundBox follows the triangulation once meshed.")
    log("   Exact extremes measured by rays through the extreme points instead:)")
    ivx = ray_abs(s, V(40, P.CL_Y, 52.9), V(1, 0, 0), 80, 0)
    ztip = P.brim_under_z(P.CL_Y - P.BRIM_B) + P.BRIM_T / 2
    ivy = ray_abs(s, V(P.BRIM_C[0], -10, ztip), V(0, 1, 0), 70, 1)
    log("  ray +x at (y 22.75, z 52.9): %s" % fmt_iv(ivx))
    log("  ray +y at (x 77.525, z %.4f = mid brim at the tips): %s" % (ztip, fmt_iv(ivy)))
    zmin = min(v.Point.z for v in s.Vertexes)
    zmax = max(v.Point.z for v in s.Vertexes)
    for lab, m, e in [("extent x min (ray)", ivx[0][0], 50.525), ("extent x max (ray)", ivx[-1][1], 104.525),
                      ("extent y min (ray)", ivy[0][0], -3.25), ("extent y max (ray)", ivy[-1][1], 48.75),
                      ("extent z min (lowest vertex)", zmin, 52.0), ("extent z max (highest vertex)", zmax, 70.5)]:
        check_line(lab, m, e)
    log("  planar faces normal x at: %s" % plane_positions(s, 0))
    log("  planar faces normal y at: %s" % plane_positions(s, 1))
    log("  planar faces normal z at: %s" % plane_positions(s, 2))
    # brim
    iv = ray_abs(s, V(100, 22.75, 45), V(0, 0, 1), 30, 2)
    log("  ray +z at (100, 22.75): %s" % fmt_iv(iv))
    check_line("brim bottom z at centre line", iv[0][0], 52.0); check_line("brim top z at centre line", iv[0][1], 53.8)
    check_line("brim vertical thickness at centre line", iv[0][1] - iv[0][0], 1.8)
    for y in (-3.2, 48.7):
        iv = ray_abs(s, V(P.BRIM_C[0], y, 45), V(0, 0, 1), 30, 2)
        log("  ray +z at (77.525, %.2f): %s" % (y, fmt_iv(iv)))
        check_line("brim underside z at y %.2f (brim_under_z)" % y, iv[0][0], P.brim_under_z(y))
        check_line("brim vertical thickness at y %.2f" % y, iv[0][1] - iv[0][0], 1.8)
    iv = ray_abs(s, V(85, 22.75, 52.9), V(1, 0, 0), 30, 0)
    log("  ray +x at (y 22.75, z 52.9): %s" % fmt_iv(iv))
    check_line("brim front x", iv[-1][1], 104.525)
    check_line("overhang past the face (brim front - 92.25)", iv[-1][1] - 92.25, 12.275)
    # brim normal thickness at the side tips
    for y in (-3.0, 48.5):
        u = (y - P.CL_Y) / P.BRIM_B
        fp = 4 * P.BRIM_CURL * u ** 3 / P.BRIM_B
        n = V(0, -fp, 1).normalize()
        p0 = V(P.BRIM_C[0], y, P.brim_under_z(y))
        iv = ray(s, p0 - n * 0.5, n, 4.0)
        # exact: shortest distance from the underside point to the brim's top face
        ptop = p0 + V(0, 0, P.BRIM_T)
        topf = min((f for f in s.Faces if f.BoundBox.ZMax > 55), key=lambda f: f.distToShape(Part.Vertex(ptop))[0])
        dmin = topf.distToShape(Part.Vertex(p0))[0]
        log("  brim at (77.525, %.2f), u %.4f, slope %.4f: shortest distance underside point -> top face %.4f;"
            " along the underside normal %.4f; 1.8/sqrt(1+slope^2) = %.4f" % (
                y, u, fp, dmin, iv[0][1] - iv[0][0], 1.8 / math.sqrt(1 + fp * fp)))
    fp1 = 4 * P.BRIM_CURL / P.BRIM_B
    log("  at the very tips (u = +-1, a single point of the ellipse at x 77.525) slope %.4f -> 1.8/sqrt(1+slope^2) = %.4f" % (
        fp1, 1.8 / math.sqrt(1 + fp1 * fp1)))
    # crown front face
    fr = [pl for pl in planes(s, 0) if abs(pl[0] - 92.25) < 1e-6]
    log("  faces in plane x 92.25: %d, z ranges %s" % (len(fr), ["%.3f..%.3f (area %.2f)" % (q[2].ZMin, q[2].ZMax, q[1]) for q in fr]))
    log("  -> front face is a plane with normal exactly +-x (vertical) at x 92.25: %s" % ("ok" if fr else "MISMATCH"))
    # vertices at z 69.7 and 70.5
    v697 = [v.Point for v in s.Vertexes if abs(v.Point.z - 69.7) < 1e-6]
    log("  vertices at z 69.7: x %s  y %s" % (sorted(set(round(p.x, 4) for p in v697)), sorted(set(round(p.y, 4) for p in v697))))
    check_line("rear wall top x at z 69.7 (min vertex x)", min(p.x for p in v697), 64.8)
    check_line("front top x at z 69.7 (max vertex x)", max(p.x for p in v697), 92.25)
    check_line("side wall y- at z 69.7 (min vertex y)", min(p.y for p in v697), 11.75)
    check_line("side wall y+ at z 69.7 (max vertex y)", max(p.y for p in v697), 33.75)
    v705 = [v.Point for v in s.Vertexes if abs(v.Point.z - 70.5) < 1e-6]
    log("  vertices at z 70.5: %s" % sorted(set((round(p.x, 4), round(p.y, 4)) for p in v705)))
    check_line("top z (max vertex z)", max(v.Point.z for v in s.Vertexes), 70.5)
    iv = ray_abs(s, V(78.525, 22.75, 80), V(0, 0, -1), 30, 2)
    log("  ray -z at (78.525, 22.75): %s" % fmt_iv(iv))
    check_line("pinch z at (78.525, 22.75)", iv[-1][1], 68.0)
    # walls at mid-height: along the true normal and horizontally
    zm = 61.75
    walls = []
    # rear: outer face (62.8,53.8)-(64.8,69.7); outward normal (-15.9, 0, 2)/L
    L = math.hypot(15.9, 2.0)
    xo = 62.8 + 2.0 * (zm - 53.8) / 15.9
    walls.append(("rear wall", V(xo, 22.75, zm), V(-15.9 / L, 0, 2 / L)))
    yo = 9.75 + 2.0 * (zm - 53.8) / 15.9
    walls.append(("side wall y-", V(75.0, yo, zm), V(0, -15.9 / L, 2 / L)))
    walls.append(("side wall y+", V(75.0, 45.5 - yo, zm), V(0, 15.9 / L, 2 / L)))
    walls.append(("front wall (in the slot, below the concho)", V(92.25, 19.6, 54.0), V(1, 0, 0)))
    for lab, p, n in walls:
        iv = ray(s, p + n * 2.0, -n, 6.0)
        check_line("%s thickness along normal (ray %s)" % (lab, fmt_iv(iv)), iv[0][1] - iv[0][0], 1.8)
    iv = ray_abs(s, V(60, 22.75, zm), V(1, 0, 0), 40, 0)
    log("  ray +x at (y 22.75, z %.2f): %s  (rear wall horizontal = 1.8*sqrt(1+(2/15.9)^2) = %.4f)" % (
        zm, fmt_iv(iv), 1.8 * L / 15.9))
    iv = ray_abs(s, V(75, -5, zm), V(0, 1, 0), 55, 1)
    log("  ray +y at (x 75, z %.2f): %s" % (zm, fmt_iv(iv)))
    # top: vertical at five points, and along the face normal off the creases
    log("  crown top thickness:")
    for (x, y) in [(70.0, 17.0), (70.0, 28.5), (86.0, 17.0), (86.0, 28.5), (78.525, 22.75)]:
        iv = ray_abs(s, V(x, y, 80), V(0, 0, -1), 20, 2)
        top = iv[-1]
        extra = ""
        if not (abs(x - 78.525) < 1e-6):
            n, dd = nearest_face_normal(s, V(x, y, top[1]), zmin=65)
            ivn = ray(s, V(x, y, top[1]) + n * 0.5, -n, 5.0)
            extra = "; along face normal (%.3f,%.3f,%.3f): %.4f" % (n.x, n.y, n.z, ivn[0][1] - ivn[0][0])
        log("    (%.3f, %.3f): vertical %.4f..%.4f = %.4f%s" % (x, y, top[0], top[1], top[1] - top[0], extra))
    # minimum crown top thickness: exact distance between ceiling faces and outer top faces
    ceil, outer = [], []
    for f in s.Faces:
        c = f.CenterOfMass
        if c.z < 64.0:
            continue
        u, v = f.Surface.parameter(c)
        nz = f.normalAt(u, v).z
        if nz < -0.3:
            ceil.append(f)
        elif nz > 0.3:
            outer.append(f)
    d = Part.makeCompound(outer).distToShape(Part.makeCompound(ceil))
    log("  min distance between the crown's outer top faces (%d) and ceiling faces (%d): %.4f at %s -> %s" % (
        len(outer), len(ceil), d[0], tuple(round(c, 3) for c in d[1][0][0]), tuple(round(c, 3) for c in d[1][0][1])))
    # fork, plate, pocket
    iv = ray_abs(s, V(60, 14.0, 61.0), V(1, 0, 0), 40, 0)
    log("  ray +x at (y 14, z 61): %s  (rear wall, plate 82.55..84.05, fork+front wall 88.25..92.25)" % fmt_iv(iv))
    check_line("back plate x0", iv[1][0], 82.55); check_line("back plate x1", iv[1][1], 84.05)
    check_line("fork back face x", iv[2][0], 88.25); check_line("front wall outer x", iv[2][1], 92.25)
    check_line("pocket between plate and fork", iv[2][0] - iv[1][1], 4.20)
    iv = ray_abs(s, V(86, 22.75, 55.0), V(1, 0, 0), 10, 0)
    log("  ray +x at (y 22.75, z 55) in the slot: %s  (fork absent: wall 90.45.. + concho ..93.45)" % fmt_iv(iv))
    check_line("fork front face / wall inner face x in the slot", iv[0][0], 90.45)
    iv = ray_abs(s, V(89.35, 0, 56.0), V(0, 1, 0), 46, 1)
    log("  ray +y at (x 89.35, z 56) through the fork: %s" % fmt_iv(iv))
    g = gap_around(iv, 22.75)
    check_line("slot y0", g[0], 19.45); check_line("slot y1", g[1], 26.05)
    check_line("slot width", g[1] - g[0], 6.6)
    cx = cylinders(s, V(1, 0, 0))
    log("  cylinders axis x: %s" % ["r %.4f c(y %.4f, z %.4f) x %.3f..%.3f" % (r, c.y, c.z, f.BoundBox.XMin, f.BoundBox.XMax) for r, c, f in cx])
    st = [(r, c, f) for r, c, f in cx if abs(r - 3.3) < 1e-6]
    if st:
        r, c, f = st[0]
        log("  slot round top: r %.4f centre (y %.4f, z %.4f), x %.4f..%.4f  (expect r 3.3 at (22.75, 60), x 88.25..90.45)" % (
            r, c.y, c.z, f.BoundBox.XMin, f.BoundBox.XMax))
    else:
        log("  slot round top: MISMATCH (no r 3.3 cylinder)")
    iv = ray_abs(s, V(89.35, 22.75, 50), V(0, 0, 1), 30, 2)
    log("  ray +z at (89.35, 22.75) in the slot: %s (slot top expect 63.3 = 60 + 3.3)" % fmt_iv(iv))
    vs = sorted(set(round(v.Point.y, 4) for v in s.Vertexes if abs(v.Point.z - 52) < 1e-6 and abs(v.Point.x - 88.25) < 1e-6))
    log("  vertices at x 88.25, z 52 (fork foot bottom): y %s" % vs)
    lead = [y for y in vs if 15 < y < 30]
    if len(lead) >= 2:
        inner = [y for y in lead if 17 < y < 28.5]
        log("  lead-in opening at z 52: candidates %s" % inner)
        ys = [y for y in inner]
        if ys:
            check_line("lead-in width at z 52", max(ys) - min(ys), 9.0)
    iv = ray_abs(s, V(89.0, 0, 52.6), V(0, 1, 0), 46, 1)
    g = gap_around(iv, 22.75)
    log("  ray +y at (x 89.0, z 52.6) fork foot: %s" % fmt_iv(iv))
    check_line("lead-in opening at z 52.6 (9.0 - 2*0.6)", g[1] - g[0], 9.0 - 2 * 0.6)
    iv = ray_abs(s, V(89.0, 0, 52.01), V(0, 1, 0), 46, 1)
    g = gap_around(iv, 22.75)
    log("  ray +y at (x 89.0, z 52.01): %s" % fmt_iv(iv))
    check_line("lead-in opening at z 52.01 (9.0 - 2*0.01)", g[1] - g[0], 9.0 - 2 * 0.01)
    # notch
    iv = ray_abs(s, V(83.3, 0, 55.0), V(0, 1, 0), 46, 1)
    log("  ray +y at (x 83.3, z 55) through the plate: %s" % fmt_iv(iv))
    g = gap_around(iv, 22.75)
    check_line("notch y0", g[0], 16.25); check_line("notch y1", g[1], 29.25)
    iv = ray_abs(s, V(83.3, 22.75, 50), V(0, 0, 1), 30, 2)
    log("  ray +z at (83.3, 22.75): %s" % fmt_iv(iv))
    check_line("notch top z", iv[0][0], 57.5)
    iv = ray_abs(s, V(80, 22.75, 55.0), V(1, 0, 0), 10, 0)
    log("  ray +x at (y 22.75, z 55) through the notch: %s (expect plate absent)" % fmt_iv(iv))
    # concho and lens
    cc = [(r, c, f) for r, c, f in cx if abs(r - 6.5) < 1e-6]
    if cc:
        r, c, f = cc[0]
        log("  concho cylinder r %.4f centre (y %.4f, z %.4f) x %.4f..%.4f" % (r, c.y, c.z, f.BoundBox.XMin, f.BoundBox.XMax))
    else:
        log("  concho: MISMATCH (no r 6.5 cylinder)")
    iv = ray_abs(s, V(85, 22.75, 66.0), V(1, 0, 0), 15, 0)
    log("  ray +x at (y 22.75, z 66): %s" % fmt_iv(iv))
    check_line("concho outer face x", iv[-1][1], 93.45)
    cones = [f for f in s.Faces if isinstance(f.Surface, Part.Cone)]
    for f in cones:
        su = f.Surface
        bx = f.BoundBox
        rad = lambda x: abs(x - su.Apex.x) * abs(math.tan(su.SemiAngle))
        log("  cone face: apex (%.4f, %.4f, %.4f) axis (%.3f,%.3f,%.3f) semi-angle %.4f deg, x %.4f..%.4f, radius from the surface at x %.4f: %.4f, at x %.4f: %.4f" % (
            su.Apex.x, su.Apex.y, su.Apex.z, su.Axis.x, su.Axis.y, su.Axis.z, math.degrees(su.SemiAngle),
            bx.XMin, bx.XMax, bx.XMin, rad(bx.XMin), bx.XMax, rad(bx.XMax)))
        if abs(bx.XMin - 90.45) < 1e-3:
            check_line("lens cone radius at x 90.45 (surface)", rad(90.45), 2.0)
            check_line("lens cone radius at x 93.45 (surface)", rad(93.45), 4.75)
        if abs(bx.XMax - 93.45) < 1e-3 and abs(math.degrees(abs(su.SemiAngle)) - 45) < 1e-6:
            check_line("concho chamfer: radius at x 93.45", rad(93.45), 6.1)
            check_line("concho chamfer: x where it meets r 6.5", bx.XMin, 93.05)
    for x, r_exp in ((90.45, 2.0), (91.5, 2.0 + 1.05 * 2.75 / 3), (93.45, 4.75)):
        xm = x + (0.0005 if x < 91 else -0.0005)
        iv = ray_abs(s, V(xm, 22.75, 50), V(0, 0, 1), 25, 2)
        gap = [(iv[i][1], iv[i + 1][0]) for i in range(len(iv) - 1) if iv[i][1] < 60 < iv[i + 1][0]]
        if gap:
            rr = (gap[0][1] - gap[0][0]) / 2
            log("  lens hole at x %.4f: open z %.4f..%.4f -> r %.4f (expect %.4f at x %.2f)" % (xm, gap[0][0], gap[0][1], rr, r_exp, x))
        else:
            log("  lens hole at x %.4f: ray %s (no gap around z 60?)" % (xm, fmt_iv(iv)))
    iv = ray_abs(s, V(85, 22.75, 60), V(1, 0, 0), 15, 0)
    log("  ray +x along the lens axis from x 85: %s (expect empty: clear line through fork slot, wall and concho)" % fmt_iv(iv))
    # rabbets
    for xr in (63.5, 90.95):
        fx = [pl for pl in planes(s, 0) if abs(pl[0] - xr) < 1e-6]
        log("  rabbet faces in plane x %.2f: %d, %s" % (xr, len(fx), ["y %.3f..%.3f z %.3f..%.3f" % (q[2].YMin, q[2].YMax, q[2].ZMin, q[2].ZMax) for q in fx]))
    iv = ray_abs(s, V(60, 18, 52.5), V(1, 0, 0), 40, 0)
    log("  ray +x at (y 18, z 52.5): %s (rear wall 62.8..63.5, front wall 90.95..92.25 and fork foot 88.25..89.75, plate)" % fmt_iv(iv))
    iv = ray_abs(s, V(60, 18, 53.3), V(1, 0, 0), 40, 0)
    log("  ray +x at (y 18, z 53.3) through the rabbet slopes: %s (expect rear wall to 63.80, front wall from 90.65)" % fmt_iv(iv))
    for x in (64.0, 90.0, 90.7):
        iv = ray_abs(s, V(x, 18, 45), V(0, 0, 1), 30, 2)
        log("  ray +z at (%.2f, 18): %s" % (x, fmt_iv(iv)))
    for nm in ("brim", "crown_outer", "cavity", "fork", "plate"):
        p = pieces[nm]
        log("  piece %-12s valid %s solids %d volume %.4f bbox %s" % (nm, p.isValid(), len(p.Solids), p.Volume, bbs(p.BoundBox)))


def c_refs(refs):
    log("References")
    body, lens = refs["_cam_body"], refs["_cam_lens"]
    log("  board solids %d (XIAO 38 + Sense board 61; the 4 Camer_Module solids are excluded, %d excluded leaf solids seen); compound solids %d; bbox %s" % (
        refs["_nboard"], refs["_nexcl"], len(refs["ref_board"].Solids), bbs(refs["ref_board"].BoundBox)))
    for k in ("ref_board", "ref_camera", "ref_tail", "ref_leds"):
        sh = refs[k]
        log("  %-10s placement identity %s  solids %d  valid %s  bbox %s" % (
            k, sh.Placement.isIdentity(), len(sh.Solids), sh.isValid(), bbs(sh.BoundBox)))
    log("  camera body bbox %s" % bbs(body.BoundBox))
    log("  camera lens bbox %s" % bbs(lens.BoundBox))
    log("  camera body planar faces normal x at: %s" % plane_positions(body, 0))
    log("  camera lens planar faces normal x at: %s" % plane_positions(lens, 0))
    check_line("camera back face x (body x min)", body.BoundBox.XMin, P.CAMERA_EXPECT["back_x"])
    collar = [pl[0] for pl in planes(body, 0) + planes(lens, 0) if abs(pl[0] - 88.25) < 0.2]
    if collar:
        check_line("camera collar front face x (planar face near 88.25)", collar[0], P.CAMERA_EXPECT["collar_front_x"])
    else:
        log("  collar front face: no planar x face within 0.2 of 88.25")
    tip = max(body.BoundBox.XMax, lens.BoundBox.XMax)
    check_line("lens tip x (max x of camera)", tip, P.CAMERA_EXPECT["tip_x"])
    cl = cylinders(lens, V(1, 0, 0)) + cylinders(body, V(1, 0, 0))
    log("  camera cylinders axis x: %s" % sorted(set("r %.3f (y %.4f, z %.4f)" % (r, c.y, c.z) for r, c, f in cl)))
    if cl:
        ys = [c.y for r, c, f in cl]; zs = [c.z for r, c, f in cl]
        check_line("lens axis y (mean of cylinder centres)", sum(ys) / len(ys), P.CAMERA_EXPECT["axis_yz"][0])
        check_line("lens axis z (mean of cylinder centres)", sum(zs) / len(zs), P.CAMERA_EXPECT["axis_yz"][1])
        log("  axis spread: y %.4f..%.4f  z %.4f..%.4f" % (min(ys), max(ys), min(zs), max(zs)))
    check_line("flex edge z (camera body z min)", body.BoundBox.ZMin, P.CAMERA_EXPECT["flex_edge_z"])


# ====================================================================== main
def main():
    os.makedirs(OUT, exist_ok=True)
    targets = [FCSTD, STL_BASE, STL_SHELL]
    existing = [t for t in targets if os.path.exists(t)]
    if existing and not OVERWRITE:
        log("REFUSING: these outputs already exist and HAT_OVERWRITE is not 1: %s" % existing)
        return
    log("hat_build.py  params %s  TMP_ONLY %s  OVERWRITE %s" % (PARAMS, TMP_ONLY, OVERWRITE))
    log("crown outer side (x,z):  %s" % [(a, b) for a, b in P.CROWN_SIDE])
    log("crown inner side (x,z):  %s" % [(round(a, 4), round(b, 4)) for a, b in P.CROWN_SIDE_IN])
    log("crown outer front (y,z): %s" % [(a, b) for a, b in P.CROWN_FRONT])
    log("crown inner front (y,z): %s" % [(round(a, 4), round(b, 4)) for a, b in P.CROWN_FRONT_IN])

    base = build_base()
    shell, pieces, brim_mode = build_shell()
    log("brim profile: %s" % brim_mode)
    refs = build_refs()

    for nm, sh in [("Hat_Base", base), ("Hat_Shell", shell)] + [(k, v) for k, v in refs.items() if not k.startswith("_")]:
        sh.exportBrep(os.path.join(OUT, nm + ".brep"))
    for nm, sh in pieces.items():
        sh.exportBrep(os.path.join(OUT, "piece_%s.brep" % nm))

    # FCStd (new document)
    if os.path.exists(FCSTD):
        os.remove(FCSTD)            # only reached with HAT_OVERWRITE=1; avoids an .FCBak next to it
    doc = App.newDocument("spoide_hat")
    o = doc.addObject("Part::Feature", "Hat_Base"); o.Shape = base
    o = doc.addObject("Part::Feature", "Hat_Shell"); o.Shape = shell
    g = doc.addObject("App::DocumentObjectGroup", "References")
    for nm, key in (("Ref_Board", "ref_board"), ("Ref_Camera", "ref_camera"), ("Ref_Tail", "ref_tail"), ("Ref_LEDs", "ref_leds")):
        r = doc.addObject("Part::Feature", nm); r.Shape = refs[key]; g.addObject(r)
    doc.recompute()
    doc.saveAs(FCSTD)
    App.closeDocument(doc.Name)
    log("saved %s" % FCSTD)

    # STLs
    for sh, dz, path in ((base, -P.BODY_TOP_Z, STL_BASE), (shell, -P.SEAT_Z, STL_SHELL)):
        mv = sh.copy()
        mv.translate(V(0, 0, dz))
        m = MeshPart.meshFromShape(Shape=mv, LinearDeflection=P.MESH_LIN, AngularDeflection=P.MESH_ANG, Relative=False)
        m.write(path)
        log("wrote %s (%d facets)" % (path, m.CountFacets))

    if not NO_CHECKS:
        for fn, args in ((c1_shape, ("Hat_Base", base)), (c1_shape, ("Hat_Shell", shell)),
                         (c1_stl, ("hat_base", STL_BASE, base.Volume, base.BoundBox, -P.BODY_TOP_Z)),
                         (c1_stl, ("hat_shell", STL_SHELL, shell.Volume, shell.BoundBox, -P.SEAT_Z)),
                         (c2_base, (base,)), (c2_shell, (shell, pieces)), (c_refs, (refs,))):
            try:
                fn(*args)
            except Exception:
                log("CHECK FAILED WITH EXCEPTION in %s:\n%s" % (fn.__name__, traceback.format_exc()))
        os.makedirs(os.path.dirname(CHECKS), exist_ok=True)
        with open(CHECKS, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
        log("checks written to %s" % CHECKS)
    log("DONE")


main()
