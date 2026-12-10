# Middle-leg F inner arm (knee 7 -> crank 4), rebuilt 2026-12-09 (v2 of f_pad.py's arm, middle legs only).
# Why: f_pad.py's arm drops ~16 mm in depth (inner cheek 25.7 -> pad 9.5) within ~3 mm along the arm. Its sections are
# upright rings stretched by sqrt(1 + slope^2) and clamped, so the arm became a thin blade with a fin at the pad
# ("mangled" 4-7 linkage), and it left a lip under the pad (Fable review finding 3: 0.37 over the servo screw head).
# The space is tight: the neighbouring end leg's F (all relative timings) sits below depth 11.5 out to s ~9.2 along
# the arm, and the joint-4 washer/head (r 3.0 / 2.25 over 11.5..14.7) needs the arm at s <= 12.7 above the pad.
# Shape now (all sections perpendicular to the path, so nothing is stretched):
#   - the kept knee stub (f_pad's corridor cut at s 6, seam loft 0.15 inset) -> a level elliptic rod (W 7 x 4.2) at
#     depth RD 25.5 (top 27.6, under the gap layer 27.7),
#   - a bend of radius RB 3 (pipe-shell sweep, fixed binormal) -> an upright rod, knee face s 8.5, j4 face s 12.7,
#   - a heel: below depth 14.2 the knee face moves smoothly to s 10.45 by depth 11.8 (loft of level ellipses every
#     1 mm; uneven spacing made the loft overshoot), so the rod clears the neighbour where it passes under,
#   - a pad plate 7.5..11.5 replacing the r4.5 knuckle: outline = knuckle circle + two r1.45 circles at
#     (s 12.0, n +2.2) and (s 11.55, n -2.2) with exact tangents (circles only: the fillet fails on ellipse arcs),
#     edges filleted r1; the +n corner sits further toward j4 because the neighbour reaches further on that side.
#   - joint-4 hole, then the knee crescent and gap rings (knee_bridge.py), as f_pad.py.
# Checked (E2): valid single solid, mesh closed with no self-intersections, nothing below depth 7.5, neighbour end-F
# 1.36 (voxel map, all timings; f_pad arm 0.90), washer 0.30, head 1.06. See CAD-NOTES "Middle-leg F arm".
# Run headless; globals CANDS (list of parameter dicts; default E2), OUTD.
import Part, FreeCAD as App, math, json, os, MeshPart
V = App.Vector
G = dict(globals())
exec(open('/home/null/Projects/spider-bot/docs/cad-scripts/f_pad.py').read().split("JOBS_F = ")[0])
CANDS = G.get("CANDS", [dict(name="E2", RD=25.5, RB=3.0, SKT=8.5, SJ=12.7, SKB=10.45, W=7.0, M=0.2, FIL=1.0, PA_S=(12.0, 11.55), PA_N=2.2, PA_R=1.45)])
OUTD = G.get("OUTD", "/tmp/fmid/out/"); os.makedirs(OUTD, exist_ok=True)
PLM = App.Placement(App.Vector(-17.52219646319164, 0, 9.388954696988703), App.Rotation(App.Vector(0, 1, 0), 0))
n = "F_MidLegs"
s0 = Part.read(HBO + n + "_Shape.brep"); P = pins(s0); (px, pz), c, base = frame(s0)
knee = (px, pz); j4 = [k for k, v in P.items() if max(v) < c][0]
L = math.dist(knee, j4); u = V((j4[0] - knee[0]) / L, 0, (j4[1] - knee[1]) / L); nn = V(-u.z, 0, u.x); Y = V(0, 1, 0)
d0 = c - OFF; PLO, PHI = PAD_IN, PAD_IN + T          # pad 7.5 .. 11.5
def Q(sv, y, nv=0.0): return V(knee[0], 0, knee[1]) + u * sv + nn * nv + Y * y
tool = corridor(knee, j4, c, S1); kept = s0.cut(tool)
kept = Part.Shape(max(kept.Solids, key=lambda x: x.Volume)) if len(kept.Solids) > 1 else kept
org = V(knee[0], 0, knee[1]) + u * S1
seam = [f for f in kept.Faces if f.Surface.__class__.__name__ == "Plane" and abs(abs(f.normalAt(0, 0).dot(u)) - 1) < 1e-6
        and abs((f.CenterOfMass - org).dot(u)) < 1e-6]
assert len(seam) == 1
r0 = seam_ring(seam[0].OuterWire, org, nn, u, INSET); r1 = r0.copy(); r1.translate(u * -OVERLAP)
web = crescent(px, pz, c, base, JOBS[n][1], JOBS[n][2]).fuse(rings(px, pz, c)).removeSplitter()
ref = Part.read(G["REF"]) if G.get("REF") else s0
def hull2(pts):
    pts = sorted(set(pts)); lo = []; hi = []
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]

def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def ell(sc, y, b, a, no=0.0):
    C = Q(sc, y, no); return Part.Wire(Part.Ellipse(C + nn * a, C + u * b, C).toShape())
def plate_outline(sc, no, b, a, filr):
    """analytic outline: knuckle circle arc + two tangent lines + ellipse arc (dense search for the tangents)"""
    NP = 3600
    cp = [(L + R * math.cos(2 * math.pi * i / NP), R * math.sin(2 * math.pi * i / NP), "c", 2 * math.pi * i / NP) for i in range(NP)]
    ep = [(sc + b * math.sin(2 * math.pi * i / NP), no + a * math.cos(2 * math.pi * i / NP), "e", 2 * math.pi * i / NP) for i in range(NP)]
    pts = sorted(cp + ep, key=lambda p: (p[0], p[1])); lo = []; hi = []
    def cr(o, x, y): return (x[0] - o[0]) * (y[1] - o[1]) - (x[1] - o[1]) * (y[0] - o[0])
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    h = lo[:-1] + hi[:-1]
    # runs of c and e around the hull
    sw = [i for i in range(len(h)) if h[i][2] != h[i - 1][2]]
    assert len(sw) == 2, sw
    runs = []
    for k in range(2):
        i0, i1 = sw[k], sw[(k + 1) % 2] - 1
        idx = list(range(i0, i1 + 1)) if i1 >= i0 else list(range(i0, len(h))) + list(range(0, i1 + 1))
        runs.append([h[i] for i in idx])
    edges = []
    def P3(p, y=PLO): return Q(p[0], y, p[1])
    for r in runs:
        if r[0][2] == "c":
            m = r[len(r) // 2]; edges.append(Part.Arc(P3(r[0]), P3(m), P3(r[-1])).toShape())
        else:
            m = r[len(r) // 2]; edges.append(Part.Arc(P3(r[0]), P3(m), P3(r[-1])).toShape() if False else None)
            C = Q(sc, PLO, no); E = Part.Ellipse(C + nn * a, C + u * b, C)
            u0 = E.parameter(P3(r[0])); u1 = E.parameter(P3(r[-1])); um = E.parameter(P3(m))
            # pick the direction that passes the mid point
            def inside(x, lo_, hi_): return (x - lo_) % (2 * math.pi) <= (hi_ - lo_) % (2 * math.pi)
            if inside(um, u0, u1): edges[-1] = Part.ArcOfEllipse(E, u0, u0 + (u1 - u0) % (2 * math.pi)).toShape()
            else: edges[-1] = Part.ArcOfEllipse(E, u1, u1 + (u0 - u1) % (2 * math.pi)).toShape()
    # tangent lines between the runs' ends
    ends = [(runs[0][-1], runs[1][0]), (runs[1][-1], runs[0][0])]
    out = [edges[0], Part.LineSegment(P3(ends[0][0]), P3(ends[0][1])).toShape(), edges[1], Part.LineSegment(P3(ends[1][0]), P3(ends[1][1])).toShape()]
    w = Part.Wire(Part.__sortEdges__(out)); assert w.isClosed(), "outline not closed"
    f = Part.Face(w)
    if f.normalAt(0, 0).y < 0: f.reverse()
    pl = f.extrude(Y * (PHI - PLO))
    if pl.Volume < 0: pl.reverse()
    if filr:
        pl = pl.makeFillet(filr, [e for e in pl.Edges if e.BoundBox.YLength < 1e-6])
    return pl
def plate_outline2(sA, nA, rA, filr):
    """pad outline from circles only: knuckle (L, 0, R) and two r rA circles at (sA, +-nA); exact outer tangents; edges filleted."""
    sP, sM = (sA, sA) if not isinstance(sA, (tuple, list)) else sA
    Cs = [((L, 0.0), R), ((sP, nA), rA), ((sM, -nA), rA)]          # counter-clockwise in (s, n)
    T = []
    for i in range(3):
        (c1, r1_), (c2, r2_) = Cs[i], Cs[(i + 1) % 3]
        dx, dy = c2[0] - c1[0], c2[1] - c1[1]; Ld = math.hypot(dx, dy); ux_, uy_ = dx / Ld, dy / Ld
        cf = (r1_ - r2_) / Ld; sf = math.sqrt(1 - cf * cf); Nx, Ny = ux_ * cf + uy_ * sf, uy_ * cf - ux_ * sf
        T.append(((c1[0] + r1_ * Nx, c1[1] + r1_ * Ny), (c2[0] + r2_ * Nx, c2[1] + r2_ * Ny)))
    def P(p): return Q(p[0], PLO, p[1])
    E = []
    for i in range(3):
        (c, r_) = Cs[(i + 1) % 3]; a_in = T[i][1]; a_out = T[(i + 1) % 3][0]
        t0 = math.atan2(a_in[1] - c[1], a_in[0] - c[0]); t1 = math.atan2(a_out[1] - c[1], a_out[0] - c[0])
        dt = (t1 - t0) % (2 * math.pi)
        if dt > math.pi * 1.999 or dt < 1e-9: raise RuntimeError("arc span")
        # counter-clockwise from in to out unless that is the long way round (the hull uses the outer side)
        tm = t0 + dt / 2; mid = (c[0] + r_ * math.cos(tm), c[1] + r_ * math.sin(tm))
        E.append(Part.LineSegment(P(T[i][0]), P(T[i][1])).toShape())
        E.append(Part.Arc(P(a_in), P(mid), P(a_out)).toShape())
    w = Part.Wire(Part.__sortEdges__(E)); assert w.isClosed(), "outline2 not closed"
    f = Part.Face(w)
    if f.normalAt(0, 0).y < 0: f.reverse()
    pl = f.extrude(Y * (PHI - PLO))
    if pl.Volume < 0: pl.reverse()
    v0 = pl.Volume
    if filr: pl = pl.makeFillet(filr, [e for e in pl.Edges if e.BoundBox.YLength < 1e-6])
    assert pl.Volume < v0, "fillet added material"
    return pl
RES = {}
for cd in CANDS:
    nm = cd["name"]
    try:
        RD, RB, SKT, SJ, SKB, W, M, FIL = cd["RD"], cd["RB"], cd["SKT"], cd["SJ"], cd["SKB"], cd["W"], cd["M"], cd["FIL"]
        YH0, YH1 = cd.get("YH0", 11.8), cd.get("YH1", 14.2)
        SC = (SKT + SJ) / 2; TH = SJ - SKT; SA = SC - RB; k2 = math.sqrt(.5); YB = RD - RB
        spine = Part.Wire([Part.Arc(Q(SA, RD), Q(SA + RB * k2, RD - RB + RB * k2), Q(SC, YB)).toShape()])
        C0 = Q(SA, RD); prof = Part.Wire(Part.Ellipse(C0 + nn * (W / 2), C0 + Y * (TH / 2), C0).toShape())
        ps = Part.BRepOffsetAPI.MakePipeShell(spine); ps.setBiNormalMode(nn); ps.add(prof, False, False); ps.build(); ps.makeSolid()
        bend = Part.Shape(ps.shape().Solids[0])
        if bend.Volume < 0: bend.reverse()
        endw = [w for w in [Part.Wire(f.OuterWire) for f in bend.Faces if f.Surface.__class__.__name__ == "Plane"] if abs(w.CenterOfMass.y - YB) < 1e-6]
        ys = [YB - i * 1.0 for i in range(int(round(YB - 9.5)) + 1)]
        secs = [ell(SC, YB, TH / 2, W / 2)]
        for y in ys[1:]:
            sk = SKB + (SKT - SKB) * sm((y - YH0) / (YH1 - YH0)); secs.append(ell((sk + SJ) / 2, y, (SJ - sk) / 2, W / 2))
        col = Part.makeLoft(secs, True, False, False, 3)
        if col.Volume < 0: col.reverse()
        lead = Part.makeLoft([r1, r0, prof], True, False)
        if lead.Volume < 0: lead.reverse()
        arm, fza = fuse1(lead, bend); assert arm is not None, "lead+bend"
        arm, fzb = fuse1(arm, col); assert arm is not None, "arm+col"
        assert abs(arm.BoundBox.YMax - RD - TH / 2) < 0.2 and arm.BoundBox.DiagonalLength < 40, "arm bbox %s" % arm.BoundBox
        plate = plate_outline2(tuple(cd['PA_S']) if 'PA_S' in cd else (SKB + SJ) / 2, cd.get('PA_N', 2.3), cd.get('PA_R', (SJ - SKB) / 2 + M), FIL)
        new, fz1 = fuse1(kept, arm); assert new is not None, "arm"
        new, fz2 = fuse1(new, plate); assert new is not None, "plate"
        new = holes(new, [j4])
        new2, fz3 = fuse1(new, web); assert new2 is not None, "crescent"
        m = MeshPart.meshFromShape(Shape=new2, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
        si = len(m.getSelfIntersections()) if m.hasSelfIntersections() else 0
        P2 = pins(new2)
        r = dict(cd, valid=new2.isValid(), solids=len(new2.Solids), selfint=si, mesh_solid=m.isSolid(), j4=sorted(P2.get(j4, [])),
                 below745=round(new2.common(Part.makeBox(60, 17.45, 60, V(j4[0] - 30, -10, j4[1] - 30))).Volume, 4),
                 top=round(new2.common(Part.makeBox(60, 10, 60, V(knee[0] - 30, 27.7, knee[1] - 30))).Volume - s0.common(Part.makeBox(60, 10, 60, V(knee[0] - 30, 27.7, knee[1] - 30))).Volume, 3),
                 vol=round(new2.Volume, 1), vol_ref=round(ref.Volume, 1), gap=round(gapsec(new2, px, pz, c), 2), fz=(fza, fzb, fz1, fz2, fz3))
        RES[nm] = r
        new2.exportBrep(OUTD + nm + ".brep")
        pl = App.Placement(App.Vector(-17.52219646319164, 0, 9.388954696988703), App.Rotation(180, -84.7755, 180))
        st = new2.copy(); st.Placement = pl
        MeshPart.meshFromShape(Shape=st, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False).write(OUTD + nm + "_stored.stl")
        m.write(OUTD + nm + "_raw.stl")
    except Exception as ex:
        import traceback; RES[nm] = dict(cd, error=repr(ex)[:300], tb=traceback.format_exc()[-400:])
    print("\nRESULT", json.dumps({nm: RES[nm]}), flush=True)
json.dump(RES, open(OUTD + "report.json", "w"), indent=1)
