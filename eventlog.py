# eventlog.py - successes and errors, kept in the board's internal flash
#
# One line per event: "<seconds since boot> <OK|ERR> <message>". The file is kept
# under MAX_BYTES by moving it to LOG_OLD when it fills, so the flash never fills up
# and the last two files' worth of history is always there to read at /log.

import os
import time

LOG_FILE = "/events.log"
LOG_OLD = "/events.old"
MAX_BYTES = 32 * 1024

_size = None


def _current_size():
    try:
        return os.stat(LOG_FILE)[6]
    except OSError:
        return 0


def write(kind, message):
    """Append one line. Never raises: a full or broken flash must not stop the robot."""
    global _size
    line = "%d %s %s\n" % (time.ticks_ms() // 1000, kind, message)
    print(line, end="")
    try:
        if _size is None:
            _size = _current_size()
        if _size + len(line) > MAX_BYTES:
            try:
                os.remove(LOG_OLD)
            except OSError:
                pass
            os.rename(LOG_FILE, LOG_OLD)
            _size = 0
        with open(LOG_FILE, "a") as f:
            f.write(line)
        _size += len(line)
    except OSError:
        _size = None                # try to find the size again next time


def ok(message):
    write("OK", message)


def err(message):
    write("ERR", message)


def read_all():
    """Both files, oldest first, as one string."""
    text = ""
    for name in (LOG_OLD, LOG_FILE):
        try:
            with open(name) as f:
                text += f.read()
        except OSError:
            pass
    return text
