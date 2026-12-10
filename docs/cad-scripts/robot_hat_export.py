# Export the whole robot with the new hat as coloured STLs for Blender (read-only copies; nothing saved).
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/null/Projects/spider-bot/docs/cad-scripts")
from hat_chk_lib import *
import hat_chk_lib as LIB
import Part
OUT = "/tmp/robotrender/stl"
cols = {n: c for n, l, vis, c, t, k in json.load(open("/tmp/deck/asm_colors.json"))}
names = [n for n in cols if n != "Dome"]
A = load_assembly(names, print)
for nm in ("HalfA_placed", "HalfB"):          # staged body halves with the cable hole
    s = Part.Shape(); s.read("/tmp/hat/stage/%s.brep" % nm)
    print(nm, "orig", A[nm].BoundBox, "brep", s.BoundBox, "brep placement", s.Placement)
    (b, q) = [o for o in json.load(open("/tmp/hat/stage/manifest.json"))["docs"]["spoide_assembly"]["objects"] if o["obj"] == nm][0]["placement"]
    s2 = s.copy(); s2.Placement = App.Placement(App.Vector(*b), App.Rotation(*q))
    print(nm, "placed", s2.BoundBox)
    ob = A[nm].BoundBox
    A[nm] = s2 if abs(s2.BoundBox.XMin - ob.XMin) + abs(s2.BoundBox.ZMax - ob.ZMax) + abs(s2.BoundBox.YMin - ob.YMin) < abs(s.BoundBox.XMin - ob.XMin) + abs(s.BoundBox.ZMax - ob.ZMax) + abs(s.BoundBox.YMin - ob.YMin) else s
    print(nm, "using", A[nm].BoundBox)
man = json.load(open("/tmp/hat/stage/manifest.json")); print("manifest keys", list(man)[:10])
H = load_hat(print, verify=False)
cols.update({"Hat_Base": (0.78, 0.28, 0.54), "Hat_Shell": (1.0, 0.37, 0.68), "Ref_Camera": (0.6, 0.6, 0.64), "Ref_LEDs": (0.88, 0.19, 0.19)})
meta = {}
for nm, s in list(A.items()) + [(k, H[k]) for k in ("Hat_Base", "Hat_Shell", "Ref_Camera", "Ref_LEDs")]:
    n = stl_write(s, os.path.join(OUT, nm + ".stl"), defl=0.08, ang=0.3)
    meta[nm] = cols[nm]; print("stl", nm, n)
json.dump(meta, open("/tmp/robotrender/colors.json", "w"))
