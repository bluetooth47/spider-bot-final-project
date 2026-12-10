import json, FreeCAD as App, Part
cands = json.load(open("/tmp/legfix/candidates.json"))
json.dump([cands[str(k)][0] for k in range(4)], open("/tmp/legcfg/frames-wide.json", "w"))
ns = {}; exec(open("/home/null/Projects/spider-bot/docs/cad-scripts/legs_final.py").read(), ns)
doc = App.openDocument("/home/null/Projects/spider-bot/cad/spoide_legs.FCStd")
def g_for(k):
    f = ns["midstance"](k); D = ns["DEPTH"][0 if k in (0, 3) else 1]
    g = ns["nail"](f, "almond", D["d89"], D["foot"]); y_in = D["d89"] + ns["GAP"] / 2
    g = g.cut(Part.makeBox(600, 200 + y_in, 600, App.Vector(-300, -200, -300)))
    loc = g.copy(); loc.transformShape(ns["frame_pl"](f, "8", "9").inverse().toMatrix()); return loc
for k, tag in ((0, "EndLegs"), (1, "MidLegs")):
    old = doc.getObject("G_%s_Shape" % tag).Shape
    for ci, c in enumerate(cands[str(k)]):
        FR = [cands[str(j)][0] for j in range(4)]; FR[k] = c; ns["FR"] = FR
        try:
            new = g_for(k); d = new.cut(old).Volume + old.cut(new).Volume
            print(tag, "cand", (c["branch"], c["N"], c["dir"]), "vol old %.2f new %.2f symdiff %.4f" % (old.Volume, new.Volume, d), flush=True)
        except Exception as ex: print(tag, "cand", ci, "fail", ex, flush=True)
