<h1 align="center">Spider Bot</h1>

<p align="center">
  An eight-legged scout robot you drive from your phone, with a live camera feed and no app to install.
</p>

<p align="center">
  <img src="docs/images/hero.jpg" alt="Render of the spider robot in the dark: a grey body, orange and teal legs, and a pink hat holding the camera, with two red eyes under the brim" width="100%">
</p>

<p align="center">
  <a href="#get-it-running">Get it running</a> ·
  <a href="#drive-it">Drive it</a> ·
  <a href="#tune-the-servos">Tune the servos</a> ·
  <a href="#build-the-body">Build the body</a> ·
  <a href="WIRING.md">Wiring guide</a>
</p>

The robot makes its own Wi-Fi network. Join it from any phone and open the web page the
robot serves itself: you get the camera view with two sliders on top, one for each
side's legs. A Seeed XIAO ESP32S3 Sense runs everything in MicroPython. Eight
continuous-rotation servos each turn a crank, and a six-bar linkage turns that crank
into a walking step.

## What's inside

| Part | What it does |
|---|---|
| Seeed XIAO ESP32S3 Sense | The brain: camera, Wi-Fi access point, web page and SD card |
| PCA9685 servo driver | Drives the eight servos over I2C |
| 8 × 360° servos (MG90S size) | One per leg, each turning a crank |
| PiSugar S Plus | Battery: 5 V for the board and the servos |
| 3D-printed body, legs and hat | Every part is in [`print/`](print/), with print notes in the [parts list](print/PARTS-LIST.md) |

The [wiring guide](WIRING.md) goes through the wiring step by step, with a diagram.

## Get it running

You need the board plugged in by USB, and Python 3 with `esptool` and `mpremote`:

```sh
pip install esptool mpremote
```

### 1. Flash the firmware (once)

1. Unplug the XIAO, hold its **BOOT** button, plug it back in, then let go.
2. Write the firmware:

   ```sh
   python -m esptool --chip esp32s3 --port /dev/ttyACM0 --before no_reset write_flash 0x0 firmware/firmware.bin
   ```

3. Boot it. Without this the board stays in download mode:

   ```sh
   python -m esptool --chip esp32s3 --port /dev/ttyACM0 --before no_reset --after watchdog_reset chip_id
   ```

On Windows the port is a `COM` number instead of `/dev/ttyACM0`.

<details>
<summary>About the firmware</summary>

It is a MicroPython build with the camera module and a faster SD card driver,
[`firmware/firmware.bin`](firmware/) (md5 `f09c44f90a723b1c160d73be0b01e9dd`).
To rebuild it from pinned sources, run `firmware/build.sh`. The two patches and
`sdkconfig.xiao_cam` beside it are the only changes.

</details>

### 2. Set the Wi-Fi password

The password stays out of git. Copy `wifi_secret.example.py` to `wifi_secret.py` and
set a password of at least 8 characters.

### 3. Copy the code and restart

```sh
mpremote cp main.py servos.py walk.py eventlog.py wifi_secret.py :
mpremote reset
```

Join the Wi-Fi network **SPIDER-BOT** with that password and open
**http://192.168.4.1/**.

> **Safe mode:** press BOOT within 2 seconds of a reset and the app does not start, so
> the REPL stays free for `mpremote`.

## Drive it

**The two sliders are the two sides of the robot.** Both up walks forward, both down
walks back, and opposite ways turns on the spot. Let go of a slider and that side
stops. On a keyboard, W and S drive the left side, Up and Down the right.

The buttons along the bottom of the video take a photo, record to the SD card and go
full screen.

**The slider icon opens the servo settings** (pictured [below](#tune-the-servos)). Tap a leg on the map, then use
the arrows to turn it: tap for a small nudge, hold to keep it turning.

Nothing moves at power-on until you ask it to, and the legs stop by themselves if
commands stop arriving.

## Tune the servos

The legs use continuous-rotation servos, so the pulse sets a speed, not a position.
Every leg on a side turns its crank at the slider's speed, and the legs clear each other
at any crank angle. So there is no zeroing and no collision guard: the robot never needs
to know where a leg is.

<p align="center">
  <img src="docs/images/servo-settings.png" alt="The robot's servo settings page on a phone: a map of the spider from above with eight labelled legs, the left front leg selected, and its card with turn buttons below" width="320">
</p>

Each servo has three settings, under **Tune and wiring** on its card:

| Setting | What to do |
|---|---|
| **Stop** | The pulse it stands still at. Cheap servos rarely stop at exactly 1500 µs; these sit near 1650. If a leg creeps with the sliders released, change Stop a little. If the creep gets faster, go the other way. Leave it where the leg holds still. |
| **Reversed** | Tick it for any servo that turns the wrong way for "forward". The right side is ticked by default, because it is mirrored. |
| **Side and position** | Where the servo sits on the body, if it is plugged into a different channel than the wiring guide says. |

**Set where the legs start.** For a steady gait, set neighbouring legs on a side about
half a turn apart, so half the feet are on the ground at any time. Servos never run at
exactly the same speed, so this drifts over a long walk. Nudge a leg back when it does.

**Robot settings** sets how fast it walks. Walk pulse is how far from Stop the pulse goes
with a slider all the way up (more is faster). Jog pulse and Tap nudge set the arrows.
Speeds ramp up and down over a quarter of a second, so the eight servos never all draw
full current at once.

## Build the body

<p align="center">
  <img src="docs/images/side.png" alt="Side view of the robot: the abdomen at the back, the four servos along the body, eight legs ending in pointed teal feet, and the pink hat at the front" width="80%">
</p>

The body is designed in FreeCAD, in [`cad/`](cad/). It holds all eight servos in one
printed piece. A bar along each side carries the top pivot of every leg, and the battery
sits in the abdomen at the back.

### The legs

Each leg is a six-bar linkage driven by one crank, so a single servo turning at a steady
speed lifts the foot, swings it forward and pushes it back. The shapes were worked out in
a leg simulator, [`sim/leg-sim.html`](sim/leg-sim.html), which runs in a browser and
checks every part of every leg against the others at every crank angle.

<p align="center">
  <img src="docs/images/leg-sim.gif" alt="Animation from the leg simulator: four legs turning through a full crank turn in 3D, with each foot's path drawn and no collisions reported" width="100%">
</p>

### The hat

The camera sits in a pink hat at the front, with the XIAO board in the base underneath
it.

<p align="center">
  <img src="docs/images/hat-exploded.jpg" alt="Exploded view of the hat: the pink shell lifted off its base, showing the camera module on its ribbon and the XIAO board inside the base" width="80%">
</p>

The [parts list](print/PARTS-LIST.md) has everything to print, how to orient each part,
and every screw and sleeve.

## What's in this repo

| Path | What it is |
|---|---|
| [`main.py`](main.py) | Camera, Wi-Fi access point, the web page and every route |
| [`servos.py`](servos.py) | PCA9685 driver and each servo's settings (saved to `/servos.json` on the board) |
| [`walk.py`](walk.py) | Tank-style walking from the two sliders, with a stop if commands stop arriving |
| [`eventlog.py`](eventlog.py) | Successes and errors to `/events.log` on the board, readable at `/log` |
| [`firmware/`](firmware/) | The MicroPython firmware the board runs, and the script and patches that build it |
| [`cad/`](cad/) · [`print/`](print/) | FreeCAD models and the files to print |
| [`sim/`](sim/) | The leg simulator and its optimiser scripts |
| [`WIRING.md`](WIRING.md) | Wiring guide with a diagram |
