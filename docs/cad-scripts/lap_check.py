# Lap joints: each part a flat-faced bar whose centre depth runs straight between its joints.
# At a joint the two parts meet face to face at the joint's depth; 'side' says which is outward.
import json, math, itertools
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
FR = _NoFrames()
W, G = 7.5, 0.3                      # in-plane width; running gap at each lap (sleeve shoulder)
BLOCK, HORN = 2.25, 3.25             # body block face; horn + washer + gap
PARTS = {"B": ["2", "6", "8"], "D": ["6", "7"], "F": ["4", "7", "9"], "G": ["8", "9", "foot"]}
JOINT_PARTS = {"6": ("B", "D"), "7": ("D", "F"), "8": ("B", "G"), "9": ("F", "G")}
def centres(dep, side, t):
    c = {}   # (part, joint) -> centre depth
    for j, (p, q) in JOINT_PARTS.items():
        out, inn = (p, q) if side[j] else (q, p)
        c[(out, j)] = dep[j] + G/2 + t/2; c[(inn, j)] = dep[j] - G/2 - t/2
    c[("B", "2")] = BLOCK + t/2; c[("F", "4")] = HORN + t/2
    c[("G", "foot")] = dep["foot"]
    return c
def samples(f, c, n=40):
    out = []
    for p, js in PARTS.items():
        for a, b in zip(js, js[1:]):
            pa, pb = f[a], f[b]
            for i in range(n+1):
                s = i/n; out.append((p, a, b, (pa[0]+(pb[0]-pa[0])*s, pa[1]+(pb[1]-pa[1])*s), c[(p, a)] + (c[(p, b)] - c[(p, a)])*s))
    return out
def worst(k, dep, side, t):
    c = centres(dep, side, t); w = (99, None)
    for f in FR[k]['frames'][::3]:
        S = samples(f, c)
        for i in range(len(S)):
            for j in range(i+1, len(S)):
                p, a1, b1, x1, d1 = S[i]; q, a2, b2, x2, d2 = S[j]
                if p == q: continue
                if math.dist(x1, x2) >= W: continue
                shared = set((a1, b1)) & set((a2, b2))
                if shared and any(math.dist(x1, f[s]) < 4.5 and math.dist(x2, f[s]) < 4.5 for s in shared):
                    continue   # the lap itself: faces meet across the running gap by construction
                gap = abs(d1 - d2) - t
                if gap < w[0]: w = (round(gap, 2), f"{p}{a1}{b1}/{q}{a2}{b2}")
    return w
if __name__ == "__main__":
    import sys
    sets = {"original": json.load(open('/tmp/legcfg/legs-final.json')), "flat": json.load(open('/home/null/Projects/spider-bot/docs/leg-config/legs-2026-12-08.json'))}
    for t in (4.0, 5.0):
        for name, L in sets.items():
            for k in (0, 1):
                dep = L[k]['DEP']; best = None
                for bits in itertools.product((True, False), repeat=4):
                    side = dict(zip("6789", bits)); w = worst(k, dep, side, t)
                    if best is None or w[0] > best[0][0]: best = (w, side)
                print(f"t {t} {name} {'end' if k == 0 else 'middle'} legs: best layering {best[1]} -> closest {best[0]}", flush=True)
