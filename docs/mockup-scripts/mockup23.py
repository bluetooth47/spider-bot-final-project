"""Mock-up 23: six-bar leg as corrected: no C, F joins at 7, B and F carried on to the leg G."""
import math, sys, json
sys.path.insert(0, "/tmp/spoide-mockup")
import renderlib as R
from renderlib import out
from legsolve import sweep, P1, P2

L = json.load(open("/tmp/spoide-mockup/leg_params.json"))
POSES = sweep(L, 96)
assert POSES, "leg locks"

COL = {"A": "#6b6b6b", "B": "#1e8449", "D": "#2471a3", "E": "#d0141e", "F": "#8e44ad", "G": "#e67e22"}
def Ln(p, q, col, w=6, dash=None, op=1.0):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da} opacity="{op}"/>')
def Ci(p, r, fill="white", col="#222", w=2):
    out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>')
def T(x, y, s, size=15, col="#222", anchor="start", weight="normal"):
    R.text(x, y, s, size, anchor, col, weight)
def tag(p, letter):
    out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="15" fill="{COL[letter]}"/>')
    T(p[0], p[1] + 6, letter, 18, "white", "middle", "bold")
def num(p, n_, dx, dy):
    out.append(f'<rect x="{p[0] + dx - 11:.1f}" y="{p[1] + dy - 13:.1f}" width="22" height="20" rx="4" fill="#222"/>')
    T(p[0] + dx, p[1] + dy + 3, str(n_), 13, "white", "middle", "bold")
def ground(p):
    out.append(f'<path d="M{p[0]-14:.1f},{p[1]+10:.1f} h28" stroke="#666" stroke-width="2"/>')
    for k in range(5): out.append(f'<path d="M{p[0]-12+k*6:.1f},{p[1]+10:.1f} l-5,7" stroke="#666" stroke-width="1.5"/>')

def leg(ox, oy, S, p, big=True):
    m = lambda q: (ox + q[0] * S, oy - q[1] * S)
    pts = " ".join(f"{m(q['foot'])[0]:.1f},{m(q['foot'])[1]:.1f}" for q in POSES)
    out.append(f'<polyline points="{pts}" fill="none" stroke="#e67e22" stroke-width="{2 if big else 1.4}" stroke-dasharray="4 4" opacity="0.8"/>')
    j = {k: m(v) for k, v in p.items()}
    w = 1.0 if big else 0.6
    Ln(j[1], j[2], COL["A"], 4 * w, "10 6")                  # A body
    Ln(j[2], j[8], COL["B"], 8 * w)                          # B: 2-6-8, one bar
    Ln(j[6], j[7], COL["D"], 8 * w)                          # D
    Ln(j[4], j[9], COL["F"], 8 * w)                          # F: 4-7-9, one bar
    Ln(j[8], j["foot"], COL["G"], 9 * w)                     # G: the leg, 8-9-foot
    Ln(j[1], j[4], COL["E"], 9 * w)                          # E horn
    for q in (j[1], j[2]): ground(q)
    for k in (1, 2, 4, 6, 7, 8, 9): Ci(j[k], 6 * w)
    Ci(j[1], 2.5 * w, "#222", "#222", 1)
    Ci(j["foot"], 7 * w, "#e67e22", "#e67e22")
    if big:
        mid = lambda u, v, t=0.5: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
        tag((j[2][0] - 50, (j[2][1] + j[1][1]) / 2), "A")
        tag(mid(j[2], j[6], 0.45), "B"); tag(mid(j[6], j[7], 0.5), "D"); tag(mid(j[1], j[4], 0.5), "E")
        tag(mid(j[7], j[9], 0.5), "F"); tag(mid(j[9], j["foot"], 0.5), "G")
        for k, dx, dy in ((1, -26, 26), (2, -26, -14), (4, 24, 26), (6, 0, -22), (7, -26, 4), (8, 24, -16), (9, 26, 20)):
            num(j[k], k, dx, dy)
        T(j["foot"][0] + 14, j["foot"][1] + 22, "foot", 15, "#e67e22", weight="bold")

W = 2000
T(30, 42, "MOCK-UP 23 — ONE LEG, CORRECTED: no C; F joins D at 7; B and F carried on to the leg G", 24, weight="bold")
T(30, 68, "Six bars, seven joints, one servo: exactly one way to move, so nothing flops. Lengths are placeholders found by a search "
          "for ones that let the horn turn all the way round.", 14, "#444")
out.append('<rect x="30" y="85" width="1000" height="980" fill="#f7f7f5" stroke="#ddd"/>')
T(42, 112, "One leg, from the side of the spider (front is to the right). Orange dotted: the foot's path.", 16, weight="bold")
leg(420, 420, 8.2, POSES[20])
out.append('<rect x="1050" y="85" width="920" height="980" fill="#f7f7f5" stroke="#ddd"/>')
T(1062, 112, "One turn of the horn, every 45°", 16, weight="bold")
for i in range(8):
    cx, cy = 1050 + 120 + (i % 4) * 225, 85 + 210 + (i // 4) * 460
    leg(cx, cy, 3.3, POSES[i * 12], big=False)
    T(cx + 40, cy + 230, f"horn at {i * 45}°", 14, "#d0141e", "middle", "bold")

ky = 1100
T(30, ky, "Key:", 18, weight="bold")
rows = [("A", "the body (fixed): joint 1 = servo shaft, joint 2 = top pivot."),
        ("B", "one bar from joint 2 through 6, carried on to 8."),
        ("D", "the blue bar, joint 6 to joint 7."),
        ("E", "the servo horn, joint 1 to joint 4."),
        ("F", "one bar from the horn's end (4) through 7, carried on to 9."),
        ("G", "the actual leg: joints 8 and 9, then on down to the foot.")]
for i, (k, t) in enumerate(rows):
    y = ky + 32 * (i + 1)
    out.append(f'<circle cx="48" cy="{y - 6}" r="13" fill="{COL[k]}"/>'); T(48, y, k, 16, "white", "middle", "bold"); T(72, y, t, 16)
xs = [q["foot"][0] for q in POSES]; zs = [q["foot"][1] for q in POSES]
T(1000, ky + 32, f"Placeholder foot path: {max(xs) - min(xs):.0f} mm stride, {max(zs) - min(zs):.0f} mm lift.", 16, "#e67e22", weight="bold")
T(1000, ky + 64, "Lengths (mm): " + ", ".join(f"{k} {L[k]:.1f}" for k in ("horn", "b6", "b8", "D", "F7", "F9", "G", "gext")), 13, "#666")
T(1000, ky + 86, "b6 = joint 2 to 6, b8 = 2 to 8, F7 = 4 to 7, F9 = 4 to 9, gext = 9 to the foot.", 13, "#666")
qy = ky + 32 * 8
T(30, qy, "Tell me:", 18, R.ASK, weight="bold")
for i, q in enumerate(["1  Is this the leg? Which joint of G is at 8, which at 9, and does the foot hang below 9 as drawn?",
                       "2  If yes, next is the simulator: every length a slider, the foot path drawn live, and a check that the horn can turn all the way."]):
    T(30, qy + 30 * (i + 1), q, 16, R.ASK)
H = qy + 30 * 4
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', f'<rect width="{W}" height="{H}" fill="white"/>'] + out + ["</svg>"]
open(sys.argv[1], "w").write("\n".join(svg))
