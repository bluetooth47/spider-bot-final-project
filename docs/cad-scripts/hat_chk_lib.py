"""Shared helpers for the hat checker scripts (hat_check.py, hat_sweep.py, hat_print_check.py, hat_render.py).

FreeCAD side only (freecadcmd). Never opens or saves the shared CAD files: every source is copied with cp -p to
/tmp/hat/c/copies first and the copy is opened read-only (never saved).
"""
import os
import sys
import json
import math
import time
import shutil
import hashlib
import subprocess

import numpy as np
import FreeCAD as App
import Part
import Mesh
import MeshPart

V = App.Vector
PROJECT = "/home/null/Projects/spider-bot"
CS = os.path.join(PROJECT, "docs/cad-scripts")
CHK = os.path.join(PROJECT, "docs/handoff-2026-12-09/hat-checks")
WORK = "/tmp/hat/c"
COPIES = os.path.join(WORK, "copies")
VENV_PY = os.path.join(PROJECT, "sim/.venv/bin/python")
KD = os.path.join(CS, "hat_kd.py")
HAT_SRC = os.path.join(PROJECT, "cad/spoide_hat.FCStd")
ASM_SRC = os.path.join(PROJECT, "cad/spoide_assembly.FCStd")
BREPS = "/tmp/hat/out"

_ns = {}
exec(open(os.path.join(CS, "hat_params.py")).read(), _ns)


class _P:
    pass


P = _P()
for _k, _v in _ns.items():
    if not _k.startswith("__"):
        setattr(P, _k, _v)

for d in (WORK, COPIES, os.path.join(WORK, "npy"), os.path.join(WORK, "stl"), os.path.join(WORK, "logs")):
    os.makedirs(d, exist_ok=True)


# ------------------------------------------------------------------ logging
class Log:
    def __init__(self, name):
        self.name = name
        self.lines = []
        self.verdicts = []          # (label, ok)
        self.t0 = time.time()

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        self.lines.append(s)
        print(s, flush=True)

    def check(self, label, ok, measured, limit):
        """One PASS/FAIL line with the measured number and the limit."""
        self.verdicts.append((label, bool(ok)))
        self("%s  %-62s measured %s   limit %s" % ("PASS" if ok else "FAIL", label, measured, limit))
        return bool(ok)

    def info(self, label, measured):
        self("INFO  %-62s %s" % (label, measured))

    def all_pass(self):
        return all(ok for _, ok in self.verdicts)

    def save(self):
        os.makedirs(CHK, exist_ok=True)
        path = os.path.join(CHK, "C-%s.txt" % self.name)
        n_f = sum(1 for _, ok in self.verdicts if not ok)
        self("---- %s: %d checks, %d FAIL, %.1f s" % (self.name, len(self.verdicts), n_f, time.time() - self.t0))
        with open(path, "w") as fh:
            fh.write("\n".join(self.lines) + "\n")
        print("wrote", path, flush=True)
        return path


def summary_update(check, data):
    """Merge one check's entry into C-summary.json."""
    path = os.path.join(CHK, "C-summary.json")
    s = {}
    if os.path.exists(path):
        try:
            s = json.load(open(path))
        except Exception:
            s = {}
    s[check] = data
    with open(path, "w") as fh:
        json.dump(s, fh, indent=1, sort_keys=True, default=float)


# ------------------------------------------------------------------ sources
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fresh_copy(src):
    dst = os.path.join(COPIES, os.path.basename(src))
    if not os.path.exists(dst) or sha(dst) != sha(src):
        shutil.copy2(src, dst)
    return dst


def _baked(obj):
    s = obj.Shape.copy()
    return s


def load_hat(log=None, verify=True):
    """Hat_Base, Hat_Shell, Ref_* from a fresh copy of cad/spoide_hat.FCStd (opened read-only, closed unsaved)."""
    path = fresh_copy(HAT_SRC)
    doc = App.openDocument(path)
    out = {}
    try:
        for nm in ("Hat_Base", "Hat_Shell", "Ref_Board", "Ref_Camera", "Ref_Tail", "Ref_LEDs"):
            o = doc.getObject(nm)
            s = o.Shape.copy()
            if not o.Placement.isIdentity():
                raise SystemExit("%s has a non-identity placement" % nm)
            out[nm] = s
    finally:
        App.closeDocument(doc.Name)
    if log is not None:
        log("source %s  sha256 %s  (copy %s)" % (HAT_SRC, sha(HAT_SRC)[:16], path))
        if verify:
            for nm in out:
                bn = nm if nm.startswith("Hat") else nm.lower()
                bp = os.path.join(BREPS, bn + ".brep")
                if not os.path.exists(bp):
                    log("  BREP %s missing" % bp)
                    continue
                q = Part.Shape()
                q.read(bp)
                va = sorted((round(v.Point.x, 6), round(v.Point.y, 6), round(v.Point.z, 6)) for v in out[nm].Vertexes)
                vb = sorted((round(v.Point.x, 6), round(v.Point.y, 6), round(v.Point.z, 6)) for v in q.Vertexes)
                log("  file %-10s = %s: volume %.6f vs %.6f, vertices %d vs %d, same vertex set %s" % (
                    nm, bp, out[nm].Volume, q.Volume, len(va), len(vb), va == vb))
    return out


ASM_NAMES_STATIC = ["HalfA_placed", "HalfB", "Dome", "ServoBar_A", "ServoBar_B", "Abdomen_Bowl", "Abdomen_Lid",
                    "Abdomen_Hourglass"] + ["Servo%s%d" % (s, i) for s in "AB" for i in range(1, 5)]
LEG_NAMES = ["Leg%d_%s_%s" % (l, s, p) for l in range(1, 5) for s in "AB" for p in "BDFGE"]


def load_assembly(names, log=None):
    """Shapes (global, as saved) from the read-only copy of spoide_assembly.FCStd."""
    path = fresh_copy(ASM_SRC)
    doc = App.openDocument(path)
    out = {}
    try:
        for nm in names:
            o = doc.getObject(nm)
            if o is None:
                raise SystemExit("assembly copy has no object %s" % nm)
            out[nm] = o.Shape.copy()
    finally:
        App.closeDocument(doc.Name)
    if log is not None:
        log("source %s  sha256 %s  (copy %s, never saved)" % (ASM_SRC, sha(ASM_SRC)[:16], path))
    return out


# ------------------------------------------------------------------ geometry helpers
def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


ANALYTIC = ("Plane", "Cylinder", "Cone", "Sphere", "Toroid")


def face_types(shape):
    from collections import Counter
    return dict(Counter(type(f.Surface).__name__ for f in shape.Faces))


def assert_analytic(shape, what):
    bad = [type(f.Surface).__name__ for f in shape.Faces if type(f.Surface).__name__ not in ANALYTIC]
    if bad:
        raise SystemExit("%s has non-analytic faces %s: refusing exact distToShape" % (what, set(bad)))


def crown_internals(shell, x0=80.0, x1=91.5, y0=11.0, y1=34.5, z0=50.0, z1=80.0):
    """Shell cropped to a box inside the crown footprint: fork, back plate, inner front wall, ceiling. No brim faces."""
    c = shell.common(box(x0, x1, y0, y1, z0, z1))
    assert_analytic(c, "crown internals crop")
    return c


def moved(shape, dx=0.0, dy=0.0, dz=0.0):
    s = shape.copy()
    s.translate(V(dx, dy, dz))
    return s


def overlap(a, b):
    """Common volume and the pieces' (volume, bbox) list."""
    c = a.common(b)
    pcs = [(so.Volume, so.BoundBox) for so in c.Solids]
    return c.Volume, pcs


def dist(a, b):
    """Exact distance (callers make sure neither side has the brim)."""
    d, pairs, _ = a.distToShape(b)
    p = pairs[0] if pairs else (V(), V())
    return d, p[0], p[1]


def fv(v, n=3):
    fmt = "%%.%df" % n
    return "(" + ", ".join(fmt % c for c in (v.x, v.y, v.z)) + ")"


def bbs(b, n=3):
    fmt = "%%.%df..%%.%df" % (n, n)
    return "x %s y %s z %s" % (fmt % (b.XMin, b.XMax), fmt % (b.YMin, b.YMax), fmt % (b.ZMin, b.ZMax))


# ------------------------------------------------------------------ meshes and points
def mesh_arrays(shape, defl=0.05, ang=0.2):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=defl, AngularDeflection=ang, Relative=False)
    pts, fac = m.Topology
    P_ = np.array([(p.x, p.y, p.z) for p in pts], dtype=float)
    F_ = np.array(fac, dtype=np.int64).reshape(-1, 3)
    return P_, F_


def subdivide(P_, F_, max_edge):
    """Split every triangle into n^2 similar triangles, n = ceil(longest edge / max_edge). Returns (points, faces)."""
    A, B, C = P_[F_[:, 0]], P_[F_[:, 1]], P_[F_[:, 2]]
    L = np.max(np.stack([np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1),
                         np.linalg.norm(A - C, axis=1)]), axis=0)
    n = np.maximum(1, np.ceil(L / max_edge - 1e-9)).astype(int)
    pts_out = [P_]
    fac_out = [F_[n == 1]]
    base = len(P_)
    for nv in np.unique(n[n > 1]):
        sel = np.where(n == nv)[0]
        ij = [(i, j) for i in range(nv + 1) for j in range(nv + 1 - i)]
        index = {k: q for q, k in enumerate(ij)}
        bary = np.array([((nv - i - j) / nv, i / nv, j / nv) for i, j in ij])
        tris = []
        for i in range(nv):
            for j in range(nv - i):
                tris.append((index[(i, j)], index[(i + 1, j)], index[(i, j + 1)]))
                if i + j < nv - 1:
                    tris.append((index[(i + 1, j)], index[(i + 1, j + 1)], index[(i, j + 1)]))
        tris = np.array(tris)
        a, b, c = A[sel], B[sel], C[sel]
        pts = (bary[None, :, 0:1] * a[:, None, :] + bary[None, :, 1:2] * b[:, None, :] +
               bary[None, :, 2:3] * c[:, None, :]).reshape(-1, 3)
        k = len(ij)
        offs = base + np.arange(len(sel))[:, None, None] * k
        fac_out.append((tris[None, :, :] + offs).reshape(-1, 3))
        pts_out.append(pts)
        base += len(pts)
    return np.concatenate(pts_out), np.concatenate(fac_out)


def points(shape, spacing=0.3, defl=0.05):
    """Surface points no more than `spacing` apart (vertices of the subdivided tessellation)."""
    P_, F_ = mesh_arrays(shape, defl)
    Q, _ = subdivide(P_, F_, spacing)
    return Q


def kd(pairs_npz, pairs, out_json):
    """Run hat_kd.py in the venv (numpy + scipy). pairs: list of (nameA, nameB). Returns its JSON."""
    r = subprocess.run([VENV_PY, "-I", KD, pairs_npz, json.dumps(pairs), out_json], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("hat_kd.py failed:\n" + r.stdout + r.stderr)
    return json.load(open(out_json))


def kd_min(named_points, pairs, tag):
    """named_points: {name: (N,3) array}. Returns {"A|B": {d, pa, pb}} with the closest pair of points."""
    npz = os.path.join(WORK, "npy", "kd_%s.npz" % tag)
    np.savez(npz, **named_points)
    return kd(npz, pairs, os.path.join(WORK, "npy", "kd_%s.json" % tag))


def stl_write(shape, path, defl=0.03, ang=0.2):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=defl, AngularDeflection=ang, Relative=False)
    m.write(path)
    return m.CountFacets
