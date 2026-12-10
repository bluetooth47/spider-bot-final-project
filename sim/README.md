# Leg simulator and optimiser

Each leg of the spider robot is a six-bar linkage driven by one servo horn. This folder
holds a browser simulator that shows how a leg moves as the horn turns, and a Python
optimiser that searches for bar lengths that give a good foot path.

## The simulator: `leg-sim.html`

It shows one side of the robot: four legs, each set separately (the other side mirrors it).
As the horn turns, it draws the bars, the joints and the path the foot traces. Lengths are in
millimetres and angles in degrees; front is to the right.

### Opening it

Open `leg-sim.html` in a browser, straight from the file. There is no build step and nothing
to install, and it loads nothing from the internet. Serving the folder works too:

```bash
cd sim
python3 -m http.server 8000     # then open http://localhost:8000/leg-sim.html
```

Your settings are kept in the browser's local storage, so they are still there next time.
**Reset** (on the View & save tab) puts the default leg back.

### Main controls

- **Top of the side panel:** pick which of the four legs you are editing, set its timing
  offset ("starts at", in degrees), copy one leg onto another, and choose which legs are shown.
- **Shape tab:** sliders for the bar lengths, the bends in bars B, F and G, the horn (E) and the
  top pivot on the body (joint 2). The lock button beside a slider keeps that value fixed.
- **Rules tab:** the six geometry rules a working leg must keep, with an option to undo any
  change that breaks one, and a way to pair two settings so they move together.
- **Angles tab:** each bar's angle and each joint's angle at the horn angle shown, with
  its range over a full turn.
- **Sideways tab:** how far out each joint sits, where bars step out, part sizes, and a
  collision check between bars of neighbouring legs.
- **View & save tab:** the optimiser presets list, copy one leg or all four as JSON, load
  settings pasted into the box, and reset.
- **3D view:** Side, Top and Front buttons; in the Side or Top view you can drag joints.
  Scroll to zoom, middle-drag to pan, Shift + middle-drag (or left-drag) to orbit.
- **Bottom bar:** play or pause, turning direction, horn angle and speed.
- **Status tiles at the top:** whether the leg turns all the way round, whether the rules
  hold, stride, lift, how long the foot spends on the ground, and collisions.

## How the files fit together

| file | what it is |
|---|---|
| `leg-sim.html` | the simulator |
| `presets.js` | designs from the last optimiser run, shown in the simulator's **Optimiser presets** list. Written by `optimise.py`. If it is missing, the simulator still works and the list says so. |
| `results.json` | the same designs with all their measurements and the settings of the run that made them. Written by `optimise.py`. |
| `target.json` | what a good foot path is, and the hard rules. Edit this to change what the optimiser aims for. |
| `presets-*.json` | hand-found designs from earlier experiments. The optimiser uses them as starting points. |
| `evals.csv` | every design the last optimiser run logged (about 18 MB). Written by `optimise.py`, read by `mine.py`. |
| `never-works-hints.json` | output of `mine.py`: threshold rules that predict a design will fail. Hints only. |

Settings JSON from **Copy this leg** or **Copy all four** can be pasted back with **Load
from box**. The `legs-*.json` files in `docs/leg-config/` are a different shape: copies of
the four-leg record the simulator keeps in the browser's local storage (key
`spiderLegLegs`), so **Load from box** does not read them as they are.

## The optimiser

You need Python 3 with numpy and scipy:

```bash
cd sim
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Then:

```bash
.venv/bin/python optimise.py --quick      # about 1 minute on 8 cores
.venv/bin/python optimise.py              # full run, several minutes
.venv/bin/python verify.py 0              # re-check result 0 at 720 frames, independently
.venv/bin/python legcore.py --selftest    # checks the geometry pre-checks on a sample
.venv/bin/python mine.py                  # learn "never works" hints from evals.csv
```

Options for `optimise.py`: `--target FILE`, `--top K` (designs to keep, default 8),
`--seed S` and `--out DIR`.

**A run writes into this folder by default.** It replaces `results.json`, `presets.js`,
`evals.csv` and `never-works-hints.json`. To try it without touching the published results,
use `--out` with another folder, for example `--out /tmp/leg-run`. `mine.py` always writes
`never-works-hints.json` here.

After a run, reload `leg-sim.html` and pick a design from **Optimiser presets**.

`verify.py` and `legsim.py` use only the standard library, so `python3 verify.py 0` works
without the venv.

How the search works, what each term in `target.json` means and how the rules are judged is
written up in `README-optimiser.md`.

## Development and experiment files

These are kept as a record of how the design was found. They are not needed to use the
simulator or the optimiser.

| file | what it is |
|---|---|
| `legsim.py` | pure-Python copy of the simulator's kinematics; `verify.py` builds on it |
| `flat2.py` to `flat5.py` | early random searches for a flat foot path, run before the optimiser existed. `flat2.py` to `flat4.py` run (`python3 flat4.py SEED SAMPLES STEPS`) and write their result to `/tmp`. `flat5.py` does not run as it is: it reads `/tmp/flat4.py`. |
| `rules3/` | round 3 of mining "never works" rules from random legs; `rules3/RESULTS.md` explains it. The scripts read and write data under `/tmp` and use absolute paths, so they do not run on another machine as they are. The results (`rules3.json`, the `.txt` files) are kept. |
| `logs/` | the log of one full optimiser run and the results of one quick run |
| `OPTIMIZER-PLAN.md` | the plan the optimiser was built from |
| `OPTIMIZER-PLAN-codex-review.md`, `OPTIMISER-codex-review.md` | reviews of the plan and of the first build; `README-optimiser.md` says what was changed after them |
