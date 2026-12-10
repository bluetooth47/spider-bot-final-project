"""Python twin of leg-sim.html's kinematics (bends included)."""
import math
def pose(P, th, beta, phi):
    j2 = (P["p2x"], P["p2z"]); j4 = (P["E"] * math.cos(th), P["E"] * math.sin(th))
    j6 = (j2[0] + P["B26"] * math.cos(beta), j2[1] + P["B26"] * math.sin(beta))
    bb = beta + math.radians(P["bendB"]); j8 = (j6[0] + P["B68"] * math.cos(bb), j6[1] + P["B68"] * math.sin(bb))
    j7 = (j4[0] + P["F47"] * math.cos(phi), j4[1] + P["F47"] * math.sin(phi))
    ff = phi + math.radians(P["bendF"]); j9 = (j7[0] + P["F79"] * math.cos(ff), j7[1] + P["F79"] * math.sin(ff))
    g = math.atan2(j9[1] - j8[1], j9[0] - j8[0]) + math.radians(P["bendG"])
    foot = (j9[0] + P["Gfoot"] * math.cos(g), j9[1] + P["Gfoot"] * math.sin(g))
    return {2: j2, 4: j4, 6: j6, 7: j7, 8: j8, 9: j9, "foot": foot}
def resid(P, th, b, f):
    p = pose(P, th, b, f); return (math.dist(p[6], p[7]) - P["D"], math.dist(p[8], p[9]) - P["G"])
def newton(P, th, b, f):
    for _ in range(50):
        r = resid(P, th, b, f); h = 1e-7
        rb, rf = resid(P, th, b + h, f), resid(P, th, b, f + h)
        a, bb, c, d = (rb[0]-r[0])/h, (rf[0]-r[0])/h, (rb[1]-r[1])/h, (rf[1]-r[1])/h
        det = a*d - bb*c
        if abs(det) < 1e-12: return None
        db, df = (d*r[0]-bb*r[1])/det, (-c*r[0]+a*r[1])/det
        m = max(abs(db), abs(df))
        if m > 0.3: db *= 0.3/m; df *= 0.3/m
        b -= db; f -= df
        if abs(db)+abs(df) < 1e-12: break
    r = resid(P, th, b, f)
    return (b, f) if max(abs(r[0]), abs(r[1])) < 1e-6 else None
def seeds(P, n=24):
    out = []
    for i in range(n):
        for k in range(n):
            s = newton(P, 0, 2*math.pi*i/n, 2*math.pi*k/n)
            if s:
                s = tuple(math.atan2(math.sin(v), math.cos(v)) for v in s)
                if not any(abs(o[0]-s[0]) < 1e-3 and abs(o[1]-s[1]) < 1e-3 for o in out): out.append(s)
    return out
def sweep(P, seed, N=180):
    b, f = seed; frames = []
    for i in range(N + 1):
        th = 2*math.pi*i/N
        if i:
            s = None
            for sub in (1, 4):
                bb, ff, ok = b, f, True
                for k in range(1, sub+1):
                    r = newton(P, 2*math.pi*(i-1+k/sub)/N, bb, ff)
                    if not r: ok = False; break
                    bb, ff = r
                if ok: s = (bb, ff); break
            if not s or abs(s[0]-b) > 0.5 or abs(s[1]-f) > 0.5: return None
            b, f = s
        frames.append(pose(P, th, b, f))
    if math.dist(frames[0][8], frames[-1][8]) > 0.05: return None
    return frames
def metrics(fr):
    xs = [p["foot"][0] for p in fr]; zs = [p["foot"][1] for p in fr]; zmin = min(zs)
    return dict(stride=max(xs)-min(xs), lift=max(zs)-zmin, ground=sum(z < zmin+2 for z in zs)/len(zs), reach=-zmin)
