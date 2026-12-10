# Per-solid validity: BREP checks, sliver faces, tiny edges, mesh checks (closed, orientation, self-intersections).
# Globals: KEYS = [...] (names in /tmp/fable-review/brep), OUT = jsonl path, SELFINT = True/False
import FreeCAD, Part, MeshPart, json, time, math
R = "/tmp/fable-review/"
SELFINT = globals().get("SELFINT", True)
out = open(OUT, "a")
for key in KEYS:
    t0 = time.time()
    s = Part.read(R + "brep/" + key + ".brep")
    r = dict(key=key, stype=s.ShapeType, nsol=len(s.Solids), nshell=len(s.Shells), ncompsolid=len(s.CompSolids), valid=s.isValid(), closed=all(sh.isClosed() for sh in s.Shells))
    try: s.check(True); r["bop"] = "ok"
    except Exception as e: r["bop"] = str(e).replace("\n", " ")[:300]
    try: s.check(False); r["chk"] = "ok"
    except Exception as e: r["chk"] = str(e).replace("\n", " ")[:300]
    fa = sorted((f.Area, i) for i, f in enumerate(s.Faces))
    r["sliver_faces"] = [(i + 1, round(a, 5), s.Faces[i].Surface.__class__.__name__, [round(x, 2) for x in (s.Faces[i].BoundBox.XMin, s.Faces[i].BoundBox.YMin, s.Faces[i].BoundBox.ZMin, s.Faces[i].BoundBox.XMax, s.Faces[i].BoundBox.YMax, s.Faces[i].BoundBox.ZMax)]) for a, i in fa if a < 0.1]
    # narrow faces: area / perimeter^2 very small (needle), or width estimate 2A/perimeter < 0.1
    nar = []
    for i, f in enumerate(s.Faces):
        try: per = sum(e.Length for e in f.OuterWire.Edges)
        except Exception: continue
        w = 2 * f.Area / per if per > 0 else 0
        if w < 0.1 and f.Area >= 0.1: nar.append((i + 1, round(f.Area, 3), round(w, 4)))
    r["narrow_faces"] = nar
    el = sorted(e.Length for e in s.Edges)
    r["tiny_edges"] = [round(x, 5) for x in el if x < 0.02]
    r["n_edges_lt_0.1"] = sum(1 for x in el if x < 0.1)
    r["vol"] = s.Volume; r["area"] = s.Area
    r["solid_vols"] = [so.Volume for so in s.Solids]
    # free / multiply-shared edges in the BREP shell
    cnt = {}
    for f in s.Faces:
        for e in f.Edges:
            cnt[e.hashCode()] = cnt.get(e.hashCode(), 0) + 1
    r["edge_use_hist"] = {str(k): sum(1 for v in cnt.values() if v == k) for k in set(cnt.values())}
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
    r.update(mesh_facets=m.CountFacets, mesh_vol=m.Volume, mesh_solid=m.isSolid(), mesh_nonmanifold=m.hasNonManifolds(),
             mesh_nonuniform=m.countNonUniformOrientedFacets(), mesh_components=m.countComponents(),
             mesh_invalid_pts=m.hasInvalidPoints(), mesh_degenerate=len(m.getFacetSelection()) if False else None)
    try: r["mesh_has_invalid_neighbourhood"] = m.hasInvalidNeighbourhood()
    except Exception as e: pass
    r["t_pre"] = round(time.time() - t0, 1)
    if SELFINT:
        t1 = time.time()
        hs = m.hasSelfIntersections()
        r["mesh_selfint"] = len(m.getSelfIntersections()) if hs else 0
        if hs:
            si = m.getSelfIntersections()
            pts = []
            for it in si[:400]:
                pts.append([round(x, 2) for x in it[2]] if len(it) > 2 and hasattr(it[2], "__len__") else None)
            r["selfint_sample"] = pts[:12]
            xs = [p for p in pts if p]
            if xs: r["selfint_bb"] = [min(p[0] for p in xs), min(p[1] for p in xs), min(p[2] for p in xs), max(p[0] for p in xs), max(p[1] for p in xs), max(p[2] for p in xs)]
        r["t_selfint"] = round(time.time() - t1, 1)
    out.write(json.dumps(r) + "\n"); out.flush()
    print(key, r["valid"], r["bop"][:60], r.get("mesh_selfint"), r["t_pre"], r.get("t_selfint"), flush=True)
print("DONE")
