# D as the tongue; B and F fork round it at 6 and 7: inner cheek carries the arm to the body, outer cheek the arm to 8 / 9.
# G laps on the outside of B at 8 and F at 9. Every plate 4 thick, 0.3 gaps. Checks every pair of parts over a turn (side view + depth).
import json, math, sys
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
FR = _NoFrames()
T, G, W, PAD = 4.0, 0.3, 7.5, 4.0
def prof(d0, d1, L, pa=PAD, pb=PAD):
    return lambda s: d0 if s <= pa else d1 if s >= L - pb else d0 + (d1 - d0) * (s - pa) / (L - pa - pb)
def parts(k, c, d8, d9, foot):
    off = T + G
    return [("B26", "6", "2", c - off, 2.25 + T/2), ("B68", "6", "8", c + off, d8 - off/2), ("D", "6", "7", c, c),
            ("F47", "7", "4", c - off, 3.25 + T/2), ("F79", "7", "9", c + off, d9 - off/2),
            ("G", "8", "9", d8 + off/2, d9 + off/2), ("Gfoot", "9", "foot", d9 + off/2, foot)]
def check(k, c, d8, d9, foot):
    P = parts(k, c, d8, d9, foot); worst = {}
    same = {("B26", "B68"), ("F47", "F79"), ("G", "Gfoot")}
    for f in FR[k]['frames'][::2]:
        S = []
        for nm, a, b, d0, d1 in P:
            pa, pb = f[a], f[b]; L = math.dist(pa, pb); pr = prof(d0, d1, L, 0 if nm in ("D", "G") else PAD, 0 if nm in ("D", "G") else PAD)
            S += [(nm, a, b, (pa[0] + (pb[0]-pa[0]) * i/30, pa[1] + (pb[1]-pa[1]) * i/30), pr(L * i/30)) for i in range(31)]
        for i in range(len(S)):
            for j in range(i + 1, len(S)):
                n1, a1, b1, x1, z1 = S[i]; n2, a2, b2, x2, z2 = S[j]
                if n1 == n2 or (n1, n2) in same or (n2, n1) in same: continue
                if math.dist(x1, x2) >= W: continue
                sh = {a1, b1} & {a2, b2}
                if sh and any(math.dist(x1, f[s]) < 4.5 and math.dist(x2, f[s]) < 4.5 for s in sh): continue
                gap = abs(z1 - z2) - T
                key = tuple(sorted((n1, n2)))
                if gap < worst.get(key, 99): worst[key] = round(gap, 2)
    return sorted(worst.items(), key=lambda kv: kv[1])[:5]
for k, name, sets in ((0, "end", [(15, 20, 25, 30), (15, 22, 27, 32)]), (1, "middle", [(30, 40, 50, 60), (30, 36, 42, 54)])):
    for c, d8, d9, foot in sets:
        print(f"{name} legs, 6/7 at {c}, 8 at {d8}, 9 at {d9}, foot {foot}: closest pairs (depth gap where they overlap in side view):", check(k, c, d8, d9, foot))
