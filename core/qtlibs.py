"""
core/qtlibs.py - make sure the Qt from the PyQt6 wheel is not mixed with
the system's Qt.

The wheel ships its own Qt libraries, but LD_LIBRARY_PATH beats the search
path built into them. Where it points at /usr/lib64 (or anywhere else with
a Qt), the loader takes e.g. the system's libQt6DBus next to the wheel's
libQt6Core and the start dies with "version `Qt_6.x_PRIVATE_API' not found".
The loader reads the variable only once, at process start, so the fix is to
start ourselves again with the wheel's folder in front.
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

import importlib.util
import os
import sys
from pathlib import Path

VAR = "LD_LIBRARY_PATH"
SAVED = "DCB_ORIG_LD_LIBRARY_PATH"


def bundled_dir():
    """The wheel's Qt library folder, or None (distro PyQt6 has none)."""
    spec = importlib.util.find_spec("PyQt6")
    if spec is None or not spec.origin:
        return None
    lib = Path(spec.origin).parent / "Qt6" / "lib"
    return str(lib) if lib.is_dir() else None


def ensure():
    """Restarts the process once if LD_LIBRARY_PATH could override the
    wheel's Qt. Must run before the first PyQt6 import."""
    if not sys.platform.startswith("linux") or getattr(sys, "frozen", False):
        return
    if SAVED in os.environ:
        # second start: the loader has our path, programs we launch
        # (browser, file manager) get the user's original value back
        os.environ[VAR] = os.environ.pop(SAVED)
        return
    current = os.environ.get(VAR, "")
    lib = bundled_dir()
    if not current or lib is None or current.split(":")[0] == lib:
        return
    env = dict(os.environ)
    env[SAVED] = current
    env[VAR] = f"{lib}:{current}"
    try:
        os.execve(sys.executable, [sys.executable, *sys.orig_argv[1:]], env)
    except OSError:
        pass
