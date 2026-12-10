import random, json, sys, math
exec(open("/tmp/flat4.py").read().split("best, n_ok = None, 0")[0])
random.seed(int(sys.argv[1]))
def construct():
    p2z = random.uniform(14, 34); L = random.uniform(10, 32)
    b0 = math.radians(random.uniform(15, 80)); bendB = random.uniform(-140, -40)
    j2 = (0, p2z); j4 = (6.5, 0)
    j6 = (j2[0] + L * math.cos(b0), j2[1] + L * math.sin(b0))
    B68 = random.uniform(6, 30); bb = b0 + math.radians(bendB)
    j8 = (j6[0] + B68 * math.cos(bb), j6[1] + B68 * math.sin(bb))
    f0 = math.radians(random.uniform(-30, 110))
    j7 = (j4[0] + L * math.cos(f0), j4[1] + L * math.sin(f0))
    D = math.dist(j6, j7)
    F79 = random.uniform(5, 28); bendF = random.uniform(-90, 90); ff = f0 + math.radians(bendF)
    j9 = (j7[0] + F79 * math.cos(ff), j7[1] + F79 * math.sin(ff))
    G = math.dist(j8, j9)
    if D < 5 or G < 6: return None
    return dict(E=6.5, p2x=0.0, p2z=p2z, B26=L, F47=L, B68=B68, bendB=bendB, D=D, F79=F79, bendF=bendF, G=G, Gfoot=random.uniform(25, 55), bendG=0.0)
def evaluate(P, N=90):
    """Penalised score: feasible designs score above 0, others below."""
    best = None
    for s in seeds(P, 10)[:4]:
        fr = sweep(P, s, N)
        if not fr: continue
        foot = [p["foot"] for p in fr]
        viol = 0.0
        viol += sum(1 for p in fr if not (p[6][1] > p[2][1] + 1 and p[6][1] > p[8][1] + 1)) / len(fr) * 50
        bad = 0
        for p in fr:
            q = dict(p); q[1] = (0.0, 0.0)
            if any(cross(q[SEG[a][0]], q[SEG[a][1]], q[SEG[b][0]], q[SEG[b][1]]) for a, b in PAIRS): bad += 1
        viol += bad / len(fr) * 50
        viol += 0 if loop_ok(foot) else 20
        viol += max(0.0, 3.0 - min_radius(foot)) * 8
        if abs(P["bendB"]) < 20: viol += 20
        zs = [f[1] for f in foot]; zmin = min(zs); lift = max(zs) - zmin
        viol += max(0.0, 10 - lift) * 2
        flat = [f[0] for f in foot if f[1] < zmin + 1.5]
        share = len(flat) / len(foot); flatlen = max(flat) - min(flat)
        good = flatlen * min(share, 0.6) * 2 + min(lift, 25) * 0.3
        sc = (good if viol == 0 else -viol)
        r = (sc, viol, dict(flat_len=flatlen, ground_share=share, lift=lift, stride=max(f[0] for f in foot) - min(f[0] for f in foot)))
        if not best or r[0] > best[0]: best = r
    return best
best = None
for t in range(int(sys.argv[2])):
    P = construct()
    if not P: continue
    r = evaluate(P)
    if r and (not best or r[0] > best[0]): best = (r[0], r[1], r[2], P)
step = {"p2z": 1.5, "B26": 1.0, "B68": 1.0, "bendB": 4, "bendF": 4, "D": 1.0, "F79": 1.0, "G": 1.0, "Gfoot": 1.5}
for it in range(int(sys.argv[3])):
    if not best: break
    Q = dict(best[3]); k = random.choice(list(step)); Q[k] += random.gauss(0, step[k] * (2 if best[1] > 0 else 1)); Q["F47"] = Q["B26"]
    if min(Q["B26"], Q["B68"], Q["D"], Q["F79"], Q["G"], Q["Gfoot"]) < 3: continue
    r = evaluate(Q)
    if r and r[0] > best[0]: best = (r[0], r[1], r[2], Q)
json.dump(best, open(f"/tmp/flat5_{sys.argv[1]}.json", "w"))
print(sys.argv[1], "score", best and round(best[0], 1), "violation", best and round(best[1], 2), best and {k: round(v, 1) for k, v in best[2].items()})
