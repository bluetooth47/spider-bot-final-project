# Spider Bot

Eight-legged scout robot on a Seeed XIAO ESP32S3 Sense. Started from the camera app in
`~/Projects/xiao-cam` (which is left as it was) and adds walking and servo control.

## Files

| File | What it does |
|---|---|
| `main.py` | Camera, Wi-Fi access point, web page and every route |
| `servos.py` | PCA9685 driver and each servo's setup (saved to `/servos.json` on flash) |
| `walk.py` | Tank-style walking from the two sliders, with a stop if commands stop arriving |
| `eventlog.py` | Successes and errors to `/events.log` on flash, readable at `/log` |

## Putting it on the board

Needs the custom camera firmware from `~/Projects/xiao-cam/firmware-custom/`. The
Wi-Fi password is kept out of git: copy `wifi_secret.example.py` to `wifi_secret.py` and
set a password of at least 8 characters. Then:

    mpremote cp main.py servos.py walk.py eventlog.py wifi_secret.py :
    mpremote reset

Join the Wi-Fi network `SPIDER-BOT` with that password and open http://192.168.4.1/.

## Using it

- **Driving:** the two sliders on the video are the left and right legs. Both up walks
  forward, both down walks back, opposite ways turns on the spot. Let go and that side
  stops. Keyboard: W/S for the left side, Up/Down for the right.
- **Settings (slider icon):** everything for each servo, below.

## Setting up the 360-degree servos

The legs use continuous-rotation servos: the pulse sets a speed, not a position. Every
leg on a side turns its crank at the slider's speed, and the legs clear each other at
any crank angle, so there is no zeroing and no collision guard. The robot doesn't need
to know where a leg is.

Each servo has three settings, under "Tune and wiring" on its card:

1. **Stop:** the pulse it stands still at. Cheap servos rarely stop at exactly 1500 us;
   these sit near 1650. If a leg creeps when it should be still, or turns faster one way
   than the other, move Stop toward the slow side.
2. **Reversed:** tick it for any servo that turns the wrong way for "forward". The
   right side is ticked by default, because it is mirrored.
3. **Side and position:** where the servo is on the body, if it is plugged into a
   different channel than the wiring guide says.

**Where the legs start.** The arrows on a card turn that leg by hand: tap for a small
nudge, hold to keep it turning. Use them to set where the legs start before a walk.
For a steady gait, set neighbouring legs on a side about half a turn apart, so half the
feet are on the ground at any time. Servos never run at exactly the same speed, so this
drifts over a long walk: nudge a leg back when it does.

**Robot settings:** Walk pulse is how far from Stop the pulse goes with a slider all the
way up (more is faster). Jog pulse and Tap nudge set the arrows.

Speeds ramp up and down over a quarter of a second, so the eight servos don't all
start at full current at once.

Nothing turns at power-on until you ask it to.
