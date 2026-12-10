# Final project status — 2026-12-09

Checked against the CMAP 2551 LabTech pages (read-only): Ideation & Architecture,
Class 28 workshop, Class 29 Code Review & Polish (Milestone 2), and the Final
Project Showcase & Course Wrap-up (Milestone 3).

## Already covered

- Code review checklist: no hard-coded Wi-Fi password (kept in the ignored
  `wifi_secret.py`, placeholder in `wifi_secret.example.py`), sockets closed in
  `finally`, send timeout set.
- Errors and successes logged to flash in append mode (`eventlog.py`, `/events.log`).
- All current CAD files (`cad/*.FCStd`, `spoide_head.blend`) and printable STLs
  (`print/`) are on GitHub.
- Leg simulator packaged and pushed (commit 0857435): `sim/README.md` and
  `sim/requirements.txt`, tested from a clean copy — the page loads with no
  errors and the optimiser runs.

## Still missing

1. **Showcase PowerPoint** (5–10 minutes). Must cover:
   - the problem, then a live demo first
   - the code logic: the key functions and the main data loop
   - how AI was used, and how its suggestions were verified
   - hardest problem and how it was solved
   - what went well
   - the next feature with three more months and a budget
2. **Milestone 2 submission**: the repo link is not submitted yet.
   (Milestone 3, the video, is only for online students.)
3. ~~**README**~~ DONE: firmware now in `firmware/`, README has the full flash steps. Was: still points to the camera firmware in `~/Projects/xiao-cam/firmware-custom`,
   which only exists on this computer — a stranger cannot follow it.
4. ~~**Main-loop blast shield**~~ DONE: both now log the error (fatal one restarts after 5 s). Was: `asyncio.run(main())` and the `while True` loop in
   `main()` have no catch-all try/except that logs the error.
5. **Hardware test**: the new speed-only firmware has not been run on the robot
   yet; the live demo depends on it.

## Smaller notes

- The hat (`cad/spoide_hat.FCStd`) is not yet added to the full assembly:
  FreeCAD has unsaved changes open in `spoide_assembly` and `spoide_legs`, so the
  apply step was not run.
- Simulator: old experiment scripts (`flat5.py`, `rules3/gen3.py`,
  `rules3/report3.py`) use `/tmp` or home-folder paths and will not run elsewhere;
  the README says so.
- `sim/evals.csv` is 18 MB of generated optimiser output, plus `sim/logs/`.
  Could be removed and ignored to shrink the repo (needs `git rm --cached`;
  `mine.py` then needs a fresh optimiser run).
- `sim/README-optimiser.md` says "on the ground" is within 2 mm; the live page
  uses 5 mm.
