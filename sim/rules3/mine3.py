# Round-3 miner.  usage: mine3.py mine GLOB OUT.json   |   mine3.py check RULES.json GLOB
import numpy as np, glob, itertools, json, sys

def load(pat):
    rows = []; fid = []
    for i, f in enumerate(sorted(glob.glob(pat))):
        x = np.genfromtxt(f, delimiter=",", names=True); rows.append(x); fid += [i] * len(x)
    return np.concatenate(rows), np.array(fid)

def features(d):
    N = len(d)
    L = {k: d[k] for k in ["p2z", "B26", "B68", "D", "F47", "F79", "G", "Gfoot"]}; L["E"] = np.full(N, 6.5)
    L["s28"] = np.sqrt(d["B26"]**2 + d["B68"]**2 + 2*d["B26"]*d["B68"]*np.cos(np.radians(d["bendB"])))
    L["s49"] = np.sqrt(d["F47"]**2 + d["F79"]**2 + 2*d["F47"]*d["F79"]*np.cos(np.radians(d["bendF"])))
    L["gmax"] = d["p2z"] + 6.5; L["gmin"] = d["p2z"] - 6.5
    names = list(L); F = {}
    for a, b in itertools.permutations(names, 2):
        F[f"{a} < {b}"] = L[a] < L[b]
        if a != "E" and b != "E" or True:
            for t in (0.33, 0.5, 0.67, 1.5, 2, 3):
                F[f"{a}/{b} > {t}"] = L[a] > t * L[b]
    for a, b in itertools.combinations(names, 2):
        for c in names:
            if c not in (a, b): F[f"{a} + {b} < {c}"] = L[a] + L[b] < L[c]
    for (a, b), (c, e) in itertools.combinations(list(itertools.combinations(names, 2)), 2):
        if len({a, b, c, e}) == 4: F[f"{a} + {b} < {c} + {e}"] = L[a] + L[b] < L[c] + L[e]
    bB, bF = d["bendB"], d["bendF"]
    for t in (10, 20, 40, 60, 90):
        F[f"|bendB| < {t}"] = np.abs(bB) < t; F[f"|bendF| < {t}"] = np.abs(bF) < t
        F[f"|bendB| > {t}"] = np.abs(bB) > t; F[f"|bendF| > {t}"] = np.abs(bF) > t
    for t in (-90, -60, -30, 0, 30, 60, 90):
        F[f"bendB > {t}"] = bB > t; F[f"bendB < {t}"] = bB < t
        F[f"bendF > {t}"] = bF > t; F[f"bendF < {t}"] = bF < t
    F["bendB,bendF same sign"] = np.sign(bB) == np.sign(bF)
    F["bendB,bendF opposite sign"] = np.sign(bB) != np.sign(bF)
    for t in (30, 60, 90):
        F[f"bendB - bendF > {t}"] = bB - bF > t; F[f"bendF - bendB > {t}"] = bF - bB > t
        F[f"|bendB + bendF| > {t}"] = np.abs(bB + bF) > t
    return F

def tasks(d):
    N = len(d); one = np.ones(N, bool); asm = d["assembles"] == 1; tu = d["turns"] == 1
    return [("assembles", one, d["assembles"]), ("turns|assembled", asm, d["turns"]),
            ("clean|turns", tu, d["clean"]), ("round|turns", tu, d["round"]), ("ang689|turns", tu, d["ang689"]),
            ("peak|turns,|bendB|>=20", tu & (np.abs(d["bendB"]) >= 20), d["peak"]), ("lift10|turns", tu, d["lift10"]), ("allrules", one, d["allrules"])]

def stats(m, pop, y, fid, nb):
    mm = m & pop; n = int(mm.sum()); k = int(y[mm].sum())
    per = []
    for i in range(nb):
        b = mm & (fid == i); nn = int(b.sum())
        per.append((nn, int(y[b].sum())))
    return n, k, per

def is_rule(n, k, per, base, minn=200):
    if base < 0.005:   # allrules: 0.5% is above the base rate, so demand zero good legs and >= 8 expected
        return n >= minn and k == 0 and base * n >= 8
    # 0 exceptions or under 0.5%; >=200 support; every batch under 0.5% (=> 0 when a batch is small);
    # and the zero must be meaningful: expected count under the base rate at least 5.
    if n < minn or k > 0.005 * n or base * n < 5: return False
    return all(kk <= 0.005 * nn for nn, kk in per)

def mine(pat, out):
    d, fid = load(pat); nb = fid.max() + 1; F = features(d); names = list(F)
    print("N", len(d), "features", len(F), "assemble %.1f%%" % (100*d["assembles"].mean()),
          "turn %.1f%%" % (100*d["turns"].mean()), "allrules", int(d["allrules"].sum()))
    R = {}
    for nm, pop, y in tasks(d):
        y = y.astype(bool); base = y[pop].mean(); cand = []; rules = []
        for k_ in names:
            n, k, per = stats(F[k_], pop, y, fid, nb)
            if n < 200: continue
            cand.append((k / n, -n, k_, k, per))
            if is_rule(n, k, per, base): rules.append((n, k_, k, per))
        # two-condition conjunctions among the 60 lowest-rate candidates that are not already rules
        cand.sort(); top = [c[2] for c in cand if not is_rule(-c[1], c[3], c[4], base)][:60]
        for a, b in itertools.combinations(top, 2):
            n, k, per = stats(F[a] & F[b], pop, y, fid, nb)
            if is_rule(n, k, per, base): rules.append((n, f"{a} AND {b}", k, per))
        # greedy de-duplication by coverage
        rules.sort(key=lambda r: (" AND " in r[1], -r[0])); covered = np.zeros(len(d), bool); kept = []
        def mask(s):
            m = np.ones(len(d), bool)
            for p in s.split(" AND "): m &= F[p]
            return m & pop
        for n, s, k, per in rules:
            m = mask(s); new = int((m & ~covered).sum())
            if new >= max(100, 0.2 * n):
                kept.append(dict(rule=s, n=n, exceptions=k, new=new, worst=max((kk/nn if nn else 0) for nn, kk in per)))
                covered |= m
            if len(kept) >= 25: break
        tend = [dict(rule=c[2], n=-c[1], rate=c[0], base=base) for c in cand
                if c[0] < min(0.03, base / 3) and -c[1] >= 500 and not is_rule(-c[1], c[3], c[4], base)][:25]
        print(f"\n== {nm}: base {base*100:.2f}% of {int(pop.sum())}; {len(rules)} rule hits, kept {len(kept)}")
        for r in kept: print(f"  RULE n={r['n']:6d} exc={r['exceptions']:3d} new={r['new']:6d}  {r['rule']}")
        for t in tend[:12]: print(f"  tend n={t['n']:6d} {t['rate']*100:5.2f}%  {t['rule']}")
        if nm == "allrules":
            print('  union of kept rules rules out %.1f%% of all rows' % (100 * covered.mean()))
            enr = sorted(((y[F[k_]].mean(), int(F[k_].sum()), k_) for k_ in names if F[k_].sum() >= 2000), reverse=True)[:15]
            print("  enrichment for allrules:")
            for r_, n_, k_ in enr: print(f"    {r_*100:5.2f}% n={n_}  {k_}")
        R[nm] = dict(base=base, rules=kept, tendencies=tend)
    json.dump(R, open(out, "w"), indent=1)

def check(rf, pat):
    d, fid = load(pat); F = features(d); R = json.load(open(rf))
    print("holdout N", len(d), "assemble %.1f%%" % (100*d["assembles"].mean()), "turn %.1f%%" % (100*d["turns"].mean()), "allrules", int(d["allrules"].sum()))
    T = {nm: (pop, y.astype(bool)) for nm, pop, y in tasks(d)}
    for nm, v in R.items():
        pop, y = T[nm]
        for r in v["rules"]:
            m = np.ones(len(d), bool)
            for p in r["rule"].split(" AND "): m &= F[p]
            m &= pop; n = int(m.sum()); k = int(y[m].sum())
            r["hold_n"] = n; r["hold_exc"] = k; r["hold_ok"] = bool(k <= max(0.005 * n, 0))
            print(f"{nm:16s} {'OK ' if r['hold_ok'] else 'FAIL'} n={n:5d} exc={k:3d}  {r['rule']}")
    json.dump(R, open(rf, "w"), indent=1)

if __name__ == "__main__":
    if sys.argv[1] == "mine": mine(sys.argv[2], sys.argv[3])
    else: check(sys.argv[2], sys.argv[3])
