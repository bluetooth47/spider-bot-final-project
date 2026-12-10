import json, math, sys
from bf_geom import FLAT
class _NoFrames(dict):   # 2026-12-09 review: /tmp/legcfg/frames-{wide,final}.json do NOT match the CAD; using them stops here
    def _stop(self, *a, **k): raise SystemExit("this script read /tmp/legcfg/frames-*.json, which does not match the CAD: port it to docs/leg-config/frames-from-cad.json (see assembly_check.py)")
    __getitem__ = __iter__ = __len__ = get = keys = items = values = _stop
FR = _NoFrames(); R = 3.75 + 0.4
def gmap(k, j0, j1, arms, zr=7.0):
    occ = {}
    for f in FR[k]['frames']:
        p0, p1 = f[j0], f[j1]; ux, uy = p1[0]-p0[0], p1[1]-p0[1]; L = math.hypot(ux, uy); ux, uy = ux/L, uy/L
        for a, b, upto, tag in arms:
            pa, pb = f[a], f[b]; la = math.dist(pa, pb); n = int(la*4)
            for i in range(n+1):
                s = la*i/n
                if s > upto: break
                if s < 4.6 and a in (j0, j1): continue   # the tongue's own end in the slot
                q = (pa[0]+(pb[0]-pa[0])*s/la - p0[0], pa[1]+(pb[1]-pa[1])*s/la - p0[1])
                x, z = q[0]*ux+q[1]*uy, -q[0]*uy+q[1]*ux
                for xi in range(int((x-R)*2)-1, int((x+R)*2)+2):
                    for zi in range(int(-zr*2), int(zr*2)+1):
                        if math.hypot(xi/2-x, zi/2-z) < R: occ.setdefault((xi, zi), set()).add(tag)
    print(f"leg type {k}: {j0}->{j1}, length {L:.1f}; rows z from +{zr} (top) to -{zr}; columns x every 0.5 from 0; '.' free, letters = arm")
    for zi in range(int(zr*2), int(-zr*2)-1, -1):
        row = ''.join(('.' if (xi, zi) not in occ else ''.join(sorted(occ[(xi, zi)]))[0]) for xi in range(0, int(L*2)+1))
        print(f"{zi/2:+5.1f} {'|' if abs(zi/2) <= 3.75 else ' '} {row}")
gmap(1, '6', '7', [('6', '8', 99, 'b'), ('6', '2', FLAT[1]['B62'], 'B'), ('7', '9', 99, 'f'), ('7', '4', FLAT[1]['F74'], 'F')])
