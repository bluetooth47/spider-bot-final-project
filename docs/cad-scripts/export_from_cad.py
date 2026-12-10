# Print exports taken straight from the SAVED CAD files (2026-12-09, after the Fable review found leg_D_MidLegs.stl
# exported from a stale staging brep). Headless; opens COPIES of the .FCStd files in /tmp, never saves.
#   /tmp/spider-takeover/fc .../export_from_cad.py 'ONLY=["leg_D_MidLegs"]'    (ONLY omitted = every part below)
# Orientation rules and the on_bed() step are print_export.py's.
import FreeCAD as App, shutil, os
CAD = globals().get("CADDIR", "/home/null/Projects/spider-bot/cad/")
TMP = "/tmp/export-from-cad/"; os.makedirs(TMP, exist_ok=True)
def opencopy(n):
    shutil.copy2(CAD + n + ".FCStd", TMP + n + ".FCStd")
    return App.openDocument(TMP + n + ".FCStd")
legs = opencopy("spoide_legs"); cb = opencopy("spoide_center_body")
def sh(doc, name):
    s = doc.getObject(name).Shape.copy()          # the object's Placement rides along as s.Placement
    s.Placement = App.Placement()                 # back to the baked part coordinates (the B/F stored-frame placement
    return s                                      # would only turn the part on the bed)
ALL = {}
for t in ("EndLegs", "MidLegs"):
    ALL["leg_D_" + t] = (lambda t=t: sh(legs, "D_%s_Shape" % t), "low")
    for m in ("", "_Mirror"):
        ALL["leg_G_%s%s" % (t, m)] = (lambda t=t, m=m: sh(legs, "G_%s%s_Shape" % (t, m)), "low")
        ALL["leg_B_%s%s" % (t, m)] = (lambda t=t, m=m: sh(legs, "B_%s%s_Shape" % (t, m)), "high")
        ALL["leg_F_%s%s" % (t, m)] = (lambda t=t, m=m: sh(legs, "F_%s%s_Shape" % (t, m)), "high")
ALL["servo_bar_B"] = (lambda: sh(cb, "ServoBar_B"), "low")
ALL["servo_bar_A"] = (lambda: sh(cb, "ServoBar_A"), "high")
ALL["horn_E"] = (lambda: sh(legs, "E_Horn"), "low")
ONLY = globals().get("ONLY") or list(ALL)
SRC = {}
for n in ONLY:
    f, down = ALL[n]; s = f(); SRC[n] = (s, down)
    print("%s: volume %.2f, solids %d, valid %s" % (n, s.Volume, len(s.Solids), s.isValid()))
exec(open("/home/null/Projects/spider-bot/docs/cad-scripts/print_export.py").read())
