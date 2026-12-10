# Build the hat from mock-up 46: plan with Fable, build with Opus, review until it works, then Codex

You are the lead on this job. You run on Fable, so you write the plan and do the reviews. Subagents do the building.
The user wants it finished and working, not a report about why it couldn't be. Keep `HAT-STATUS.md` (beside this
file) current the whole way through. A fresh session should be able to pick up from it.

## 0. Read everything first (no edits yet)

- `docs/CAD-NOTES.md`, all of it. The newest sections matter most: "Hat with the brain inside (mock-ups 41-43)" and
  the mock-up 44, 45 and 46 entries under it. Also read the older head sections: what was scrapped, and why.
- The mock-up scripts `docs/cad-scripts/head_mockup41.py` through `head_mockup46.py`. **`head_mockup46.py` is the
  design, and every number you need is in it.** Mock-ups 44 and 45 were rejected. Learn why from the notes:
  - 44: the stock camera can't be slid into a pocket from behind, and the user won't buy a longer-flex camera.
  - 45: the posts and yoke on the base were hard to print.
- The renders `renders/mockup43-hat-real-xiao.png` and `renders/mockup46-hat-holds-camera.png`.
- `docs/handoff-2026-12-09/HANDOFF.md` and `STATUS.md`, and `docs/review-2026-12-09-fable/REPORT.md`.
- Seeed's board model, `~/Projects/xiao-cam/cad/xiao_esp32s3_sense.FCStd`. Read it headless, and only read it.
  Measure the board, the camera (`Camer Module002`) and the connector from it in global placement.
- The body and assembly files in `cad/`, read-only at this stage.

## 1. What to build (decided by the user; don't redesign it)

Use mock-up 46 exactly, all sizes in mm, in the robot frame: x forward (body front x 92.25), y across (body
0..45.5), z up (body top z 38). Drop the Dome part. It is a separate solid and the body top is already a closed flat
plate at z 38.

1. **Base**, one print. It is 29.45 x 45.0 x 14 (x 62.8..92.25, y 0.25..45.25, z 38..52) and fits between the servo
   bars, which are 45.5 apart.
   - Walls 1.8, front wall 2.4, floor 1.6.
   - The flat underside is the glue face.
   - A 1.5 lip on the rim locates the shell.
   - Two 2.5-tall ribs carry the board, so the PCB underside sits at z 42.1. The USB-C and SD end faces the rear.
   - A 13 x 10 window in the rear wall (z 41..51) for USB-C and SD.
   - Two Ø5 LED eye holes 25 apart (y 10.25 and 35.25), centres at z 44.5, the LEDs standing 3 proud.
   - A Ø6 cable hole in the floor at x 71, y 22.75.
   - No posts or yoke (that was 45).
2. **Hat shell**, one pink print, a press fit on the lip and removable.
   - Brim: an oval 54 x 52, 1.8 thick, at z 52..53.8. The sides curl up 6. It overhangs the face by 12.3.
   - Crown: 29.45 x 26 at the band, a 2 taper, top at z 70.5 with a 2.5 pinch, wall 1.8. The front wall is vertical.
   - A Ø13 concho, 1.2 proud, around a lens hole coned from Ø4 to Ø9.5. The hole clears a 90° view; the lens is about
     66°.
   - The open bottom slides straight down over the camera.
   - **Camera holder, in the hat:**
     - A 2.2 inner "fork" layer on the front wall with a 6.6 U-slot, open at the bottom with a 1.2 lead-in. The
       slot's round top puts the lens centre at z 60, y 22.75.
     - A 1.5 back plate across the crown, 4.0 behind the fork (3.8 of camera plus 0.2 play). It has a 13-wide notch
       up to z 57.5 so the ribbon passes under it.
     - The stock camera stays plugged in, upright on its own roughly 8.7 mm ribbon. The hat captures it as the hat is
       lowered.
3. **Body cable hole.** A Ø6 vertical hole at x 71, y 22.75, from z 38 down to the arched channel (top of the arch
   z 7.07).
   - The two halves split at y 22.75, so the hole is a half-round groove in each half's joining face.
   - The centre line is solid between x 65 and 77: check that again before cutting.

Everything must be 3D printable: real thickness, and no supports for the base. The shell has its supports inside the
crown, removed out of the open bottom, or it goes on the resin printer.

## 2. Plan (you, on Fable)

Write `docs/handoff-2026-12-09/HAT-PLAN.md`. Cover:
- the files to make, and how each solid is built in FreeCAD;
- which checks prove each requirement;
- the order of work;
- the risks.

The checks must include at least these, measured on the built solids, not on the script:
- the camera, placed from Seeed's real geometry, fits the fork and the back plate with the stated play, and the
  ribbon path is 8.7 or less;
- the lens hole clears a 90° cone from the aperture;
- the shell slides down vertically over the camera with no collision;
- the base sits between the bars and the brim clears them;
- the brim stays inside the leg sweep at every pose in `docs/leg-config/frames-from-cad.json`;
- the cable hole hits only solid between the servo pockets and opens into the channel;
- minimum wall thickness, overhangs and bridges are printable;
- every solid is valid and closed.

## 3. Build (Opus subagents)

Hand each piece of the plan to an Agent with `model: "opus"` and `effort: "high"`. Give each one the exact numbers,
the files it may write, and the checks it must run and report with real output. Work in a new file
`cad/spoide_hat.FCStd` for the base and shell. Export STLs to `print/`. Keep the build scripts in
`docs/cad-scripts/`. Back up any file before changing it, into `cad/old-versions/`.

## 4. Review, and go back and forth until everything passes

You review each result yourself, or with a fresh Fable Agent for a second opinion. Re-run the checks: don't trust a
report. Look at renders of the actual solids. Send what fails back to an Opus Agent with the exact failure. Repeat
until every check in the plan passes and the parts are functional. Log each round in HAT-STATUS.md.

## 5. Final review by Codex (required)

Use exactly the recipe below. The sandbox is broken here, so Codex can't run commands. Give it everything on stdin:
the plan, the build scripts, the check results and the renders as `-i` images, and tell it its shell doesn't work.

```
codex exec --ephemeral --skip-git-repo-check --sandbox read-only -C <empty dir> \
  -c model_reasoning_effort='"medium"' --disable multi_agent --disable multi_agent_v2 \
  -i a.png -i b.png - < prompt.txt
```

- Never run it with `danger-full-access`, never without the effort override, and never with sub-agents.
- Wait for it with the background task's own notification, not a `pgrep -f` loop. That loop matches itself and never
  ends.
- Fix what it finds that's real, with one more Opus and Fable round if needed. Then re-run Codex on the fix only.
- It must finish cleanly. If it crashes or hits a usage limit, record that in HAT-STATUS.md and tell the user. Don't
  call the review done.

## 6. Rules that come from earlier mistakes

- **Another session is running:** tmux `spider-cad` works on `spoide_assembly`, `spoide_center_body` and
  `spoide_legs`. Don't edit those files while it's active. Check `tmux capture-pane -t spider-cad -p` and its
  STATUS.md.
  - The body cable groove and putting the hat into the assembly are the only edits to those files. Build them as a
    staged script plus .brep files in /tmp.
  - Apply them only when that session is idle and FreeCAD has those files open cleanly. Otherwise leave them staged,
    say so, and send the user a phone notification.
  - Never type into the spider-cad tmux session.
- **FreeCAD freezes** come from Qt's AT-SPI bridge. Launch the GUI only like this:
  `systemd-run --user --collect --quiet --setenv=AT_SPI_BUS_ADDRESS=unix:path=/nonexistent-a11y /usr/bin/FreeCAD <files>`.
- **Heavy work goes headless:**
  `systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=8G -p CPUWeight=20 freecadcmd script.py`.
  - Run long sweeps in chunks, because memory leaks across poses.
  - Use a tessellated cKDTree for distances, not distToShape on BSpline shells.
- **Saving:** a file saved from `freecadcmd` loses its colours and visibility. Save files that have view settings from
  the GUI only. A new file you make headless is fine.
- **Never use `pkill -f`** or a `pgrep -f` loop with a pattern that matches your own command line.
- **No memory left hanging:** before you finish, make sure no stray `freecadcmd`, `codex`, `python` or `systemd-run`
  jobs from this work are still running. Check that memory use is back to normal (`free -h`). Delete scratch copies
  in /tmp that you made.
- **Matplotlib:** use `/usr/bin/python3`. Don't touch workspace 11 on the right monitor.
- **Mock-ups and renders** you show the user go full screen on the right monitor (DP-5, workspace 12 or 13, never 11),
  with an isometric view included. Check that the window really is full screen.

## 7. Done means

- Every plan check passes, with output in HAT-STATUS.md.
- Codex's final pass is done and its real findings are fixed.
- The STLs are in `print/`.
- `docs/CAD-NOTES.md` has a "Hat build (mock-up 46)" section with what was built, the files and the final numbers.
- Nothing is left running or hanging.
- Then send one phone notification: `notify-phone -t "Spider hat" "<one line: done, or what is waiting>"`.
