# usage: gen3.py BATCH SECONDS SEEDBASE PREFIX
import random, sys, math, csv, time
sys.path.insert(0, "/tmp/spoide-mockup")
exec(open("/home/null/Projects/spider-bot/sim/flat3.py").read().split("best, n_ok = None, 0")[0].replace("random.seed(int(sys.argv[1]))", ""))
random.seed(int(sys.argv[3]) + int(sys.argv[1])); T = time.time() + float(sys.argv[2])
KEYS = ["p2z", "B26", "B68", "bendB", "D", "F47", "F79", "bendF", "G", "Gfoot"]
w = csv.writer(open(f"/tmp/{sys.argv[4]}_{sys.argv[1]}.csv", "w"))
w.writerow(KEYS + ["assembles", "turns", "clean", "peak", "ang689", "round", "lift10", "allrules"])
while time.time() < T:
    P = dict(E=6.5, p2x=0.0, p2z=random.uniform(5, 50), B26=random.uniform(4, 50), B68=random.uniform(3, 35), bendB=random.uniform(-120, 120),
             D=random.uniform(4, 60), F47=random.uniform(3, 50), F79=random.uniform(3, 35), bendF=random.uniform(-120, 120),
             G=random.uniform(4, 60), Gfoot=random.uniform(15, 55), bendG=0.0)
    def okloop(a):
        return 2*max(a) < sum(a)
    if not okloop([P["D"],P["B68"],P["F79"],P["G"]]): continue
    if P["p2z"] <= P["E"]: continue
    if not (okloop([P["D"],P["B26"],P["F47"],P["p2z"]-P["E"]]) and okloop([P["D"],P["B26"],P["F47"],P["p2z"]+P["E"]])): continue
    gmax = P["p2z"]+P["E"]
    s28 = math.sqrt(P["B26"]**2+P["B68"]**2+2*P["B26"]*P["B68"]*math.cos(math.radians(P["bendB"])))
    if not (P["D"]+P["F47"] > gmax and P["D"]+P["F47"] > P["B26"]): continue   # rule 4
    if not (P["G"] < P["D"]+gmax and P["G"] < P["p2z"]+s28): continue            # rule 5
    if not (P["D"] < P["B26"]+gmax): continue                                     # rule 6
    sd = seeds(P, 8); a = 1 if sd else 0; tu = cl = pk = an = ro = li = 0
    if sd:
        fr = sweep(P, sd[0], 72)
        if fr:
            tu = 1
            foot = [p["foot"] for p in fr]
            cl = int(bars_ok(fr) and loop_ok(foot))
            pk = int(abs(P["bendB"]) >= 20 and all(p[6][1] > p[2][1] + 1 and p[6][1] > p[8][1] + 1 for p in fr))
            angs = []
            for p in fr:
                d = math.degrees(math.atan2(p[6][1]-p[8][1], p[6][0]-p[8][0]) - math.atan2(p[9][1]-p[8][1], p[9][0]-p[8][0])) % 360
                angs.append(d)
            an = int(max(angs) < 180 or min(angs) > 180)
            ro = int(min_radius(foot) >= 3)
            zs = [f[1] for f in foot]; li = int(max(zs) - min(zs) >= 10)
    w.writerow([round(P[k], 3) for k in KEYS] + [a, tu, cl, pk, an, ro, li, int(tu and cl and pk and an and ro and li)])
