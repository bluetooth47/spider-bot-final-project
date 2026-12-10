import sys, json, numpy as np
sys.path.insert(0, "/home/null/Projects/spider-bot/sim"); import legcore as lc
cfg = json.load(open("/home/null/Projects/spider-bot/docs/leg-config/legs-2026-12-08-wide.json"))
names = ["1", "2", "4", "6", "7", "8", "9", "foot"]
def branches(P):
    C = lc.consts_from_settings([P]); Cb = {k: v[0] for k, v in C.items()}
    bs = np.radians(np.arange(-180, 180, 1.0)); B, F = np.meshgrid(bs, bs, indexing="ij")
    def res(q): return np.linalg.norm(q[..., 3, :] - q[..., 4, :], axis=-1) - Cb["D"], np.linalg.norm(q[..., 5, :] - q[..., 6, :], axis=-1) - Cb["G"]
    r1, r2 = res(lc.poses(Cb, 0.0, B, F)); sols = []
    for i, j in np.argwhere(np.hypot(r1, r2) < 1.5):
        b, f = B[i, j], F[i, j]
        rr = lambda b, f: np.array(res(lc.poses(Cb, 0.0, np.array(b), np.array(f))))
        for _ in range(30):
            r = rr(b, f); h = 1e-6; J = np.column_stack([(rr(b + h, f) - r) / h, (rr(b, f + h) - r) / h])
            try: d = np.linalg.solve(J, -r)
            except Exception: break
            b += d[0]; f += d[1]
        if np.abs(rr(b, f)).max() < 1e-9 and not any(abs(lc.wrap(b - s[0])) < 1e-4 and abs(lc.wrap(f - s[1])) < 1e-4 for s in sols): sols.append((b, f))
    return C, sols
out = {}
for k, leg in enumerate(cfg):
    C, sols = branches(leg["P"])
    for bi, (b0, f0) in enumerate(sols):
        for N in (120, 121, 360):
            sw = lc.sweep(C, np.array([b0]), np.array([f0]), N)
            if not sw["ok"][0]: continue
            fr = lc.frames_from_sweep(C, sw, N)[0]
            for direction in (1, -1):
                seq = fr if direction == 1 else np.concatenate([fr[:1], fr[1:][::-1]])
                frames = [{n: [float(p[i][0]), float(p[i][1])] for i, n in enumerate(names)} for p in seq]
                out.setdefault(str(k), []).append(dict(branch=bi, N=N, dir=direction, frames=frames))
json.dump(out, open("/tmp/legfix/candidates.json", "w"))
print({k: [(c["branch"], c["N"], c["dir"]) for c in v] for k, v in out.items()})
