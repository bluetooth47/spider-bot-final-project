"""C7 leg sweep: the 40 assembly leg parts (Leg{1..4}_{A,B}_{B,D,F,G,E}) over all 120 poses of
docs/leg-config/frames-from-cad.json against the hat shell and base, with point clouds and a cKDTree.

One command (FreeCAD stage tessellates once and exports .npy, then runs the sweep stage in sim/.venv itself):
  systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=8G -p CPUWeight=20 \
      freecadcmd /home/null/Projects/spider-bot/docs/cad-scripts/hat_sweep.py 2>&1 | grep -v '%)'
Sweep stage alone (re-uses /tmp/hat/c/npy/c7_*):
  /home/null/Projects/spider-bot/sim/.venv/bin/python -I /home/null/Projects/spider-bot/docs/cad-scripts/hat_sweep.py --sweep

Motion model: every part moves rigidly in its own x-z plane (y fixed). Frames tag EndLegs = leg 1, MidLegs = leg 2
(assembly x, z, side B); legs 4 and 3 use the same frames mirrored x -> 92.25 - x; side A has the same x-z motion.
Each object's saved pose j is found by matching its pin-hole centres to the frame joints (GUARD <= 0.02 mm); pose i is
the 2D rigid transform taking the part's two joints at j onto the same joints at i. No FreeCAD shape is moved per pose.
"""
import os
import sys
import json
import math
import itertools

WORK = "/tmp/hat/c"
NPY = os.path.join(WORK, "npy")
PROJECT = "/home/null/Projects/spider-bot"
FRAMES = os.path.join(PROJECT, "docs/leg-config/frames-from-cad.json")
CHK = os.path.join(PROJECT, "docs/handoff-2026-12-09/hat-checks")
VENV_PY = os.path.join(PROJECT, "sim/.venv/bin/python")
SELF = os.path.join(PROJECT, "docs/cad-scripts/hat_sweep.py")
MIRROR_X = 92.25
JOINTS = {"D": ("6", "7"), "G": ("8", "9"), "B": ("6", "8", "2"), "F": ("7", "9", "4"), "E": ("1", "4")}
GUARD = 0.02


# ====================================================================== FreeCAD stage
def export():
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.join(PROJECT, "docs/cad-scripts"))
    import numpy as np
    import Part
    import hat_chk_lib as LIB
    log = LIB.Log("c7-export")
    H = LIB.load_hat(log, verify=False)
    shell, base = H["Hat_Shell"], H["Hat_Base"]
    ps = LIB.points(shell, 0.3, 0.05)
    pb = LIB.points(base, 0.3, 0.05)
    P = LIB.P
    rho = np.hypot(ps[:, 1] - P.LENS_AXIS[0], ps[:, 2] - P.LENS_AXIS[1])
    crown = (ps[:, 0] >= P.BASE_X[0] - 1e-6) & (ps[:, 0] <= P.BODY_FRONT_X + 1e-6) & (ps[:, 1] >= P.CROWN_FRONT[0][0] - 1e-6) & \
            (ps[:, 1] <= P.CROWN_FRONT[-1][0] + 1e-6)
    concho = (ps[:, 0] > P.BODY_FRONT_X - 0.01) & (ps[:, 0] < P.CONCHO_X[1] + 0.01) & (rho < P.CONCHO_R + 0.01) & (ps[:, 2] > 53.79)
    brim = ~crown & ~concho
    np.save(os.path.join(NPY, "c7_shell.npy"), ps)
    np.save(os.path.join(NPY, "c7_brim.npy"), ps[brim])
    np.save(os.path.join(NPY, "c7_base.npy"), pb)
    log("hat points: shell %d (brim %d), base %d (0.3 spacing)" % (len(ps), int(brim.sum()), len(pb)))
    A = LIB.load_assembly(LIB.LEG_NAMES, log)
    meta = []
    for nm in LIB.LEG_NAMES:
        s = A[nm]
        leg, side, part = nm[3], nm[5], nm[7]
        pins = []
        for e in s.Edges:
            try:
                c = e.Curve
            except Exception:
                continue
            if not isinstance(c, Part.Circle) or abs(abs(c.Axis.y) - 1) > 1e-6:
                continue
            r = c.Radius
            if part == "E":
                lab = "1" if abs(r - 1.15) < 0.01 else ("4" if abs(r - 1.4) < 0.01 else None)
            else:
                lab = "?" if abs(r - 2.05) < 0.01 else None
            if lab is None:
                continue
            p = (c.Center.x, c.Center.z)
            for q in pins:
                if q["lab"] == lab and math.dist(p, q["xz"]) < 0.05:
                    q["all"].append(p)
                    break
            else:
                pins.append({"lab": lab, "xz": p, "all": [p]})
        for q in pins:
            q["xz"] = (sum(a[0] for a in q["all"]) / len(q["all"]), sum(a[1] for a in q["all"]) / len(q["all"]))
            q["spread"] = max(math.dist(a, q["xz"]) for a in q["all"])
            del q["all"]
        P_, F_ = LIB.mesh_arrays(s, 0.1, 0.2)
        Q, F2 = LIB.subdivide(P_, F_, 0.5)
        A_, B_, C_ = Q[F2[:, 0]], Q[F2[:, 1]], Q[F2[:, 2]]
        emax = float(max(np.linalg.norm(B_ - A_, axis=1).max(), np.linalg.norm(C_ - B_, axis=1).max(),
                         np.linalg.norm(A_ - C_, axis=1).max()))
        np.save(os.path.join(NPY, "c7_%s.npy" % nm), Q)
        b = s.BoundBox
        meta.append({"name": nm, "leg": int(leg), "side": side, "part": part, "pins": pins, "npts": len(Q),
                     "max_edge": emax, "tess_vertices": len(P_), "bbox": [b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax],
                     "volume": s.Volume})
        log("  %-10s pins %s  points %d (max triangle edge %.3f)" % (
            nm, ", ".join("%s(%.3f, %.3f)" % (q["lab"], *q["xz"]) for q in pins), len(Q), emax))
    json.dump({"objects": meta, "hat": {"shell": len(ps), "brim": int(brim.sum()), "base": len(pb)}},
              open(os.path.join(NPY, "c7_meta.json"), "w"), indent=1)
    with open(os.path.join(WORK, "logs", "c7_export.txt"), "w") as fh:
        fh.write("\n".join(log.lines) + "\n")
    import subprocess
    r = subprocess.run([VENV_PY, "-I", SELF, "--sweep"], capture_output=True, text=True)
    print(r.stdout)
    if r.returncode != 0:
        print("SWEEP STAGE FAILED:\n" + r.stderr)


# ====================================================================== venv stage
def rigid(a0, b0, a1, b1):
    """2D rigid transform (R, t) taking a0 -> a1 and the direction a0->b0 onto a1->b1."""
    import numpy as np
    th = math.atan2(b1[1] - a1[1], b1[0] - a1[0]) - math.atan2(b0[1] - a0[1], b0[0] - a0[0])
    c, s = math.cos(th), math.sin(th)
    R = np.array([[c, -s], [s, c]])
    t = np.array(a1) - R @ np.array(a0)
    return R, t


def sweep():
    import numpy as np
    from scipy.spatial import cKDTree
    out = []

    def log(s=""):
        out.append(s)
        print(s, flush=True)

    meta = json.load(open(os.path.join(NPY, "c7_meta.json")))
    fr = {e["tag"]: e["frames"] for e in json.load(open(FRAMES))}
    frames = {1: fr["EndLegs"], 2: fr["MidLegs"]}
    frames[4] = [{k: [MIRROR_X - v[0], v[1]] for k, v in f.items()} for f in frames[1]]
    frames[3] = [{k: [MIRROR_X - v[0], v[1]] for k, v in f.items()} for f in frames[2]]
    npose = len(frames[1])
    log("C7 leg sweep: %d objects x %d poses against the hat shell and base (point clouds, cKDTree)" % (len(meta["objects"]), npose))
    log("frames %s; legs 3/4 = frames mirrored x -> %.2f - x; side A = same x-z motion" % (FRAMES, MIRROR_X))
    hat = {k: np.load(os.path.join(NPY, "c7_%s.npy" % k)) for k in ("shell", "brim", "base")}
    for k, v in hat.items():
        log("hat points %-5s %7d  bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
            k, len(v), v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), v[:, 2].min(), v[:, 2].max()))
    trees = {k: cKDTree(v) for k, v in hat.items()}

    # ---- guard: saved pose of each object from its pin centres
    log("")
    log("GUARD: saved pose j of each object from its pin-hole centres (limit %.2f mm)" % GUARD)
    worst_guard = 0.0
    stop = False
    for o in meta["objects"]:
        need = JOINTS[o["part"]]
        F = frames[o["leg"]]
        pins = o["pins"]
        best = (1e9, None, None)
        for j, f in enumerate(F):
            if o["part"] == "E":
                if sorted(q["lab"] for q in pins) != ["1", "4"]:
                    break
                res = max(math.dist(q["xz"], f[q["lab"]]) for q in pins)
                assign = {q["lab"]: q["xz"] for q in pins}
            else:
                if len(pins) != len(need):
                    break
                res, assign = 1e9, None
                for perm in itertools.permutations(need):
                    r = max(math.dist(q["xz"], f[k]) for q, k in zip(pins, perm))
                    if r < res:
                        res, assign = r, {k: q["xz"] for q, k in zip(pins, perm)}
            if res < best[0]:
                best = (res, j, assign)
        o["j"], o["guard"], o["assign"] = best[1], best[0], best[2]
        worst_guard = max(worst_guard, best[0])
        ok = best[0] <= GUARD
        log("  %-10s pins %d (need %d: %s)  saved pose j %s  residual %.4f  %s" % (
            o["name"], len(pins), len(need), ",".join(need), best[1], best[0], "ok" if ok else "GUARD FAIL"))
        if not ok:
            stop = True
    log("GUARD worst residual %.4f mm -> %s" % (worst_guard, "PASS" if not stop else "FAIL: sweep stopped"))
    summ = {"guard_worst": worst_guard}
    if stop:
        log("FAIL  placement guard                                              measured %.4f   limit <= %.2f" % (worst_guard, GUARD))
        finish(out, {"pass": False, **summ})
        return

    # ---- sweep
    log("")
    rows = []
    worst_third = 0.0
    worst_ident = 0.0
    for o in meta["objects"]:
        Q = np.load(os.path.join(NPY, "c7_%s.npy" % o["name"]))
        F = frames[o["leg"]]
        a, b = JOINTS[o["part"]][0], JOINTS[o["part"]][1]
        third = JOINTS[o["part"]][2] if len(JOINTS[o["part"]]) > 2 else None
        j = o["j"]
        xz = Q[:, [0, 2]]
        y = Q[:, 1]
        R, t = rigid(F[j][a], F[j][b], F[j][a], F[j][b])
        worst_ident = max(worst_ident, float(np.abs(xz @ R.T + t - xz).max()))
        best = {k: (np.inf, None, None, None) for k in trees}
        for i in range(npose):
            R, t = rigid(F[j][a], F[j][b], F[i][a], F[i][b])
            if third:
                p3 = R @ np.array(F[j][third]) + t
                worst_third = max(worst_third, float(np.hypot(*(p3 - np.array(F[i][third])))))
            m = xz @ R.T + t
            pts = np.column_stack([m[:, 0], y, m[:, 1]])
            for k, tr in trees.items():
                ub = best[k][0] if np.isfinite(best[k][0]) else np.inf
                d, idx = tr.query(pts, k=1, distance_upper_bound=ub, workers=-1)
                q = int(np.argmin(d))
                if d[q] < best[k][0]:
                    best[k] = (float(d[q]), i, pts[q].tolist(), hat[k][idx[q]].tolist())
        o["best"] = best
        rows.append(o)
        log("  %-10s j %3d  shell %.3f (pose %3d)  brim %.3f (pose %3d)  base %.3f (pose %3d)" % (
            o["name"], j, best["shell"][0], best["shell"][1], best["brim"][0], best["brim"][1], best["base"][0], best["base"][1]))
    log("")
    log("identity check (i = j): max point displacement %.2e mm" % worst_ident)
    log("third joint (B: 2, F: 4) carried by the 2-joint transform vs the frame, worst over all poses: %.4f mm" % worst_third)
    log("")

    def fmt(b):
        return "%.3f at pose %3d, leg point (%.2f, %.2f, %.2f), hat point (%.2f, %.2f, %.2f)" % (b[0], b[1], *b[2], *b[3])
    for k in ("shell", "base", "brim"):
        log("closest to the %s, per part type:" % k)
        for p in "BDFGE":
            o = min((r for r in rows if r["part"] == p), key=lambda r: r["best"][k][0])
            log("  %s  %-10s %s" % (p, o["name"], fmt(o["best"][k])))
        log("closest to the %s, per leg:" % k)
        for l in (1, 2, 3, 4):
            for s in "AB":
                o = min((r for r in rows if r["leg"] == l and r["side"] == s), key=lambda r: r["best"][k][0])
                log("  leg %d side %s  %-10s %s" % (l, s, o["name"], fmt(o["best"][k])))
    overall = {k: min(rows, key=lambda r: r["best"][k][0]) for k in trees}
    log("")
    mn = min(overall["shell"]["best"]["shell"][0], overall["base"]["best"]["base"][0])
    ok = mn >= 3.0
    log("%s  overall minimum leg-to-hat distance (shell and base)            measured %.3f (%s to the %s)   limit >= 3.0" % (
        "PASS" if ok else "FAIL", mn, overall["shell"]["name"] if overall["shell"]["best"]["shell"][0] <= overall["base"]["best"]["base"][0] else overall["base"]["name"],
        "shell" if overall["shell"]["best"]["shell"][0] <= overall["base"]["best"]["base"][0] else "base"))
    log("INFO  minimum to the shell   %s (%s)" % (fmt(overall["shell"]["best"]["shell"]), overall["shell"]["name"]))
    log("INFO  minimum to the base    %s (%s)" % (fmt(overall["base"]["best"]["base"]), overall["base"]["name"]))
    log("INFO  minimum to the brim    %s (%s)" % (fmt(overall["brim"]["best"]["brim"]), overall["brim"]["name"]))
    log("PASS  placement guard                                              measured %.4f   limit <= %.2f" % (worst_guard, GUARD))
    summ.update({"pass": ok and worst_guard <= GUARD, "min_shell": overall["shell"]["best"]["shell"][0],
                 "min_shell_part": overall["shell"]["name"], "min_shell_pose": overall["shell"]["best"]["shell"][1],
                 "min_base": overall["base"]["best"]["base"][0], "min_base_part": overall["base"]["name"],
                 "min_brim": overall["brim"]["best"]["brim"][0], "min_brim_part": overall["brim"]["name"],
                 "third_joint_worst": worst_third, "identity_worst": worst_ident})
    finish(out, summ)


def finish(lines, summ):
    with open(os.path.join(CHK, "C-c7.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    path = os.path.join(CHK, "C-summary.json")
    s = json.load(open(path)) if os.path.exists(path) else {}
    s["C7"] = summ
    json.dump(s, open(path, "w"), indent=1, sort_keys=True)
    print("wrote", os.path.join(CHK, "C-c7.txt"))


if "--sweep" in sys.argv:
    sweep()
else:
    export()
