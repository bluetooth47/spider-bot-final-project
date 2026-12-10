"""Mock-up 22: one leg with every bar lettered and every joint numbered, horn driving the
blue bar through its own bar. Placeholder lengths; every pose is solved. SVG to argv[1]."""
import math, sys
sys.path.insert(0, "/tmp/spoide-mockup")
import renderlib as R
from renderlib import out

# ---- placeholder geometry (leg plane, mm; X forward, Z up; servo shaft at the origin)
P_SHAFT = (0.0, 0.0)          # joint 1: servo shaft (drives the horn)
P_TOP = (-4.0, 29.0)          # joint 2: top link's pivot on the body top
P_LOW = (-4.0, 6.0)           # joint 3: bottom link's pivot (on the body / servo) -- a guess, see question
HORN = 7.0                    # bar E
TOP = 24.0                    # bar B
LOW = 24.0                    # bar C
BLUE = 23.0                   # bar D, the blue bar, from B's end down to C's end
ROD = 22.0                    # bar F, horn end -> blue bar
ROD_AT = 0.45                 # where on D bar F attaches (0 = top end, 1 = bottom end)
FOOT = 34.0                   # D carried on below C's end, toward a foot

def circ_int(c0, r0, c1, r1, near):
    dx, dy = c1[0] - c0[0], c1[1] - c0[1]; d = math.hypot(dx, dy)
    if d == 0 or d > r0 + r1 or d < abs(r0 - r1): return None
    a = (r0 * r0 - r1 * r1 + d * d) / (2 * d); h = math.sqrt(max(0.0, r0 * r0 - a * a))
    mx, my = c0[0] + a * dx / d, c0[1] + a * dy / d
    ps = ((mx + h * dy / d, my - h * dx / d), (mx - h * dy / d, my + h * dx / d))
    return min(ps, key=lambda p: math.dist(p, near))

def fourbar(phi, nearB):
    """Bottom link at angle phi: returns its end, the top link's end, and the rod attachment."""
    Cend = (P_LOW[0] + LOW * math.cos(phi), P_LOW[1] + LOW * math.sin(phi))
    Bend = circ_int(Cend, BLUE, P_TOP, TOP, nearB)
    if Bend is None: return None
    att = (Bend[0] + (Cend[0] - Bend[0]) * ROD_AT, Bend[1] + (Cend[1] - Bend[1]) * ROD_AT)
    return Cend, Bend, att

def solve(theta, phi0, nearB):
    """Find phi so the rod length closes the loop, starting from the last pose."""
    H = (P_SHAFT[0] + HORN * math.cos(theta), P_SHAFT[1] + HORN * math.sin(theta))
    def err(phi):
        r = fourbar(phi, nearB)
        return None if r is None else math.dist(r[2], H) - ROD
    best = None
    for k in range(-60, 61):
        phi = phi0 + k * 0.004
        e = err(phi)
        if e is not None and (best is None or abs(e) < abs(best[1])): best = (phi, e)
    phi = best[0]
    Cend, Bend, att = fourbar(phi, nearB)
    ux, uy = (Cend[0] - Bend[0]) / BLUE, (Cend[1] - Bend[1]) / BLUE
    F = (Cend[0] + ux * FOOT, Cend[1] + uy * FOOT)
    return dict(H=H, C=Cend, B=Bend, att=att, F=F, phi=phi, err=best[1])

def run(n=72):
    phi, nearB = math.radians(-8), (P_TOP[0] + TOP, P_TOP[1])
    # settle the first pose with a wide search
    poses = []
    for i in range(n + 1):
        p = solve(2 * math.pi * i / n, phi, nearB)
        phi, nearB = p["phi"], p["B"]
        poses.append(p)
    return poses

POSES = run(96)
MAXERR = max(abs(p["err"]) for p in POSES)

# ---- drawing
COL = {"A": "#6b6b6b", "B": "#1e8449", "C": "#b9770e", "D": "#2471a3", "E": "#d0141e", "F": "#8e44ad"}
def L(p, q, col, w=6, dash=None, op=1.0):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da} opacity="{op}"/>')
def C(p, r, fill="white", col="#222", w=2):
    out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>')
def T(x, y, s, size=15, col="#222", anchor="start", weight="normal"):
    R.text(x, y, s, size, anchor, col, weight)
def tag(p, letter):
    out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="15" fill="{COL[letter]}"/>')
    T(p[0], p[1] + 6, letter, 18, "white", "middle", "bold")
def num(p, n_, dx=-22, dy=-12):
    out.append(f'<rect x="{p[0] + dx - 11:.1f}" y="{p[1] + dy - 13:.1f}" width="22" height="20" rx="4" fill="#222"/>')
    T(p[0] + dx, p[1] + dy + 3, str(n_), 13, "white", "middle", "bold")
def ground(p):
    out.append(f'<path d="M{p[0]-14:.1f},{p[1]+10:.1f} h28" stroke="#666" stroke-width="2"/>')
    for k in range(5): out.append(f'<path d="M{p[0]-12+k*6:.1f},{p[1]+10:.1f} l-5,7" stroke="#666" stroke-width="1.5"/>')

def leg(ox, oy, S, p, big=True, path=True):
    m = lambda q: (ox + q[0] * S, oy - q[1] * S)
    if path:
        pts = " ".join(f"{m(q['F'])[0]:.1f},{m(q['F'])[1]:.1f}" for q in POSES)
        out.append(f'<polyline points="{pts}" fill="none" stroke="#8e44ad" stroke-width="{2 if big else 1.4}" stroke-dasharray="4 4" opacity="0.7"/>')
    s1, s2, s3 = m(P_SHAFT), m(P_TOP), m(P_LOW)
    h, c, b, a, f = m(p["H"]), m(p["C"]), m(p["B"]), m(p["att"]), m(p["F"])
    w = 1.0 if big else 0.6
    L(s2, s3, COL["A"], 4 * w, "10 6"); L(s3, s1, COL["A"], 4 * w, "10 6")   # A: the body
    L(c, f, COL["D"], 5 * w, "7 5", 0.6)                                      # D carried on to a foot
    L(s2, b, COL["B"], 8 * w)                                                 # B: top link
    L(s3, c, COL["C"], 8 * w)                                                 # C: bottom link
    L(b, c, COL["D"], 8 * w)                                                  # D: blue bar
    L(a, h, COL["F"], 7 * w)                                                  # F: horn -> blue bar
    L(s1, h, COL["E"], 9 * w)                                                 # E: horn
    for q in (s1, s2, s3): ground(q)
    for q in (s1, s2, s3, h, c, b, a): C(q, 6 * w)
    C(s1, 2.5 * w, "#222", "#222", 1)
    C(f, 6 * w, "#8e44ad", "#8e44ad")
    if big:
        mid = lambda u, v, t=0.5: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
        tag((s2[0] - 60, (s2[1] + s1[1]) / 2), "A")
        tag(mid(s2, b), "B"); tag(mid(s3, c, 0.55), "C"); tag(mid(b, a, 0.5), "D")
        tag(mid(s1, h, 0.5), "E"); tag(mid(a, h), "F")
        for k, (q, dx, dy) in enumerate(((s1, 26, 30), (s2, -26, -14), (s3, -30, 4), (h, 26, 22), (a, 26, -6), (b, 26, -10), (c, 26, 26)), 1):
            num(q, k, dx, dy)
        T(f[0] + 14, f[1] + 5, "foot (for now: D carried on)", 14, "#8e44ad", weight="bold")

W = 2000
T(30, 42, "MOCK-UP 22 — ONE LEG, EVERY BAR LETTERED: the horn drives the blue bar through its own bar", 24, weight="bold")
T(30, 68, "Correct me by letter and number. Lengths are placeholders; every pose is solved (the loop closes to within "
          f"{MAXERR:.2f} mm).", 14, "#444")

out.append('<rect x="30" y="85" width="1000" height="900" fill="#f7f7f5" stroke="#ddd"/>')
T(42, 112, "One leg, from the side of the spider (front is to the right)", 16, weight="bold")
leg(560, 470, 9.0, POSES[12])

out.append('<rect x="1050" y="85" width="920" height="900" fill="#f7f7f5" stroke="#ddd"/>')
T(1062, 112, "One turn of the horn, every 45°", 16, weight="bold")
for i in range(8):
    p = POSES[i * 12]
    cx, cy = 1050 + 150 + (i % 4) * 215, 85 + 210 + (i // 4) * 420
    leg(cx, cy, 3.6, p, big=False)
    T(cx, cy + 205, f"horn at {i * 45}°", 14, "#d0141e", "middle", "bold")

ky = 1020
T(30, ky, "Key — what I think each bar is:", 18, weight="bold")
rows = [("A", "the body itself (fixed). Joints 1, 2 and 3 are on it."),
        ("B", "top link: pivots on the body top at joint 2."),
        ("C", "bottom link: pivots at joint 3, near the servo.  ← my guess: where does it really pivot?"),
        ("D", "the blue bar: joins the ends of B (joint 6) and C (joint 7). Carried on down to a foot for now."),
        ("E", "the servo horn: turns about the servo shaft, joint 1. (Now counted as a bar.)"),
        ("F", "the new bar: from the end of the horn (joint 4) to the blue bar D (joint 5).")]
for i, (k, t) in enumerate(rows):
    y = ky + 34 * (i + 1)
    out.append(f'<circle cx="48" cy="{y - 6}" r="13" fill="{COL[k]}"/>')
    T(48, y, k, 16, "white", "middle", "bold")
    T(72, y, t, 16)
qy = ky + 34 * 8
T(30, qy, "Tell me:", 18, R.ASK, weight="bold")
qs = ["1  Is A–F right? Especially: does the bottom link C exist, and where is its pivot (joint 3): on the servo, on the body, or on the shaft?",
      "2  Where on the blue bar D does F attach (joint 5)? I put it a little under halfway.",
      "3  Then the next problems, by letter: which bars come next, and which one ends at the foot."]
for i, q in enumerate(qs):
    T(30, qy + 30 * (i + 1), q, 16, R.ASK)

H = qy + 30 * 5
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       f'<rect width="{W}" height="{H}" fill="white"/>'] + out + ["</svg>"]
open(sys.argv[1], "w").write("\n".join(svg))
