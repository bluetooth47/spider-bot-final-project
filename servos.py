# servos.py - the eight leg servos: PCA9685 driver, per-servo setup, speed control
#
# The legs are driven by 360-degree (continuous rotation) servos. Each one turns a
# crank that moves its leg through a six-bar linkage, and the legs are built so that
# neighbouring legs clear each other at every crank angle. So nothing here needs to
# know where a leg is: a servo is only ever told how fast to turn, and which way.
#
# A continuous servo's pulse sets a speed and direction around a "stop" pulse. Each
# servo has:
#   * `stop`: the pulse it stands still at (cheap servos rarely stop at exactly
#     1500 us; these sit near 1650). Moves are made either side of it. Standing still
#     sends no pulse at all, which a continuous servo treats as stop.
#   * `invert`: it turns the wrong way for "forward" (the right side is mirrored).
#   * `side` and `pos`: where it is on the body, so a servo plugged into another
#     channel can be fixed in software.
# Shared: `cruise_us`, how far from `stop` the pulse goes at full walking speed;
# `jog_us` and `nudge_ms` for turning one leg by hand from the settings page.

import json
import time

CONFIG_FILE = "/servos.json"
OLD_STATE_FILE = "/legs.json"       # saved leg angles from the old zeroing code; removed
PCA_ADDR = 0x40
FREQ_HZ = 50

_MODE1 = 0x00
_MODE2 = 0x01
_LED0 = 0x06
_PRESCALE = 0xFE


class PCA9685:
    def __init__(self, i2c, addr=PCA_ADDR):
        self.i2c = i2c
        self.addr = addr
        self._w(_MODE1, 0x10)                        # sleep, so the prescaler can be set
        self._w(_PRESCALE, round(25000000 / (4096 * FREQ_HZ)) - 1)
        self._w(_MODE1, 0x20)                        # wake, register auto-increment on
        time.sleep_ms(1)                             # oscillator start-up
        self._w(_MODE2, 0x04)                        # totem-pole outputs
        self.all_off()

    def _w(self, reg, value):
        self.i2c.writeto_mem(self.addr, reg, bytes([value]))

    def pulse_us(self, ch, us):
        ticks = int(us * 4096 * FREQ_HZ / 1000000 + 0.5)
        self.i2c.writeto_mem(self.addr, _LED0 + 4 * ch,
                             bytes([0, 0, ticks & 0xFF, ticks >> 8]))

    def off(self, ch):
        self.i2c.writeto_mem(self.addr, _LED0 + 4 * ch, b"\x00\x00\x00\x10")

    def all_off(self):
        for ch in range(16):
            self.off(ch)


LEG_NAMES = ("Left front", "Left 2", "Left 3", "Left back",
             "Right front", "Right 2", "Right 3", "Right back")


def default_config():
    servos = []
    for ch in range(8):
        side = "L" if ch < 4 else "R"
        servos.append({"ch": ch, "name": LEG_NAMES[ch], "side": side, "pos": ch % 4,
                       "stop": 1650, "invert": side == "R"})
    return {"cruise_us": 150, "jog_us": 80, "nudge_ms": 60, "servos": servos}


SERVO_KEYS = ("stop", "invert", "side", "pos")
SERVO_LIMITS = {"stop": (1300, 1700)}
SHARED_LIMITS = {"cruise_us": (20, 500), "jog_us": (10, 300), "nudge_ms": (10, 500)}


def _num(key, value, limits):
    lo, hi = limits[key]
    value = float(value)
    if not lo <= value <= hi:
        raise ValueError("%s must be %s to %s" % (key, lo, hi))
    return value


def check_config(cfg):
    for s in cfg["servos"]:
        if s["side"] not in ("L", "R") or s["pos"] not in (0, 1, 2, 3):
            raise ValueError("side must be L or R and position 0-3")
        for key in SERVO_LIMITS:
            _num(key, s[key], SERVO_LIMITS)


def load_config():
    """The saved setup, or the defaults. Settings the old zeroing code saved (speeds in
    degrees per second, the neighbour gap, the gait rate) are dropped."""
    cfg = default_config()
    try:
        with open(CONFIG_FILE) as f:
            saved = json.load(f)
        for key in SHARED_LIMITS:
            if key in saved:
                cfg[key] = saved[key]
        by_ch = {s["ch"]: s for s in saved.get("servos", [])}
        for s in cfg["servos"]:
            old = by_ch.get(s["ch"], {})
            for key in SERVO_KEYS:
                if key in old:
                    s[key] = old[key]
        check_config(cfg)
    except OSError:
        pass                                         # first start: defaults
    except (ValueError, KeyError, TypeError):
        cfg = default_config()                       # a broken file is not trusted
        cfg["broken"] = True
    try:
        import os
        os.remove(OLD_STATE_FILE)
    except OSError:
        pass
    return cfg


def _write_json(path, data):
    import os
    with open(path + ".tmp", "w") as f:
        json.dump(data, f)
    os.rename(path + ".tmp", path)


class Servos:
    TICK_S = 0.02

    def __init__(self, pca, cfg):
        self.pca = pca
        self.cfg = cfg
        self.speed = {}          # ch -> -100..100 asked for by the walker; absent = still
        self.jog = {}            # ch -> -1 or 1 while being turned by hand
        self.jog_t = {}          # ch -> when that jog ends
        self.running = {}        # ch -> (direction, pulse offset) as last sent
        self.reindex()

    def reindex(self):
        self.by_ch = {s["ch"]: s for s in self.cfg["servos"]}

    # ------------------------------------------------------------ the 50 Hz loop
    def send(self, ch, direction, pulse_offset):
        """Turn one way or the other at a pulse offset from `stop`, or stop.

        Stopping sends no pulse at all rather than the "stop" pulse: a continuous
        servo with no signal stands still, while one given a stop pulse that is a
        little off creeps. (The PCA9685's own clock is only roughly 25 MHz, so even a
        servo that stops at exactly 1500 us may see something else.)"""
        s = self.by_ch[ch]
        sign = -1 if s["invert"] else 1
        if direction == 0 or pulse_offset <= 0:
            direction, pulse_offset = 0, 0
        if self.running.get(ch) != (direction, pulse_offset):
            # forget what was sent until the write succeeds, so a failed stop is retried
            self.running.pop(ch, None)
            if direction == 0:
                self.pca.off(ch)
            else:
                self.pca.pulse_us(ch, s["stop"] + sign * direction * pulse_offset)
            self.running[ch] = (direction, pulse_offset)

    def tick(self):
        """Send each servo what it should be doing now. Call every TICK_S seconds."""
        now = time.ticks_ms()
        for ch in self.by_ch:
            if ch in self.jog:
                if time.ticks_diff(now, self.jog_t[ch]) >= 0:    # a nudge done, or the page went quiet
                    del self.jog[ch]
                    self.send(ch, 0, 0)
                else:
                    self.send(ch, self.jog[ch], self.cfg["jog_us"])
                continue
            v = self.speed.get(ch, 0)
            if not v:
                self.send(ch, 0, 0)
                continue
            self.send(ch, 1 if v > 0 else -1, int(self.cfg["cruise_us"] * abs(v) / 100 + 0.5))

    def moving(self):
        return [ch for ch, r in self.running.items() if r != (0, 0)]

    # ------------------------------------------------------------ commands
    def start_jog(self, ch, direction, nudge=False):
        """Turn one leg by hand: a short nudge for a tap, or on while the button is held
        (each request keeps it going for half a second)."""
        self.speed.pop(ch, None)
        if direction:
            self.jog[ch] = 1 if direction > 0 else -1
            ms = int(self.cfg.get("nudge_ms", 60)) if nudge else 500
            self.jog_t[ch] = time.ticks_add(time.ticks_ms(), ms)
        else:
            self.jog.pop(ch, None)

    def stop_all(self):
        self.jog = {}
        self.speed = {}
        failed = None
        for ch in self.by_ch:                        # try every channel, even if one fails
            try:
                self.send(ch, 0, 0)
            except OSError as e:
                failed = e
        if failed:
            raise failed

    def relax(self):
        """No pulse on any channel."""
        self.jog = {}
        self.speed = {}
        self.pca.all_off()
        self.running = {ch: (0, 0) for ch in self.by_ch}

    # ------------------------------------------------------------ setup
    def update(self, ch, fields):
        """Change one servo's setup (or the shared settings when ch is None), check it
        and save it."""
        new = json.loads(json.dumps(self.cfg))       # a deep copy to check before keeping
        new.pop("broken", None)
        if ch is None:
            for key in SHARED_LIMITS:
                if key in fields:
                    new[key] = _num(key, fields[key], SHARED_LIMITS)
        else:
            s = [x for x in new["servos"] if x["ch"] == ch][0]
            for key in SERVO_LIMITS:
                if key in fields:
                    s[key] = _num(key, fields[key], SERVO_LIMITS)
            if "pos" in fields:
                s["pos"] = int(fields["pos"])
            if "side" in fields:
                s["side"] = fields["side"]
            if "invert" in fields:
                s["invert"] = fields["invert"] in ("1", "true", True)
        check_config(new)
        _write_json(CONFIG_FILE, new)
        self.cfg.clear()
        self.cfg.update(new)
        self.reindex()
        self.running = {}                            # resend pulses: stop may have moved

    def status(self):
        out = dict(self.cfg)
        out["moving"] = self.moving()
        return out
