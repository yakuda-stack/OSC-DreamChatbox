"""
ui/feedback_dialog.py – the window behind "Send feedback", "Wish a
plugin" and "Report a bug" (v1.7.6).

One dialog, three uses:
  * app feedback     the user picks Wish / Feedback / Bug / Other
  * plugin wish      fixed kind, from the store's "Wish a plugin"
  * plugin bug       fixed kind, from a plugin's detail page - name and
                     version of that plugin travel along
  * plugin review    fixed kind, also from the detail page, with a
                     1-5 star rating
  * plugin submit    "Add my plugin" above the store: GitHub link, name
                     and description, so the developer can add it to
                     config/plugins.json
Bug and review are also reachable from the (i) popup on Installed.
Everything with a plugin_ kind lands in the "plugins" forum on Discord,
the rest in the app feedback forum - the relay decides that.

Fields: optional name (how to be addressed), title, text, and up to
five optional contact rows (Discord / E-Mail / Fluxer / VRChat / Other)
so the developer can ask back.

Two boxes at the bottom, both off by default. Consent is always needed,
system info + logs only for bug reports (feedback.BUG_KINDS):
  * Attach system info and logs   app version, OS, install type (+
                         plugin version) and the recent logs
                         (core/applog.py). "› What is sent" unfolds the
                         exact text, so nothing is hidden behind the tick.
  * Consent              to the report going to the Discord server.
Send stays clickable: pressed with a box missing, it says so above the
buttons, scrolls down to the boxes and outlines the missing ones.

The logs are collected only when the preview opens or Send is pressed,
in a worker thread. The network part lives in core/feedback.py and runs
through the window's run_async, so a slow connection never freezes the
app. If sending fails, the dialog stays open with everything still in it.
Name and contacts are remembered for the next report.
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPlainTextEdit, QPushButton, QScrollArea, QVBoxLayout,
    QWidget)

from core import applog, feedback

#: config keys - name and contacts are remembered for the next report
NAME_KEY = "feedback_name"
CONTACTS_KEY = "feedback_contacts"

_TITLES = {
    "app": "Send feedback",
    feedback.PLUGIN_WISH: "Wish a plugin",
    feedback.PLUGIN_BUG: "Report a plugin bug",
    feedback.PLUGIN_REVIEW: "Review a plugin",
    feedback.PLUGIN_SUBMIT: "Add my plugin to the store",
}
_INTROS = {
    "app": "Ideas, bugs, wishes or just a thought - it goes straight to "
           "the developer. No GitHub account or Discord server needed.",
    feedback.PLUGIN_WISH: "Missing a plugin? Describe what it should do - "
                          "the more detail, the better.",
    feedback.PLUGIN_BUG: "Something wrong with this plugin? Describe what "
                         "happens and what you expected instead.",
    feedback.PLUGIN_REVIEW: "How do you like this plugin? Stars and a few "
                            "words help the author - and other users.",
    feedback.PLUGIN_SUBMIT: "Wrote a plugin? Paste its GitHub link - it "
                            "needs a plugin.json (see Write a plugin). The "
                            "developer checks it and adds it to the store.",
}
_TITLE_HINTS = {
    "app": "Title - a few words",
    feedback.PLUGIN_WISH: "Plugin idea in a few words",
    feedback.PLUGIN_BUG: "What goes wrong, in a few words",
    feedback.PLUGIN_REVIEW: "Your review in a few words",
    feedback.PLUGIN_SUBMIT: "Name of your plugin",
}
_TITLE_CAPTIONS = {
    feedback.PLUGIN_SUBMIT: "Plugin name",
}
_TEXT_HINTS = {
    "app": "Describe it here …",
    feedback.PLUGIN_WISH: "What should the plugin show or do? Which app or "
                          "service does it need? …",
    feedback.PLUGIN_BUG: "What did you do, what happened, what did you "
                         "expect? Steps to reproduce help a lot …",
    feedback.PLUGIN_REVIEW: "What do you like, what could be better? …",
    feedback.PLUGIN_SUBMIT: "What does it do? Linux, Windows or both? "
                            "Anything it needs (an app, an account, an "
                            "avatar prefab)? …",
}
_CONTACT_HINTS = {
    "Discord": "Discord user name",
    "E-Mail": "name@example.com",
    "Fluxer": "Fluxer user name",
    "VRChat": "VRChat display name",
    "Other": "Where and how, e.g. Matrix: @me:example.org",
}


class _ContactRow(QWidget):
    def __init__(self, on_remove, kind="Discord", value=""):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self.kind = QComboBox()
        self.kind.addItems(feedback.CONTACT_TYPES)
        if kind in feedback.CONTACT_TYPES:
            self.kind.setCurrentText(kind)
        self.kind.setFixedWidth(110)
        self.kind.currentTextChanged.connect(self._hint)
        lay.addWidget(self.kind)
        self.value = QLineEdit(value)
        self.value.setMaxLength(feedback.MAX_CONTACT)
        lay.addWidget(self.value, 1)
        rm = QPushButton("✕")
        rm.setObjectName("linkbtn")
        rm.setFixedSize(30, 30)
        rm.setToolTip("Remove this contact")
        rm.setCursor(Qt.CursorShape.PointingHandCursor)
        rm.clicked.connect(lambda: on_remove(self))
        lay.addWidget(rm)
        self._hint(self.kind.currentText())

    def _hint(self, kind):
        self.value.setPlaceholderText(_CONTACT_HINTS.get(kind, ""))

    def get(self):
        return self.kind.currentText(), self.value.text().strip()


class FeedbackDialog(QDialog):
    def __init__(self, win, mode="app", plugin_name="", plugin_id="",
                 plugin_version=""):
        super().__init__(win)
        self.win = win
        self.mode = mode
        self.plugin_name = plugin_name
        self.plugin_id = plugin_id
        self.plugin_version = plugin_version
        self._sending = False
        self._contact_rows = []
        self._rating = 0
        self._star_btns = []

        # styled in ui/ui_main.py (QDialog#popoutwin), follows the theme -
        # without it the strip under the scroll area stayed black
        self.setObjectName("popoutwin")
        self.setWindowTitle(_TITLES.get(mode, "Send feedback"))
        self.resize(600, 760)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 12)
        outer.setSpacing(8)

        self.scroll = scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        lay = QVBoxLayout(body)
        lay.setContentsMargins(16, 14, 16, 4)
        lay.setSpacing(10)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

        head = QLabel(self.windowTitle())
        head.setObjectName("cardtitle")
        lay.addWidget(head)
        intro = QLabel(_INTROS.get(mode, _INTROS["app"]))
        intro.setObjectName("dim")
        intro.setWordWrap(True)
        lay.addWidget(intro)

        if mode in (feedback.PLUGIN_BUG, feedback.PLUGIN_REVIEW) \
                and plugin_name:
            which = QLabel(f"Plugin: <b>{self._esc(plugin_name)}</b>"
                           + (f"  ·  v{self._esc(plugin_version)}"
                              if plugin_version else ""))
            lay.addWidget(which)

        self.kind_combo = QComboBox()
        for key, label in feedback.KINDS:
            self.kind_combo.addItem(label, key)
        if mode == "app":
            lay.addWidget(self._caption("What is it?"))
            lay.addWidget(self.kind_combo)
            self.kind_combo.currentIndexChanged.connect(
                lambda _i: self._sync_sys_label())

        if mode == feedback.PLUGIN_REVIEW:
            lay.addWidget(self._caption("Rating"))
            stars = QHBoxLayout()
            stars.setSpacing(4)
            for n in range(1, 6):
                b = QPushButton("\u2606")
                b.setFlat(True)
                b.setFixedSize(36, 36)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setToolTip(f"{n} of 5")
                b.setStyleSheet("QPushButton { font-size: 24px; color: "
                                "#f1c40f; border: none; }")
                b.clicked.connect(lambda _c, n=n: self._set_rating(n))
                stars.addWidget(b)
                self._star_btns.append(b)
            self.rating_lbl = QLabel("")
            self.rating_lbl.setObjectName("dim")
            stars.addWidget(self.rating_lbl)
            stars.addStretch()
            lay.addLayout(stars)

        lay.addWidget(self._caption("Name (optional)"))
        self.name_edit = QLineEdit()
        self.name_edit.setMaxLength(feedback.MAX_NAME)
        self.name_edit.setPlaceholderText(
            "How should we call you? Leave empty to stay anonymous")
        self.name_edit.setText(str(win.cfg.get(NAME_KEY, "") or ""))
        lay.addWidget(self.name_edit)

        self.link_edit = QLineEdit()
        if mode == feedback.PLUGIN_SUBMIT:
            lay.addWidget(self._caption("GitHub link"))
            self.link_edit.setMaxLength(feedback.MAX_LINK)
            self.link_edit.setPlaceholderText(
                "https://github.com/you/your-plugin")
            self.link_edit.textChanged.connect(self._sync)
            lay.addWidget(self.link_edit)

        lay.addWidget(self._caption(_TITLE_CAPTIONS.get(mode, "Title")))
        self.title_edit = QLineEdit()
        self.title_edit.setMaxLength(feedback.MAX_TITLE)
        self.title_edit.setPlaceholderText(_TITLE_HINTS.get(mode, ""))
        self.title_edit.textChanged.connect(self._sync)
        lay.addWidget(self.title_edit)

        lay.addWidget(self._caption("Text"))
        self.text_edit = QPlainTextEdit()
        self.text_edit.setPlaceholderText(_TEXT_HINTS.get(mode, ""))
        self.text_edit.setMinimumHeight(160)
        self.text_edit.textChanged.connect(self._on_text)
        lay.addWidget(self.text_edit)
        self.count_lbl = QLabel("")
        self.count_lbl.setObjectName("dim")
        self.count_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        lay.addWidget(self.count_lbl)

        # ---- contact (optional, up to MAX_CONTACTS rows)
        lay.addWidget(self._caption("Contact (optional)"))
        c_hint = QLabel("Where can the developer reach you if there are "
                        "questions? Up to "
                        f"{feedback.MAX_CONTACTS} ways.")
        c_hint.setObjectName("dim")
        c_hint.setWordWrap(True)
        lay.addWidget(c_hint)
        self.contacts_box = QVBoxLayout()
        self.contacts_box.setSpacing(6)
        lay.addLayout(self.contacts_box)
        add_row = QHBoxLayout()
        self.add_contact_btn = QPushButton("＋  Add contact")
        self.add_contact_btn.setObjectName("linkbtn")
        self.add_contact_btn.setFixedHeight(30)
        self.add_contact_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_contact_btn.clicked.connect(lambda: self._add_contact())
        add_row.addWidget(self.add_contact_btn)
        add_row.addStretch()
        lay.addLayout(add_row)
        for item in (win.cfg.get(CONTACTS_KEY) or [])[:feedback.MAX_CONTACTS]:
            if isinstance(item, dict):
                self._add_contact(item.get("type", "Other"),
                                  item.get("value", ""))
        self._sync_contact_btn()

        # ---- system info + logs
        sys_row = QHBoxLayout()
        self.sys_box, sys_line = self._wrap_check(
            "Attach system info and recent logs")
        self.sys_box.setToolTip(
            "App version, OS, install type"
            + (", plugin version" if mode in (feedback.PLUGIN_BUG,
                                              feedback.PLUGIN_REVIEW)
               else "")
            + " and the last lines of the app's logs.\nNeeded for bug "
            "reports - it saves a lot of back and forth.")
        sys_row.addWidget(sys_line, 1)
        self._sys_line = sys_line
        self._sys_lbl = sys_line.findChild(QLabel)
        self.sys_box.toggled.connect(self._sync)
        self.sys_more = QPushButton("›  What is sent")
        self.sys_more.setObjectName("linkbtn")
        self.sys_more.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sys_more.setCheckable(True)
        self.sys_more.toggled.connect(self._on_sys_more)
        sys_row.addWidget(self.sys_more)
        lay.addLayout(sys_row)

        self.sys_preview = QPlainTextEdit()
        self.sys_preview.setReadOnly(True)
        self.sys_preview.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.sys_preview.setMinimumHeight(200)
        self.sys_preview.setStyleSheet(
            "QPlainTextEdit { background: #0d0f13; color: #9fd49f;"
            " font-family: Consolas, monospace; font-size: 11px;"
            " border: 1px solid #333947; border-radius: 8px; }")
        self.sys_preview.setVisible(False)
        lay.addWidget(self.sys_preview)

        public = mode in feedback.PLUGIN_KINDS
        self.consent_box, consent_line = self._wrap_check(
            "I agree that this post is published in the plugins channel of "
            "the OSC-DreamChatbox Discord server, and that contact info, "
            "system info and logs (if given) go to the developer."
            if public else
            "I agree that this report - with the system info and logs, if "
            "ticked above - is sent to the OSC-DreamChatbox Discord server.")
        self.consent_box.toggled.connect(self._sync)
        lay.addWidget(consent_line)
        self._consent_line = consent_line
        note = QLabel(
            "Name, title, text"
            + (" and rating" if mode == feedback.PLUGIN_REVIEW else "")
            + (" and the link" if mode == feedback.PLUGIN_SUBMIT else "")
            + " are visible to everyone in the plugins channel. Contact "
            "info, system info and logs go to a private channel only the "
            "developer reads. Your IP address is not passed on, in the logs "
            "your home folder and user name are hidden."
            if public else
            "It goes through a small relay (Cloudflare) that posts it into "
            "a channel only the developer reads. Your IP address is not "
            "passed on. In the logs your home folder and user name are "
            "hidden. Nothing else is collected.")
        note.setObjectName("dim")
        note.setWordWrap(True)
        lay.addWidget(note)
        lay.addStretch()

        # ---- fixed bottom: status + buttons
        self.status_lbl = QLabel("")
        self.status_lbl.setObjectName("dim")
        self.status_lbl.setWordWrap(True)
        self.status_lbl.setContentsMargins(16, 0, 16, 0)
        outer.addWidget(self.status_lbl)

        row = QHBoxLayout()
        row.setContentsMargins(16, 0, 16, 0)
        row.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setObjectName("linkbtn")
        cancel.setFixedHeight(34)
        cancel.clicked.connect(self.reject)
        row.addWidget(cancel)
        self.send_btn = QPushButton("\U0001F4E8  Send")
        self.send_btn.setObjectName("sendbtn")
        self.send_btn.setFixedHeight(34)
        self.send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_btn.clicked.connect(self._on_send)
        row.addWidget(self.send_btn)
        outer.addLayout(row)

        self._sync_sys_label()
        self._on_text()

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _esc(text):
        return (str(text).replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;"))

    @staticmethod
    def _wrap_check(text):
        """A checkbox whose text wraps. A plain QCheckBox never wraps, so
        a long one forced the whole form wider than the window (cut-off
        text + sideways scrolling). Clicking the text still ticks it."""
        box = QCheckBox()
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setCursor(Qt.CursorShape.PointingHandCursor)
        lbl.mousePressEvent = lambda _e: box.toggle()
        line = QFrame()
        line.setObjectName("checkline")
        row = QHBoxLayout(line)
        row.setContentsMargins(4, 4, 4, 4)
        row.setSpacing(8)
        row.addWidget(box, 0, Qt.AlignmentFlag.AlignTop)
        row.addWidget(lbl, 1)
        return box, line

    @staticmethod
    def _caption(text):
        lbl = QLabel(text)
        lbl.setStyleSheet("QLabel { font-weight: 600; }")
        return lbl

    def _kind(self):
        if self.mode == "app":
            return self.kind_combo.currentData()
        return self.mode

    def _sysinfo(self):
        kind = ""
        getter = getattr(self.win, "_install_kind", None)
        if callable(getter):
            try:
                kind = getter()
            except Exception:       # noqa: BLE001
                kind = ""
        return feedback.system_info(
            install_kind=kind, plugin_version=self.plugin_version
            if self.mode in (feedback.PLUGIN_BUG, feedback.PLUGIN_REVIEW)
            else "")

    def _sysinfo_text(self):
        return "\n".join(f"{k}: {v}" for k, v in self._sysinfo().items())

    def _plugin_field(self):
        if self.mode not in (feedback.PLUGIN_BUG, feedback.PLUGIN_REVIEW) \
                or not self.plugin_name:
            return ""
        if self.plugin_id and self.plugin_id != self.plugin_name:
            return f"{self.plugin_name} ({self.plugin_id})"
        return self.plugin_name

    def _contacts(self):
        return [row.get() for row in self._contact_rows]

    # ------------------------------------------------------------ contacts
    def _add_contact(self, kind="Discord", value=""):
        if len(self._contact_rows) >= feedback.MAX_CONTACTS:
            return
        row = _ContactRow(self._remove_contact, kind, value)
        self._contact_rows.append(row)
        self.contacts_box.addWidget(row)
        self._sync_contact_btn()
        if not value:
            row.value.setFocus()

    def _remove_contact(self, row):
        if row in self._contact_rows:
            self._contact_rows.remove(row)
            self.contacts_box.removeWidget(row)
            row.deleteLater()
        self._sync_contact_btn()

    def _sync_contact_btn(self):
        full = len(self._contact_rows) >= feedback.MAX_CONTACTS
        self.add_contact_btn.setEnabled(not full)
        self.add_contact_btn.setText(
            "Maximum reached" if full else "＋  Add contact")

    # ------------------------------------------------------------ handlers
    def _on_text(self):
        text = self.text_edit.toPlainText()
        if len(text) > feedback.MAX_TEXT:
            cur = self.text_edit.textCursor()
            pos = min(cur.position(), feedback.MAX_TEXT)
            self.text_edit.blockSignals(True)
            self.text_edit.setPlainText(text[:feedback.MAX_TEXT])
            self.text_edit.blockSignals(False)
            cur = self.text_edit.textCursor()
            cur.setPosition(pos)
            self.text_edit.setTextCursor(cur)
            text = text[:feedback.MAX_TEXT]
        self.count_lbl.setText(f"{len(text)} / {feedback.MAX_TEXT}")
        self._sync()

    def _on_sys_more(self, open_):
        self.sys_preview.setVisible(open_)
        self.sys_more.setText(("⌄" if open_ else "›")
                              + "  What is sent")
        if not open_:
            return
        self.sys_preview.setPlainText("Collecting …")
        info = self._sysinfo_text()

        def done(logs):
            self.sys_preview.setPlainText(
                "=== System info ===\n" + info
                + "\n\n=== logs.txt ===\n" + (logs or "(no logs yet)"))
        self.win.run_async(applog.collect, done, interval=150,
                           on_error=lambda e: self.sys_preview.setPlainText(
                               f"{info}\n\n(logs could not be read: {e})"))

    def _logs_needed(self):
        return self._kind() in feedback.BUG_KINDS

    def _sync_sys_label(self):
        self._sys_lbl.setText(
            "Attach system info and recent logs"
            + ("  (needed for bug reports)" if self._logs_needed()
               else "  (optional)"))
        if hasattr(self, "send_btn"):
            self._sync()

    def _set_rating(self, n):
        self._rating = n
        for i, b in enumerate(self._star_btns, start=1):
            b.setText("\u2605" if i <= n else "\u2606")
        self.rating_lbl.setText(f"{n} / 5")
        self._sync()

    def _missing_boxes(self):
        pairs = [(self.consent_box, self._consent_line)]
        if self._logs_needed():
            pairs.insert(0, (self.sys_box, self._sys_line))
        return [line for box, line in pairs if not box.isChecked()]

    def _warn(self, text):
        self.status_lbl.setStyleSheet("QLabel { color: #e0a050; }")
        self.status_lbl.setText(text)

    def _mark(self, lines):
        """Outline the boxes still missing; the outline goes away by
        itself after a few seconds, or as soon as a box is ticked."""
        for line in (self._sys_line, self._consent_line):
            line.setStyleSheet(
                "QFrame#checkline { border: 1px solid #e0a050;"
                " border-radius: 6px; }" if line in lines else "")
        if lines:
            QTimer.singleShot(4000, lambda: self._mark([]))

    def _sync(self):
        self.send_btn.setEnabled(not self._sending)
        if self._sending:
            return
        self.status_lbl.setStyleSheet("")
        problem = feedback.check(self._kind(), self.title_edit.text(),
                                 self.text_edit.toPlainText(), self._rating,
                                 self.link_edit.text())
        if problem and (self.title_edit.text() or
                        self.text_edit.toPlainText()):
            self.status_lbl.setText(problem)
        else:
            self.status_lbl.setText("")
        if not self._missing_boxes():
            self._mark([])

    def _on_send(self):
        kind = self._kind()
        problem = feedback.check(kind, self.title_edit.text(),
                                 self.text_edit.toPlainText(), self._rating,
                                 self.link_edit.text())
        if problem:
            self._warn(problem)
            if "github link" in problem.lower():
                self.scroll.ensureWidgetVisible(self.link_edit)
                self.link_edit.setFocus()
                return
            if "rating" in problem.lower() and self._star_btns:
                self.scroll.ensureWidgetVisible(self._star_btns[0])
                return
            field = (self.title_edit if "title" in problem.lower()
                     else self.text_edit)
            self.scroll.ensureWidgetVisible(field)
            field.setFocus()
            return
        missing = self._missing_boxes()
        if missing:
            if self._sys_line in missing:
                self._warn("Please scroll down and agree that your system "
                           "info and logs may be sent - a bug report needs "
                           "them. Tick the marked boxes, then press Send "
                           "again.")
            else:
                self._warn("Please scroll down and tick the consent box, "
                           "then press Send again.")
            self.scroll.ensureWidgetVisible(self._consent_line)
            self._mark(missing)
            return
        attach = self.sys_box.isChecked()
        args = dict(
            kind=kind, title=self.title_edit.text(),
            text=self.text_edit.toPlainText(), name=self.name_edit.text(),
            plugin=self._plugin_field(), contacts=self._contacts(),
            sysinfo=self._sysinfo() if attach else None,
            rating=self._rating, link=self.link_edit.text(),
            plugin_id=self.plugin_id if self.mode in (
                feedback.PLUGIN_BUG, feedback.PLUGIN_REVIEW) else "")

        def work():
            logs = applog.collect() if attach else ""
            return feedback.send(feedback.build_payload(logs=logs, **args))

        self._sending = True
        self.send_btn.setEnabled(False)
        self.send_btn.setText("Sending …")
        self.status_lbl.setText("")
        self.win.run_async(work, self._on_sent, interval=200,
                           on_error=self._on_failed)

    def _on_sent(self, _ok):
        self._sending = False
        self.win.cfg[NAME_KEY] = self.name_edit.text().strip()
        self.win.cfg[CONTACTS_KEY] = feedback.clean_contacts(self._contacts())
        saver = getattr(self.win, "save_config_later", None)
        if callable(saver):
            saver()
        QMessageBox.information(
            self, self.windowTitle(),
            "Thank you! Your report has arrived.")
        self.accept()

    def _on_failed(self, err):
        self._sending = False
        self.send_btn.setText("\U0001F4E8  Send")
        msg = (str(err) if isinstance(err, feedback.FeedbackError)
               else f"Could not send: {err}")
        self._sync()
        self.status_lbl.setText(f"⚠️ {msg} Your text is still "
                                "here - you can try again.")


def open_feedback(win, **kwargs):
    """Open the dialog modal over the main window."""
    FeedbackDialog(win, **kwargs).exec()
