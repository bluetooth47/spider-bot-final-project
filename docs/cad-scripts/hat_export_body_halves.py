# Re-export the two body-half print STLs from the SAVED assembly (HAT-PLAN step 7, after the cable hole is applied and
# saved from the GUI), 2026-12-09, agent B. Headless; opens a COPY of spoide_assembly.FCStd in TMP, never saves CAD.
#   systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=8G -p CPUWeight=20 \
#       freecadcmd docs/cad-scripts/hat_export_body_halves.py
#   (options with --setenv=NAME=value: CADDIR, OUTDIR, BACKUPDIR, TMP, DFL, ADFL, STAGE, SCRIPTS)
# Orientation (measured on print/body_halfA_rail.stl and body_halfB_rail.stl of 2026-12-08 23:56): the halves are
# exported exactly as they sit in the assembly, robot frame, NOT re-centred: upright, bottom face (with the channel
# arch) on z 0, top at z 38, x -3.8..92.25 (rails at the rear), y 0..22.75 (A) / 22.75..45.5 (B). Every vertex of the
# assembly's world shapes lies on a point of those STLs (max distance 0), so the world Shape is meshed as it is.
# The cable hole is vertical in this orientation; its bottom end lies inside the channel, so the bed face is unchanged.
# Refuses (nothing moved) unless both halves have the cable hole: the staged "after" signature from STAGE/manifest.json
# (hat_body_hole.py), or without a manifest the hole axis point (71, 22.75, 20) outside and volume 54140.985 each.
# Both halves must also sit where they belong (bbox y 0..22.75 for HalfA_placed, 22.75..45.5 for HalfB, x -3.8..92.25,
# z 0..38, +- 0.01), so swapped halves are refused on either path.
# TMP (the assembly copy) must not be, or be inside, OUTDIR, BACKUPDIR or CADDIR, nor OUTDIR / BACKUPDIR inside TMP.
# The new STLs are written to a fresh staging folder OUTDIR/.hat-export-<pid>/ (same filesystem) and read back there;
# only then are the old STLs in OUTDIR moved to BACKUPDIR (refuses if BACKUPDIR already holds files of those names) and
# the new ones os.replace()d into place. If anything fails after the first move, the old files are moved back, any new
# file already installed is removed, and it stops: the print folder is as it was. The staging folder is always removed.
# Test hook: HAT_TEST_FAIL_AFTER_FIRST_MOVE=1 (only honoured when OUTDIR is under /tmp) fails after the first move.
import FreeCAD as App, Part, MeshPart, Mesh, os, shutil, json
E = lambda k, d: globals().get(k, os.environ.get(k, d))
CADDIR = E("CADDIR", "/home/null/Projects/spider-bot/cad/")
OUTDIR = E("OUTDIR", "/home/null/Projects/spider-bot/print/")
BACKUPDIR = E("BACKUPDIR", "/home/null/Projects/spider-bot/cad/old-versions/print-2026-12-09-before-hat/")
TMP = E("TMP", "/tmp/hat-export-body/")
STAGE = E("STAGE", "/tmp/hat/stage/")
SCRIPTS = E("SCRIPTS", "/home/null/Projects/spider-bot/docs/cad-scripts/")
DFL = float(E("DFL", 0.03)); ADFL = float(E("ADFL", 0.2))
PARTS = (("body_halfA_rail", "HalfA_placed"), ("body_halfB_rail", "HalfB"))
HOLE_PT, HALF_VOL = App.Vector(71, 22.75, 20), 54140.985      # on the hole axis, mid height; volume of a half with the hole
POS = {"HalfA_placed": dict(XMin=-3.8, XMax=92.25, YMin=0.0, YMax=22.75, ZMin=0.0, ZMax=38.0),     # where each half sits
       "HalfB": dict(XMin=-3.8, XMax=92.25, YMin=22.75, YMax=45.5, ZMin=0.0, ZMax=38.0)}
TEST_FAIL_MOVE = str(E("HAT_TEST_FAIL_AFTER_FIRST_MOVE", "")) in ("1", "True", "true")


def fail(msg):
    print(msg, flush=True)        # freecadcmd does not print the SystemExit message
    raise SystemExit(msg)


def box_diff(a, b):
    return max(abs(a.XMin - b.XMin), abs(a.XMax - b.XMax), abs(a.YMin - b.YMin), abs(a.YMax - b.YMax), abs(a.ZMin - b.ZMin), abs(a.ZMax - b.ZMax))


def inside(p, folder):
    p, folder = os.path.realpath(p), os.path.realpath(folder)
    return p == folder or p.startswith(folder + os.sep)


for _n, _d in (("OUTDIR", OUTDIR), ("BACKUPDIR", BACKUPDIR), ("CADDIR", CADDIR)):
    if inside(TMP, _d): fail("REFUSED (nothing moved or written): TMP %s is or is inside %s %s" % (TMP, _n, _d))
    if _n != "CADDIR" and inside(_d, TMP): fail("REFUSED (nothing moved or written): %s %s is inside TMP %s" % (_n, _d, TMP))
if TEST_FAIL_MOVE and not inside(OUTDIR, "/tmp"): fail("REFUSED: HAT_TEST_FAIL_AFTER_FIRST_MOVE needs an OUTDIR under /tmp (OUTDIR is %s)" % OUTDIR)
os.makedirs(TMP, exist_ok=True)
src = os.path.join(CADDIR, "spoide_assembly.FCStd"); cp = os.path.join(TMP, "spoide_assembly.FCStd")
shutil.copy2(src, cp)
if "spoide_assembly" in App.listDocuments(): App.closeDocument("spoide_assembly")
asm = App.openDocument(cp)
print("source %s (copied to %s)" % (src, cp))
print("orientation: as assembled (robot frame), bottom z 0 on the bed; mesh LinearDeflection %s AngularDeflection %s" % (DFL, ADFL))

# ---------------------------------------------------------------- each half where it belongs (not swapped)
for _, obj in PARTS:
    o = asm.getObject(obj)
    if o is None: fail("REFUSED (nothing moved or written): no %s in the assembly" % obj)
    bb = o.Shape.BoundBox
    off = [(k, getattr(bb, k), v) for k, v in POS[obj].items() if abs(getattr(bb, k) - v) > 0.01]
    print("position check %s: bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f -> %s" % (
        obj, bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax, "ok" if not off else "WRONG"))
    if off: fail("REFUSED (nothing moved or written): %s is not where it belongs (%s): halves swapped or moved?" % (
        obj, ", ".join("%s %.4f, expected %.4f" % t for t in off)))

# ---------------------------------------------------------------- the halves must have the cable hole
mpath = os.path.join(STAGE, "manifest.json")
if os.path.exists(mpath):
    _lib = {"HAT_LIB_ONLY": True, "__name__": "hat_body_hole"}
    exec(open(os.path.join(SCRIPTS, "hat_body_hole.py")).read(), _lib)
    sig, sig_matches = _lib["sig"], _lib["sig_matches"]
    ents = {e["obj"]: e for e in json.load(open(mpath))["docs"]["spoide_assembly"]["objects"]}
    for _, obj in PARTS:
        o = asm.getObject(obj)
        if o is None or obj not in ents: fail("REFUSED (nothing moved or written): no %s in the assembly or in %s" % (obj, mpath))
        live = sig(o.Shape); ok = sig_matches(live, ents[obj]["after"])
        print("hole check %s: signature %s, staged after %s -> %s" % (obj, live, ents[obj]["after"], "match" if ok else "MISMATCH"))
        if not ok:
            st = "it is the BEFORE state: the cable hole is not applied" if sig_matches(live, ents[obj]["before"]) else "unknown state"
            fail("REFUSED (nothing moved or written): %s is not the staged after state (%s)" % (obj, st))
else:
    print("hole check: no manifest %s, geometric test (axis point %s outside, volume %.3f +- 0.01)" % (mpath, tuple(HOLE_PT), HALF_VOL))
    for _, obj in PARTS:
        o = asm.getObject(obj)
        if o is None: fail("REFUSED (nothing moved or written): no %s in the assembly" % obj)
        ins = o.Shape.isInside(HOLE_PT, 1e-7, True); vol = o.Shape.Volume
        print("hole check %s: axis point inside %s, volume %.4f" % (obj, ins, vol))
        if ins or abs(vol - HALF_VOL) > 0.01:
            fail("REFUSED (nothing moved or written): %s has no cable hole (axis point inside %s, volume %.4f)" % (obj, ins, vol))


def bed_and_top(m, ztop):
    bed = sum(f.Area for f in m.Facets if max(p[2] for p in f.Points) < 0.01)
    top = sum(f.Area for f in m.Facets if min(p[2] for p in f.Points) > ztop - 0.01)
    return bed, top


# ---------------------------------------------------------------- mesh, write to the staging folder in OUTDIR, read back
os.makedirs(OUTDIR, exist_ok=True)
# One export at a time per OUTDIR: an exclusive lock, held until this process ends (the OS releases it even on a crash),
# so two overlapping runs cannot move, install or clean up each other's files.
import fcntl
_lock = open(os.path.join(OUTDIR, ".hat-export.lock"), "w")
try:
    fcntl.flock(_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError:
    fail("REFUSED (nothing moved or written): another hat_export_body_halves.py is running on %s" % OUTDIR)
STG = os.path.join(OUTDIR, ".hat-export-%d" % os.getpid())
os.mkdir(STG)                                         # fails if it exists: never reuse someone else's folder
try:
    NEW = {}
    for name, obj in PARTS:
        o = asm.getObject(obj)
        s = o.Shape.copy()                            # world frame: the object's Placement rides along
        if not (s.isValid() and len(s.Solids) == 1): fail("%s: not one valid solid" % obj)
        bb = s.BoundBox
        if abs(bb.ZMin) > 1e-6: fail("%s: bottom at z %.6f, not 0" % (obj, bb.ZMin))
        m = MeshPart.meshFromShape(Shape=s, LinearDeflection=DFL, AngularDeflection=ADFL, Relative=False)
        if box_diff(m.BoundBox, bb) > 1e-3: fail("%s: mesh box %s differs from the shape box %s" % (obj, m.BoundBox, bb))
        if not m.isSolid() or m.hasSelfIntersections(): fail("%s: mesh solid %s, self-intersections %s: not written" % (name, m.isSolid(), m.hasSelfIntersections()))
        t = os.path.join(STG, name + ".stl")
        m.write(t)
        r = Mesh.Mesh(t)                              # what the slicer will get
        si = r.hasSelfIntersections()
        if not (r.CountFacets > 0 and r.isSolid() and not si and box_diff(r.BoundBox, bb) <= 1e-3):
            fail("%s: written file %s read back: %d facets, solid %s, self-intersections %s, bbox %s vs shape %s: nothing moved" % (
                name, t, r.CountFacets, r.isSolid(), si, r.BoundBox, bb))
        NEW[name] = (t, r, s, si)
        print("%s: %s read back ok (%d facets, closed solid, no self-intersections, bbox = shape bbox)" % (name, t, r.CountFacets))

    # ------------------------------------------------------------ move the old files away, install the new ones
    olds = [os.path.join(OUTDIR, n + ".stl") for n, _ in PARTS if os.path.exists(os.path.join(OUTDIR, n + ".stl"))]
    clash = [f for f in olds if os.path.exists(os.path.join(BACKUPDIR, os.path.basename(f)))]
    if clash: fail("REFUSED: backup(s) already in %s: %s (nothing moved or written)" % (BACKUPDIR, [os.path.basename(f) for f in clash]))
    if olds: os.makedirs(BACKUPDIR, exist_ok=True)
    moved, installed = [], []                         # (old path, backup path); new files in place
    try:
        for f in olds:
            b = os.path.join(BACKUPDIR, os.path.basename(f))
            try:
                shutil.move(f, b)
            except Exception:
                # a move across filesystems that failed half way leaves a partial copy under the final name, which
                # would make every retry refuse at the clash check: remove it while the original is still in place
                if os.path.exists(f) and os.path.exists(b): os.remove(b)
                raise
            moved.append((f, b)); print("moved old %s -> %s" % (f, BACKUPDIR))
            if TEST_FAIL_MOVE: raise RuntimeError("injected failure after the first move (HAT_TEST_FAIL_AFTER_FIRST_MOVE)")
        for name, obj in PARTS:
            f = os.path.join(OUTDIR, name + ".stl")
            os.replace(NEW[name][0], f); installed.append(f)
    except Exception as ex:
        bad = []
        for f in installed:
            try:
                os.remove(f)
            except Exception as ex2:
                bad.append("remove new %s: %r" % (f, ex2))
        for f, b in reversed(moved):
            try:
                shutil.move(b, f)
            except Exception as ex2:
                bad.append("put back %s from %s: %r" % (f, b, ex2))
        shutil.rmtree(STG, ignore_errors=True)
        if bad: fail("FAILED while installing (%r) and the put-back FAILED too: %s. Fix %s by hand from %s" % (ex, "; ".join(bad), OUTDIR, BACKUPDIR))
        fail("FAILED while installing (%r): the old files were put back (%s), no new file left in place: the print folder "
             "is as it was" % (ex, ", ".join(os.path.basename(f) for f, _ in moved) or "none had been moved"))
finally:
    shutil.rmtree(STG, ignore_errors=True)
for name, obj in PARTS:
    t, m, s, si = NEW[name]
    f = os.path.join(OUTDIR, name + ".stl")
    bb = m.BoundBox; bed, top = bed_and_top(m, bb.ZMax)
    print("%s <- %s: shape volume %.3f; mesh volume %.3f, %d facets, bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f, solid %s, "
          "self-intersections %s, bed (z 0) area %.2f, top (z %.2f) area %.2f -> %s" % (
              name, obj, s.Volume, m.Volume, m.CountFacets, bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax, m.isSolid(), si, bed, bb.ZMax, top, f))
print("staging folder %s removed: %s" % (STG, not os.path.exists(STG)))
App.closeDocument("spoide_assembly")
