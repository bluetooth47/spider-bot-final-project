# STATUS (keep current; the governor's RESUME points here)

2026-12-09, terminal session (took over from the voice session; switched to Opus at the user's request).

## CURRENT (14:3x): review fixes applied, middle-leg F arm rebuilt; nothing blocked
- User's request: a fresh full review (Fable subagent), fix what's broken (abdomen: report only), back up, save from
  the GUI, update CAD-NOTES and STATUS, one ntfy (SENT earlier: "review done, fixes waiting on FreeCAD").
- Review: docs/review-2026-12-09-fable/REPORT.md. Fixes and checks: CAD-NOTES "Fable review fixes (2026-12-09)".
- FREEZE CAUSE FOUND: Qt's AT-SPI accessibility bridge deadlocks FreeCAD while it loads spoide_legs. Launch with
  `systemd-run --user --collect --quiet --setenv=AT_SPI_BUS_ADDRESS=unix:path=/nonexistent-a11y /usr/bin/FreeCAD <files>`
  (QT_ACCESSIBILITY=0 / NO_AT_BRIDGE don't work). The bridge-traffic and other-agent theories (11:3x-12:3x notes,
  now removed) were wrong. FreeCAD pid 2691608 runs that way with all three files; the bridge is healthy.
- Applied from the GUI and saved, each with backups in cad/old-versions/ and a before/after shape comparison:
  1. stages 4-horn + 6-g-spotface (WHAT="review-fixes-1", 21 entries, deviation 0);
  2. 120 orphan FeatureBases deleted from spoide_legs (before-orphan-cleanup; 49 -> 17 MB);
  3. the middle-leg F inner arm rebuilt (user: "the linkage from parts 4 to 7 is a little mangled"):
     cad-scripts/f_mid_arm.py, stage 7-fmid-arm, WHAT="fmid-arm", 6 entries (F_MidLegs_Shape + mirror, Leg2/3 A/B F),
     deviation 0. A level rod, an r3 bend, an upright rod with a heel, a teardrop pad. All-timing neighbour F-F 1.743
     (was 1.361), servo screw head 1.500 (was 0.372), same-leg gaps unchanged. Stage 5-fmid-lip superseded.
- Print files from the saved CAD (export_from_cad.py): leg_D_MidLegs, horn_E, 4 x leg_G, leg_F_MidLegs(+Mirror).
  PARTS-LIST: head clearance 1.5 on all legs now.
- Renders: renders/2026-12-09-review-fixes-*.png (made before the arm rebuild); arm before/after
  renders/2026-12-09-fmid-arm-before-after.png.
- 14:4x: all leg STLs + horn re-exported from the saved CAD (old set: cad/old-versions/print-2026-12-09-before-leg-export/).
  FreeCAD launcher override installed (~/.local/share/applications/org.freecad.FreeCAD.desktop, AT-SPI pointed nowhere).
- Open: F_End's 0.15 seam ledge at the knee stub (cosmetic, visible in renders); review items 6, 7, 11, 13 and
  abdomen A1-A8 need a test print or a decision (CAD-NOTES lists them).
- USAGE PAUSE (session 85%, resets Wed 15:59): stopped cleanly; no FreeCAD write in progress, both docs saved.
  Last thing done: answered the user's print-count question from print/PARTS-LIST.md (2 of each B/F/G file incl.
  mirrors, 4 each D, 8 horns; test one horn, one mid B, one mid F first). Nothing pending; on RESUME, wait for the
  user's next request. No more ntfy.

## APPLIED (after the user restarted FreeCAD)
- The GUI hung at 02:20 (auto-recovery save); everything was built headless and staged. After the user restarted it:
  - checked the open documents are the disk files (undo empty; a headless load of the disk files gives the same 297 (before E_Horn was created; 298 after) /
    56 objects and the same 122 touched objects in the legs file: 120 orphan FeatureBases + 2 D_MidLegs shapes, already
    in the saved file);
  - applied stages 1+2+3 (`WHAT="legfix2"`): 89 entries / 53 objects, vertex deviation 0, all 3 files saved.
    Backups `cad/old-versions/spoide_{assembly,center_body,legs}.before-legfix2.FCStd`;
  - compared every shape before and after: outside the staged objects, only the PartDesign bodies wrapping them changed,
    plus D_MidLegs (and mirror) 936.6 -> 831.0 mm3: the body was stale, missing the voice session's two Ø4.1 holes that
    D_MidLegs_Shape and the placed Leg2/3 D already had;
  - copied `frames-from-cad.after-shift.json` over `docs/leg-config/frames-from-cad.json` (old one:
    `cad/old-versions/frames-from-cad.before-legfix2.json`). Guard passes on the saved CAD (worst 0.0004); pose 0
    lands on legs 1 and 2 of the assembly (joint 6 within 0.0004);
  - GUI left showing spoide_assembly, isometric, everything visible.

## Done
- Read HANDOFF, Juno's FINDINGS and RECOMMENDATIONS, the voice session's write-back code.
- Step 1 frames: `docs/cad-scripts/assembly_check.py` now loads `docs/leg-config/frames-from-cad.json` and has the guard
  (pin spacings from the CAD parts vs every frame, 0.01 mm; the wrong frames-wide file is refused, F47 off by 10).
  Re-measured D's sweep in the part frames: Juno's numbers confirmed; both arms at 0 and +135 in B and F frames.
- Knee crescents: `docs/cad-scripts/knee_bridge.py` (rewritten; the block-web script is gone). Built in
  /tmp/spider-takeover/kb/: B_End -100/170, B_Mid -98/166, F both +65/160, RM 7.5, fillet 1.5, plus a 1.0-deep ring
  filling the knuckle's gap-side fillet. All valid single solids, mesh closed with 0 self-intersections at 0.03.
  Gap section 19.7-21.0 mm2 (was 0.81 B / 8.6 F). Old-bridge nub left: 0.07-0.09 mm3 lip at one face edge on B.
  BOP check still flags InvalidCurveOnSurface / C0 on 3 of 4 (meshes fine), as before.
- Staged: `breps/stage/1-crescents/` (8 legs-file objects + 16 assembly copies; fits reproduce today's files exactly).

- Crescent checks: same leg, every 2nd pose: crescent never closer to D than the designed 0.3 knuckle gap; D's bar
  clears it by >= 1.13 (mid B), 3.09 (mid F), 3.14 (end B), 3.82 (end F); vs G / other fork >= 9.9.
  Neighbour legs, any timing (point clouds, 0.4 voxel, all 120x120 pose pairs): crescents >= 7.59 from the other leg
  (pair 1-2); whole legs every 2nd pose pair: 1-2 1.57 (the known F-F pair at pose 0,0), 2-3 3.01, 1-3 far apart.
- Juno 1+4: `docs/cad-scripts/servo_bar.py` SX = 8.625 + 25k, insert pocket gone (plain 2.2 pilot), outer bottom edge
  0.5 chamfer, outer top 1.2 fillet. Staged `breps/stage/3-servobar-shift/` (both bars in center_body + assembly,
  40 Leg* placements +1.25 x). Shifted frames ready: docs/leg-config/frames-from-cad.after-shift.json (copy over
  frames-from-cad.json once stage 3 is applied).
- Juno 2, horn: `docs/cad-scripts/horn.py` (stepped crank: plate 0..2.5, hub r 4.18 to 4.5 with r 2.5 x 3.0 socket and
  1.5 cap, boss r 3 to 7.2 with 2.8 hole and 5.0 AF x 2.0 nut pocket). Valid, mesh clean. No edge fillets (hub and boss
  overlap 0.68; fillets there broke the surface). The socket is a plain bore: the spline must be cut / test-printed.

- Juno 2, F pad: `docs/cad-scripts/f_pad.py`. Inner arm replaced beyond 6 mm from the knee, new pad 7.5..11.5, crescent
  last. Both F valid single solids, closed meshes, 0 self-intersections (seam: 0.15 ledge). Output /tmp/spider-takeover/fp2/.
  Horn over a full turn: 0.50 over its servo case, 5.07 from the bar, 3.0 from the neighbour horn at any angles.
- Staged `breps/stage/2-fpad-horn/` (F legs file + mirrors, 8 assembly F, new E_Horn in the legs file, 8 Leg*_E horns).
  The servo-bar stage was renamed 2 -> `3-servobar-shift` (absolute placements: it must go last).
- `legfix-scripts/apply_stage.py` now takes STAGES = [...] with one backup per file, can create objects, and has a DRY
  mode. Dry run of 1+2+3 on copies of the three files: 89 entries / 53 objects, exact vertex match; saved pose after:
  F 0.30 over the horn boss on all 8 legs, B 0.30 over the rail, horns 5.9+ from the bar.
- Juno 3: `print/PARTS-LIST.md` (M2.5x16 at joints 6/7; other joints listed; derived sleeve lengths marked "check").
- Juno 7: stale centre-body STLs moved to cad/old-versions/. Exported on bed faces (`docs/cad-scripts/print_export.py`):
  D, G (+mirrors), B (all 4, from the crescent stage), servo bars A/B, horn. Old leg STLs backed up to
  cad/old-versions/print-2026-12-09-before-legfix2/.
- CAD-NOTES: "B knee bridge rebuilt" corrected in place (now "Knee bridges: crescents on B and F") + new section
  "Leg fixes from Juno's review".

- F pad final: middle legs use smoothstep(x^3) (x^1.8 brought the arm's underside down onto the neighbouring end leg's
  knuckle: 0.34). Both F clean (0 self-intersections). Same leg, every 2nd pose, with horn, joint-4 head and 6/7 dummies:
  no overlaps, designed 0.30 gaps, B-F 5.05 / 6.87, K7-B 3.29. Neighbours any timing (+ horns, dummies at 4, 6/7, 8/9):
  F-F 1.40 (exact 1.345 at pose 0,0; was 1.57), head-F 2.51, horn-horn 3.04, legs 2-3 3.01.
- Stage 2 rebuilt with the final F; dry run of 1+2+3 passes again. F STLs exported (all 4 clean meshes).

## Not done / not verified
- The 120 orphan PartDesign FeatureBase objects in spoide_legs (no body, nothing uses them) were left as found.
- Horn spline socket is a plain bore; servo shaft / screw heights from the reference model: test-print one horn.
- Parts list: joint 9 stack and the derived sleeve lengths at 2, 4, 8 are marked "check".
- The leg-against-leg check samples every 2nd pose pair (refined exactly only around the closest pair).
- Leg-against-leg after the +1.25 shift: all legs move together, so relative clearances are unchanged.

## Helpers
- /tmp/spider-takeover/fc <script> [VAR=val]: headless freecadcmd, 10G cap (FC_MEM), noise stripped.
- /tmp/spider-takeover/sweep_run.sh <label> <step> <pathfile>: chunked same-leg sweep from breps.
