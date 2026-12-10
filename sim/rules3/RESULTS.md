# Round 3: "never works" rules for the six-bar leg

Date: 2026-12-07. Scripts in this folder:

- `gen3.py BATCH SECONDS SEEDBASE PREFIX`: round-2 generator (`/tmp/gen2.py`) plus rejection on rules 4–6 before the solve.
- `mine3.py mine GLOB OUT.json` / `mine3.py check RULES.json GLOB`: miner and holdout checker.
- `report3.py`: pass rates before and after the new rules.
- `rules3.json`: everything mined, with holdout counts filled in (`hold_n`, `hold_exc`).
- `allrules_zero_hit.txt`: every candidate allrules rule and whether it survived the holdout.
- `passrates.txt`: output of `report3.py`.

Data: mining set, 8 batches x 300 s, seeds 7001–7008, in `/tmp/rules3_[1-8].csv`: 60,702 legs, all passing rules 1–6.
Holdout, 7 batches x 300 s, seeds 91001–91007, in `/tmp/rules3hold_*.csv`: 26,838 legs.

Features: everything mine2 had (a<b, a+b<c, a+b<c+d over E, p2z, B26, B68, D, F47, F79, G, Gfoot, s28, s49, gmax, gmin), plus
ratios a/b > {0.33, 0.5, 0.67, 1.5, 2, 3}, bend sign and size (bend > t, < t, |bend| < t, |bend| > t, same or opposite sign,
bend differences and sums), and AND pairs among the 60 lowest-rate candidates for each label. That is 4,154 single
features plus 1,770 pairs per label.

Rule criteria: at least 200 supporting legs, exceptions at most 0.5% overall and in every one of the 8 batches, then at most
0.5% on the holdout. For `allrules` the base rate is 0.08%, so a 0.5% bar would pass everything. There a rule needs
**zero** good legs, a count expected under the base rate of at least 8 in the mining set (so a zero means something), and
zero again on the holdout. The peak population leaves out |bendB| < 20 (trivial by definition).

Notation: gmax = p2z + E, gmin = p2z − E, E = 6.5. s28 is the 2-to-8 span of bar B and s49 the 4-to-9 span of bar F (cosine rule with the bend).

## Hard rules: the final good legs (allrules)

Of the 49 zero-hit candidates, 25 failed the holdout. The table keeps the seven survivors whose combined expected count
(mining plus holdout) is at least 17. Each line is a condition under which **no** leg met every requirement.

| never all-good when | mining n (expected good) | holdout n (good) |
|---|---|---|
| F47 + G > B26 + p2z + E | 26,325 (20.4) | 11,521 (0) |
| F47 + G > D + p2z + E | 21,520 (16.7) | 9,434 (0) |
| F47 + G > D + s28 | 17,266 (13.4) | 7,600 (0) |
| F79 + G > B26 + D | 17,116 (13.3) | 7,603 (0) |
| G > D + E | 16,940 (13.1) | 7,485 (0) |
| G > B26 + p2z − 2E | 14,761 (11.4) | 6,519 (0) |
| B68 + F47 > B26 + p2z + E | 14,689 (11.4) | 6,561 (0) |

Together they rule out 64% of legs that pass rules 1–6, and lose none of the 70 good legs (47 mining, 23 holdout).
The good legs stay well inside the line. On the holdout the closest one has F47 + G 10.5 below B26 + gmax, and 6.9 below D + gmax.

Geometry: most of these say that **G must not be long compared with D and B26**. They tighten rule 5
(G < D + p2z + E) to G < D + E, and to G + F47 < D + p2z + E. No single label explains them. Inside the region legs
still turn, are clean and lift at normal or better rates. Round (1.5% against 4.7%) and peak (3–4% against 5.7%) both
still happen, but **never together**: of the 78 mining legs that were both round and peaking, 1 lay inside
F47 + G > D + gmax (by 0.4 mm), and 0 of 37 on the holdout. Our reading, not proven: a long G means bar G
swings through a wide angle about 8. Keeping the foot path free of tight corners then needs the 6-7-9-8 loop well away
from its straight positions, and that pulls 8 up toward 6, which is what kills the knee peak.

## Hard rules: individual labels

**round** (foot loop radius at least 3 mm), population = legs that turn, base 4.7%:

| never round when | mining n / exc | holdout n / exc |
|---|---|---|
| Gfoot > p2z + s28 | 594 / 0 | 240 / 1 |
| F47 > B26 + F79 and F47 > 3·F79 | 3,878 / 8 | 1,658 / 5 |
| B26 + F79 < B68 and B26 + F79 < F47 | 2,069 / 3 | 867 / 1 |
| p2z + s28 < B68 + G and B26 + F79 < F47 | 1,821 / 1 | 778 / 1 |
| p2z + s28 < B68 + G and p2z + F79 < F47 | 879 / 0 | 362 / 0 |
| B26 + gmax < G and B26 + s49 < B68 + F47 | 556 / 0 | 223 / 1 |
| p2z + F79 < F47 and p2z + gmax < G | 461 / 0 | 208 / 0 |
| D > 3·p2z and p2z + gmax < G | 290 / 0 | 153 / 0 |

Geometry: the common thread is **a short F79** (F's arm from 7 to 9) against a long F47 or B68. Joint 9 then rides close
to 7, the 6-7-9-8 loop has one link much shorter than its neighbours, and that link whips round near its dead centre,
which puts a cusp in the path of 9 and therefore of the foot. The first rule is leverage: when the foot sticks out past 9
by more than p2z + s28, any kink in G's rotation is magnified at the foot.

**peak** (knee peaks), population = legs that turn with |bendB| ≥ 20, base 6.7%:

| never peaks when | mining n / exc | holdout n / exc |
|---|---|---|
| G > 3·p2z | 454 / 0 | 190 / 0 |
| D + F47 < p2z + 2E and D + F47 < s28 + E | 1,172 / 0 | 557 / 0 |
| D + F47 < s28 and D + F47 < G + E | 795 / 0 | 331 / 0 |
| D + F47 < p2z + 2E and D + F47 < G + E | 791 / 0 | 383 / 1 |
| D + F47 < s28 and D + p2z − E < B26 | 723 / 0 | 324 / 1 |
| \|bendB\| < 40 and B68 + D < B26 | 564 / 0 | 248 / 0 |
| D + F47 < p2z + 2E and \|bendB\| < 40 | 554 / 0 | 280 / 0 |
| D + F47 < p2z + 2E and B26 > 2·D | 522 / 0 | 217 / 0 |
| D + F47 < G + E and \|bendB\| < 40 | 522 / 0 | 229 / 0 |
| D + F47 < G + E and D + F47 < Gfoot | 511 / 0 | 215 / 0 |
| \|bendB\| < 40 and s28 > 2·gmax | 470 / 0 | 220 / 0 |
| \|bendB\| < 40 and G > 3·gmin | 445 / 0 | 208 / 0 |
| D + F47 < s28 + E and B68 + gmin < F79 | 352 / 0 | 201 / 0 |
| B26 > p2z + gmax and B68 + D < B26 | 277 / 0 | 142 / 0 |

Geometry: these extend **rule 4**. Rule 4 says D + F47 must exceed p2z + E. When it clears that by less than
one more E, the 2-6-7-4 loop is nearly stretched straight while the horn points away from 2 (gap = gmax). That drags 6
down toward the line from 2 to 4, below joint 2. Pair this with a long G or a long B (s28), which also lowers 6 relative to 8, and no
leg peaks. A flat B (|bendB| < 40) puts 6 nearly on the line 2–8, so the 1 mm margin over both is lost.

**clean, ang689, lift10, assembles, turns**: no rule met the bar. The one clean candidate
(p2z > 2·s49 and bendF − bendB > 60, 231 / 0) failed the holdout with 2 exceptions in 90.

## Tendencies (not hard)

- **p2z < 2E (13) never gave a good leg**: 0 in 5,571 (expected 4.3), 0 in 2,489 on the holdout. Round 0.9%, peak 0.6%.
  The near-rule p2z > 2E is close to hard for final legs, but there are too few expected cases to call it one.
- **F47 < E is not hard**: 1 good leg in 1,931 and 2 in 879 on the holdout. Round is in fact more common there (21%).
- **|bendB| < 40**: 1 good leg in 20,536, 0 in 9,007. Peak at 20 ≤ |bendB| < 40 is 0.7% (holdout 1.05%).
- **B68 > 3·F79 → not round**: 0.29% (10 / 3,442), failed the holdout at 0.52% (8 / 1,528).
- **D + F47 < p2z + 2E → seldom peaks**: 0.31% (holdout 0.75%).
- **s28 < 2E → never round**: 0 / 205, 0 / 88 on the holdout. The support is only just at 200, so we list it here.
- **D + s49 < p2z + 2E**, **p2z < 10.8** (peak) and **gmax > 3·s28** (round) each had 0 exceptions in mining, then 1–2 on the holdout.
- 24 further allrules zero-hit candidates failed the holdout (see `allrules_zero_hit.txt`). With 47 positives, the
  zero-hit search is noisy, so any of the weaker survivors (expected 8–10) may be a false pass.

## Pass rates

| | legs | assemble | turn | allrules |
|---|---|---|---|---|
| round 2 (rules 1–3) | 37,520 | 70% | 47% | 22 (0.059%) |
| rules 1–6, mining | 60,702 | 70.2% | 49.1% | 47 (0.077%) |
| rules 1–6, holdout | 26,838 | 70.6% | 49.7% | 23 (0.086%) |
| + 7 allrules rules, mining | 21,939 | 57.8% | 41.6% | 47 (0.214%) |
| + 7 allrules rules, holdout | 9,798 | 58.6% | 41.9% | 23 (0.235%) |
| + all new rules, mining | 17,335 | 58.9% | 42.5% | 47 (0.271%) |
| + all new rules, holdout | 7,778 | 59.4% | 42.4% | 23 (0.296%) |

Rules 4–6 barely moved assembly and turning (they target the foot path and knee, not the linkage closing). They raised the
good-leg rate by about 1.3 times. The new rules cut assemble and turn rates, because they remove legs that do assemble
but can never be good. They lose no good leg and raise the good-leg density about 3.5 times over rules 1–6.
The round rules wrongly remove 11 round legs in mining and 9 on the holdout (within the 0.5% bar), but no allrules leg.
