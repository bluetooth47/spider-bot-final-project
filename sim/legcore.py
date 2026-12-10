"""legcore: batch kinematics, rule margins and metrics for the six-bar spider leg.

Coordinates as in leg-sim.html: x forward (front to the right), z up, joint 1 (servo shaft)
at the origin, joint 2 at (0, p2z).  Bars: B 2-6-8 (bent at 6), D 6-7, E 1-4 (horn),
F 4-7-9 (bent at 7), G 8-9-foot (bent at 9, bendG fixed at 0 for now).

Design vector (the optimiser's variables), angles in degrees:
    p2z, L (= B26 = F47), beta0, bendB, B68, phi0, F79, bendF, Gfoot
beta0 / phi0 are the angles of bars B (at 2) and F (at 4) with the horn at 0 deg.  D and G
are *derived* (measured from that pose), so every candidate assembles at 0 deg and its
branch is fixed by construction (no seed scan).

Everything is vectorised over a batch of designs: arrays of shape (P,), frames (P, N, ...).
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E_FIXED = 6.5
TWO_PI = 2 * np.pi

VARS = ["p2z", "L", "beta0", "bendB", "B68", "phi0", "F79", "bendF", "Gfoot"]
BOUNDS = np.array([
    (24.999, 25.001), # p2z: fixed at 25 mm by the body (user, 2026-12-07); was 10–45
    (5.0, 60.0),      # L = B26 = F47
    (-180.0, 180.0),  # beta0
    (-180.0, 180.0),  # bendB  (|bendB| >= 20 is a hard rule, handled as a margin)
    (3.0, 60.0),      # B68
    (-180.0, 180.0),  # phi0
    (3.0, 60.0),      # F79
    (-180.0, 180.0),  # bendF
    (5.0, 90.0),      # Gfoot
])

# point index in pose arrays
J = {1: 0, 2: 1, 4: 2, 6: 3, 7: 4, 8: 5, 9: 6, "foot": 7}
SEG = {"B1": (2, 6), "B2": (6, 8), "D": (6, 7), "E": (1, 4), "F1": (4, 7), "F2": (7, 9),
       "G1": (8, 9), "G2": (9, "foot")}
_names = list(SEG)
PAIRS = [(a, b) for i, a in enumerate(_names) for b in _names[i + 1:]
         if not (set(SEG[a]) & set(SEG[b])) and {a[0], b[0]} != {"E", "F"}]
PAIR_IDX = np.array([[J[SEG[a][0]], J[SEG[a][1]], J[SEG[b][0]], J[SEG[b][1]]] for a, b in PAIRS])

RULES = ["pre_loop2674", "pre_loop2894", "pre_loop6798", "bounds_DG", "jam", "flip", "noclose",
         "bendB", "peak", "angle689", "bars", "loop_cross", "radius", "lift", "stride"]
RULE_BIT = {r: 1 << i for i, r in enumerate(RULES)}


def load_target(path=None):
    with open(path or os.path.join(HERE, "target.json")) as fh:
        return json.load(fh)


def wrap(a):
    return (a + np.pi) % TWO_PI - np.pi


# ------------------------------------------------------------------ parameterisation
def consts_from_X(X):
    """Design vectors (P, 9) -> (C, beta0, phi0) with C a dict of per-design arrays."""
    X = np.atleast_2d(np.asarray(X, float))
    p2z, L, b0d, bBd, B68, f0d, F79, bFd, Gfoot = X.T
    b0, bB, f0, bF = np.radians(b0d), np.radians(bBd), np.radians(f0d), np.radians(bFd)
    E = np.full_like(p2z, E_FIXED)
    x6 = L * np.cos(b0); z6 = p2z + L * np.sin(b0)
    x8 = x6 + B68 * np.cos(b0 + bB); z8 = z6 + B68 * np.sin(b0 + bB)
    x7 = E + L * np.cos(f0); z7 = L * np.sin(f0)
    x9 = x7 + F79 * np.cos(f0 + bF); z9 = z7 + F79 * np.sin(f0 + bF)
    D = np.hypot(x6 - x7, z6 - z7)
    G = np.hypot(x8 - x9, z8 - z9)
    C = dict(E=E, p2z=p2z.copy(), L=L.copy(), B68=B68.copy(), bB=bB, F79=F79.copy(), bF=bF,
             D=D, G=G, Gfoot=Gfoot.copy(), bG=np.zeros_like(p2z))
    return C, b0, f0


def settings_from_X(x):
    """One design vector -> the simulator's settings JSON (plus branch angles)."""
    C, b0, f0 = consts_from_X(x)
    s = dict(Emax=E_FIXED, E=E_FIXED, p2x=0.0, p2z=C["p2z"][0], B26=C["L"][0], F47=C["L"][0],
             B68=C["B68"][0], bendB=float(np.degrees(C["bB"][0])), D=C["D"][0], F79=C["F79"][0],
             bendF=float(np.degrees(C["bF"][0])), G=C["G"][0], Gfoot=C["Gfoot"][0], bendG=0.0)
    s = {k: round(float(v), 6) for k, v in s.items()}
    return s, float(b0[0]), float(f0[0])


def X_from_settings(s, beta0, phi0):
    """Settings (lengths) plus the branch angles at horn 0 (radians) -> design vector."""
    return np.array([s["p2z"], s["B26"], math.degrees(beta0), s["bendB"], s["B68"],
                     math.degrees(phi0), s["F79"], s.get("bendF", 0.0), s["Gfoot"]])


def consts_from_settings(slist):
    """Length-based settings -> C (no derived quantities).  F47 is forced equal to B26."""
    def arr(k, d=0.0):
        return np.array([float(s.get(k, d)) for s in slist])
    return dict(E=np.full(len(slist), E_FIXED), p2z=arr("p2z"), L=arr("B26"), B68=arr("B68"),
                bB=np.radians(arr("bendB")), F79=arr("F79"), bF=np.radians(arr("bendF")),
                D=arr("D"), G=arr("G"), Gfoot=arr("Gfoot"), bG=np.radians(arr("bendG")))


def sub(C, idx):
    return {k: v[idx] for k, v in C.items()}


# ------------------------------------------------------------------ never-works pre-checks
def prechecks(C):
    """Cheap guaranteed rejections (polygon inequality at the gap extremes).

    The gap c = |2-4| runs over [c-, c+] = [|p2z-E|, p2z+E] during one turn.  A closed
    four-sided loop needs its longest side shorter than the sum of the other three, at every c.
    Equality (collinear closure, a dead point) is rejected too.  Returns (fail_code, excess)
    with fail_code 0 = passes, 1/2/3 = loop 2-6-7-4 / 2-8-9-4 / 6-7-9-8, excess in mm.
    """
    E, p2z, L, D, G = C["E"], C["p2z"], C["L"], C["D"], C["G"]
    B68, F79 = C["B68"], C["F79"]
    cm, cp = np.abs(p2z - E), p2z + E
    # loop 2-6-7-4: sides L, D, L(=F47), c
    ex1 = np.maximum.reduce([cp - (2 * L + D), D - (2 * L + cm)])
    # loop 2-8-9-4: sides a=|2-8|, G, h=|4-9|, c   (a, h fixed by the bent bars, cosine rule)
    a = np.sqrt(np.maximum(L ** 2 + B68 ** 2 + 2 * L * B68 * np.cos(C["bB"]), 0))
    h = np.sqrt(np.maximum(L ** 2 + F79 ** 2 + 2 * L * F79 * np.cos(C["bF"]), 0))
    ex2 = np.maximum.reduce([cp - (a + G + h), a - (G + h + cm), G - (a + h + cm), h - (a + G + cm)])
    # loop 6-7-9-8: sides D, F79, G, B68 (all fixed)
    S = np.stack([D, F79, G, B68])
    ex3 = 2 * S.max(0) - S.sum(0)
    code = np.where(ex1 >= 0, 1, np.where(ex2 >= 0, 2, np.where(ex3 >= 0, 3, 0)))
    excess = np.where(code == 1, ex1, np.where(code == 2, ex2, np.where(code == 3, ex3, 0.0)))
    return code, excess


# ------------------------------------------------------------------ kinematics
def poses(C, th, b, f):
    """Joint positions, shape broadcast(...) + (8, 2): order 1,2,4,6,7,8,9,foot."""
    E, L = C["E"], C["L"]
    x4 = E * np.cos(th); z4 = E * np.sin(th)
    x6 = L * np.cos(b); z6 = C["p2z"] + L * np.sin(b)
    bb = b + C["bB"]
    x8 = x6 + C["B68"] * np.cos(bb); z8 = z6 + C["B68"] * np.sin(bb)
    x7 = x4 + L * np.cos(f); z7 = z4 + L * np.sin(f)
    ff = f + C["bF"]
    x9 = x7 + C["F79"] * np.cos(ff); z9 = z7 + C["F79"] * np.sin(ff)
    g = np.arctan2(z9 - z8, x9 - x8) + C["bG"]
    xf = x9 + C["Gfoot"] * np.cos(g); zf = z9 + C["Gfoot"] * np.sin(g)
    x2 = np.zeros_like(x6); z2 = C["p2z"] + 0 * x6
    xs = np.broadcast_arrays(0 * x6, x2, x4, x6, x7, x8, x9, xf)
    zs = np.broadcast_arrays(0 * x6, z2, z4, z6, z7, z8, z9, zf)
    return np.stack([np.stack(xs, -1), np.stack(zs, -1)], -1)


def _rj(C, th, b, f):
    """Closure residuals (|6-7|-D, |8-9|-G), their Jacobian in (beta, phi) and d/dtheta."""
    E, L, B68, F79 = C["E"], C["L"], C["B68"], C["F79"]
    ct, st = np.cos(th), np.sin(th)
    cb, sb = np.cos(b), np.sin(b)
    cbb, sbb = np.cos(b + C["bB"]), np.sin(b + C["bB"])
    cf, sf = np.cos(f), np.sin(f)
    cff, sff = np.cos(f + C["bF"]), np.sin(f + C["bF"])
    x4, z4 = E * ct, E * st
    x6 = L * cb; z6 = C["p2z"] + L * sb
    x8 = x6 + B68 * cbb; z8 = z6 + B68 * sbb
    x7 = x4 + L * cf; z7 = z4 + L * sf
    x9 = x7 + F79 * cff; z9 = z7 + F79 * sff
    dx1, dz1 = x6 - x7, z6 - z7
    n1 = np.hypot(dx1, dz1); u1x, u1z = dx1 / n1, dz1 / n1
    dx2, dz2 = x8 - x9, z8 - z9
    n2 = np.hypot(dx2, dz2); u2x, u2z = dx2 / n2, dz2 / n2
    a6x, a6z = -L * sb, L * cb
    a8x, a8z = a6x - B68 * sbb, a6z + B68 * cbb
    a7x, a7z = -L * sf, L * cf
    a9x, a9z = a7x - F79 * sff, a7z + F79 * cff
    J11 = u1x * a6x + u1z * a6z
    J12 = -(u1x * a7x + u1z * a7z)
    J21 = u2x * a8x + u2z * a8z
    J22 = -(u2x * a9x + u2z * a9z)
    t4x, t4z = -E * st, E * ct
    rt1 = -(u1x * t4x + u1z * t4z)
    rt2 = -(u2x * t4x + u2z * t4z)
    return n1 - C["D"], n2 - C["G"], J11, J12, J21, J22, rt1, rt2


def _detn(a, b, c, d):
    """Normalised closure Jacobian determinant (sine of the angle between its columns)."""
    return (a * d - b * c) / (np.hypot(a, c) * np.hypot(b, d))


def _correct(C, th, b, f, iters=4):
    for _ in range(iters):
        r1, r2, a, bq, c, d, _, _ = _rj(C, th, b, f)
        det = a * d - bq * c
        db = (d * r1 - bq * r2) / det
        df = (-c * r1 + a * r2) / det
        m = np.maximum(np.abs(db), np.abs(df))
        s = np.where(m > 0.3, 0.3 / m, 1.0)
        b = b - db * s
        f = f - df * s
    r1, r2, a, bq, c, d, rt1, rt2 = _rj(C, th, b, f)
    return b, f, np.maximum(np.abs(r1), np.abs(r2)), _detn(a, bq, c, d)


def _advance(C, th0, b, f, dth, K, sgn, collect=False):
    """K predictor-corrector substeps of dth/K.  ok is False if a substep did not converge
    (jam), changed the sign of the closure determinant or jumped (assembly-branch flip)."""
    h = dth / K
    ok = np.ones(b.shape, bool)
    why = np.zeros(b.shape, np.int8)       # 1 = no convergence, 2 = flip / jump
    out = [(b, f)] if collect else None
    detmin = np.full(b.shape, np.inf)
    for k in range(K):
        t = th0 + k * h
        r1, r2, a, bq, c, d, rt1, rt2 = _rj(C, t, b, f)
        det = a * d - bq * c
        pb = np.clip(-(d * rt1 - bq * rt2) / det * h, -0.3, 0.3)
        pf = np.clip(-(-c * rt1 + a * rt2) / det * h, -0.3, 0.3)
        nb, nf, res, dn = _correct(C, t + h, b + pb, f + pf)
        conv = (res < 1e-7) & np.isfinite(nb) & np.isfinite(nf)
        flip = conv & ((np.sign(dn) != sgn) | (np.abs(nb - b) > 0.6) | (np.abs(nf - f) > 0.6))
        why = np.where(ok & ~conv, 1, np.where(ok & flip, 2, why)).astype(np.int8)
        ok &= conv & ~flip
        b = np.where(ok, nb, b); f = np.where(ok, nf, f)
        detmin = np.where(ok, np.minimum(detmin, np.abs(dn)), detmin)
        if collect:
            out.append((b, f))
    return b, f, ok, why, detmin, out


RETRY_SEARCH = (6,)          # one retry at 6 substeps while searching (cheap, slightly strict)
RETRY_VERIFY = (4, 16)       # verification: retries at 4 and 16 substeps


def sweep(C, b0, f0, N, retries=RETRY_VERIFY):
    """Continuation over one full horn turn in N steps; a failed step is retried with
    finer substeps (`retries`).  A design that fails the finest retry jammed or flipped.

    Returns dict with B, F (P, N+1) passive angles, ok, code (0 ok, 1 jam, 2 flip, 3 no close),
    frac (share of the turn completed) and detmin (worst conditioning seen)."""
    P = len(b0)
    Bs = np.empty((P, N + 1)); Fs = np.empty((P, N + 1))
    Bs[:, 0], Fs[:, 0] = b0, f0
    with np.errstate(all="ignore"):
        _, _, a, bq, c, d, _, _ = _rj(C, 0.0, b0, f0)
        sgn = np.sign(_detn(a, bq, c, d))
        alive = sgn != 0
        code = np.where(alive, 0, 2).astype(np.int8)
        done = np.zeros(P, int)
        detmin = np.full(P, np.inf)
        b, f = b0.copy(), f0.copy()
        dth = TWO_PI / N
        for i in range(N):
            th0 = i * dth
            nb, nf, ok, why, dm, _ = _advance(C, th0, b, f, dth, 1, sgn)
            bad = np.nonzero(alive & ~ok)[0]
            for K in retries:
                if not len(bad):
                    break
                Cs = sub(C, bad)
                rb, rf, rok, rwhy, rdm, _ = _advance(Cs, th0, b[bad], f[bad], dth, K, sgn[bad])
                nb[bad], nf[bad], ok[bad], why[bad], dm[bad] = rb, rf, rok, rwhy, rdm
                bad = bad[~rok]
            newly = alive & ~ok
            code[newly] = np.where(why[newly] == 2, 2, 1)
            alive &= ok
            done[alive] = i + 1
            detmin = np.where(alive, np.minimum(detmin, dm), detmin)
            b = np.where(alive, nb, b); f = np.where(alive, nf, f)
            Bs[:, i + 1], Fs[:, i + 1] = b, f
            if not alive.any():
                break
        # closure: both passive angles back where they started (mod 2 pi), not just joint 8
        closes = (np.abs(wrap(Bs[:, N] - b0)) < 1e-5) & (np.abs(wrap(Fs[:, N] - f0)) < 1e-5)
        code[alive & ~closes] = 3
        ok = alive & closes
    return dict(B=Bs, F=Fs, ok=ok, code=code, frac=done / N, detmin=detmin, sgn=sgn)


def frames_from_sweep(C, sw, N):
    th = np.arange(N) * (TWO_PI / N)
    Cb = {k: v[:, None] for k, v in C.items()}
    return poses(Cb, th[None, :], sw["B"][:, :N], sw["F"][:, :N])


def substeps(C, rows, th0, b, f, dth, K, sgn):
    """Poses at K+1 points from (th0, b, f) over dth for the given design rows: (R, K+1, 8, 2)."""
    Cs = sub(C, rows)
    with np.errstate(all="ignore"):
        _, _, ok, _, _, out = _advance(Cs, th0, b, f, dth, K, sgn, collect=True)
    th = th0[:, None] + dth * np.arange(K + 1)[None, :] / K
    Bk = np.stack([o[0] for o in out], 1); Fk = np.stack([o[1] for o in out], 1)
    Cb = {k: v[:, None] for k, v in Cs.items()}
    return poses(Cb, th, Bk, Fk), ok


# ------------------------------------------------------------------ geometry helpers
def _cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def _pt_seg(p, a, b):
    ab = b - a
    t = np.clip(((p - a) * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-12), 0, 1)
    q = a + t[..., None] * ab
    return np.hypot(*(p - q).transpose((-1,) + tuple(range(p.ndim - 1))))


def seg_margin(p1, p2, q1, q2):
    """Signed clearance between segments: distance if apart, minus the smallest endpoint
    distance (how far to slide out) if they properly intersect.  Touching = 0."""
    d = np.minimum(np.minimum(_pt_seg(p1, q1, q2), _pt_seg(p2, q1, q2)),
                   np.minimum(_pt_seg(q1, p1, p2), _pt_seg(q2, p1, p2)))
    o1 = _cross(q2 - q1, p1 - q1); o2 = _cross(q2 - q1, p2 - q1)
    o3 = _cross(p2 - p1, q1 - p1); o4 = _cross(p2 - p1, q2 - p1)
    inter = (o1 * o2 < 0) & (o3 * o4 < 0)
    return np.where(inter, -d, d)


def bar_margins(fr):
    """fr (..., 8, 2) -> (..., npairs) signed clearances of all checked bar pairs."""
    p = fr[..., PAIR_IDX, :]          # (..., npairs, 4, 2)
    return seg_margin(p[..., 0, :], p[..., 1, :], p[..., 2, :], p[..., 3, :])


def loop_crossings(foot, segmask=None):
    """Number of proper self-intersections of each closed polyline foot (P, N, 2).  With
    segmask (P, N), only segments k -> k+1 marked True take part (both of a pair)."""
    P, N, _ = foot.shape
    a = foot; b = np.roll(foot, -1, axis=1)
    i, j = np.triu_indices(N, 2)
    keep = ~((i == 0) & (j == N - 1))
    i, j = i[keep], j[keep]
    out = np.zeros(P, int)
    chunk = max(1, 2_000_000 // max(len(i), 1))
    for s in range(0, P, chunk):
        A1, A2 = a[s:s + chunk][:, i], b[s:s + chunk][:, i]
        B1, B2 = a[s:s + chunk][:, j], b[s:s + chunk][:, j]
        o1 = _cross(B2 - B1, A1 - B1); o2 = _cross(B2 - B1, A2 - B1)
        o3 = _cross(A2 - A1, B1 - A1); o4 = _cross(A2 - A1, B2 - A1)
        hit = (o1 * o2 < 0) & (o3 * o4 < 0)
        if segmask is not None:
            sm = segmask[s:s + chunk]
            hit &= sm[:, i] & sm[:, j]
        out[s:s + len(A1)] = hit.sum(-1)
    return out


def circumradius(prev, cur, nxt):
    ab = np.hypot(*np.moveaxis(cur - prev, -1, 0)); bc = np.hypot(*np.moveaxis(nxt - cur, -1, 0))
    ca = np.hypot(*np.moveaxis(prev - nxt, -1, 0))
    area2 = np.abs(_cross(cur - prev, nxt - prev))
    # an exactly collinear triple is a straight run (radius inf) if the foot keeps going, but a
    # cusp (radius 0) if it doubles back
    back = ((cur - prev) * (nxt - cur)).sum(-1) < 0
    with np.errstate(all="ignore"):
        r = np.where(area2 > 1e-12, ab * bc * ca / (2 * area2), np.where(back, 0.0, np.inf))
    return np.where((ab < 1e-6) | (bc < 1e-6), np.inf, r)


def angle689(fr):
    """Signed angle at joint 8 from 8->6 to 8->9 (degrees, -180..180)."""
    v1 = fr[..., J[6], :] - fr[..., J[8], :]
    v2 = fr[..., J[9], :] - fr[..., J[8], :]
    return np.degrees(np.arctan2(_cross(v1, v2), (v1 * v2).sum(-1)))


# ------------------------------------------------------------------ metrics
def main_contact(st, x):
    """The longest continuous stance run of each row (cyclic), judged by horizontal extent.
    st, x: (P, N).  Returns (mask (P, N) of that run, first frame, last frame) in theta order."""
    P, N = st.shape
    allst = st.all(1)
    k0 = np.where(allst, 0, np.argmin(st, 1))            # rotate so each row starts off the ground
    idx = (np.arange(N)[None, :] + k0[:, None]) % N
    sr = np.take_along_axis(st, idx, 1); xr = np.take_along_axis(x, idx, 1)
    starts = sr & ~np.concatenate([np.zeros((P, 1), bool), sr[:, :-1]], 1)
    rid = np.cumsum(starts, 1) * sr                      # 0 = off the ground
    M = N + 1
    flat = (np.arange(P)[:, None] * M + rid).ravel()
    xmax = np.full(P * M, -np.inf); xmin = np.full(P * M, np.inf)
    np.maximum.at(xmax, flat, xr.ravel()); np.minimum.at(xmin, flat, xr.ravel())
    ext = (xmax - xmin).reshape(P, M); ext[:, 0] = -np.inf
    best = np.argmax(ext, 1)
    mr = rid == best[:, None]
    pos = np.arange(N)[None, :]
    first_r = np.where(mr, pos, N).min(1); last_r = np.where(mr, pos, -1).max(1)
    mask = np.zeros_like(st)
    np.put_along_axis(mask, idx, mr, 1)
    first = np.where(allst, 0, (first_r + k0) % N); last = np.where(allst, N - 1, (last_r + k0) % N)
    return np.where(allst[:, None], st, mask), first, last


def metrics(foot, flat_tol):
    """Path metrics over N frames (no duplicate end frame): foot (P, N, 2).

    Stance = every frame within flat_tol of the lowest point (the spring presses the foot down).
    `stride` is the horizontal extent of the LONGEST continuous stance run (the main contact);
    the levelness and speed terms and the touchdown height are measured over that run too.
    `duty` and `contacts` count every stance frame."""
    P, N, _ = foot.shape
    x, z = foot[..., 0], foot[..., 1]
    zmin = z.min(1); zmax = z.max(1)
    st = z < (zmin + flat_tol)[:, None]
    n_all = st.sum(1)
    xs_in = np.where(st, x, np.nan)
    stride_all = np.nanmax(xs_in, 1) - np.nanmin(xs_in, 1)
    contacts = (st & ~np.roll(st, 1, axis=1)).sum(1)
    contacts = np.where(n_all == N, 1, contacts)
    mc, first, last = main_contact(st, x)
    n = mc.sum(1)
    xm = np.where(mc, x, np.nan)
    stride = np.nanmax(xm, 1) - np.nanmin(xm, 1)
    # least-squares line z = a x + c through the main contact
    w = mc.astype(float)
    mx = (w * x).sum(1) / n; mz = (w * z).sum(1) / n
    vx = (w * (x - mx[:, None]) ** 2).sum(1)
    cxz = (w * (x - mx[:, None]) * (z - mz[:, None])).sum(1)
    slope = np.where(vx > 1e-12, cxz / np.maximum(vx, 1e-12), 0.0)
    resid = (np.abs(z - (mz[:, None] + slope[:, None] * (x - mx[:, None])))
             / np.sqrt(1 + slope[:, None] ** 2))                 # perpendicular distance
    residual = np.where(mc, resid, 0).max(1)
    tilt = np.degrees(np.arctan(slope))
    # horizontal foot speed dx/dtheta (central difference, mm/rad)
    dx = (np.roll(x, -1, 1) - np.roll(x, 1, 1)) / (2 * TWO_PI / N)
    mean = (w * dx).sum(1) / n
    std = np.sqrt((w * (dx - mean[:, None]) ** 2).sum(1) / n)
    cv = std / np.maximum(np.abs(mean), 1e-9)
    wrong = (mc & (np.sign(dx) != np.sign(mean)[:, None])).sum(1) / n
    # dir as in the simulator: +1 = anticlockwise (theta increasing).  In stance the foot must
    # move backwards (-x) relative to the body for the robot to walk forwards.
    dirv = np.where(mean > 0, -1, 1)
    # touchdown = first frame of the main contact in TIME: its first theta frame if the horn
    # turns anticlockwise (dir +1), its last if clockwise.  Height above the lowest point.
    td = np.where(dirv > 0, first, last)
    touchdown = z[np.arange(P), td] - zmin
    return dict(duty=n_all / N, stride=stride, stride_all=stride_all, lift=zmax - zmin, reach=-zmin,
                contacts=contacts, tilt_deg=tilt, abs_tilt_deg=np.abs(tilt), residual=residual,
                speed_cv=cv, speed_wrong_sign=wrong, speed_mean=mean, touchdown=touchdown, dir=dirv)


def score(m, target, stage="full"):
    """Path score (lower is better, 0 = every target met).

    Each term is ((distance outside [min, max]) / tol)^2 * weight: measuring in tolerance units
    stops a term in degrees swamping one in millimetres.  In stage "primary" only duty, stride
    and lift count fully (the plan: get duty x stride and lift first); the rest enter at
    secondary_factor so they still break ties.  Stage "full" weights every term as written."""
    tot = 0.0
    sf = target.get("secondary_factor", 0.1)
    for k, t in target["terms"].items():
        if k.startswith("_"):
            continue
        v = np.asarray(m[k], float)
        pen = np.zeros_like(v)
        if t.get("decay") is not None:
            # decreasing reward: scale * exp(-(v - ref) / decay); never 0, so more always helps
            pen += t["scale"] * np.exp(-(v - t["ref"]) / t["decay"])
        if t.get("min") is not None:
            pen += np.where(v < t["min"], ((t["min"] - v) / t["tol"]) ** 2, 0)
        if t.get("max") is not None:
            pen += np.where(v > t["max"], ((v - t["max"]) / t["tol"]) ** 2, 0)
        w = t.get("weight", 1.0) * (1.0 if (stage == "full" or t.get("primary")) else sf)
        tot = tot + w * pen
    return tot


def later_checks(fr, C):
    """TODO (later phase, Codex point 4): stance torque from foot force . dp/dtheta,
    transmission angles near dead points, joint loads, neighbouring-leg collisions
    (shafts 14.75 mm apart, alternate group 180 deg out of phase), tolerance perturbation.
    Returns extra margins (all >= 0 = pass); empty for now."""
    return {}


# ------------------------------------------------------------------ the evaluator
SCALE = dict(bounds_DG=2.0, bendB=5.0, peak=1.0, angle689=5.0, bars=1.0, loop_cross=1.0,
             radius=0.5, lift=2.0, stride=2.0)
FEAS_OFFSET = 1e4          # every infeasible design scores above every feasible one


def evaluate(X, N=120, target=None, stage="full", refine=True, keep_frames=False, retries=None):
    """Evaluate a batch of design vectors.

    Ranking follows Deb's rules in one scalar `f`: feasible designs get their path score
    (< FEAS_OFFSET), infeasible ones FEAS_OFFSET + violation, where violation is tiered:
      3000+ failed a never-works pre-check, 1000-2000 jammed / flipped (less the further it
      turned), < 1000 turned fully but broke rules (sum of shortfalls in tolerance units).
    All margins of a design that turns are computed (not first-failure exit), so the sum is real.
    """
    target = target or load_target()
    hard = target["hard"]; ftol = target["FLAT_TOL"]
    X = np.atleast_2d(np.asarray(X, float))
    P = len(X)
    C, b0, f0 = consts_from_X(X)
    out = dict(X=X, f=np.zeros(P), feasible=np.zeros(P, bool), violation=np.zeros(P),
               score=np.full(P, np.nan), score_full=np.full(P, np.nan), fails=np.zeros(P, np.int64),
               first_fail=np.array([""] * P, dtype=object), D=C["D"], G=C["G"])
    mnames = ["duty", "stride", "stride_all", "touchdown", "lift", "reach", "contacts", "tilt_deg", "abs_tilt_deg", "residual",
              "speed_cv", "speed_wrong_sign", "speed_mean", "dir"]
    margins = ["m_peak", "m_angle689", "m_bars", "n_loop_cross", "r_min", "detmin"]
    for k in mnames + margins:
        out[k] = np.full(P, np.nan)

    pc, pex = prechecks(C)
    for code, name in ((1, "pre_loop2674"), (2, "pre_loop2894"), (3, "pre_loop6798")):
        out["fails"][pc == code] |= RULE_BIT[name]
    out["violation"][pc > 0] = 3000 + pex[pc > 0]

    dlo, dhi = hard["D_range"]; glo, ghi = hard["G_range"]
    bnd = (np.maximum(0, dlo - C["D"]) + np.maximum(0, C["D"] - dhi)
           + np.maximum(0, glo - C["G"]) + np.maximum(0, C["G"] - ghi))
    out["fails"][bnd > 0] |= RULE_BIT["bounds_DG"]

    idx = np.nonzero(pc == 0)[0]
    if len(idx):
        Cs = sub(C, idx)
        if retries is None:
            retries = RETRY_VERIFY if N >= 360 else RETRY_SEARCH
        sw = sweep(Cs, b0[idx], f0[idx], N, retries)
        for code, name in ((1, "jam"), (2, "flip"), (3, "noclose")):
            sel = idx[sw["code"] == code]
            out["fails"][sel] |= RULE_BIT[name]
            out["violation"][sel] = 1000 + 1000 * (1 - sw["frac"][sw["code"] == code])
        out["detmin"][idx] = sw["detmin"]
        okl = np.nonzero(sw["ok"])[0]
        if len(okl):
            rows = idx[okl]
            Co = sub(Cs, okl)
            swo = {k: v[okl] for k, v in sw.items()}
            fr = frames_from_sweep(Co, swo, N)                 # (R, N, 8, 2)
            R = len(rows)
            viol = bnd[rows] / SCALE["bounds_DG"]
            fl = np.zeros(R, np.int64)
            # |bendB| >= 20
            mb = np.abs(np.degrees(Co["bB"])) - hard["bendB_min_deg"]
            # joint 6 a peak
            z = fr[..., 1]
            mp = (np.minimum(z[..., J[6]] - z[..., J[2]], z[..., J[6]] - z[..., J[8]])
                  - hard["peak_mm"]).min(1)
            # angle 6-8-9 stays strictly on one side of straight (never through 180 or 0)
            a = angle689(fr)
            s0 = np.sign(a[:, :1]); sa = s0 * a
            ma = np.minimum(sa, 180 - sa).min(1)
            # bars
            bm = bar_margins(fr)                               # (R, N, npairs)
            mbar = bm.min((1, 2))
            if refine:
                mbar = _refine_bars(Co, swo, fr, bm, mbar, N)
            mbar = mbar - hard["bar_clearance_mm"]
            foot = fr[..., J["foot"], :]
            # the loop-crossing and radius rules apply to the WHOLE loop, swing included (user):
            # the return stroke may have any shape but must not cross itself or have a sharp point
            zthr = np.full(len(foot), np.inf)
            nlc = loop_crossings(foot)
            rr = circumradius(np.roll(foot, 1, 1), foot, np.roll(foot, -1, 1))
            rmin = rr.min(1)
            if refine:
                rmin = _refine_radius(Co, swo, rr, rmin, N, hard["radius_min_mm"], zthr)
            mr = rmin - hard["radius_min_mm"]
            m = metrics(foot, ftol)
            ml = m["lift"] - hard["lift_min_mm"]
            ms = m["stride"] - hard.get("stride_min_mm", -np.inf)
            for name, mg in (("bendB", mb), ("peak", mp), ("angle689", ma), ("bars", mbar),
                             ("radius", mr), ("lift", ml), ("stride", ms)):
                bad = mg < 0
                fl[bad] |= RULE_BIT[name]
                viol = viol + np.where(bad, -mg / SCALE[name], 0)
            fl[nlc > 0] |= RULE_BIT["loop_cross"]
            viol = viol + nlc / SCALE["loop_cross"]
            # a strict margin of exactly 0 (e.g. angle exactly straight) is still a failure
            for name, mg in (("angle689", ma), ("peak", mp)):
                fl[mg <= 0] |= RULE_BIT[name]
                viol = viol + np.where(mg <= 0, 1e-3, 0)
            out["fails"][rows] |= fl
            out["violation"][rows] = np.minimum(viol, 999.0)
            sc = score(m, target, stage)
            out["score"][rows] = sc
            out["score_full"][rows] = score(m, target, "full")
            for k in mnames:
                out[k][rows] = m[k]
            out["m_peak"][rows], out["m_angle689"][rows], out["m_bars"][rows] = mp, ma, mbar
            out["n_loop_cross"][rows], out["r_min"][rows] = nlc, rmin
            if keep_frames:
                out["frames"] = {int(r): fr[i] for i, r in enumerate(rows)}
    out["feasible"] = out["fails"] == 0
    # feasible: a monotone squash of the score into [0, FEAS_OFFSET) (~ the score itself for
    # any sensible value), so ordering among feasible designs is never lost
    sfe = np.nan_to_num(out["score"], nan=1e12, posinf=1e12)
    out["f"] = np.where(out["feasible"], FEAS_OFFSET * sfe / (sfe + FEAS_OFFSET),
                        FEAS_OFFSET + out["violation"])
    for i in range(P):
        fb = int(out["fails"][i])
        out["first_fail"][i] = next((r for r in RULES if fb & RULE_BIT[r]), "ok")
    return out


def _refine_bars(Co, swo, fr, bm, mbar, N, K=8):
    """Bars can cross between frames.  Where a pair's clearance at either end of a step is
    smaller than 1.5x the largest joint movement over that step, re-solve the step in K
    substeps and check there too."""
    motion = np.hypot(*np.moveaxis(np.roll(fr, -1, 1) - fr, -1, 0)).max(-1)      # (R, N)
    near = np.minimum(bm, np.roll(bm, -1, 1)).min(-1)                              # (R, N)
    flag = (near < 1.5 * motion) & (mbar[:, None] >= 0)
    r, k = np.nonzero(flag)
    if not len(r):
        return mbar
    dth = TWO_PI / N
    out = mbar.copy()
    for s in range(0, len(r), 4000):
        rr, kk = r[s:s + 4000], k[s:s + 4000]
        ps, ok = substeps(Co, rr, kk * dth, swo["B"][rr, kk], swo["F"][rr, kk], dth, K, swo["sgn"][rr])
        mm = bar_margins(ps).min((1, 2))
        mm = np.where(ok, mm, -1.0)          # a step the solver could not re-traverse fails
        np.minimum.at(out, rr, mm)
    return out


def _refine_radius(Co, swo, rr, rmin, N, limit, zthr, K=8):
    """A sharp point can hide between frames: around EVERY local minimum of the coarse radius
    below 2.5x the limit, re-sample two steps either side K times finer and take the smallest
    circumradius found.  A substep the solver cannot traverse counts as radius 0 (fails)."""
    loc = (rr <= np.roll(rr, 1, 1)) & (rr <= np.roll(rr, -1, 1)) & (rr < 2.5 * limit)
    rows, i0 = np.nonzero(loc)
    if not len(rows):
        return rmin
    dth = TWO_PI / N
    out = rmin.copy()
    for s0 in range(0, len(rows), 4000):
        rw, ii = rows[s0:s0 + 4000], i0[s0:s0 + 4000]
        pts, okall = [], np.ones(len(rw), bool)
        for off in (-2, -1, 0, 1):
            kk = (ii + off) % N
            ps, ok = substeps(Co, rw, kk * dth, swo["B"][rw, kk], swo["F"][rw, kk], dth, K, swo["sgn"][rw])
            okall &= ok
            pts.append(ps[:, :-1, J["foot"], :] if off < 1 else ps[:, :, J["foot"], :])
        P_ = np.concatenate(pts, 1)
        rc = circumradius(P_[:, :-2], P_[:, 1:-1], P_[:, 2:])
        rc = np.where(P_[:, 1:-1, 1] < zthr[rw][:, None], rc, np.inf)   # stance points only
        rf = np.where(okall, rc.min(1), 0.0)
        np.minimum.at(out, rw, rf)
    return out


# ------------------------------------------------------------------ seed scan (length-based designs)
def assemblies(C, n=12):
    """All distinct assemblies at horn 0 for length-based designs: list of [(beta, phi), ...]."""
    P = len(C["L"])
    g = np.arange(n) * TWO_PI / n
    bb, ff = np.meshgrid(g, g, indexing="ij")
    bb, ff = bb.ravel(), ff.ravel()
    rows = np.repeat(np.arange(P), len(bb))
    Cr = sub(C, rows)
    with np.errstate(all="ignore"):
        b, f, res, dn = _correct(Cr, 0.0, np.tile(bb, P), np.tile(ff, P), iters=40)
    good = (res < 1e-8) & np.isfinite(b) & (np.abs(dn) > 1e-9)
    out = [[] for _ in range(P)]
    for r, bi, fi in zip(rows[good], wrap(b[good]), wrap(f[good])):
        if not any(abs(wrap(bi - o[0])) < 1e-4 and abs(wrap(fi - o[1])) < 1e-4 for o in out[r]):
            out[r].append((float(bi), float(fi)))
    return out


def turns_fully_any(C, N=360):
    """For length-based designs: does any assembly at horn 0 turn fully?  (bool array)"""
    br = assemblies(C)
    rows, bs, fs = [], [], []
    for i, lst in enumerate(br):
        for b, f in lst:
            rows.append(i); bs.append(b); fs.append(f)
    res = np.zeros(len(br), bool)
    if rows:
        rows = np.array(rows)
        sw = sweep(sub(C, rows), np.array(bs), np.array(fs), N)
        res[rows[sw["ok"]]] = True
    return res, br


def verify_prechecks(n=4000, seed=0, N=180):
    """Evidence that the pre-checks are safe: designs they reject must never turn fully.

    Two samples: (a) constructed designs (they all assemble at horn 0, so the only question
    is the rest of the turn) and (b) random length-based designs over the simulator's slider
    ranges, sweeping every assembly branch found at 0."""
    rng = np.random.default_rng(seed)
    lo, hi = BOUNDS[:, 0], BOUNDS[:, 1]
    Xa = lo + rng.random((n, len(VARS))) * (hi - lo)
    C, b0, f0 = consts_from_X(Xa)
    pc, _ = prechecks(C)
    rej = np.nonzero(pc > 0)[0]
    sw = sweep(sub(C, rej), b0[rej], f0[rej], N) if len(rej) else dict(ok=np.zeros(0, bool))
    bad_a = int(sw["ok"].sum())
    m = n // 4
    S = []
    for _ in range(m):
        S.append(dict(p2z=rng.uniform(10, 45), B26=rng.uniform(5, 60), B68=rng.uniform(3, 60),
                      bendB=rng.uniform(-180, 180), D=rng.uniform(3, 80), F79=rng.uniform(3, 60),
                      bendF=rng.uniform(-180, 180), G=rng.uniform(3, 80), Gfoot=40.0, bendG=0.0))
    Cl = consts_from_settings(S)
    pcl, _ = prechecks(Cl)
    rejl = np.nonzero(pcl > 0)[0]
    full, br = turns_fully_any(sub(Cl, rejl), N) if len(rejl) else (np.zeros(0, bool), [])
    passl = np.nonzero(pcl == 0)[0]
    fullp, _ = turns_fully_any(sub(Cl, passl), N) if len(passl) else (np.zeros(0, bool), [])
    return dict(constructed=n, constructed_rejected=len(rej), constructed_rejected_but_turned=bad_a,
                lengths=m, lengths_rejected=len(rejl),
                lengths_rejected_with_assembly=int(sum(1 for x in br if x)),
                lengths_rejected_but_turned=int(full.sum()),
                lengths_passed=len(passl), lengths_passed_turned=int(fullp.sum()),
                by_loop={k: int((pc == c).sum()) for c, k in ((1, "2674"), (2, "2894"), (3, "6798"))})


if __name__ == "__main__":
    import sys, time
    if "--selftest" in sys.argv:
        t = time.time()
        print(json.dumps(verify_prechecks(), indent=1), f"{time.time() - t:.1f}s")
