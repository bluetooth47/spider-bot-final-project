import json, math
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
legs = _NoFrames()
GAP, OUT, ZB = 2.7, 6.2, 7.5
def part(k, j0, j1, arms, label):
    L = legs[k]; D = L['DEP']; worst = {}
    for f in L['frames']:
        p0, p1 = f[j0], f[j1]
        ux = (p1[0]-p0[0], p1[1]-p0[1]); n = math.hypot(*ux); ux = (ux[0]/n, ux[1]/n); uz = (-ux[1], ux[0])
        def tf(p, dep):
            v = (p[0]-p0[0], p[1]-p0[1]); return (v[0]*ux[0]+v[1]*ux[1], v[0]*uz[0]+v[1]*uz[1], dep - D[j0])
        cen = lambda x: (D[j1]-D[j0]) * min(max(x/n, 0), 1)
        for a, b in arms:
            A = tf(f[a], D[a]); B = tf(f[b], D[b])
            for i in range(1, 201):   # skip the shared joint itself
                t = i/200; x = A[0]+(B[0]-A[0])*t; z = A[1]+(B[1]-A[1])*t; y = A[2]+(B[2]-A[2])*t
                if abs(z) >= ZB or x < -3.75 or x > n+3.75: continue
                c = cen(x); lo, hi = y-2.5-c, y+2.5-c
                # intrusion into a cheek: arm range overlaps (-OUT,-GAP) or (GAP,OUT)
                into = max(0, min(hi, -GAP+0) - max(lo, -OUT)) if lo < -GAP else 0
                into = max(into, max(0, min(hi, OUT) - max(lo, GAP)) if hi > GAP else 0)
                if into > 0.05:
                    key = f"{a}->{b}"; w = worst.get(key)
                    if not w or into > w[0]: worst[key] = (round(into, 1), round(x, 1), round(lo, 1), round(hi, 1))
    print(f"leg {k+1} {label}: length {n:.1f}, depth {D[j0]}->{D[j1]}:", worst or "clear")
for k in (0, 1):
    part(k, '6', '7', [('6','2'), ('6','8'), ('7','4'), ('7','9')], "D")
    part(k, '8', '9', [('8','6'), ('9','7')], "G")
