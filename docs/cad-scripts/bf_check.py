import json, math, sys
sys.path.insert(0, '/home/null/Projects/spider-bot/docs/cad-scripts'); from bf_geom import part, FR, CFG
def prof(sec, s):
    for s0, s1, d0, d1, t in sec:
        if s0 - 1e-9 <= s <= s1 + 1e-9:
            return d0 + (d1-d0)*((s-s0)/(s1-s0) if s1 > s0 else 0), t
def samples(k, w, f):
    J, segs, kn, D = part(k, w); out = []
    for a, b, sec in segs:
        pa, pb = f[a], f[b]; L = math.dist(pa, pb)
        for i in range(0, 61):
            s = L*i/60; d, t = prof(sec, s)
            out.append(((pa[0]+(pb[0]-pa[0])*s/L, pa[1]+(pb[1]-pa[1])*s/L), d, t, f"{w}{a}{b}", s))
    return out
def bar(f, a, b, d0, d1, t, name, n=60):
    pa, pb = f[a], f[b]; L = math.dist(pa, pb)
    return [((pa[0]+(pb[0]-pa[0])*i/n, pa[1]+(pb[1]-pa[1])*i/n), d0+(d1-d0)*i/n, t, name, L*i/n) for i in range(n+1)]
SKIP = {("B68", "D"), ("F79", "D")}
for k in (0, 1):
    D = CFG[k]['DEP']; worst = {}
    for f in FR[k]['frames']:
        Bs, Fs = samples(k, "B", f), samples(k, "F", f)
        Dp = bar(f, '6', '7', D['6']-4.45, D['7']-4.45, 3.5, "D") + bar(f, '6', '7', D['6']+4.45, D['7']+4.45, 3.5, "D")
        Gp = bar(f, '8', '9', D['8']-4.45, D['9']-4.45, 3.5, "G") + bar(f, '8', '9', D['8']+4.45, D['9']+4.45, 3.5, "G")
        Gf = []
        L9 = math.dist(f['9'], f['foot']); u = ((f['foot'][0]-f['9'][0])/L9, (f['foot'][1]-f['9'][1])/L9)
        for i in range(61):
            s = L9*i/60
            if s < 4.25: continue
            p = (f['9'][0]+u[0]*s, f['9'][1]+u[1]*s)
            if s <= 8: Gf.append((p, D['9'], 12.4, "Gfoot", s))
            else: Gf.append((p, D['9'] + (D['foot']-D['9'])*(s-8)/(L9-8), 7.5, "Gfoot", s))
        tests = [(Bs, Fs), (Bs, Dp), (Fs, Dp), (Bs, Gp), (Fs, Gp), (Bs, Gf), (Fs, Gf)]
        for A, Bq in tests:
            for p, d, t, na, sa in A:
                for q, e, u, nb, sb in Bq:
                    # adjacent at a shared joint: skip points within 6 mm of a shared joint
                    near = min(math.dist(p, f[j]) for j in f if j in ('6','7','8','9','2','4') and min(math.dist(f[j], q), 99) < 0.01) if False else None
                    ip = math.dist(p, q)
                    if ip >= 7.5: continue
                    dz = abs(d - e) - (t + u)/2
                    key = (na, nb)
                    if dz < worst.get(key, (99,))[0]: worst[key] = (round(dz, 2), round(ip, 1), round(sa, 1), round(sb, 1))
    print(f"leg {k+1}:")
    for key, v in sorted(worst.items()):
        print("  ", key, "depth gap where they overlap in side view", v[0], "(in-plane", v[1], "at s", v[2], "/", v[3], ")")
