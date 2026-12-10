# Place the real CAD solids at each pose of the leg motion and measure overlaps and gaps (same leg).
#
# Frames: docs/leg-config/frames-from-cad.json (Juno, 2026-12-09), solved from the hole axes in
# spoide_assembly.FCStd, so pose 0 is the assembly to 0.001 mm. Index 0 = EndLegs (leg 1), 1 = MidLegs (leg 2),
# points are assembly (x, z); 120 poses, 3 deg of crank each. The old /tmp/legcfg/frames-wide.json had the wrong
# F47 and the middle legs on the wrong branch: never use it.
#
# Guard: before any sweep, every frame's pin spacings are compared with the hole spacings measured on the CAD
# parts themselves; more than 0.01 mm off anywhere stops the run.
#
# Use: inside FreeCAD with spoide_legs open (or set `doc` before exec), then run("EndLegs", step=2) or
# run("MidLegs", poses=range(0, 10)). A distToShape of 0 with no common volume is re-measured on meshes (false zeros).
# Sweeps leak memory: run 3 to 5 poses per process headless and aggregate.
import json, math, FreeCAD, Part
from FreeCAD import Vector, Placement, Matrix
if "doc" not in globals() or doc is None:
    doc = FreeCAD.getDocument("spoide_legs")
FRAMES_PATH = globals().get("FRAMES_PATH", "/home/null/Projects/spider-bot/docs/leg-config/frames-from-cad.json")
FR = {e["tag"]: e["frames"] for e in json.load(open(FRAMES_PATH))}
PART_JOINTS = {"D": ("6", "7"), "G": ("8", "9"), "B": ("6", "8"), "F": ("7", "9")}   # each part's stored frame
THIRD = {"B": "2", "F": "4"}                                                       # the body-end pin of B and F
def pl(p0, p1, ydep=0):
    ux, uy = p1[0]-p0[0], p1[1]-p0[1]; n = math.hypot(ux, uy); ux, uy = ux/n, uy/n
    m = Matrix(ux, 0, -uy, p0[0], 0, 1, 0, ydep, uy, 0, ux, p0[1], 0, 0, 0, 1)
    return Placement(m)
def part(nm, tag):
    return doc.getObject(f"{nm}_{tag}_Shape").Shape
def pins_xz(sh):
    """pin (x, z) centres of a part in its stored frame: circles of r 2.05 (the 4.1 sleeve holes)."""
    out = []
    for e in sh.Edges:
        try: c = e.Curve
        except Exception: continue
        if isinstance(c, Part.Circle) and abs(c.Radius - 2.05) < 0.01:
            p = (c.Center.x, c.Center.z)
            if not any(math.dist(p, q) < 0.05 for q in out): out.append(p)
    return out
def cad_spacing(tag):
    """hole spacings measured on the parts: 6-7 (D), 8-9 (G), 6-8, 2-6, 2-8 (B), 7-9, 4-7, 4-9 (F)."""
    S = {}
    for nm, (a, b) in PART_JOINTS.items():
        P = pins_xz(part(nm, tag))
        o = min(P, key=lambda p: math.hypot(*p))                      # first joint sits at the frame origin
        far = [p for p in P if p is not o]
        on_x = min(far, key=lambda p: abs(p[1]))                       # second joint lies on the frame's +x axis
        S[a + "-" + b] = math.dist(o, on_x)
        if nm in THIRD:
            t = [p for p in far if p is not on_x]
            assert len(t) == 1, f"{nm}_{tag}: expected 3 pins, found {len(P)}"
            S[THIRD[nm] + "-" + a] = math.dist(t[0], o); S[THIRD[nm] + "-" + b] = math.dist(t[0], on_x)
    return S
def guard(tag, tol=0.01):
    S = cad_spacing(tag); worst = (0.0, None, None)
    for i, f in enumerate(FR[tag]):
        for key, d in S.items():
            a, b = key.split("-"); e = abs(math.dist(f[a], f[b]) - d)
            if e > worst[0]: worst = (e, key, i)
    if worst[0] > tol:
        raise SystemExit(f"FRAMES DO NOT MATCH THE CAD ({tag}): {worst[1]} off by {worst[0]:.4f} mm at pose {worst[2]}; "
                         f"CAD spacings {dict((k, round(v, 3)) for k, v in S.items())}. Fix the frames file before sweeping.")
    return S, worst
def place(tag, f):
    S = {}
    for nm, (a, b) in PART_JOINTS.items():
        sh = part(nm, tag); s = sh.copy(); s.Placement = pl(f[a], f[b]).multiply(sh.Placement); S[nm] = s
    return S
def mesh_dist(a, b, dfl=0.02):
    """fallback: distToShape returns a false 0.000 on these lofted parts at some poses (found 2026-12-09: B-F 0 where the
    true gap is 5 to 16 mm). Nearest mesh vertex to mesh vertex, good to about the deflection."""
    import MeshPart
    ma = MeshPart.meshFromShape(Shape=a, LinearDeflection=dfl, AngularDeflection=0.1, Relative=False)
    mb = MeshPart.meshFromShape(Shape=b, LinearDeflection=dfl, AngularDeflection=0.1, Relative=False)
    pb = [(p.x, p.y, p.z) for p in mb.Points]
    return min(min(math.dist((p.x, p.y, p.z), q) for q in pb) for p in ma.Points)
PAIRS = [("D", "B"), ("D", "F"), ("G", "B"), ("G", "F"), ("B", "F"), ("D", "G")]
def run(tag, step=1, poses=None, pairs=PAIRS, rows=False):
    guard(tag)
    frames = FR[tag]; poses = list(range(0, len(frames), step)) if poses is None else list(poses)
    worst = {p: (1e9, None) for p in pairs}; hits = {p: [] for p in pairs}
    for i in poses:
        S = place(tag, frames[i])
        for p in pairs:
            d = S[p[0]].distToShape(S[p[1]])[0]
            v = S[p[0]].common(S[p[1]]).Volume if d < 1e-6 else 0.0
            if d < 1e-6 and v < 1e-4: d = mesh_dist(S[p[0]], S[p[1]])   # a touch with no volume: usually a false 0
            if rows: print("ROW %s %d %s-%s %.4f %.4f" % (tag, i, p[0], p[1], v, d), flush=True)
            if v > 1e-4: hits[p].append((i, round(v, 3)))
            elif d < worst[p][0]: worst[p] = (d, i)
    print(f"{tag}: {len(poses)} poses")
    for p in pairs:
        h = hits[p]
        print(f"  {p[0]}-{p[1]}:", f"OVERLAP in {len(h)} poses, worst {max(x[1] for x in h)} mm3 at pose {max(h, key=lambda x: x[1])[0]}" if h else "",
              f"closest gap {worst[p][0]:.2f} (pose {worst[p][1]})" if worst[p][1] is not None else "")
    return hits, worst
