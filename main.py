# main.py - eight-legged scout robot on a Seeed XIAO ESP32S3 Sense
# Creates its own Wi-Fi access point and serves a web page with a live camera feed,
# two tank-style sliders that walk the robot, and a settings panel with direct control
# of each leg servo. Saves photos and videos to the microSD card, and logs successes
# and errors to internal flash (eventlog.py, readable at /log).
#
# Files: main.py (this: camera, web page, routes), servos.py (PCA9685 driver and each
# servo's setup), walk.py (the gait), eventlog.py (the log).
# Wiring: PCA9685 SDA to D4 (GPIO5), SCL to D5 (GPIO6), VCC to 3V3; servos on
# channels 0-7 (0-3 left, front to back; 4-7 right, front to back).
#
# Needs MicroPython firmware that includes the camera module from
# https://github.com/cnadler86/micropython-camera-API (octal-PSRAM / ESP32S3 build).
#
# Connect to the Wi-Fi network below, then open http://192.168.4.1/
#
# How the video gets to the browser
# ---------------------------------
# The camera sensor compresses each frame to JPEG in hardware. The ESP32-S3 has no
# video encoder (no H.264), so the work here is moving those JPEGs onto Wi-Fi with as
# little overhead as possible, as an MJPEG stream that the browser shows in an <img>:
#   * frames go out straight from the camera driver's buffer, never copied
#     (copying one 1080p frame took ~12 ms, a fifth of the time between frames);
#   * the stream socket uses blocking sends, so lwIP refills the TCP window as soon
#     as an ACK arrives instead of waiting for asyncio to poll; Nagle is turned off;
#   * the sensor clock is 30 MHz instead of 20 MHz, about 60% more frames.
#
# Sensor frame rates measured on this board (OV3660, 30 MHz clock, good light, before Wi-Fi):
#   1920x1080 ~28 fps   1280x720 ~28 fps   1024x768 ~44 fps   640x480 ~42 fps
#   1600x1200 ~22 fps   2048x1536 ~17 fps
# Wi-Fi can lower these. The overlay on the page shows what is actually delivered;
# if it's below the numbers above, lower the quality to shrink the frames. In dim light
# the sensor turns up its gain and the noise makes frames several times bigger
# (~250 KB at 1080p), so expect fewer fps there unless quality or size comes down.
#
# Saving to the SD card
# ---------------------
# Photos are the current frame as a JPEG. Videos are Motion-JPEG AVI files, which VLC
# plays on every platform, as do Windows and most Android players. Both go in /DCIM on
# the card, which must be FAT32. A new video file starts every 1 GB.
# Recording speed depends on the firmware. Stock MicroPython's SD driver writes one
# 512-byte sector at a time from PSRAM buffers (~0.3 MB/s); the patched build in
# firmware-custom/ stages writes through internal RAM (~2 MB/s). Measured on this board,
# good light, quality 60, nobody watching the live view:
#                 320x240  640x480  800x600  1024x768  1280x720  1920x1080
#   custom fw:    ~43      ~42      ~43      ~42       ~26       ~21 fps
#   stock fw:     ~34      ~22      ~21      ~11       ~13       ~4 fps
# Lower quality records faster. The live view runs alongside: in a test at 1080p,
# recording ran at ~18 fps with the live view taking every frame, and at ~16 fps with
# a viewer limited to 0.5 MB/s (which got ~9 fps). A slow phone gets fewer frames; it
# doesn't slow the recording.

import time
import gc
import os
import json
import array
import struct
import socket
import network
import asyncio
import machine
from machine import Pin
from camera import Camera, PixelFormat, FrameSize, GrabMode

import eventlog as log
from servos import PCA9685, PCA_ADDR, Servos, load_config
from walk import Walker

# ---------------------------------------------------------------- settings
AP_SSID = "SPIDER-BOT"
try:
    from wifi_secret import AP_PASSWORD   # kept out of git: copy wifi_secret.example.py
except ImportError:
    AP_PASSWORD = None
AP_CHANNEL = 6
PORT = 80

# Sensor clock. 30 MHz is faster than OV3660s are normally run (20-24 MHz) but tested
# stable on this board. 24 MHz corrupted the picture on some start-ups. 20000000 is
# the safe fallback (~17 fps at 1080p).
XCLK_HZ = 30000000
DEFAULT_SIZE = "qvga"           # small, so the controls stay quick; the page can go bigger
DEFAULT_QUALITY = 60            # 10-95, higher = better image, bigger frames
SEND_TIMEOUT_S = 3              # drop a viewer that stops taking data for this long

SD_PATH = "/sd"
DCIM = "/sd/DCIM"
SEGMENT_BYTES = 1 << 30         # start a new video file after 1 GB

SERVO_SDA = 5                   # D4
SERVO_SCL = 6                   # D5

# Sizes offered on the page, smallest first. Ones the sensor can't do are left out.
SIZES = (
    ("qvga", "QVGA", "320x240"),
    ("vga", "VGA", "640x480"),
    ("svga", "SVGA", "800x600"),
    ("xga", "XGA", "1024x768"),
    ("hd", "HD", "1280x720"),
    ("sxga", "SXGA", "1280x1024"),
    ("uxga", "UXGA", "1600x1200"),
    ("fhd", "FHD", "1920x1080"),
    ("qxga", "QXGA", "2048x1536"),
)

# ---------------------------------------------------------------- web pages
PAGE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#000000">
<link rel="icon" href="data:,">
<title>Spider Bot</title>
<style>
 :root{color-scheme:dark}
 *{box-sizing:border-box}
 html,body{margin:0;background:#111;color:#eee;font:16px/1.3 system-ui,sans-serif}
 html.noscroll,html.noscroll body{overflow:hidden}
 header{padding:10px 14px;font-weight:600}
 header small{margin-left:6px;font-weight:400;color:#999}
 #view{position:relative;background:#000;touch-action:manipulation;-webkit-user-select:none;user-select:none}
 #feed{display:block;width:100%;height:auto;aspect-ratio:auto 16/9;max-height:80vh;object-fit:contain}
 .chip{position:absolute;top:calc(8px + env(safe-area-inset-top));padding:4px 8px;border-radius:6px;
       background:rgba(0,0,0,.6);white-space:nowrap;pointer-events:none;font:12px/1.2 ui-monospace,Menlo,Consolas,monospace}
 #hud{left:calc(8px + env(safe-area-inset-left))}
 #hud:empty{display:none}
 #rec{right:calc(8px + env(safe-area-inset-right));display:flex;align-items:center;gap:6px}
 #rec[hidden]{display:none}
 #rec i{width:9px;height:9px;border-radius:50%;background:#f33;animation:blink 1s steps(2) infinite}
 @keyframes blink{50%{opacity:0}}
 #toast{position:absolute;left:50%;bottom:calc(72px + env(safe-area-inset-bottom));transform:translateX(-50%);
        padding:7px 12px;border-radius:8px;background:rgba(0,0,0,.75);white-space:nowrap;pointer-events:none;
        opacity:0;transition:opacity .3s}
 #toast.show{opacity:1}
 .tools{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(10px + env(safe-area-inset-bottom));
        display:flex;gap:10px}
 /* tank sliders: one per side of the body, spring back to stop when let go */
 .tank{position:absolute;top:calc(40px + env(safe-area-inset-top));bottom:calc(12px + env(safe-area-inset-bottom));
       width:64px;border-radius:32px;background:rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.3);
       touch-action:none;cursor:grab}
 .tank::before{content:"";position:absolute;left:14px;right:14px;top:50%;border-top:1px solid rgba(255,255,255,.35)}
 .tank b{position:absolute;left:4px;top:50%;margin-top:-28px;width:54px;height:54px;border-radius:50%;
         background:rgba(255,255,255,.85);box-shadow:0 2px 6px rgba(0,0,0,.5);pointer-events:none}
 .tank.on b{background:#7fb8ff}
 .tank.off{opacity:.45}
 .tank i{position:absolute;left:0;right:0;text-align:center;font-style:normal;font-size:12px;color:#ccc;pointer-events:none}
 .tank i.up{top:8px}
 .tank i.down{bottom:22px}
 .tank span{position:absolute;left:0;right:0;bottom:6px;text-align:center;font-size:11px;color:#ccc;pointer-events:none}
 .tank[hidden]{display:none}
 #tankL{left:calc(12px + env(safe-area-inset-left))}
 #tankR{right:calc(12px + env(safe-area-inset-right))}
 /* phone held upright: give the picture (and so the sliders) most of the screen */
 @media (orientation:portrait){
  #view:not(.fs){min-height:62vh;min-height:62dvh;display:flex;align-items:center}
  #view:not(.fs) #feed{max-height:none}
 }
 #legs{left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:10px;pointer-events:auto;
       font:14px/1.3 system-ui,sans-serif;padding:6px 6px 6px 12px;background:rgba(0,0,0,.75)}
 #legs[hidden]{display:none}
 #legs .btn{padding:6px 10px}
 .btn.primary{background:#2b4766;border-color:#4b7bb0}
 .btn.stop{border-color:#b44;color:#ff9a9a}
 #settings{position:fixed;inset:0;z-index:20;background:#111;overflow:auto;padding:12px 14px 40px}
 #settings[hidden]{display:none}
 .shead{display:flex;align-items:center;gap:10px;position:sticky;top:-12px;background:#111;padding:8px 0;z-index:1}
 .shead b{font-size:1.1rem;margin-right:auto}
 #smsg{min-height:1.3em;margin:4px 0 8px;color:#e6c26e}
 .steps{margin:0 0 12px;padding-left:1.3em;line-height:1.5}
 details.more{margin-top:14px;border:1px solid #333;border-radius:10px;padding:8px 12px}
 details summary{cursor:pointer;padding:4px 0;color:#bbb}
 .help{color:#999;font-size:.85rem;margin:2px 0 8px}
 .card [hidden]{display:none}
 #slist{max-width:520px}
 #legmap{display:block;width:100%;max-width:420px;max-height:46vh;margin:0 auto}
 #legmap text{font:12px system-ui,sans-serif;fill:#aaa}
 .leg{cursor:pointer}
 .leg .bone{stroke:#2e333b;stroke-width:9;stroke-linecap:round;stroke-linejoin:round;fill:none}
 .leg .edge{stroke:#6b7584;stroke-width:3;stroke-linecap:round;stroke-linejoin:round;fill:none}
 .leg .servo{fill:#1a1d22;stroke:#4c5564;stroke-width:1.5}
 .leg .knee{fill:#1a1d22;stroke:#8a94a3;stroke-width:2}
 .leg .foot{stroke-width:3;fill:#111;stroke:#e6c26e}
 .leg.moving .foot{fill:#6fcf8f;stroke:#6fcf8f}
 .leg.sel .edge,.leg.sel .knee{stroke:#7fb8ff}
 .leg.sel .foot{stroke:#7fb8ff;stroke-width:5}
 .leg.sel .lab{fill:#7fb8ff !important;font-weight:700}
 .leg:hover .edge{stroke:#9aa6b6}
 .leg:focus{outline:none}
 .leg:focus-visible .foot{stroke:#fff;stroke-width:5}
 .legend{display:flex;gap:14px;justify-content:center;font-size:.8rem;color:#999;margin:0 0 10px}
 .legend i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px}
 .k-done{background:#6fcf8f}.k-sel{border:3px solid #7fb8ff}
 @media (min-width:900px){
  .legwrap{display:flex;gap:28px;align-items:flex-start}
  .mapcol{flex:0 1 420px}
  .cardcol{flex:0 1 520px;padding-top:24px}
  #legmap{max-height:none}
 }
 .card{border:1px solid #333;border-radius:10px;padding:10px 12px;background:#181818}
 .ctop{display:flex;gap:8px;align-items:baseline}
 .ctop output{margin-left:auto;font:14px ui-monospace,Menlo,Consolas,monospace}
 .card input[type=range]{width:100%;margin:10px 0}
 .card details{margin-top:8px;border-top:1px solid #2a2a2a;padding-top:4px}
 .cfg{display:flex;flex-wrap:wrap;gap:8px 12px;font-size:.9rem}
 .cfg input[type=number],.bar input[type=number]{width:4.5em;font:inherit;padding:4px;border-radius:6px;border:1px solid #444;background:#222;color:#eee}
 .cfg select{padding:4px 6px}
 .tool{width:48px;height:48px;padding:0;display:grid;place-items:center;border:0;border-radius:50%;
       background:rgba(0,0,0,.6);color:#fff;cursor:pointer}
 .tool:disabled{opacity:.5}
 .tool:focus{outline:none}
 .tool:focus-visible{outline:2px solid #fff}
 #record i{width:20px;height:20px;border-radius:50%;background:#f33;transition:all .2s}
 #record.on i{width:16px;height:16px;border-radius:3px}
 #hud,.tools{transition:opacity .3s}
 #view.fs{display:flex;align-items:center;justify-content:center;width:100%;height:100%}
 #view.fake{position:fixed;inset:0;z-index:10;height:100vh;height:100dvh}
 #view.fs #feed{width:100%;height:100%;max-height:none;aspect-ratio:auto}
 #view.idle{cursor:none}
 #view.idle #hud,#view.idle .tools{opacity:0}
 .bar{display:flex;flex-wrap:wrap;gap:10px 16px;justify-content:center;align-items:center;padding:12px}
 label{display:flex;align-items:center;gap:6px}
 select,.btn{font:inherit;padding:8px 12px;border-radius:8px;border:1px solid #444;background:#222;color:#eee;text-decoration:none;cursor:pointer}
 .btn[aria-pressed=true]{background:#2b4766;border-color:#4b7bb0}
 #qv{min-width:2ch}
 .muted{color:#999;font-size:.9rem}
 /* phone held sideways: the picture gets the whole screen height, controls are a scroll away */
 @media (orientation:landscape) and (max-height:540px){
  header{display:none}
  #feed{max-height:100vh;max-height:100dvh}
 }
</style>
</head><body>
<header>Spider Bot<small>{{SENSOR}}</small></header>
<div id="view">
 <img id="feed" src="/stream" alt="Live camera feed">
 <div id="hud" class="chip"></div>
 <div id="rec" class="chip" hidden><i></i><span id="rect">REC</span></div>
 <div id="toast" role="status"></div>
 <div id="legs" class="chip" role="status" hidden><span id="legst"></span></div>
 <div id="tankL" class="tank" role="slider" aria-label="Left legs" aria-valuemin="-100" aria-valuemax="100" aria-valuenow="0"><i class="up" aria-hidden="true">&#9650;</i><b></b><i class="down" aria-hidden="true">&#9660;</i><span>LEFT</span></div>
 <div id="tankR" class="tank" role="slider" aria-label="Right legs" aria-valuemin="-100" aria-valuemax="100" aria-valuenow="0"><i class="up" aria-hidden="true">&#9650;</i><b></b><i class="down" aria-hidden="true">&#9660;</i><span>RIGHT</span></div>
 <div class="tools">
  <button id="gear" class="tool" type="button" aria-label="Servo settings" title="Servo settings"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/></svg></button>
  <button id="photo" class="tool" type="button" aria-label="Save photo to SD card" title="Save photo to SD card"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M3 8h4l2-3h6l2 3h4v11H3z"/><circle cx="12" cy="13" r="3.5"/></svg></button>
  <button id="record" class="tool" type="button" aria-label="Start recording" title="Record video to SD card"><i></i></button>
  <button id="fs" class="tool" type="button"></button>
 </div>
</div>
<div class="bar">
 <label>Size <select id="size">{{SIZES}}</select></label>
 <label>Quality <input id="quality" type="range" min="10" max="95" step="5"><span id="qv"></span></label>
 <button id="flip" class="btn" type="button" aria-pressed="false">Flip</button>
 <a class="btn" href="/capture" download="snapshot.jpg">Save photo to phone</a>
 <a class="btn" href="/files" target="_blank">SD files</a>
 <span id="sd" class="muted"></span>
</div>
<div id="settings" role="dialog" aria-label="Servo settings" hidden>
 <div class="shead"><b>Servo settings</b><button id="sstop" class="btn stop" type="button">Stop all</button><button id="sclose" class="btn primary" type="button">Done</button></div>
 <p id="smsg" role="status"></p>
 <ol class="steps muted">
  <li>Tap a leg on the map.</li>
  <li>&#9664; and &#9654; turn it: tap for a small nudge, hold to keep it turning.</li>
  <li>Use them to check each leg turns the right way, and to set where the legs start.</li>
 </ol>
 <div class="legwrap"><div class="mapcol">
 <svg id="legmap" viewBox="0 -40 360 300" role="group" aria-label="Legs, seen from above. Tap one to set it up."></svg>
 <div class="legend" aria-hidden="true"><span><i class="k-done"></i>Turning</span><span><i class="k-sel"></i>Selected</span></div>
 </div><div class="cardcol">
 <div id="slist"></div>
 <div class="bar" style="justify-content:flex-start;padding:12px 0 0">
  <button id="srelax" class="btn" type="button">Relax all</button>
 </div>
 </div></div>
 <details class="more"><summary>Robot settings</summary>
  <p class="help">Walk pulse: how far from each servo's Stop pulse the signal goes with a slider all the way up. More is faster. Jog pulse and Tap nudge are for the arrows here.</p>
  <div class="bar" style="justify-content:flex-start;padding:0">
   <label>Walk pulse <input id="g_cruise_us" type="number" min="20" max="500" step="5"> &micro;s</label>
   <label>Jog pulse <input id="g_jog_us" type="number" min="10" max="300" step="5"> &micro;s</label>
   <label>Tap nudge <input id="g_nudge_ms" type="number" min="10" max="500" step="5"> ms</label>
   <a class="btn" href="/log" target="_blank">Event log</a>
  </div>
 </details>
</div>
<script>
 var $ = function (id) { return document.getElementById(id); };
 var view = $('view'), feed = $('feed'), hud = $('hud'), fsBtn = $('fs');
 var size = $('size'), quality = $('quality'), qv = $('qv'), flip = $('flip');
 var photoBtn = $('photo'), recBtn = $('record'), recBadge = $('rec'), recText = $('rect');
 var toastEl = $('toast'), sdInfo = $('sd');
 var BLANK = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7';
 var SVG = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="';
 var ICON_ENTER = SVG + 'M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg>';
 var ICON_EXIT = SVG + 'M9 4v5H4M20 9h-5V4M15 20v-5h5M4 15h5v5"/></svg>';
 var SD_TEXT = {none: 'No SD card', unformatted: 'SD card is not FAT32'};

 // ---- stream and settings
 var retry;
 function startStream() { clearTimeout(retry); feed.src = '/stream?t=' + Date.now(); }
 function stopStream() { clearTimeout(retry); feed.src = BLANK; }
 feed.onerror = function () {          // device busy or rebooting: try again shortly
   clearTimeout(retry);
   if (!document.hidden && $('settings').hidden) retry = setTimeout(startStream, 2000);
 };
 document.addEventListener('visibilitychange', function () {
   // a backgrounded phone tab would otherwise stall the camera until the send times out
   if (document.hidden) stopStream(); else { if ($('settings').hidden) startStream(); poll(); }
 });

 function api(url) {
   return fetch(url, {cache: 'no-store'}).then(function (r) { return r.json(); });
 }
 function toast(text) {
   toastEl.textContent = text;
   toastEl.classList.add('show');
   clearTimeout(toast.timer);
   toast.timer = setTimeout(function () { toastEl.classList.remove('show'); }, 2500);
 }
 var rec = {on: false, start: 0, fps: 0}, lastMsg = '';
 function clock(sec) { var m = Math.floor(sec / 60), s = sec % 60; return m + ':' + (s < 10 ? '0' : '') + s; }
 function tick() {
   if (!rec.on) return;
   var t = 'REC ' + clock(Math.floor((Date.now() - rec.start) / 1000));
   if (rec.fps) t += ' \\u00b7 ' + rec.fps.toFixed(1) + ' fps';
   recText.textContent = t;
 }
 setInterval(tick, 1000);
 function show(s) {
   if (s.error) { toast(s.error); return; }
   var t = s.w + '\\u00d7' + s.h;
   if (s.streaming) t += ' \\u00b7 ' + s.fps.toFixed(1) + ' fps \\u00b7 ' + s.mbps.toFixed(2) + ' MB/s';
   hud.textContent = t;
   sdInfo.textContent = s.sd === 'ok' ? 'SD: ' + s.sd_free.toFixed(1) + ' GB free' : (SD_TEXT[s.sd] || 'SD card error');
   rec.on = !!s.rec;
   recBtn.classList.toggle('on', rec.on);
   recBtn.setAttribute('aria-label', rec.on ? 'Stop recording' : 'Start recording');
   recBadge.hidden = !rec.on;
   if (rec.on) { rec.start = Date.now() - s.rec_s * 1000; rec.fps = s.rec_fps; tick(); }
   var noBot = s.robot === false;
   $('legs').hidden = !noBot;
   $('legst').textContent = 'No servo driver found: camera only';
   $('tankL').hidden = $('tankR').hidden = noBot;
   if (s.msg && s.msg !== lastMsg) toast(s.msg);
   lastMsg = s.msg || '';
 }
 function poll() {
   if (!document.hidden) api('/status').then(show, function () { hud.textContent = 'Camera not reachable'; });
 }
 function set(query) {
   api('/set?' + query).then(show, function () { toast('Setting failed'); });
 }
 size.onchange = function () { set('size=' + size.value); };
 quality.oninput = function () { qv.textContent = quality.value; };
 quality.onchange = function () { set('quality=' + quality.value); };
 flip.onclick = function () {
   var on = flip.getAttribute('aria-pressed') !== 'true';
   flip.setAttribute('aria-pressed', on);
   set('vflip=' + (on ? 1 : 0));
 };
 photoBtn.onclick = function () {
   photoBtn.disabled = true;
   api('/photo').then(function (s) {
     show(s);
     if (s.saved) toast('Saved ' + s.saved);
   }, function () { toast('Photo failed'); }).then(function () { photoBtn.disabled = false; });
 };
 recBtn.onclick = function () {
   recBtn.disabled = true;
   api('/record?on=' + (rec.on ? 0 : 1)).then(function (s) {
     show(s);
     if (s.saved) toast('Saved ' + s.saved);
     else if (s.rec) toast('Recording to ' + s.rec_file);
   }, function () { toast('Recording failed'); }).then(function () { recBtn.disabled = false; });
 };

 // the camera has no clock of its own: give it the phone's, so SD files get real dates
 var now = new Date();
 fetch('/settime?t=' + [now.getFullYear(), now.getMonth() + 1, now.getDate(),
       now.getHours(), now.getMinutes(), now.getSeconds()].join(','), {cache: 'no-store'});
 api('/status').then(function (s) {
   size.value = s.size;
   quality.value = qv.textContent = s.quality;
   flip.setAttribute('aria-pressed', !!s.vflip);
   show(s);
 }, function () {});
 setInterval(poll, 2000);

 // ---- full screen: the real Fullscreen API where there is one (Android, desktop, iPad),
 // otherwise (iPhone Safari) the picture is pinned over the whole page instead.
 function fsElement() { return document.fullscreenElement || document.webkitFullscreenElement; }
 function isFs() { return !!fsElement() || view.classList.contains('fake'); }
 function fakeFs(on) {
   view.classList.toggle('fake', on);
   document.documentElement.classList.toggle('noscroll', on);
   sync();
 }
 function lockLandscape() {
   var o = screen.orientation;
   if (o && o.lock) o.lock('landscape').catch(function () {});
 }
 function enterFs() {
   var req = view.requestFullscreen || view.webkitRequestFullscreen, p;
   if (!req) return fakeFs(true);
   try { p = req.call(view, {navigationUI: 'hide'}); } catch (e) { return fakeFs(true); }
   if (p && p.then) p.then(lockLandscape, function () { fakeFs(true); });
   else lockLandscape();
 }
 function exitFs() {
   if (fsElement()) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
   if (view.classList.contains('fake')) fakeFs(false);
 }
 function toggleFs() { if (isFs()) exitFs(); else enterFs(); }
 function sync() {
   var on = isFs();
   view.classList.toggle('fs', on);
   fsBtn.innerHTML = on ? ICON_EXIT : ICON_ENTER;
   fsBtn.setAttribute('aria-label', on ? 'Exit full screen' : 'Full screen');
   fsBtn.title = on ? 'Exit full screen (F)' : 'Full screen (F)';
   if (!on && screen.orientation && screen.orientation.unlock) {
     try { screen.orientation.unlock(); } catch (e) {}
   }
   wake();
 }
 document.addEventListener('fullscreenchange', sync);
 document.addEventListener('webkitfullscreenchange', sync);
 document.addEventListener('fullscreenerror', function () { fakeFs(true); });
 document.addEventListener('webkitfullscreenerror', function () { fakeFs(true); });
 fsBtn.onclick = toggleFs;

 // in full screen the overlay fades after 3 s; any touch or mouse move brings it back
 var idleTimer;
 function wake() {
   view.classList.remove('idle');
   clearTimeout(idleTimer);
   if (isFs()) idleTimer = setTimeout(function () { view.classList.add('idle'); }, 3000);
 }
 view.addEventListener('pointermove', wake);
 view.addEventListener('pointerdown', wake);

 // double-tap the picture to toggle full screen
 var lastTap = 0;
 feed.addEventListener('pointerup', function () {
   var now = Date.now();
   if (now - lastTap < 350) { lastTap = 0; toggleFs(); } else lastTap = now;
 });
 document.addEventListener('keydown', function (e) {
   if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
   if (e.key === 'f' || e.key === 'F') toggleFs();
   else if (e.key === 'Escape' && view.classList.contains('fake')) fakeFs(false);
 });
 sync();

 // ---- tank sliders: drag up to walk that side forward, down for back; let go to stop
 function Tank(el) {
   var knob = el.querySelector('b'), v = 0, id = null;
   function place(y) {
     var r = el.getBoundingClientRect(), half = (r.height - 60) / 2;
     var d = Math.max(-half, Math.min(half, r.top + r.height / 2 - y));
     v = Math.round(d / half * 100);
     if (Math.abs(v) < 8) v = 0;                  // a dead zone around stop
     knob.style.transform = 'translateY(' + (-d) + 'px)';
     el.setAttribute('aria-valuenow', v);
   }
   function release() {
     id = null; v = 0; knob.style.transform = '';
     el.classList.remove('on'); el.setAttribute('aria-valuenow', 0);
   }
   el.addEventListener('pointerdown', function (e) {
     id = e.pointerId; el.setPointerCapture(id); el.classList.add('on'); place(e.clientY); e.preventDefault();
   });
   el.addEventListener('pointermove', function (e) { if (e.pointerId === id) place(e.clientY); });
   el.addEventListener('pointerup', release);
   el.addEventListener('pointercancel', release);
   el.addEventListener('lostpointercapture', release);
   return {value: function () { return v; }, stop: release};
 }
 var tankL = Tank($('tankL')), tankR = Tank($('tankR')), sent = '0,0', driving = false;
 // keyboard: W/S left side, Up/Down right side, while held
 var keys = {};
 document.addEventListener('keydown', function (e) { if (e.target.tagName !== 'INPUT') keys[e.key] = true; });
 document.addEventListener('keyup', function (e) { delete keys[e.key]; });
 window.addEventListener('blur', function () { keys = {}; tankL.stop(); tankR.stop(); });
 function speeds() {
   var l = tankL.value(), r = tankR.value();
   if (keys.w || keys.W) l = 100; if (keys.s || keys.S) l = -100;
   if (keys.ArrowUp) r = 100; if (keys.ArrowDown) r = -100;
   return [l, r];
 }
 // send while moving (the robot stops by itself if these stop arriving), then one stop
 setInterval(function () {
   if (driving || !$('settings').hidden) return;
   var sp = speeds(), key = sp.join(',');
   if (key === '0,0' && sent === '0,0') return;
   driving = true;
   api('/drive?l=' + sp[0] + '&r=' + sp[1]).then(function (s) {
     if (s.error) toast(s.error); else sent = key;
   }, function () {
     if (key !== '0,0') toast('Robot not reachable. It stops by itself.');
   }).then(function () { driving = false; });
 }, 150);

 // ---- settings: turn each servo by hand, and its setup
 var panel = $('settings'), slist = $('slist'), smsg = $('smsg'), cards = {}, openCal = {}, polling;
 function msg(text) { smsg.textContent = text; clearTimeout(msg.t); msg.t = setTimeout(function () { smsg.textContent = ''; }, 5000); }
 function el(tag, attrs, text) {
   var e = document.createElement(tag);
   for (var k in attrs) e.setAttribute(k, attrs[k]);
   if (text !== undefined) e.textContent = text;
   return e;
 }
 function reply(st) {
   if (st.error) { msg(st.error); return false; }
   update(st); return true;
 }
 function call(url) { return api(url).then(reply, function () { msg('Robot not reachable'); }); }
 function field(card, label, key, s, unit, step) {
   var lab = el('label', {}, label + ' ');
   var inp = el('input', {type: 'number', step: step});
   inp.value = s[key];
   inp.onchange = function () { saveSetting(s.ch, key + '=' + inp.value); };
   lab.appendChild(inp);
   if (unit) lab.appendChild(document.createTextNode(' ' + unit));
   card.inputs[key] = inp;
   return lab;
 }
 // hold to jog: repeat while pressed (the robot stops the servo if these stop coming)
 var jogEnds = [];
 function jogButton(ch, dir, label) {
   // a tap is one short nudge (Tap nudge, in Robot settings); holding past 350 ms turns it on
   // until let go. One request at a time, so a slow reply can't stack up holds after the release.
   var b = el('button', {'class': 'btn', type: 'button', 'aria-label': label}, dir < 0 ? '◀' : '▶');
   var held = false, holding = false, busy = false, stopDue = false, timer = null;
   function send(q) {
     busy = true;
     api('/jog?ch=' + ch + '&' + q).then(reply, function () {}).then(function () {
       busy = false;
       if (holding) setTimeout(next, 100); else next();
     });
   }
   function next() { if (busy) return; if (holding) send('dir=' + dir); else if (stopDue) { stopDue = false; send('dir=0'); } }
   function start(e) {
     if (held) return; held = true; stopDue = false;
     if (!busy) send('dir=' + dir + '&nudge=1');
     timer = setTimeout(function () { if (held) { holding = true; next(); } }, 350);
     if (e) e.preventDefault();
   }
   function end() {
     if (!held) return; held = false; clearTimeout(timer);
     if (holding) { holding = false; stopDue = true; next(); }
   }
   b.addEventListener('pointerdown', function (e) { b.setPointerCapture(e.pointerId); start(e); });
   b.addEventListener('pointerup', end); b.addEventListener('pointercancel', end); b.addEventListener('lostpointercapture', end);
   b.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Enter') start(e); });
   b.addEventListener('keyup', end); b.addEventListener('blur', end);
   jogEnds.push(end);
   return b;
 }
 // ---- the leg map: the robot from above; tap a leg to set it up
 var sel = null, mapLegs = {};
 function drawMap(st) {
   var NS = 'http://www.w3.org/2000/svg', svg = $('legmap');
   svg.textContent = ''; mapLegs = {};
   function add(tag, attrs, parent) { var e = document.createElementNS(NS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); (parent || svg).appendChild(e); return e; }
   var defs = add('defs', {});
   var g1 = add('linearGradient', {id: 'shell', x1: 0, y1: 0, x2: 0, y2: 1}, defs);
   add('stop', {offset: 0, 'stop-color': '#3b4250'}, g1); add('stop', {offset: 1, 'stop-color': '#1c2027'}, g1);
   var g2 = add('linearGradient', {id: 'abdomen', x1: 0, y1: 0, x2: 0, y2: 1}, defs);
   add('stop', {offset: 0, 'stop-color': '#2a2f38'}, g2); add('stop', {offset: 1, 'stop-color': '#14171c'}, g2);
   var g3 = add('radialGradient', {id: 'lens', cx: .4, cy: .35, r: .7}, defs);
   add('stop', {offset: 0, 'stop-color': '#9fd4ff'}, g3); add('stop', {offset: .35, 'stop-color': '#2a6db5'}, g3); add('stop', {offset: 1, 'stop-color': '#0a1424'}, g3);
   var t = add('text', {x: 180, y: -26, 'text-anchor': 'middle'}); t.textContent = '▲ FRONT';
   var cx = 180, KNEE = [-58, -22, 14, 48], FOOT = [-82, -34, 26, 70];   // degrees from straight out
   st.servos.forEach(function (s) {
     var dir = s.side === 'L' ? -1 : 1, i = s.pos;
     var rx = cx + dir * 26, ry = 88 + i * 20;
     var ka = KNEE[i] * Math.PI / 180, fa = FOOT[i] * Math.PI / 180;
     var kx = rx + dir * 58 * Math.cos(ka), ky = ry + 58 * Math.sin(ka);
     var fx = kx + dir * 62 * Math.cos(fa), fy = ky + 62 * Math.sin(fa);
     var g = add('g', {'class': 'leg', tabindex: 0, role: 'button'});
     var d = 'M' + rx + ' ' + ry + ' L' + kx + ' ' + ky + ' L' + fx + ' ' + fy;
     add('path', {d: d, 'class': 'bone'}, g);
     add('path', {d: d, 'class': 'edge'}, g);
     add('rect', {x: rx - 9, y: ry - 6, width: 18, height: 12, rx: 3, 'class': 'servo',
                  transform: 'rotate(' + (dir * KNEE[i] * .5) + ' ' + rx + ' ' + ry + ')'}, g);
     add('circle', {cx: kx, cy: ky, r: 4.5, 'class': 'knee'}, g);
     add('circle', {cx: fx, cy: fy, r: 13, fill: 'transparent'}, g);             // a bigger target for a finger
     add('circle', {cx: fx, cy: fy, r: 10, 'class': 'foot'}, g);
     var lab = add('text', {x: fx + dir * 16, y: fy + 4, 'text-anchor': s.side === 'L' ? 'end' : 'start', 'class': 'lab'}, g);
     lab.textContent = s.side + (i + 1);
     function pick() { sel = s.ch; build(st); }
     g.addEventListener('click', pick);
     g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
     mapLegs[s.ch] = {g: g, name: s.name};
   });
   add('path', {d: 'M150 160 Q180 150 210 160 L218 205 Q180 250 142 205 Z', fill: 'url(#abdomen)', stroke: '#4a5260', 'stroke-width': 1.5});
   [176, 192, 208].forEach(function (y, k) {
     var w = 34 - k * 4;
     add('path', {d: 'M' + (cx - w) + ' ' + y + ' Q' + cx + ' ' + (y + 8) + ' ' + (cx + w) + ' ' + y, fill: 'none', stroke: '#3a414d', 'stroke-width': 1.5});
   });
   add('circle', {cx: cx, cy: 224, r: 2.5, fill: '#6fcf8f'});
   add('path', {d: 'M180 52 L210 66 L216 104 L210 150 L180 162 L150 150 L144 104 L150 66 Z', fill: 'url(#shell)', stroke: '#5b6576', 'stroke-width': 1.5});
   add('path', {d: 'M180 72 L180 146 M162 96 L198 96 M160 124 L200 124', stroke: '#2b313b', 'stroke-width': 2, fill: 'none'});
   add('path', {d: 'M162 58 Q180 22 198 58 Z', fill: '#262b33', stroke: '#5b6576', 'stroke-width': 1.5});
   add('circle', {cx: cx, cy: 46, r: 9, fill: 'url(#lens)', stroke: '#11161d', 'stroke-width': 2});
   add('circle', {cx: cx - 3, cy: 43, r: 2, fill: '#e8f4ff', opacity: .8});
   add('circle', {cx: cx - 13, cy: 53, r: 2.2, fill: '#ff5b5b'});
   add('circle', {cx: cx + 13, cy: 53, r: 2.2, fill: '#ff5b5b'});
 }
 function build(st) {
   jogEnds.forEach(function (f) { f(); }); jogEnds = [];   // let go of the old card's buttons
   if (sel === null || !st.servos.some(function (s) { return s.ch === sel; })) sel = st.servos[0].ch;
   var focusMap = document.activeElement && document.activeElement.closest && document.activeElement.closest('#legmap');
   drawMap(st);
   if (focusMap && mapLegs[sel]) mapLegs[sel].g.focus();
   ['cruise_us', 'jog_us', 'nudge_ms'].forEach(function (k) { $('g_' + k).value = st[k]; });
   slist.textContent = ''; cards = {};
   st.servos.filter(function (s) { return s.ch === sel; }).forEach(function (s) {
     var card = el('div', {'class': 'card', style: 'border-color:#4b7bb0'}); card.inputs = {};
     var top = el('div', {'class': 'ctop'});
     top.appendChild(el('b', {}, s.name));
     top.appendChild(el('span', {'class': 'muted'}, 'channel ' + s.ch));
     card.out = el('output', {});
     top.appendChild(card.out);
     card.appendChild(top);
     var row = el('div', {'class': 'cfg', style: 'margin:10px 0 2px'});
     row.appendChild(jogButton(s.ch, -1, s.name + ': jog back'));
     row.appendChild(jogButton(s.ch, 1, s.name + ': jog forward'));
     card.appendChild(row);
     var cal = el('details', {}); cal.open = !!openCal[s.ch];
     cal.ontoggle = function () { openCal[s.ch] = cal.open; };
     cal.appendChild(el('summary', {}, 'Tune and wiring'));
     cal.appendChild(el('p', {'class': 'help'}, 'Stop: the pulse it stands still at. If the leg creeps while walking slowly, or turns faster one way than the other, move this toward the slow side. Reversed: tick it if the leg turns the wrong way for forward.'));
     var c = el('div', {'class': 'cfg'});
     c.appendChild(field(card, 'Stop', 'stop', s, 'µs', 1));
     var inv = el('label', {}), cb = el('input', {type: 'checkbox'});
     cb.checked = !!s.invert;
     cb.onchange = function () { saveSetting(s.ch, 'invert=' + (cb.checked ? 1 : 0)); };
     inv.appendChild(cb); inv.appendChild(document.createTextNode(' Reversed'));
     c.appendChild(inv);
     var side = el('select', {'aria-label': s.name + ' side'});
     [['L', 'Left side'], ['R', 'Right side']].forEach(function (o) { side.appendChild(el('option', {value: o[0]}, o[1])); });
     side.value = s.side;
     side.onchange = function () { saveSetting(s.ch, 'side=' + side.value); };
     var pos = el('select', {'aria-label': s.name + ' position'});
     ['front', '2nd', '3rd', 'back'].forEach(function (t, i) { pos.appendChild(el('option', {value: i}, t)); });
     pos.value = s.pos;
     pos.onchange = function () { saveSetting(s.ch, 'pos=' + pos.value); };
     c.appendChild(side); c.appendChild(pos);
     cal.appendChild(c);
     card.appendChild(cal);
     slist.appendChild(card);
     cards[s.ch] = card;
   });
   update(st);
 }
 function update(st) {
   st.servos.forEach(function (s) {
     var moving = st.moving.indexOf(s.ch) >= 0;
     var m = mapLegs[s.ch];
     if (m) {
       m.g.setAttribute('class', 'leg' + (moving ? ' moving' : '') + (s.ch === sel ? ' sel' : ''));
       m.g.setAttribute('aria-label', m.name + (moving ? ', turning' : '') + (s.ch === sel ? ', selected' : ''));
     }
     var card = cards[s.ch]; if (!card) return;
     card.out.textContent = moving ? 'Turning' : 'Still';
   });
 }
 function saveSetting(ch, query) {
   api('/servocfg?ch=' + ch + '&' + query).then(function (st) {
     if (st.error) { msg('Not saved: ' + st.error); api('/servos').then(build, function () {}); return; }
     build(st); msg('Saved');
   }, function () { msg('Robot not reachable'); });
 }
 ['cruise_us', 'jog_us', 'nudge_ms'].forEach(function (k) {
   $('g_' + k).onchange = function () { saveSetting('all', k + '=' + $('g_' + k).value); };
 });
 function all(what) { return call('/servoall?do=' + what); }
 $('sstop').onclick = function () {
   jogEnds.forEach(function (f) { f(); });   // a finger still on an arrow must not restart a leg
   all('stop').then(function (ok) { if (ok) msg('All legs stopped'); });
 };
 $('srelax').onclick = function () { all('relax'); };
 $('gear').onclick = function () {
   tankL.stop(); tankR.stop();
   if (isFs()) exitFs();                     // the panel sits outside the full-screen picture
   api('/servoall?do=hold').then(function (st) {
     if (st.error) { toast(st.error); return; }
     // the live view takes most of the board's time; pause it so a tap's stop lands at once
     stopStream();
     build(st); panel.hidden = false; $('sclose').focus();
     clearInterval(polling);
     polling = setInterval(function () { api('/servos').then(function (s) { if (!s.error) update(s); }, function () {}); }, 400);
   }, function () { toast('Robot not reachable'); });
 };
 $('sclose').onclick = function () {
   clearInterval(polling);
   panel.hidden = true; $('gear').focus(); startStream();
   api('/servoall?do=release').then(function () {}, function () {});
 };
</script>
</body></html>
"""

FILES_PAGE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<title>SD card - XIAO Cam</title>
<style>
 :root{color-scheme:dark}
 body{margin:0;padding:14px;background:#111;color:#eee;font:16px/1.4 system-ui,sans-serif}
 h1{margin:0 0 2px;font-size:1.15rem}
 p{margin:0 0 14px;color:#999}
 table{width:100%;border-collapse:collapse}
 td{padding:10px 6px;border-top:1px solid #2a2a2a}
 td.n{text-align:right;color:#999;white-space:nowrap}
 a{color:#8cb8ff}
</style>
</head><body>
<h1>SD card</h1>
<p>{{SUMMARY}}</p>
<table>{{ROWS}}</table>
</body></html>
"""

# ---------------------------------------------------------------- startup helpers
def safe_mode_requested():
    """Press BOOT (GPIO0) in the first 2 s after reset to skip the app and keep the REPL."""
    boot = Pin(0, Pin.IN, Pin.PULL_UP)
    print("Press BOOT within 2 s to enter safe mode...")
    for _ in range(20):
        if boot.value() == 0:
            return True
        time.sleep_ms(100)
    return False


def start_ap():
    if not AP_PASSWORD or len(AP_PASSWORD) < 8:
        log.err("no Wi-Fi password: wifi_secret.py is missing or under 8 characters")
        raise RuntimeError("Copy wifi_secret.example.py to wifi_secret.py, set a password "
                           "of at least 8 characters, and copy it to the board")
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    ap.config(essid=AP_SSID, password=AP_PASSWORD, channel=AP_CHANNEL,
              authmode=network.AUTH_WPA2_PSK)
    while not ap.active():
        time.sleep_ms(100)
    ip = ap.ifconfig()[0]
    log.ok("access point '%s' up at %s" % (AP_SSID, ip))
    return ip


def init_camera():
    # XIAO ESP32S3 Sense camera pin mapping. Starts at VGA, which every sensor can do;
    # setup_camera() then switches to the default size.
    return Camera(
        data_pins=[15, 17, 18, 16, 14, 12, 11, 48],
        vsync_pin=38,
        href_pin=47,
        sda_pin=40,
        scl_pin=39,
        pclk_pin=13,
        xclk_pin=10,
        xclk_freq=XCLK_HZ,
        powerdown_pin=-1,
        reset_pin=-1,
        pixel_format=PixelFormat.JPEG,
        frame_size=FrameSize.VGA,
        jpeg_quality=DEFAULT_QUALITY,
        fb_count=2,                 # the driver allows at most 2 in this mode
        grab_mode=GrabMode.LATEST,  # always hand out the newest frame (lowest latency)
    )


# camera-API 0.6 has properties (cam.sensor_name); older builds only get_/set_ methods
def cam_get(name):
    try:
        return getattr(cam, name)
    except AttributeError:
        return getattr(cam, "get_" + name)()


def cam_set(name, value):
    try:
        setattr(cam, name, value)
    except AttributeError:
        getattr(cam, "set_" + name)(value)


state = {"size": DEFAULT_SIZE, "quality": DEFAULT_QUALITY, "vflip": 0, "w": 0, "h": 0}
stats = {"fps": 0.0, "mbps": 0.0, "kb": 0.0}
sizes = {}                          # page key -> FrameSize, for the sizes this sensor can do


def apply_size(key):
    fs = sizes[key]
    if fs == FrameSize.QVGA:
        # reconfigure() ignores QVGA (it's that argument's default value), so start
        # at VGA, which sizes the buffers big enough, then shrink with the property
        cam.reconfigure(frame_size=FrameSize.VGA)
        cam_set("frame_size", fs)
    else:
        cam.reconfigure(frame_size=fs)
    cam_set("quality", state["quality"])        # re-apply in case the re-init reset them
    cam_set("vflip", bool(state["vflip"]))
    state["size"] = key
    state["w"] = cam_get("pixel_width")
    state["h"] = cam_get("pixel_height")


def setup_camera():
    """Start the camera at the default size and build the page for this sensor."""
    global cam, PAGE
    cam = init_camera()
    sensor = cam_get("sensor_name")
    biggest = cam_get("max_frame_size")
    options = []
    for key, name, label in SIZES:
        fs = getattr(FrameSize, name, None)
        if fs is not None and fs <= biggest:
            sizes[key] = fs
            largest = key
            options.append('<option value="%s">%s</option>' % (key, label))
    apply_size(DEFAULT_SIZE if DEFAULT_SIZE in sizes else largest)
    print("Camera %s at %dx%d, quality %d" % (sensor, state["w"], state["h"], state["quality"]))
    state["sensor"] = sensor
    PAGE = PAGE.replace("{{SENSOR}}", sensor).replace("{{SIZES}}", "".join(options)).encode()

# ---------------------------------------------------------------- SD card
SD_TEXT = {"none": "No SD card", "unformatted": "SD card is not FAT32"}
sd = None                           # machine.SDCard, created once
sd_state = "none"                   # "ok", "none" or "unformatted"
sd_free = 0.0                       # GB, refreshed after each save
counters = {"IMG": 0, "VID": 0}     # highest file number used so far


def mount_sd():
    """Mount the card if it isn't already. Returns True when it can be written to."""
    global sd, sd_state
    if sd_state == "ok":
        return True
    try:
        if sd is None:
            # Native SD mode (1 data line) writes ~50% faster than SPI mode here. A card
            # used in SPI mode stays in it until it loses power, so stick to this one.
            sd = machine.SDCard(slot=1, width=1, sck=7, cmd=9, data=(8,), freq=40000000)
        os.mount(sd, SD_PATH)
    except OSError as e:
        sd_state = "unformatted" if e.errno == 19 else "none"
        return False
    try:
        os.mkdir(DCIM)
    except OSError:
        pass                        # already there
    for name in os.listdir(DCIM):
        kind, num = name[:3], name[4:8]
        if kind in counters and num.isdigit():
            counters[kind] = max(counters[kind], int(num))
    sd_state = "ok"
    refresh_free()
    return True


def refresh_free():
    global sd_free
    try:
        st = os.statvfs(SD_PATH)
        sd_free = st[0] * st[3] / 1e9
    except OSError:
        pass


def sd_error(err):
    """Message for a failed SD write. Anything but a full card is treated as the card
    having gone away, so the next save tries mounting it again."""
    global sd_state
    if err.errno == 28:
        return "SD card is full"
    sd_state = "none"
    try:
        os.umount(SD_PATH)
    except OSError:
        pass
    return "SD card error"


def next_name(kind, ext):
    counters[kind] += 1
    return "%s_%04d.%s" % (kind, counters[kind], ext)


class AviWriter:
    """Writes a Motion-JPEG AVI: the camera's JPEG frames in a row, then an index.

    Values that depend on the whole clip (frame count, frame rate) are written as zeros
    at first and filled in by finish(). The file is flushed every few seconds, so a
    power cut still leaves a clip that VLC or ffmpeg can repair and play.
    """
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.f = open(DCIM + "/" + name, "wb")
        self.sizes = array.array("I")   # every frame's size, for the index
        self.movi = 4                   # bytes in the 'movi' list, counting its own tag
        self.biggest = 0
        self.chunk = bytearray(8)
        self.t0 = self.synced = time.ticks_ms()
        self.f.write(self.header(0, 0))

    def add(self, frame):
        n = len(frame)
        struct.pack_into("<4sI", self.chunk, 0, b"00dc", n)
        self.f.write(self.chunk)
        self.f.write(frame)
        if n & 1:
            self.f.write(b"\0")         # chunks are padded to an even length
        self.sizes.append(n)
        self.movi += 8 + n + (n & 1)
        if n > self.biggest:
            self.biggest = n
        now = time.ticks_ms()
        if time.ticks_diff(now, self.synced) > 5000:
            self.f.flush()              # puts the current length in the directory entry
            self.synced = now

    def seconds(self):
        return time.ticks_diff(time.ticks_ms(), self.t0) / 1000

    def header(self, frames, secs):
        w, h = self.w, self.h
        fps = frames / secs if secs > 0 else 0
        avih = struct.pack("<14I", int(1000000 / fps) if fps else 0, int(self.movi / secs) if secs else 0,
                           0, 0x10, frames, 0, 1, self.biggest, w, h, 0, 0, 0, 0)
        strh = struct.pack("<4s4sIHHIIIIIIIIhhhh", b"vids", b"MJPG", 0, 0, 0, 0,
                           1000, int(fps * 1000 + 0.5), 0, frames, self.biggest, 0xFFFFFFFF, 0, 0, 0, w, h)
        strf = struct.pack("<IiiHH4sIiiII", 40, w, h, 1, 24, b"MJPG", w * h * 3, 0, 0, 0, 0)
        strl = b"LIST" + struct.pack("<I", 116) + b"strlstrh" + struct.pack("<I", 56) + strh + \
            b"strf" + struct.pack("<I", 40) + strf
        hdrl = b"LIST" + struct.pack("<I", 192) + b"hdrlavih" + struct.pack("<I", 56) + avih + strl
        riff = 4 + len(hdrl) + 8 + self.movi + 8 + 16 * frames
        return b"RIFF" + struct.pack("<I", riff) + b"AVI " + hdrl + \
            b"LIST" + struct.pack("<I", self.movi) + b"movi"

    async def finish(self):
        """Write the index and the real header, then close. Returns (frames, seconds)."""
        frames, secs = len(self.sizes), self.seconds()
        f = self.f
        try:
            f.write(b"idx1" + struct.pack("<I", 16 * frames))
            buf = bytearray(16 * 256)
            off, k = 4, 0               # offsets count from the 'movi' tag
            for n in self.sizes:
                struct.pack_into("<4sIII", buf, k, b"00dc", 0x10, off, n)
                off += 8 + n + (n & 1)
                k += 16
                if k == len(buf):
                    f.write(buf)
                    k = 0
                    await asyncio.sleep_ms(0)   # long clips: let the stream keep going
            if k:
                f.write(memoryview(buf)[:k])
            f.seek(0)
            f.write(self.header(frames, secs))
        finally:
            f.close()
        return frames, secs


recorder = None                     # AviWriter while recording
rec_t0 = 0                          # when the current recording started (all its files)
rec_msg = ""                        # why the last recording stopped on its own, if it did


def start_recording():
    global recorder, rec_msg
    recorder = AviWriter(next_name("VID", "AVI"), state["w"], state["h"])
    rec_msg = ""


async def stop_recording():
    """Finish the current file. Returns its name, or None if nothing was recording."""
    global recorder
    r, recorder = recorder, None    # the camera task stops feeding it straight away
    if r is None:
        return None
    try:
        frames, secs = await r.finish()
        log.ok("saved %s: %d frames in %.1f s (%.1f fps)" % (r.name, frames, secs, frames / max(secs, 0.001)))
    except OSError as e:
        log.err("could not finish %s: %s" % (r.name, sd_error(e)))
    refresh_free()
    return r.name


def recording_failed(err):
    """A frame couldn't be written: close what we have (VLC can still repair it)."""
    global recorder, rec_msg
    r, recorder = recorder, None
    rec_msg = sd_error(err)
    try:
        r.f.close()
    except OSError:
        pass
    log.err("recording stopped: %s (%s)" % (rec_msg, err))

# ---------------------------------------------------------------- HTTP helpers
STATUS = {200: "OK", 400: "Bad Request", 404: "Not Found", 500: "Internal Server Error",
          503: "Service Unavailable"}


async def send(writer, code, ctype, body, extra=""):
    if isinstance(body, str):
        body = body.encode()
    head = "HTTP/1.1 %d %s\r\nContent-Type: %s\r\nContent-Length: %d\r\n%sConnection: close\r\n\r\n" % (
        code, STATUS.get(code, ""), ctype, len(body), extra)
    writer.write(head.encode())
    writer.write(body)
    await writer.drain()


async def send_error(writer, code, message):
    await send(writer, code, "application/json", json.dumps({"error": message}))


def parse_query(query):
    params = {}
    for pair in query.split("&"):
        if "=" in pair:
            k, v = pair.split("=", 1)
            params[k] = v
    return params


def raw_socket(writer):
    """The socket under an asyncio stream, set up for sending big frames fast.

    asyncio pushes a large write out a few KB at a time and polls in between, which
    caps throughput. A blocking sendall() lets lwIP refill the TCP window the moment
    an ACK arrives. Nothing else is served during a send, so the timeout keeps a
    stalled viewer from freezing the server for long.
    """
    sock = writer.s
    sock.settimeout(SEND_TIMEOUT_S)
    try:
        # don't hold back the last small packet of each frame waiting for an ACK
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    except (AttributeError, OSError):
        pass
    return sock


def status_json(**extra):
    s = dict(state)
    s.update(stats)
    s["streaming"] = viewer is not None
    s["robot"] = robot is not None
    s["legs_ready"] = robot is not None
    s["sd"] = sd_state
    s["sd_free"] = round(sd_free, 1)
    s["msg"] = rec_msg
    s["rec"] = 0
    if recorder is not None:
        secs = recorder.seconds()
        s["rec"] = 1
        s["rec_file"] = recorder.name
        s["rec_s"] = time.ticks_diff(time.ticks_ms(), rec_t0) // 1000
        s["rec_fps"] = round(len(recorder.sizes) / secs, 1) if secs > 0 else 0.0
    s.update(extra)
    return json.dumps(s)

# ---------------------------------------------------------------- camera loop
# One task captures every frame, writes it to the card while recording, and sends it to
# the live viewer, whose socket is non-blocking: the task hands the network stack as
# much as it will take and moves on, and Wi-Fi transmits it on the other CPU core while
# this task writes the card, so recording and the live view overlap. If the phone falls
# behind, the rest of its current frame is kept and pushed out as room frees up, and it
# skips frames meanwhile: the phone gets fewer frames, the recording never waits for it.
# One viewer at a time: a new one (or a page reload) takes over.
viewer = None                       # socket of the live viewer, if any
view_rest = None                    # unsent part of the viewer's current frame, if any
view_buf = bytearray(256 * 1024)    # holds that part; grows if a frame won't fit
view_t = 0                          # when the viewer last accepted data
view_frames = view_bytes = 0        # counters for the fps / MB/s shown on the page
PART = "\r\n--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n"


def keep_for_viewer(parts):
    """Copy the unsent parts of a frame so the camera buffer can be given back."""
    global view_buf, view_rest
    total = sum(len(p) for p in parts)
    if total > len(view_buf):
        view_buf = bytearray(total + total // 2)
    mv = memoryview(view_buf)
    pos = 0
    for p in parts:
        mv[pos:pos + len(p)] = p
        pos += len(p)
    view_rest = mv[:total]


def view_write(data):
    """Non-blocking send: how many bytes the network stack took (0 when it's full)."""
    global view_t, view_bytes
    try:
        n = viewer.write(data) or 0 # None means the send buffer is full right now
    except OSError as e:
        if e.errno not in (11, 12): # EAGAIN, ENOMEM: busy or short of RAM, try later
            raise
        n = 0
    if n:
        view_t = time.ticks_ms()
        view_bytes += n
    return n


def view_offer(frame):
    """Give the viewer this frame if it's ready for a new one, else push its backlog."""
    global view_rest, view_frames
    if view_rest is not None:       # still busy with an earlier frame
        n = view_write(view_rest)
        if n == len(view_rest):
            view_rest = None
            view_frames += 1
        elif n:
            view_rest = view_rest[n:]
        return
    head = (PART % len(frame)).encode()
    n = view_write(head)
    if n == 0:
        return                      # no room at all: skip this frame for the viewer
    if n < len(head):
        keep_for_viewer((memoryview(head)[n:], frame))
        return
    n = view_write(frame)           # straight from the camera's buffer when it fits
    if n == len(frame):
        view_frames += 1
    else:
        keep_for_viewer((frame[n:],))


def view_check(now):
    """Drop a viewer that has stopped taking data; returns True if it was dropped."""
    global viewer, view_rest
    if time.ticks_diff(now, view_t) > SEND_TIMEOUT_S * 1000:
        viewer = view_rest = None   # its handler closes the socket
        return True
    return False


async def camera_task():
    global viewer, view_rest, view_frames, view_bytes
    frames = size = 0
    t0 = last_log = time.ticks_ms()
    while True:
        if viewer is None and recorder is None:
            stats["fps"] = stats["mbps"] = 0.0
            frames = size = view_frames = view_bytes = 0
            t0 = time.ticks_ms()
            await asyncio.sleep_ms(30)
            continue
        frame = cam.capture()
        if frame is None:
            await asyncio.sleep_ms(5)
            continue
        n = len(frame)
        try:
            if viewer is not None:
                try:
                    view_offer(frame)
                except OSError:
                    viewer = view_rest = None   # gone; its handler closes the socket
            if recorder is not None:
                try:
                    recorder.add(frame)         # straight from the driver's buffer
                except OSError as e:
                    recording_failed(e)
            if viewer is not None and view_rest is not None:
                try:                            # the card write gave Wi-Fi time to drain
                    view_offer(frame)
                except OSError:
                    viewer = view_rest = None
        finally:
            cam.free_buffer()                   # give it back before anything else can run

        frames += 1
        size += n
        now = time.ticks_ms()
        if viewer is not None:
            view_check(now)
        dt = time.ticks_diff(now, t0)
        if dt >= 1000:
            stats["kb"] = round(size / frames / 1024, 1)
            stats["fps"] = round(view_frames * 1000 / dt, 1)
            stats["mbps"] = round(view_bytes / dt / 1000, 2)
            if time.ticks_diff(now, last_log) >= 5000:
                last_log = now
                line = "%dx%d q%d: camera %.1f fps, %.1f KB/frame" % (
                    state["w"], state["h"], state["quality"], frames * 1000 / dt, stats["kb"])
                if viewer is not None:
                    line += " | live view %.1f fps, %.2f MB/s" % (stats["fps"], stats["mbps"])
                if recorder is not None:
                    line += " | REC %.1f fps" % (len(recorder.sizes) / max(recorder.seconds(), 0.001))
                print(line)
            frames = size = view_frames = view_bytes = 0
            t0 = now
        if recorder is not None and recorder.movi > SEGMENT_BYTES:
            await stop_recording()
            try:
                start_recording()               # carry on in the next file
            except OSError as e:
                recording_failed(e)
        await asyncio.sleep_ms(0)               # let the page, /status and /set get a turn

# ---------------------------------------------------------------- routes
async def handle_stream(writer):
    global viewer, view_rest, view_t
    sock = raw_socket(writer)
    sock.sendall(b"HTTP/1.1 200 OK\r\n"
                 b"Content-Type: multipart/x-mixed-replace; boundary=frame\r\n"
                 b"Cache-Control: no-cache, no-store\r\n"
                 b"Connection: close\r\n\r\n")
    sock.setblocking(False)         # the camera task never waits for the phone
    view_rest = None
    view_t = time.ticks_ms()
    viewer = sock                   # the camera task sends to it from now on
    while viewer is sock:           # until it drops out or a newer viewer takes over
        await asyncio.sleep_ms(200)


async def handle_capture(writer):
    frame = cam.capture()
    if frame is None:
        await send(writer, 500, "text/plain", "capture failed")
        return
    try:
        sock = raw_socket(writer)
        sock.sendall(("HTTP/1.1 200 OK\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n"
                      "Cache-Control: no-cache\r\nConnection: close\r\n\r\n" % len(frame)).encode())
        sock.sendall(frame)
    finally:
        cam.free_buffer()


async def handle_photo(writer):
    if not mount_sd():
        await send_error(writer, 503, SD_TEXT[sd_state])
        return
    frame = cam.capture()
    if frame is None:
        await send_error(writer, 500, "Capture failed")
        return
    name = next_name("IMG", "JPG")
    try:
        with open(DCIM + "/" + name, "wb") as f:
            f.write(frame)
    except OSError as e:
        msg = sd_error(e)
        log.err("photo not saved: %s" % msg)
        await send_error(writer, 500, msg)
        return
    finally:
        cam.free_buffer()
    log.ok("photo saved: %s" % name)
    refresh_free()
    await send(writer, 200, "application/json", status_json(saved=name))


async def handle_record(writer, query):
    global rec_t0
    want = parse_query(query).get("on") == "1"
    saved = None
    if want and recorder is None:
        if not mount_sd():
            await send_error(writer, 503, SD_TEXT[sd_state])
            return
        try:
            start_recording()
        except OSError as e:
            await send_error(writer, 500, sd_error(e))
            return
        rec_t0 = time.ticks_ms()
    elif not want:
        saved = await stop_recording()
    await send(writer, 200, "application/json", status_json(saved=saved))


async def handle_set(writer, query):
    params = parse_query(query)
    try:
        if "size" in params:
            if params["size"] not in sizes:
                raise ValueError("unknown size")
            # a video file has one frame size, so a size change starts a new file
            recording = recorder is not None
            if recording:
                await stop_recording()
            apply_size(params["size"])
            if recording:
                start_recording()
        if "quality" in params:
            state["quality"] = max(10, min(95, int(params["quality"])))
            cam_set("quality", state["quality"])
        if "vflip" in params:
            state["vflip"] = 1 if params["vflip"] == "1" else 0
            cam_set("vflip", bool(state["vflip"]))
    except ValueError as e:
        await send_error(writer, 400, str(e))
        return
    except Exception as e:
        await send_error(writer, 500, str(e))
        return
    await send(writer, 200, "application/json", status_json())


def set_clock(query):
    """Take the phone's local time (y,m,d,h,m,s) so files on the card get real dates."""
    try:
        y, mo, d, h, mi, s = [int(v) for v in parse_query(query)["t"].split(",")]
        machine.RTC().datetime((y, mo, d, 0, h, mi, s, 0))
    except (KeyError, ValueError):
        pass


def human_size(n):
    if n >= 1 << 20:
        return "%.1f MB" % (n / (1 << 20))
    return "%d KB" % max(1, n // 1024)


async def handle_files(writer):
    if not mount_sd():
        summary, rows = SD_TEXT[sd_state], ""
    else:
        entries = []
        for item in os.ilistdir(DCIM):
            name = item[0]
            if name[:4] in ("IMG_", "VID_"):
                entries.append((os.stat(DCIM + "/" + name)[8], name, item[3]))
        entries.sort(reverse=True)  # newest first
        photos = sum(1 for e in entries if e[1][0] == "I")
        videos = len(entries) - photos
        summary = "%d photo%s · %d video%s · %.1f GB free" % (
            photos, "" if photos == 1 else "s", videos, "" if videos == 1 else "s", sd_free)
        out = []
        for mtime, name, size in entries:
            t = time.localtime(mtime)
            out.append('<tr><td><a href="/dl?f=%s">%s</a></td><td class="n">%s</td>'
                       '<td class="n">%04d-%02d-%02d %02d:%02d</td></tr>' % (
                           name, name, human_size(size), t[0], t[1], t[2], t[3], t[4]))
        rows = "".join(out)
    page = FILES_PAGE.replace("{{SUMMARY}}", summary).replace("{{ROWS}}", rows)
    await send(writer, 200, "text/html; charset=utf-8", page, "Cache-Control: no-store\r\n")


async def handle_download(writer, query):
    name = parse_query(query).get("f", "")
    path = DCIM + "/" + name
    if name[:4] not in ("IMG_", "VID_") or "/" in name or not mount_sd():
        await send(writer, 404, "text/plain", "not found")
        return
    try:
        size = os.stat(path)[6]
        f = open(path, "rb")
    except OSError:
        await send(writer, 404, "text/plain", "not found")
        return
    video = name.endswith(".AVI")
    try:
        sock = raw_socket(writer)
        sock.sendall(("HTTP/1.1 200 OK\r\nContent-Type: %s\r\nContent-Length: %d\r\n"
                      "Content-Disposition: %s; filename=\"%s\"\r\nConnection: close\r\n\r\n" % (
                          "video/x-msvideo" if video else "image/jpeg", size,
                          "attachment" if video else "inline", name)).encode())
        buf = bytearray(16384)
        mv = memoryview(buf)
        while True:
            n = f.readinto(buf)
            if not n:
                break
            sock.sendall(mv[:n])
            await asyncio.sleep_ms(0)   # keep the live view and recording going
    finally:
        f.close()


# ---------------------------------------------------------------- robot
robot = None                        # Servos, once the PCA9685 is found
walker = None                       # Walker
NOSTORE = "Cache-Control: no-store\r\n"


def setup_robot():
    """Find the servo driver. Without it the camera still works."""
    global robot, walker
    try:
        i2c = machine.I2C(0, scl=Pin(SERVO_SCL), sda=Pin(SERVO_SDA), freq=400000)
        if PCA_ADDR not in i2c.scan():
            raise OSError("nothing answers at 0x%02x" % PCA_ADDR)
        cfg = load_config()
        if cfg.get("broken"):
            log.err("servos.json could not be read: using the default limits")
        robot = Servos(PCA9685(i2c), cfg)        # nothing turns until asked to
        walker = Walker(robot)
        log.ok("servo driver found, robot ready")
    except Exception as e:
        robot = walker = None
        log.err("servo driver not found (%s): camera only" % e)


def servo_json(**extra):
    s = robot.status()
    s["manual"] = walker.manual
    s["walking"] = walker.walking
    s.update(extra)
    return json.dumps(s)


async def no_robot(writer):
    await send_error(writer, 503, "Servo driver not found")


async def handle_drive(writer, query):
    if walker is None:
        return await no_robot(writer)
    p = parse_query(query)
    try:
        problem = walker.drive(int(p.get("l", 0)), int(p.get("r", 0)))
    except ValueError:
        return await send_error(writer, 400, "speeds must be whole numbers")
    if problem:
        return await send_error(writer, 409, problem)
    await send(writer, 200, "application/json", '{"ok":1}', NOSTORE)


def leg_number(p):
    ch = int(p["ch"])
    if ch not in robot.by_ch:
        raise ValueError("no servo %d" % ch)
    return ch


async def handle_leg(writer, route, query):
    """One servo turned by hand from the settings page: /jog."""
    if robot is None:
        return await no_robot(writer)
    p = parse_query(query)
    walker.manual = True
    walker.stop()
    try:
        ch = leg_number(p)
        robot.start_jog(ch, int(p.get("dir", 0)), p.get("nudge") == "1")   # sent over and over while held
    except (KeyError, ValueError) as e:
        return await send_error(writer, 400, str(e) or "needs ch (0-7)")
    await send(writer, 200, "application/json", servo_json(), NOSTORE)


async def handle_servocfg(writer, query):
    if robot is None:
        return await no_robot(writer)
    p = parse_query(query)
    which = p.pop("ch", "all")
    try:
        ch = None if which == "all" else int(which)
        if ch is not None and ch not in robot.by_ch:
            raise ValueError("no servo %d" % ch)
        robot.update(ch, p)
    except (KeyError, ValueError) as e:
        log.err("servo setting rejected (%s): %s" % (query, e))
        return await send_error(writer, 400, str(e))
    except OSError as e:
        log.err("servo setting not saved: %s" % e)
        return await send_error(writer, 500, "Could not save to flash")
    log.ok("servo setting saved: %s" % query)
    await send(writer, 200, "application/json", servo_json(), NOSTORE)


ALL_ACTIONS = {"hold": "settings opened: manual servo control", "release": "settings closed",
               "stop": "all servos stopped", "relax": "all servos relaxed"}


async def handle_servoall(writer, query):
    if robot is None:
        return await no_robot(writer)
    do = parse_query(query).get("do")
    if do not in ALL_ACTIONS:
        return await send_error(writer, 400, "do must be one of " + ", ".join(ALL_ACTIONS))
    walker.stop()
    walker.manual = do != "release"
    try:
        if do in ("stop", "release", "hold"):     # taking manual control starts from still
            robot.stop_all()
        elif do == "relax":
            robot.relax()
    except OSError as e:
        log.err("servo driver not answering: %s" % e)
        return await send_error(writer, 500, "Servo driver not answering")
    log.ok(ALL_ACTIONS[do])
    await send(writer, 200, "application/json", servo_json(), NOSTORE)


async def handle_client(reader, writer):
    try:
        request = await reader.readline()
        if not request:
            return
        parts = request.decode().split(" ")
        path = parts[1] if len(parts) > 1 else "/"

        # skip the rest of the request headers
        while True:
            line = await reader.readline()
            if not line or line == b"\r\n":
                break

        route, _, query = path.partition("?")
        if route == "/":
            await send(writer, 200, "text/html; charset=utf-8", PAGE)
        elif route == "/stream":
            await handle_stream(writer)
        elif route == "/status":
            await send(writer, 200, "application/json", status_json(), "Cache-Control: no-store\r\n")
        elif route == "/capture":
            await handle_capture(writer)
        elif route == "/photo":
            await handle_photo(writer)
        elif route == "/record":
            await handle_record(writer, query)
        elif route == "/set":
            await handle_set(writer, query)
        elif route == "/settime":
            set_clock(query)
            await send(writer, 200, "text/plain", "ok")
        elif route == "/files":
            await handle_files(writer)
        elif route == "/dl":
            await handle_download(writer, query)
        elif route == "/drive":
            await handle_drive(writer, query)
        elif route == "/jog":
            await handle_leg(writer, route, query)
        elif route == "/servos":
            if robot is None:
                await no_robot(writer)
            else:
                await send(writer, 200, "application/json", servo_json(), NOSTORE)
        elif route == "/servocfg":
            await handle_servocfg(writer, query)
        elif route == "/servoall":
            await handle_servoall(writer, query)
        elif route == "/log":
            await send(writer, 200, "text/plain; charset=utf-8", log.read_all(), NOSTORE)
        else:
            await send(writer, 404, "text/plain", "not found")
    except OSError:
        pass                        # client disconnected or stalled; nothing to do
    except Exception as e:
        log.err("request error: %s" % e)
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass
        gc.collect()

# ---------------------------------------------------------------- main
async def main():
    ip = start_ap()
    asyncio.create_task(camera_task())
    if walker is not None:
        asyncio.create_task(walker.run())
    await asyncio.start_server(handle_client, "0.0.0.0", PORT, backlog=4)
    print("Web server running: http://%s/" % ip)
    while True:
        try:
            await asyncio.sleep(10)
            gc.collect()
        except Exception as e:          # blast shield: log it and keep serving
            log.err("main loop: %s" % e)


if safe_mode_requested():
    print("Safe mode: app not started, REPL available.")
else:
    machine.freq(240000000)         # some builds boot at 160 MHz
    try:
        setup_camera()
    except Exception as e:
        log.err("camera init failed: %s" % e)
        print("Check that the firmware includes the camera module and is an octal-PSRAM build,")
        print("and that the camera ribbon is seated on the Sense board.")
        raise
    if mount_sd():
        log.ok("SD card mounted: %.1f GB free" % sd_free)
    else:
        log.err("SD card: %s" % SD_TEXT[sd_state])
    setup_robot()
    try:
        asyncio.run(main())
    except Exception as e:              # blast shield: anything that escapes is logged
        log.err("fatal: %s; restarting in 5 s" % e)
        time.sleep(5)                   # time to read it on the REPL, or hold safe mode
        machine.reset()
