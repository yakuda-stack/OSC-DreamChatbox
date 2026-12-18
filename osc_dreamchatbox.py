#!/usr/bin/env python3
"""
OSC-DreamChatbox v1.8.0
A clean VRChat OSC chatbox sender.

Entry point only – the actual code lives in:
    core/     logic (media, hardware, speech-to-text, helpers)
    core/backends/  one implementation per platform (see core/osinfo.py)
    ui/       PyQt6 user interface

Requires: PyQt6, python-osc
    pip install PyQt6 python-osc

IMPORTANT: OSC must be enabled in VRChat!
(Action Menu -> Options -> OSC -> Enabled)
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

import sys

# 3.12+ is the minimum (f-strings with backslashes in ui/pages/*).
# Say so plainly instead of a SyntaxError deep inside the UI import.
if sys.version_info < (3, 12):
    sys.exit("OSC-DreamChatbox needs Python 3.12 or newer "
             f"(this is {sys.version.split()[0]}).")

from pathlib import Path  # noqa: E402

# make sure the project root is importable no matter where we're
# started from (start.sh, .desktop file, terminal, the .exe, ...)
sys.path.insert(0, str(Path(__file__).resolve().parent))

from core import osinfo  # noqa: E402
from core.osinfo import IS_LINUX, IS_WINDOWS  # noqa: E402

# Windows only: bring an existing ~/.config/OSC-DreamChatbox over to
# %APPDATA% once. Runs BEFORE core.constants is used for anything, so
# the rest of the app only ever sees the final location.
_MIGRATION = osinfo.migrate_config_dir()

from core.constants import APP_NAME  # noqa: E402
from core import mic_host  # noqa: E402
from core import pyextras  # noqa: E402

# our own extras folder goes on sys.path before anything optional is
# imported - see core/pyextras.py for why it exists
pyextras.activate()


def _set_process_name(name=APP_NAME):
    """Makes the process show up as 'OSC-DreamChatbox' instead of
    'python' in htop/btop/KDE system monitor.
    1) setproctitle rewrites the full command line (cmdline view)
    2) prctl(PR_SET_NAME) sets the kernel comm name (max 15 chars),
       which top/btop and KDE use in the process column.
    On Windows the .exe already carries the right name, and there is no
    libc/prctl - so only the harmless setproctitle call is attempted."""
    try:
        from setproctitle import setproctitle
        setproctitle(name)
    except Exception:
        pass
    if not IS_LINUX:
        return
    try:
        import ctypes
        libc = ctypes.CDLL("libc.so.6", use_errno=True)
        libc.prctl(15, name.encode()[:15], 0, 0, 0)  # 15 = PR_SET_NAME
    except Exception:
        pass


def _set_windows_app_id(app_id="yakuda-stack.OSC-DreamChatbox"):
    """Windows taskbar grouping + icon: without an explicit AppUserModelID
    a pythonw/PyInstaller process inherits the host's, and the taskbar
    shows the generic python icon instead of ours. No-op elsewhere."""
    if not IS_WINDOWS:
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
    except Exception:
        pass


def main():
    # Before ANYTHING else, and deliberately before Qt is imported: a
    # frozen build has no python and no .py files to run, so the
    # microphone helper is this same binary started with a marker
    # argument. core/mic_host.py explains why the microphone runs in a
    # process of its own at all. Nothing below this point may be reached
    # in that mode - a helper that opened a window would be a very
    # confusing bug.
    if mic_host.HELPER_FLAG in sys.argv:
        from core import stt_child
        pos = sys.argv.index(mic_host.HELPER_FLAG)
        sys.exit(stt_child.main(sys.argv[pos + 1:]))
    # A system Qt in LD_LIBRARY_PATH must not get mixed into the wheel's
    # Qt - may restart the process once, see core/qtlibs.py.
    from core import qtlibs
    qtlibs.ensure()
    # Terminal mode: same check-before-Qt reasoning as the helper above.
    # It swaps QtWidgets/QtGui for stand-ins, which only works while
    # nothing has imported them yet - see core/headless.py.
    from core import headless
    if headless.wants_headless(sys.argv[1:]):
        sys.exit(headless.main(sys.argv[1:],
                               set_process_name=_set_process_name))
    # Window mode: started from an icon there is no terminal, so a crash
    # before the window is up used to be invisible (icon bounces, then
    # nothing). last-start.log in the config folder keeps it - see
    # core/startlog.py.
    from core import startlog
    startlog.install()
    try:
        _run_window()
    except SystemExit:
        raise
    except BaseException as e:      # noqa: BLE001 - reported, then exit
        startlog.fail(e)
        sys.exit(1)


def _run_window():
    """Everything of the window mode (main() wraps it in the start log)."""
    _set_process_name()
    _set_windows_app_id()
    from PyQt6.QtGui import QIcon
    from PyQt6.QtWidgets import QApplication
    from core import emojifont
    from ui import nowheel
    from ui.mainwindow import MainWindow
    from ui.ui_main import warn_if_no_emoji_font

    # Opt-in performance probe. Does nothing at all unless DCB_PERF=1 is
    # in the environment - see core/perfprobe.py. Two halves on purpose:
    # arm() has to patch the class BEFORE MainWindow.__init__ connects
    # its timers, install() needs a finished window to sample.
    from core import perfprobe
    perfprobe.arm(MainWindow)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    # the mouse wheel scrolls the page instead of editing whatever
    # dropdown or spin box it passes over - see ui/nowheel.py
    nowheel.install(app)
    # lets Wayland/KDE match the window to the .desktop entry, so the
    # taskbar shows OUR icon instead of the generic Wayland "W".
    # Only register the name if the .desktop file actually exists –
    # otherwise KDE's portal logs "App info not found for
    # 'osc-dreamchatbox'" on every start. Linux/freedesktop only.
    if IS_LINUX:
        import os
        data_dirs = [Path.home() / ".local" / "share"]
        data_dirs += [Path(d) for d in os.environ.get(
            "XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":") if d]
        if any((d / "applications" / "osc-dreamchatbox.desktop").exists()
               for d in data_dirs):
            app.setDesktopFileName("osc-dreamchatbox")
    # icon lives in assets/; osinfo knows where that is when frozen
    icon_path = osinfo.resource("assets", "icon.png")
    if not icon_path.exists():
        icon_path = osinfo.resource("icon.png")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    # "Sans" alone covers the old monochrome symbols and stops short of
    # the emoji blocks, so every emoji in the app came out blank on a
    # machine whose fontconfig did not fall back for us. ui_font() puts
    # the installed emoji families behind it - see core/emojifont.py.
    app.setFont(emojifont.ui_font("Sans", 10))
    # One sender at a time (core/instancelock.py). Asked, not refused:
    # the window is where you go when something is wrong, so it must
    # always be possible to open it.
    from core import instancelock
    if not instancelock.acquire("window"):
        from PyQt6.QtWidgets import QMessageBox
        answer = QMessageBox.question(
            None, APP_NAME,
            f"{APP_NAME} is already running – "
            f"{instancelock.describe_holder()}.\n\n"
            "Two copies would both write into the same chatbox. "
            "In terminal mode, type DCB-UI to switch to the window "
            "instead.\n\nOpen the window anyway?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes:
            sys.exit(0)
    win = MainWindow()
    if icon_path.exists():
        win.setWindowIcon(QIcon(str(icon_path)))
    # --profile="name": switch before the event loop runs, so the very
    # first message already comes from that profile. Without it, the
    # profile that was active last time is used (it is in config.json).
    from core import profiles
    start_profile_error = ""
    wanted = profiles.profile_from_argv(sys.argv[1:])
    if wanted is not None:
        ok, msg = win.apply_start_profile(wanted)
        win.log(msg)
        if not ok:
            print(msg, file=sys.stderr)
            start_profile_error = msg
    # the other half of the probe armed above
    perfprobe.install(win)
    # log what we ended up on + whether a config was moved, so a bug
    # report from a .exe user says which platform/backends were active
    try:
        win.log(f"Platform: {osinfo.describe()}")
        # no emoji font is not our bug to fix, but it is ours to name:
        # without this the report is "the picker is empty"
        hint = emojifont.missing_hint()
        if hint:
            win.log(hint)
        if _MIGRATION[1]:
            win.log(_MIGRATION[1])
    except Exception:
        pass
    from ui.tray import TrayIcon
    win.tray = TrayIcon(win, win.windowIcon())
    if not win.tray.start_hidden():
        win.show()
    from core import startlog
    startlog.started()
    # after show(), so the dialog has a window to sit on top of instead
    # of appearing over an empty desktop
    warn_if_no_emoji_font(win)
    if start_profile_error:
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.warning(win, "Profiles", start_profile_error)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
