"""Mock-up 28: horns on neighbouring servos. Where they can meet, the alternate-layer idea and its
catch (the leg on the horn crosses the other layer), and a raised-hub version that clears."""
import math, sys
W, H = 1800, 1100
o = []; defs = []
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")
def T(x, y, s, sz=15, col="#222", w="normal", a="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{esc(s)}</text>')
def L(a, b, col="#222", w=1.5, dash=""):
    o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def R(x, y, w, h, fill, st="#222", sw=1.5, dash="", op=1):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" fill-opacity="{op}" stroke="{st}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def panel(x, y, w, h, title):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fafaf8" stroke="#ddd"/>'); T(x + 16, y + 28, title, 18, "#222", "bold")
HORN = "#d0141e"; FCOL = "#8e44ad"; BAD = "#b3261e"; OK = "#1d7a45"
CX = [6.125, 20.875, 35.625, 50.375]; E, RH, RB = 6.5, 4.18, 2.5
def hull_pts(cx, cy, a, n=90):
    bx, by = cx + E * math.cos(a), cy + E * math.sin(a)
    pts = [(cx + RH * math.cos(2 * math.pi * k / n), cy + RH * math.sin(2 * math.pi * k / n)) for k in range(n)] + [(bx + RB * math.cos(2 * math.pi * k / n), by + RB * math.sin(2 * math.pi * k / n)) for k in range(n)]
    pts = sorted(pts)
    cr = lambda o_, a_, b_: (a_[0]-o_[0])*(b_[1]-o_[1]) - (a_[1]-o_[1])*(b_[0]-o_[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1], (bx, by)
def hornpath(m, cx, cy, a, fill, op=0.85):
    P, b = hull_pts(cx, cy, a)
    o.append('<polygon points="' + " ".join(f"{m(q)[0]:.1f},{m(q)[1]:.1f}" for q in P) + f'" fill="{fill}" fill-opacity="{op}" stroke="#222" stroke-width="1.5"/>')
    c = m(b); o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{1.4*S1:.1f}" fill="white" stroke="#222"/>')
    c = m((cx, cy)); o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{1.0*S1:.1f}" fill="white" stroke="#222"/>')
# ---------------------------------------------------------------- 1. where neighbours can meet
panel(20, 70, 1100, 470, "1. Seen from the side: everything on a crank pin sweeps a circle (reach 9 mm with E 6.5)")
S1, OX1, OY1 = 13, 175, 455
m1 = lambda p: (OX1 + p[0] * S1, OY1 - p[1] * S1)
for i, cx in enumerate(CX):
    a = m1((cx - 6.125, 23)); R(a[0], a[1], 12.25 * S1, 23 * S1, "#9ab", "#789", 1, op=0.15)
    T(m1((cx, 19))[0], m1((cx, 19))[1], f"servo {i+1}", 13, "#567", "bold", "middle")
for i, cx in enumerate(CX):
    c = m1((cx, 6.125)); defs.append(f'<clipPath id="c{i}"><circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{(E+RB)*S1:.1f}"/></clipPath>')
for i in range(3):
    c = m1((CX[i + 1], 6.125)); o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{(E+RB)*S1:.1f}" fill="{BAD}" fill-opacity="0.25" clip-path="url(#c{i})"/>')
for cx in CX:
    c = m1((cx, 6.125)); o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{(E+RB)*S1:.1f}" fill="none" stroke="#999" stroke-dasharray="5 4"/>')
for cx, a in zip(CX, (90, 0, 180, 90)): hornpath(m1, cx, 6.125, math.radians(a), HORN)
T(m1((13.5, -1.2))[0] - 70, m1((13.5, -1.2))[1], "red: both reach here", 13, BAD, "bold", "middle")
T(m1((28.25, 25.2))[0], m1((28.25, 25.2))[1], "horns 2 and 3 at the worst moment:", 13, BAD, "bold", "middle")
T(m1((28.25, 23.8))[0], m1((28.25, 23.8))[1] + 4, "pointing at each other: they overlap by 2.7 mm", 13, BAD, "normal", "middle")
T(40, 520, "Same plane, same speed: in step or 45° apart 1.57 mm clear · 90° apart 0.56 mm · 135° to 225° apart they overlap. A continuous servo drifts, so every offset comes round.", 13, "#444")
# ---------------------------------------------------------------- cut views (from above): x along the body, depth outward downward
def cut(px, py, title, layers, notes, ok):
    panel(px, py, 870, 520, title)
    S, X0, Y0 = 15, px + 150, py + 90
    c = lambda x, d: (X0 + x * S, Y0 + d * S)
    L(c(-4, 0), c(32, 0), "#555", 2); T(c(-4, 0)[0], c(-4, 0)[1] - 8, "servo faces (body side)", 12, "#555")
    for d in range(0, 21, 5): L(c(33, d), c(34, d), "#999"); T(c(34.5, d)[0], c(34.5, d)[1] + 4, f"{d} mm out", 11, "#888")
    for (x0, x1, d0, d1, fill, label, bad) in layers:
        R(c(x0, d0)[0], c(x0, d0)[1], (x1 - x0) * S, (d1 - d0) * S, fill, BAD if bad else "#222", 2.5 if bad else 1.5, op=0.35)
        if label: T(c(x1, d0)[0] + 6, c(x1, (d0 + d1) / 2)[1] + 4, label, 12, "#222")
    for i, t in enumerate(notes): T(px + 20, py + 440 + i * 20, t, 13, OK if ok and i == 0 else (BAD if (not ok and i == 0) else "#333"), "bold" if i == 0 else "normal")
    for x in (CX[0], CX[1]): L(c(x, -1.5), c(x, 0), "#555", 3); T(c(x, -2)[0], c(x, -2)[1], "shaft", 11, "#555", "normal", "middle")
    return c
h, g = 2.5, 0.2   # horn thickness assumed, gap
p1x, p2x = CX[0] + E, CX[1] - E    # worst moment: horn 1 points +x, horn 2 points -x
# 2. alternate layers: the catch
c2 = cut(20, 560, "2. My first idea: every other horn outset one layer — your catch", [
    (CX[0] - RH, p1x + RB, 0, h, HORN, "horn 1", False),
    (p2x - RB, CX[1] + RH, h + g, 2 * h + g, HORN, "horn 2 (outset)", False),
    (p1x - 3.75, p1x + 3.75, h + g, h + g + 5, FCOL, "leg 1's F on horn 1", False),
    (p2x - 3.75, p2x + 3.75, 2 * h + 2 * g, 2 * h + 2 * g + 5, FCOL, "leg 2's F", False),
    (max(p1x - 3.75, p2x - RB), min(p1x + 3.75, CX[1] + RH), h + g, 2 * h + g, "#ffffff", "", True)],
    ["✗ They still hit: leg 1's F sits in horn 2's layer.", "Whatever rides on horn 1 has to pass out through the layer horn 2 turns in.", "Same at worst moment shown: pins pointing at each other, 1.75 mm apart centre to centre."], False)
xm = max(p1x - 3.75, p2x - RB) * 0.5 + min(p1x + 3.75, CX[1] + RH) * 0.5
T(c2(xm, h + g + 1.6)[0], c2(xm, h + g + 1.6)[1], "✗", 26, BAD, "bold", "middle")
# 3. raised hub: horn 2 and its F sit beyond leg 1's F
f1a, f1b = h + g, h + g + 5; hb0 = f1b + g; hb1 = hb0 + h; f2a, f2b = hb1 + g, hb1 + g + 5
c3 = cut(910, 560, "3. A version that clears: horns 2 and 4 on a raised hub", [
    (CX[0] - RH, p1x + RB, 0, h, HORN, "horn 1", False),
    (p1x - 3.75, p1x + 3.75, f1a, f1b, FCOL, "leg 1's F", False),
    (CX[1] - 3.5, CX[1] + 3.5, 0, hb0, "#888", "raised hub, r ≤ 4", False),
    (p2x - RB, CX[1] + RH, hb0, hb1, HORN, "horn 2", False),
    (p2x - 3.75, p2x + 3.75, f2a, f2b, FCOL, "leg 2's F", False)],
    ["✓ Nothing shares a layer near the pins, at any timing.", f"Leg 1's F reaches 10.25 mm from shaft 1, so the hub on shaft 2 (14.75 away) must stay under r 4.5.",
     f"Cost: legs 2 and 4 sit about {f2a - f1a:.1f} mm farther out than legs 1 and 3 (horn h = {h} assumed).", "Still to check: F's bar further along, as it heads out towards joint 7."], True)
# ---------------------------------------------------------------- 4. corner view of panel 3
panel(1140, 70, 640, 470, "4. Corner view of version 3")
c30, s30, S4 = math.cos(math.radians(30)), math.sin(math.radians(30)), 9.5
IX, IY = 1290, 330
iso = lambda x, y, z: (IX + (x - y) * c30 * S4, IY + ((x + y) * s30 - z) * S4)
def disc(cx, cz, d, r, col, op=0.6, n=40):
    pts = [iso(cx + r * math.cos(2 * math.pi * i / n), d, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    o.append('<polygon points="' + " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in pts) + f'" fill="{col}" fill-opacity="{op}" stroke="#222" stroke-width="1"/>')
def slab(cx, cz, a, d, r0, r1, col, op=0.6):
    bx, bz = cx + E * math.cos(a), cz + E * math.sin(a)
    pts = []
    for i in range(41):
        t = a + math.pi / 2 + math.pi * i / 40; pts.append((bx + r1 * math.cos(t - math.pi), bz + r1 * math.sin(t - math.pi)))
    for i in range(41):
        t = a + math.pi / 2 + math.pi * i / 40; pts.append((cx + r0 * math.cos(t), cz + r0 * math.sin(t)))
    P = [iso(x, d, z) for x, z in pts]
    o.append('<polygon points="' + " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in P) + f'" fill="{col}" fill-opacity="{op}" stroke="#222" stroke-width="1"/>')
plate = [iso(-2, 0, -4), iso(29, 0, -4), iso(29, 0, 16), iso(-2, 0, 16)]
o.append('<polygon points="' + " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in plate) + '" fill="#888" fill-opacity="0.12" stroke="#aaa"/>')
for d in [x / 2 for x in range(0, int(hb0 * 2) + 1)]: disc(CX[1], 6.125, d, 3.5, "#888", 0.25)
slab(CX[0], 6.125, 0, h, RH, RB, HORN); disc(p1x, 6.125, f1b, 3.75, FCOL, 0.7)
L(iso(p1x, h, 6.125), iso(p1x, f1b, 6.125), "#333", 3)
slab(CX[1], 6.125, math.pi, hb1, RH, RB, HORN); disc(p2x, 6.125, f2b, 3.75, FCOL, 0.7)
L(iso(p2x, hb1, 6.125), iso(p2x, f2b, 6.125), "#333", 3)
T(iso(CX[0], 0, 12)[0], iso(CX[0], 0, 12)[1], "servo 1", 13, "#567", "bold", "middle"); T(iso(CX[1], 0, 12)[0], iso(CX[1], 0, 12)[1], "servo 2", 13, "#567", "bold", "middle")
T(1160, 520, "red: horns · purple: the ends of F · grey: the raised hub on servo 2", 13, "#555")
T(30, 44, "MOCK-UP 28 — neighbouring horns: where they meet, and how to keep them apart at any timing", 25, "#222", "bold")
# superseded (2026-12-07): the servos moved to 25 mm apart, so this problem is gone
o.append('<rect x="1040" y="14" width="740" height="44" rx="8" fill="#b3261e"/>')
T(1410, 43, "SUPERSEDED 2026-12-07: servos now 25 mm apart. Kept for history.", 17, "white", "bold", "middle")
o.append('<rect x="1040" y="62" width="740" height="26" rx="6" fill="#fdecea"/>')
T(1410, 80, "Each horn reaches 6.5 + 2.5 = 9 mm, so neighbours stay at least 7 mm apart at any angle.", 13, "#b3261e", "normal", "middle")
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{"".join(defs)}</defs><rect width="{W}" height="{H}" fill="white"/>' + "\n".join(o) + "</svg>")
