# Final project status — 2026-12-09

Checked against the CMAP 2551 LabTech pages (read-only): Ideation & Architecture,
Class 28 workshop, Class 29 Code Review & Polish (Milestone 2), and the Final
Project Showcase & Course Wrap-up (Milestone 3).

## Still to do

1. **Milestone 2 submission** (you): submit the repo link in LabTech.
   https://github.com/bluetooth47/spider-bot-final-project
2. **Final exam quiz** (you): due **Dec 17, 11:59 p.m.**, still locked in LabTech.
3. **Hardware test**: the speed-only firmware has not run on the robot yet (it is
   still printing). The live demo depends on it.
4. **Rehearse the showcase**: time one run-through, it must land between 5 and 10
   minutes. Have the phone ready to join `SPIDER-BOT` (the robot is its own Wi-Fi,
   no campus network needed).
   Milestone 3 (the video) is only for online students; skip it if presenting in person.

## To review: known bugs list (Class 28 checklist asks for one)

Proposed for a "Known issues" section in the README:

- **Firmware not yet run on the robot.** The speed-only servo code passed a mock
  test on a PC, not on the board.
- **Camera may sit low in the hat.** Only the ribbon holds it up in the slot; the
  lens-hole margin is 0.56 mm. If it sags, add a small ledge under it.
- **Ribbon cable is tight.** The path is 8.54 mm at a 0.5 mm bend against a stock
  ribbon of about 8.7 mm.
- **Hat brim shows in a wide view.** The lens clears 90°, but the brim's front edge
  is 23° below the lens axis.
- **Hat shell needs supports** under the brim curl and the crown ceiling. The base
  prints without supports.
- **Hat press fit untested.** The crush ribs on the base will likely need tuning
  after the first print.
- **Legs drift out of step.** Continuous servos never run at exactly the same
  speed; nudge a leg back with the jog arrows on a long walk.
- **One viewer at a time.** A second phone opening the live view takes it over
  from the first.

## To review: README additions

- A **"What's in this repo"** table:
  - `firmware/`: the MicroPython build and how to rebuild it
  - `cad/`, `print/`: FreeCAD models and printable STLs (`print/PARTS-LIST.md`)
  - `renders/`: pictures, including `2026-12-09-robot-hat-*` with the new hat
  - `sim/`: the leg simulator and optimiser (`sim/README.md`)
  - `presentation/`: the showcase deck and the code deep-dive deck, each with the
    script that builds it
  - `docs/`: wiring guide, CAD notes, mock-up scripts
- The **Known issues** section above.
- A hero picture at the top (`renders/2026-12-09-robot-hat-hero-dark-glow.png`).

## Done today

- Code review checklist: no hard-coded Wi-Fi password (ignored `wifi_secret.py`,
  placeholder in `wifi_secret.example.py`), sockets closed in `finally`, send
  timeout set, blast shields around the main loop and `asyncio.run`.
- Errors and successes logged to flash in append mode (`eventlog.py`, `/events.log`).
- Firmware in the repo (`firmware/`), README has the full flash steps.
- Calibration, zeroing and collision guard removed: the legs can't collide.
- Leg simulator packaged (`sim/README.md`, `sim/requirements.txt`), tested from a
  clean copy.
- Hat from mock-up 46 built, reviewed (Codex PASS) and applied to the assembly,
  with the body cable hole.
- New renders with the hat and glowing eyes; simulator animation.
- **Showcase deck** (`presentation/Spider-Bot-Showcase.pptx`, 13 slides) covering
  all four showcase areas, with speaker notes.
- **Code deep-dive deck** (`presentation/Spider-Bot-Code-Deep-Dive.pptx`, 16 slides).
- Everything pushed to GitHub (last commit f39949c).

## Smaller notes

- Simulator: old experiment scripts (`flat5.py`, `rules3/gen3.py`,
  `rules3/report3.py`) use `/tmp` or home-folder paths and won't run elsewhere;
  the README says so.
- `sim/evals.csv` is 18 MB of generated optimiser output, plus `sim/logs/`.
  Could be removed and ignored to shrink the repo.
- `sim/README-optimiser.md` says "on the ground" is within 2 mm; the live page
  uses 5 mm.
- The showcase deck's heading font (Bookman Old Style) isn't installed on this
  laptop; PowerPoint on Windows has it.
