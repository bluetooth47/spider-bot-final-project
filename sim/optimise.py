"""optimise.py: search the leg linkage for the foot path in target.json.

    .venv/bin/python optimise.py            # default run, about 7-9 minutes on 8 cores
    .venv/bin/python optimise.py --quick    # about 1 minute
    options: --target FILE  --out DIR  --top K  --seed S

Steps
 1. seeds: the feasible presets in presets-*.json (every assembly branch, converted to the
    angle variables) plus flat5-style constructive samples, screened by score;
 2. benchmark at equal evaluation budgets: a simple baseline (multi-scale simultaneous
    perturbation of the best designs found) against scipy differential_evolution, several
    seeds each, all in parallel (one process per run, each evaluating whole batches in numpy);
 3. (default mode) more runs of the method that won the benchmark;
 4. local polish of the best distinct designs on a finer sweep (feasible steps only);
 5. re-check at 720 frames, then write results.json, presets.js and evals.csv.

Both searches use two stages: "primary" (duty, stride and lift, the rest at a tenth weight)
for the first 60 % of a run, then "full" (every term as written in target.json).
"""
import argparse
import csv
import glob
import json
import math
import multiprocessing as mp
import os
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from scipy.optimize import differential_evolution

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import legcore as lc  # noqa: E402

LO, HI = lc.BOUNDS[:, 0], lc.BOUNDS[:, 1]
WIDTH = HI - LO
ANGLE = np.array([v in ("beta0", "bendB", "phi0", "bendF") for v in lc.VARS])
STAGE_A_SHARE = 0.6
LOG_COLS = ["method", "seed", "stage"] + lc.VARS + ["D", "G", "first_fail", "fails", "violation", "score_full"]


# ------------------------------------------------------------------ helpers
def clip(X):
    X = np.array(X, float)
    # angles wrap rather than pile up on the bound
    X[..., ANGLE] = (X[..., ANGLE] + 180.0) % 360.0 - 180.0
    X = np.clip(X, LO, HI)
    pinned = WIDTH < 0.01                       # p2z: exactly 25, not anywhere in 24.999-25.001
    X[..., pinned] = ((LO + HI) / 2)[pinned]
    return X


FREE = WIDTH > 0.01          # a variable pinned by its bounds (p2z = 25) is left out of distances


def vdist(a, b):
    d = np.abs(a - b)
    d = np.where(ANGLE, np.minimum(d, 360 - d), d)
    return np.sqrt(((d[..., FREE] / WIDTH[FREE]) ** 2).mean(-1))


def p2z_fixed():
    return float((LO[0] + HI[0]) / 2) if WIDTH[0] < 0.01 else None


def designs_from_settings(S):
    """Length-based settings -> design vectors on every assembly branch at horn 0.  If joint 2
    is pinned (p2z = 25) the bars keep their lengths and joint 2 is moved there first."""
    if not S:
        return np.zeros((0, len(lc.VARS)))
    pz = p2z_fixed()
    S = [dict(s, p2z=pz if pz is not None else s["p2z"], F47=s["B26"]) for s in S]
    br = lc.assemblies(lc.consts_from_settings(S))
    X = [lc.X_from_settings(s, b, f) for s, lst in zip(S, br) for b, f in lst]
    X = [x for x in X if np.all(x >= LO - 1e-9) and np.all(x <= HI + 1e-9)]
    return np.array(X).reshape(-1, len(lc.VARS))


def previous_designs(path):
    """Designs from an earlier results.json, re-scored later under the current target: each as
    written (if still inside the bounds), with the same bars re-assembled at the pinned joint 2,
    and with the same angles at horn 0 clipped into the bounds."""
    try:
        old = json.load(open(path)).get("results", [])
    except Exception:
        return np.zeros((0, len(lc.VARS)))
    X = []
    for r in old:
        x = np.array(r.get("x", []), float)
        if x.shape == (len(lc.VARS),):
            if np.all(x >= LO - 1e-9) and np.all(x <= HI + 1e-9):
                X.append(x)
            X.append(clip(x))
    S = [dict(r["settings"]) for r in old if "settings" in r]
    Y = designs_from_settings(S)
    return np.vstack([np.array(X).reshape(-1, len(lc.VARS)), Y])


def fails_text(bits):
    return "|".join(r for r in lc.RULES if int(bits) & lc.RULE_BIT[r])


def preset_designs():
    """Every assembly branch of every preset file, as angle-variable design vectors (joint 2
    moved to the pinned p2z with the bars kept, so old presets still seed the search)."""
    S = []
    for fn in sorted(glob.glob(os.path.join(HERE, "presets-*.json"))):
        try:
            data = json.load(open(fn))
        except Exception:
            continue
        for p in data:
            st = dict(p.get("settings", p))
            if "B26" not in st:
                continue
            st.setdefault("bendF", 0.0); st.setdefault("bendG", 0.0)
            S.append(st)
    return designs_from_settings(S), None


def constructive(rng, n):
    """flat5.construct-style samples (knee-peak friendly ranges) mixed with uniform ones."""
    k = n // 2
    A = np.column_stack([rng.uniform(14, 34, k), rng.uniform(10, 32, k), rng.uniform(15, 80, k),
                         rng.uniform(-140, -40, k), rng.uniform(6, 30, k), rng.uniform(-30, 110, k),
                         rng.uniform(5, 28, k), rng.uniform(-90, 90, k), rng.uniform(25, 55, k)])
    B = LO + rng.random((n - k, len(lc.VARS))) * WIDTH
    return clip(np.vstack([A, B]))


class Evaluator:
    """Counts evaluations, keeps the feasible archive, history and a sampled CSV log."""

    def __init__(self, method, seed, target, N, log_path, log_rate, budget):
        self.method, self.seed, self.target, self.N = method, seed, target, N
        self.n = 0; self.budget = budget          # a hard cap: never more than this many
        self.cache = None                          # (X, f, stage) already evaluated, used once
        self.best_full = np.inf; self.history = []
        self.archive_X, self.archive_f = [], []
        self.first_feasible = None
        self.rng = np.random.default_rng(seed + 991)
        self.log_rate = log_rate
        self.fh = open(log_path, "w", newline="") if log_path else None
        self.w = csv.writer(self.fh) if self.fh else None
        if self.w:
            self.w.writerow(LOG_COLS)

    def __call__(self, X, stage):
        X = np.atleast_2d(X)
        if self.cache is not None:
            cX, cf, cs = self.cache
            self.cache = None
            if cs == stage and cX.shape == X.shape and np.allclose(cX, X, atol=1e-9):
                return cf.copy()                   # DE re-submitting its initial population
        full = np.full(len(X), np.inf)             # rows past the budget: never selected
        take = max(0, min(len(X), self.budget - self.n))
        if take == 0:
            return full
        X = clip(X[:take])
        o = lc.evaluate(X, N=self.N, target=self.target, stage=stage)
        self.n += len(X)
        feas = o["feasible"]
        if feas.any():
            if self.first_feasible is None:
                self.first_feasible = self.n
            self.archive_X.append(X[feas]); self.archive_f.append(o["score_full"][feas])
            self.best_full = min(self.best_full, float(np.min(o["score_full"][feas])))
        self.history.append((self.n, self.best_full))
        if self.w:
            keep = feas | (self.rng.random(len(X)) < self.log_rate)
            for i in np.nonzero(keep)[0]:
                self.w.writerow([self.method, self.seed, stage] + [f"{v:.4g}" for v in X[i]]
                                + [f"{o['D'][i]:.4g}", f"{o['G'][i]:.4g}", o["first_fail"][i],
                                   fails_text(o["fails"][i]), f"{o['violation'][i]:.4g}",
                                   "" if np.isnan(o["score_full"][i]) else f"{o['score_full'][i]:.4g}"])
        full[:take] = o["f"]
        return full

    def archive(self, k=200):
        if not self.archive_X:
            return np.zeros((0, len(lc.VARS))), np.zeros(0)
        X = np.vstack(self.archive_X); f = np.concatenate(self.archive_f)
        o = np.argsort(f)
        return pick_distinct(X[o], f[o], k, 0.02)

    def close(self):
        if self.fh:
            self.fh.close()


def pick_distinct(X, f, k, sep):
    keep = []
    for i in range(len(X)):
        if all(vdist(X[i], X[j]) > sep for j in keep):
            keep.append(i)
            if len(keep) >= k:
                break
    return X[keep], f[keep]


def initial_pool(ev, rng, n_screen, n_keep, stage):
    """Presets plus screened constructive samples: the same start for every method."""
    Xp, _ = preset_designs()
    Xc = constructive(rng, n_screen)
    X = np.vstack([Xp, Xc]) if len(Xp) else Xc
    f = np.concatenate([ev(X[i:i + 2000], stage) for i in range(0, len(X), 2000)])
    o = np.argsort(f)
    return X[o[:n_keep]], f[o[:n_keep]]


# ------------------------------------------------------------------ the two searches
def run_baseline(ev, X0, f0, budget, rng, stage, mu=24, lam=192):
    """(mu + lambda) search: every child perturbs ALL variables of a good parent at once, with
    a step size drawn from four scales (20 %, 5 %, 1.5 %, 0.4 % of each range)."""
    scales = np.array([0.2, 0.05, 0.015, 0.004])
    X, f = X0[:mu].copy(), f0[:mu].copy()
    start = ev.n
    while ev.n - start < budget and ev.n < ev.budget:
        ranks = (len(X) * rng.random(lam) ** 2).astype(int)      # biased towards the best
        par = X[ranks]
        sig = scales[rng.integers(0, len(scales), lam)][:, None] * WIDTH
        mask = rng.random((lam, X.shape[1])) < rng.uniform(0.3, 1.0, (lam, 1))
        mask[np.arange(lam), rng.integers(0, X.shape[1], lam)] = True
        C = clip(par + mask * rng.normal(0, 1, par.shape) * sig)
        C = C[:max(1, budget - (ev.n - start))]       # last batch trimmed to the exact share
        fc = ev(C, stage)
        X = np.vstack([X, C]); f = np.concatenate([f, fc])
        o = np.argsort(f)[:mu]
        X, f = X[o], f[o]
    return X, f


def run_de(ev, X0, f0, budget, seed, stage, popsize=192):
    """scipy differential_evolution on the scalar Deb ranking (feasible score < 1e4 <
    1e4 + summed violation).  scipy's own constraints= compares infeasible constraint vectors
    componentwise, which cannot express a summed violation, so the ranking lives in f."""
    pop = X0[:popsize]
    if len(pop) < popsize:
        rng = np.random.default_rng(seed)
        pop = np.vstack([pop, LO + rng.random((popsize - len(pop), len(lc.VARS))) * WIDTH])
    maxiter = max(1, int(math.ceil(budget / popsize)))   # the Evaluator's cap stops it exactly
    if len(f0) >= popsize and np.all(np.isfinite(f0[:popsize])):
        ev.cache = (pop.copy(), np.asarray(f0[:popsize], float).copy(), stage)
    r = differential_evolution(lambda xt: ev(xt.T, stage), lc.BOUNDS, vectorized=True,
                               updating="deferred", init=pop, maxiter=maxiter, tol=0, atol=0,
                               mutation=(0.5, 1.0), recombination=0.8, strategy="best1bin",
                               polish=False, seed=seed)
    return r.population, r.population_energies


def run_one(task):
    method, seed, budget, N, target, n_screen, logdir, log_rate = task
    t0 = time.time()
    rng = np.random.default_rng(seed)
    ev = Evaluator(method, seed, target, N, os.path.join(logdir, f"evals_{method}_{seed}.csv"),
                   log_rate, budget)
    n_init = min(n_screen, budget // 4)
    X0, f0 = initial_pool(ev, rng, n_init, 192, "primary")
    rest = budget - ev.n
    bA = int(rest * STAGE_A_SHARE)
    if method == "de":
        start = ev.n
        X, f = run_de(ev, X0, f0, bA, seed, "primary")
        o = np.argsort(f)                          # stage-A energies; scipy rescores under "full"
        run_de(ev, X[o], np.full(len(X), np.nan), budget - ev.n, seed + 1, "full")
    else:
        X, f = run_baseline(ev, X0, f0, bA, rng, "primary")
        f = ev(X, "full")
        run_baseline(ev, X, f, budget - ev.n, rng, "full")
    ev.close()
    AX, Af = ev.archive()
    return dict(method=method, seed=seed, evals=ev.n, best=ev.best_full, first_feasible=ev.first_feasible,
                history=ev.history[::max(1, len(ev.history) // 60)] + ev.history[-1:],
                archive_X=AX, archive_f=Af, seconds=time.time() - t0)


def polish_one(task):
    """Local polish on a finer sweep: small simultaneous steps, only feasible steps kept."""
    x0, seed, budget, N, target = task
    rng = np.random.default_rng(seed)
    o = lc.evaluate(x0[None], N=N, target=target, stage="full")
    if not o["feasible"][0]:
        return x0, np.inf, 0, np.inf
    best, fb, n = x0.copy(), float(o["score_full"][0]), 1
    f_start = fb
    scales = np.array([0.01, 0.003, 0.001, 0.0003])
    lam = 48
    while n < budget and fb > 0:
        sig = scales[rng.integers(0, len(scales), lam)][:, None] * WIDTH
        mask = rng.random((lam, len(best))) < 0.5
        C = clip(best + mask * rng.normal(0, 1, (lam, len(best))) * sig)
        oc = lc.evaluate(C, N=N, target=target, stage="full")
        n += lam
        ok = oc["feasible"]
        if ok.any():
            i = np.nonzero(ok)[0][np.argmin(oc["score_full"][ok])]
            if oc["score_full"][i] < fb:
                best, fb = C[i].copy(), float(oc["score_full"][i])
    return best, fb, n, f_start


# ------------------------------------------------------------------ output
def describe(x, target, N=720):
    x = clip(x)
    o = lc.evaluate(x[None], N=N, target=target, stage="full")
    s, b0, f0 = lc.settings_from_X(x)
    keys = ["stride", "stride_all", "touchdown", "duty", "lift", "reach", "contacts", "tilt_deg", "residual", "speed_cv",
            "speed_wrong_sign", "m_peak", "m_angle689", "m_bars", "n_loop_cross", "r_min", "detmin"]
    m = {k: (None if np.isnan(o[k][0]) else round(float(o[k][0]), 3)) for k in keys}
    m["score"] = None if np.isnan(o["score_full"][0]) else round(float(o["score_full"][0]), 4)
    m["feasible"] = bool(o["feasible"][0]); m["fails"] = fails_text(o["fails"][0])
    dirv = 1 if np.isnan(o["dir"][0]) else int(o["dir"][0])
    return dict(settings=s, beta0=round(b0, 6), phi0=round(f0, 6), dir=dirv, metrics=m,
                x=[round(float(v), 5) for v in x])


def write_outputs(results, outdir, meta):
    with open(os.path.join(outdir, "results.json"), "w") as fh:
        json.dump(dict(meta=meta, results=results), fh, indent=1)
    js = [dict(name=r["name"], metrics=r["metrics"], settings=r["settings"], beta0=r["beta0"],
               phi0=r["phi0"], dir=r["dir"]) for r in results]
    with open(os.path.join(outdir, "presets.js"), "w") as fh:
        fh.write("// Written by optimise.py " + time.strftime("%Y-%m-%d %H:%M") + ". Loaded by leg-sim.html.\n")
        fh.write("// beta0/phi0: bar B and F angles at horn 0 (radians), the simulator picks the nearest\n")
        fh.write("// assembly; dir: +1 anticlockwise, -1 clockwise (the way the stance pushes backwards).\n")
        fh.write("window.LEG_PRESETS = " + json.dumps(js, indent=1) + ";\n")


def merge_logs(logdir, outpath, cap=300_000):
    files = sorted(glob.glob(os.path.join(logdir, "evals_*.csv")))
    rows = 0
    with open(outpath, "w", newline="") as out:
        w = csv.writer(out); w.writerow(LOG_COLS)
        for fn in files:
            with open(fn) as fh:
                r = csv.reader(fh); next(r, None)
                for row in r:
                    if rows >= cap:
                        break
                    w.writerow(row); rows += 1
    for fn in files:                    # the merged file replaces the per-run logs
        os.remove(fn)
    try:
        os.rmdir(logdir)
    except OSError:
        pass
    return rows


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--target", default=os.path.join(HERE, "target.json"))
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    target = lc.load_target(a.target)
    t0 = time.time()
    prev = previous_designs(os.path.join(a.out, "results.json"))   # read before it is overwritten
    print(f"{len(prev)} designs from the previous results.json join the final check", flush=True)
    if a.quick:
        cfg = dict(N=90, bench_budget=16_000, bench_seeds=4, main_runs=0, main_budget=0,
                   n_screen=3000, polish_k=4, polish_budget=960, polish_N=240, log_rate=0.5)
    else:
        # sized for ~1500 evaluations/s sustained (8 processes on the i7-1185G7 throttle hard;
        # 4 processes give the same total as 8, measured ~3900/s cool)
        cfg = dict(N=120, bench_budget=36_000, bench_seeds=4, main_runs=8, main_budget=40_000,
                   n_screen=8000, polish_k=8, polish_budget=2400, polish_N=360, log_rate=0.2)
    logdir = os.path.join(a.out, "logs"); os.makedirs(logdir, exist_ok=True)
    for fn in glob.glob(os.path.join(logdir, "evals_*.csv")):
        os.remove(fn)
    ctx = mp.get_context("fork")
    print(f"mode {'quick' if a.quick else 'default'}: {cfg}", flush=True)

    # 2. benchmark baseline vs DE at equal budgets
    tasks = [(m, a.seed + 100 * i, cfg["bench_budget"], cfg["N"], target, cfg["n_screen"], logdir,
              cfg["log_rate"]) for i in range(cfg["bench_seeds"]) for m in ("baseline", "de")]
    with ctx.Pool(min(8, len(tasks))) as pool:
        bench = pool.map(run_one, tasks)
    summary = {}
    for m in ("baseline", "de"):
        rs = [r for r in bench if r["method"] == m]
        bests = [r["best"] for r in rs]
        summary[m] = dict(evals_requested=cfg["bench_budget"], evals_actual=[r["evals"] for r in rs], runs=len(rs),
                          best=[None if not np.isfinite(b) else round(b, 4) for b in bests],
                          median=None if not np.isfinite(np.median(bests)) else round(float(np.median(bests)), 4),
                          feasible_runs=int(sum(np.isfinite(bests))),
                          first_feasible_eval=[r["first_feasible"] for r in rs],
                          seconds=[round(r["seconds"], 1) for r in rs],
                          evals_per_s=round(sum(r["evals"] for r in rs) / max(1e-9, sum(r["seconds"] for r in rs)), 0))
    print("benchmark:", json.dumps(summary, indent=1), flush=True)
    med = {m: (summary[m]["median"] if summary[m]["median"] is not None else np.inf) for m in summary}
    winner = "de" if med["de"] <= med["baseline"] else "baseline"
    allruns = list(bench)

    # 3. more runs of the winner
    if cfg["main_runs"]:
        tasks = [(winner, a.seed + 1000 + 37 * i, cfg["main_budget"], cfg["N"], target, cfg["n_screen"],
                  logdir, cfg["log_rate"]) for i in range(cfg["main_runs"])]
        with ctx.Pool(8) as pool:
            main_r = pool.map(run_one, tasks)
        allruns += main_r
        print("main runs best:", [round(r["best"], 4) for r in main_r], flush=True)

    # 4. polish the best distinct designs
    AX = np.vstack([r["archive_X"] for r in allruns if len(r["archive_X"])] or [np.zeros((0, 9))])
    Af = np.concatenate([r["archive_f"] for r in allruns if len(r["archive_f"])] or [np.zeros(0)])
    if not len(AX) and len(prev):
        AX, Af = prev[:1], np.zeros(1)            # let the previous designs still be checked
    if not len(AX):
        print("NO FEASIBLE DESIGN FOUND. The log in evals.csv says which rules fail first.")
        rows = merge_logs(logdir, os.path.join(a.out, "evals.csv"))
        write_outputs([], a.out, dict(cfg=cfg, benchmark=summary, winner=winner, feasible=0, logged=rows))
        return
    o = np.argsort(Af)
    PX, Pf = pick_distinct(AX[o], Af[o], max(cfg["polish_k"], a.top), 0.06)
    tasks = [(PX[i], a.seed + 7 * i, cfg["polish_budget"], cfg["polish_N"], target) for i in range(min(len(PX), cfg["polish_k"]))]
    with ctx.Pool(min(8, len(tasks))) as pool:
        pol = pool.map(polish_one, tasks)
    # candidates: every polished child AND its parent, then further down the distinct archive,
    # so a design that verifies is never thrown away because its child did not
    more, _ = pick_distinct(AX[o], Af[o], max(60, len(PX)), 0.03)
    cands = [p[0] for p in pol if np.isfinite(p[1])] + list(PX) + list(more) + list(prev)
    # before/after both scored on the polish sweep (polish_N frames); inf = infeasible there
    polish_report = [dict(search_score=round(float(Pf[i]), 4), before=round(float(pol[i][3]), 4),
                          after=round(float(pol[i][1]), 4), evals=pol[i][2]) for i in range(len(pol))]
    print("polish:", polish_report, flush=True)

    # 5. confirm at 720 frames (one batch), keep the best distinct ones, and write
    CX = clip(np.array(cands))
    ov = lc.evaluate(CX, N=720, target=target, stage="full")
    ok = np.nonzero(ov["feasible"])[0]
    ok = ok[np.argsort(ov["score_full"][ok])]
    chosen = []
    for i in ok:
        if all(vdist(CX[i], CX[j]) > 0.01 for j in chosen):
            chosen.append(i)
        if len(chosen) >= a.top:
            break
    print(f"720-frame check: {len(ok)} of {len(CX)} candidates pass", flush=True)
    results = [describe(CX[i], target, 720) for i in chosen]
    results.sort(key=lambda r: r["metrics"]["score"])
    results = results[:a.top]
    for i, r in enumerate(results):
        m = r["metrics"]
        r["name"] = (f"opt {i + 1}: stride in band {m['stride']:.0f}, lift {m['lift']:.0f}, "
                     f"touchdown {m['touchdown']:.1f}, duty {m['duty']:.2f}, reach {m['reach']:.0f} (score {m['score']:.2f})")
    rows = merge_logs(logdir, os.path.join(a.out, "evals.csv"))
    try:
        import mine
        hints = mine.mine(os.path.join(a.out, "evals.csv"))
        with open(os.path.join(a.out, "never-works-hints.json"), "w") as fh:
            json.dump(hints, fh, indent=1)
        hints = hints["rules"]
    except Exception as exc:                      # hints are optional
        hints = f"mining failed: {exc}"
    meta = dict(mode="quick" if a.quick else "default", cfg=cfg, benchmark=summary, winner=winner,
                polish=polish_report, verified_candidates=dict(checked=len(CX), passed=int(len(ok))), total_evals=int(sum(r["evals"] for r in allruns)),
                logged_rows=rows, never_works_hints=hints, seconds=round(time.time() - t0, 1), target=target,
                written=time.strftime("%Y-%m-%d %H:%M"))
    write_outputs(results, a.out, meta)
    print(f"{len(results)} designs written to results.json / presets.js; {meta['total_evals']} evaluations,"
          f" {rows} logged rows, {meta['seconds']} s", flush=True)
    for r in results[:3]:
        print(r["name"], json.dumps(r["settings"]))


if __name__ == "__main__":
    main()
