"""
tests/test_applog.py - core/applog.py (v1.7.6): the in-memory session
log, file tails and what a report attaches.
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

from pathlib import Path

from core import applog


def test_session_buffer_stays_flat():
    for i in range(applog.SESSION_MAX + 50):
        applog.add(f"line {i}")
    lines = applog.session_lines()
    assert len(lines) == applog.SESSION_MAX
    assert lines[-1].endswith(f"line {applog.SESSION_MAX + 49}")


def test_multiline_message_becomes_lines():
    applog.add("a\nb")
    assert applog.session_lines()[-2].endswith("a")
    assert applog.session_lines()[-1].endswith("b")


def test_read_tail(tmp_path):
    f = tmp_path / "x.log"
    f.write_text("\n".join(f"l{i}" for i in range(1000)), encoding="utf-8")
    assert applog.read_tail(f, max_lines=3) == "l997\nl998\nl999"
    assert applog.read_tail(tmp_path / "missing.log") == ""


def test_anonymize_home():
    home = str(Path.home())
    assert home not in applog.anonymize(f"open {home}/.config/x")


def test_collect_only_adds_previous_when_it_crashed(tmp_path, monkeypatch):
    last = tmp_path / "last-start.log"
    prev = tmp_path / "previous-start.log"
    last.write_text("started fine", encoding="utf-8")
    prev.write_text("all good", encoding="utf-8")
    monkeypatch.setattr(applog, "LOG_FILE", last)
    monkeypatch.setattr(applog, "PREVIOUS_FILE", prev)
    assert "Previous start" not in applog.collect()
    prev.write_text("Uncaught exception:\nTraceback (most recent call last)",
                    encoding="utf-8")
    text = applog.collect()
    assert "Previous start" in text and "started fine" in text
    assert len(text.encode()) <= applog.MAX_SEND_BYTES + 100
