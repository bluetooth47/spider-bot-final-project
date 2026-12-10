import random, json, sys, math
sys.path.insert(0, "/tmp/spoide-mockup")
from legsim import seeds, sweep
random.seed(int(sys.argv[1]))
def ccw(a, b, c): return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
def cross(p1, p2, q1, q2):
    d1, d2, d3, d4 = ccw(q1, q2, p1), ccw(q1, q2, p2), ccw(p1, p2, q1), ccw(p1, p2, q2)
    return (d1 * d2 < -1e-9) and (d3 * d4 < -1e-9)
SEG = {"B1": (2, 6), "B2": (6, 8), "D": (6, 7), "E": (1, 4), "F1": (4, 7), "F2": (7, 9), "G1": (8, 9), "G2": (9, "foot")}
PAIRS = [(a, b) for i, a in enumerate(SEG) for b in list(SEG)[i+1:]
         if not set(SEG[a]) & set(SEG[b]) and not ({a[0], b[0]} == {"E", "F"})]
def bars_ok(fr):
    for p in fr:
        p = dict(p); p[1] = (0.0, 0.0)
        for a, b in PAIRS:
            if cross(p[SEG[a][0]], p[SEG[a][1]], p[SEG[b][0]], p[SEG[b][1]]): return False
    return True
def loop_ok(pts):
    n = len(pts) - 1
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1: continue
            if cross(pts[i], pts[i+1], pts[j], pts[j+1]): return False
    return True
def min_radius(pts):
    rmin = 1e9; n = len(pts) - 1
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        ab, bc, ca = math.dist(a, b), math.dist(b, c), math.dist(c, a)
        area2 = abs((b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]))
        if ab < 1e-6 or bc < 1e-6: continue
        r = ab * bc * ca / (2 * area2) if area2 > 1e-12 else 1e9
        rmin = min(rmin, r)
    return rmin
def score(P, N=90):
    for s in seeds(P, 10)[:4]:
        fr = sweep(P, s, N)
        if not fr: continue
        if abs(P["bendB"]) < 20: continue
        if not all(p[6][1] > p[2][1] + 1 and p[6][1] > p[8][1] + 1 for p in fr): continue
        if not bars_ok(fr): continue
        foot = [p["foot"] for p in fr]
        if not loop_ok(foot): continue
        if min_radius(foot) < 3.0: continue
        zs = [f[1] for f in foot]; zmin = min(zs); lift = max(zs) - zmin
        if lift < 10: continue
        flat = [f[0] for f in foot if f[1] < zmin + 1.5]
        share = len(flat) / len(foot); flatlen = max(flat) - min(flat)
        return (flatlen * min(share, 0.6) * 2 + min(lift, 25) * 0.3,
                dict(flat_len=flatlen, ground_share=share, lift=lift, stride=max(f[0] for f in foot) - min(f[0] for f in foot)))
    return None
def tie(P): P["F47"] = P["B26"]; return P
def rnd():
    return tie(dict(E=6.5, p2x=0.0, p2z=random.uniform(14, 36), B26=random.uniform(8, 32), B68=random.uniform(4, 25), bendB=random.uniform(-80, 80), bendF=random.uniform(-80, 80),
                D=random.uniform(8, 45), F79=random.uniform(4, 25), G=random.uniform(8, 50), Gfoot=random.uniform(20, 50), bendG=0.0))
best, n_ok = None, 0
for t in range(int(sys.argv[2])):
    P = rnd(); r = score(P)
    if r:
        n_ok += 1
        if not best or r[0] > best[0]: best = (r[0], r[1], P)
step = {"bendF": 4, "p2z": 1.5, "B26": 1.0, "B68": 1.0, "bendB": 4, "D": 1.0, "F79": 1.0, "G": 1.0, "Gfoot": 1.0}
for it in range(int(sys.argv[3])):
    if not best: break
    Q = dict(best[2]); k = random.choice(list(step)); Q[k] += random.gauss(0, step[k]); tie(Q)
    if min(Q["B26"], Q["B68"], Q["D"], Q["F79"], Q["G"], Q["Gfoot"]) < 3: continue
    r = score(Q)
    if r and r[0] > best[0]: best = (r[0], r[1], Q)
json.dump(best, open(f"/tmp/flat4_{sys.argv[1]}.json", "w"))
print(sys.argv[1], "valid random", n_ok, best and round(best[0], 1), best and {k: round(v, 2) for k, v in best[1].items()})
