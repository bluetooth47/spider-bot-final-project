# F_MidLegs: staged validity check with a log line per stage (the all-in-one probe stalled on this part).
import FreeCAD, Part, MeshPart, json, time
R = "/tmp/fable-review/"
log = open(R + "out/valid_fmid_%s.log" % KEY, "a")
def P(*a):
    log.write(" ".join(str(x) for x in a) + "\n"); log.flush()
s = Part.read(R + "brep/" + KEY + ".brep"); t = time.time()
P(KEY, "valid", s.isValid(), "nsol", len(s.Solids), "shells", len(s.Shells), "closed", all(sh.isClosed() for sh in s.Shells), "vol", s.Volume)
fa = sorted((f.Area, i) for i, f in enumerate(s.Faces))
P("sliver faces", [(i + 1, round(a, 5), s.Faces[i].Surface.__class__.__name__, [round(x, 2) for x in (s.Faces[i].BoundBox.XMin, s.Faces[i].BoundBox.YMin, s.Faces[i].BoundBox.ZMin, s.Faces[i].BoundBox.XMax, s.Faces[i].BoundBox.YMax, s.Faces[i].BoundBox.ZMax)]) for a, i in fa if a < 0.1])
el = sorted(e.Length for e in s.Edges); P("tiny edges <0.02:", [round(x, 5) for x in el if x < 0.02], "edges<0.1:", sum(1 for x in el if x < 0.1))
for dfl in DFLS:
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=dfl, AngularDeflection=0.2, Relative=False)
    P("mesh dfl", dfl, "facets", m.CountFacets, "vol", m.Volume, "solid", m.isSolid(), "nonmanifold", m.hasNonManifolds(), "nonuniform", m.countNonUniformOrientedFacets(), "comps", m.countComponents(), "t", round(time.time() - t, 1))
    if SELFINT:
        hs = m.hasSelfIntersections(); P("  has selfint", hs, "t", round(time.time() - t, 1))
        if hs:
            si = m.getSelfIntersections(); P("  selfint count", len(si), [[round(x, 2) for x in it[2]] for it in si[:10]])
if BOP:
    P("BOP start", round(time.time() - t, 1))
    try: s.check(True); P("BOP ok")
    except Exception as e: P("BOP FAIL", str(e).replace("\n", " ")[:400])
    P("BOP end", round(time.time() - t, 1))
P("DONE")
