"""Independent checks C3, C4, C5, C6, C10, C11, C12 of the built hat (cad/spoide_hat.FCStd), on the real solids.

Run (all checks, or a subset with HAT_CHECKS=c3,c5):
  systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=8G -p CPUWeight=20 [--setenv=HAT_CHECKS=c3] \
      freecadcmd /home/null/Projects/spider-bot/docs/cad-scripts/hat_check.py 2>&1 | grep -v '%)'
Writes docs/handoff-2026-12-09/hat-checks/C-<check>.txt and merges C-summary.json.
Shared files are only read from cp -p copies in /tmp/hat/c/copies (never saved). No distToShape against the brim:
exact distances use crops inside the crown footprint (asserted analytic) or point clouds + cKDTree (hat_kd.py).
"""
import os
import sys
import math
import json
import traceback

sys.dont_write_bytecode = True
sys.path.insert(0, "/home/null/Projects/spider-bot/docs/cad-scripts")
from hat_chk_lib import *          # noqa: F401,F403  (V, P, Log, load_hat, box, dist, overlap, ...)
import hat_chk_lib as LIB

TAN = math.tan
RAD = math.radians
EPS_V = 1e-6        # mm3: volume counted as overlap
EPS_D = 1e-6        # mm: distance counted as contact


def planar_faces(shape, axis, pos, normal_sign=None, tol=1e-6):
    """Planar faces of `shape` lying in the plane axis=pos (axis 0 x, 1 y, 2 z); optional outward normal sign."""
    ax = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)][axis]
    out = []
    for f in shape.Faces:
        if not isinstance(f.Surface, Part.Plane):
            continue
        b = f.BoundBox
        lo, hi = [(b.XMin, b.XMax), (b.YMin, b.YMax), (b.ZMin, b.ZMax)][axis]
        if abs(lo - pos) > tol or abs(hi - pos) > tol:
            continue
        if normal_sign is not None:
            u0, u1, v0, v1 = f.ParameterRange
            n = f.normalAt(0.5 * (u0 + u1), 0.5 * (v0 + v1))
            if n.dot(ax) * normal_sign < 0.5:
                continue
        out.append(f)
    return out


def _uv(p, axis):
    return {0: (p.y, p.z), 1: (p.x, p.z), 2: (p.x, p.y)}[axis]


def _face_mask(f, axis, Q):
    """Points Q (N,2) inside planar face f (outer wire minus holes), projected along `axis`."""
    from matplotlib.path import Path
    polys = [np.array([_uv(p, axis) for p in w.discretize(Deflection=0.002)]) for w in f.Wires]
    areas = [abs(0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], 1) - np.roll(q[:, 0], 1) * q[:, 1])) for q in polys]
    k = int(np.argmax(areas))                      # outer wire = the largest loop
    m = Path(polys[k]).contains_points(Q)
    for i, q in enumerate(polys):
        if i != k:
            m &= ~Path(q).contains_points(Q)
    return m


def area_common(faces_a, faces_b, region=None, h=0.02):
    """Shared area of coplanar planar faces, counted on an h grid in the plane (OCC face-face and slab booleans were
    unreliable on these coplanar pairs). region: optional (u0, u1, v0, v1) limits in the plane coordinates."""
    if not faces_a or not faces_b:
        return 0.0
    u0, nrm = faces_a[0].Surface.Position, faces_a[0].Surface.Axis
    axis = int(np.argmax([abs(nrm.x), abs(nrm.y), abs(nrm.z)]))
    tot = 0.0
    for fa in faces_a:
        for fb in faces_b:
            ba, bb_ = fa.BoundBox, fb.BoundBox
            lo = [max(a, b) for a, b in zip(_uv(V(ba.XMin, ba.YMin, ba.ZMin), axis), _uv(V(bb_.XMin, bb_.YMin, bb_.ZMin), axis))]
            hi = [min(a, b) for a, b in zip(_uv(V(ba.XMax, ba.YMax, ba.ZMax), axis), _uv(V(bb_.XMax, bb_.YMax, bb_.ZMax), axis))]
            if region is not None:
                lo = [max(lo[0], region[0]), max(lo[1], region[2])]
                hi = [min(hi[0], region[1]), min(hi[1], region[3])]
            if hi[0] <= lo[0] or hi[1] <= lo[1]:
                continue
            us = np.arange(lo[0] + h / 2, hi[0], h)
            vs = np.arange(lo[1] + h / 2, hi[1], h)
            G = np.array(np.meshgrid(us, vs)).reshape(2, -1).T
            m = _face_mask(fa, axis, G) & _face_mask(fb, axis, G)
            tot += m.sum() * h * h
    return tot


def first_touch(shape_fn, test_fn, step, n_max, refine=12):
    """Smallest s = k*step (k >= 1) where test_fn(shape_fn(s)) is True, refined by bisection. Returns (s, s_free)."""
    prev = 0.0
    for k in range(1, n_max + 1):
        s = k * step
        if test_fn(shape_fn(s)):
            lo, hi = prev, s
            for _ in range(refine):
                mid = 0.5 * (lo + hi)
                if test_fn(shape_fn(mid)):
                    hi = mid
                else:
                    lo = mid
            return s, lo, hi
        prev = s
    return None, prev, None


# ====================================================================== C3
def ribbon_path(S, E, r):
    """Tail end S (x, z) heading -x, arc of radius r turning up (clockwise in x-z), straight to E. Returns dict."""
    Cx, Cz = S[0], S[1] + r
    ex, ez = E[0] - Cx, E[1] - Cz
    d = math.hypot(ex, ez)
    if d <= r:
        return None
    al = math.atan2(ez, ex)
    be = math.acos(r / d)
    phi = al + be
    phi0 = -math.pi / 2
    sweep = (phi0 - phi) % (2 * math.pi)
    t = math.sqrt(d * d - r * r)
    T = (Cx + r * math.cos(phi), Cz + r * math.sin(phi))
    arrive = math.degrees(math.atan2(math.sin(phi), -math.cos(phi)))    # from +z toward +x
    return {"r": r, "C": (Cx, Cz), "phi": phi, "sweep": sweep, "arc": r * sweep, "straight": t, "L": r * sweep + t,
            "T": T, "arrive_deg_from_vertical": arrive}


def ribbon_wire(path, S, E, y):
    Cx, Cz = path["C"]
    r = path["r"]
    phim = -math.pi / 2 - path["sweep"] / 2
    pS = V(S[0], y, S[1])
    pM = V(Cx + r * math.cos(phim), y, Cz + r * math.sin(phim))
    pT = V(path["T"][0], y, path["T"][1])
    arc = Part.Arc(pS, pM, pT).toShape()
    line = Part.LineSegment(pT, V(E[0], y, E[1])).toShape()
    return Part.Wire([arc, line])


def path_z_at_x(path, S, E, x):
    """z of the path's straight part at x (the part that passes the back plate)."""
    T = path["T"]
    if not (min(T[0], E[0]) <= x <= max(T[0], E[0])):
        return None
    return T[1] + (E[1] - T[1]) * (x - T[0]) / (E[0] - T[0])


def seeed_flex_length(log):
    src = "/tmp/hat/copies/xiao_esp32s3_sense.FCStd"
    path = LIB.fresh_copy(src)
    doc = App.openDocument(path)
    try:
        o = doc.getObject("Part__Feature100")
        s = o.Shape.copy()
        s.Placement = App.Placement()
        s.transformShape(o.getGlobalPlacement().toMatrix(), True)
    finally:
        App.closeDocument(doc.Name)
    b = s.BoundBox
    zc = 0.5 * (b.ZMin + b.ZMax)
    w = s.slice(V(0, 0, 1), zc)[0]
    longs = [e.Length for e in w.Edges if e.Length > 0.2]
    shorts = [e.Length for e in w.Edges if e.Length <= 0.2]
    log("  Seeed free flex Part__Feature100 (copy of Seeed's model): bbox %s; slice at Z %.3f: perimeter %.4f, side edges %s,"
        " end edges %s" % (bbs(b, 3), zc, w.Length, ["%.4f" % x for x in longs], ["%.4f" % x for x in shorts]))
    L = (w.Length - sum(shorts)) / 2.0
    log("  Seeed flex length along its centre = (perimeter - end edges) / 2 = %.4f" % L)
    for zz in (b.ZMin + 0.01, b.ZMax - 0.01):
        ws = s.slice(V(0, 0, 1), zz)
        log("  slice at Z %.3f: %d wires%s" % (zz, len(ws), (", perimeter %.4f" % ws[0].Length) if ws else ""))
    return L


def c3(H):
    L = Log("c3")
    L("C3 camera fit, on the built solids. Camera = Ref_Camera (Seeed's solid, upright at its nominal seat).")
    shell, cam, tail, board, base = H["Hat_Shell"], H["Ref_Camera"], H["Ref_Tail"], H["Ref_Board"], H["Hat_Base"]
    S_int = crown_internals(shell)
    S_plate = shell.common(box(82.0, 84.2, 11.0, 34.5, 50.0, 80.0))
    assert_analytic(S_plate, "plate crop")
    L("crown internals crop x 80..91.5 y 11..34.5: faces %s (analytic, so exact distances are allowed)" % face_types(S_int))
    cb = cam.BoundBox
    L("camera bbox %s" % bbs(cb, 4))
    res = {}

    # ---- nominal overlap
    v, pcs = overlap(cam, shell)
    res["overlap_nominal_mm3"] = v
    L.check("camera ∩ shell at nominal", v < EPS_V, "%.6f mm3 (%d pieces)" % (v, len(pcs)), "0")
    d0, pa, pb = dist(cam, S_plate)
    L.info("camera to back plate at nominal (exact)", "%.4f  camera %s  plate %s" % (d0, fv(pa, 4), fv(pb, 4)))
    dfork, pa, pb = dist(cam, S_int.common(box(88.0, 91.5, 11, 34.5, 50, 80)))
    L.info("camera to fork at nominal (exact)", "%.4f  at %s (collar front face on the fork's rear face)" % (dfork, fv(pa, 4)))

    # ---- play -x
    L("play: camera moved -x in 0.02 steps until it overlaps the shell or touches the back plate")
    rows = []
    travel = None
    for k in range(1, 26):
        dx = -0.02 * k
        c = moved(cam, dx=dx)
        v, _ = overlap(c, shell)
        dp, pa, pb = dist(c, S_plate)
        rows.append((dx, v, dp))
        L("  dx %+.2f  overlap %.6f  distance to plate %.4f" % (dx, v, dp))
        if v > EPS_V or dp <= EPS_D:
            travel = -dx
            L("  first contact at dx %+.2f: overlap %.6f, plate distance %.6f, contact %s" % (dx, v, dp, fv(pa, 4)))
            break
    res["play_free_travel"] = travel
    L.check("free travel back to the plate (0.02 steps)", travel is not None and abs(travel - 0.20) <= 0.01 + 1e-9,
            "%s" % ("%.2f" % travel if travel is not None else "none within 0.5"), "0.20 ± 0.01")
    L.info("exact gap camera back face to plate front face", "%.4f" % d0)
    c = moved(cam, dx=0.02)
    v, pcs = overlap(c, shell)
    res["overlap_plus_x_0.02"] = v
    L.check("camera moved +x 0.02 overlaps the fork (seated on it)", v > EPS_V,
            "%.6f mm3, %d pieces, %s" % (v, len(pcs), "; ".join(bbs(b, 3) for _, b in pcs[:2])), "> 0")

    # ---- slot
    L("slot: barrel radial clearance (camera part in front of the collar face, x > 88.2501)")
    cam_front = cam.common(box(88.2501, 91.0, 10.0, 35.0, 50.0, 70.0))
    side_m = [f for f in S_int.Faces if isinstance(f.Surface, Part.Plane) and abs(f.BoundBox.YMin - P.SLOT_Y[0]) < 1e-6
              and abs(f.BoundBox.YMax - P.SLOT_Y[0]) < 1e-6]
    side_p = [f for f in S_int.Faces if isinstance(f.Surface, Part.Plane) and abs(f.BoundBox.YMin - P.SLOT_Y[1]) < 1e-6
              and abs(f.BoundBox.YMax - P.SLOT_Y[1]) < 1e-6]
    top = [f for f in S_int.Faces if isinstance(f.Surface, Part.Cylinder) and abs(f.Surface.Radius - P.SLOT_R) < 1e-6]
    L("  slot faces found: side y %.2f: %d, side y %.2f: %d, round top r %.2f: %d" % (
        P.SLOT_Y[0], len(side_m), P.SLOT_Y[1], len(side_p), P.SLOT_R, len(top)))
    for lab, fs in (("side y 19.45", side_m), ("side y 26.05", side_p), ("round top r 3.3", top)):
        if not fs:
            L.check("slot clearance %s" % lab, False, "face not found", "0.14")
            continue
        d, pa, pb = dist(cam_front, Part.makeCompound(fs))
        res["slot_" + lab.replace(" ", "_")] = d
        L.check("slot clearance %s" % lab, abs(d - 0.14) <= 0.01, "%.4f  camera %s  slot %s" % (d, fv(pa, 3), fv(pb, 3)),
                "0.14 ± 0.01")
    seg = Part.LineSegment(V(88.6, P.CL_Y, 55.0), V(88.6, P.CL_Y, 70.0)).toShape()
    zs = sorted(vx.Point.z for e in S_int.common(seg).Edges for vx in e.Vertexes)
    zc_ = sorted(vx.Point.z for e in cam.common(seg).Edges for vx in e.Vertexes)
    if zs and zc_:
        gap = min(zs) - max(zc_)
        res["slot_top_vertical"] = gap
        L.check("slot round top: vertical gap barrel top to slot top at x 88.6", abs(gap - 0.14) <= 0.01,
                "%.4f (barrel top z %.4f, slot top z %.4f)" % (gap, max(zc_), min(zs)), "0.14 ± 0.01")
    barrel = [f for f in cam.Faces if isinstance(f.Surface, Part.Cylinder) and f.BoundBox.XMax > 88.9 and
              f.Surface.Radius > 3.1]
    L("  barrel cylinders in front of the collar: %s" % ["r %.4f x %.3f..%.3f" % (f.Surface.Radius, f.BoundBox.XMin, f.BoundBox.XMax) for f in barrel])

    collar = [f for f in planar_faces(cam, 0, 88.25) if f.Area > 10]
    fork_rear = planar_faces(S_int, 0, P.FORK_X[0], normal_sign=-1)
    a = area_common(collar, fork_rear)
    res["collar_bearing_area"] = a
    ca = sum(f.Area for f in collar)
    L.check("collar bearing area on the fork's rear face", a > 0,
            "%.3f mm2 of the collar front face %.3f mm2 (%.0f %%); fork rear faces %d" % (a, ca, 100 * a / ca if ca else 0, len(fork_rear)),
            "> 0 (reported)")

    # ---- lateral
    L("lateral: camera at mid-play (dx -0.10, off the fork face), moved +-y in 0.01 steps until contact, bisected")
    for sgn in (+1, -1):
        cm = moved(cam, dx=-0.10)

        def test(sh):
            v, _ = overlap(sh, shell)
            if v > EPS_V:
                return True
            return dist(sh, S_int)[0] <= EPS_D
        s, lo, hi = first_touch(lambda s: moved(cm, dy=sgn * s), test, 0.01, 60, refine=10)
        if s is None:
            L.check("lateral free travel %sy" % ("+" if sgn > 0 else "-"), False, "no contact within 0.6", "reported")
            continue
        d, pa, pb = dist(moved(cm, dy=sgn * lo), S_int)
        res["lateral_%sy" % ("+" if sgn > 0 else "-")] = hi
        L.check("lateral free travel %sy" % ("+" if sgn > 0 else "-"), abs(hi - 0.14) <= 0.01,
                "%.4f (contact between %.4f and %.4f); contact near camera %s / shell %s" % (hi, lo, hi, fv(pa, 3), fv(pb, 3)),
                "0.14 ± 0.01 (barrel in the slot)")
    for sgn in (+1, -1):
        s, lo, hi = first_touch(lambda s: moved(cam, dy=sgn * s), lambda sh: overlap(sh, shell)[0] > EPS_V, 0.01, 60, refine=10)
        L.info("lateral at nominal x (overlap criterion) %sy" % ("+" if sgn > 0 else "-"),
               "%.4f" % hi if hi is not None else "none within 0.6")

    # ---- ribbon
    L("ribbon: tail end (heading -x) -> arc radius r -> straight to the camera flex edge")
    tb = tail.BoundBox
    end_faces = planar_faces(tail, 0, tb.XMin)
    ez = [f.BoundBox for f in end_faces]
    L("  Ref_Tail bbox %s; rear end face x %.4f, z %.4f..%.4f" % (bbs(tb, 4), tb.XMin, ez[0].ZMin, ez[0].ZMax))
    S = (tb.XMin, tb.ZMin + 0.05)      # free flex = the bottom 0.1 of the stiff tail (Seeed: Y 5.60..5.70 of 5.60..5.88)
    E = (84.20, 56.0)
    L("  start S (x %.4f, z %.4f) = tail rear end, centre of the 0.1 flex at the tail's underside; end E (x %.2f, z %.2f)" % (
        S[0], S[1], E[0], E[1]))
    table = {}
    for r in (0.3, 0.5, 0.75, 1.0, 1.2):
        p = ribbon_path(S, E, r)
        table[r] = p["L"]
        L("  r %.2f: arc %.4f (%.1f deg) + straight %.4f = %.4f ; arrives %.1f deg from vertical (toward +x); tangent point (%.3f, %.3f)" % (
            r, p["arc"], math.degrees(p["sweep"]), p["straight"], p["L"], p["arrive_deg_from_vertical"], p["T"][0], p["T"][1]))
    lo, hi = 0.01, 3.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if ribbon_path(S, E, mid)["L"] < 8.7:
            lo = mid
        else:
            hi = mid
    r87 = 0.5 * (lo + hi)
    res["ribbon_L"] = {str(k): v for k, v in table.items()}
    res["ribbon_r_at_8.7"] = r87
    L.info("bend radius at which the path is 8.7", "%.4f" % r87)
    L.check("ribbon path length at r 0.5", table[0.5] <= 8.7, "%.4f" % table[0.5], "<= 8.7")
    try:
        lf = seeed_flex_length(L)
        res["seeed_flex_length"] = lf
        L.info("Seeed's own free flex length (reported)", "%.4f (vs path %.4f at r 0.5: %.3f spare)" % (lf, table[0.5], lf - table[0.5]))
    except Exception as e:
        L("  could not measure Seeed's flex: %s" % e)
    for r in (0.5, r87):
        p = ribbon_path(S, E, r)
        w = ribbon_wire(p, S, E, 19.75)
        strip = w.extrude(V(0, 6.0, 0))
        L("  strip r %.4f: wire length %.4f, strip area %.4f (6 wide, y 19.75..25.75)" % (r, w.Length, strip.Area))
        for nm, sol in (("shell", shell), ("base", base), ("board", board)):
            c = sol.common(strip)
            L.check("ribbon strip (r %.3f) inside the %s" % (r, nm), c.Area < 1e-6, "%.6f mm2" % c.Area, "0")
        d, pa, pb = dist(strip, S_int)
        L.info("strip (r %.3f) to crown internals (exact)" % r, "%.4f  strip %s  shell %s" % (d, fv(pa, 3), fv(pb, 3)))
        d, pa, pb = dist(strip, S_plate)
        res["ribbon_plate_clear_r%.2f" % r] = d
        L.info("strip (r %.3f) to the back plate (notch edges)" % r, "%.4f  strip %s  plate %s" % (d, fv(pa, 3), fv(pb, 3)))
        roof = planar_faces(S_plate, 2, P.NOTCH_TOP_Z)
        sides = [f for f in S_plate.Faces if isinstance(f.Surface, Part.Plane) and
                 (abs(f.BoundBox.YMin - f.BoundBox.YMax) < 1e-6) and abs(f.BoundBox.YMin - P.NOTCH_Y[0]) < 1e-6]
        sides2 = [f for f in S_plate.Faces if isinstance(f.Surface, Part.Plane) and
                  (abs(f.BoundBox.YMin - f.BoundBox.YMax) < 1e-6) and abs(f.BoundBox.YMin - P.NOTCH_Y[1]) < 1e-6]
        for lab, fs in (("notch roof z 57.5", roof), ("notch side y 16.25", sides), ("notch side y 29.25", sides2)):
            if fs:
                d, pa, pb = dist(strip, Part.makeCompound(fs))
                L.info("  strip (r %.3f) to %s" % (r, lab), "%.4f at strip %s" % (d, fv(pa, 3)))
        for x in (P.PLATE_X[0], P.PLATE_X[1]):
            z = path_z_at_x(p, S, E, x)
            if z is not None:
                L.info("  path centre crosses plate face x %.2f at z" % x, "%.4f (notch roof 57.5: %.4f above)" % (z, 57.5 - z))
        d, pa, pb = dist(strip, base)
        L.info("strip (r %.3f) to base (exact)" % r, "%.4f at %s" % (d, fv(pa, 3)))
        d, pa, pb = dist(strip, board)
        L.info("strip (r %.3f) to board (exact)" % r, "%.4f at strip %s board %s" % (d, fv(pa, 3), fv(pb, 3)))
        d, pa, pb = dist(strip, tail)
        L.info("strip (r %.3f) to tail (exact; it starts on the tail's end)" % r, "%.4f" % d)
        d, pa, pb = dist(strip, cam)
        L.info("strip (r %.3f) to camera (exact; it ends at the flex edge)" % r, "%.4f at %s" % (d, fv(pa, 3)))
    L.save()
    summary_update("C3", {"pass": L.all_pass(), **res})


# ====================================================================== C4
def aperture(cam):
    so = cam.Solids[0]
    cyl = [f for f in so.Faces if isinstance(f.Surface, Part.Cylinder) and abs(f.Surface.Radius - 0.75) < 1e-6 and
           abs(f.BoundBox.XMax - so.BoundBox.XMax) < 1e-6]
    f = cyl[0]
    c = f.Surface.Center
    tipx = so.BoundBox.XMax
    return tipx, c.y, c.z, f.Surface.Radius


def view_cone(x0, yc, zc, r0, half_deg, x1):
    h = x1 - x0
    return Part.makeCone(r0, r0 + h * TAN(RAD(half_deg)), h, V(x0, yc, zc), V(1, 0, 0))


def hole_radius(S, x, yc, zc, naz=16):
    out = []
    for k in range(naz):
        a = 2 * math.pi * k / naz
        dvec = V(0, math.cos(a), math.sin(a))
        seg = Part.LineSegment(V(x, yc, zc), V(x, yc, zc) + dvec * 9.0).toShape()
        c = S.common(seg)
        ts = []
        for e in c.Edges:
            for vx in e.Vertexes:
                ts.append((vx.Point - V(x, yc, zc)).Length)
        out.append((math.degrees(a), min(ts) if ts else float("inf")))
    return out


def c4(H):
    L = Log("c4")
    shell, cam = H["Hat_Shell"], H["Ref_Camera"]
    x0, yc, zc, r0 = aperture(cam)
    L("C4 lens cone. Aperture measured on the camera: tip plane x %.4f, disc centre (y %.4f, z %.4f), radius %.4f" % (x0, yc, zc, r0))
    S_lens = shell.common(box(88.0, 94.5, 12.0, 33.5, 54.5, 67.0))
    assert_analytic(S_lens, "lens crop")
    res = {}
    for x1 in (93.45, 94.0):
        cone = view_cone(x0, yc, zc, r0, 45.0, x1)
        v, pcs = overlap(cone, shell)
        res["overlap_to_%.2f" % x1] = v
        L.check("45 deg half-angle cone to x %.2f ∩ shell" % x1, v < EPS_V, "%.6f mm3" % v, "0")
        d, pa, pb = dist(cone, S_lens)
        res["min_dist_to_%.2f" % x1] = d
        L.info("cone to x %.2f: exact distance to the shell (lens region)" % x1, "%.4f  cone %s  shell %s" % (d, fv(pa, 3), fv(pb, 3)))
    for x, xm in ((90.45, 90.4505), (93.45, 93.4495)):
        rc = r0 + (x - x0) * TAN(RAD(45))
        hr = hole_radius(S_lens, xm, yc, zc)
        hmin = min(r for _, r in hr)
        hmax = max(r for _, r in hr)
        res["margin_at_%.2f" % x] = hmin - rc
        L.info("radial margin at x %.2f" % x, "hole r %.4f..%.4f (16 directions, measured at x %.4f), cone r %.4f -> margin %.4f" % (
            hmin, hmax, xm, rc, hmin - rc))
    # report-only cones to x 110
    L("report only: wide cones to x 110 against the shell (brim)")
    for full, half in ((90, 45.0), (66, 33.0)):
        cone = view_cone(x0, yc, zc, r0, half, 110.0)
        c = cone.common(shell)
        v = c.Volume
        if v > EPS_V:
            b = c.BoundBox
            L.info("%d deg cone (half %.0f) meets the shell" % (full, half),
                   "overlap %.3f mm3 in %d pieces, overlap bbox %s (all of it brim, in front of x 92.25: %s)" % (
                       v, len(c.Solids), bbs(b, 2), b.XMin > 92.25))
        else:
            L.info("%d deg cone (half %.0f)" % (full, half), "does not meet the shell (overlap %.6f)" % v)
        res["cone%d_overlap" % full] = v
    # clear half-angle from shell points in front of the tip plane
    pts = LIB.points(shell.common(box(90.0, 106.0, -5, 50, 50, 72)), spacing=0.15, defl=0.02)
    h = pts[:, 0] - x0
    rho = np.hypot(pts[:, 1] - yc, pts[:, 2] - zc)
    ok = h > 0.05
    alpha = np.full(len(pts), 90.0)
    alpha[ok] = np.degrees(np.arctan2(rho[ok] - r0, h[ok]))
    for lab, sel in (("everything ahead of the tip", ok), ("ahead of the concho face (x > 93.5, brim)", pts[:, 0] > 93.5),
                     ("lens hole and concho (x 90.0..93.5)", (pts[:, 0] <= 93.5) & ok)):
        idx = np.where(sel)[0]
        k = idx[np.argmin(alpha[idx])]
        p = pts[k]
        az = math.degrees(math.atan2(p[2] - zc, p[1] - yc))
        L.info("clear half-angle, %s" % lab, "%.2f deg (first shell point a disc-based cone touches: (%.2f, %.2f, %.2f), azimuth %.0f deg)" % (
            alpha[k], p[0], p[1], p[2], az))
        res["clear_half_angle_" + lab.split(" ")[0]] = float(alpha[k])
    # brim front edge on the centre line
    seg = Part.LineSegment(V(110, yc, 53.79), V(95, yc, 53.79)).toShape()
    c = shell.common(seg)
    xf = max(vx.Point.x for vx in c.Vertexes)
    seg = Part.LineSegment(V(xf - 0.01, yc, 60), V(xf - 0.01, yc, 45)).toShape()
    c = shell.common(seg)
    ztop = max(vx.Point.z for vx in c.Vertexes)
    a_c = math.degrees(math.atan2(zc - ztop, xf - x0))
    a_e = math.degrees(math.atan2(zc - r0 - ztop, xf - x0))
    res["brim_front_angle_from_centre"] = a_c
    res["brim_front_angle_from_disc_edge"] = a_e
    L.info("brim front edge on the centre line", "x %.4f, top z %.4f" % (xf, ztop))
    L.info("angle below the lens axis of that edge", "%.2f deg from the aperture centre, %.2f deg from the disc's lower edge" % (a_c, a_e))
    L.save()
    summary_update("C4", {"pass": L.all_pass(), **res})


# ====================================================================== C5
def rib_zones():
    z = []
    for yc in P.CRUSH_Y:
        y0, y1 = yc - P.CRUSH_W / 2 - 0.01, yc + P.CRUSH_W / 2 + 0.01
        z.append(("rear y %.2f" % yc, (P.LIP_REAR_X[0] - P.CRUSH_PROUD - 0.01, P.LIP_REAR_X[0] + 0.01, y0, y1, P.CRUSH_Z[0] - 0.01, P.CRUSH_Z[1] + 0.01)))
        z.append(("front y %.2f" % yc, (P.LIP_FRONT_X[1] - 0.01, P.LIP_FRONT_X[1] + P.CRUSH_PROUD + 0.01, y0, y1, P.CRUSH_Z[0] - 0.01, P.CRUSH_Z[1] + 0.01)))
    return z


def in_zone(b, zn):
    x0, x1, y0, y1, z0, z1 = zn
    return b.XMin >= x0 and b.XMax <= x1 and b.YMin >= y0 and b.YMax <= y1 and b.ZMin >= z0 and b.ZMax <= z1


def split_rib(pcs):
    zones = rib_zones()
    rib, other = [], []
    for v, b in pcs:
        if v < 1e-9:
            continue
        (rib if any(in_zone(b, zz) for _, zz in zones) else other).append((v, b))
    return rib, other


def c5(H):
    L = Log("c5")
    shell, cam, board, tail, base = H["Hat_Shell"], H["Ref_Camera"], H["Ref_Board"], H["Ref_Tail"], H["Hat_Base"]
    S_int = crown_internals(shell)
    L("C5 slide-down: shell translated up by dz, 16.00 -> 0 in 0.25 steps; exact booleans at every step.")
    L("     dz   camera     board      tail       base(ribs, n)       base(non-rib)  | mid-play camera: overlap  min dist")
    worst = {"camera": 0, "board": 0, "tail": 0, "base_nonrib": 0}
    engage = None
    mid = moved(cam, dx=-0.10)
    dmin = (1e9, None, None, None)
    rows = []
    for k in range(65):
        dz = 16.0 - 0.25 * k
        st = moved(shell, dz=dz)
        vc, _ = overlap(cam, st)
        vb, _ = overlap(board, st)
        vt, _ = overlap(tail, st)
        vbase, pcs = overlap(base, st)
        rib, other = split_rib(pcs)
        vr = sum(v for v, _ in rib)
        vo = sum(v for v, _ in other)
        if rib and engage is None:
            engage = dz
        vm, _ = overlap(mid, st)
        dm, pa, pb = dist(moved(mid, dz=-dz), S_int)
        if dm < dmin[0]:
            dmin = (dm, dz, pa, pb)
        worst["camera"] = max(worst["camera"], vc)
        worst["board"] = max(worst["board"], vb)
        worst["tail"] = max(worst["tail"], vt)
        worst["base_nonrib"] = max(worst["base_nonrib"], vo)
        worst["mid_camera"] = max(worst.get("mid_camera", 0), vm)
        rows.append((dz, vc, vb, vt, vr, len(rib), vo, vm, dm))
        L("  %6.2f  %.6f  %.6f  %.6f  %.6f (%d)      %.6f       | %.6f   %.4f" % (dz, vc, vb, vt, vr, len(rib), vo, vm, dm))
        if other:
            L("         NON-RIB base overlap pieces: %s" % "; ".join("%.5f at %s" % (v, bbs(b, 3)) for v, b in other))
    final = rows[-1]
    L.check("camera ∩ shell, max over the travel", worst["camera"] < EPS_V, "%.6f mm3" % worst["camera"], "0")
    L.check("board ∩ shell, max over the travel", worst["board"] < EPS_V, "%.6f mm3" % worst["board"], "0")
    L.check("tail ∩ shell, max over the travel", worst["tail"] < EPS_V, "%.6f mm3" % worst["tail"], "0")
    L.check("base ∩ shell outside the crush ribs, max over the travel", worst["base_nonrib"] < EPS_V, "%.6f mm3" % worst["base_nonrib"], "0")
    L.check("base ∩ shell at dz 0 (crush ribs)", abs(final[4] - 0.432) <= 0.001 and final[5] == 6,
            "%.6f mm3 in %d pieces" % (final[4], final[5]), "0.432 in 6")
    L.info("crush ribs first engage at dz (0.25 grid)", "%s" % engage)
    if engage is not None:
        lo, hi = engage, engage + 0.25          # lo: ribs engaged, hi: not
        for _ in range(14):
            m = 0.5 * (lo + hi)
            if split_rib(overlap(base, moved(shell, dz=m))[1])[0]:
                lo = m
            else:
                hi = m
        L.info("crush ribs first engage at dz (bisected)", "%.4f (rib top z 52.9 meets the bottom of the walls beside the rabbets)" % hi)
    L.check("mid-play camera (x -0.10) ∩ shell, max over the travel", worst["mid_camera"] < EPS_V, "%.6f mm3" % worst["mid_camera"], "0")
    L.info("mid-play camera: minimum distance to the crown internals over the travel",
           "%.4f at dz %.2f, camera %s, shell %s (shell frame at dz 0)" % (dmin[0], dmin[1], fv(dmin[2], 3), fv(dmin[3], 3)))
    L.save()
    summary_update("C5", {"pass": L.all_pass(), "max_overlap": worst, "rib_engage_dz": engage,
                          "midplay_min_dist": dmin[0], "midplay_min_dist_dz": dmin[1]})


# ====================================================================== C6
def c6(H):
    L = Log("c6")
    base, shell = H["Hat_Base"], H["Hat_Shell"]
    A = load_assembly(LIB.ASM_NAMES_STATIC, L)
    res = {}
    L("C6 bars and body. Base faces %s (analytic: exact distances allowed)" % face_types(base))
    for nm in ("ServoBar_A", "ServoBar_B"):
        d, pa, pb = dist(base, A[nm])
        v, _ = overlap(base, A[nm])
        res["base_" + nm] = d
        L.check("base to %s (exact)" % nm, abs(d - 0.25) <= 0.01 and v < EPS_V,
                "%.4f (overlap %.6f) base %s bar %s" % (d, v, fv(pa, 3), fv(pb, 3)), "0.25 ± 0.01")
    vols = 0
    for nm in ("HalfA_placed", "HalfB"):
        v, _ = overlap(base, A[nm])
        vols += v
        L.check("base ∩ %s" % nm, v < EPS_V, "%.6f mm3" % v, "0")
    bot = planar_faces(base, 2, P.BODY_TOP_Z, normal_sign=-1)
    tops = planar_faces(A["HalfA_placed"], 2, P.BODY_TOP_Z, normal_sign=+1) + planar_faces(A["HalfB"], 2, P.BODY_TOP_Z, normal_sign=+1)
    ca = area_common(bot, tops)
    res["base_body_contact_area"] = ca
    L.info("base sits on z 38: base underside area / contact area with the halves' tops",
           "%.3f / %.3f mm2 (%.1f %%)" % (sum(f.Area for f in bot), ca, 100 * ca / max(1e-9, sum(f.Area for f in bot))))
    L.info("base lowest z", "%.6f" % min(v.Point.z for v in base.Vertexes))
    v, pcs = overlap(base, A["Dome"])
    L.info("Dome (being dropped, excluded) ∩ base", "%.3f mm3 in %d pieces" % (v, len(pcs)))
    res["dome_base_overlap"] = v
    # overlaps with servos and abdomen
    others = ["Servo%s%d" % (s, i) for s in "AB" for i in range(1, 5)] + ["Abdomen_Bowl", "Abdomen_Lid", "Abdomen_Hourglass"]
    for nm in others:
        for hn, hs in (("base", base), ("shell", shell)):
            v, _ = overlap(hs, A[nm])
            if v > EPS_V:
                L.check("%s ∩ %s" % (hn, nm), False, "%.6f mm3" % v, "0")
            res["ov_%s_%s" % (hn, nm)] = v
    L.check("base and shell ∩ the eight servos and the abdomen parts (all 22 pairs)",
            all(res["ov_%s_%s" % (hn, nm)] < EPS_V for nm in others for hn in ("base", "shell")),
            "max %.6f mm3" % max(res["ov_%s_%s" % (hn, nm)] for nm in others for hn in ("base", "shell")), "0")
    # distances: base exact, shell by point clouds
    for nm in others:
        d, pa, pb = dist(base, A[nm])
        res["d_base_" + nm] = d
        L.info("base to %s (exact)" % nm, "%.4f  base %s  other %s" % (d, fv(pa, 2), fv(pb, 2)))
    L("point clouds for the shell distances (no distToShape against the brim): hat at 0.3 spacing; each body part")
    L("cropped to the hat's box grown by 15 mm and sampled at 0.3 there; parts with nothing in that box sampled whole at 1.5")
    pts = {"shell": LIB.points(shell, 0.3), "base": LIB.points(base, 0.3)}
    names = ["ServoBar_A", "ServoBar_B", "HalfA_placed", "HalfB"] + others
    hb = shell.BoundBox
    hb.add(base.BoundBox)
    near = box(hb.XMin - 15, hb.XMax + 15, hb.YMin - 15, hb.YMax + 15, hb.ZMin - 15, hb.ZMax + 15)
    for nm in names:
        c = A[nm].common(near)
        if c.Volume > 1e-6:
            pts[nm] = LIB.points(c, 0.3)
            L("  %-18s cropped: %d points" % (nm, len(pts[nm])))
        else:
            pts[nm] = LIB.points(A[nm], 1.5)
            L("  %-18s nothing within 15 mm of the hat box: whole part at 1.5 spacing, %d points" % (nm, len(pts[nm])))
    pairs = [("shell", nm) for nm in names] + [("base", nm) for nm in names]
    K = kd_min(pts, pairs, "c6")
    for nm in names:
        r = K["shell|" + nm]
        res["d_shell_" + nm] = r["d"]
        lim = nm in ("ServoBar_A", "ServoBar_B", "HalfA_placed", "HalfB")
        txt = "%.4f  shell (%.2f, %.2f, %.2f)  other (%.2f, %.2f, %.2f)  [%d x %d points]" % (
            r["d"], *r["pa"], *r["pb"], r["na"], r["nb"])
        if lim:
            L.check("shell to %s (points)" % nm, r["d"] >= 9.0, txt, ">= 9")
        else:
            L.info("shell to %s (points)" % nm, txt)
    for nm in names:
        r = K["base|" + nm]
        L.info("base to %s (points, cross-check of the exact value)" % nm, "%.4f" % r["d"])
    L.save()
    summary_update("C6", {"pass": L.all_pass(), **{k: v for k, v in res.items() if not k.startswith("ov_")},
                          "max_overlap_servos_abdomen": max(v for k, v in res.items() if k.startswith("ov_"))})


# ====================================================================== C10
def c10(H):
    L = Log("c10")
    base, shell, board, leds = H["Hat_Base"], H["Hat_Shell"], H["Ref_Board"], H["Ref_LEDs"]
    res = {}
    L("C10 board in the base. Board = Ref_Board, %d solids, bbox %s" % (len(board.Solids), bbs(board.BoundBox, 4)))
    v, pcs = overlap(board, base)
    L.check("board ∩ base", v < EPS_V, "%.6f mm3" % v, "0")
    v, pcs = overlap(board, shell)
    L.check("board ∩ shell", v < EPS_V, "%.6f mm3" % v, "0")
    # PCB on the ribs
    pcb = max([s for s in board.Solids if abs(s.BoundBox.ZMin - 42.1) < 0.01], key=lambda s: s.Volume)
    L("  XIAO PCB solid: volume %.3f bbox %s" % (pcb.Volume, bbs(pcb.BoundBox, 4)))
    rib_tops = planar_faces(base, 2, P.RIB_Z[1], normal_sign=+1)
    under = [f for s in board.Solids for f in planar_faces(s, 2, P.RIB_Z[1], normal_sign=-1)]
    zmin_board = min(v.Point.z for v in board.Vertexes)
    ca = area_common(rib_tops, under)
    res["rib_contact_area"] = ca
    L.check("PCB underside on the ribs: gap (board lowest z - rib top 42.1)", abs(zmin_board - P.RIB_Z[1]) < 1e-6,
            "%.6f (board lowest z %.6f)" % (zmin_board - P.RIB_Z[1], zmin_board), "0")
    L.check("rib contact area", ca > 0, "%.3f mm2 (rib tops %.3f mm2, %d faces; board faces at z 42.1: %d)" % (
        ca, sum(f.Area for f in rib_tops), len(rib_tops), len(under)), "> 0")
    # wall clearances
    walls = [("rear wall inner x 64.60", planar_faces(base, 0, P.CAV_X[0], normal_sign=+1)),
             ("front wall inner x 89.85", planar_faces(base, 0, P.CAV_X[1], normal_sign=-1)),
             ("side wall inner y 2.05", planar_faces(base, 1, P.CAV_Y[0], normal_sign=+1)),
             ("side wall inner y 43.45", planar_faces(base, 1, P.CAV_Y[1], normal_sign=-1))]
    for lab, fs in walls:
        d, pa, pb = dist(board, Part.makeCompound(fs))
        res["clear_" + lab.split(" ")[0] + "_" + lab.split(" ")[1]] = d
        L.check("board to %s" % lab, d > 0, "%.4f at board %s" % (d, fv(pa, 3)), "> 0 (reported)")
    # window projections
    W = (P.WINDOW_Y[0], P.WINDOW_Y[1], P.WINDOW_Z[0], P.WINDOW_Z[1])
    usb = [s for s in board.Solids if s.BoundBox.XMin > 66.0 and s.BoundBox.XMax < 75.5 and s.BoundBox.YMin > 17.5 and
           s.BoundBox.YMax < 28.0 and s.BoundBox.ZMin > 42.2 and s.BoundBox.ZMax < 47.0]
    ub = Part.makeCompound(usb).BoundBox if usb else None
    def margins(lab, y0, y1, z0, z1, key):
        m = (y0 - W[0], W[1] - y1, z0 - W[2], W[3] - z1)
        res[key] = m
        L.check("%s inside the window" % lab, min(m) > 0,
                "y %.3f..%.3f z %.3f..%.3f -> margins y- %.3f  y+ %.3f  z- %.3f  z+ %.3f" % (y0, y1, z0, z1, *m),
                "window y 16.25..29.25 z 41..51, all > 0")
    if ub:
        L("  USB-C receptacle: %d solids, bbox %s (rear face x %.3f; rear wall inner face x 64.60, outer 62.80)" % (
            len(usb), bbs(ub, 3), ub.XMin))
        margins("USB-C receptacle (projected)", ub.YMin, ub.YMax, ub.ZMin, ub.ZMax, "usb_margins")
        yc, zc = 0.5 * (ub.YMin + ub.YMax), 0.5 * (ub.ZMin + ub.ZMax)
        margins("USB-C plug overmold 12.35 x 6.5 centred (y %.3f, z %.3f)" % (yc, zc), yc - 6.175, yc + 6.175, zc - 3.25, zc + 3.25,
                "plug_margins")
    else:
        L.check("USB-C receptacle found", False, "no solid matched", "-")
    sd = [s for s in board.Solids if s.BoundBox.ZMin > 48.5 and s.BoundBox.XMin < 66.0 and s.Volume > 5]
    for s in sd:
        L("  board solid near the SD socket: bbox %s vol %.3f" % (bbs(s.BoundBox, 3), s.Volume))
    margins("microSD card mouth (Seeed Z -12.417..-1.437, Y 6.7..8.15)", 28.85 - 12.417, 28.85 - 1.437, 42.35 + 6.7, 42.35 + 8.15,
            "sd_margins")
    # LEDs
    ribs = base.common(Part.makeCompound([box(x0, x1, P.RIB_Y[0], P.RIB_Y[1], P.RIB_Z[0], P.RIB_Z[1]) for x0, x1 in P.RIB_XS]))
    floor = base.common(box(P.CAV_X[0], P.CAV_X[1], P.CAV_Y[0], P.CAV_Y[1], P.BASE_Z[0], P.CAV_Z[0]))
    for i, led in enumerate(leds.Solids):
        b = led.BoundBox
        lab = "LED %d (y %.2f)" % (i + 1, 0.5 * (b.YMin + b.YMax))
        d, pa, pb = dist(led, board)
        L.check("%s to board" % lab, d > 0, "%.4f at LED %s board %s" % (d, fv(pa, 3), fv(pb, 3)), "> 0")
        d2, pa, pb = dist(led, ribs)
        L.check("%s to ribs" % lab, d2 > 0, "%.4f at LED %s rib %s" % (d2, fv(pa, 3), fv(pb, 3)), "> 0")
        d3, pa, pb = dist(led, floor)
        L.check("%s to floor" % lab, d3 > 0, "%.4f" % d3, "> 0")
        v, _ = overlap(led, base)
        L.check("%s ∩ base" % lab, v < 1e-4, "%.6f mm3 (Ø5.0 body in the Ø5.0 hole: line-to-line fit, radial clearance %.3f)" % (
            v, P.EYE_D / 2 - P.LED_D / 2), "0")
        res["led%d" % (i + 1)] = {"board": d, "ribs": d2, "floor": d3, "overlap_base": v}
    # highest point
    zmax = max(v.Point.z for v in board.Vertexes)
    zmax_p = float(np.max(LIB.points(board, 0.5, 0.01)[:, 2]))
    res["board_top_z"] = max(zmax, zmax_p)
    L.check("board highest point below the seat z 52", max(zmax, zmax_p) < P.SEAT_Z,
            "%.4f (vertices %.4f, tessellation %.4f): %.4f below" % (max(zmax, zmax_p), zmax, zmax_p, P.SEAT_Z - max(zmax, zmax_p)), "< 52")
    S_in = shell.common(box(62.9, 92.2, 11.6, 33.9, 50.0, 80.0))
    assert_analytic(S_in, "shell inside the crown footprint")
    d, pa, pb = dist(board, S_in)
    res["shell_internals_to_board"] = d
    L.check("shell internals (fork, plate, lips, walls) to board", d > 0, "%.4f  board %s  shell %s" % (d, fv(pa, 3), fv(pb, 3)), "> 0")
    d, pa, pb = dist(H["Ref_Tail"], S_in)
    L.info("shell internals to the stiff tail", "%.4f" % d)
    L.save()
    summary_update("C10", {"pass": L.all_pass(), **res})


# ====================================================================== C11
def face_desc(f):
    u0, u1, v0, v1 = f.ParameterRange
    n = f.normalAt(0.5 * (u0 + u1), 0.5 * (v0 + v1))
    return "%s n(%.2f,%.2f,%.2f) %s" % (type(f.Surface).__name__, n.x, n.y, n.z, bbs(f.BoundBox, 3))


def c11(H):
    L = Log("c11")
    base, shell = H["Hat_Base"], H["Hat_Shell"]
    res = {}
    S_lip = shell.common(box(62.85, 92.2, 9.8, 35.7, 51.5, 55.0))
    assert_analytic(S_lip, "lip crop")
    L("C11 lip fit, shell seated. Shell crop inside the crown footprint, z 51.5..55: faces %s" % face_types(S_lip))
    zones = rib_zones()
    btop_crop = base.common(box(60.0, 95.0, -1.0, 47.0, P.SEAT_Z, 55.0))
    lipfaces = [f for f in btop_crop.Faces if f.BoundBox.ZMax > P.SEAT_Z + 1e-6]
    L("  faces of the base cropped to z >= 52 (lips, ribs, and the part of the walls' inner faces above 52): %d" % len(lipfaces))
    named = []
    for f in lipfaces:
        b = f.BoundBox
        isrib = any(b.XMin >= zz[0] - 0.01 and b.XMax <= zz[1] + 0.01 and b.YMin >= zz[2] - 0.01 and b.YMax <= zz[3] + 0.01
                    for _, zz in zones)
        best = (1e9, None)
        for g in S_lip.Faces:
            if not g.BoundBox.isValid():
                continue
            d = f.distToShape(g)[0]
            if d < best[0]:
                best = (d, g)
        named.append((f, best[0], best[1], isrib))
        L("  %s %-58s -> nearest shell face %.4f  %s" % ("rib " if isrib else "lip ", face_desc(f), best[0], face_desc(best[1])))
    def pick(cond):
        return [(d, f, g) for f, d, g, isrib in named if not isrib and cond(f)]
    def nrm(f):
        u0, u1, v0, v1 = f.ParameterRange
        return f.normalAt(0.5 * (u0 + u1), 0.5 * (v0 + v1))
    checks = [
        ("rear lip rear (locating) face x 63.60 -> rabbet x 63.50", lambda f: abs(f.BoundBox.XMin - 63.6) < 1e-6 and abs(f.BoundBox.XMax - 63.6) < 1e-6),
        ("front lip front (locating) face x 90.85 -> rabbet x 90.95", lambda f: abs(f.BoundBox.XMin - 90.85) < 1e-6 and abs(f.BoundBox.XMax - 90.85) < 1e-6),
        ("front lip inner face x 89.85 -> fork foot x 89.75", lambda f: abs(f.BoundBox.XMin - 89.85) < 1e-6 and abs(f.BoundBox.XMax - 89.85) < 1e-6 and f.BoundBox.ZMax > 52.01),
        ("lip ends y 11.65 -> rabbet end y 11.55", lambda f: abs(f.BoundBox.YMin - 11.65) < 1e-6 and abs(f.BoundBox.YMax - 11.65) < 1e-6),
        ("lip ends y 33.85 -> rabbet end y 33.95", lambda f: abs(f.BoundBox.YMin - 33.85) < 1e-6 and abs(f.BoundBox.YMax - 33.85) < 1e-6),
        ("lip tops z 53.5 -> rabbet flat z 53.6", lambda f: abs(f.BoundBox.ZMin - 53.5) < 1e-6 and abs(f.BoundBox.ZMax - 53.5) < 1e-6),
    ]
    for lab, cond in checks:
        sel = pick(cond)
        if not sel:
            L.check(lab, False, "face not found", "0.10")
            continue
        ds = [d for d, f, g in sel]
        res[lab.split(" ->")[0]] = ds
        L.check(lab, all(abs(d - 0.10) <= 0.005 for d in ds), " ".join("%.4f" % d for d in ds) + " (%d faces)" % len(ds), "0.10 ± 0.005")
    ch = pick(lambda f: abs(abs(nrm(f).z) - 0.7071) < 0.01)
    slopes = [g for g in S_lip.Faces if isinstance(g.Surface, Part.Plane) and abs(abs(nrm(g).z) - 0.7071) < 0.01]
    for d, f, g in ch:
        ds = min(f.distToShape(h)[0] for h in slopes) if slopes else float("nan")
        L.info("lip chamfer %s -> rabbet slope (45 deg faces)" % bbs(f.BoundBox, 2),
               "%.4f to the slope faces (%d); nearest shell face of any kind %.4f" % (ds, len(slopes), d))
    rearlip_in = pick(lambda f: abs(f.BoundBox.XMin - 64.6) < 1e-6 and abs(f.BoundBox.XMax - 64.6) < 1e-6 and f.BoundBox.ZMin > 51.99)
    for d, f, g in rearlip_in:
        L.info("rear lip inner face x 64.60 (rabbet open to the cavity)", "nearest shell face %.4f: %s" % (d, face_desc(g)))
    # seat contact
    btop = planar_faces(base, 2, P.SEAT_Z, normal_sign=+1)
    sbot = planar_faces(shell, 2, P.SEAT_Z, normal_sign=-1)
    rear = area_common(btop, sbot, region=(50, 77.5, -10, 60))
    front = area_common(btop, sbot, region=(77.5, 110, -10, 60))
    allc = area_common(btop, sbot)
    res["seat_contact_rear"] = rear
    res["seat_contact_front"] = front
    L.check("seat contact area on z 52, rear", rear > 0, "%.3f mm2" % rear, "> 0 (reported)")
    L.check("seat contact area on z 52, front", front > 0, "%.3f mm2" % front, "> 0 (reported)")
    L.info("seat contact area on z 52, all pairs", "%.3f mm2 (base rim faces %d, shell seat faces %d)" % (allc, len(btop), len(sbot)))
    # overlap
    v, pcs = overlap(base, shell)
    rib, other = split_rib(pcs)
    L("  base ∩ shell pieces: " + "; ".join("%.5f at %s" % (vv, bbs(b, 3)) for vv, b in pcs))
    res["overlap"] = v
    res["overlap_pieces"] = len(pcs)
    L.check("base ∩ shell = crush ribs only", abs(v - 0.432) <= 0.001 and len(pcs) == 6 and not other,
            "%.6f mm3 in %d pieces (%d at the rib zones, %d elsewhere)" % (v, len(pcs), len(rib), len(other)), "0.432 in exactly 6, all at ribs")
    # shift tests against the base without the proud rib material
    cuts = []
    for yc in P.CRUSH_Y:
        y0, y1 = yc - P.CRUSH_W / 2 - 0.001, yc + P.CRUSH_W / 2 + 0.001
        cuts.append(box(P.LIP_REAR_X[0] - 0.5, P.LIP_REAR_X[0], y0, y1, P.SEAT_Z - 0.001, 53.0))
        cuts.append(box(P.LIP_FRONT_X[1], P.LIP_FRONT_X[1] + 0.5, y0, y1, P.SEAT_Z - 0.001, 53.0))
    bnr = base.cut(cuts)
    v0, _ = overlap(bnr, shell)
    L("  base without the proud rib material: volume %.4f (base %.4f, removed %.4f); overlap with the seated shell %.6f" % (
        bnr.Volume, base.Volume, base.Volume - bnr.Volume, v0))
    for lab, vec in (("+x", (1, 0)), ("-x", (-1, 0)), ("+y", (0, 1)), ("-y", (0, -1))):
        def test(sh):
            return overlap(bnr, sh)[0] > 1e-7
        s, lo, hi = first_touch(lambda s: moved(shell, dx=vec[0] * s, dy=vec[1] * s), test, 0.02, 40, refine=10)
        if s is None:
            L.check("shell free shift %s before a non-rib contact" % lab, False, "none within 0.8", "0.10")
            continue
        vv, pcs = overlap(bnr, moved(shell, dx=vec[0] * hi, dy=vec[1] * hi))
        where = "; ".join(bbs(b, 2) for _, b in pcs[:3])
        res["shift_" + lab] = hi
        L.check("shell free shift %s before a non-rib contact" % lab, abs(hi - 0.10) <= 0.005,
                "%.4f (bisected %.4f..%.4f), first contact at %s" % (hi, lo, hi, where), "0.10 ± 0.005")
    L.save()
    summary_update("C11", {"pass": L.all_pass(), **{k: v for k, v in res.items() if not isinstance(v, list)},
                           **{k: v for k, v in res.items() if isinstance(v, list)}})


# ====================================================================== C12
def c12(H):
    L = Log("c12")
    res = {}
    for nm, path, dz in (("Hat_Base", os.path.join(LIB.PROJECT, "print/hat_base.stl"), -P.BODY_TOP_Z),
                         ("Hat_Shell", os.path.join(LIB.PROJECT, "print/hat_shell.stl"), -P.SEAT_Z)):
        cad = H[nm]
        m = Mesh.Mesh(path)
        b = m.BoundBox
        L("C12 %s: %s (%d bytes, sha256 %s)" % (nm, path, os.path.getsize(path), LIB.sha(path)[:16]))
        si = len(m.getSelfIntersections())
        L.check("%s STL closed (isSolid)" % nm, m.isSolid(), "%s, %d facets, %d points" % (m.isSolid(), m.CountFacets, m.CountPoints), "True")
        L.check("%s STL non-manifolds" % nm, not m.hasNonManifolds(), "%s" % m.hasNonManifolds(), "False")
        L.check("%s STL self-intersections" % nm, si == 0, "%d" % si, "0")
        L.check("%s STL lowest z" % nm, abs(b.ZMin) < 1e-6, "%.6f" % b.ZMin, "0")
        rel = (m.Volume - cad.Volume) / cad.Volume
        L.check("%s STL volume vs CAD" % nm, abs(rel) < 1e-3, "%.4f vs %.4f (%.4f %%)" % (m.Volume, cad.Volume, 100 * rel), "within 0.1 %")
        # exact CAD extents (vertices + tessellation at 0.005) moved by dz
        Q = LIB.points(cad, 1.0, 0.002)
        ext = [Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].min(), Q[:, 1].max(), Q[:, 2].min() + dz, Q[:, 2].max() + dz]
        got = [b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax]
        dmax = max(abs(a - c) for a, c in zip(ext, got))
        L.check("%s STL bbox vs CAD extents (moved z %.0f)" % (nm, dz), dmax <= 0.03,
                "max diff %.4f; STL %s; CAD %s" % (dmax, " ".join("%.4f" % g for g in got), " ".join("%.4f" % e for e in ext)), "<= 0.03 (mesh deflection)")
        # STL vertices to the CAD surface
        pts = [(p.x, p.y, p.z - dz) for p in m.Points]
        rng = np.random.default_rng(0)
        idx = np.arange(len(pts)) if len(pts) <= 4000 else rng.choice(len(pts), 4000, replace=False)
        faces = cad.Faces
        fbb = [f.BoundBox for f in faces]
        worst = (0.0, None)
        nfail = 0
        for i in idx:
            p = V(*pts[i])
            best = 1e9
            for f, bb in zip(faces, fbb):
                if not (bb.XMin - 0.05 <= p.x <= bb.XMax + 0.05 and bb.YMin - 0.05 <= p.y <= bb.YMax + 0.05 and bb.ZMin - 0.05 <= p.z <= bb.ZMax + 0.05):
                    continue
                tn = type(f.Surface).__name__
                if tn in ANALYTIC:
                    d = f.distToShape(Part.Vertex(p))[0]
                else:          # brim extrusion faces: project on the surface, keep it if inside the face
                    u, v = f.Surface.parameter(p)
                    if not f.isPartOfDomain(u, v):
                        continue
                    d = (f.Surface.value(u, v) - p).Length
                best = min(best, d)
            if best > 1e8:
                # fallback: projection on every nearby surface without the domain test, and discretized edges
                alt = []
                for f, bb in zip(faces, fbb):
                    if not (bb.XMin - 0.05 <= p.x <= bb.XMax + 0.05 and bb.YMin - 0.05 <= p.y <= bb.YMax + 0.05 and bb.ZMin - 0.05 <= p.z <= bb.ZMax + 0.05):
                        continue
                    u, v = f.Surface.parameter(p)
                    ds = (f.Surface.value(u, v) - p).Length
                    de = min((q - p).Length for e in f.Edges for q in e.discretize(Distance=0.002))
                    alt.append((ds, de, type(f.Surface).__name__))
                L("  vertex %s matched no face inside its domain; nearby surfaces (surface dist, edge dist): %s" % (
                    fv(p, 4), ", ".join("%s %.6f/%.6f" % (t, a, b) for a, b, t in alt)))
                best = min(b for a, b, t in alt) if alt else 1e9
                nfail += 1
                if best > 1e8:
                    continue
            if best > worst[0]:
                worst = (best, p)
        res[nm] = {"stl_vertex_to_cad_max": worst[0], "unmatched": nfail, "sampled": len(idx)}
        L.check("%s STL vertices to the CAD surface (%d sampled)" % (nm, len(idx)), worst[0] <= 0.005,
                "max %.6f at %s (%d vertices only matched through the edge fallback, included)" % (
                    worst[0], fv(worst[1], 3) if worst[1] else "-", nfail), "<= 0.005")
    L.save()
    summary_update("C12", {"pass": L.all_pass(), **res})


# ====================================================================== wedge (report only)
def wedge(H):
    """Open wedge between the base rim (top face z 52, outer edge) and the brim underside, and any part of the
    base rim that lies outside the brim in plan. Vertical rays from the base's outer top edge to a fine shell mesh."""
    import Mesh
    L = Log("wedge")
    base, shell = H["Hat_Base"], H["Hat_Shell"]
    tops = [f for f in base.Faces if f.Surface.__class__.__name__ == "Plane" and abs(f.BoundBox.ZMin - 52.0) < 1e-6
            and abs(f.BoundBox.ZMax - 52.0) < 1e-6]
    big = max(tops, key=lambda f: f.BoundBox.DiagonalLength)
    outer = max(big.Wires, key=lambda w: w.BoundBox.DiagonalLength)
    bb = outer.BoundBox
    L("report only. Base top face z 52 (area %.2f), its outer edge: x %.3f..%.3f, y %.3f..%.3f, length %.2f" % (
        big.Area, bb.XMin, bb.XMax, bb.YMin, bb.YMax, outer.Length))
    n = int(outer.Length / 0.25)
    P = np.array([[p.x, p.y, p.z] for p in outer.discretize(n)])
    # rays start 0.02 inside the outer edge, so they do not graze shell faces flush with the base walls (x 92.25)
    P[np.abs(P[:, 0] - bb.XMin) < 1e-3, 0] += 0.02
    P[np.abs(P[:, 0] - bb.XMax) < 1e-3, 0] -= 0.02
    P[np.abs(P[:, 1] - bb.YMin) < 1e-3, 1] += 0.02
    P[np.abs(P[:, 1] - bb.YMax) < 1e-3, 1] -= 0.02
    L("rays start 0.02 inside the outer edge (avoids grazing faces flush with the walls); shell mesh deflection 0.01")
    m = Mesh.Mesh()
    m.addFacets(shell.tessellate(0.01))
    hz = np.full(len(P), np.nan)
    for i, p in enumerate(P):
        # start just under the rim top, so a shell face resting on z 52 is found as the first hit (height 0)
        r = m.foraminate(V(p[0], p[1], p[2] - 0.01), V(0, 0, 1))
        zs = [q[2] for q in r.values() if q[2] > p[2] - 0.005]
        if zs:
            hz[i] = min(zs) - p[2]
    inside = np.isfinite(hz)
    L.info("perimeter samples", "%d every %.3f, %d under the shell, %d with no shell above (outside the brim in plan)" % (
        len(P), outer.Length / n, inside.sum(), (~inside).sum()))
    res = {}
    sides = (("left y min", np.abs(P[:, 1] - bb.YMin - 0.02) < 1e-3), ("right y max", np.abs(P[:, 1] - bb.YMax + 0.02) < 1e-3),
             ("rear x min", np.abs(P[:, 0] - bb.XMin - 0.02) < 1e-3), ("front x max", np.abs(P[:, 0] - bb.XMax + 0.02) < 1e-3))
    ds = outer.Length / n
    for lab, s in sides:
        k = s & inside
        if not k.any():
            L.info("wedge height, %s side" % lab, "no samples under the shell")
            continue
        idx = np.where(k)[0]
        j = idx[np.argmax(hz[idx])]
        i0 = idx[np.argmin(hz[idx])]
        L.info("wedge height (base top edge to brim underside), %s side" % lab,
               "max %.3f at (%.2f, %.2f), min %.3f at (%.2f, %.2f); open area on that wall %.2f mm2 over %.2f of edge" % (
                   hz[j], P[j, 0], P[j, 1], hz[i0], P[i0, 0], P[i0, 1], np.nansum(hz[idx]) * ds, len(idx) * ds))
        res["max_height_" + lab.split(" ")[0]] = float(hz[j])
        res["open_area_" + lab.split(" ")[0]] = float(np.nansum(hz[idx]) * ds)
        shut = idx[hz[idx] < 0.01]
        if len(shut):
            L("    closed (shell within 0.01 of the base top) over %.2f of that edge, y/x span %.2f..%.2f" % (
                len(shut) * ds, P[shut, 1 if "x" in lab else 0].min(), P[shut, 1 if "x" in lab else 0].max()))
    j = np.nanargmax(hz)
    res["max_height"] = float(hz[j])
    L.info("largest wedge height", "%.3f at (%.2f, %.2f, %.2f)" % (hz[j], *P[j]))
    if (~inside).any():
        # how far outside: horizontal distance from each uncovered rim point to the shell's plan outline
        Q = np.array([[v.x, v.y] for v in shell.tessellate(0.01)[0]])
        Q = Q[(Q[:, 0] > bb.XMin - 15) & (Q[:, 0] < bb.XMax + 15)]
        out = np.where(~inside)[0]
        dd = np.array([np.min(np.hypot(Q[:, 0] - P[i, 0], Q[:, 1] - P[i, 1])) for i in out])
        # group consecutive runs
        runs, cur = [], [out[0]]
        for a, b in zip(out[:-1], out[1:]):
            if b == a + 1:
                cur.append(b)
            else:
                runs.append(cur)
                cur = [b]
        runs.append(cur)
        if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == len(P) - 1:
            runs[0] = runs[-1] + runs[0]
            runs.pop()
        dmap = dict(zip(out, dd))
        L("base rim outside the brim in plan (no shell straight above), %d places:" % len(runs))
        worst = 0.0
        for rr in runs:
            rr = np.array(rr)
            k = rr[np.argmax([dmap[i] for i in rr])]
            worst = max(worst, dmap[k])
            L("    edge length %.2f, from (%.2f, %.2f) to (%.2f, %.2f), sticks out up to %.3f (horizontal, to the nearest shell mesh vertex) at (%.2f, %.2f)" % (
                len(rr) * ds, P[rr[0], 0], P[rr[0], 1], P[rr[-1], 0], P[rr[-1], 1], dmap[k], P[k, 0], P[k, 1]))
        res["outside_brim_places"] = len(runs)
        res["outside_brim_max"] = float(worst)
        res["outside_brim_edge_length"] = float((~inside).sum() * ds)
    else:
        res["outside_brim_places"] = 0
    L.save()
    summary_update("WEDGE", {"pass": None, "note": "report only, not pass/fail", **res})


# ====================================================================== main
CHECKS = {"c3": c3, "c4": c4, "c5": c5, "c6": c6, "c10": c10, "c11": c11, "c12": c12, "wedge": wedge}


def main():
    want = [w.strip() for w in os.environ.get("HAT_CHECKS", ",".join(CHECKS)).split(",") if w.strip()]
    L0 = Log("load")
    H = load_hat(L0)
    for w in want:
        try:
            CHECKS[w](H)
        except SystemExit as e:
            print("CHECK %s STOPPED: %s" % (w, e))
            summary_update(w.upper(), {"pass": False, "error": str(e)})
        except Exception:
            tb = traceback.format_exc()
            print("CHECK %s CRASHED:\n%s" % (w, tb))
            summary_update(w.upper(), {"pass": False, "error": tb[-500:]})


main()
