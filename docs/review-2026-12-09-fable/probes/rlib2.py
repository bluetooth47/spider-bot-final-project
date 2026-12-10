# Small numpy toolkit for the review probes (no FreeCAD): STL loading, surface sampling, pose transforms, KD-tree distances.
import numpy as np, json, math, struct
from scipy.spatial import cKDTree
R = "/tmp/fable-review/"
FRAMES = "/home/null/Projects/spider-bot/docs/leg-config/frames-from-cad.json"
PART_JOINTS = {"D": ("6", "7"), "G": ("8", "9"), "B": ("6", "8"), "F": ("7", "9"), "E": ("1", "4")}
def load_stl(path):
    """binary or ascii STL -> (F,3,3) float64"""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[80:84])[0]
    if len(b) == 84 + 50 * n:
        a = np.frombuffer(b, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84, count=n)
        return a["v"].astype(np.float64)
    tris = []; cur = []
    for line in b.decode(errors="ignore").splitlines():
        t = line.split()
        if t[:1] == ["vertex"]:
            cur.append([float(x) for x in t[1:4]])
            if len(cur) == 3: tris.append(cur); cur = []
    return np.array(tris, dtype=np.float64)
def tri_normals(T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1)
    return n / np.maximum(l, 1e-30)[:, None], 0.5 * l
def mesh_volume(T):
    return float(np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6.0)
def mesh_area(T): return float(tri_normals(T)[1].sum())
def mesh_centroid(T):
    v = np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6.0
    c = (T[:, 0] + T[:, 1] + T[:, 2]) / 4.0
    return (c * v[:, None]).sum(0) / v.sum()
def mesh_inertia(T):
    """volume, centroid, principal moments of the solid enclosed by T (unit density)."""
    V = mesh_volume(T); c = mesh_centroid(T); P = T - c
    v = np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2])) / 6.0
    # covariance integral over tetrahedra (origin, a, b, c)
    S = np.zeros((3, 3))
    a, b, cc = P[:, 0], P[:, 1], P[:, 2]
    s = a + b + cc
    C = (np.einsum("f,fi,fj->ij", v, a, a) + np.einsum("f,fi,fj->ij", v, b, b) + np.einsum("f,fi,fj->ij", v, cc, cc) + np.einsum("f,fi,fj->ij", v, s, s)) / 20.0
    I = np.trace(C) * np.eye(3) - C
    w = np.linalg.eigvalsh(I)
    return V, c, w
def sample(T, h, with_face=False):
    """points on the triangles, spacing <= h, with face normals. Includes vertices and edge points."""
    n, _ = tri_normals(T)
    e = np.maximum(np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1)), np.linalg.norm(T[:, 0] - T[:, 2], axis=1))
    k = np.maximum(1, np.ceil(e / h).astype(int))
    pts = []; nrm = []; fid = []
    for kk in np.unique(k):
        idx = np.nonzero(k == kk)[0]
        ij = np.array([(i, j) for i in range(kk + 1) for j in range(kk + 1 - i)], dtype=float) / kk
        u, v = ij[:, 0], ij[:, 1]; w = 1 - u - v
        P = T[idx, 0][:, None, :] * w[None, :, None] + T[idx, 1][:, None, :] * u[None, :, None] + T[idx, 2][:, None, :] * v[None, :, None]
        pts.append(P.reshape(-1, 3)); nrm.append(np.repeat(n[idx], len(u), axis=0)); fid.append(np.repeat(idx, len(u)))
    P = np.concatenate(pts); N = np.concatenate(nrm); Fi = np.concatenate(fid)
    return (P, N, Fi) if with_face else (P, N)
def frames():
    return {e["tag"]: e["frames"] for e in json.load(open(FRAMES))}
def pose_mat(p0, p1, ydep=0.0):
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]; n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    M = np.array([[ux, 0, -uy], [0, 1, 0], [uy, 0, ux]]); t = np.array([p0[0], ydep, p0[1]])
    return M, t
def place(P, f, part, ydep=55.0):
    a, b = PART_JOINTS[part]; M, t = pose_mat(f[a], f[b], ydep)
    return P @ M.T + t
def place_n(N, f, part):
    a, b = PART_JOINTS[part]; M, t = pose_mat(f[a], f[b], 0)
    return N @ M.T
def kabsch(A, B, allow_reflect=True):
    """rigid (optionally improper) fit B ~ A @ Rm.T + t; returns Rm, t, det, max residual."""
    ca, cb = A.mean(0), B.mean(0); H = (A - ca).T @ (B - cb)
    U, S, Vt = np.linalg.svd(H); Rm = (U @ Vt).T
    det = np.linalg.det(Rm)
    best = None
    for refl in ((False, True) if allow_reflect else (False,)):
        D = np.eye(3)
        if (det < 0) != refl: D[2, 2] = -1
        Rr = (U @ D @ Vt).T; t = cb - ca @ Rr.T
        res = np.linalg.norm(A @ Rr.T + t - B, axis=1).max()
        if best is None or res < best[3]: best = (Rr, t, np.linalg.det(Rr), res)
    return best
def hausdorff(P, Q):
    d1 = cKDTree(Q).query(P)[0]; d2 = cKDTree(P).query(Q)[0]
    return float(d1.max()), float(d2.max())
def edge_stats(T, tol=1e-5):
    """manifold check from an STL soup: weld vertices, count edge uses."""
    V = T.reshape(-1, 3); key = np.round(V / tol).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True); F = inv.reshape(-1, 3)
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); Es = np.sort(E, axis=1)
    u, c = np.unique(Es, axis=0, return_counts=True)
    # orientation consistency: each directed edge should appear once
    du, dc = np.unique(E, axis=0, return_counts=True)
    deg = (F[:, 0] == F[:, 1]) | (F[:, 1] == F[:, 2]) | (F[:, 0] == F[:, 2])
    return dict(nverts=int(inv.max() + 1), nfacets=len(F), open_edges=int((c == 1).sum()), nonmanifold_edges=int((c > 2).sum()), dup_directed=int((dc > 1).sum()), degenerate=int(deg.sum()))
def components(T, tol=1e-5):
    V = T.reshape(-1, 3); key = np.round(V / tol).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True); F = inv.reshape(-1, 3)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = inv.max() + 1
    r = np.concatenate([F[:, 0], F[:, 1]]); c = np.concatenate([F[:, 1], F[:, 2]])
    g = coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n))
    return connected_components(g, directed=False)[0]

def closest_pt_tri(p, a, b, c):
    """closest points on triangles (a,b,c) to points p; all arrays (...,3). Ericson, vectorised."""
    ab = b - a; ac = c - a; ap = p - a
    d1 = (ab * ap).sum(-1); d2 = (ac * ap).sum(-1)
    bp = p - b; d3 = (ab * bp).sum(-1); d4 = (ac * bp).sum(-1)
    cp = p - c; d5 = (ab * cp).sum(-1); d6 = (ac * cp).sum(-1)
    vc = d1 * d4 - d3 * d2; vb = d5 * d2 - d1 * d6; va = d3 * d6 - d5 * d4
    with np.errstate(divide="ignore", invalid="ignore"):
        den = va + vb + vc; den = np.where(np.abs(den) < 1e-300, 1e-300, den)
        v = vb / den; w = vc / den
        q = a + ab * v[..., None] + ac * w[..., None]                       # interior
        t = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-300, 1e-300, (d4 - d3) + (d5 - d6))
        q = np.where(((va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0))[..., None], b + (c - b) * t[..., None], q)
        t = d2 / np.where(np.abs(d2 - d6) < 1e-300, 1e-300, d2 - d6)
        q = np.where(((vb <= 0) & (d2 >= 0) & (d6 <= 0))[..., None], a + ac * t[..., None], q)
        q = np.where(((d6 >= 0) & (d5 <= d6))[..., None], c, q)
        t = d1 / np.where(np.abs(d1 - d3) < 1e-300, 1e-300, d1 - d3)
        q = np.where(((vc <= 0) & (d1 >= 0) & (d3 <= 0))[..., None], a + ab * t[..., None], q)
        q = np.where(((d3 >= 0) & (d4 <= d3))[..., None], b, q)
        q = np.where(((d1 <= 0) & (d2 <= 0))[..., None], a, q)
    return q
class MeshDist:
    """exact point-to-mesh distance: candidate triangles from the k nearest surface samples, then closest point on each."""
    def __init__(self, T, h=0.25):
        self.T = T; self.n = tri_normals(T)[0]
        P, _, fid = sample(T, h, with_face=True)
        # one sample per (cell, face): thin triangles are heavily oversampled and would crowd the k nearest candidates
        key = np.concatenate([np.floor(P / (h * 0.6)).astype(np.int64), fid[:, None]], axis=1)
        _, idx = np.unique(key, axis=0, return_index=True)
        self.P, self.fid = P[idx], fid[idx]
        self.tree = cKDTree(self.P)
        self.bbmin = T.reshape(-1, 3).min(0); self.bbmax = T.reshape(-1, 3).max(0)
    def query(self, Q, k=24, signed=False, upper=np.inf):
        """returns (dist, closest point, face id); dist is inf where nothing lies within `upper` (pre-filter on samples)."""
        Q = np.asarray(Q, float)
        if len(Q) == 0: return np.zeros(0), np.zeros((0, 3)), np.zeros(0, int)
        d0, idx = self.tree.query(Q, k=k, distance_upper_bound=upper + 1.0 if np.isfinite(upper) else np.inf)
        ok = np.isfinite(d0[:, 0]); D = np.full(len(Q), np.inf); C = np.zeros((len(Q), 3)); Fi = np.full(len(Q), -1)
        if not ok.any(): return D, C, Fi
        q = Q[ok]; ii = idx[ok]; ii = np.where(ii >= len(self.P), ii[:, :1], ii)
        f = self.fid[ii]                                                  # (n,k)
        tri = self.T[f]                                                   # (n,k,3,3)
        cp = closest_pt_tri(q[:, None, :], tri[:, :, 0], tri[:, :, 1], tri[:, :, 2])
        dd = np.linalg.norm(cp - q[:, None, :], axis=-1); j = dd.argmin(1); r = np.arange(len(q))
        D[ok] = dd[r, j]; C[ok] = cp[r, j]; Fi[ok] = f[r, j]
        if signed:
            sgn = np.sign(((Q[ok] - C[ok]) * self.n[Fi[ok]]).sum(-1)); sgn[sgn == 0] = 1
            D[ok] = D[ok] * sgn
        return D, C, Fi
def winding(Q, T, chunk=2000):
    """generalised winding number of points Q w.r.t. closed mesh T (about 1 inside, 0 outside)."""
    out = np.zeros(len(Q))
    for s in range(0, len(Q), chunk):
        q = Q[s:s + chunk][:, None, :]
        a = T[None, :, 0] - q; b = T[None, :, 1] - q; c = T[None, :, 2] - q
        la = np.linalg.norm(a, axis=-1); lb = np.linalg.norm(b, axis=-1); lc = np.linalg.norm(c, axis=-1)
        num = (a * np.cross(b, c)).sum(-1)
        den = la * lb * lc + (a * b).sum(-1) * lc + (b * c).sum(-1) * la + (c * a).sum(-1) * lb
        out[s:s + chunk] = (2 * np.arctan2(num, den)).sum(1) / (4 * math.pi)
    return out
def cyl_cloud(c0, axis, r, L, h=0.25, caps=True):
    """points on a cylinder surface from c0 along axis (unit) for length L, radius r (fastener dummies)."""
    axis = np.asarray(axis, float); axis /= np.linalg.norm(axis)
    u = np.cross(axis, [1, 0, 0]);
    if np.linalg.norm(u) < 1e-6: u = np.cross(axis, [0, 0, 1])
    u /= np.linalg.norm(u); v = np.cross(axis, u)
    na = max(12, int(math.ceil(2 * math.pi * r / h))); nl = max(2, int(math.ceil(L / h)) + 1)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False); l = np.linspace(0, L, nl)
    A, Lg = np.meshgrid(a, l); P = [np.asarray(c0) + r * (np.cos(A)[..., None] * u + np.sin(A)[..., None] * v) + Lg[..., None] * axis]
    if caps:
        for rr in np.linspace(0, r, max(2, int(math.ceil(r / h)) + 1))[:-1]:
            n2 = max(1, int(math.ceil(2 * math.pi * rr / h))); a2 = np.linspace(0, 2 * math.pi, n2, endpoint=False)
            ring = rr * (np.cos(a2)[:, None] * u + np.sin(a2)[:, None] * v)
            P.append(np.asarray(c0) + ring); P.append(np.asarray(c0) + L * axis + ring)
    return np.concatenate([p.reshape(-1, 3) for p in P])

def thin(P, N=None, cell=0.2):
    """keep one sample per cell (voxel dedupe)."""
    key = np.floor(P / cell).astype(np.int64)
    _, idx = np.unique(key, axis=0, return_index=True)
    return (P[idx], N[idx]) if N is not None else P[idx]
class PartSet:
    """leg parts of one tag (EndLegs / MidLegs): meshes, exact-distance structures and thinned samples, in the stored frames."""
    def __init__(self, tag, h=0.2, mirror=False):
        self.tag = tag; self.T = {}; self.md = {}; self.P = {}; self.N = {}
        for p in "DGBFE":
            k = "L__E_Horn" if p == "E" else f"L__{p}_{tag}{'_Mirror' if mirror else ''}_Shape"
            T = load_stl(R + "mesh/" + k + ".stl"); self.T[p] = T; self.md[p] = MeshDist(T, 0.25)
            P, N = sample(T, h); self.P[p], self.N[p] = thin(P, N, h * 0.8)
def xf(f, part, ydep=55.0):
    a, b = PART_JOINTS[part]; return pose_mat(f[a], f[b], ydep)
def to_world(P, Mt): return P @ Mt[0].T + Mt[1]
def to_local(P, Mt): return (P - Mt[1]) @ Mt[0]
