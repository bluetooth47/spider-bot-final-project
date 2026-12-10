# Free spans for a bridge inside D and G, with the whole 6-7-9-8 loop flat (2026-12-08 depths).
import json, math, sys
sys.path.insert(0, '/home/null/Projects/spider-bot/docs/cad-scripts'); from bf_geom import FLAT
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
FR = _NoFrames(); R = 3.75
def spans(k, j0, j1, arms):
    L = None; occ = set()
    for f in FR[k]['frames']:
        p0, p1 = f[j0], f[j1]; ux, uy = p1[0]-p0[0], p1[1]-p0[1]; L = math.hypot(ux, uy); ux, uy = ux/L, uy/L
        for a, b, upto in arms:
            pa, pb = f[a], f[b]; la = math.dist(pa, pb); n = int(la*4)
            for i in range(n+1):
                s = la*i/n
                if s > upto: break
                q = (pa[0]+(pb[0]-pa[0])*s/la - p0[0], pa[1]+(pb[1]-pa[1])*s/la - p0[1])
                x, z = q[0]*ux+q[1]*uy, -q[0]*uy+q[1]*ux
                if abs(z) >= 2*R: continue
                w = math.sqrt(R*R - max(0, abs(z)-R)**2)
                for xb in range(int((x-w)*10), int((x+w)*10)+1): occ.add(xb)
    free, cur = [], None
    for xb in range(0, int(L*10)+1):
        if xb not in occ: cur = [xb, xb] if cur is None else [cur[0], xb]
        else:
            if cur: free.append(cur); cur = None
    if cur: free.append(cur)
    return L, [(a/10, b/10, round((b-a)/10, 1)) for a, b in free if b > a]
for k, nm in ((0, "end legs"), (1, "middle legs")):
    fb, ff = FLAT[k]["B62"] + 5, FLAT[k]["F74"] + 5   # flat stretch plus the riser, in the gap layer
    print(nm, "D:", spans(k, '6', '7', [('6', '8', 99), ('6', '2', fb), ('7', '9', 99), ('7', '4', ff)]))
    print(nm, "G:", spans(k, '8', '9', [('8', '6', 99), ('9', '7', 99)]))
