"""Mock-up 21: one leg's linkage as described, to check understanding. SVG to argv[1].

Leg plane = XZ (parallel to the body side): X forward, Z up, origin at the servo shaft.
All lengths are PLACEHOLDERS so the drawing can move; the simulator will tune them.
"""
import math, sys
sys.path.insert(0, "/tmp/spoide-mockup")
import renderlib as R
from renderlib import View, text, out, DEFS

# ---------------------------------------------------------------- placeholder geometry
CRANK = 7.0          # link 2: horn pin offset from the shaft
COUPLER = 34.0       # link 4: crank pin -> end of the top link
ROCKER = 20.0        # link 3: top link, pivots on the body top
O2 = (0.0, 0.0)      # servo shaft
O4 = (-6.0, 29.0)    # top pivot on the body, relative to the shaft (body top edge)
EXT = 30.0           # coupler carried on past the crank pin, to show a foot path
GROUND = math.dist(O2, O4)

def circ_int(c0, r0, c1, r1, near):
    dx, dy = c1[0] - c0[0], c1[1] - c0[1]
    d = math.hypot(dx, dy)
    if d > r0 + r1 or d < abs(r0 - r1): return None
    a = (r0 * r0 - r1 * r1 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r0 * r0 - a * a))
    mx, my = c0[0] + a * dx / d, c0[1] + a * dy / d
    p1 = (mx + h * dy / d, my - h * dx / d); p2 = (mx - h * dy / d, my + h * dx / d)
    return min((p1, p2), key=lambda p: math.dist(p, near))

def pose(theta, prevB=None):
    A = (O2[0] + CRANK * math.cos(theta), O2[1] + CRANK * math.sin(theta))
    B = circ_int(A, COUPLER, O4, ROCKER, prevB or (O4[0] + ROCKER, O4[1] - 5))
    ux, uy = (A[0] - B[0]) / COUPLER, (A[1] - B[1]) / COUPLER
    F = (A[0] + ux * EXT, A[1] + uy * EXT)
    return A, B, F

def sweep(n=72, phase=0.0):
    res, B = [], None
    for i in range(n + 1):
        A, B, F = pose(phase + 2 * math.pi * i / n, B)
        res.append((A, B, F))
    return res

s_ = sorted([CRANK, COUPLER, ROCKER, GROUND])
GRASHOF = s_[0] + s_[3] <= s_[1] + s_[2]

# ---------------------------------------------------------------- drawing helpers
C_BODY, C_CRANK, C_ROCK, C_COUP, C_EXTRA = "#6b6b6b", "#d0141e", "#1e8449", "#2471a3", "#9a9a9a"
def L(p, q, col, w=5, dash=None, op=1.0):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da} opacity="{op}"/>')
def C(p, r, fill="white", col="#222", w=2):
    out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>')
def poly(pts, col, w=2, dash="3 4", fill="none"):
    s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<polyline points="{s}" fill="{fill}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
def T(x, y, s, size=15, col="#222", anchor="start", weight="normal"):
    R.text(x, y, s, size, anchor, col, weight)
def frame(x, y, w, h, title):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f7f7f5" stroke="#ddd"/>')
    T(x + 10, y + 24, title, 16, weight="bold")
def hatch_ground(p, col=C_BODY):
    out.append(f'<path d="M{p[0]-14:.1f},{p[1]+9:.1f} h28" stroke="{col}" stroke-width="2"/>')
    for k in range(5):
        out.append(f'<path d="M{p[0]-12+k*6:.1f},{p[1]+9:.1f} l-5,7" stroke="{col}" stroke-width="1.5"/>')

def leg_drawing(ox, oy, S, A, B, F, labels=True, extra=True, path=None, faint=False):
    m = lambda p: (ox + p[0] * S, oy - p[1] * S)
    o2, o4, a, b, f = m(O2), m(O4), m(A), m(B), m(F)
    if path: poly([m(p) for p in path], "#8e44ad", 2, "4 4")
    L(o2, o4, C_BODY, 4, dash="10 6")                      # link 1: the body
    if extra:
        L(a, f, C_EXTRA, 4, dash="6 5")                    # stand-in for the extra two bars
    L(o4, b, C_ROCK, 7)                                    # link 3: top link
    L(a, b, C_COUP, 7)                                     # link 4: coupler
    L(o2, a, C_CRANK, 8)                                   # link 2: horn / crank
    for p in (o2, o4): hatch_ground(p)
    for p in (o2, o4, a, b): C(p, 5)
    C(o2, 2.5, "#222", "#222", 1)
    if extra: C(f, 6, "#8e44ad", "#8e44ad")
    if labels:
        mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        q = mid(o2, o4); T(q[0] - 16, q[1], "1  body (fixed)", 16, C_BODY, "end", "bold")
        q = mid(o2, a); T(q[0] + 14, q[1] + 30, "2  servo horn = crank", 16, C_CRANK, "start", "bold")
        q = mid(o4, b); T(q[0], q[1] - 16, "3  top link (pivots on the body top)", 16, C_ROCK, "middle", "bold")
        q = mid(a, b); T(q[0] + 18, q[1] + 6, "4  joins horn to top link", 16, C_COUP, "start", "bold")
        T(o2[0] - 12, o2[1] + 34, "servo shaft", 13, "#444", "end")
        T(o4[0] - 12, o4[1] - 12, "pivot on the body top", 13, "#444", "end")
        if extra:
            q = mid(a, f); T(q[0] + 14, q[1], "+ 2 more bars (later)", 15, C_EXTRA, "start", "bold")
            T(f[0] + 12, f[1] + 5, "foot", 14, "#8e44ad", "start", "bold")

# ---------------------------------------------------------------- page
W = 2000
T(30, 42, "MOCK-UP 21 — ONE LEG: A FOUR-BAR DRIVEN BY ONE SERVO (+ two bars later). Is this what you mean?", 24, weight="bold")
T(30, 68, "Lengths are placeholders so it can move. The simulator will tune them. Every pose below is solved, so the links really close.", 14, "#444")

# 1) the leg, labelled
frame(30, 85, 900, 760, "1  One leg, seen from the side of the spider (front is to the right)")
path = [p[2] for p in sweep(120)]
A, B, F = pose(math.radians(-30))
leg_drawing(500, 430, 8.0, A, B, F, path=path)
T(60, 800, "The horn spins all the way round (continuous servo), so its pin draws a circle. The body and the top link turn that", 14, "#333")
T(60, 822, "circle into the swing of link 4. Purple dotted line: where a point carried on past the pin goes, roughly a foot path.", 14, "#333")

# 2) the motion, eight frames
frame(950, 85, 1020, 760, "2  One turn of the horn, every 45°")
for i in range(8):
    th = math.radians(i * 45)
    pts = sweep(72, 0.0)
    A_, B_, F_ = pose(th, pose(th - 0.05)[1])
    cx = 950 + 130 + (i % 4) * 245
    cy = 85 + 190 + (i // 4) * 360
    leg_drawing(cx, cy, 4.2, A_, B_, F_, labels=False, path=[p[2] for p in pts])
    T(cx, cy + 165, f"horn at {i * 45}°", 14, "#d0141e", "middle", "bold")

# 3) the side of the body: four legs, one per servo
frame(30, 865, 790, 600, "3  Side of the body: one leg per servo, four per side")
S3, ox, oy = 5.6, 170, 1240
m = lambda x, z: (ox + x * S3, oy - z * S3)
out.append(f'<path d="M{m(0,0)[0]:.1f},{m(0,0)[1]:.1f} L{m(61.5,0)[0]:.1f},{m(61.5,0)[1]:.1f} L{m(61.5,38)[0]:.1f},{m(61.5,38)[1]:.1f} Q{m(30.75,48)[0]:.1f},{m(30.75,48)[1]:.1f} {m(0,38)[0]:.1f},{m(0,38)[1]:.1f} Z" fill="#e4e4e4" stroke="#999" stroke-width="2"/>')
for k, x0 in enumerate([2.5, 17.25, 32.0, 46.75]):
    xc = x0 + 6.125
    out.append(f'<rect x="{m(x0, 30.5)[0]:.1f}" y="{m(x0, 30.5)[1]:.1f}" width="{12.25 * S3:.1f}" height="{23 * S3:.1f}" fill="#c9d8ec" stroke="#2f5fa0" stroke-width="1.5"/>')
    sub = sweep(60, math.pi * (k % 2))
    A_, B_, F_ = sub[8]
    def shift(p): return (p[0] + xc, p[1] + 13.5)
    mm = lambda p: m(*shift(p))
    poly([mm(p[2]) for p in sub], "#8e44ad", 1.5, "3 4")
    L(mm(O2), mm(O4), C_BODY, 3, "8 5")
    L(mm(A_), mm(F_), C_EXTRA, 3, "5 4")
    L(mm(O4), mm(B_), C_ROCK, 5); L(mm(A_), mm(B_), C_COUP, 5); L(mm(O2), mm(A_), C_CRANK, 6)
    for p in (O2, O4, A_, B_): C(mm(p), 3.5)
T(50, 1420, "Top-link pivots sit along the body's top edge, one per servo: so no lid on top.", 14, "#333")
T(50, 1442, "Neighbouring legs overlap here, so they need different layers, set out sideways.", 14, "#c0392b", weight="bold")

# 4) front view: where the layers go
frame(840, 865, 520, 600, "4  From the front: layers")
S4, fx, fy = 4.6, 1100, 1300
mf = lambda y, z: (fx + (y - 22.75) * S4, fy - z * S4)
out.append(f'<path d="M{mf(0,0)[0]:.1f},{mf(0,0)[1]:.1f} L{mf(45.5,0)[0]:.1f},{mf(45.5,0)[1]:.1f} L{mf(45.5,38)[0]:.1f},{mf(45.5,38)[1]:.1f} Q{mf(22.75,48)[0]:.1f},{mf(22.75,48)[1]:.1f} {mf(0,38)[0]:.1f},{mf(0,38)[1]:.1f} Z" fill="#e4e4e4" stroke="#999" stroke-width="2"/>')
for s in (-1, 1):
    wall = 0 if s < 0 else 45.5
    a, b = mf(wall, 30.5), mf(wall + s * 4.5, 7.5)
    out.append(f'<rect x="{min(a[0], b[0]):.1f}" y="{a[1]:.1f}" width="{abs(b[0] - a[0]):.1f}" height="{b[1] - a[1]:.1f}" fill="#c9d8ec" stroke="#2f5fa0"/>')
    a, b = mf(wall + s * 4.5, 19.5), mf(wall + s * 9, 7.5)
    out.append(f'<rect x="{min(a[0], b[0]):.1f}" y="{a[1]:.1f}" width="{abs(b[0] - a[0]):.1f}" height="{b[1] - a[1]:.1f}" fill="#c9d8ec" stroke="#2f5fa0"/>')
    L(mf(wall + s * 9, 13.5), mf(wall + s * 12.5, 13.5), "#555", 4)
    L(mf(wall + s * 12.5, 13.5 - 7), mf(wall + s * 12.5, 13.5 + 7), C_CRANK, 6)                 # horn plane
    L(mf(wall + s * 15.5, 6), mf(wall + s * 15.5, 41.5), C_COUP, 6)                             # coupler plane
    L(mf(wall + s * 18.5, 38), mf(wall + s * 18.5, 44), C_ROCK, 6)                              # top link plane
    L(mf(wall, 42.5), mf(wall + s * 20, 42.5), "#555", 4)                                        # pin from the body top
    C(mf(wall + s * 20, 42.5), 4)
T(fx, fy + 70, "Horn ~12.5 out, then link 4, then link 3,", 14, "#333", "middle")
T(fx, fy + 92, "on a pin from the body's top edge.", 14, "#333", "middle")

frame(1380, 865, 590, 600, "5  From a top corner")
vi = View((0.9, -1.2, 0.9))
ci = vi.p((30, 22.75, 20))
def mi(P): x, y = vi.p(P); return (1675 + (x - ci[0]) * 4.2, 1170 + (y - ci[1]) * 4.2)
def body_edges():
    pts = [(x, y, z) for x in (0, 61.5) for y in (0, 45.5) for z in (0, 40)]
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            if sum(1 for u, v in zip(a, b) if u != v) == 1: L(mi(a), mi(b), "#999", 2)
body_edges()
for k, x0 in enumerate([2.5, 17.25, 32.0, 46.75]):
    xc = x0 + 6.125
    for sgn in (-1, 1):
        wall = 0 if sgn < 0 else 45.5
        A_, B_, F_ = sweep(60, math.pi * ((k + (sgn > 0)) % 2))[10]
        Y = lambda d: wall + sgn * d
        P = lambda p, d: (p[0] + xc, Y(d), p[1] + 13.5)
        L(mi((xc, wall, 42.5)), mi(P(O4, 20)), "#555", 3)
        L(mi(P(A_, 15.5)), mi(P(F_, 15.5)), C_EXTRA, 3, "5 4")
        L(mi(P(O4, 18.5)), mi(P(B_, 18.5)), C_ROCK, 4)
        L(mi(P(A_, 15.5)), mi(P(B_, 15.5)), C_COUP, 4)
        L(mi(P(O2, 12.5)), mi(P(A_, 12.5)), C_CRANK, 5)
        C(mi(P(F_, 15.5)), 3.5, "#8e44ad", "#8e44ad")
T(1400, 1445, "Eight legs, alternate legs half a turn apart.", 14, "#333")
ny = 1505
T(30, ny, "Please check:", 17, R.ASK, weight="bold")
qs = ["A  Links 1–4 as drawn: body, horn (crank), top link pivoting on the body top, and the bar joining horn to top link. Right?",
      "B  Does the horn spin a full circle, or rock back and forth?",
      "C  Where on link 3 or link 4 do the extra two bars attach, and which one carries the foot?",
      "D  Is the top pivot directly above its servo, or offset forward or back?",
      "Then: I build the simulator (every length a slider, the foot path drawn live) before any CAD."]
for i, q_ in enumerate(qs):
    T(30, ny + 26 * (i + 1), q_, 15, R.ASK if i < 4 else "#1f4e9a")
T(1960, ny, f"placeholder lengths: horn {CRANK}, link 4 {COUPLER}, link 3 {ROCKER}, body {GROUND:.1f}  (Grashof crank-rocker: {'yes' if GRASHOF else 'NO'})", 13, "#777", "end")

H = ny + 26 * 7
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       f'<rect width="{W}" height="{H}" fill="white"/>'] + out + ["</svg>"]
open(sys.argv[1], "w").write("\n".join(svg))
