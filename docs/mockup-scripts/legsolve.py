"""Six-bar leg: A body (joints 1,2), E horn 1-4, B 2-6-8 (one bar), D 6-7, F 4-7-9 (one bar), G 8-9-foot."""
import math
P1 = (0.0, 0.0); P2 = (-4.0, 29.0)

def build(horn, b6, b8, p7, fext, b0deg, gext):
    p4 = (horn, 0.0)
    b0 = math.radians(b0deg); d = (math.cos(b0), math.sin(b0))
    p6 = (P2[0] + b6 * d[0], P2[1] + b6 * d[1]); p8 = (P2[0] + b8 * d[0], P2[1] + b8 * d[1])
    F7 = math.dist(p4, p7); u = ((p7[0] - p4[0]) / F7, (p7[1] - p4[1]) / F7)
    F9 = F7 + fext; p9 = (p4[0] + u[0] * F9, p4[1] + u[1] * F9)
    return dict(horn=horn, b6=b6, b8=b8, D=math.dist(p6, p7), F7=F7, F9=F9, G=math.dist(p8, p9), gext=gext,
                b=b0, f=math.atan2(u[1], u[0]))

def pts(L, th, b, f):
    p4 = (L["horn"] * math.cos(th), L["horn"] * math.sin(th))
    d = (math.cos(b), math.sin(b)); e = (math.cos(f), math.sin(f))
    p6 = (P2[0] + L["b6"] * d[0], P2[1] + L["b6"] * d[1]); p8 = (P2[0] + L["b8"] * d[0], P2[1] + L["b8"] * d[1])
    p7 = (p4[0] + L["F7"] * e[0], p4[1] + L["F7"] * e[1]); p9 = (p4[0] + L["F9"] * e[0], p4[1] + L["F9"] * e[1])
    g = ((p9[0] - p8[0]) / L["G"], (p9[1] - p8[1]) / L["G"])
    foot = (p9[0] + g[0] * L["gext"], p9[1] + g[1] * L["gext"])
    return {1: P1, 2: P2, 4: p4, 6: p6, 7: p7, 8: p8, 9: p9, "foot": foot}

def res(L, th, b, f):
    p = pts(L, th, b, f)
    return (math.dist(p[6], p[7]) - L["D"], math.dist(p[8], p[9]) - L["G"])

def sweep(L, n=360):
    b, f = L["b"], L["f"]; out = []
    for i in range(n + 1):
        th = 2 * math.pi * i / n
        for _ in range(40):
            r = res(L, th, b, f); h = 1e-7
            rb, rf = res(L, th, b + h, f), res(L, th, b, f + h)
            J = [[(rb[0] - r[0]) / h, (rf[0] - r[0]) / h], [(rb[1] - r[1]) / h, (rf[1] - r[1]) / h]]
            det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
            if abs(det) < 1e-12: return None
            db = (J[1][1] * r[0] - J[0][1] * r[1]) / det; df = (-J[1][0] * r[0] + J[0][0] * r[1]) / det
            b -= db; f -= df
            if abs(db) + abs(df) < 1e-11: break
        if max(abs(x) for x in res(L, th, b, f)) > 1e-4: return None
        out.append(pts(L, th, b, f))
    # must come back to the start pose (no branch flip)
    if math.dist(out[0][8], out[-1][8]) > 0.05: return None
    return out
