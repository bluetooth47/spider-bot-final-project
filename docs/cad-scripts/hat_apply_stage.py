# Apply the staged hat changes to the shared CAD files (HAT-PLAN step 7), 2026-12-09, agent B.
# Run INSIDE the FreeCAD GUI with spoide_center_body and spoide_assembly already open and saved (no unsaved edits):
#   g = dict(WHAT="hat")          # optional: PARTS=["body_hole"] or ["hat_in_assembly"], HATDOC=..., ...
#   try: exec(open("/home/null/Projects/spider-bot/docs/cad-scripts/hat_apply_stage.py").read(), g)
#   except SystemExit as e: print("STOPPED:", e)
# (Catch SystemExit as above: an uncaught SystemExit in the GUI Python console makes FreeCAD offer to quit.)
# Headless test on copies:  DRY=True, CADDIR=<folder holding copies of the two .FCStd files>; it opens them itself, makes
# no backups and saves the result with saveAs into DRYOUT (default /tmp/hat/b/dry/) instead of over the files.
# Globals (defaults): CADDIR /home/null/Projects/spider-bot/cad/, STAGE /tmp/hat/stage/ (from hat_body_hole.py),
#   HATDOC CADDIR/spoide_hat.FCStd (the reviewed hat file; Hat_Base / Hat_Shell are taken from it, by name), WHAT "hat",
#   DRY False, PARTS ["body_hole", "hat_in_assembly"], DRYOUT /tmp/hat/b/dry/, SCRIPTS (folder of hat_body_hole.py).
# Test hooks (headless only, refused in the GUI and refused when CADDIR is the real cad/ folder):
#   HAT_TEST_NONGUI True lets the non-DRY path run without the GUI (documents must be opened by the caller);
#   HAT_TEST_FAIL_VERIFY / HAT_TEST_FAIL_SECOND_SAVE inject a failed verification / a failing second save;
#   HAT_TEST_OTHER_SAVE = "<doc>" (with HAT_TEST_FAIL_SECOND_SAVE) appends a byte to CADDIR/<doc>.FCStd just before the
#   injected failure, as if another session had saved that file. The hooks are also refused when CADDIR/<doc>.FCStd of
#   the center body or the assembly resolves (symlinks followed) into the real cad/ folder.
# Steps (apply_stage.py conventions):
#   1. every precondition is checked before anything changes; any failure -> SystemExit, nothing changed. The files on
#      disk must be the ones staged (sha256 in the manifest), the open documents must be those files as last saved
#      (LastModifiedDate of the open document = the one inside the .FCStd), every object of a touched document up to date;
#   2. backups CADDIR/old-versions/<doc>.before-<WHAT>.FCStd of each document that will change (shutil.copy2);
#   3. one open transaction per touched document from here to the end of the checks (undo is switched on if off);
#   4. body_hole: CableHole feature at the tip of CenterBody (the same add_cable_hole() hat_body_hole.py uses); in the
#      assembly set HalfA_placed / HalfB Shape (the staged brep, read once) then Placement from the manifest;
#   5. hat_in_assembly: Part::Feature Hat_Base and Hat_Shell = copies of the checked shapes from HATDOC, colours (GUI),
#      Dome hidden (not deleted);
#   6. recompute the touched documents, verify (world vertices 1e-6, every object up to date); any failure ->
#      abortTransaction on each touched document, nothing saved; else the files must still be the staged ones
#      (sha256 again), then commit and save (assembly first, then center body; doc.save() keeps colours). If a save
#      fails NOTHING is copied back automatically: the state of each file is printed with the cp line to restore it.
#      The two files are saved one after the other (assembly, then center body). If a save fails or the FreeCAD
#      process dies between the two saves the pair is mixed: copy both cad/old-versions/<doc>.before-<WHAT>.FCStd
#      back (unless another session saved in between: then look first) and restage.
#   7. plain summary.
# Applying the two parts in separate runs needs a restage in between (the file sha256 must match the manifest).
import FreeCAD as App, Part, json, os, shutil, time, zipfile
import xml.etree.ElementTree as ET
V = App.Vector
REALCAD = "/home/null/Projects/spider-bot/cad"
CADDIR = globals().get("CADDIR", REALCAD + "/")
STAGE = globals().get("STAGE", "/tmp/hat/stage/")
HATDOC = globals().get("HATDOC", os.path.join(CADDIR, "spoide_hat.FCStd"))
WHAT = globals().get("WHAT", "hat")
DRY = bool(globals().get("DRY", False))
PARTS = list(globals().get("PARTS", ["body_hole", "hat_in_assembly"]))
DRYOUT = globals().get("DRYOUT", "/tmp/hat/b/dry/")
SCRIPTS = globals().get("SCRIPTS", "/home/null/Projects/spider-bot/docs/cad-scripts/")
HAT_TEST_NONGUI = globals().get("HAT_TEST_NONGUI", False) is True
HAT_TEST_FAIL_VERIFY = globals().get("HAT_TEST_FAIL_VERIFY", False) is True
HAT_TEST_FAIL_SECOND_SAVE = globals().get("HAT_TEST_FAIL_SECOND_SAVE", False) is True
HAT_TEST_OTHER_SAVE = globals().get("HAT_TEST_OTHER_SAVE", None)
COLORS = {"Hat_Base": (0.78, 0.28, 0.54), "Hat_Shell": (1.0, 0.37, 0.68)}
CB, ASM = "spoide_center_body", "spoide_assembly"
TOL_V, TOL_VOL = 1e-6, 1e-3
# Hat volumes of the reviewed build of 2026-12-09 (docs/handoff-2026-12-09/hat-checks/A-c1-c2.txt), tolerance 0.01 mm3.
# Update them together with a rebuild of spoide_hat.FCStd (and its re-review), or this script refuses the new hat.
HAT_VOL_BASE, HAT_VOL_SHELL, TOL_HAT_VOL = 5437.3606, 7471.0840, 0.01
HAT_VOL = {"Hat_Base": HAT_VOL_BASE, "Hat_Shell": HAT_VOL_SHELL}
# World-vertex signatures (hat_body_hole.sig) of the same reviewed build: a turned or mirrored solid with the right size
# and volume still fails these. Update together with a rebuild (lead, after Codex review 3, 2026-12-09).
HAT_SIG = {"Hat_Base": {"volume": 5437.361, "nverts": 122, "hash": "3b6bc4b178ac9a55"},
           "Hat_Shell": {"volume": 7471.084, "nverts": 148, "hash": "30ae0499690c7818"}}
GUI = bool(App.GuiUp)
SUM = []
HAT = {"doc": None, "opened": False}


def say(*a):
    s = " ".join(str(x) for x in a); print(s); SUM.append(s)


def close_hat():
    if HAT["opened"] and HAT["doc"] is not None and HAT["doc"].Name in App.listDocuments():
        App.closeDocument(HAT["doc"].Name)
    HAT["opened"] = False


def refuse(msg):
    close_hat()
    msg = "hat_apply_stage REFUSED (nothing changed): " + msg
    print(msg, flush=True)      # also visible when run headless (freecadcmd hides the SystemExit text)
    raise SystemExit(msg)


def inside(p, folder):
    p, folder = os.path.realpath(p), os.path.realpath(folder)
    return p == folder or p.startswith(folder + os.sep)


def guard_problem(dry, gui, test_nongui, hooks, caddir, dryout, open_files):
    """Why this run must not start, or None. Touches nothing (no document, no file), so it can be tested on its own.
    open_files: realpaths of the open documents' files."""
    if test_nongui or hooks:
        if gui: return "test hooks (HAT_TEST_*) are not allowed in the GUI"
        if inside(caddir, REALCAD): return "test hooks need a CADDIR outside %s (CADDIR is %s)" % (REALCAD, caddir)
        for d in (CB, ASM):         # the two files that get saved: a symlink to a real file is the real file
            f = os.path.join(caddir, d + ".FCStd")
            if inside(f, REALCAD): return "test hooks: %s resolves to %s, inside the real %s" % (f, os.path.realpath(f), REALCAD)
        if hooks and not test_nongui: return "HAT_TEST_FAIL_* need HAT_TEST_NONGUI = True"
    if dry:
        if os.path.realpath(dryout) == os.path.realpath(caddir): return "DRYOUT %s is CADDIR: the copies would be overwritten" % dryout
        for d in (CB, ASM):
            out = os.path.realpath(os.path.join(dryout, d + ".FCStd"))
            if out in open_files: return "DRY output %s is the file of an open document" % out
            if inside(out, REALCAD): return "DRY output %s is inside the real %s" % (out, REALCAD)
            if out == os.path.realpath(os.path.join(caddir, d + ".FCStd")): return "DRY output %s is the source copy" % out
    elif not gui:
        if not test_nongui: return "not DRY needs the FreeCAD GUI (App.GuiUp is false): run it in the GUI, or use DRY=True"
        if inside(caddir, REALCAD): return "headless non-DRY test run on the real %s" % REALCAD
    return None


say("== hat_apply_stage.py %s  WHAT=%s DRY=%s PARTS=%s CADDIR=%s STAGE=%s HATDOC=%s GUI=%s" % (
    time.strftime("%Y-%m-%d %H:%M:%S"), WHAT, DRY, PARTS, CADDIR, STAGE, HATDOC, GUI))
_open_files = set(os.path.realpath(App.getDocument(n).FileName) for n in App.listDocuments() if App.getDocument(n).FileName)
_g = guard_problem(DRY, GUI, HAT_TEST_NONGUI, HAT_TEST_FAIL_VERIFY or HAT_TEST_FAIL_SECOND_SAVE or HAT_TEST_OTHER_SAVE is not None,
                   CADDIR, DRYOUT, _open_files)
if _g: refuse(_g)                 # before anything is read, opened or touched
if HAT_TEST_OTHER_SAVE is not None and (HAT_TEST_OTHER_SAVE not in (CB, ASM) or not HAT_TEST_FAIL_SECOND_SAVE):
    refuse("HAT_TEST_OTHER_SAVE must be %r or %r and needs HAT_TEST_FAIL_SECOND_SAVE" % (CB, ASM))
for p in PARTS:
    if p not in ("body_hole", "hat_in_assembly"): refuse("unknown entry %r in PARTS" % p)
if not PARTS: refuse("PARTS is empty")
if HAT_TEST_NONGUI: say("TEST HOOKS ON: HAT_TEST_NONGUI%s%s%s (headless, CADDIR %s)" % (
    " HAT_TEST_FAIL_VERIFY" if HAT_TEST_FAIL_VERIFY else "", " HAT_TEST_FAIL_SECOND_SAVE" if HAT_TEST_FAIL_SECOND_SAVE else "",
    " HAT_TEST_OTHER_SAVE=%s" % HAT_TEST_OTHER_SAVE if HAT_TEST_OTHER_SAVE else "", CADDIR))

_lib = {"HAT_LIB_ONLY": True, "__name__": "hat_body_hole"}
exec(open(os.path.join(SCRIPTS, "hat_body_hole.py")).read(), _lib)
add_cable_hole, sig, sig_matches, vdiff, pl_from, bad_objects, file_info = (
    _lib[k] for k in ("add_cable_hole", "sig", "sig_matches", "vdiff", "pl_from", "bad_objects", "file_info"))
HOLE_NAME = _lib["HOLE_NAME"]
TOUCH = [CB, ASM] if "body_hole" in PARTS else [ASM]
if GUI: import FreeCADGui


def saved_date(path):
    """LastModifiedDate stored in the .FCStd (Document.xml in the zip): what an open document of this file must show."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("Document.xml"))
    e = root.find("./Properties/Property[@name='LastModifiedDate']/String")
    return None if e is None else e.get("value")


def check_fresh(doc, path):
    """Refuse if the open document is not the file on disk as last saved (someone saved it after FreeCAD opened it)."""
    disk = saved_date(path)
    if disk is None or doc.LastModifiedDate != disk:
        refuse("open document %s is not the file on disk: open document last saved %s, file %s last saved %s (another "
               "program saved the file after FreeCAD opened it). Close the document WITHOUT saving, reopen it, re-run" % (
                   doc.Name, doc.LastModifiedDate, path, disk))
    return disk


# ------------------------------------------------------------------ 1. preconditions (nothing is changed here)
mpath = os.path.join(STAGE, "manifest.json")
if not os.path.exists(mpath): refuse("no manifest %s" % mpath)
man = json.load(open(mpath))
docs = {}
for d in TOUCH:
    path = os.path.join(CADDIR, d + ".FCStd")
    if not os.path.exists(path): refuse("no file %s" % path)
    fi = file_info(path); src = man["sources"].get(d, {})
    say("%s: file %s sha256 %s mtime %s; at staging %s %s" % (d, path, fi["sha256"][:16], fi["mtime_iso"], src.get("sha256", "?")[:16], src.get("mtime_iso", "?")))
    if fi["sha256"] != src.get("sha256"):     # the stage (breps, signatures) was made from another file: no override
        refuse("%s on disk is not the file that was staged (sha256 %s, staged %s): re-run hat_body_hole.py to restage" % (
            path, fi["sha256"][:16], src.get("sha256", "?")[:16]))
    if d in App.listDocuments():
        doc = App.getDocument(d)
    elif DRY:
        doc = App.openDocument(path)
    else:
        refuse("document %s is not open in FreeCAD: open %s in the GUI first (this script does not open it)" % (d, path))
    if os.path.realpath(doc.FileName) != os.path.realpath(path):
        refuse("document %s is %s, not %s" % (d, doc.FileName, path))
    if GUI and FreeCADGui.getDocument(d).Modified:
        refuse("document %s has unsaved changes: save or revert it first" % d)
    say("%s: open document last saved %s = file last saved %s" % (d, doc.LastModifiedDate, check_fresh(doc, path)))
    docs[d] = doc
asm = docs[ASM]; cb = docs.get(CB)
targets = {d: [] for d in TOUCH}
if "body_hole" in PARTS:
    body = cb.getObject("CenterBody")
    if body is None: refuse("no CenterBody in %s" % CB)
    targets[CB] = ["CenterBody", body.Tip.Name if body.Tip else "?", "HalfB", "HalfA", "HalfA_placed", "SpiderCenter"]
    targets[ASM] += ["HalfA_placed", "HalfB"]
if "hat_in_assembly" in PARTS:
    targets[ASM] += ["Dome"]
for d, doc in docs.items():
    bad = bad_objects(doc)         # any object, not only the ones changed: the final check needs a clean document
    say("%s: objects touched/invalid now: %s" % (d, bad if bad else "none"))
    if bad: refuse("objects in %s are touched/invalid: %s (recompute and save it first)" % (d, bad))
    for n in targets[d]:
        if doc.getObject(n) is None: refuse("no object %s in %s" % (n, d))
if "body_hole" in PARTS:
    mcb = man["docs"][CB]
    if body.Tip is None or body.Tip.Name != mcb["tip_before"]:
        refuse("CenterBody Tip is %s, staged against %s" % (getattr(body.Tip, "Name", None), mcb["tip_before"]))
    if cb.getObject(HOLE_NAME) is not None: refuse("%s already exists in %s" % (HOLE_NAME, CB))
    for d in TOUCH:
        for e in man["docs"][d]["objects"]:
            live = sig(docs[d].getObject(e["obj"]).Shape)
            ok = sig_matches(live, e["before"])
            say("signature %s/%s: live %s, staged-before %s -> %s" % (d, e["obj"], live, e["before"], "match" if ok else "MISMATCH"))
            if not ok:
                st = "it is the staged AFTER state: already applied?" if sig_matches(live, e["after"]) else "the object changed since staging"
                refuse("signature mismatch on %s/%s (%s); re-run hat_body_hole.py" % (d, e["obj"], st))
else:
    for e in man["docs"][ASM]["objects"]:
        live = sig(asm.getObject(e["obj"]).Shape)
        st = "before" if sig_matches(live, e["before"]) else "after (groove applied)" if sig_matches(live, e["after"]) else "UNKNOWN"
        say("assembly %s is in the %s state" % (e["obj"], st))
        if st == "UNKNOWN": refuse("assembly %s matches neither the staged before nor after signature (%s); re-run hat_body_hole.py" % (e["obj"], live))
if not DRY:
    for d in TOUCH:
        bk = os.path.join(CADDIR, "old-versions", "%s.before-%s.FCStd" % (d, WHAT))
        if os.path.exists(bk): refuse("backup %s exists already: pick another WHAT" % bk)
        if not os.path.isdir(os.path.dirname(bk)): refuse("no folder %s" % os.path.dirname(bk))

BREPS = {}           # staged half breps, read once: checked here, assigned and compared against below
if "body_hole" in PARTS:
    for d in TOUCH:
        for e in man["docs"][d]["objects"]:
            p = e["brep"]
            if p not in BREPS:
                if not os.path.exists(p): refuse("missing brep %s (stage %s)" % (p, e["obj"]))
                try:
                    s = Part.read(p)
                except Exception as ex:
                    refuse("cannot read %s: %s" % (p, ex))
                if s.isNull() or not (s.isValid() and len(s.Solids) == 1):
                    refuse("%s is not one valid solid (valid %s, solids %d)" % (p, s.isValid(), len(s.Solids)))
                if not s.Placement.isIdentity():   # the stage writes baked shapes; a placement would be replaced unseen below
                    refuse("staged brep %s carries a placement %s (expected identity): re-run hat_body_hole.py" % (p, s.Placement))
                BREPS[p] = s
            w = BREPS[p].copy(); w.Placement = pl_from(e["placement"])
            ok = sig_matches(sig(w), e["after"])
            say("brep %s for %s/%s: volume %.4f, placement identity %s; placed signature %s vs staged-after %s -> %s" % (
                p, d, e["obj"], BREPS[p].Volume, BREPS[p].Placement.isIdentity(), sig(w), e["after"], "match" if ok else "MISMATCH"))
            if not ok: refuse("staged brep %s does not give the staged after signature of %s/%s: re-run hat_body_hole.py" % (p, d, e["obj"]))

HATS = {}            # verified in-memory shapes from the reviewed hat file
if "hat_in_assembly" in PARTS:
    for n in ("Hat_Base", "Hat_Shell"):
        if asm.getObject(n) is not None: refuse("an object %s already exists in %s" % (n, ASM))
    if not os.path.exists(HATDOC): refuse("no hat file %s" % HATDOC)
    for n in App.listDocuments():
        x = App.getDocument(n)
        if x.FileName and os.path.realpath(x.FileName) == os.path.realpath(HATDOC): HAT["doc"] = x
    if HAT["doc"] is not None:      # openDocument would return this same document, so it has to be clean
        if GUI and FreeCADGui.getDocument(HAT["doc"].Name).Modified:
            refuse("the hat document %s (%s) has unsaved changes: save or close it first" % (HAT["doc"].Name, HATDOC))
        check_fresh(HAT["doc"], HATDOC)
        say("hat: using the open document %s (%s)" % (HAT["doc"].Name, HATDOC))
    else:
        if "spoide_hat" in App.listDocuments():
            say("hat: an open document spoide_hat is %s, not HATDOC: not used" % App.getDocument("spoide_hat").FileName)
        HAT["doc"] = App.openDocument(HATDOC, True); HAT["opened"] = True
        say("hat: opened %s hidden (closed again at the end)" % HATDOC)
    hfi = file_info(HATDOC)
    say("hat file %s sha256 %s mtime %s, last saved %s" % (HATDOC, hfi["sha256"][:16], hfi["mtime_iso"], HAT["doc"].LastModifiedDate))
    # expectations from HAT-PLAN section 3 (base footprint on the body top z 38; brim ellipse 54 x 52, crown top z 70.5)
    EXPECT = {"Hat_Base": dict(XMin=62.8, XMax=92.25, YMin=0.25, YMax=45.25, ZMin=38.0, ZMax=53.5),
              "Hat_Shell": dict(ZMin=52.0, ZMax=70.5, XLength=54.0, YLength=52.0, XMin=50.525, XMax=104.525, YMin=-3.25, YMax=48.75)}
    for n in ("Hat_Base", "Hat_Shell"):
        o = HAT["doc"].getObject(n)
        if o is None or not hasattr(o, "Shape"): refuse("no object %s with a shape in %s" % (n, HATDOC))
        s = o.Shape
        if s.isNull() or not (s.isValid() and len(s.Solids) == 1):
            refuse("%s in %s is not one valid solid (valid %s, solids %d)" % (n, HATDOC, s.isValid(), len(s.Solids)))
        # exact box from the geometry: s.BoundBox uses the display mesh when the shape has one (a file saved from the
        # GUI), which reads up to 0.015 short on the curved brim (seen 2026-12-09 on the first real apply)
        bb = s.optimalBoundingBox(False, False)
        off =[(k, getattr(bb, k), v) for k, v in EXPECT[n].items() if abs(getattr(bb, k) - v) > 0.01]
        if off: refuse("%s in %s: bounding box %s is not the expected one (%s)" % (n, HATDOC, bb, ", ".join("%s %.4f, expected %.4f" % t for t in off)))
        if abs(s.Volume - HAT_VOL[n]) > TOL_HAT_VOL:
            refuse("%s in %s: volume %.4f is not the reviewed %.4f (+- %g)" % (n, HATDOC, s.Volume, HAT_VOL[n], TOL_HAT_VOL))
        if not sig_matches(sig(s), HAT_SIG[n]):
            refuse("%s in %s: signature %s is not the reviewed %s (rebuilt, moved or turned?)" % (n, HATDOC, sig(s), HAT_SIG[n]))
        HATS[n] = s.copy()
        say("hat %s: 1 valid solid, volume %.4f, bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (n, s.Volume, bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
    if not HATS["Hat_Base"].Volume < HATS["Hat_Shell"].Volume:
        refuse("Hat_Base volume %.4f is not below Hat_Shell volume %.4f" % (HATS["Hat_Base"].Volume, HATS["Hat_Shell"].Volume))
    if HATS["Hat_Base"].isSame(HATS["Hat_Shell"]) or vdiff(HATS["Hat_Base"], HATS["Hat_Shell"])[0] < 1.0:
        refuse("Hat_Base and Hat_Shell in %s are the same shape" % HATDOC)
say("preconditions passed")

# ------------------------------------------------------------------ 2. backups
BACKUP = {}
if not DRY:
    for d in TOUCH:
        bk = os.path.join(CADDIR, "old-versions", "%s.before-%s.FCStd" % (d, WHAT))
        shutil.copy2(docs[d].FileName, bk); BACKUP[d] = bk
        if file_info(bk)["sha256"] != man["sources"][d]["sha256"]: refuse("backup %s is not the staged file (the file changed while copying?)" % bk)
        say("backup", bk)

# ------------------------------------------------------------------ 3. transactions (kept open until every check passed)
for d in TOUCH:
    if not docs[d].UndoMode:        # off in freecadcmd; the GUI has it on. Without it abortTransaction does nothing
        docs[d].UndoMode = 1; say("%s: undo was off, switched on so the change can be rolled back" % d)
    docs[d].openTransaction("hat apply (%s)" % WHAT)   # one undo step per document in the GUI
DOME_VIS0 = asm.getObject("Dome").Visibility if "hat_in_assembly" in PARTS else None


def rollback(why):
    """Abort the open transactions, recompute, check the documents are back in the before state, stop. Nothing saved."""
    for d in TOUCH:
        try:
            docs[d].abortTransaction()
        except Exception as ex:
            print("abortTransaction %s raised %s" % (d, ex), flush=True)
    for d in TOUCH: docs[d].recompute()
    back = []
    if "body_hole" in PARTS:
        back.append(("CableHole gone", cb.getObject(HOLE_NAME) is None))
        back.append(("Tip %s" % man["docs"][CB]["tip_before"], getattr(cb.getObject("CenterBody").Tip, "Name", None) == man["docs"][CB]["tip_before"]))
        for d in TOUCH:
            for e in man["docs"][d]["objects"]:
                back.append(("%s/%s before signature" % (d, e["obj"]), sig_matches(sig(docs[d].getObject(e["obj"]).Shape), e["before"])))
    if "hat_in_assembly" in PARTS:
        back.append(("no Hat_Base / Hat_Shell", asm.getObject("Hat_Base") is None and asm.getObject("Hat_Shell") is None))
        back.append(("Dome visibility %s" % DOME_VIS0, asm.getObject("Dome").Visibility == DOME_VIS0))
    for d in TOUCH: back.append(("%s all objects up to date" % d, not bad_objects(docs[d])))
    close_hat()
    allback = all(ok for _, ok in back)
    msg = ("hat_apply_stage STOPPED: %s. The changes were rolled back (abortTransaction on %s) and NOTHING was saved. "
           "Rollback check: %s -> %s" % (why, ", ".join(TOUCH), "; ".join("%s %s" % (l, "ok" if ok else "NO") for l, ok in back),
                                         "documents are back in their before state" if allback else
                                         "ROLLBACK INCOMPLETE: close %s WITHOUT saving" % " and ".join(TOUCH)))
    print(msg, flush=True)
    raise SystemExit(msg)


CHECKS = []          # (label, value, ok)


def check_vs_brep(doc, e, label):
    o = doc.getObject(e["obj"]); pl = pl_from(e["placement"])
    ref = BREPS[e["brep"]].copy(); ref.Placement = pl
    d, na, nb = vdiff(o.Shape, ref)
    dv = abs(o.Shape.Volume - ref.Volume)
    okp = o.Shape.Placement.isSame(pl, 1e-9) if o.TypeId == "Part::Feature" else True
    ok = d <= TOL_V and na == nb and dv <= TOL_VOL and okp and o.Shape.isValid() and len(o.Shape.Solids) == 1
    CHECKS.append((label, "max vertex dist %.2e, verts %d/%d, |dvol| %.2e, placement kept %s, volume %.4f" % (d, na, nb, dv, okp, o.Shape.Volume), ok))
    return ok


try:
    # -------------------------------------------------------------- 4. body hole
    if "body_hole" in PARTS:
        try:
            f, rep = add_cable_hole(cb)
        except RuntimeError as ex:
            rollback("add_cable_hole: %s" % ex)
        say("CableHole added: tip %s -> %s, body volume %.4f -> %.4f, Refine %s" % (rep["prev_tip"], rep["tip"], rep["body_vol_before"], rep["body_vol_after"], rep["refine"]))
        for e in man["docs"][CB]["objects"]:
            check_vs_brep(cb, e, "center body %s vs staged brep" % e["obj"])
        sc = cb.getObject("SpiderCenter")
        CHECKS.append(("center body SpiderCenter recomputed", "state %s valid %s volume %.4f" % (sc.State, sc.isValid(), sc.Shape.Volume),
                       sc.isValid() and "Invalid" not in sc.State))
        for e in man["docs"][ASM]["objects"]:
            o = asm.getObject(e["obj"])
            o.Shape = BREPS[e["brep"]].copy()          # baked shape, identity placement
            o.Placement = pl_from(e["placement"])      # then the placement it had
            check_vs_brep(asm, e, "assembly %s vs staged brep" % e["obj"])

    # -------------------------------------------------------------- 5. hat into the assembly
    if "hat_in_assembly" in PARTS:
        for n in ("Hat_Base", "Hat_Shell"):
            o = asm.addObject("Part::Feature", n); o.Label = n
            o.Shape = HATS[n].copy()
            d, na, nb = vdiff(o.Shape, HATS[n]); dv = abs(o.Shape.Volume - HATS[n].Volume)
            CHECKS.append(("assembly %s from %s" % (n, HATDOC), "max vertex dist %.2e, verts %d/%d, |dvol| %.2e, volume %.4f, placement %s" % (
                d, na, nb, dv, o.Shape.Volume, o.Placement), d <= TOL_V and na == nb and dv <= TOL_VOL and o.Shape.isValid()))
            if GUI and o.ViewObject is not None:
                o.ViewObject.ShapeColor = COLORS[n]
                say("%s colour %s" % (n, COLORS[n]))
            elif not GUI:
                say("%s colour not set (no GUI; set ShapeColor %s by hand)" % (n, COLORS[n]))
        dome = asm.getObject("Dome")
        ov = dome.Shape.common(asm.getObject("Hat_Base").Shape).Volume
        dome.Visibility = False
        say("Dome hidden (Visibility %s, not deleted); Dome overlapped Hat_Base by %.4f mm3%s" % (
            dome.Visibility, ov, " (it did overlap)" if ov > 1e-6 else " (no overlap)"))

    # -------------------------------------------------------------- 6. recompute, verify (transactions still open)
    for d in TOUCH: docs[d].recompute()
    if "body_hole" in PARTS:
        for d in TOUCH:
            for e in man["docs"][d]["objects"]:
                check_vs_brep(docs[d], e, "after recompute: %s %s vs staged brep" % (d, e["obj"]))
    for d in TOUCH:
        bad = bad_objects(docs[d])
        CHECKS.append(("after recompute: %s all %d objects up to date and valid" % (d, len(docs[d].Objects)), str(bad or "none"), not bad))
    if HAT_TEST_FAIL_VERIFY: CHECKS.append(("TEST: injected failure (HAT_TEST_FAIL_VERIFY)", "-", False))
except SystemExit:
    raise
except Exception as ex:
    rollback("unexpected error while changing: %r" % ex)
say("verifications:")
for label, val, ok in CHECKS: say("  [%s] %s: %s" % ("ok" if ok else "FAIL", label, val))
if not all(ok for _, _, ok in CHECKS): rollback("%d verification(s) failed" % sum(1 for c in CHECKS if not c[2]))
try:
    for d in TOUCH:                 # nobody saved the files while this ran
        now = file_info(os.path.join(CADDIR, d + ".FCStd"))["sha256"]
        if now != man["sources"][d]["sha256"]: rollback("%s changed on disk while this script ran (sha256 now %s)" % (d, now[:16]))
except SystemExit:
    raise
except Exception as ex:             # unreadable / missing file: same as changed
    rollback("cannot re-check the files on disk before saving: %r" % ex)
for d in TOUCH: docs[d].commitTransaction()
close_hat()

# ------------------------------------------------------------------ 7. save: assembly first, then center body
order = [d for d in (ASM, CB) if d in TOUCH]
saved = []
# A failed save never copies anything back by itself (lead, after Codex review 3): which version of a shared file is
# "ours" cannot be known for certain when another session may save at the same moment, so the states are printed and
# the recovery (copy the two backups back, restage) is done by hand.
for i, d in enumerate(order):
    try:
        if HAT_TEST_FAIL_SECOND_SAVE and i == 1:
            if HAT_TEST_OTHER_SAVE:
                with open(os.path.join(CADDIR, HAT_TEST_OTHER_SAVE + ".FCStd"), "ab") as fh: fh.write(b"\0")
                print("TEST: appended a byte to %s (another session saved it)" % os.path.join(CADDIR, HAT_TEST_OTHER_SAVE + ".FCStd"), flush=True)
            raise RuntimeError("injected failure (HAT_TEST_FAIL_SECOND_SAVE)")
        if DRY:
            os.makedirs(DRYOUT, exist_ok=True)
            out = os.path.join(DRYOUT, d + ".FCStd")
            docs[d].saveAs(out); saved.append(d)
        else:
            docs[d].save(); saved.append(d)
    except Exception as ex:
        lines = ["hat_apply_stage SAVE FAILED on %s: %r" % (d, ex)]
        for x in order:
            p = os.path.join(CADDIR, x + ".FCStd")
            if DRY:
                lines.append("  %s: %s" % (x, "DRY output written to %s" % os.path.join(DRYOUT, x + ".FCStd") if x in saved else "not written"))
                continue
            try:
                now = file_info(p)["sha256"]
            except Exception as ex2:
                now = None; lines.append("  %s: cannot read %s (%r)" % (x, p, ex2))
            if now is not None and now == man["sources"][x]["sha256"]:
                lines.append("  %s: %s is still the OLD version" % (x, p))
            else:
                lines.append("  %s: %s is NOT the old version (%s). NOTHING was copied back. If no other session saved it, "
                             "restore it by hand: cp -p %s %s" % (x, p, "this run saved it" if x in saved else
                             "this run did not finish saving it" if x == d else "this run never saved it: another session did",
                             BACKUP[x], p))
        lines.append("  the open documents %s hold the change: close them WITHOUT saving, restore as above so BOTH files are the old "
                     "version, reopen, then run the apply again" % " and ".join(order))
        msg = "\n".join(lines)
        print(msg, flush=True)
        raise SystemExit(msg)
# success logging only after both saves, outside the handler: a failing print cannot interrupt the pair
for d in saved:
    say(("DRY: saved the modified copy as %s (not the real file)" % os.path.join(DRYOUT, d + ".FCStd")) if DRY else "saved %s (%s)" % (d, docs[d].FileName))
say("== done: %s applied to %s%s" % (", ".join(PARTS), ", ".join(TOUCH), " (DRY run on copies)" if DRY else ""))
