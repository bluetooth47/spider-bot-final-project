# Leg-linkage optimiser: build plan

Status: plan only, nothing built. Written 2026-12-07.
Goal: stop sampling at random and steer the six-bar leg towards a chosen foot path,
while every design rule holds at every horn angle.

## 0. Where we start

- `legsim.py` (pure Python, mirrors `leg-sim.html`) solves one design in about **19 ms**:
  13 ms finding the assembly branches with a 10×10 Newton scan (`seeds`), then 2–3 ms for
  the 90-step sweep, 2 ms for the foot-loop self-crossing test (it grows with N², so 8 ms
  at N = 180) and 1 ms for the bar-crossing test. Measured on this i7-1185G7.
- `flat4.py` / `flat5.py`: random designs, then nudge one slider at a time, keeping a change
  only if it helps. Best result: stride 36, lift 25, **flat contact only ~11 mm**. The main
  problems are a score that does not describe the path we want, plus a search that has no idea
  which slider does what.
- What is installed: system `python3` (3.14) has **no numpy or scipy**. numpy 2.5.5 and scipy
  1.18.1 exist only inside Agent Voice's venv (`~/.local/share/agentvoice/venv`), which an
  Agent Voice reinstall rebuilds, so do not rely on it. **`cma` is not installed anywhere.**
  matplotlib is not installed. `uv` is installed.
  -> Decision for you (Q1): either make a small venv for the sim
  (`uv venv ~/Projects/spider-bot/sim/.venv && uv pip install numpy scipy`, plus `cma` if
  you want it), or keep the tool stdlib-only. Both work; the plan below says where each matters.

## 1. Free parameters

Ten sliders, with the fixed ones left out (E = 6.5, p2x = 0, F47 = B26):
`p2z, B26, B68, bendB, D, F79, bendF, G, Gfoot, bendG`.

**Change of variables (important):** let the optimiser pick the *angles at horn 0°*
(β0 of bar B, φ0 of bar F), as `flat5.construct()` already does, instead of choosing D and G.
D and G are then measured from those angles. Two benefits: every candidate assembles at 0°
by construction, and its branch is known, so the 13 ms seed scan disappears. An evaluation then
costs **about 5–6 ms**. The sliders shown to you stay the ordinary lengths.

Bounds: lengths 3–80 mm, bends −180…180°, p2z 10–45. Starting values come from the presets.

## 2. Step 1: the target foot path, written as numbers

A `target.json` file that you edit. The default below is the "D lying on its flat side" proposed in
CAD-NOTES:

| quantity | meaning | default | tolerance (1 penalty unit) |
|---|---|---|---|
| `stride` | stance length along the ground | 45 mm | 3 mm |
| `duty` | share of the turn the foot spends on the ground | 0.60 | 0.05 |
| `flat_tol` | how far the stance may rise or dip from a straight line | ≤ 1.0 mm | 0.5 mm |
| `tilt` | slope of that stance line | 0° | 2° |
| `speed_cv` | how uneven the foot speed is during stance (std / mean of dx/dθ) | ≤ 0.10 | 0.05 |
| `lift` | swing height above the ground line | 15–20 mm | 2 mm |
| `reach` | ground line below the servo shaft | ≥ 35 mm | 2 mm |
| `symmetry` | difference between the front and back halves of the loop | small | 2 mm |
| `contact_vz` | foot's vertical speed at touch-down and lift-off | small | — |

**How a path is scored.** The horn turns at a constant speed, so horn angle stands for time. Two
kinds of term are used together:

1. **Shape terms** that ignore timing: fit a straight line to the lowest part of the loop
   (flatness and tilt), measure the stride, the lift and the smallest radius of the swing arch.
2. **Timing terms**, needed because shape alone cannot tell "flat" from "flat but the foot
   crawls through half of it": the duty factor is the share of the 90 samples within
   `flat_tol` of the stance line, and `speed_cv` is measured over those samples. Walking with
   two groups of four legs needs duty ≥ 0.5 with some overlap, and even foot speed stops the
   legs fighting each other.

Each term becomes `((value − target) / tolerance)²`, counted only when outside the allowed range,
and the terms are added up with weights (all 1 to start with). Measuring every term in "tolerance units"
means no single term swamps the rest just because it happens to be measured in degrees.

**Optional curve matching** (later, once you have drawn a target): turn the target into 90
points spaced by time (a straight stance at constant speed for `duty` of the turn, then a
half-ellipse back over the top). Score the mean distance between design and target points, sliding
the target along the turn to the best start angle and moving it forward or back freely
(**the target's height stays fixed**). This matching is stricter, and best kept for a final polish.

## 3. Hard constraints: feasible designs first, then the score

Rules are checked in a fixed order, cheapest and most basic first. A candidate stops at the first
rule it breaks, which also saves time:

1. assembles at 0° (guaranteed by the change of variables)
2. full 360° with no jam and no flip to the other branch (sweep succeeds and closes on itself)
3. joint 6 a peak: margin = min over θ of `z6 − max(z2, z8)` ≥ 1 mm
4. no bars cross (all pairs except E–F, body line A excluded): margin = smallest distance
   between bars that do not share a joint, over all θ, ≥ 0 (later: ≥ bar half-width)
5. foot loop does not cross itself
6. smallest radius of curvature ≥ 3 mm (to be confirmed, Q3)
7. (Phase 5) neighbouring legs do not collide

**Why each rule is turned into a "margin" (a distance) instead of yes/no:** a count of
crossings says nothing about how near a design is to passing, so the optimiser has nothing to
steer by. Each margin is scaled by its own tolerance; violation = the sum of the shortfalls.

**How designs are compared:** feasible always beats infeasible; two infeasible designs are
ranked by smaller violation; two feasible ones by lower path score. (These are Deb's rules,
and scipy's `differential_evolution(constraints=...)` uses exactly this method.) The old
approach of "path score minus a weighted penalty" made the weights a guess, and it is why flat5
traded flatness against rule-breaking.

## 4. Step 2: sensitivity analysis (what each slider does)

From a feasible starting design (a preset or the optimiser's best):

- **One slider at a time:** move each of the 10 sliders over ±20% (±30° for the bends) in 41
  steps and record stride, duty, flatness, tilt, speed_cv, lift, reach, min radius and the six
  constraint margins. 410 evaluations, **about 2–3 s**.
- **"Under which conditions":** repeat from the 5–8 most different feasible designs in the
  optimiser's archive. A slider that helps stride in one design and hurts it in another
  shows up immediately.
- **Pairs:** for the 3 strongest interactions, a 21×21 grid (441 evaluations, ~3 s each),
  drawn as a heatmap of the score with the infeasible area greyed out.

**How you see it:** one self-contained `sensitivity.html` (inline SVG, works without a server
and needs no matplotlib). It has one small chart per slider (x = slider value, a line per
metric, background shaded red where a rule fails, labelled with which rule), and below them
a table: for each slider, the change per mm (or per degree) at the start point, plus which rule
it breaks first in each direction. Example row: "`bendF` +1° -> stride +0.8 mm, flat −0.1 mm;
breaks *bars cross (F2–G1)* at +12°". That table is also a quick-reference card for tuning by hand.

## 5. Step 3: the optimiser

**Recommendation: differential evolution (scipy) with multi-start, then a local polish.**

- **Global search:** `scipy.optimize.differential_evolution` on the 10 variables:
  population 15×10 = 150, around 200–300 generations, `constraints=` given the margins so it ranks
  candidates feasible-first, `workers=8` (all cores), starting population mixed with the
  presets. Why DE: the search space is broken up into many separate islands of feasible designs
  (branch flips and crossings appear suddenly), and DE copes with that and needs no gradients.
  It is already installed with scipy, and its constraint handling is the one we want.
- **Why not CMA-ES first:** usually stronger on smooth problems, but it has no built-in hard
  constraints (they have to be bolted on as penalties again), and `cma` is not installed. If the
  venv is made, it is a good second opinion; a basic version in numpy is also ~80 lines.
- **Local polish:** from the best 3–5 distinct results, Nelder–Mead or COBYQA (scipy ≥ 1.14 has
  it; COBYQA takes the margins as real inequality constraints) to squeeze the last tenths of a
  millimetre off flatness.
- **Multi-start:** 4–6 DE runs with different random seeds. Keep every feasible design in an
  archive (it feeds the sensitivity step and the presets) and report designs that are *different*,
  not five copies of one.
- Use the sensitivity table to set each slider's bounds and step size, and to freeze sliders that
  barely matter, so there are fewer dimensions to search.
- **Stdlib-only fallback** (no venv): a hand-written DE is ~60 lines and runs on the pure-Python
  `legsim.py` through `multiprocessing`. It is the same method, only slower to write.

**Expected run time:** ~6 ms per evaluation means ~10,000 per minute per core, ~60,000 per minute
on 8 cores once process overhead is counted. One DE run (150 × 300 = 45k evaluations) takes
**about 1 minute**, the full multi-start plus polish **5–10 minutes**. That is fast enough, so
vectorising is not needed at first. If it ever is: solve the whole population in one numpy
Newton step (an array of candidates × 2 unknowns, with the Jacobian worked out by hand instead
of by finite differences) for roughly 20–50× more speed. Also cheap: N = 60 samples while
searching and N = 180 to confirm the result; run the O(N²) loop-crossing test last; when one slider
moves a little, start the solver from the previous design's angles.

## 6. Back into the browser simulator

- The optimiser writes `presets.js` holding `window.LEG_PRESETS = [{name, settings, beta0, phi0,
  dir, metrics}]`. It is a `<script src>` and not a fetched `.json`, because browsers block
  `fetch` of local files opened through file://. The simulator gets a **Presets dropdown**
  that loads one exactly as "Load from box" does today; the box stays for copy and paste.
- **Branch:** the Python and JS seed scans may number the branches in a different order. The
  preset stores the joint angles at 0° (β0, φ0), and the simulator picks the branch nearest
  to them instead of trusting the index.
- **Direction:** the preset stores `dir` (which way the horn turns), because the stance only
  pushes the right way in one direction.
- **Live rule warnings (recommended, ~half a day):** port the rule checks to JS (they are short)
  and show a red tag on the status line for each broken rule, at the angle where it fails:
  "peak lost at 212°", "B2 crosses G at 40–55°", "foot loop crosses itself", "sharp point
  r = 1.8 mm". Flash the offending bar. Add the new metrics (duty, flatness, speed_cv) next to
  stride and lift. You can then explore by hand with the same checks the optimiser uses.

## 7. Build order

| Phase | What | Effort |
|---|---|---|
| 1 | Sort the environment (Q1). Make `legsim.py` a proper module: rule checks moved in from `/tmp/flat3/4.py` (they live in /tmp and will vanish), the angle-based variables, margins, a metrics function returning every term above. A test comparing it with the simulator on 3 presets (same stride and lift). | 0.5–1 day |
| 2 | `target.json` plus the scoring function; score the existing presets to check that the numbers agree with what your eye says. | 0.5 day |
| 3 | Sensitivity runner plus `sensitivity.html`. Show it to you and adjust the targets and tolerances. | 1 day |
| 4 | DE optimiser, multi-start, archive, polish, `presets.js` output. | 1 day |
| 5 | Neighbouring-leg check: four shafts 14.75 mm apart, the alternating group running 180° out of phase, layers by Y (Q5). Added as rule 7. | 0.5–1 day |
| 6 | Simulator: presets dropdown, branch matching, new metrics, live warnings. | 0.5–1 day |

Phases 1–4 give you a working optimiser in about 3–4 days of build time; 5 and 6 can follow in either order.

## 8. Risks and questions for you

- **Q1 environment:** a venv with numpy/scipy (recommended), or stdlib-only?
- **Q2 target:** confirm the defaults in §2: stride 45, duty 0.60, lift 15–20, reach ≥ 35. And:
  must the stance be exactly level, or may it tilt a little?
- **Q3 roundness:** keep min radius at 3 mm or relax it to 1.5? CAD-NOTES names it the main
  limiter. The sensitivity run will show how much flat length each millimetre of radius costs,
  so this can be decided with numbers.
- **Q4 bar clearance:** is "not crossing" enough, or must bars stay ≥ x mm apart (printed bars
  are several mm wide, and bars in different layers may pass over each other)? If some pairs can
  sit in different layers, they come off the crossing list, which opens up more designs.
- **Q5 layers for neighbouring legs:** how many side-by-side layers, and which bars of leg *n*
  share a layer with leg *n+1*?
- **Q6 free bendG:** let the optimiser use the bend at joint 9, or keep it at 0?
- **Risk: the target cannot be reached at all.** A six-bar with a 6.5 mm crank may be unable to
  give a 60% duty, a 45 mm stride and a 3 mm radius all at once. The archive will show what can
  be traded for what (for example "duty 0.55 at stride 45, or 0.62 at stride 38"), so you choose.
- **Risk: the score can be gamed.** An optimiser finds loopholes (for example a "flat" stance made
  of the foot standing still). The speed and duty terms guard against the known ones; look at the
  first results in the simulator before trusting the numbers.
- **Risk: Python and JS disagree.** One shared test file of presets with expected metrics,
  checked by both, catches it.

## Addendum (user request, 2026-12-07): find the configurations that can never work

Goal: a short list of "if this is bigger than that, it cannot work" rules, both to skip hopeless
candidates before solving and to guide hand-tuning in the simulator.

**1. Guaranteed rules from geometry (checked before any solve).**
Joints 2-6-7-4 form a closed four-sided loop with sides B26, D, F47 and the gap c = |2-4|.
With joint 2 straight above the shaft, c runs from (p2z - E) to (p2z + E) over one horn turn.
A four-sided loop closes only if its longest side is shorter than the other three added together,
and that must hold at every c, so:
- fails if p2z + E >= B26 + D + F47 (cannot reach when the horn points away from joint 2);
- fails if D >= B26 + F47 + (p2z - E) (cannot fold up when the horn points toward joint 2);
- likewise B26 >= D + F47 + (p2z - E) and F47 >= B26 + D + (p2z - E) fail.
Similar bounds follow for G: |8-9| must stay within reach of G over the whole turn; the min and
max of |8-9| can be bounded from the first loop's extremes.
These are necessary, not sufficient: passing them does not mean the leg turns all the way.

**2. Rules learned from data.**
The optimiser evaluates millions of designs anyway. Log each one's parameters and its first failure
(jams, branch flip, bars cross, loop crosses itself, sharp point, knee not a peak). Then fit a shallow
decision tree (or search simple pairwise ratios such as D/B26, G/(B68+F79), p2z/B26) to extract
human-readable rules like "if G > 1.4 x (B68 + F79), it always jams" with the share of samples that
support it. Report as a table: rule, failure it predicts, how often it held, counter-examples.
Show these as live hints in the simulator (optional): "D is past the never-works line for these lengths".

Cost: geometry rules are a few lines; the data-mined rules piggyback on optimiser runs plus a
small fitting step (scikit-learn if a venv is made, otherwise a hand-written threshold search).
