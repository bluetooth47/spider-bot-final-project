# Aggregate the legs-vs-static sweep (p07): minimum distance per (leg, side, leg part, static part) over the turn.
import json, glob, collections, sys
rows = []
for f in sorted(glob.glob("/tmp/fable-review/out/static_leg*.jsonl")):
    rows += [json.loads(l) for l in open(f) if l.strip()]
print("rows", len(rows), "legs", sorted(set(r["leg"] for r in rows)), "poses per leg", {k: len(set(r["pose"] for r in rows if r["leg"] == k)) for k in sorted(set(r["leg"] for r in rows))})
best = {}; pen = collections.defaultdict(list)
for r in rows:
    k = (r["leg"], r["side"], r["part"], r["stat"])
    if k not in best or r["d"] < best[k]["d"]: best[k] = r
    if r["pen"]: pen[k].append((r["pose"], r["pen"], round(r["depth"], 3)))
print("## penetrations (samples of the leg part inside the static part)")
for k, v in sorted(pen.items()): print("  ", k, "poses", len(v), "first", v[:6], "max depth", max(x[2] for x in v))
if not pen: print("   none")
print("## minimum distance per pair (under 6.5), sorted")
for k, r in sorted(best.items(), key=lambda kv: kv[1]["d"]):
    if r["d"] < 6.5: print("   leg %d side %s %-6s - %-18s min %.3f at pose %3d at %s" % (k[0], k[1], k[2], k[3], r["d"], r["pose"], [round(x, 2) for x in r["at"]]))
print("## horn E against everything (all ranges)")
for k, r in sorted(best.items(), key=lambda kv: kv[1]["d"]):
    if k[2] == "E": print("   leg %d side %s E - %-18s min %.3f at pose %3d at %s" % (k[0], k[1], k[3], r["d"], r["pose"], [round(x, 2) for x in r["at"]]))
