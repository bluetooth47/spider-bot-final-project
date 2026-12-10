# Hat body cable hole (HAT-PLAN D11, section 3 "Body cable hole", check C8), 2026-12-09, agent B.
# A cylinder r 3.0, axis robot z through (x 71, y 22.75), robot z 0..38, removed from both body halves.
# Headless, on COPIES only (never saves anything under cad/ or print/):
#   systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=8G -p CPUWeight=20 \
#       freecadcmd docs/cad-scripts/hat_body_hole.py
# What it does:
#   a. copies cad/spoide_center_body.FCStd and cad/spoide_assembly.FCStd (shutil.copy2 = cp -p) to COPIES, opens the
#      copies, adds PartDesign::SubtractiveCylinder "CableHole" at the tip of CenterBody (add_cable_hole below), and
#      checks every feature and HalfB / HalfA / HalfA_placed / SpiderCenter recompute;
#   b. stages the two static assembly halves: old local shape cut by the same cylinder in the object's own coordinates
#      -> STAGE/HalfA_placed.brep, STAGE/HalfB.brep (identity Placement, same local frame as today's Shape), and proves
#      on the copy that "o.Shape = brep; o.Placement = old placement" gives old world shape cut by the world cylinder;
#   c. cross-checks the parametric center-body halves against the staged assembly halves;
#   d. writes STAGE/manifest.json (objects, breps, placements, "before"/"after" signatures, source sha256 + mtime);
#   e. runs check C8 and writes the output to docs/handoff-2026-12-09/hat-checks/B-c8.txt.
# Library use: hat_apply_stage.py execs this file with HAT_LIB_ONLY = True to get add_cable_hole(), sig(), vdiff() etc.
# (one definition of the feature, used by both scripts); nothing below the "main" line runs then.
import FreeCAD as App, Part, json, hashlib, os, math, time, shutil
V = App.Vector

# ---------------------------------------------------------------- shared definitions (used by hat_apply_stage.py)
HOLE_NAME = "CableHole"
HOLE_R, HOLE_H = 3.0, 38.0
HOLE_BASE = (71.0, 0.0, 0.0)          # CenterBody local: x = robot x, y = 38 - robot z, z = robot y - 22.75
HOLE_ROT = ((1.0, 0.0, 0.0), -90.0)   # cylinder's own +z -> body local +y (checked in add_cable_hole)
HOLE_AXIS_XY = (71.0, 22.75)          # robot frame
HALF_NAMES = ("HalfA_placed", "HalfB")


def hole_placement():
    return App.Placement(V(*HOLE_BASE), App.Rotation(V(*HOLE_ROT[0]), HOLE_ROT[1]))


def hole_cylinder_local():
    """The same solid the PartDesign primitive makes (cylinder on its z axis at the origin, then its Placement)."""
    c = Part.makeCylinder(HOLE_R, HOLE_H)
    c.Placement = hole_placement()
    return c


def add_cable_hole(cbdoc, body_name="CenterBody"):
    """Add the CableHole SubtractiveCylinder after the current Tip of CenterBody, make it the Tip, recompute.
    Returns (feature, report dict). Raises RuntimeError if the result is not what was meant."""
    body = cbdoc.getObject(body_name)
    if body is None: raise RuntimeError("no %s in %s" % (body_name, cbdoc.Name))
    if cbdoc.getObject(HOLE_NAME) is not None: raise RuntimeError("%s already exists in %s" % (HOLE_NAME, cbdoc.Name))
    ax = App.Rotation(V(*HOLE_ROT[0]), HOLE_ROT[1]).multVec(V(0, 0, 1))
    if (ax - V(0, 1, 0)).Length > 1e-12: raise RuntimeError("hole rotation does not map +z to local +y: %s" % ax)
    prev = body.Tip
    vol0 = body.Shape.Volume
    probe = V(HOLE_BASE[0], 19.0, 0.0)                        # on the hole axis, robot z 19, body local
    in0 = body.Shape.isInside(probe, 1e-7, True)
    f = body.newObject("PartDesign::SubtractiveCylinder", HOLE_NAME)
    f.Label = HOLE_NAME
    f.Radius = HOLE_R
    f.Height = HOLE_H
    f.Angle = 360.0
    f.Placement = hole_placement()
    if hasattr(prev, "Refine") and hasattr(f, "Refine"): f.Refine = prev.Refine    # body convention: Refine True
    body.Tip = f
    cbdoc.recompute()
    vol1 = body.Shape.Volume
    in1 = body.Shape.isInside(probe, 1e-7, True)
    rep = dict(prev_tip=prev.Name, tip=body.Tip.Name, base=getattr(f.BaseFeature, "Name", None), refine=getattr(f, "Refine", None),
               body_vol_before=vol0, body_vol_after=vol1, axis_point_inside_before=in0, axis_point_inside_after=in1,
               feature_state=list(f.State), feature_valid=f.isValid(), local_axis=tuple(ax))
    if body.Tip != f: raise RuntimeError("Tip is %s, not %s" % (body.Tip.Name, HOLE_NAME))
    if not f.isValid() or "Invalid" in f.State: raise RuntimeError("%s invalid: %s" % (HOLE_NAME, f.State))
    if not (in0 and not in1 and vol0 - vol1 > 400): raise RuntimeError("cylinder did not cut where meant: %s" % rep)
    return f, rep


def bad_objects(doc):
    return [(o.Name, list(o.State)) for o in doc.Objects
            if (not o.isValid()) or any(s in ("Touched", "Invalid", "Error") for s in o.State)]


def _r(x, n=4):
    x = round(x, n)
    return 0.0 if x == 0 else x


def verts(shape):
    return sorted((_r(v.X), _r(v.Y), _r(v.Z)) for v in shape.Vertexes)


def sig(shape):
    """Signature of a shape as placed (world vertices): volume, vertex count, short hash of the sorted rounded list."""
    txt = ";".join("%.4f,%.4f,%.4f" % p for p in verts(shape))
    return dict(volume=round(shape.Volume, 3), nverts=len(shape.Vertexes), hash=hashlib.sha256(txt.encode()).hexdigest()[:16])


def sig_matches(a, b, vtol=1e-3):
    return a["nverts"] == b["nverts"] and abs(a["volume"] - b["volume"]) <= vtol and a["hash"] == b["hash"]


def vdiff(a, b):
    """Largest distance from a vertex of one shape to the nearest vertex of the other (both ways), and the counts."""
    pa = [v.Point for v in a.Vertexes]; pb = [v.Point for v in b.Vertexes]
    d = 0.0
    for P, Q in ((pa, pb), (pb, pa)):
        for p in P:
            d = max(d, min((p - q).Length for q in Q))
    return d, len(pa), len(pb)


def pl_list(pl):
    return [[pl.Base.x, pl.Base.y, pl.Base.z], list(pl.Rotation.Q)]


def pl_from(lst):
    return App.Placement(V(*lst[0]), App.Rotation(*lst[1]))


def file_info(path):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    st = os.stat(path)
    return dict(path=path, sha256=h, mtime=st.st_mtime, mtime_iso=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)), size=st.st_size)


def _fail(msg):
    print("hat_body_hole FAILED:", msg, flush=True)
    raise SystemExit(msg)


if globals().get("HAT_LIB_ONLY"):
    pass
else:
    # ============================================================ main (headless staging + C8)
    PROJ = "/home/null/Projects/spider-bot/"
    SRC = globals().get("SRCDIR", PROJ + "cad/")
    COPIES = globals().get("COPIES", "/tmp/hat/b/copies/")
    STAGE = globals().get("STAGE", "/tmp/hat/stage/")
    C8OUT = globals().get("C8OUT", PROJ + "docs/handoff-2026-12-09/hat-checks/B-c8.txt")
    HAT_BASE_BREP = globals().get("HAT_BASE_BREP", "/tmp/hat/out/Hat_Base.brep")
    for d in (COPIES, STAGE, os.path.dirname(C8OUT)): os.makedirs(d, exist_ok=True)
    assert os.path.realpath(COPIES) != os.path.realpath(SRC) and not os.path.realpath(STAGE).startswith(os.path.realpath(PROJ + "cad"))
    OUT = []

    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); OUT.append(s)

    sources = {}
    for n in ("spoide_center_body", "spoide_assembly"):
        src = SRC + n + ".FCStd"; dst = COPIES + n + ".FCStd"
        info = file_info(src)
        shutil.copy2(src, dst)
        if file_info(dst)["sha256"] != info["sha256"]: _fail("copy of %s differs from the source" % src)
        sources[n] = info
    for n in ("spoide_center_body", "spoide_assembly"):
        if n in App.listDocuments(): App.closeDocument(n)
    cb = App.openDocument(COPIES + "spoide_center_body.FCStd")
    asm = App.openDocument(COPIES + "spoide_assembly.FCStd")

    # ---------------- "before" state
    say("== hat_body_hole.py %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    for n, i in sources.items(): say("source %s sha256 %s mtime %s" % (i["path"], i["sha256"][:16], i["mtime_iso"]))
    body = cb.getObject("CenterBody")
    say("CenterBody Tip before:", body.Tip.Name, "; CableChannel Suppressed:", cb.getObject("CableChannel").Suppressed)
    bad0 = bad_objects(cb) + bad_objects(asm)
    say("objects touched/invalid on load:", bad0 or "none")
    OLD = {}      # world shapes before, assembly
    PL = {}
    for n in HALF_NAMES:
        o = asm.getObject(n); OLD[n] = o.Shape.copy(); PL[n] = App.Placement(o.Placement)
    CBOLD = {n: cb.getObject(n).Shape.copy() for n in HALF_NAMES}
    PLCB = {n: App.Placement(cb.getObject(n).Placement) for n in HALF_NAMES}
    say("placements: asm HalfA_placed %s, asm HalfB %s, cb HalfB %s, cb HalfA_placed %s" % (PL["HalfA_placed"], PL["HalfB"], PLCB["HalfB"], PLCB["HalfA_placed"]))

    # world cylinder = the body-local PartDesign cylinder carried by HalfB's placement (the link to CenterBody)
    cylL = hole_cylinder_local()
    cylW = cylL.copy(); cylW.Placement = PLCB["HalfB"].multiply(cylL.Placement)
    bbc = cylW.BoundBox
    say("world cylinder bbox x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f, volume %.4f (pi r2 h = %.4f)" % (
        bbc.XMin, bbc.XMax, bbc.YMin, bbc.YMax, bbc.ZMin, bbc.ZMax, cylW.Volume, math.pi * HOLE_R ** 2 * HOLE_H))
    assert abs(bbc.XMin - 68) < 1e-6 and abs(bbc.YMin - 19.75) < 1e-6 and abs(bbc.ZMin) < 1e-6 and abs(bbc.ZMax - 38) < 1e-6

    # ---------------- b. stage the static assembly halves
    STAGED = {}
    for n in HALF_NAMES:
        o = asm.getObject(n)
        loc = OLD[n].copy(); loc.Placement = App.Placement()
        ref_faces = len(loc.Faces); rs = loc.removeSplitter()
        say("asm %s local: %d faces, %d after removeSplitter (already refined: %s)" % (n, ref_faces, len(rs.Faces), ref_faces == len(rs.Faces)))
        cl = cylW.copy(); cl.Placement = PL[n].inverse().multiply(cylW.Placement)
        new = loc.cut(cl).removeSplitter()
        new.Placement = App.Placement()
        if not (new.isValid() and len(new.Solids) == 1): _fail("staged %s not a valid single solid" % n)
        path = STAGE + n + ".brep"
        new.exportBrep(path)
        rd = Part.read(path)
        assert rd.Placement.isIdentity(), "brep placement not identity"
        STAGED[n] = path
        # prove the apply convention on the copy
        o.Shape = rd; o.Placement = PL[n]
        refW = OLD[n].cut(cylW).removeSplitter()
        d, na, nb = vdiff(o.Shape, refW)
        same_sorted = verts(o.Shape) == verts(refW)
        say("staged %s -> %s: local vol %.4f; after o.Shape=brep, o.Placement=%s: world vol %.4f vs (old world cut world cylinder) %.4f, "
            "verts %d vs %d, sorted rounded lists equal %s, max vertex distance %.2e" % (
                n, path, rd.Volume, o.Placement, o.Shape.Volume, refW.Volume, na, nb, same_sorted, d))
        if abs(o.Shape.Volume - refW.Volume) > 1e-3 or d > 1e-6 or na != nb: _fail("apply convention check failed on %s" % n)
    asm.recompute()          # setting Shape marks the two features Touched; recompute clears it (Part::Feature has no inputs)
    NEW = {n: asm.getObject(n).Shape.copy() for n in HALF_NAMES}
    for n in HALF_NAMES:
        d, na, nb = vdiff(NEW[n], OLD[n].cut(cylW).removeSplitter())
        say("after asm.recompute(): %s state %s, still equal to old cut cylinder (max vertex distance %.2e)" % (n, asm.getObject(n).State, d))
        if d > 1e-6: _fail("recompute changed %s" % n)

    # ---------------- a. parametric feature on the center body copy
    f, rep = add_cable_hole(cb)
    say("add_cable_hole:", rep)
    say("CableHole: Radius %s Height %s Angle %s Placement %s Label %s, BaseFeature %s, MapMode %s" % (
        f.Radius, f.Height, f.Angle, f.Placement, f.Label, getattr(f.BaseFeature, "Name", None), getattr(f, "MapMode", None)))
    for o in body.Group:
        if o.TypeId.startswith("PartDesign::") or o.TypeId.startswith("Sketcher::"):
            if (not o.isValid()) or "Invalid" in o.State or "Touched" in o.State or "Error" in o.State:
                _fail("feature %s state %s" % (o.Name, o.State))
    for n in ("Rail", "RailTopBevel", "RailBottomBevel", "RailCornerBevel", "CableChannel", "CableHole"):
        o = cb.getObject(n)
        say("  %-16s state %s valid %s%s vol %.4f" % (n, o.State, o.isValid(), " Suppressed %s" % o.Suppressed if hasattr(o, "Suppressed") else "", o.Shape.Volume))
    for n in ("HalfB", "HalfA", "HalfA_placed", "SpiderCenter"):
        o = cb.getObject(n)
        say("  %-16s state %s valid %s vol %.4f (before %.4f)" % (n, o.State, o.isValid(), o.Shape.Volume,
            CBOLD[n].Volume if n in CBOLD else float("nan")))
    say("all objects in the center body copy valid and up to date:", not bad_objects(cb), bad_objects(cb) or "")
    say("all objects in the assembly copy valid and up to date:", not bad_objects(asm), bad_objects(asm) or "")
    assert cb.getObject("CableChannel").Suppressed

    # ---------------- c. cross-check parametric vs staged
    for n in HALF_NAMES:
        p = cb.getObject(n).Shape; s = NEW[n]
        d, na, nb = vdiff(p, s)
        say("cross-check %s: parametric vol %.4f, staged vol %.4f, diff %.2e; verts %d vs %d, max vertex distance %.2e; "
            "same world placement %s" % (n, p.Volume, s.Volume, p.Volume - s.Volume, na, nb, d, PLCB[n].isSame(PL[n], 1e-12)))
        if abs(p.Volume - s.Volume) > 1e-3 or d > 1e-6 or na != nb: _fail("parametric and staged %s differ" % n)

    # ---------------- d. manifest
    man = dict(
        what="hat", created=time.strftime("%Y-%m-%d %H:%M:%S"), made_by="docs/cad-scripts/hat_body_hole.py",
        hole=dict(name=HOLE_NAME, radius=HOLE_R, height=HOLE_H, base_local=HOLE_BASE, rotation_axis=HOLE_ROT[0], rotation_deg=HOLE_ROT[1],
                  world_axis_xy=HOLE_AXIS_XY, world_z=[0.0, 38.0]),
        sources=sources,
        docs={
            "spoide_center_body": dict(body="CenterBody", tip_before=rep["prev_tip"], feature=HOLE_NAME, objects=[
                dict(obj=n, kind="link (recomputed, not set)", brep=STAGED[n], placement=pl_list(PLCB[n]),
                     before=sig(CBOLD[n]), after=sig(cb.getObject(n).Shape)) for n in ("HalfB", "HalfA_placed")]),
            "spoide_assembly": dict(objects=[
                dict(obj=n, kind="Part::Feature (Shape then Placement)", brep=STAGED[n], placement=pl_list(PL[n]),
                     before=sig(OLD[n]), after=sig(NEW[n])) for n in HALF_NAMES]),
        })
    json.dump(man, open(STAGE + "manifest.json", "w"), indent=1)
    say("manifest written:", STAGE + "manifest.json")
    for d, e in man["docs"].items():
        for ob in e["objects"]: say("  %s/%s before %s after %s" % (d, ob["obj"], ob["before"], ob["after"]))

    # ================================================================ e. check C8
    import MeshPart
    say("")
    say("== C8 cable hole (all on the solids; assembly halves, robot frame)")
    HA0, HB0 = OLD["HalfA_placed"], OLD["HalfB"]
    HA1, HB1 = NEW["HalfA_placed"], NEW["HalfB"]
    say("-- before the cut: cylinder z 7.5..38 in solid")
    for r in (3.0, 4.0, 5.0, 6.0):
        c = Part.makeCylinder(r, 38 - 7.5, V(71, 22.75, 7.5), V(0, 0, 1))
        cv = c.common(HA0).Volume + c.common(HB0).Volume
        say("  r %.1f: cylinder volume %.4f, common with the two halves %.4f, missing %.4f" % (r, c.Volume, cv, c.Volume - cv))
    say("-- before the cut: wall from the hole (r 3, z 7.5..38) to the servo cavities, measured on the solid")
    hole = Part.makeCylinder(3.0, 38 - 7.5, V(71, 22.75, 7.5), V(0, 0, 1))
    for side, half, y0, y1, yc in (("B", HB0, 22.75, 45.5, 35.5), ("A", HA0, 0.0, 22.75, 10.0)):
        box = Part.makeBox(92.25 - 40, y1 - y0, 38 - 7.5, V(40, y0, 7.5))
        voids = box.cut(half)
        for name, xc in (("rear (x 52.5..64.75)", 58.625), ("front (x 77.5..89.75)", 83.625)):
            pc = V(xc, yc, 19)
            vs = [s for s in voids.Solids if s.isInside(pc, 1e-6, True)]
            if len(vs) != 1: say("  side %s %s: cavity void not found (%d)" % (side, name, len(vs))); continue
            vb = vs[0].BoundBox
            dist, pairs, _ = hole.distToShape(vs[0])
            p, q = pairs[0]
            xgap = (68.0 - vb.XMax) if xc < 71 else (vb.XMin - 74.0)
            say("  side %s %s cavity void bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f: wall in x between the cavity face and "
                "the hole's extreme x %.4f; true min distance hole -> cavity %.4f (hole point (%.3f, %.3f, %.3f), cavity "
                "corner point (%.3f, %.3f, %.3f))" % (
                    side, name, vb.XMin, vb.XMax, vb.YMin, vb.YMax, vb.ZMin, vb.ZMax, xgap, dist, p.x, p.y, p.z, q.x, q.y, q.z))
    say("-- after the cut")
    for n, s in (("HalfA_placed", HA1), ("HalfB", HB1)):
        m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
        si = m.hasSelfIntersections()
        say("  %s: valid %s, solids %d, shells %d, shell closed %s; mesh 0.03: %d facets, solid %s, self-intersections %s, non-manifolds %s" % (
            n, s.isValid(), len(s.Solids), len(s.Shells), all(sh.isClosed() for sh in s.Shells), m.CountFacets, m.isSolid(), si, m.hasNonManifolds()))
    # expected removed volume per half: channel = circle r 5 (centre z 0) united with a 5 x 5 box turned 45 deg (corner at
    # z 0, apex 5*sqrt2 = 7.0711). Above z 3.536 the box's flank (half-width 7.0711 - z) bounds the channel, so the hole
    # is wholly in the channel up to z 7.0711 - 3 = 4.0711; above the apex it is a full half cylinder in each half.
    # Between, each half loses the circular segment beyond |dy| = w = 7.0711 - z: integral_0^r seg(w) dw = 2 r^3 / 3.
    apex = 5 * math.sqrt(2)
    exp_half = math.pi * HOLE_R ** 2 / 2 * (38 - apex) + 2 * HOLE_R ** 3 / 3
    say("  expected removed per half = half cylinder above the arch apex pi*9/2*(38 - %.4f) = %.4f + trimmed shoulders "
        "(z %.4f..%.4f) 2r^3/3 = %.4f -> %.4f" % (apex, math.pi * 4.5 * (38 - apex), apex - 3, apex, 2 * HOLE_R ** 3 / 3, exp_half))
    for n, o0, o1 in (("HalfA_placed", HA0, HA1), ("HalfB", HB0, HB1)):
        com = o0.common(cylW).Volume
        say("  %s: volume %.4f -> %.4f, removed %.4f; old common cylinder %.4f; expected %.4f (diff %.4f)" % (
            n, o0.Volume, o1.Volume, o0.Volume - o1.Volume, com, exp_half, o0.Volume - o1.Volume - exp_half))
    say("-- the hole is open: points on the axis (71, 22.75, z), inside? (False = open)")
    for z in (37.9, 30, 20, 10, 7.2, 6, 4, 2, 0.5):
        p = V(71, 22.75, z)
        say("  z %5.1f: before A %s B %s | after A %s B %s" % (z, HA0.isInside(p, 1e-7, True), HB0.isInside(p, 1e-7, True),
                                                              HA1.isInside(p, 1e-7, True), HB1.isInside(p, 1e-7, True)))
    say("-- section at z 20 (cut halves): circular edges")
    tot = 0.0
    for n, s in (("HalfA_placed", HA1), ("HalfB", HB1)):
        for w in s.slice(V(0, 0, 1), 20.0):
            for e in w.Edges:
                if "Circle" in type(e.Curve).__name__:
                    ang = math.degrees(e.LastParameter - e.FirstParameter); tot += ang
                    c = e.Curve.Center
                    say("  %s: circle arc centre (%.6f, %.6f, %.6f) radius %.6f, arc %.3f deg, endpoints %s %s" % (
                        n, c.x, c.y, c.z, e.Curve.Radius, ang, tuple(round(x, 4) for x in e.Vertexes[0].Point),
                        tuple(round(x, 4) for x in e.Vertexes[-1].Point)))
    say("  total arc of the circle edges: %.3f deg" % tot)
    say("-- opening into the channel: open width in y on the line x 71 (solid intervals from both halves)")

    def gap(halves, z):
        ln = Part.makeLine(V(71, -1, z), V(71, 46.5, z))
        iv = []
        for h in halves:
            for e in h.common(ln).Edges:
                ys = sorted(v.Point.y for v in e.Vertexes); iv.append((ys[0], ys[-1]))
        lo = max([b for a, b in iv if b <= 22.75 + 1e-7] or [float("nan")])
        hi = min([a for a, b in iv if a >= 22.75 - 1e-7] or [float("nan")])
        return lo, hi, hi - lo

    for z in (6.5, 6.0, 5.0, 4.0):
        a = gap((HA0, HB0), z); b = gap((HA1, HB1), z)
        say("  z %.1f: before y %.4f..%.4f open %.4f | after y %.4f..%.4f open %.4f  (diamond flank 2*(7.0711-z) = %.4f)" % (
            z, a[0], a[1], a[2], b[0], b[1], b[2], 2 * (apex - z)))
    say("-- nothing else changed")
    for n, o0, o1 in (("HalfA_placed", HA0, HA1), ("HalfB", HB0, HB1)):
        om = o0.cut(o1); no = o1.cut(o0); outside = om.cut(cylW)
        say("  %s: old - new %.4f, old common cylinder %.4f, new - old %.6f, (old - new) outside the cylinder %.6f" % (
            n, om.Volume, o0.common(cylW).Volume, no.Volume, outside.Volume))
    say("-- mirror images about y 22.75")
    mir = HB1.mirror(V(0, 22.75, 0), V(0, 1, 0))
    d, na, nb = vdiff(mir, HA1)
    sd = mir.cut(HA1).Volume + HA1.cut(mir).Volume
    say("  HalfB mirrored vs HalfA_placed (after): volumes %.4f vs %.4f, verts %d vs %d, max vertex distance %.2e, symmetric difference volume %.6f" % (
        mir.Volume, HA1.Volume, na, nb, d, sd))
    if os.path.exists(HAT_BASE_BREP):
        say("-- coaxial with the hat base floor hole (%s)" % HAT_BASE_BREP)
        hb = Part.read(HAT_BASE_BREP)
        for fc in hb.Faces:
            if "Cylinder" in type(fc.Surface).__name__ and abs(fc.Surface.Radius - 3.0) < 0.01 and abs(abs(fc.Surface.Axis.z) - 1) < 1e-9:
                c = fc.Surface.Center; bb = fc.BoundBox
                say("  base cylindrical face r %.4f axis (%.3f,%.3f,%.3f) through (%.6f, %.6f), z %.3f..%.3f; offset from (71, 22.75) %.2e" % (
                    fc.Surface.Radius, *fc.Surface.Axis, c.x, c.y, bb.ZMin, bb.ZMax, math.hypot(c.x - 71, c.y - 22.75)))
    else:
        say("-- coaxial with the hat base floor hole: NOT CHECKED (%s does not exist yet)" % HAT_BASE_BREP)
    open(C8OUT, "w").write("\n".join(OUT) + "\n")
    print("C8 output written to", C8OUT)
    for n in ("spoide_center_body", "spoide_assembly"): App.closeDocument(n)
