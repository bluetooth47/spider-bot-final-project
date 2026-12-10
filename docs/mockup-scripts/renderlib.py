import base64, math, os, sys
def catmull(xs, ys, x):
    n = len(xs)
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    i = max(j for j in range(n - 1) if xs[j] <= x)
    t = (x - xs[i]) / (xs[i + 1] - xs[i])
    p0, p1, p2, p3 = ys[max(i - 1, 0)], ys[i], ys[i + 1], ys[min(i + 2, n - 1)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)

PX   = [61.5, 63.5, 66,   70,   75,   80,   86,   92,   95.5, 97.2, 98]
TOP  = [14,   15,   17.5, 20.5, 22.4, 23.2, 23.5, 23.7, 23.8, 23.4, 22.6]
BOT  = [8,    7,    5,    3.2,  2.4,  2.0,  2.0,  2.0,  2.3,  3.0,  3.8]
HW   = [6,    7,    11,   15,   17.2, 18.4, 19,   19.3, 19.2, 18.4, 17.2]
FACE_X = 98.0
DX, DZ = -7.0, -3.5      # board stack moved back and down from the first placement

def ellipsoid(c, r, col, nu=16, nv=10):
    pts = lambda u, v: (c[0] + r[0] * math.cos(v) * math.cos(u), c[1] + r[1] * math.cos(v) * math.sin(u), c[2] + r[2] * math.sin(v))
    quads = []
    for i in range(nu):
        for j in range(nv):
            u0, u1 = 2 * math.pi * i / nu, 2 * math.pi * (i + 1) / nu
            v0, v1 = -math.pi / 2 + math.pi * j / nv, -math.pi / 2 + math.pi * (j + 1) / nv
            quads.append(([pts(u0, v0), pts(u1, v0), pts(u1, v1), pts(u0, v1)], col))
    return quads

def tube(pts, rads, col, nu=12):
    """A tapering round tube through a polyline, with ellipsoid joints."""
    quads = []
    for (p, ra), (q, rb) in zip(zip(pts, rads), zip(pts[1:], rads[1:])):
        d = [q[i] - p[i] for i in range(3)]
        L = math.sqrt(sum(v * v for v in d)); d = [v / L for v in d]
        a = [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0]
        u = cross(d, a); un = norm(u); v = cross(d, un)
        def ring(c, r): return [tuple(c[i] + r * (math.cos(2 * math.pi * k / nu) * un[i] + math.sin(2 * math.pi * k / nu) * v[i]) for i in range(3)) for k in range(nu)]
        A, B = ring(p, ra), ring(q, rb)
        for k in range(nu):
            quads.append(([A[k], A[(k + 1) % nu], B[(k + 1) % nu], B[k]], col))
    for p, r in zip(pts, rads):
        quads += ellipsoid(p, (r, r, r), col, 10, 6)
    return quads

def disc(c, r, col, axis="x", n=28, out=0.0):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        if axis == "x": pts.append((c[0] + out, c[1] + r * math.cos(a), c[2] + r * math.sin(a)))
    return [(pts, col)]

# ---------------------------------------------------------------- render
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a):
    l = math.sqrt(sum(v * v for v in a)) or 1; return [v / l for v in a]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
LIGHT = norm([0.7, -0.55, 0.9])

def hexrgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def shade(col, k):
    r, g, b = hexrgb(col); return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * k))) for v in (r, g, b))

class View:
    def __init__(self, c, up=(0, 0, 1), right=None):
        self.c = norm(list(c))
        f = [-v for v in self.c]
        if right:
            self.r, self.u = norm(list(right)), norm(list(up))
        else:
            self.r = norm(cross(f, list(up))); self.u = cross(self.r, f)
    def p(self, P): return dot(P, self.r), -dot(P, self.u)
    def depth(self, P): return dot(P, self.c)

def render(view, groups, ox, oy, S, out, origin=(0, 0)):
    for quads in groups:
        items = []
        for poly, col in quads:
            n = norm(cross([poly[1][i] - poly[0][i] for i in range(3)], [poly[-1][i] - poly[0][i] for i in range(3)]))
            if poly is not None and len(poly) > 4:   # flat cap / disc: centroid normal
                c = [sum(p[i] for p in poly) / len(poly) for i in range(3)]
                n = norm(cross([poly[1][i] - c[i] for i in range(3)], [poly[0][i] - c[i] for i in range(3)]))
            back = dot(n, view.c) < 0
            if back: n = [-v for v in n]
            if col == "felt": col = "#e88cbc"
            if col == "brim": col = "#b8578d" if back else "#ec96c3"
            k = 0.42 + 0.68 * max(0.0, dot(n, LIGHT))
            d = sum(view.depth(p) for p in poly) / len(poly)
            pts = [view.p(p) for p in poly]
            items.append((d, pts, shade(col, k)))
        items.sort(key=lambda t: t[0])
        for d, pts, fill in items:
            s = " ".join(f"{ox + (x - origin[0]) * S:.1f},{oy + (y - origin[1]) * S:.1f}" for x, y in pts)
            out.append(f'<polygon points="{s}" fill="{fill}" stroke="{fill}" stroke-width="0.7" stroke-linejoin="round"/>')

# ---------------------------------------------------------------- drawing helpers
def img(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()
out = []
ASK, INK, DIM = "#c0392b", "#222", "#1f4e9a"
def text(x, y, s, size=14, anchor="start", color=INK, weight="normal"):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>')
def line(x1, y1, x2, y2, col=DIM, w=1.2, dash=None, marker=False):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    mk = ' marker-start="url(#a)" marker-end="url(#a)"' if marker else ""
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}"{da}{mk}/>')
def rect2(x0, y0, x1, y1, col, dash="6 4", w=1.6, label=None, lx=None, ly=None):
    out.append(f'<rect x="{min(x0, x1):.1f}" y="{min(y0, y1):.1f}" width="{abs(x1 - x0):.1f}" height="{abs(y1 - y0):.1f}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>')

def ortho(view, origin, ox, oy, S):
    """Map a model point to the page for an axis view."""
    def m(P):
        x, y = view.p(P); return ox + (x - origin[0]) * S, oy + (y - origin[1]) * S
    return m

DEFS = []
TITLES = []
def panel(x, y, w, h, title):
    cid = f"c{len(DEFS)}"
    DEFS.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f7f7f5" stroke="#ddd"/>')
    TITLES.append((x + 10, y + 22, title))
    return cid
def clipped(cid, fn):
    out.append(f'<g clip-path="url(#{cid})">'); fn(); out.append('</g>')

