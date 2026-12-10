# Leg-linkage optimiser

Searches the six-bar leg for the foot path in `target.json`, with every hard rule holding
over the whole 360° horn turn. Uses the venv in this folder (numpy, scipy).

## Run

```bash
cd ~/Projects/spider-bot/sim
.venv/bin/python optimise.py --quick   # about 1 minute
.venv/bin/python optimise.py           # default, about 8-10 minutes on 8 cores
.venv/bin/python verify.py 0           # independent re-check of result 0 at 720 frames
.venv/bin/python mine.py               # threshold "never works" hints from evals.csv
.venv/bin/python legcore.py --selftest # proves the geometry pre-checks never reject a working design (on a sample)
```

Options: `--target FILE`, `--top K` (how many designs to keep, default 8), `--seed S`.

Steps, in order:
1. Seeding. The presets in `presets-*.json` are taken on every assembly branch, plus flat5-style random samples.
2. A benchmark at equal evaluation budgets. The baseline (simultaneous perturbation of the best designs at four step sizes) runs against scipy differential evolution, four seeds each, in parallel.
3. Default mode only: eight more runs of whichever method won.
4. A local polish of the best distinct designs on a finer sweep.
5. A re-check at 720 frames of the polished designs, their parents and further archive entries.
   Only designs that pass are written.

## Files

| file | what |
|---|---|
| `legcore.py` | kinematics (batched numpy), never-works pre-checks, sweep, rule margins, metrics, score |
| `optimise.py` | the search |
| `verify.py` | independent pure-Python re-check, built on `legsim.py` |
| `mine.py` | learned threshold rules (hints only) |
| `target.json` | what a good foot path is, and the hard rules (edit this) |
| `results.json` | top designs with metrics, settings, branch angles, the benchmark and the run settings |
| `presets.js` | the same designs, for the simulator |
| `evals.csv` | every logged design: variables, D, G, first failing rule, all failing rules, violation, score. Infeasible designs are sampled, feasible ones are always kept |
| `never-works-hints.json` | output of `mine.py` |

## target.json

- `FLAT_TOL` (5 mm) is the spring travel. Every frame where the foot is within `FLAT_TOL` of
  its lowest point counts as stance. Stance may be split; the number of separate ground
  contacts per turn is reported as `contacts`.
- `terms`: each has an allowed range `[min, max]` (`null` means open), a `tol` and a `weight`.
  The penalty is `weight × ((distance outside the range) / tol)²`, so 0 means the target is met,
  and every term is counted in its own tolerance units. Lower total score is better.
  - `duty` is the stance share. `stride` is the horizontal extent of the stance frames.
    `lift` is the top of the loop minus the bottom.
  - `abs_tilt_deg` and `residual` come from the straight line fitted through the stance frames.
  - `speed_cv` is std/|mean| of the foot's horizontal speed over stance. `speed_wrong_sign` is
    the share of stance frames moving the wrong way.
  - `reach` is the lowest foot point below the shaft.
  - `contacts` carries a light weight only.
- `primary: true` marks the terms that drive the first 60% of each search: duty, stride and
  lift. The others count at `secondary_factor` there, then at full weight for the rest of the
  search and in the polish.
- `hard` holds the hard rules: peak margin, |bendB| ≥ 20, bar clearance (0 means "must not cross"),
  minimum loop radius, minimum lift, and ranges for the derived D and G. A design that breaks
  one is infeasible, whatever its score. Feasible always beats infeasible; infeasible designs
  are ranked by their summed violation.

Fixed by construction: E = 6.5, p2x = 0, bendG = 0, F47 = B26. The optimiser's variables are
p2z, L (= B26 = F47), the angles of bars B and F at horn 0, bendB, B68, F79, bendF and Gfoot.
D and G are measured from that pose, so every candidate assembles at 0°.

## The objective (user, 2026-12-07)

- **Joint 2 is fixed at (0, 25).** `legcore.BOUNDS` pins p2z, and the old presets and earlier
  results are re-assembled with joint 2 moved there, keeping their bar lengths.
- **Distance in the band.** This is the horizontal extent of the longest continuous stance run
  inside `FLAT_TOL`, called `stride` in the code.
  - Below 30 mm the design is infeasible (`hard.stride_min_mm`).
  - Above 30 mm it is scored as a decreasing reward, `10 · exp(−(stride − 30) / 7)`. That gives
    10 at 30 mm, 2.4 at 40, 0.57 at 50 and 0.14 at 60: anything over 40 scores well, and
    anything over 50 extra well.
  - The penalty never reaches 0, so the optimiser keeps a gentle pull towards longer strides.
    There is no upper cap.
- **Duty** has weight 0 and is reported only.
- **Lift** has no upper cap. The soft minimum is 15 mm and the hard minimum 10 mm.
- **Touchdown height**, weight 0.3: the first stance frame in time should be at least 3 mm
  above the lowest point. The foot then comes in near the top of the band at the front and
  descends, a smirk with the front higher. Tilt has weight 0 so that it does not fight this.
- **Previous results.** The designs in the previous `results.json` are re-scored under the
  current target and join the final 720-frame check. A rerun therefore never exports something
  worse.
- **Unchanged rules.** The foot-loop self-crossing rule and the 3 mm minimum radius still apply
  to the WHOLE loop, swing included, and the bar rules to the whole turn.

## How the rules are judged (after the Codex review)

- **Bars.** E (the horn) may overlap any part of F, including F2 (joints 7 to 9), which shares
  no joint with it. That is the user's ruling: E and F sit on different layers. Every other
  pair of bars that shares no joint is checked with a proper segment-intersection test. Between
  frames, a close pair is re-solved in 8 sub-steps.
- **Failed sub-steps.** If the solver cannot re-traverse a refinement sub-step, the check fails.
  This is true for bars and the radius check in `legcore.py`, and for both of those in `verify.py`.
- **Cusps.** A foot path that doubles back exactly along itself counts as radius 0. Every local
  radius minimum below 2.5 × the limit is re-sampled 8 times finer, not only the smallest.
- **Peak.** The peak rule is strict in both files: z6 > z2 + 1 and z6 > z8 + 1.
- **Residual.** `residual` is the perpendicular distance from the fitted stance line.
- **Benchmark.** Both methods stop at exactly the same number of evaluations. DE's initial
  population is not evaluated twice. `results.json` reports the actual counts.
- **Final selection.** Each polished design and its parent, plus the next distinct archive entries,
  are all re-checked at 720 frames. The best passing ones are kept.

## Loading a result in the simulator

Open `leg-sim.html`. Under **Save / load**, the **Optimiser presets** list holds what is in
`presets.js`. Picking one loads its settings, selects the assembly branch nearest to the
optimiser's (`beta0`, `phi0`) and sets the turning direction so that the stance pushes
backwards. The settings JSON also appears in the box. If `presets.js` is missing, the list
says so and nothing else changes.

Note: the simulator's status line still counts "on the ground" within 2 mm. The optimiser
uses `FLAT_TOL` (5 mm), so its duty figures are higher.
