# Knee bridges (2026-12-09, terminal session): a slim, smooth crescent web joining the two cheeks of the fork at
# B's joint 6 and F's joint 7, on the repaired parts (user's option 2: keep today's parts, add a crescent).
#
# Crescent: outer edge r(t) = (RK - 0.1) + (RM - RK + 0.1) * sin^2(pi t), so it leaves the r 4.5 knuckle tangentially at
# both ends and swells to RM in the middle; inner edge an arc at RI inside the knuckle; across both cheeks and the gap;
# 1.5 fillets on its outer face edges; D's r 4.8 clearance and the pin hole cut through it.
#
# Placement, in each part's stored frame (0 = toward joint 8 for B, joint 9 for F, positive toward +z), from the
# CAD-solved motion (docs/leg-config/frames-from-cad.json): D sweeps B +46.8..+94.0 (end) / +23.1..+80.1 (middle),
# F -120.2..-86.5 / -152.6..-104.3. With D's half-width + 0.5 clearance (asin(4/r)) the crescent's material (r > 4.8)
# stays in the free arc (at r 4.8 the crescent has no thickness left; its material keeps 5+ deg off D's envelope).
# Centres sit near the old bridges (B -90, F +65) so the crescent swallows what is left of them. Centre and span were
# scanned so the fused part meshes as one closed solid with no self-intersections: where the crescent's fillet nearly
# coincides with an old nub face the mesh self-intersects (B at -90/160), so B sits at -100/170 and -98/166; a
# 0.07-0.09 mm3 lip of the old nub stays at one face edge (trimming it with a coincident-surface cut broke the mesh).
# A ring (r 4.5, 1.0 deep) fills the knuckle's edge fillet on each cheek's gap-facing face: without it the crescent's
# end faces poke out of that fillet as slivers that self-intersect in the mesh. It is hidden inside the fork gap and
# stays within the cheek, so D's 0.3 running gap is unchanged.
#
# Run headless: freecadcmd -c "exec(open('.../knee_bridge.py').read())"; optional globals ONLY, CENS, OUT.
import Part, FreeCAD as App, math, json, os
V = App.Vector
T, GAP, RK = 4.0, 0.3, 4.5; OFF = T + GAP; RC = RK + GAP; RI = 3.0
RM = float(globals().get("RM", 7.5)); FIL = float(globals().get("FIL", 1.5))
HB = "/home/null/Projects/spider-bot/docs/handoff-2026-12-09/breps/"
OUT = globals().get("OUT", "/tmp/spider-takeover/kb/")
os.makedirs(OUT, exist_ok=True)
# name: (base brep, crescent centre, span, old bridge (centre, span))
JOBS = {
    "B_EndLegs": (HB + "out/B_EndLegs_Shape.prebridge.brep", -100.0, 170.0, (-90.0, 110.0)),
    "B_MidLegs": (HB + "out/B_MidLegs_Shape.prebridge.brep", -98.0, 166.0, (-90.0, 110.0)),
    "F_EndLegs": (HB + "out/F_EndLegs_Shape.brep", 65.0, 160.0, (65.0, 70.0)),
    "F_MidLegs": (HB + "out/F_MidLegs_Shape.brep", 65.0, 160.0, (65.0, 70.0)),
}
for k, v in globals().get("CENS", {}).items(): JOBS[k] = (JOBS[k][0], v[0], v[1], JOBS[k][3])
ONLY = globals().get("ONLY")
def pins(s):
    P = {}
    for e in s.Edges:
        try: c = e.Curve
        except Exception: continue
        if isinstance(c, Part.Circle) and abs(c.Radius - 2.05) < 0.01:
            P.setdefault((round(c.Center.x, 3), round(c.Center.z, 3)), set()).add(round(c.Center.y, 2))
    return P
def frame(s):
    P = pins(s); knee = [k for k, v in P.items() if len(v) >= 4][0]; ys = sorted(P[knee]); c = (ys[1] + ys[2]) / 2
    ref = [k for k, v in P.items() if k != knee and min(v) > c][0]          # arm on the outer (+y) cheek: to 8 / 9
    return knee, c, math.atan2(ref[1] - knee[1], ref[0] - knee[0])
def crescent(px, pz, c, base, cen, span, rm=RM, fil=FIL):
    a0 = base + math.radians(cen - span / 2); a1 = base + math.radians(cen + span / 2)
    y0 = c - OFF - T / 2; H = 2 * OFF + T
    pts = []
    for i in range(41):
        t = i / 40; a = a0 + (a1 - a0) * t; r = (RK - 0.1) + (rm - RK + 0.1) * math.sin(math.pi * t) ** 2
        pts.append(V(px + r * math.cos(a), y0, pz + r * math.sin(a)))
    bs = Part.BSplineCurve(); bs.interpolate(pts); am = (a0 + a1) / 2
    def q(r, a): return V(px + r * math.cos(a), y0, pz + r * math.sin(a))
    inner = Part.Arc(q(RI, a1), q(RI, am), q(RI, a0)).toShape()
    w = Part.Wire([bs.toShape(), Part.makeLine(pts[-1], q(RI, a1)), inner, Part.makeLine(q(RI, a0), pts[0])])
    web = Part.Face(w).extrude(V(0, H, 0))
    if fil:
        es = [e for e in web.Edges if e.BoundBox.YLength < 1e-6 and e.Length > 3 and math.hypot(e.CenterOfMass.x - px, e.CenterOfMass.z - pz) > RK]
        web = web.makeFillet(fil, es)
    web = web.cut(Part.makeCylinder(RC, T + 2 * GAP, V(px, c - T / 2 - GAP, pz), V(0, 1, 0)))
    return web.cut(Part.makeCylinder(2.05, 400, V(px, -200, pz), V(0, 1, 0)))
def rings(px, pz, c, depth=1.0):
    out = []
    for sgn in (-1, 1):
        face = c + sgn * (T / 2 + GAP)                     # the cheek's gap-facing face
        y0 = face if sgn > 0 else face - depth
        out.append(Part.makeCylinder(RK, depth, V(px, y0, pz), V(0, 1, 0)).cut(Part.makeCylinder(2.05, 400, V(px, -200, pz), V(0, 1, 0))))
    return out
def knuckles(px, pz, c):
    ks = []
    for d in (c - OFF, c + OFF):
        k = Part.makeCylinder(RK, T, V(px, d - T / 2, pz), V(0, 1, 0)); k = k.makeFillet(1.0, k.Edges); ks.append(k)
    return ks
def wedge(px, pz, y0, h, a0, a1, r0=3.0, r1=8.5):
    am = (a0 + a1) / 2
    def q(r, a): return V(px + r * math.cos(a), y0, pz + r * math.sin(a))
    w = Part.Wire([Part.Arc(q(r0, a0), q(r0, am), q(r0, a1)).toShape(), Part.makeLine(q(r0, a1), q(r1, a1)),
                   Part.Arc(q(r1, a1), q(r1, am), q(r1, a0)).toShape(), Part.makeLine(q(r1, a0), q(r0, a0))])
    return Part.Face(w).extrude(V(0, h, 0))
def gapsec(s, px, pz, c):
    slab = Part.makeCylinder(12, T + 2 * GAP - 0.4, V(px, c - T / 2 - GAP + 0.2, pz), V(0, 1, 0))
    return s.common(slab).Volume / (T + 2 * GAP - 0.4)
def fuse1(a, b):
    for fz in (0.0, 1e-4, 1e-3, 5e-3, 1e-2):
        r = a.fuse(b) if fz == 0 else a.fuse([b], fz)
        try: r = r.removeSplitter()
        except Exception: pass
        if len(r.Solids) == 1 and r.isValid(): return Part.Shape(r.Solids[0]), fz
    return None, None
RES = {}
for n, (path, cen, span, (oc, osp)) in JOBS.items():
    if ONLY and n not in ONLY: continue
    s = Part.read(path); (px, pz), c, base = frame(s)
    web = crescent(px, pz, c, base, cen, span)
    web = web.fuse(rings(px, pz, c)).removeSplitter()
    new, fz = fuse1(s, web)
    if new is None: print("   %s: FUSE FAILED at centre %.1f span %.1f" % (n, cen, span), flush=True); continue
    # what is left of the old bridge outside the crescent and the exact filleted knuckles (reported, not cut)
    a0 = base + math.radians(oc - osp / 2 - 15); a1 = base + math.radians(oc + osp / 2 + 15)
    left = {}
    for lab, (ylo, yhi) in (("in", (c - OFF - T / 2 - 0.5, c - OFF + T / 2)), ("gap", (c - T / 2 - GAP, c + T / 2 + GAP))):
        try:
            l = new.common(wedge(px, pz, ylo, yhi - ylo, a0, a1))
            for k in [web] + knuckles(px, pz, c): l = l.cut(k)
            left[lab] = 0.0 if l.isNull() else round(l.Volume, 3)
        except Exception: left[lab] = 0.0
    trimmed = left
    RES[n] = dict(centre=cen, span=span, fuzzy=fz, old_bridge_left=trimmed, gap_section=round(gapsec(new, px, pz, c), 2),
                  gap_section_before=round(gapsec(s, px, pz, c), 2), valid=new.isValid(), solids=len(new.Solids))
    new.exportBrep(OUT + "%s_Shape.brep" % n)
    print("   %s: centre %.1f span %.1f fuzzy %s; old bridge left outside (in layer, gap) %s; gap section %.2f mm2 (was %.2f); valid %s"
          % (n, cen, span, fz, trimmed, RES[n]["gap_section"], RES[n]["gap_section_before"], new.isValid()), flush=True)
json.dump(RES, open(OUT + "fuse_report.json", "w"), indent=1)
