import json, math
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
FR = _NoFrames()
CFG = json.load(open('/home/null/Projects/spider-bot/docs/leg-config/legs-2026-12-08.json'))
TONGUE, BAR, PAD = 5.0, 7.5, 4.75
# flat 5-thick stretch from a fork joint = arm-in-band length (thinlen) + 1 mm
FLAT = {0: {"B62": 10.9, "F74": 8.5}, 1: {"B62": 10.1, "F74": 7.9}}
def frame(k, o, a):
    f = FR[k]['frames'][0]; p0, p1 = f[o], f[a]
    u = (p1[0]-p0[0], p1[1]-p0[1]); n = math.hypot(*u); u = (u[0]/n, u[1]/n); v = (-u[1], u[0])
    return lambda p: ((p[0]-p0[0])*u[0]+(p[1]-p0[1])*u[1], (p[0]-p0[0])*v[0]+(p[1]-p0[1])*v[1])
def part(k, which):
    D = CFG[k]['DEP']
    if which == "B": o, a, c, fl = '6', '8', '2', FLAT[k]["B62"]
    else: o, a, c, fl = '7', '9', '4', FLAT[k]["F74"]
    tf = frame(k, o, a); f = FR[k]['frames'][0]
    J = {j: tf(f[j]) for j in (o, a, c)}
    # segments: (from, to, [(s0, s1, depth0, depth1, thickness)])
    segs = []
    L1 = math.dist(J[o], J[a]); segs.append((o, a, [(0, L1, D[o], D[a], TONGUE)]))
    L2 = math.dist(J[o], J[c]); s1, s2 = fl, L2 - PAD
    segs.append((o, c, [(0, s1, D[o], D[o], TONGUE), (s1, s2, D[o], D[c], BAR), (s2, L2, D[c], D[c], BAR)]))
    knuck = {o: (D[o], TONGUE), a: (D[a], TONGUE), c: (D[c], BAR)}
    return J, segs, knuck, D
if __name__ == "__main__":
    for k in (0, 1):
        for w in "BF":
            J, segs, kn, D = part(k, w)
            print(k, w, {j: tuple(round(x, 2) for x in p) for j, p in J.items()}, [(a, b, [(round(s0,1), round(s1,1), d0, d1, t) for s0, s1, d0, d1, t in sec]) for a, b, sec in segs])
            for a, b, sec in segs:
                for s0, s1, d0, d1, t in sec:
                    if d0 != d1: print("   slant", round(math.degrees(math.atan2(abs(d1-d0), s1-s0)), 1), "deg over", round(s1-s0, 2))
