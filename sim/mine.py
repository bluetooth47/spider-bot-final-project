"""mine.py: first pass at learned "never works" rules from evals.csv.

For each failure type and each feature (raw variables, derived D and G, and a few ratios),
find the one-sided threshold rule "feature > t" or "feature < t" that holds (predicts that
failure) for at least PREC of the logged designs it covers, with the largest support.
These are HINTS: the log is what the optimiser chose to try (it oversamples good regions),
and a design that jammed was never checked for the later rules.  The geometry pre-checks in
legcore.prechecks are the only guaranteed rules.

    .venv/bin/python mine.py [evals.csv] [--prec 0.99]
"""
import argparse
import csv
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E = 6.5


def load(path):
    rows = list(csv.DictReader(open(path)))
    V = ["p2z", "L", "beta0", "bendB", "B68", "phi0", "F79", "bendF", "Gfoot", "D", "G"]
    X = {k: np.array([float(r[k]) for r in rows]) for k in V}
    fails = [set(r["fails"].split("|")) - {""} for r in rows]
    return X, fails


def features(X):
    L, B68, F79, D, G, p2z = X["L"], X["B68"], X["F79"], X["D"], X["G"], X["p2z"]
    a28 = np.sqrt(np.maximum(L ** 2 + B68 ** 2 + 2 * L * B68 * np.cos(np.radians(X["bendB"])), 0))
    h49 = np.sqrt(np.maximum(L ** 2 + F79 ** 2 + 2 * L * F79 * np.cos(np.radians(X["bendF"])), 0))
    F = dict(X)
    F.update({
        "|bendB|": np.abs(X["bendB"]), "|bendF|": np.abs(X["bendF"]),
        "D/L": D / L, "G/L": G / L, "p2z/L": p2z / L, "B68/F79": B68 / F79,
        "G/(B68+F79)": G / (B68 + F79), "Gfoot/G": X["Gfoot"] / G,
        "(p2z+E)/(2L+D)": (p2z + E) / (2 * L + D), "D/(2L+|p2z-E|)": D / (2 * L + np.abs(p2z - E)),
        "|2-8|": a28, "|4-9|": h49, "G/(|2-8|+|4-9|)": G / (a28 + h49),
    })
    return F


def best_rule(v, y, prec, minsup):
    o = np.argsort(v); vs, ys = v[o], y[o].astype(int)
    n = len(v)
    best = None
    # "feature > t": suffixes
    suf_pos = np.cumsum(ys[::-1])[::-1]; suf_n = np.arange(n, 0, -1)
    ok = (suf_pos / suf_n >= prec) & (suf_n >= minsup)
    # threshold only between distinct values
    distinct = np.r_[True, vs[1:] > vs[:-1]]
    ok &= distinct
    if ok.any():
        i = np.argmax(np.where(ok, suf_n, -1))
        t = (vs[i] + vs[i - 1]) / 2 if i > 0 else vs[i] - 1e-9
        best = (">", t, int(suf_n[i]), float(suf_pos[i] / suf_n[i]))
    pre_pos = np.cumsum(ys); pre_n = np.arange(1, n + 1)
    distinct2 = np.r_[vs[:-1] < vs[1:], True]
    ok2 = (pre_pos / pre_n >= prec) & (pre_n >= minsup) & distinct2
    if ok2.any():
        i = np.argmax(np.where(ok2, pre_n, -1))
        t = (vs[i] + vs[i + 1]) / 2 if i + 1 < n else vs[i] + 1e-9
        if best is None or pre_n[i] > best[2]:
            best = ("<", t, int(pre_n[i]), float(pre_pos[i] / pre_n[i]))
    return best


def mine(path, prec=0.99, minfrac=0.01, top=4):
    X, fails = load(path)
    n = len(fails)
    pre = np.array([any(f.startswith("pre_") for f in s) for s in fails])
    targets = {
        "never turns fully (jam/flip/no close)": np.array([bool(s & {"jam", "flip", "noclose"}) for s in fails]),
        "joint 6 not a peak": np.array(["peak" in s for s in fails]),
        "sharp point (radius)": np.array(["radius" in s for s in fails]),
        "bars cross": np.array(["bars" in s for s in fails]),
        "angle 6-8-9 crosses straight": np.array(["angle689" in s for s in fails]),
    }
    F = features(X)
    out = []
    for tname, y in targets.items():
        # rules past the guaranteed pre-checks: drop rows those already reject; for the later
        # rules use only designs that turned fully (others were never checked for them)
        keep = ~pre
        if not tname.startswith("never"):
            keep &= ~targets["never turns fully (jam/flip/no close)"]
        if keep.sum() < 50:
            continue
        minsup = max(20, int(minfrac * keep.sum()))
        rules = []
        for fname, v in F.items():
            r = best_rule(v[keep], y[keep], prec, minsup)
            if r:
                rules.append(dict(rule=f"{fname} {r[0]} {r[1]:.3g}", failure=tname, support=r[2],
                                  held=round(r[3], 4), counter_examples=int(round(r[2] * (1 - r[3]))),
                                  base_rate=round(float(y[keep].mean()), 3), rows=int(keep.sum())))
        rules.sort(key=lambda d: -d["support"])
        out += rules[:top]
    return dict(rows=n, precheck_rejected=int(pre.sum()), rules=out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?", default=os.path.join(HERE, "evals.csv"))
    ap.add_argument("--prec", type=float, default=0.99)
    a = ap.parse_args()
    res = mine(a.csv, a.prec)
    print(f"{res['rows']} logged designs, {res['precheck_rejected']} rejected by the geometry pre-checks")
    print(f"{'rule':34s} {'predicts':38s} {'support':>8s} {'held':>6s} {'counter':>8s} {'base':>6s}")
    for r in res["rules"]:
        print(f"{r['rule']:34s} {r['failure']:38s} {r['support']:8d} {r['held']:6.3f} {r['counter_examples']:8d} {r['base_rate']:6.3f}")
    with open(os.path.join(HERE, "never-works-hints.json"), "w") as fh:
        json.dump(res, fh, indent=1)
