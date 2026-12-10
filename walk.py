# walk.py - tank-style walking from two sliders
#
# Each leg's servo turns a crank all the way round, and the six-bar linkage turns that
# into a step. Walking is therefore every crank on a side turning together: the page
# sends a left and a right speed, -100 to 100, and every servo on that side runs at
# that speed. Both up walks forward, both down walks back, opposite ways turns on the
# spot. The legs clear each other at any crank angle, so nothing is checked or timed.
#
# Speeds change gradually (RAMP_PER_S), so eight servos never start at full current in
# the same instant, which can brown out the XIAO.
#
# If the page stops sending (a dropped connection, a phone put to sleep), the robot
# stops after DEADMAN_MS.

import time
import asyncio

import eventlog as log

DEADMAN_MS = 700
RAMP_PER_S = 400                    # slider units per second: 0 to full speed in 0.25 s


class Walker:
    def __init__(self, servos):
        self.servos = servos
        self.left = self.right = 0           # what the sliders ask for
        self.now = {"L": 0.0, "R": 0.0}      # where the ramp has got to
        self.last_cmd = 0
        self.walking = False
        self.manual = False                  # the settings page has the servos
        self.err_logged = -10000

    def drive(self, left, right):
        """Returns an error message, or None when the speeds were taken."""
        left = max(-100, min(100, int(left)))
        right = max(-100, min(100, int(right)))
        self.left, self.right = left, right
        self.last_cmd = time.ticks_ms()
        if left or right:
            if self.manual:
                self.servos.stop_all()       # leave hand control cleanly
            self.manual = False
        return None

    def stop(self):
        self.left = self.right = 0
        self.now = {"L": 0.0, "R": 0.0}
        self.servos.speed = {}

    def steer(self, dt):
        step = RAMP_PER_S * dt
        for side, want in (("L", self.left), ("R", self.right)):
            v = self.now[side]
            v = min(v + step, want) if want > v else max(v - step, want)
            self.now[side] = v
        self.servos.speed = {ch: self.now[s["side"]] for ch, s in self.servos.by_ch.items()
                             if self.now[s["side"]]}

    async def run(self):
        dt = self.servos.TICK_S
        last = time.ticks_ms()
        while True:
            await asyncio.sleep_ms(int(dt * 1000))
            now = time.ticks_ms()
            elapsed = min(time.ticks_diff(now, last) / 1000, 0.1)
            last = now
            moving = False
            if not self.manual:
                if time.ticks_diff(now, self.last_cmd) > DEADMAN_MS and (self.left or self.right):
                    self.left = self.right = 0
                    log.err("drive commands stopped arriving: robot stopped")
                self.steer(elapsed)
                moving = bool(self.servos.speed)
                if moving != self.walking:
                    log.ok("walking: left %d, right %d" % (self.left, self.right) if moving else "stopped")
            self.walking = moving
            try:
                self.servos.tick()
            except OSError as e:
                self.stop()
                self.servos.jog = {}
                if time.ticks_diff(now, self.err_logged) >= 5000:   # it retries every tick
                    self.err_logged = now
                    log.err("servo driver not answering (%s): robot stopped" % e)
