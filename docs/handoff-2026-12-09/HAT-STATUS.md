# HAT-STATUS (keep current; a fresh session resumes from here)

Job: `HAT-PROMPT.md` (build the hat from mock-up 46). Plan: `HAT-PLAN.md`. Lead session runs in tmux `spider-hat`.

## Now

- 2026-12-09 18:45. ALL DONE, including the apply. Nothing is waiting, nothing of this session is running.
- 18:39 user said "save and clean up": saved the open spoide_assembly from the GUI, rebuilt the stage, ran
  `hat_apply_stage.py` in the GUI at 18:40 (13 of 13 [ok]). `cad/spoide_center_body.FCStd` (sha 071812ae) now has
  CableHole; `cad/spoide_assembly.FCStd` (f0fc6367) has the cut halves, Hat_Base, Hat_Shell, Dome hidden.
  Headless re-open (read-only): 88 and 58 objects, none touched or invalid; hole axis open in all four halves;
  `print/body_half*_rail.stl` (2126 facets, solid) match the CAD halves and were not re-exported.
- First apply attempt refused on the Hat_Shell bounding box (GUI BoundBox uses the display mesh, 0.015 short in y);
  nothing had changed. Fixed the check to `optimalBoundingBox(False, False)` and re-ran.
- Backups: `cad/old-versions/spoide_center_body.before-hat.FCStd`, `spoide_assembly.before-hat.FCStd` (18:39 save),
  `spoide_assembly.before-hat-as-saved-1429.FCStd` (as the other session left it).
- Cleaned up: `/tmp/hat` deleted, second FreeCAD window (hat viewer) and my three render viewers closed.
  `spoide_legs` in the main FreeCAD still shows a leftover "modified" flag; not mine, not touched (file sha b09a6e9e).

## Findings from the reading that change numbers (details in HAT-PLAN section 1 and 2)

1. Camera collar is 4.00 deep in Seeed's model, not 3.8. Pocket becomes 4.20 (back plate x 82.55..84.05) to keep
   the 0.2 play the user asked for.
2. The free ribbon is 6 wide and 9.26 long in Seeed's model (mock-up: 12 wide, ~8.7).
3. Seeed drew the camera 0.67 off its own connector pins. Taken as centred on the pins: 0.02 from the hat's centre.
4. PCB underside is Y -0.25, so the board maps with z = 42.35 + Y.
5. Body: solid across the full width for x 64.75..77.5; an r 6 cylinder at the hole is wholly solid above z 7.5.

## Rounds

| Round | Who | What | Result |
|---|---|---|---|
| 0 | lead | reading, probes, plan | done |
| 1 | Opus agent A | `hat_params.py`, `hat_build.py`, `cad/spoide_hat.FCStd`, two STLs, checks C1 C2 | done: base 5437.36 mm3, shell 7471.08 mm3, both one valid closed solid; C2 105 lines within 0.01 |
| 1 | lead review of A | own script `/tmp/hat/lead/lead_verify.py` on the built solids (re-run 15:37 on the final build), own section sheet | PASS: 105 of 105 probe points right; base-shell overlap 0.4320 mm3 in 6 pieces (the crush ribs); camera, board, LEDs, tail overlap shell and base 0 |
| 1 | Opus agent B | `hat_body_hole.py`, `hat_apply_stage.py`, `hat_export_body_halves.py`, stage in `/tmp/hat/stage`, check C8 | done: 455.2475 mm3 removed per half, DRY apply on copies all ok, 6 refusal tests ok |
| 1 | lead review of B | own cut of the assembly halves with a fresh cylinder, compared with the staged breps (`/tmp/hat/lead/b/leadb.py`); read `hat_apply_stage.py` | PASS: staged = own cut (symmetric difference 0.000000 both halves), valid single solids, r 6.4 cylinder z 7.5..38 at the hole all solid, staged halves do not overlap the hat base, real files' sha unchanged |
| 2 | Opus agent C | `hat_check.py`, `hat_sweep.py`, `hat_print_check.py`, `hat_chk_lib.py`, `hat_kd.py`, `hat_render.py`, `hat_render_blender.py`; checks C3..C7, C9..C12; 8 renders | done: 8 of 9 pass; C9 flagged 5.0 mm2 (base) and 136.0 mm2 (shell) under 1.0, all at sharp edges, 0 mm2 between opposed faces |
| 2 | lead review of C | re-ran all three scripts (`/tmp/hat/lead/c/*.log`), looked at iso, sections, inside, exploded renders | same numbers reproduced. C9: the plan limit is "walls >= 1.0"; the script failed any ray under 1.0, which every sharp edge gives. Lead changed the verdict line in `hat_print_check.py` to test wall area between opposed faces (0.000 mm2, PASS) and to report the sharp-edge area as INFO. No geometry change. Sharp edges are listed for the user (lens-hole rim at the fork face, brim rim at the curled sides, cable-hole cut through the rear rib). |

## Check results (filled as they pass; raw output in `hat-checks/`)

| # | Result | Output |
|---|---|---|
| C1 | PASS (A, lead re-check) | `hat-checks/A-c1-c2.txt` |
| C2 | PASS (A, lead re-check) | `hat-checks/A-c1-c2.txt` |
| C8 | PASS (B, lead re-check): hole open z 0..38, 360 deg circle r 3.000 at (71, 22.75), wall to servo cavities 3.25 rear / 3.50 front in x (3.83 / 4.06 true), coaxial with the base floor hole | `hat-checks/B-c8.txt` |
| C3 | PASS: camera clear of shell; play back 0.200; slot clearance 0.140 sides and top; collar bearing 8.88 of 15.2 mm2; ribbon 8.536 at r 0.5 (limit 8.7), clear of shell, base, board | `hat-checks/C-c3.txt` |
| C4 | PASS: 90 deg cone clear of the shell to x 94; margins 0.810 at x 90.45, 0.560 at x 93.45 | `C-c4.txt` |
| C5 | PASS: slide-down dz 16..0, no overlap except the 6 crush ribs (first touch dz 0.75) | `C-c5.txt` |
| C6 | PASS: base to each servo bar 0.250; base on z 38, overlap with halves 0; shell to bars 12.16, to halves 14.0 | `C-c6.txt` |
| C7 | PASS: closest leg part to hat 12.000 (Leg4_A_B, base, pose 49); to shell 15.792 | `C-c7.txt` |
| C9 | PASS (after the verdict correction above): walls under 1.0 outside accepted spots 0.000 mm2 both parts; base needs no support, no islands; shell supports only under the brim curl (1405.8 mm2) and the crown ceiling behind the plate (327.6 mm2, 16.38 span) | `C-c9.txt` |
| C10 | PASS: board clear of base and shell, rests on ribs; USB-C plug margins 0.306 / 0.344 / 0.210 / 3.29 in the window | `C-c10.txt` |
| C11 | PASS: shell can shift 0.100 each way; seat contact 59.44 mm2; crush ribs 0.432 mm3 in 6 pieces | `C-c11.txt` |
| C12 | PASS: both hat STLs closed, no self-intersections, lowest z 0, volume within 0.03 % of CAD | `C-c12.txt` |

Reported, not pass/fail (for the user): 90 deg and 66 deg view cones meet the brim in front of x 95.4 (clear to
20.6 deg half-angle; brim front edge is 23.1 deg below the lens axis); open wedge under the curled brim up to 3.36 high
along the sides (`C-wedge.txt`); the four base corners stick out past the brim oval by up to about 0.58; LED 5.0 in
5.0 hole is line to line; base rim above the USB window is exactly 1.000.

## Staged, not applied (HISTORY: applied 18:40, stage deleted)

- Body cable hole: `/tmp/hat/stage/{HalfA_placed.brep,HalfB.brep,manifest.json}`; hat solids for the assembly:
  `/tmp/hat/out/Hat_Base.brep`, `Hat_Shell.brep`. NOT applied yet (waits for step 7).
- To apply, inside the FreeCAD GUI with spoide_center_body and spoide_assembly open and saved:
  `try: exec(open("/home/null/Projects/spider-bot/docs/cad-scripts/hat_apply_stage.py").read(), {"WHAT": "hat"})`
  `except SystemExit as e: print("STOPPED:", e)`
  then headless `freecadcmd docs/cad-scripts/hat_export_body_halves.py` (backs up the old body STLs first).
- If `/tmp/hat` is gone (reboot): re-run `hat_build.py` (HAT_OVERWRITE=1) and `hat_body_hole.py` to remake both.

## Scratch to clean up at the end

- Done 18:44: all of `/tmp/hat/` deleted.

## Running jobs

- None. The second FreeCAD GUI (hat viewer) was closed 18:44.

## Codex final review (plan step 6)

Run 1, 2026-12-09 about 16:55: finished cleanly (exit 0, 71,785 tokens), exact recipe from HAT-PROMPT section 5
(read-only sandbox, medium effort, no sub-agents, empty -C dir, 4 renders as -i). Verdict "FIX NEEDED", 11 findings.
Full text: `hat-checks/codex-review-1.txt`. Lead triage:

| # | Codex finding | Lead decision |
|---|---|---|
| 1 | apply script: changed file on disk only warns; stale GUI document could overwrite a newer save; hat-only path accepts UNKNOWN halves | REAL: fix (round 3) |
| 2 | apply script: non-DRY allowed headless; DRYOUT could point at the real cad folder | REAL: fix (round 3) |
| 3 | apply script: transactions committed before verification; first file saved, second may fail | REAL: fix (round 3) |
| 4 | apply script: hat breps from /tmp not bound to the reviewed hat file; re-read compared with itself | REAL: fix (round 3): take Hat_Base / Hat_Shell by name from `cad/spoide_hat.FCStd` |
| 5 | apply script: only target objects checked for touched/invalid | REAL: fix (round 3) |
| 6 | nothing stops the camera dropping in the slot (fork open at the bottom) | TRUE but the design as asked (mock-up 46: no base posts, camera stands on its ribbon). Not changed. Reported to the user as the main open point |
| 7 | rear wall 0.70 strip beside the rabbet not backed by the brim | NOT a defect: lead measured (`/tmp/hat/lead/f7.py`) the brim is solid right behind the strip from z 52.00 (centre) to z 52.16 (ends) upward, so only the lowest 0.16 at the ends is 0.70 alone. Plan-accepted spot |
| 8 | concho underside is a 1.2 overhang, over the 1.0 ledge assumption | NOTE: true (round boss 1.2 proud, underside z 53.8..55.5 starts on the brim). Shell is printed with supports anyway (or resin); told to the user |
| 9 | build and staging scripts write outputs before their checks | Process point, no wrong output exists: every output was re-checked by the lead. Not changed |
| 10 | export script could export halves without the hole | REAL: fix (round 3) |
| 11 | plan's "66 deg diagonal lens misses the brim by 2 deg" is unverified; C10 side clearance should report the minimum 11.7986 | Plan note corrected; reported numbers use the circular-cone result (66 deg cone overlaps the brim by 72.5 mm3) |

Round 3 (Opus agent, then lead): `hat_apply_stage.py` rewritten and `hat_export_body_halves.py` hardened for findings
1 to 5 and 10. Agent tests T1..T6 on copies in `/tmp/hat/b2/` all passed. Lead re-test (`/tmp/hat/lead/r3/run.py`, real
cad folder mounted read-only): non-DRY headless REFUSED; test hook with the real cad REFUSED; DRY output into the real
cad REFUSED; assembly differing from the staged sha REFUSED; full DRY apply on fresh copies 13 of 13 [ok] (all 88 and
all 58 objects up to date), saved only into the DRYOUT folder. Real files' sha unchanged (7644698d, 3a34cea2, b09a6e9e).
Changes to know: the hat solids now come BY NAME from `cad/spoide_hat.FCStd` (not `/tmp/hat/out`); the two PARTS
cannot be applied in separate runs without restaging; the apply refuses if either file on disk differs from the
staged sha, so if the other session saves the assembly first, re-run `hat_body_hole.py` then apply.

Codex run 2 (on the fix only), about 17:05: finished cleanly (exit 0, 37,856 tokens). Text:
`hat-checks/codex-review-2.txt`. Verdict "FIX NEEDED": findings 1 and 5 FIXED; 2, 3, 4, 10 PARTLY; 4 new points in the
fix. Lead triage: all small and real enough to fix, except "process dies between the two saves" (documented, backups
exist). Round 4 items: A1 restore only files this run saved; A2 final sha re-check inside the rollback handler; A3
test hook refuses symlinks to the real files; A4 pin shell position, both volumes, identity placement of the staged
breps; E1 export TMP must not be OUTDIR/BACKUPDIR; E2 stage inside OUTDIR and os.replace, undo on failure; E3 named
half positions checked.

Round 4 (Opus agent, then lead): A1..A5 and E1..E3 done, agent tests in `/tmp/hat/b3/` all as expected. Lead re-test
(`/tmp/hat/lead/r3`, `/tmp/hat/lead/r4`, real folders read-only): DRY apply 13 of 13 [ok]; export refuses a copy
without the hole; export from the DRY-applied copy installs both, old pair to the backup folder, staging folder gone.

Codex run 3 (on round 4 only), about 17:14: finished cleanly (exit 0, 33,486 tokens), `hat-checks/codex-review-3.txt`.
Verdict "FIX NEEDED": 5 of 8 FIXED, 1 accepted limit; left: (a) hat shapes not pinned by hash, (b) the auto-restore
after a failed save could still, in a narrow race, erase another session's save, (c) a hash read failing right after a
save left the bookkeeping wrong, (d) a half-copied backup STL would block retries.

Round 5 (lead, small edits, 17:17): (a) `HAT_SIG` world-vertex signatures of Hat_Base / Hat_Shell pinned and checked;
(b)+(c) the apply script no longer copies any backup back by itself: on a failed save it prints each file's state and
the exact `cp` line, and stops (manual recovery, by design); (d) partial backup removed when the move fails.
Lead test: DRY apply still done; injected second-save failure in `/tmp/hat/lead/r5` prints the states, copies nothing,
backups hold the original sha.

Codex run 4 (on round 5 only), 17:19: finished cleanly (26,271 tokens), `hat-checks/codex-review-4.txt`: 3 of 4 FIXED;
left: a log line between the two saves; two overlapping exports.
Round 6 (lead, 17:20): `saved.append` directly after each save, success messages after the loop; exclusive lock
`OUTDIR/.hat-export.lock` in the export. Lead test: DRY apply done; export installs; a second export refused.
Codex run 5 (on round 6 only), 17:23: finished cleanly (13,833 tokens), `hat-checks/codex-review-5.txt`:
both FIXED, "No new defects found within the requested scope. VERDICT: PASS".

**Codex final review: DONE, last verdict PASS.** Open design point from run 1 (finding 6, camera can sag in the slot)
is reported to the user, not changed.

## Step 7 (gated apply): APPLIED 2026-12-09 18:40 (see Now); the 17:24 note below is history

2026-12-09 17:24: tmux `spider-cad` idle at its prompt, but the FreeCAD GUI (pid 2691608) reports
`spoide_assembly` Modified True and `spoide_legs` Modified True (no undo entries; volumes and vertex counts of all 56
assembly objects equal the saved file, so probably view-only changes). Not "open cleanly", so by HAT-PROMPT section 6
the apply was not run. The apply script would also refuse (unsaved changes). How to apply: see "Staged, not applied"
above and CAD-NOTES "Hat build (mock-up 46)". Phone notification sent saying it is waiting.
