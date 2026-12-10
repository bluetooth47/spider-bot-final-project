def circle3(p1, p2, p3):
    a, b = p2 - p1, p3 - p1; n = a.cross(b); nn = n.Length ** 2
    c = p1 + (b * a.dot(a) * 1.0).cross(n) * 0  # placeholder replaced below
    # circumcentre in 3D
    c = p1 + ((n.cross(a)) * b.dot(b) + (b.cross(n)) * a.dot(a)) * (1 / (2 * nn))
    n.normalize(); return c, n, (c - p1).Length
def hole_axes(s, r0=2.05, tol=0.02):
    axes = []
    for f in s.Faces:
        if f.Surface.__class__.__name__ != "Cylinder": continue
        for e in f.Edges:
            if e.Curve.__class__.__name__ != "Circle": continue
            u0, u1 = e.ParameterRange
            c, n, r = circle3(e.valueAt(u0), e.valueAt(u0 + (u1 - u0) / 2), e.valueAt(u1 - (u1 - u0) * 1e-3 if u1 - u0 > 6.2 else u1))
            if abs(r - r0) > tol: continue
            if not any(abs(abs(n.dot(b)) - 1) < 1e-6 and ((c - p) - b * (c - p).dot(b)).Length < 1e-4 for p, b in axes): axes.append((c, n))
    return axes
