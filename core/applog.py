"""
core/applog.py – the app's logs in one place (v1.7.6)

Three sources, nothing new running in the background:

* **This session**  the last SESSION_MAX lines of MainWindow.log() (the
                    same lines the debug console shows). Kept in a
                    deque in memory: one append per log call, no disk
                    access, no timer, no thread. Old lines fall out by
                    themselves, so memory stays flat.
* **Last start**    ``last-start.log`` from core/startlog.py: tracebacks,
                    hard crashes (faulthandler) and, on Linux, stderr.
* **Previous start** ``previous-start.log``: startlog renames the old
                    file once at start instead of overwriting it, so the
                    log of a session that CRASHED is still there after
                    the restart. That is the "crash log".

Files are only read when someone looks at them (Options -> Updates ->
Logs) or when a feedback report with logs is sent - and then only their
tail, in a worker thread.

collect() is what a report attaches. Before it leaves the machine the
home folder becomes "~" and the user name "<user>".
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

import datetime
import getpass
import os
import re
from collections import deque
from pathlib import Path

from core.startlog import LOG_FILE, PREVIOUS_FILE

SESSION_MAX = 500
#: what a report takes from each source
SEND_SESSION_LINES = 200
SEND_FILE_LINES = 150
#: the relay accepts up to 100 KB, this leaves room
MAX_SEND_BYTES = 60_000
_TAIL_BYTES = 64 * 1024

#: lines that mean a session did not end well
CRASH_MARKERS = ("Uncaught exception", "Fatal Python error", "Start failed",
                 "Segmentation fault", "Traceback (most recent call last)")

_buf = deque(maxlen=SESSION_MAX)


def add(msg):
    """Called by MainWindow.log() from any thread. deque.append is
    atomic in CPython, so no lock is needed."""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    for line in (str(msg).splitlines() or [""]):
        _buf.append(f"[{ts}] {line}")


def session_lines():
    return list(_buf)


def read_tail(path, max_lines=SEND_FILE_LINES):
    """The last lines of a file without reading all of it. "" if the
    file does not exist or cannot be read."""
    try:
        path = Path(path)
        size = path.stat().st_size
        with open(path, "rb") as f:
            if size > _TAIL_BYTES:
                f.seek(size - _TAIL_BYTES)
            data = f.read().decode("utf-8", errors="replace")
    except OSError:
        return ""
    lines = data.splitlines()
    if size > _TAIL_BYTES and lines:
        lines = lines[1:]
    if max_lines:
        lines = lines[-max_lines:]
    return "\n".join(lines)


def had_crash(text):
    return any(m in text for m in CRASH_MARKERS)


def anonymize(text):
    """Home folder -> ~, user name -> <user>."""
    home = str(Path.home())
    if home and home not in ("/", "\\"):
        text = text.replace(home, "~")
        text = text.replace(home.replace("\\", "/"), "~")
    try:
        user = getpass.getuser()
    except Exception:       # noqa: BLE001
        user = os.environ.get("USER") or os.environ.get("USERNAME") or ""
    if len(user) >= 3:
        text = re.sub(rf"(?<![\w]){re.escape(user)}(?![\w])", "<user>",
                      text, flags=re.IGNORECASE)
    return text


def collect():
    """The text a report attaches as logs.txt. Reads two small file
    tails - run it in a worker thread (the dialog does)."""
    parts = []
    session = session_lines()[-SEND_SESSION_LINES:]
    parts.append("=== This session (debug console, last "
                 f"{len(session)} lines) ===\n" + "\n".join(session))
    last = read_tail(LOG_FILE)
    if last:
        parts.append("=== Last start (last-start.log) ===\n" + last)
    prev = read_tail(PREVIOUS_FILE)
    if prev and had_crash(prev):
        parts.append("=== Previous start - contains errors "
                     "(previous-start.log) ===\n" + prev)
    text = anonymize("\n\n".join(parts))
    raw = text.encode("utf-8")
    if len(raw) > MAX_SEND_BYTES:
        text = ("[... cut, only the end is attached ...]\n"
                + raw[-MAX_SEND_BYTES:].decode("utf-8", errors="ignore"))
    return text
