# Exact confirmation in FreeCAD of the closest cases found by the point-cloud sweeps: common volume (boolean) and
# distToShape, with the legs-file BREPs placed by the frames file exactly as assembly_check.py does.
# Globals: JOBS = [ {"name":..., "a": spec, "b": spec}, ... ], OUT = jsonl path
#   spec = {"tag": "EndLegs"|"MidLegs", "part": "D|G|B|F|E", "pose": i, "mx": bool}   leg part (mx: mirrored about x = 46.125,
#          built from the *_Mirror part with a proper rigid placement)
#        | {"key": "A__HalfB"}                                                         static part, assembly frame
#        | {"cyl": [x, y0, z, r, len]} | {"cylj": [tag, pose, joint, y0_depth, r, len, mx]}   y-axis dummy cylinder
import FreeCAD, Part, json, math
from FreeCAD import Vector as V, Matrix, Placement
R = "/tmp/fable-review/"
FR = {e["tag"]: e["frames"] for e in json.load(open("/home/null/Projects/spider-bot/docs/leg-config/frames-from-cad.json"))}
PJ = {"D": ("6", "7"), "G": ("8", "9"), "B": ("6", "8"), "F": ("7", "9"), "E": ("1", "4")}
CACHE = {}
def brep(k):
    if k not in CACHE: CACHE[k] = Part.read(R + "brep/" + k + ".brep")
    return CACHE[k]
def plm(p0, p1, ydep=55.0):
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]; n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    return Matrix(ux, 0, -uy, p0[0], 0, 1, 0, ydep, uy, 0, ux, p0[1], 0, 0, 0, 1)
MX = Matrix(-1, 0, 0, 92.25, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1); MZ = Matrix(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1)
def build(sp):
    if "cyl" in sp:
        x, y0, z, r, L = sp["cyl"]; return Part.makeCylinder(r, L, V(x, y0, z), V(0, 1, 0))
    if "cylj" in sp:
        tag, pose, jn, yd, r, L, mx = sp["cylj"]; x, z = FR[tag][pose][jn]
        if mx: x = 92.25 - x
        return Part.makeCylinder(r, L, V(x, 55.0 + yd, z), V(0, 1, 0))
    if "key" in sp: return brep(sp["key"]).copy()
    part, tag = sp["part"], sp["tag"]; f = FR[tag][sp["pose"]]; a, b = PJ[part]; m = plm(f[a], f[b])
    if sp.get("mx"):
        if part == "E": src = brep("L__E_Horn"); mm = MX.multiply(m).multiply(MZ)       # the horn is symmetric in z
        else: src = brep(f"L__{part}_{tag}_Mirror_Shape"); mm = MX.multiply(m).multiply(MZ)
    else:
        src = brep("L__E_Horn" if part == "E" else f"L__{part}_{tag}_Shape"); mm = m
    s = src.copy(); s.Placement = Placement(mm).multiply(s.Placement); return s
out = open(OUT, "a")
for J in JOBS:
    a, b = build(J["a"]), build(J["b"]); r = dict(name=J["name"])
    try:
        d, pts, info = a.distToShape(b); r["dist"] = round(d, 5); r["at"] = [round(x, 3) for x in pts[0][0]] if pts else None
    except Exception as e: r["dist_err"] = str(e)[:100]
    if J.get("common", True):
        try:
            c = a.common(b); r["common_vol"] = round(c.Volume, 6); r["common_solids"] = len(c.Solids)
            if c.Volume > 1e-9:
                bb = c.BoundBox; r["common_bb"] = [round(x, 3) for x in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)]
        except Exception as e: r["common_err"] = str(e)[:100]
    out.write(json.dumps(r) + "\n"); out.flush(); print(json.dumps(r), flush=True)
print("DONE")
