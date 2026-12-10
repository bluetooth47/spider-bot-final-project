"""C9 printability of the built hat solids (cad/spoide_hat.FCStd): wall thickness by opposed rays, downward-facing
areas (overhangs) with bridge/cantilever spans, and layer islands.

Run:
  systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=8G -p CPUWeight=20 \
      freecadcmd /home/null/Projects/spider-bot/docs/cad-scripts/hat_print_check.py 2>&1 | grep -v '%)'
Writes docs/handoff-2026-12-09/hat-checks/C-c9.txt, merges C-summary.json, and /tmp/hat/c/c9_*.npy/json for pictures.

Print orientations: base with the glue face (z 38) on the bed; shell upright on its seat (z 52) on the bed.
Wall thickness: samples on the mesh of the CAD solid (0.01 deflection, about one per 0.15 mm2), ray from each sample
inward along the facet normal to the first hit of the same mesh.
Overhang: a facet needs attention when its outward normal points down more than 45 deg from horizontal
(n_z < -0.7072, i.e. the surface is steeper than 45 deg from vertical) and it is not on the bed. Exactly 45 deg facets
(|n_z + 0.7071| < 0.002) are listed as "at the 45 deg limit". Down faces are grouped into regions over shared B-rep
edges. A region edge is a support when the neighbouring face continues below it. Reach = farthest any point of the
region is (horizontally) from a supported edge; a region with supports on opposite sides is a bridge of span
|p-s1|+|p-s2| at its farthest point p, otherwise a cantilever of length = reach.
Islands: slices every 0.2 in z (offset 0.13 so no slice lies on a face); a closed region with no overlap with the
layer below is an island.
"""
import os
import sys
import math
import json
import itertools

sys.dont_write_bytecode = True
sys.path.insert(0, "/home/null/Projects/spider-bot/docs/cad-scripts")
from hat_chk_lib import *          # noqa: F401,F403
import hat_chk_lib as LIB

NZ_LIM = -0.7072
TH_TOL = 0.005       # float32 mesh noise: a wall is "under 1.0" when it measures < 1.0 - TH_TOL
OFF = 2e-3
LEDGE = 1.0          # shell: cantilever ledges up to this length are listed as printable without support
NZ45 = -math.sqrt(0.5)


# ====================================================================== wall thickness
def thickness(shape, name, L, spacing=0.15):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.01, AngularDeflection=0.1, Relative=False)
    pts, fac = m.Topology
    Pm = np.array([(p.x, p.y, p.z) for p in pts])
    Fm = np.array(fac).reshape(-1, 3)
    N = np.array([(f.Normal.x, f.Normal.y, f.Normal.z) for f in m.Facets])
    a, b, c = Pm[Fm[:, 0]], Pm[Fm[:, 1]], Pm[Fm[:, 2]]
    vol = np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0
    L("  %s mesh: %d facets, closed %s, signed volume %.3f (outward normals: %s)" % (name, m.CountFacets, m.isSolid(), vol, vol > 0))
    # samples: area-proportional random points on the facets (deterministic seed), weight = area / samples
    ar_f = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    k = np.maximum(1, np.ceil(ar_f / spacing).astype(int))
    rng = np.random.default_rng(1)
    fid = np.repeat(np.arange(len(Fm)), k)
    r1, r2 = rng.random(len(fid)), rng.random(len(fid))
    sw = r1 + r2 > 1
    r1[sw], r2[sw] = 1 - r1[sw], 1 - r2[sw]
    cen = a[fid] + (b[fid] - a[fid]) * r1[:, None] + (c[fid] - a[fid]) * r2[:, None]
    nrm = N[fid] / np.linalg.norm(N[fid], axis=1)[:, None]
    if vol < 0:
        nrm = -nrm
    ar = (ar_f / k)[fid]
    L("  %s: %d samples (about one per %.2f mm2), total area %.3f (solid area %.3f)" % (name, len(cen), spacing, ar.sum(), shape.Area))
    th = np.full(len(cen), np.nan)
    hit = np.zeros((len(cen), 3))
    hdot = np.full(len(cen), np.nan)
    for i in range(len(cen)):
        # start 2e-3 inside (the mesh is float32: ~1e-5 resolution at x 90) and add it back
        # (nearestFacetOnRay and foraminate both treat the ray as a full line: keep the nearest hit ahead)
        p = cen[i] - nrm[i] * OFF
        dv = -nrm[i]
        r = m.foraminate(V(*p), V(*dv))
        best = None
        for fi, q in r.items():
            t = (q[0] - p[0]) * dv[0] + (q[1] - p[1]) * dv[1] + (q[2] - p[2]) * dv[2]
            if t > 1e-4 and (best is None or t < best[0]):
                best = (t, q, fi)
        if best:
            th[i] = OFF + best[0]
            hit[i] = best[1]
            nh = N[best[2]] / np.linalg.norm(N[best[2]]) * (1 if vol > 0 else -1)
            hdot[i] = float(np.dot(nrm[i], nh))
    nmiss = int(np.isnan(th).sum())
    L("  %s: rays with no hit %d" % (name, nmiss))
    return cen, nrm, ar, th, hit, hdot


def clusters(P_, rad=1.0):
    """Union-find of points closer than ~rad (voxel neighbours)."""
    keys = np.floor(P_ / rad).astype(int)
    vox = {}
    for i, k in enumerate(map(tuple, keys)):
        vox.setdefault(k, []).append(i)
    parent = list(range(len(P_)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for k, idx in vox.items():
        for d in itertools.product((-1, 0, 1), repeat=3):
            k2 = (k[0] + d[0], k[1] + d[1], k[2] + d[2])
            if k2 in vox:
                for i in (idx[0],):
                    for j in vox[k2]:
                        ri, rj = find(i), find(j)
                        if ri != rj:
                            parent[ri] = rj
        for j in idx[1:]:
            ri, rj = find(idx[0]), find(j)
            if ri != rj:
                parent[ri] = rj
    groups = {}
    for i in range(len(P_)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def zone_of(name, p):
    x, y, z = p
    if name == "Hat_Base":
        for yc in P.CRUSH_Y:
            if abs(y - yc) <= P.CRUSH_W / 2 + 0.05 and z >= 51.99 and (63.35 <= x <= 63.75 or 90.7 <= x <= 91.1):
                return "crush rib (accepted, 0.2 proud)"
        if z >= 51.99 and 11.6 <= y <= 33.9 and (63.55 <= x <= 64.65 or 89.8 <= x <= 90.9):
            return "lip (accepted 1.0)"
        return None
    # shell
    if 62.75 <= x <= 63.55 and 11.5 <= y <= 34.0 and 51.99 <= z <= 53.65:
        return "rear wall strip beside the rabbet (accepted 0.7)"
    inside_crown = 62.8 <= x <= 92.25 and 9.75 <= y <= 35.75
    rho = math.hypot(y - P.LENS_AXIS[0], z - P.LENS_AXIS[1])
    concho = 92.2 <= x <= 93.5 and rho <= 6.55
    if not inside_crown and not concho and z <= 59.9:
        u = abs(y - P.CL_Y) / P.BRIM_B
        if u >= 0.6:
            return "brim side tips (accepted about 1.32..1.37)"
        return "brim"
    return None


def report_thickness(name, L, cen, nrm, ar, th, hit, res, hdot):
    ok = ~np.isnan(th)
    L("  %s thickness: min %.4f, area under 0.8: %.3f mm2, under 1.0: %.3f mm2, under 1.2: %.3f mm2" % (
        name, np.nanmin(th), ar[ok & (th < 0.8)].sum(), ar[ok & (th < 1.0)].sum(), ar[ok & (th < 1.2)].sum()))
    sel = np.where(ok & (th < 1.2))[0]
    groups = clusters(cen[sel], 1.0) if len(sel) else []
    rows = []
    for g in groups:
        idx = sel[g]
        k = idx[np.argmin(th[idx])]
        zones = {}
        for i in idx:
            zn = zone_of(name, cen[i]) or "OTHER"
            zones[zn] = zones.get(zn, 0.0) + ar[i]
        zmain = max(zones, key=zones.get)
        lo, hi = cen[idx].min(axis=0), cen[idx].max(axis=0)
        rows.append({"min": float(th[k]), "at": cen[k].tolist(), "n": nrm[k].tolist(), "hit": hit[k].tolist(),
                     "area_lt_1.2": float(ar[idx].sum()), "area_lt_1.0": float(ar[idx][th[idx] < 1.0].sum()),
                     "area_lt_0.8": float(ar[idx][th[idx] < 0.8].sum()), "lo": lo.tolist(), "hi": hi.tolist(),
                     "zones": zones, "zone": zmain})
    rows.sort(key=lambda r: r["min"])
    L("  %s regions thinner than 1.2 (clustered at 1 mm): %d" % (name, len(rows)))
    for r in rows:
        L("    min %.3f at (%.2f, %.2f, %.2f) n(%.2f,%.2f,%.2f) -> hit (%.2f, %.2f, %.2f); area <1.2 %.3f <1.0 %.3f <0.8 %.3f; box x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f; %s" % (
            r["min"], *r["at"], *r["n"], *r["hit"], r["area_lt_1.2"], r["area_lt_1.0"], r["area_lt_0.8"],
            r["lo"][0], r["hi"][0], r["lo"][1], r["hi"][1], r["lo"][2], r["hi"][2],
            ", ".join("%s %.2f" % (k, v) for k, v in sorted(r["zones"].items(), key=lambda kv: -kv[1]))))
    # samples under 1.0 outside the accepted zones
    bad = [i for i in np.where(ok & (th < 1.0 - TH_TOL))[0] if zone_of(name, cen[i]) in (None, "brim", "brim side tips (accepted about 1.32..1.37)")]
    # brim: normal thickness from the top and underside only (rim-face rays excluded)
    if name == "Hat_Shell":
        bz = np.array([(zone_of(name, c) or "").startswith("brim") for c in cen]) & ok & (np.abs(nrm[:, 2]) > 0.5)
        k = np.where(bz)[0][np.argmin(th[bz])]
        L("  brim thickness from its top and underside samples only (rim face excluded): min %.4f at (%.2f, %.2f, %.2f)" % (th[k], *cen[k]))
        res["brim_normal_min"] = float(th[k])
    bad_area = float(ar[bad].sum()) if bad else 0.0
    res[name] = {"min": float(np.nanmin(th)), "area_lt_0.8": float(ar[ok & (th < 0.8)].sum()),
                 "area_lt_1.2": float(ar[ok & (th < 1.2)].sum()), "unaccepted_lt_1.0_area": bad_area,
                 "unaccepted_lt_1.0_n": len(bad)}
    if bad:
        g2 = clusters(cen[bad], 1.0)
        L("  %s: samples under 1.0 OUTSIDE the accepted zones: %d, area %.3f mm2, in %d places:" % (name, len(bad), bad_area, len(g2)))
        wall_area = 0.0
        for g in sorted(g2, key=lambda g: min(th[np.array(bad)[g]])):
            idx = np.array(bad)[g]
            k = idx[np.argmin(th[idx])]
            lo, hi = cen[idx].min(axis=0), cen[idx].max(axis=0)
            # opposed (parallel) faces give exit normal . entry normal near -1; an acute edge gives a larger value
            wall = idx[hdot[idx] < -0.9]
            wall_area += float(ar[wall].sum())
            kind = "acute-edge wedge" if len(wall) < 0.5 * len(idx) else "opposed faces (thin wall)"
            L("    min %.3f at (%.2f, %.2f, %.2f), area %.3f, box x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, zone %s; %s"
              " (exit.entry normal median %.2f; opposed-face samples %d of %d, %.3f mm2)" % (
                th[k], *cen[k], ar[idx].sum(), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], zone_of(name, cen[k]) or "none",
                kind, float(np.nanmedian(hdot[idx])), len(wall), len(idx), ar[wall].sum()))
        res[name]["unaccepted_lt_1.0_opposed_face_area"] = wall_area
        L("  %s: of the unaccepted area under 1.0, %.3f mm2 is between opposed faces, the rest is acute-edge wedges" % (name, wall_area))
    return bad, rows


# ====================================================================== overhangs
def face_tris(f, defl=0.05):
    pts, tris = f.tessellate(defl)
    if not tris:
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    Pf = np.array([(p.x, p.y, p.z) for p in pts])
    Tf = np.array(tris)
    # orient with the face's own normal
    a, b, c = Pf[Tf[:, 0]], Pf[Tf[:, 1]], Pf[Tf[:, 2]]
    n = np.cross(b - a, c - a)
    k = int(np.argmax(np.linalg.norm(n, axis=1)))
    cen = V(*((a[k] + b[k] + c[k]) / 3))
    u, v = f.Surface.parameter(cen)
    fn = f.normalAt(u, v)
    if n[k].dot([fn.x, fn.y, fn.z]) < 0:
        Tf = Tf[:, [0, 2, 1]]
    return Pf, Tf


def tri_props(Pf, Tf):
    a, b, c = Pf[Tf[:, 0]], Pf[Tf[:, 1]], Pf[Tf[:, 2]]
    n = np.cross(b - a, c - a)
    ar = 0.5 * np.linalg.norm(n, axis=1)
    n = n / np.maximum(1e-15, np.linalg.norm(n, axis=1))[:, None]
    zmin = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    zmax = np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2])
    return n, ar, zmin, zmax, (a + b + c) / 3


def axis_kind(f):
    su = f.Surface
    tn = type(su).__name__
    if tn in ("Cylinder", "Cone"):
        ax = su.Axis
        horiz = abs(ax.z) < 1e-6
        # concave (hole) when the outward normal points toward the axis
        u0, u1, v0, v1 = f.ParameterRange
        um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        p = f.valueAt(um, vm)
        n = f.normalAt(um, vm)
        base = su.Center if tn == "Cylinder" else su.Apex
        w = p - base
        radial = w - ax * w.dot(ax)
        concave = radial.dot(n) < 0
        return tn, horiz, concave
    return tn, None, None


def overhangs(shape, name, bed_z, L, res, support_ok):
    faces = shape.Faces
    info = []
    for i, f in enumerate(faces):
        Pf, Tf = face_tris(f)
        if len(Tf) == 0:
            info.append(None)
            continue
        n, ar, zmin, zmax, cen = tri_props(Pf, Tf)
        bed = (zmax < bed_z + 1e-4)
        down = (n[:, 2] < NZ_LIM) & ~bed
        lim45 = (np.abs(n[:, 2] - NZ45) < 0.002) & ~bed
        info.append({"down_area": float(ar[down].sum()), "lim_area": float(ar[lim45].sum()), "Pf": Pf, "Tf": Tf,
                     "down": down, "n": n, "ar": ar, "cen": cen, "zmin": zmin})
    # adjacency over shared edges
    edge_faces = {}
    for i, f in enumerate(faces):
        for e in f.Edges:
            edge_faces.setdefault(e.hashCode(), []).append(i)
    adj = {i: set() for i in range(len(faces))}
    for k, fs in edge_faces.items():
        for a in fs:
            for b in fs:
                if a != b:
                    adj[a].add(b)
    downf = [i for i in range(len(faces)) if info[i] and info[i]["down_area"] > 1e-4]
    seen = set()
    regions = []
    for i in downf:
        if i in seen:
            continue
        comp, stack = [], [i]
        seen.add(i)
        while stack:
            k = stack.pop()
            comp.append(k)
            for j in adj[k]:
                if j in downf and j not in seen:
                    seen.add(j)
                    stack.append(j)
        regions.append(comp)
    lim_total = sum(info[i]["lim_area"] for i in range(len(faces)) if info[i])
    lim_faces = [i for i in range(len(faces)) if info[i] and info[i]["lim_area"] > 1e-3]
    L("  %s (bed z %.2f): %d down-facing regions (> 45 deg from vertical, off the bed); at-the-45-deg-limit area %.3f mm2 on %d faces" % (
        name, bed_z, len(regions), lim_total, len(lim_faces)))
    for i in lim_faces:
        L("    45 deg limit face %-8s area %.3f  %s" % (type(faces[i].Surface).__name__, info[i]["lim_area"], bbs(faces[i].BoundBox, 2)))
    out = []
    for comp in regions:
        comp_set = set(comp)
        area = sum(info[i]["down_area"] for i in comp)
        dense = []
        for i in comp:
            Tf = info[i]["Tf"][info[i]["down"]]
            if len(Tf):
                Qd, _ = LIB.subdivide(info[i]["Pf"], Tf, 0.2)
                dense.append(Qd[len(info[i]["Pf"]):] if len(Qd) > len(info[i]["Pf"]) else info[i]["cen"][info[i]["down"]])
                # vertices of the down triangles too
                dense.append(info[i]["Pf"][np.unique(Tf)])
        cen = np.concatenate(dense)
        arr = np.concatenate([info[i]["ar"][info[i]["down"]] for i in comp])
        lo, hi = cen.min(axis=0), cen.max(axis=0)
        kinds = [axis_kind(faces[i]) for i in comp]
        tnames = sorted(set(k[0] for k in kinds))
        # supported edges
        sup_pts, free_len, sup_len = [], 0.0, 0.0
        for i in comp:
            for e in faces[i].Edges:
                others = [j for j in edge_faces.get(e.hashCode(), []) if j != i]
                if any(j in comp_set for j in others):
                    continue
                dpts = e.discretize(Distance=0.1)
                seglen = e.Length / max(1, len(dpts))
                for pt in dpts:
                    below = abs(pt.z - bed_z) < 1e-4
                    if not below:
                        # the neighbour continues below the edge here when the point 0.05 under the edge projects
                        # onto it inside its boundary, close by, and lower than the edge
                        q = pt - V(0, 0, 0.05)
                        for j in others:
                            o = faces[j]
                            if info[j] and info[j]["down_area"] > 0.5 * o.Area:
                                continue
                            u, v = o.Surface.parameter(q)
                            sp = o.Surface.value(u, v)
                            if o.isPartOfDomain(u, v) and (sp - q).Length < 0.04 and sp.z < pt.z - 0.02:
                                below = True
                                break
                    if below:
                        sup_len += seglen
                        sup_pts.append((pt.x, pt.y, pt.z))
                    else:
                        free_len += seglen
        kind = "?"
        span = reach = None
        if any(k[0] == "SurfaceOfExtrusion" for k in kinds):
            kind = "brim underside"
        elif all(k[0] in ("Cylinder", "Cone") and k[1] and k[2] for k in kinds):
            rmax = max(faces[i].Surface.Radius if kinds[comp.index(i)][0] == "Cylinder" else
                       0.5 * max(faces[i].BoundBox.YMax - faces[i].BoundBox.YMin, faces[i].BoundBox.ZMax - faces[i].BoundBox.ZMin)
                       for i in comp)
            kind = "top of a round hole/arch, D %.2f" % (2 * rmax)
            span = 2 * rmax
        if sup_pts and kind == "?" or (sup_pts and kind.startswith("top")):
            S = np.array(sup_pts)
            # horizontal reach from the region's down triangles to the supported edges
            d2 = ((cen[:, None, :2] - S[None, :, :2]) ** 2).sum(axis=2) if len(cen) * len(S) < 4e7 else None
            if d2 is None:
                step = max(1, int(len(cen) * len(S) / 4e7) + 1)
                cen_s = cen[::step]
                d2 = ((cen_s[:, None, :2] - S[None, :, :2]) ** 2).sum(axis=2)
            else:
                cen_s = cen
            dmin = np.sqrt(d2.min(axis=1))
            k = int(np.argmax(dmin))
            reach = float(dmin[k])
            p = cen_s[k]
            vec = S[:, :2] - p[:2]
            dist_s = np.linalg.norm(vec, axis=1)
            near = dist_s < reach * 1.25 + 0.3
            u = vec[near] / np.maximum(1e-9, dist_s[near])[:, None]
            j0 = int(np.argmin(dist_s))
            u0 = vec[j0] / max(1e-9, dist_s[j0])
            opp = (u @ u0) < -0.5
            if kind == "?":
                if opp.any():
                    span = float(dist_s[j0] + dist_s[near][opp].min())
                    kind = "bridge"
                else:
                    kind = "cantilever"
                    span = reach
        elif kind == "?":
            kind = "unsupported (no supported edge)"
        rec = {"faces": comp, "types": tnames, "area": area, "lo": lo.tolist(), "hi": hi.tolist(), "kind": kind,
               "span": span, "reach": reach, "sup_len": sup_len, "free_len": free_len,
               "zmin": float(cen[:, 2].min()), "zmax": float(cen[:, 2].max())}
        rec["verdict"], rec["why"] = support_ok(rec)
        out.append(rec)
    out.sort(key=lambda r: -r["area"])
    for r in out:
        L("    %-46s area %8.3f  %-24s span %s reach %s  supported edges %.2f, free edges %.2f  box x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f -> %s" % (
            r["kind"], r["area"], "/".join(r["types"]), "%.2f" % r["span"] if r["span"] is not None else "-",
            "%.2f" % r["reach"] if r["reach"] is not None else "-", r["sup_len"], r["free_len"],
            r["lo"][0], r["hi"][0], r["lo"][1], r["hi"][1], r["lo"][2], r["hi"][2], r["verdict"] + ("" if not r["why"] else " (" + r["why"] + ")")))
    return out, info


# ====================================================================== islands
def _polys(f):
    from matplotlib.path import Path
    polys = [np.array([(p.x, p.y) for p in w.discretize(Deflection=0.005)]) for w in f.Wires]
    areas = [abs(0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], 1) - np.roll(q[:, 0], 1) * q[:, 1])) for q in polys]
    k = int(np.argmax(areas))
    return Path(polys[k]), [Path(q) for i, q in enumerate(polys) if i != k]


def _inside(f, Q):
    outer, holes = _polys(f)
    m = outer.contains_points(Q)
    for h in holes:
        m &= ~h.contains_points(Q)
    return m


def overlap2d(r, lower, nmax=40000):
    """Area of plan region r (a face) that lies inside any face of `lower`, counted on a grid (no OCC booleans)."""
    b = r.BoundBox
    h = max(0.02, math.sqrt((b.XMax - b.XMin) * (b.YMax - b.YMin) / nmax))
    xs = np.arange(b.XMin + h / 2, b.XMax, h)
    ys = np.arange(b.YMin + h / 2, b.YMax, h)
    Q = np.array(np.meshgrid(xs, ys)).reshape(2, -1).T
    if len(Q) == 0:
        return 0.0
    m = _inside(r, Q)
    if not m.any():         # tiny region: test its own vertices
        Q = np.array([(v.Point.x, v.Point.y) for v in r.Vertexes])
        m = np.ones(len(Q), bool)
    ml = np.zeros(len(Q), bool)
    for f in lower:
        ml |= _inside(f, Q)
    return float((m & ml).sum()) * h * h if len(Q) > len(r.Vertexes) else float((m & ml).any())

def islands(shape, name, bed_z, L, step=0.2, off=0.13):
    zmax = shape.BoundBox.ZMax
    zs = []
    z = bed_z + off
    while z < zmax:
        zs.append(z)
        z += step
    prev = None
    found = []
    nreg = []
    for z in zs:
        w = shape.slice(V(0, 0, 1), z)
        if not w:
            nreg.append(0)
            prev = None
            continue
        try:
            fc = Part.makeFace(w, "Part::FaceMakerBullseye")
            regs = list(fc.Faces)
        except Exception as e:
            L("    slice z %.2f: face making failed (%s), %d wires" % (z, e, len(w)))
            regs = []
        nreg.append(len(regs))
        if prev is not None:
            for r in regs:
                a = overlap2d(r, prev)
                if a < 1e-6:
                    b = r.BoundBox
                    found.append((z, r.Area, b))
                    L("    ISLAND at z %.2f: area %.3f, %s" % (z, r.Area, bbs(b, 2)))
        prev = regs
    L("  %s: %d layers z %.2f..%.2f, regions per layer min %d max %d; islands: %d" % (
        name, len(zs), zs[0], zs[-1], min(nreg), max(nreg), len(found)))
    return found, nreg, zs


# ====================================================================== rules
def base_rule(r):
    if r["kind"] == "bridge" and r["span"] is not None and r["span"] <= 15.0:
        return "ok", "bridge %.2f <= 15" % r["span"]
    if r["kind"].startswith("top of a round hole") and r["span"] <= 6.0 + 1e-6:
        return "ok", "round hole top <= D6"
    return "NEEDS SUPPORT", ""


def shell_rule(r):
    if r["kind"] == "brim underside":
        return "support (brim curl, allowed)", ""
    if r["kind"] == "bridge" and r["span"] is not None and r["span"] <= 15.0:
        return "ok", "bridge %.2f <= 15" % r["span"]
    if r["kind"].startswith("top of a round hole"):
        return "ok", "round hole/arch top"
    behind = r["hi"][0] <= P.PLATE_X[0] + 0.05 and r["lo"][2] > 60.0
    if behind:
        return "support (crown ceiling behind the back plate, allowed)", ""
    if r["kind"] == "cantilever" and r["span"] is not None and r["span"] <= LEDGE:
        return "ok", "short ledge %.2f <= %.1f (assumption: prints without support)" % (r["span"], LEDGE)
    return "NEEDS SUPPORT", ""


def main():
    L = Log("c9")
    H = load_hat(L, verify=False)
    base, shell = H["Hat_Base"], H["Hat_Shell"]
    res = {"thickness": {}}
    L("C9 printability on the CAD solids")
    L("== wall thickness (opposed rays)")
    bad_all = 0
    for nm, s in (("Hat_Base", base), ("Hat_Shell", shell)):
        cen, nrm, ar, th, hit, hdot = thickness(s, nm, L)
        np.save(os.path.join(WORK, "c9_th_%s.npy" % nm), np.column_stack([cen, nrm, ar, th]))
        bad, rows = report_thickness(nm, L, cen, nrm, ar, th, hit, res["thickness"], hdot)
        bad_all += len(bad)
        # Lead decision 2026-12-09 (HAT-STATUS round 2): the plan's limit is "walls >= 1.0", i.e. material between
        # opposed faces. A ray started beside a sharp edge (countersink rim, cut brim rim) always reads near zero, so
        # those samples are reported, not failed. An edge is not a wall; the slicer rounds it to the nozzle width.
        wa = res["thickness"][nm].get("unaccepted_lt_1.0_opposed_face_area", 0.0)
        L.check("%s: no WALL (opposed faces) under 1.0 (tol %.3f) outside the accepted thin spots" % (nm, TH_TOL), wa <= 1e-9,
                "%.3f mm2" % wa, "0")
        L.info("%s: area under 1.0 at sharp edges (reported, lead-accepted)" % nm,
               "%d samples, %.3f mm2" % (len(bad), res["thickness"][nm]["unaccepted_lt_1.0_area"]))
        L.info("%s minimum wall (all samples)" % nm, "%.4f" % res["thickness"][nm]["min"])
    L("== base, glue face z 38 on the bed")
    ob, _ = overhangs(base, "Hat_Base", P.BODY_TOP_Z, L, res, base_rule)
    isl_b, nb, zb = islands(base, "Hat_Base", P.BODY_TOP_Z, L)
    nbad = [r for r in ob if r["verdict"] == "NEEDS SUPPORT"]
    L.check("base: only bridges <= 15 and round hole tops <= D6", not nbad, "%d regions need support" % len(nbad), "0")
    L.check("base: no islands", not isl_b, "%d" % len(isl_b), "0")
    L("== shell, upright on its seat z 52 on the bed")
    osh, info = overhangs(shell, "Hat_Shell", P.SEAT_Z, L, res, shell_rule)
    isl_s, ns, zsh = islands(shell, "Hat_Shell", P.SEAT_Z, L)
    # support map numbers
    brim_reg = [r for r in osh if r["kind"] == "brim underside"]
    sup_out = sum(r["area"] for r in brim_reg)
    sup_in = sum(r["area"] for r in osh if r["verdict"].startswith("support (crown"))
    # brim underside lifted more than one layer
    lift_area = {0.0: 0.0, 0.2: 0.0, 1.0: 0.0}
    for i, f in enumerate(shell.Faces):
        if type(f.Surface).__name__ != "SurfaceOfExtrusion" or info[i] is None:
            continue
        d = info[i]["down"]
        for t in lift_area:
            lift_area[t] += float(info[i]["ar"][d & (info[i]["zmin"] > P.SEAT_Z + t + 1e-4)].sum())
    L.info("support outside: brim underside off the bed (lift > 0 / > 0.2 / > 1.0)",
           "%.1f / %.1f / %.1f mm2" % (lift_area[0.0], lift_area[0.2], lift_area[1.0]))
    L.info("support inside: crown ceiling behind the back plate", "%.1f mm2" % sup_in)
    for r in osh:
        if r["kind"] == "bridge":
            L.info("bridge", "span %.2f, area %.2f, at x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
                r["span"], r["area"], r["lo"][0], r["hi"][0], r["lo"][1], r["hi"][1], r["lo"][2], r["hi"][2]))
    sbad = [r for r in osh if r["verdict"] == "NEEDS SUPPORT"]
    ledges = [r for r in osh if "short ledge" in r["why"]]
    L.info("shell short ledges accepted under the %.1f mm ledge assumption" % LEDGE,
           "; ".join("%.2f long, %.2f mm2 at x %.2f..%.2f z %.2f" % (r["span"], r["area"], r["lo"][0], r["hi"][0], r["lo"][2]) for r in ledges) or "none")
    for r in sbad:
        L("  shell region needing support outside the allowed two: %s area %.3f %s at x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
            r["kind"], r["area"], "span/reach %.2f" % (r["span"] or r["reach"] or -1), r["lo"][0], r["hi"][0], r["lo"][1], r["hi"][1], r["lo"][2], r["hi"][2]))
    L.check("shell: supports only under the brim curl and the ceiling behind the plate", not sbad,
            "%d other regions need support (%.3f mm2)" % (len(sbad), sum(r["area"] for r in sbad)), "0")
    L.check("shell: no islands", not isl_s, "%d" % len(isl_s), "0")
    res.update({"base_regions": [{k: r[k] for k in ("kind", "area", "span", "lo", "hi", "verdict")} for r in ob],
                "shell_regions": [{k: r[k] for k in ("kind", "area", "span", "reach", "lo", "hi", "verdict")} for r in osh],
                "islands_base": len(isl_b), "islands_shell": len(isl_s), "support_outside_mm2": lift_area,
                "support_inside_mm2": sup_in})
    json.dump(res, open(os.path.join(WORK, "c9_result.json"), "w"), indent=1, default=float)
    L.save()
    summary_update("C9", {"pass": L.all_pass(), "thickness": res["thickness"], "islands_base": len(isl_b),
                          "islands_shell": len(isl_s), "base_needs_support": len(nbad), "shell_extra_support": len(sbad),
                          "support_outside_mm2": lift_area, "support_inside_mm2": sup_in})


main()
