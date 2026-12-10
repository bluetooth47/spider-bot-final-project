# Aggregate the same-leg sweep: per pair, the minimum clearance and where; penetrations; in-plane minimum for lap pairs.
import json, glob, collections, sys
rows = []
for f in sorted(glob.glob("/tmp/fable-review/out/same_*Legs_*.jsonl")): rows += [json.loads(l) for l in open(f)]
by = collections.defaultdict(list)
for r in rows: by[(r["tag"], r["pair"])].append(r)
poses = collections.defaultdict(set)
for r in rows: poses[r["tag"]].add(r["pose"])
print({k: len(v) for k, v in poses.items()})
LAP = {"D-B", "D-F", "G-B", "G-F", "F-E"}
for tag in ("EndLegs", "MidLegs"):
    print("==", tag)
    for (t, pair), rs in sorted(by.items(), key=lambda kv: (kv[0][0], min((x["d"] if x["d"] is not None else 99) for x in kv[1]))):
        if t != tag: continue
        ds = [x for x in rs if x["d"] is not None]
        if not ds: print(f"   {pair:12s} never within range (> 8 mm, or > 20 for fasteners)"); continue
        m = min(ds, key=lambda x: x["d"]); pen = [x for x in rs if x.get("pen")]
        s = f"   {pair:12s} min {m['d']:.3f} at pose {m['pose']} at {[round(v,1) for v in m['at']] if m.get('at') else ''}"
        if pair in LAP:
            ip = [x for x in rs if x.get("inplane") is not None]
            if ip:
                mi = min(ip, key=lambda x: x["inplane"]); s += f" | lap pair: max of per-pose min {max(x['d'] for x in ds):.3f}; in-plane min {mi['inplane']:.3f} at pose {mi['pose']} at {[round(v,1) for v in mi['inplane_at']]}"
        if pen: s += f" | PENETRATION in {len(pen)} poses, max samples {max(x['pen'] for x in pen)}, depth {max(x.get('pen_depth',0) for x in pen):.3f}, poses {sorted(x['pose'] for x in pen)[:12]}"
        print(s)
