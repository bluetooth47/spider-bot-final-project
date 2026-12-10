import json, FreeCAD as App, Part
cands = json.load(open("/tmp/legfix/candidates.json"))
FR = [cands["0"][1], cands["1"][1], cands["2"][1], cands["3"][1]]
json.dump(FR, open("/tmp/legcfg/frames-wide.json", "w"))
ns = {}; exec(open("/home/null/Projects/spider-bot/docs/cad-scripts/legs_final.py").read(), ns)
doc = App.openDocument("/home/null/Projects/spider-bot/cad/spoide_legs.FCStd")
for k, tag in ((0, "EndLegs"), (1, "MidLegs")):
    parts = ns["build_type"](k)
    for nm in ("D", "B", "F", "G"):
        old = doc.getObject("%s_%s_Shape" % (nm, tag)).Shape; new = parts[nm]
        d = new.cut(old).Volume + old.cut(new).Volume
        print(tag, nm, "old %.2f new %.2f symdiff %.4f placement-equal %s" % (old.Volume, new.Volume, d, old.Placement.isSame(new.Placement, 1e-6)), flush=True)
