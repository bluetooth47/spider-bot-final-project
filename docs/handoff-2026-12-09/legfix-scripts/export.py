# one-time: dump every leg part to BREP (with its placement baked into a separate json), so repairs never reopen the 43 MB file
import FreeCAD as App, json, os
os.makedirs("/tmp/legfix/src", exist_ok=True)
doc = App.openDocument("/home/null/Projects/spider-bot/cad/spoide_legs.FCStd")
meta = {}
for o in doc.Objects:
    if o.Name.endswith("_Shape") and ("EndLegs" in o.Name or "MidLegs" in o.Name):
        s = o.Shape; pl = s.Placement
        g = s.copy(); g.Placement = App.Placement()   # geometry in its own local frame
        g.exportBrep("/tmp/legfix/src/%s.brep" % o.Name)
        meta[o.Name] = dict(base=list(pl.Base), rot=list(pl.Rotation.Q), vol=s.Volume)
json.dump(meta, open("/tmp/legfix/src/meta.json", "w"), indent=1); print("exported", len(meta))
