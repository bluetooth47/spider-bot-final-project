# Pass rates before/after the new rules, and a breakdown of the two allrules rules.  usage: report3.py
import numpy as np, sys
exec(open("/home/null/Projects/spider-bot/sim/rules3/mine3.py").read().split("if __name__")[0])
HARD = {  # label -> conditions under which that label never holds (all passed mining + holdout)
 "round": ["p2z + s28 < Gfoot", "B26 + F79 < F47 AND F47/F79 > 3", "B26 + F79 < B68 AND B26 + F79 < F47",
           "p2z + s28 < B68 + G AND B26 + F79 < F47", "p2z + s28 < B68 + G AND p2z + F79 < F47",
           "B26 + gmax < G AND B26 + s49 < B68 + F47", "p2z + F79 < F47 AND p2z + gmax < G", "D/p2z > 3 AND p2z + gmax < G"],
 "peak": ["G/p2z > 3", "D + F47 < E + gmax AND D + F47 < E + s28", "D + F47 < s28 AND D + F47 < G + E",
          "D + F47 < E + gmax AND D + F47 < G + E", "D + F47 < s28 AND D + gmin < B26", "|bendB| < 40 AND B68 + D < B26",
          "D + F47 < E + gmax AND |bendB| < 40", "D + F47 < E + gmax AND B26/D > 2", "D + F47 < G + E AND |bendB| < 40",
          "D + F47 < G + E AND D + F47 < Gfoot", "|bendB| < 40 AND s28/gmax > 2", "|bendB| < 40 AND G/gmin > 3",
          "D + F47 < E + s28 AND B68 + gmin < F79", "p2z + gmax < B26 AND B68 + D < B26"],
 "allrules": ["B26 + gmax < F47 + G", "D + gmax < F47 + G", "D + s28 < F47 + G", "B26 + D < F79 + G",
              "D + E < G", "B26 + gmin < G + E", "B26 + gmax < B68 + F47"],
}
def m_of(F, s, N):
    m = np.ones(N, bool)
    for p in s.split(" AND "): m &= F[p]
    return m
for name, pat in [("mining", "/tmp/rules3_[0-9].csv"), ("holdout", "/tmp/rules3hold_*.csv")]:
    d, fid = load(pat); N = len(d); F = features(d)
    out = {lab: np.zeros(N, bool) for lab in HARD}
    for lab, rs in HARD.items():
        for r in rs: out[lab] |= m_of(F, r, N)
    tu = d["turns"] == 1
    for lab in HARD:   # sanity: how many rows a rule set removes, and how many of its label it would wrongly remove
        y = d[lab].astype(bool) & (tu if lab != "allrules" else True)
        print(f"{name}: {lab:8s} rules remove {out[lab].sum():6d} rows, wrongly {int((out[lab] & y).sum())} with {lab}")
    keep_all = ~(out["round"] | out["peak"] | out["allrules"])
    for tag, k in [("rules 1-6", np.ones(N, bool)), ("+ allrules set", ~out["allrules"]), ("+ all new", keep_all)]:
        print(f"{name}: {tag:16s} n={k.sum():6d} assemble {100*d['assembles'][k].mean():5.1f}%  turn {100*d['turns'][k].mean():5.1f}%  "
              f"allrules {int(d['allrules'][k].sum())} ({100*d['allrules'][k].mean():.3f}%)")
    for r in HARD["allrules"]:
        m = m_of(F, r, N) & tu
        print(f"{name}: inside '{r}' among turning legs (n={m.sum()}): " + "  ".join(
            f"{lab} {100*d[lab][m].mean():.1f}% (vs {100*d[lab][tu].mean():.1f}%)" for lab in ["clean", "peak", "ang689", "round", "lift10"]))
