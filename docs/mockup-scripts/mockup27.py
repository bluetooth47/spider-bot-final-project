"""Mock-up 27: the front leg (leg 4) as a labelled diagram. Letters mark every measurement;
values from the simulator where known, '?' where the user will say."""
import json, math, sys
D = json.load(open("/tmp/legcfg/front-pose.json")); K = lambda k: int(k) if k.isdigit() else k
J = {K(k): tuple(v) for k, v in D["p"].items()}; P = D["P"]; DEP = {K(k): v for k, v in D["DEP"].items()}
W, H = 1800, 1100
o = []
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")
def T(x, y, s, sz=16, col="#222", w="normal", a="start"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" fill="{col}" font-weight="{w}" text-anchor="{a}">{esc(s)}</text>')
def L(a, b, col="#222", w=1.5, dash="", op=1, cap="round"):
    o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="{cap}" opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def C(p, r, fill="white", st="#222", w=1.5, dash=""):
    o.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{fill}" stroke="{st}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def tag(p, s, col="#b3261e"):
    w = 13 + 8 * len(s)
    o.append(f'<rect x="{p[0]-w/2:.1f}" y="{p[1]-12:.1f}" width="{w}" height="22" rx="11" fill="{col}"/>'); T(p[0], p[1] + 5, s, 14, "white", "bold", "middle")
def panel(x, y, w, h, title):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fafaf8" stroke="#ddd"/>'); T(x + 16, y + 28, title, 18, "#222", "bold")
COL = dict(A="#6b6b6b", B="#1e8449", D="#2471a3", E="#d0141e", F="#8e44ad", G="#e67e22")
def dim(p, q, off, letter, col="#b3261e"):
    """aligned dimension p->q, offset sideways by off px, tagged with a letter"""
    dx, dy = q[0] - p[0], q[1] - p[1]; n = math.hypot(dx, dy); nx, ny = -dy / n, dx / n
    a, b = (p[0] + nx * off, p[1] + ny * off), (q[0] + nx * off, q[1] + ny * off)
    L(p, (a[0] + nx * 6 * (1 if off > 0 else -1), a[1] + ny * 6 * (1 if off > 0 else -1)), "#999", 1)
    L(q, (b[0] + nx * 6 * (1 if off > 0 else -1), b[1] + ny * 6 * (1 if off > 0 else -1)), "#999", 1)
    L(a, b, col, 1.5)
    for s, e in ((a, b), (b, a)):
        ang = math.atan2(e[1] - s[1], e[0] - s[0])
        for d in (0.4, -0.4): L(s, (s[0] + 10 * math.cos(ang + d), s[1] + 10 * math.sin(ang + d)), col, 1.5)
    tag(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), letter, col)
# ---------------------------------------------------------------- 1. side view
panel(20, 70, 860, 1010, "1. Side view, front to the right (leg standing, foot at its lowest)")
S, OX, OY = 8.2, 360, 372
m = lambda p: (OX + p[0] * S, OY - p[1] * S)
# body side outline (servo 4 area) for orientation
o.append(f'<rect x="{m((-6.1, 17))[0]:.0f}" y="{m((-6.1, 17))[1]:.0f}" width="{12.25*S:.0f}" height="{23*S:.0f}" fill="none" stroke="#9ab" stroke-dasharray="5 4"/>')
T(m((-6.1, 17))[0] + 4, m((-6.1, 17))[1] + 18, "servo 4", 13, "#789")
WB = 7.5
def bar(pts, col, dashed=False):
    d = "M" + " L".join(f"{m(p)[0]:.1f},{m(p)[1]:.1f}" for p in pts)
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{WB*S:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.28"/>')
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"' + (' stroke-dasharray="6 5"' if dashed else "") + "/>")
# foot path, faint
fp = D["path"]; o.append('<polyline points="' + " ".join(f"{m(q)[0]:.1f},{m(q)[1]:.1f}" for q in fp) + '" fill="none" stroke="#e67e22" stroke-dasharray="4 5" stroke-width="1.5" opacity="0.6"/>')
L(m((-12, J["foot"][1])), m((48, J["foot"][1])), "#1d7a45", 1.5, "3 5")
T(m((48, J["foot"][1]))[0] - 4, m((48, J["foot"][1]))[1] - 6, "ground", 12, "#1d7a45", "normal", "end")
L(m((0, 0)), m((0, 25)), COL["A"], 2, "8 5")
bar([J[1], J[4]], COL["E"]); bar([J[2], J[6], J[8]], COL["B"]); bar([J[4], J[7]], COL["F"]); bar([J[6], J[7]], COL["D"]); bar([J[8], J[9], J["foot"]], COL["G"])
# F 7->9: the serpentine spring zone (placeholder squiggle)
p7, p9 = J[7], J[9]; ux, uz = (p9[0] - p7[0]) / P["F79"], (p9[1] - p7[1]) / P["F79"]; nx, nz = -uz, ux
sq = []
for i in range(161):
    t = 5 + (P["F79"] - 10) * i / 160; w = 2.6 * math.sin(i / 160 * math.pi * 7)
    sq.append((p7[0] + ux * t + nx * w, p7[1] + uz * t + nz * w))
bar([J[7], J[9]], COL["F"], dashed=True)
o.append('<polyline points="' + " ".join(f"{m(q)[0]:.1f},{m(q)[1]:.1f}" for q in sq) + f'" fill="none" stroke="{COL["F"]}" stroke-width="3"/>')
mid79 = ((p7[0] + p9[0]) / 2, (p7[1] + p9[1]) / 2); T(m(mid79)[0] - 150, m(mid79)[1] + 4, "spring zone", 13, COL["F"], "bold")
T(m(mid79)[0] - 150, m(mid79)[1] + 20, "(serpentine,", 12, COL["F"]); T(m(mid79)[0] - 150, m(mid79)[1] + 35, "mock-ups later)", 12, COL["F"])
FORK = {2: "A", 6: "D", 7: "D", 8: "G", 9: "G"}
for k, part in FORK.items():
    C(m(J[k]), 6.2 * S / 2 + 2, "none", COL[part], 5)
for k in (1, 2, 4, 6, 7, 8, 9): C(m(J[k]), 1.4 * S, "white", "#222", 1.8)
C(m(J["foot"]), 7, COL["G"], "#222")
off = {1: (-24, 18), 2: (-22, -14), 4: (-26, 6), 6: (14, -18), 7: (-26, -6), 8: (22, -12), 9: (-24, 8)}
for k, (dx, dy) in off.items():
    q = m(J[k]); o.append(f'<rect x="{q[0]+dx-10:.0f}" y="{q[1]+dy-12:.0f}" width="20" height="18" rx="3" fill="#222"/>'); T(q[0] + dx, q[1] + dy + 2, str(k), 13, "white", "bold", "middle")
for name, a_, b_, dx, dy in (("E", 1, 4, -16, 20), ("B", 2, 6, -4, -22), ("D", 6, 7, 22, 6), ("F", 4, 7, 4, 24), ("G", 9, "foot", 22, 0)):
    q = ((m(J[a_])[0] + m(J[b_])[0]) / 2 + dx, (m(J[a_])[1] + m(J[b_])[1]) / 2 + dy)
    C(q, 11, COL[name], COL[name]); T(q[0], q[1] + 5, name, 13, "white", "bold", "middle")
# dimensions: centre to centre
dim(m(J[1]), m(J[4]), 28, "a"); dim(m(J[1]), m(J[2]), -60, "b"); dim(m(J[2]), m(J[6]), -40, "c"); dim(m(J[6]), m(J[8]), -40, "d")
dim(m(J[6]), m(J[7]), 46, "f"); dim(m(J[4]), m(J[7]), 60, "g"); dim(m(J[7]), m(J[9]), -95, "h"); dim(m(J[8]), m(J[9]), 46, "j"); dim(m(J[9]), m(J["foot"]), 46, "k")
def bend(at, frm, to, letter, r=46):
    c = m(J[at]); a0 = math.atan2(c[1] - m(J[frm])[1], c[0] - m(J[frm])[0]); a1 = math.atan2(m(J[to])[1] - c[1], m(J[to])[0] - c[0])
    L(c, (c[0] + 70 * math.cos(a0), c[1] + 70 * math.sin(a0)), "#999", 1, "4 4")
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; pts = [(c[0] + r * math.cos(a0 + da * i / 30), c[1] + r * math.sin(a0 + da * i / 30)) for i in range(31)]
    o.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '" fill="none" stroke="#b3261e" stroke-width="1.5"/>')
    tag((c[0] + (r + 16) * math.cos(a0 + da / 2), c[1] + (r + 16) * math.sin(a0 + da / 2)), letter)
bend(6, 2, 8, "e"); bend(7, 4, 9, "i")
T(40, 1066, "Lengths are centre to centre of the holes. Bars drawn 7.5 mm wide. E is the servo horn.", 13, "#555")
T(40, 948, "Suggested forks and tongues (thick ring = the fork, in its part's colour):", 14, "#222", "bold")
for i, t in enumerate(["joint 2: a block on the body; B screws onto its face", "joint 4: F lies on the horn's face (the horn can't be forked)",
                       "joints 6 and 7: D is the fork at both ends; B and F are tongues", "joints 8 and 9: G is the fork at both ends; B and F are tongues",
                       "So B and F are tongue-only parts, D and G fork-only parts."]):
    T(40, 970 + i * 19, t, 13, "#333" if i < 4 else "#222", "normal" if i < 4 else "bold")
# ---------------------------------------------------------------- 2. one bar end, enlarged
panel(900, 70, 430, 470, "2. A tongue end, and a cut through a joint")
S2, cx, cy = 17, 1080, 196
w2 = WB * S2
o.append(f'<path d="M{cx-150},{cy-w2/2:.1f} L{cx},{cy-w2/2:.1f} A{w2/2:.1f},{w2/2:.1f} 0 0 1 {cx},{cy+w2/2:.1f} L{cx-150},{cy+w2/2:.1f}" fill="#8e44ad" fill-opacity="0.15" stroke="#8e44ad" stroke-width="2"/>')
hexr = 5.0 / math.sqrt(3) * S2
o.append('<polygon points="' + " ".join(f"{cx + hexr*math.cos(math.radians(30+60*i)):.1f},{cy + hexr*math.sin(math.radians(30+60*i)):.1f}" for i in range(6)) + '" fill="none" stroke="#555" stroke-width="1.5" stroke-dasharray="5 4"/>')
C((cx, cy), 1.35 * S2, "white", "#222", 2)
dim((cx - 150, cy - w2 / 2), (cx - 150, cy + w2 / 2), 40, "m")
dim((cx - 1.35 * S2, cy), (cx + 1.35 * S2, cy), -12, "p")
L((cx, cy), (cx + w2 / 2 * math.cos(-0.7), cy + w2 / 2 * math.sin(-0.7)), "#b3261e", 1.5); tag((cx + w2 / 2 * math.cos(-0.7) + 22, cy + w2 / 2 * math.sin(-0.7) - 10), "r")
fl = 2.5 * S2; dim((cx - fl, cy + 60), (cx + fl, cy + 60), 0, "q")
L((cx - fl, cy + hexr * 0.5), (cx - fl, cy + 60), "#999", 1); L((cx + fl, cy + hexr * 0.5), (cx + fl, cy + 60), "#999", 1)
T(cx - 150, cy + 86, "tongue end from the side, 3.4×; dashed: the nut pocket (in a cheek)", 12, "#555")
# cut through a fork joint, along the screw
Sc, X1, Y1 = 12.5, 1010, 330
rect = lambda x, y, w, h, fill, st="#222", dash="": o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{st}" stroke-width="1.5"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
layers = [("cheek", 3.5, COL["D"]), ("play", 0.2, None), ("tongue", 5.0, COL["B"]), ("play", 0.2, None), ("cheek", 3.5, COL["D"])]
yy = Y1; tops = []
for name, t, col in layers:
    if col: rect(X1, yy, 190, t * Sc, col + "33", col)
    tops.append(yy); yy += t * Sc
# screw: button head on top, shank through, nut in a pocket in the bottom cheek
rect(X1 + 95 - 2.2 * Sc, Y1 - 1.4 * Sc, 4.4 * Sc, 1.4 * Sc, "#bbb")
rect(X1 + 95 - 1.25 * Sc, Y1, 2.5 * Sc, 12.0 * Sc, "#ccc")
rect(X1 + 95 - 2.5 * Sc, Y1 + 12.4 * Sc - 2.0 * Sc, 5.0 * Sc, 2.0 * Sc, "#999")
T(X1 + 200, tops[0] + 26, "cheek w", 12, COL["D"], "bold"); T(X1 + 200, tops[2] + 36, "tongue u", 12, COL["B"], "bold"); T(X1 + 200, tops[4] + 26, "cheek w", 12, COL["D"], "bold")
T(X1 + 200, tops[4] + 40, "nut in its pocket", 11, "#555")
dim((X1 - 6, Y1), (X1 - 6, Y1 + 12.4 * Sc), 30, "12.4")
dim((X1 + 95 + 2.2 * Sc, Y1 - 1.4 * Sc), (X1 + 95 + 2.2 * Sc, Y1 + 12.0 * Sc), -150, "x")
tag((X1 + 120, tops[1] + 2), "s")
# ---------------------------------------------------------------- 3. from above: how far out each part sits
panel(1350, 70, 430, 470, "3. From above: distance out from the body")
S3, X0, Y0 = 6.2, 1430, 150
ta = lambda x, d: (X0 + x * S3, Y0 + d * S3)
L(ta(-8, 0), ta(40, 0), "#999", 2); T(ta(-8, 0)[0], ta(-8, 0)[1] - 8, "body side", 12, "#666")
for name, a_, b_ in (("E", 1, 4), ("B", 2, 6), ("B", 6, 8), ("F", 4, 7), ("D", 6, 7), ("F", 7, 9), ("G", 8, 9), ("G", 9, "foot")):
    L(ta(J[a_][0], DEP[a_]), ta(J[b_][0], DEP[b_]), COL[name], 6, op=0.8)
for k in (1, 2, 4, 6, 7, 8, 9, "foot"):
    C(ta(J[k][0], DEP[k]), 4 if k != "foot" else 6, "white" if k != "foot" else COL["G"], "#222", 1.5)
GROUPS = {}   # each distinct distance out, with the joints that sit there
for k in (4, 6, 7, 8, 9, "foot"): GROUPS.setdefault(DEP[k], []).append(k)
TAGS = [(d, f"t{i + 1}", js) for i, (d, js) in enumerate(sorted(GROUPS.items()))]
jn = lambda js: " and ".join("the foot" if j == "foot" else str(j) for j in js)
for d, lab, _ in TAGS:
    L(ta(36, d), ta(44, d), "#b3261e", 1.5); tag((ta(44, d)[0] + 26, ta(44, d)[1]), lab)
    L(ta(-6, d), ta(36, d), "#ccc", 1, "3 4")
T(1366, 470, "   ".join(f"{lab}: {'joint' if len(js) == 1 and js[0] != 'foot' else 'joints' if len(js) > 1 else ''} {jn(js)}".replace("  ", " ") for _, lab, js in TAGS), 12, "#555")
T(1366, 490, "measured from the body side to the bar's centre line", 13, "#555")
T(1366, 510, "a fork end is 12.4 across: 3.5 + 0.2 + 5 + 0.2 + 3.5", 13, "#555")
# ---------------------------------------------------------------- 4. corner view
panel(900, 560, 430, 520, "4. Corner view")
c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))
raw = lambda x, y, z: ((x - y) * c30, (x + y) * s30 - z)
pts = [raw(J[k][0], DEP[k], J[k][1]) for k in J] + [raw(-8, 0, 25), raw(30, 0, -14)]
bx0, bx1 = min(p[0] for p in pts), max(p[0] for p in pts); by0, by1 = min(p[1] for p in pts), max(p[1] for p in pts)
S4 = min(380 / (bx1 - bx0), 430 / (by1 - by0)); IX, IY = 1115 - (bx0 + bx1) / 2 * S4, 830 - (by0 + by1) / 2 * S4
iso = lambda x, y, z: (IX + (x - y) * c30 * S4, IY + ((x + y) * s30 - z) * S4)
bp = [iso(-8, 0, -14), iso(30, 0, -14), iso(30, 0, 25), iso(-8, 0, 25)]
o.append('<polygon points="' + " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in bp) + '" fill="#888" fill-opacity="0.12" stroke="#aaa"/>')
for name, a_, b_ in sorted((("E", 1, 4), ("B", 2, 6), ("B", 6, 8), ("F", 4, 7), ("D", 6, 7), ("F", 7, 9), ("G", 8, 9), ("G", 9, "foot")), key=lambda t: DEP[t[1]] + DEP[t[2]]):
    L(iso(J[a_][0], DEP[a_], J[a_][1]), iso(J[b_][0], DEP[b_], J[b_][1]), COL[name], 7)
for k in (1, 2, 4, 6, 7, 8, 9):
    L(iso(J[k][0], DEP[k] - 4, J[k][1]), iso(J[k][0], DEP[k] + 5, J[k][1]), "#333", 3); C(iso(J[k][0], DEP[k], J[k][1]), 4, "white", "#222", 1.5)
C(iso(J["foot"][0], DEP["foot"], J["foot"][1]), 6, COL["G"], "#222")
# ---------------------------------------------------------------- 5. the letters
panel(1350, 560, 430, 520, "5. The letters")
rows = [("a", "horn E, joint 1 → 4", "6.5"), ("b", "joint 2 above the shaft", "25"), ("c", "B, joint 2 → 6", f"{P['B26']:g}"), ("d", "B, joint 6 → 8", f"{P['B68']:g}"),
        ("e", "bend in B at joint 6", f"{abs(P['bendB']):g}°"), ("f", "D, joint 6 → 7", f"{P['D']:g}"), ("g", "F, joint 4 → 7", f"{P['F47']:g}"), ("h", "F, joint 7 → 9 (spring)", f"{P['F79']:g}"),
        ("i", "bend in F at joint 7", f"{abs(P['bendF']):g}°"), ("j", "G, joint 8 → 9", f"{P['G']:g}"), ("k", "G, joint 9 → foot", f"{P['Gfoot']:g}"),
        ("m", "bar width", "≥ 5, aim 7.5"), ("n", "bar thickness", "7.5"), ("p", "hole, turning joint", "2.8"), ("r", "end radius = m ÷ 2", "3.75"), ("u", "tongue thickness", "5"), ("w", "fork cheek, each", "3.5"),
        ("q", "nut pocket, across flats", "5.0"), ("y", "nut pocket depth", "2.0"), ("s", "play, each side of the tongue", "0.2"), ("x", "screw length (M2.5 button head, head sunk 0.5)", "12"),
        (f"t1–t{len(TAGS)}", "distance out from body", ", ".join(f"{d:g}" for d, _, _ in TAGS)), ("v", "spring travel", "5")]
for i, (l, what, val) in enumerate(rows):
    y = 604 + i * 20.2; T(1368, y, l, 13, "#b3261e", "bold"); T(1420, y, what, 13, "#333"); T(1764, y, val, 13, "#222" if "?" not in val else "#b3261e", "bold", "end")
T(30, 44, "MOCK-UP 27 — the front leg (leg 4) as a diagram: every measurement has a letter", 25, "#222", "bold")
T(1770, 44, "values from your simulator (2026-12-07, servos 25 apart)", 15, "#b3261e", "bold", "end")
open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="white"/>' + "\n".join(o) + "</svg>")
