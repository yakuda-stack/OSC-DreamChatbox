"""
ui/logviewer.py – Options -> General -> Updates -> Logs (v1.7.6)

Shows the three log sources of core/applog.py in tabs:
  This session     the debug console's last lines (from memory)
  Last start       last-start.log - start problems, crashes, stderr
  Previous start   previous-start.log - the session before this one;
                   marked ⚠ when it contains an error, which is
                   where a crash from last time shows up

The files are read when the window opens and on "Refresh" - never in
the background. "Open log folder" is the config folder, where the
files live, so they can be sent by hand as well.
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices, QGuiApplication
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QTabWidget,
    QVBoxLayout)

from core import applog
from core.constants import CONFIG_DIR
from core.startlog import LOG_FILE, PREVIOUS_FILE

_EMPTY = {
    "session": "(nothing logged yet in this session)",
    "last": "(no last-start.log yet)",
    "prev": "(no previous start logged yet - this file appears after "
            "the next restart)",
}


class LogDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("popoutwin")
        self.setWindowTitle("Logs")
        self.setModal(False)
        self.resize(820, 600)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(8)

        info = QLabel(
            "What the app wrote down. If something went wrong, these are "
            "the lines worth sending - <i>Send feedback</i> can attach "
            "them for you (home folder and user name are hidden there).")
        info.setObjectName("dim")
        info.setWordWrap(True)
        lay.addWidget(info)

        self.tabs = QTabWidget()
        self.views = {}
        for key, label in (("session", "This session"),
                           ("last", "Last start"),
                           ("prev", "Previous start")):
            view = QPlainTextEdit()
            view.setReadOnly(True)
            view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            view.setStyleSheet(
                "QPlainTextEdit { background: #0d0f13; color: #9fd49f;"
                " font-family: Consolas, monospace; font-size: 12px;"
                " border: 1px solid #333947; border-radius: 8px; }")
            self.views[key] = view
            self.tabs.addTab(view, label)
        lay.addWidget(self.tabs, 1)

        row = QHBoxLayout()
        row.setSpacing(8)
        for label, slot in (("\U0001F504  Refresh", self.refresh),
                            ("\U0001F4CB  Copy", self._copy),
                            ("\U0001F4C2  Open log folder", self._open_dir)):
            b = QPushButton(label)
            b.setObjectName("linkbtn")
            b.setFixedHeight(32)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(slot)
            row.addWidget(b)
        row.addStretch()
        close = QPushButton("Close")
        close.setObjectName("sendbtn")
        close.setFixedHeight(32)
        close.clicked.connect(self.close)
        row.addWidget(close)
        lay.addLayout(row)

        self.refresh()

    def refresh(self):
        texts = {
            "session": "\n".join(applog.session_lines()),
            "last": applog.read_tail(LOG_FILE, max_lines=0),
            "prev": applog.read_tail(PREVIOUS_FILE, max_lines=0),
        }
        for key, text in texts.items():
            view = self.views[key]
            view.setPlainText(text or _EMPTY[key])
            sb = view.verticalScrollBar()
            sb.setValue(sb.maximum())
        crashed = applog.had_crash(texts["prev"])
        self.tabs.setTabText(2, ("⚠️  " if crashed else "")
                             + "Previous start")

    def _copy(self):
        view = self.tabs.currentWidget()
        QGuiApplication.clipboard().setText(view.toPlainText())

    def _open_dir(self):
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(CONFIG_DIR)))


def show_logs(win):
    """One non-modal log window per main window - a second click brings
    the open one to the front and refreshes it."""
    dlg = getattr(win, "_log_dialog", None)
    if dlg is None:
        dlg = LogDialog(win)
        win._log_dialog = dlg
    else:
        dlg.refresh()
    dlg.show()
    dlg.raise_()
    dlg.activateWindow()
