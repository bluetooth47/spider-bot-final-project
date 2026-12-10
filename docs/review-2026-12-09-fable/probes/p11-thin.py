# Wall thickness of every printed part by ray casting: from each surface sample a ray goes inward along the normal;
# the first hit on a roughly opposed face (normals more than 135 deg apart) is the local wall thickness.
# usage: python p11_thin.py <key> [<key> ...]   (keys in /tmp/fable-review/mesh)
import sys; sys.path.insert(0, "/tmp/fable-review")
from rlib2 import *
import collections
LMAX = 3.0
def ray_tri(o, d, T):
    """Moller-Trumbore for paired rays and triangles: o, d (n,3); T (n,3,3) -> t (inf if no hit)."""
    e1 = T[:, 1] - T[:, 0]; e2 = T[:, 2] - T[:, 0]; pv = np.cross(d, e2); det = (e1 * pv).sum(1)
    ok = np.abs(det) > 1e-12; inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
    tv = o - T[:, 0]; u = (tv * pv).sum(1) * inv; qv = np.cross(tv, e1); v = (d * qv).sum(1) * inv; t = (e2 * qv).sum(1) * inv
    hit = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-4)
    return np.where(hit, t, np.inf)
def thickness(T, h=0.35):
    n_f = tri_normals(T)[0]
    P, N, fid = sample(T, h, with_face=True)
    key = np.floor(P / h).astype(np.int64); _, idx = np.unique(key, axis=0, return_index=True); P, N, fid = P[idx], N[idx], fid[idx]
    md = MeshDist(T, 0.3)
    o = P - N * 2e-3; d = -N
    cand = md.tree.query_ball_point(o + d * (LMAX / 2), r=LMAX / 2 + 0.35)
    ri = np.concatenate([np.full(len(c), i) for i, c in enumerate(cand)]); fi = md.fid[np.concatenate([np.asarray(c, dtype=int) for c in cand])]
    # unique (ray, face) pairs
    pr = np.unique(np.stack([ri, fi], 1), axis=0); ri, fi = pr[:, 0], pr[:, 1]
    m = fi != fid[ri]; ri, fi = ri[m], fi[m]
    t = np.full(len(ri), np.inf)
    for s in range(0, len(ri), 2_000_000):
        sl = slice(s, s + 2_000_000); t[sl] = ray_tri(o[ri[sl]], d[ri[sl]], T[fi[sl]])
    opp = (N[ri] * n_f[fi]).sum(1) < -0.7
    t_all = np.full(len(P), np.inf); np.minimum.at(t_all, ri, t)                      # first hit of any face
    t_opp = np.full(len(P), np.inf); np.minimum.at(t_opp, ri[opp], t[opp])
    # only count an opposed hit if it is the first thing the ray meets (otherwise there is a gap in between)
    th = np.where(t_opp <= t_all + 1e-6, t_opp, np.inf)
    return P, N, th
for key in sys.argv[1:]:
    T = load_stl(R + "mesh/" + key + ".stl"); P, N, th = thickness(T)
    fin = np.isfinite(th); n = len(P)
    print(f"== {key}: {n} samples (about {mesh_area(T)/n:.3f} mm2 each, area {mesh_area(T):.0f}); thinnest opposed wall {th.min():.3f}")
    for lim in (0.45, 0.8, 1.2, 1.6, 2.0):
        m = th < lim; print(f"   under {lim}: {m.sum()} samples, {100*m.sum()/n:.2f}% of the surface (~{m.sum()*mesh_area(T)/n:.1f} mm2)")
    # clusters of thin places (< 1.2), 2.5 mm cells
    m = th < 1.2; cl = collections.defaultdict(list)
    for p, t in zip(P[m], th[m]): cl[tuple(np.floor(p / 2.5).astype(int))].append((t, p))
    rows = sorted(((min(x[0] for x in v), len(v), np.mean([x[1] for x in v], axis=0), max(x[0] for x in v)) for v in cl.values()), key=lambda r: r[0])
    for mn, cnt, cen, mx in rows[:14]:
        if cnt < 3: continue
        print(f"     thin spot at ({cen[0]:.1f}, {cen[1]:.1f}, {cen[2]:.1f}): {mn:.2f}..{mx:.2f} over {cnt} samples")
    np.savez_compressed(R + "out/thin_" + key + ".npz", P=P, N=N, th=th)
