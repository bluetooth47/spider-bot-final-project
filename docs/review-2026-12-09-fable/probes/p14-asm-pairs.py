# The assembly exactly as saved: every pair of objects whose bounding boxes come within 1 mm: common volume (exact
# boolean) and distance. Finds static clashes in the saved pose. distToShape false zeros are flagged by common = 0.
import FreeCAD, Part, json, time, itertools
R = "/tmp/fable-review/"
keys = json.load(open(R + "out/keys.json"))["A"]
S = {k[3:]: Part.read(R + "brep/" + k + ".brep") for k in keys}
names = sorted(S); out = open(R + "out/asm_pairs.jsonl", "w"); t0 = time.time(); n = 0
def near(a, b, m=1.0):
    A, B = a.BoundBox, b.BoundBox
    return not (A.XMin > B.XMax + m or B.XMin > A.XMax + m or A.YMin > B.YMax + m or B.YMin > A.YMax + m or A.ZMin > B.ZMax + m or B.ZMin > A.ZMax + m)
for a, b in itertools.combinations(names, 2):
    if not near(S[a], S[b]): continue
    r = dict(a=a, b=b)
    try:
        c = S[a].common(S[b]); r["vol"] = c.Volume
        if c.Volume > 1e-6:
            bb = c.BoundBox; r["bb"] = [round(x, 3) for x in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)]
    except Exception as e: r["err"] = str(e)[:80]
    try: r["dist"] = S[a].distToShape(S[b])[0]
    except Exception as e: r["derr"] = str(e)[:80]
    out.write(json.dumps(r) + "\n"); out.flush(); n += 1
print("pairs", n, "t %.0f" % (time.time() - t0))
