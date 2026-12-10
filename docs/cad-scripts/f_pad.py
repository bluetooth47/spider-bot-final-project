# F crank pad stepped out 4.25 (2026-12-09, Juno's recommendation 2), on today's repaired F parts.
# The joint-4 pad moves from depth 3.25..7.25 to 7.5..11.5, so F clears the servo's horn screw (new horn E, horn.py:
# boss top at depth 7.2, 0.3 under F) and the joint-4 screw goes in from outside into a nut trapped in the horn.
#
# Only F's inner arm (knee 7 -> crank 4) is replaced; the knee knuckles, the outer arm to 9 and the fork gap are kept.
#   1. cut the old inner arm away beyond s = S1 along 7->4 (a corridor +-5 wide, below the gap layer, past joint 4),
#   2. fuse the new arm: legs_final's bar() recipe (8 wide, 7 x 5 mid) from the knee's inner cheek (depth c - 4.3) to
#      the new pad depth 9.5, plus the r 4.5 knuckle at joint 4 and the 4.1 hole. The new arm starts from the kept
#      stub's own cut outline at S1 = 6 (at 5 the crescent's edge grazed the cut face), inset 0.15 and reaching 0.5 back into the stub, so the two never share a
#      near-coincident surface (today's parts sit up to 0.16 mm off the recipe there; starting on the recipe, or on the
#      exact outline re-sampled, left slivers that self-intersect in the mesh). The seam is a 0.15 ledge (0.08 left a sliver on the end leg). Recipe
#      sections take over from S1 + 1.5.
#      Over the pad the arm is 0.05 thinner each side than the knuckle (7.55..11.45), so its round top and bottom do not
#      touch the knuckle's flat faces tangentially (that tangency made the fuse fail).
#   3. fuse the knee crescent and gap rings last (knee_bridge.py, F: centre 65, span 160).
# Middle legs: ease "late" = smoothstep(x^3): the arm's underside stays high out of the knee (the neighbouring end leg's
# joint-4 knuckle, now at 7.5..11.5 too, passes under it) and lands on the pad with zero slope. legs_final's x^2.5 hit
# the pad at slope 5 (loft overshoot, mesh self-intersections); smoothstep(x^1.8) brought the underside down too early
# (end-leg F to middle-leg F 0.34 at pose 0,0); smoothstep(x^2.5) still self-intersected. With x^3: 1.35 (was 1.57).
# End legs: the smoothstep (10.7 -> 9.5 is almost flat). Sections every 1.0 mm.
# Run headless; optional globals ONLY, OUT.
import Part, FreeCAD as App, math, json, os
V = App.Vector
HBO = "/home/null/Projects/spider-bot/docs/handoff-2026-12-09/breps/out/"
_out = globals().get("OUT", "/tmp/spider-takeover/fp/")
_kb = open('/home/null/Projects/spider-bot/docs/cad-scripts/knee_bridge.py').read().split("RES = {}")[0]
exec(_kb)                                           # pins, frame, crescent, rings, gapsec, fuse1, JOBS
OUT = _out; os.makedirs(OUT, exist_ok=True)
_s3 = open('/home/null/Projects/spider-bot/docs/cad-scripts/style3d.py').read().replace("FR = _NoFrames()", "")
exec(_s3)                                           # bar, knuckle, holes (style3d), T, GAP, OFF
R = 4.5; ARM = dict(w=8.0, t=T, mid_w=7.0, mid_t=5.0); _bar = bar
def bar(pA, pB, d0, d1, pa=PAD, pb=PAD, **kw):
    a = dict(ARM); a.update(kw); return _bar(pA, pB, d0, d1, pa, pb, **a)
PAD_IN, S1, HALF = 7.5, 6.0, 5.0
INSET, OVERLAP = 0.15, 0.5
LATE_P = float(globals().get("LATE_P", 3.0))          # middle legs' ease exponent (see below)
STEP = 1.0                                            # loft section spacing along the arm (0.5 makes the loft wiggle)
D_PAD = PAD_IN + T / 2                                # 9.5, centre of the new pad
def corridor(knee, j4, c, s0):
    """prism along knee->j4 from s0 to past joint 4, +-HALF wide, from below the part up to 0.5 into the gap layer."""
    L = math.dist(knee, j4); u = ((j4[0] - knee[0]) / L, (j4[1] - knee[1]) / L); n = (-u[1], u[0])
    s1 = L + R + 1.5; ylo, yhi = -10.0, c - T / 2 - GAP + 0.5
    def q(s, w): return V(knee[0] + u[0] * s + n[0] * w, ylo, knee[1] + u[1] * s + n[1] * w)
    return Part.Face(Part.makePolygon([q(s0, -HALF), q(s1, -HALF), q(s1, HALF), q(s0, HALF), q(s0, -HALF)])).extrude(V(0, yhi - ylo, 0))
def arm_secs(pA, pB, d0, d1, ease, pa=PAD, pb=PAD, w=ARM["w"], t=ARM["t"], mid_w=ARM["mid_w"], mid_t=ARM["mid_t"]):
    """style3d.bar()'s sections, returned as (s, wire) so the loft can start from an existing face."""
    L = math.dist(pA, pB); u = ((pB[0] - pA[0]) / L, (pB[1] - pA[1]) / L); n = V(-u[1], 0, u[0]); span = max(L - pa - pb, 1e-6)
    def dep(s):
        if s <= pa: return d0
        if s >= L - pb: return d1
        x = (s - pa) / span
        if ease == "late":                       # stays high out of the knee like legs_final's x^2.5, but lands on the pad
            u = x ** LATE_P; return d0 + (d1 - d0) * u * u * (3 - 2 * u)   # with zero slope (x^2.5 alone hit it at slope 5: loft overshoot)
        return d0 + (d1 - d0) * x * x * (3 - 2 * x)
    def slope(s, h=0.05): return (dep(min(L, s + h)) - dep(max(0, s - h))) / (min(L, s + h) - max(0, s - h))
    m = max(6, int(L / STEP)); out = []
    for i in range(m + 1):
        s = L * i / m; q = 1 - abs((s - L / 2) / (L / 2)); ww = w + (mid_w - w) * q
        e = min(s, L - s); g = max(0.0, min(1.0, (e - (pa if s < L / 2 else pb) - 1.0) / 4.0)); tt = t + (mid_t - t) * g
        y, ht = dep(s), tt / 2 * math.sqrt(1 + slope(s) ** 2)
        lo, hi = max(y - ht, min(d0, d1) - T / 2), min(y + ht, max(d0, d1) + T / 2)
        k = max(0.0, min(1.0, (s - (L - pb - 2.0)) / 2.0)); lo, hi = lo + 0.05 * k, hi - 0.05 * k   # pad: 0.05 inside the knuckle's faces
        out.append((s, ring(P3((pA[0] + u[0] * s, pA[1] + u[1] * s), (lo + hi) / 2), n, ww / 2, (hi - lo) / 2, m=24)))
    return out
def seam_ring(w, C, n, ax, inset=0.0, m=96):
    """the stub's cut outline re-sampled like ring() (periodic, starting on the +n side, turning toward +y, so the loft
    does not twist), moved inset mm inward in its plane."""
    pts = w.discretize(Number=m + 1)
    if (pts[0] - pts[-1]).Length < 1e-6: pts = pts[:-1]
    if inset:                                        # move each point inward in the section plane (normal ax)
        cen = sum(pts, V()) * (1.0 / len(pts)); q = []
        for i, p in enumerate(pts):
            t = pts[(i + 1) % len(pts)] - pts[i - 1]; nn = t.cross(ax); nn.normalize()
            if nn.dot(cen - p) < 0: nn = nn * -1
            q.append(p + nn * inset)
        pts = q
    k = max(range(len(pts)), key=lambda i: (pts[i] - C).dot(n)); pts = pts[k:] + pts[:k]
    if (pts[1] - pts[0]).y < 0: pts = [pts[0]] + pts[1:][::-1]
    c = Part.BSplineCurve(); c.interpolate(pts, PeriodicFlag=True); return Part.Wire(c.toShape())
def fuse1(a, b):                                    # knee_bridge's, but a null result at one tolerance tries the next
    for fz in (0.0, 1e-4, 1e-3, 5e-3, 1e-2):
        try:
            r = a.fuse(b) if fz == 0 else a.fuse([b], fz)
            try: r = r.removeSplitter()
            except Exception: pass
            if len(r.Solids) == 1 and r.isValid(): return Part.Shape(r.Solids[0]), fz
        except Exception: pass
    return None, None
JOBS_F = {"F_EndLegs": None, "F_MidLegs": "late"}
ONLY = globals().get("ONLY")
RES = {}
for n, ease in JOBS_F.items():
    if ONLY and n not in ONLY: continue
    s = Part.read(HBO + n + "_Shape.brep"); P = pins(s); (px, pz), c, base = frame(s)
    knee = (px, pz); j4 = [k for k, v in P.items() if max(v) < c][0]; j9 = [k for k, v in P.items() if k != knee and min(v) > c][0]
    tool = corridor(knee, j4, c, S1)
    kept = s.cut(tool)
    kept = Part.Shape(max(kept.Solids, key=lambda x: x.Volume)) if len(kept.Solids) > 1 else kept
    pl = App.Vector((j4[0] - knee[0]), 0, (j4[1] - knee[1])).normalize(); org = V(knee[0], 0, knee[1]) + pl * S1
    seam = [f for f in kept.Faces if f.Surface.__class__.__name__ == "Plane" and abs(abs(f.normalAt(0, 0).dot(pl)) - 1) < 1e-6
            and abs((f.CenterOfMass - org).dot(pl)) < 1e-6]
    if len(seam) != 1: print("   %s: %d seam faces" % (n, len(seam)), flush=True); continue
    r0 = seam_ring(seam[0].OuterWire, org, V(-pl.z, 0, pl.x), pl, INSET); r1 = r0.copy(); r1.translate(pl * -OVERLAP)
    secs = [r1, r0] + [w for sv, w in arm_secs(knee, j4, c - OFF, D_PAD, ease) if sv >= S1 + 1.5]
    arm = Part.makeLoft(secs, True, False)
    if arm.Volume < 0: arm.reverse()
    new, fz1 = fuse1(kept, arm)
    if new is None: print("   %s: ARM FUSE FAILED" % n, flush=True); continue
    new, fz1b = fuse1(new, knuckle(j4, D_PAD, r=R))
    if new is None: print("   %s: KNUCKLE FUSE FAILED" % n, flush=True); continue
    new = holes(new, [j4])
    cen, span = JOBS[n][1], JOBS[n][2]
    web = crescent(px, pz, c, base, cen, span).fuse(rings(px, pz, c)).removeSplitter()
    new2, fz2 = fuse1(new, web)
    if new2 is None: print("   %s: CRESCENT FUSE FAILED" % n, flush=True); continue
    P2 = pins(new2)
    RES[n] = dict(fuzzy=(fz1, fz1b, fz2), valid=new2.isValid(), solids=len(new2.Solids), j4_levels=sorted(P2.get(j4, [])),
                  gap_section=round(gapsec(new2, px, pz, c), 2), pieces_cut=len(s.cut(tool).Solids))
    new2.exportBrep(OUT + "%s_Shape.brep" % n); new.exportBrep(OUT + "%s_Shape.nocrescent.brep" % n)
    print("   %s: %s" % (n, RES[n]), flush=True)
json.dump(RES, open(OUT + "fpad_report.json", "w"), indent=1)
