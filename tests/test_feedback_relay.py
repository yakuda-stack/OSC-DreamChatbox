"""
tests/test_feedback_relay.py - core/feedback.py (v1.7.6).

No network: urlopen is replaced, so these tests check what the app
WOULD send and how it reacts to the relay's answers.
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

import io
import json
import urllib.error

import pytest

from core import feedback
from core.constants import VERSION


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_check_rejects_short_or_unknown():
    assert feedback.check("nope", "Title", "long enough text") != ""
    assert feedback.check("bug", "ab", "long enough text") != ""
    assert feedback.check("bug", "Title", "short") != ""
    assert feedback.check("bug", "Title", "long enough text") == ""
    assert feedback.check(feedback.PLUGIN_WISH, "Idea", "a plugin that x") == ""


def test_payload_cuts_and_always_has_consent():
    p = feedback.build_payload("wish", " T " * 100, "x" * 5000,
                               name="n" * 99)
    assert p["consent"] is True
    assert len(p["title"]) <= feedback.MAX_TITLE
    assert len(p["text"]) == feedback.MAX_TEXT
    assert len(p["name"]) == feedback.MAX_NAME
    assert "sysinfo" not in p and "plugin" not in p


def test_payload_sysinfo_only_when_given():
    info = feedback.system_info(install_kind="aur", plugin_version="1.2")
    p = feedback.build_payload("plugin_bug", "Title", "long enough text",
                               plugin="World Stats", sysinfo=info)
    assert p["sysinfo"]["App"] == VERSION
    assert p["sysinfo"]["Install"] == "aur"
    assert p["sysinfo"]["Plugin version"] == "1.2"
    assert p["plugin"] == "World Stats"


def test_send_posts_json_with_app_header(monkeypatch):
    seen = {}

    def fake(req, timeout):
        seen["req"] = req
        return _Resp(b'{"ok": true}')
    monkeypatch.setattr(feedback.urllib.request, "urlopen", fake)
    assert feedback.send({"kind": "bug"}, url="https://x.invalid") is True
    req = seen["req"]
    assert req.get_method() == "POST"
    assert req.get_header("X-dcb-app") == "osc-dreamchatbox"
    assert json.loads(req.data) == {"kind": "bug"}


@pytest.mark.parametrize("code", [400, 403, 429, 502, 500])
def test_send_http_errors_become_feedback_error(monkeypatch, code):
    def fake(req, timeout):
        raise urllib.error.HTTPError(req.full_url, code, "x", {}, None)
    monkeypatch.setattr(feedback.urllib.request, "urlopen", fake)
    with pytest.raises(feedback.FeedbackError):
        feedback.send({}, url="https://x.invalid")


def test_send_offline(monkeypatch):
    def fake(req, timeout):
        raise urllib.error.URLError("down")
    monkeypatch.setattr(feedback.urllib.request, "urlopen", fake)
    with pytest.raises(feedback.FeedbackError, match="online"):
        feedback.send({}, url="https://x.invalid")


def test_send_not_confirmed(monkeypatch):
    monkeypatch.setattr(feedback.urllib.request, "urlopen",
                        lambda req, timeout: _Resp(b'{"ok": false}'))
    with pytest.raises(feedback.FeedbackError):
        feedback.send({}, url="https://x.invalid")


def test_contacts_cleaned_and_capped():
    raw = [("Discord", " yak "), ("E-Mail", ""), ("Myspace", "x"),
           ("VRChat", "a"), ("Fluxer", "b"), ("Other", "c"), ("Discord", "d")]
    out = feedback.clean_contacts(raw)
    assert len(out) == feedback.MAX_CONTACTS
    assert out[0] == {"type": "Discord", "value": "yak"}
    assert out[1] == {"type": "Other", "value": "x"}
    p = feedback.build_payload("bug", "Title", "long enough text",
                               contacts=raw, logs="L" * 99_999)
    assert len(p["contacts"]) == feedback.MAX_CONTACTS
    assert len(p["logs"]) == feedback.MAX_LOGS


def test_no_contacts_no_logs_keys():
    p = feedback.build_payload("bug", "Title", "long enough text",
                               contacts=[("Discord", "  ")], logs="")
    assert "contacts" not in p and "logs" not in p


def test_review_needs_rating():
    k = feedback.PLUGIN_REVIEW
    assert feedback.check(k, "Great", "really useful plugin") != ""
    assert feedback.check(k, "Great", "really useful plugin", 6) != ""
    assert feedback.check(k, "Great", "really useful plugin", 4) == ""
    p = feedback.build_payload(k, "Great", "really useful plugin", rating=9)
    assert p["rating"] == 5
    assert "rating" not in feedback.build_payload("bug", "T", "t", rating=3)


def test_logs_only_needed_for_bugs():
    assert feedback.BUG_KINDS == {"bug", feedback.PLUGIN_BUG}


def test_submit_needs_github_link():
    k = feedback.PLUGIN_SUBMIT
    assert feedback.check(k, "My plugin", "does a useful thing") != ""
    assert feedback.check(k, "My plugin", "does a useful thing",
                          link="https://gitlab.com/a/b") != ""
    assert feedback.check(k, "My plugin", "does a useful thing",
                          link="https://github.com/me/my-plugin") == ""
    p = feedback.build_payload(k, "My plugin", "does a useful thing",
                               link=" https://github.com/me/my-plugin ")
    assert p["link"] == "https://github.com/me/my-plugin"
    assert k in feedback.PLUGIN_KINDS


def test_plugin_id_travels_but_never_a_discord_id():
    p = feedback.build_payload(feedback.PLUGIN_BUG, "Crash", "crashes on start",
                               plugin="World Stats (world_stats)",
                               plugin_id="world_stats")
    assert p["plugin_id"] == "world_stats"
    assert "discord_id" not in p
    assert "plugin_id" not in feedback.build_payload("bug", "T", "t")
