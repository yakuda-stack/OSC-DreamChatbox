"""
core/feedback.py – send feedback, bug reports and wishes (v1.7.6)

Options -> General -> Community -> "Send feedback" and the plugin store
("Wish a plugin", "Report a bug") all end up here. The report goes to a
small relay (a Cloudflare Worker, FEEDBACK_URL) which posts it as a new
thread into a forum channel on the OSC-DreamChatbox Discord server.

Why a relay and not Discord directly: a webhook URL or bot token inside
the app can be read by anyone and then used to spam the channel. The
relay keeps the webhook secret, checks lengths and limits how many
reports one address can send per hour. It does not pass the sender's IP
address on to Discord.

Nothing is sent without the consent box ticked, and system info and
logs (core/applog.py, sent as logs.txt) only when the user ticked that
box too - both are checked here AND by the relay. Contact details are
optional, up to MAX_CONTACTS of them.

No Qt in here - the dialog runs send() through run_async, so this
stays testable.
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import platform
import re
import urllib.error
import urllib.request

from core.constants import FEEDBACK_URL, VERSION
from core.osinfo import IS_FROZEN, IS_WINDOWS, OS_NAME

#: what the user can pick in the general feedback dialog
KINDS = (
    ("wish", "\U0001F4A1  Wish"),
    ("feedback", "\U0001F4AC  Feedback"),
    ("bug", "\U0001F41E  Bug"),
    ("other", "❓  Other"),
)
#: fixed kinds of the two plugin store buttons
PLUGIN_WISH = "plugin_wish"
PLUGIN_BUG = "plugin_bug"
PLUGIN_REVIEW = "plugin_review"
#: "Add my plugin to the store" - comes with the plugin's GitHub link
PLUGIN_SUBMIT = "plugin_submit"
PLUGIN_KINDS = {PLUGIN_WISH, PLUGIN_BUG, PLUGIN_REVIEW, PLUGIN_SUBMIT}
ALL_KINDS = {k for k, _ in KINDS} | PLUGIN_KINDS
#: only a bug report needs system info and logs - for a wish or a
#: review they say nothing, so there the box stays optional
BUG_KINDS = {"bug", PLUGIN_BUG}

#: same limits as the relay - the dialog enforces them, the relay
#: cuts anything longer
MAX_NAME = 40
MAX_TITLE = 100
MAX_TEXT = 2000
MIN_TITLE = 3
MIN_TEXT = 10
MAX_CONTACT = 100
MAX_CONTACTS = 5
MAX_LOGS = 60_000
MAX_LINK = 200
#: https://github.com/<owner>/<repo>[/tree/main/<folder> ...]
GITHUB_RE = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+(/\S*)?$")

#: where the developer can reach the sender - same list as the relay
CONTACT_TYPES = ("Discord", "E-Mail", "Fluxer", "VRChat", "Other")

TIMEOUT = 15
#: the relay only accepts requests that carry this header. Not a secret
#: (it is right here in the source) - it only keeps random web crawlers
#: and bots away from the endpoint.
APP_HEADER = ("x-dcb-app", "osc-dreamchatbox")


class FeedbackError(Exception):
    """A report that did not arrive. The message is meant for the user."""


def _linux_distro():
    try:
        info = platform.freedesktop_os_release()
    except (OSError, AttributeError):
        return ""
    return info.get("PRETTY_NAME") or info.get("NAME") or ""


def system_info(install_kind="", plugin_version=""):
    """What "Attach system info" sends - also shown in the dialog,
    so the user sees exactly this dict before agreeing."""
    if IS_WINDOWS:
        os_line = f"Windows {platform.release()} ({platform.version()})"
    else:
        distro = _linux_distro()
        os_line = f"{distro or 'Linux'} (kernel {platform.release()})"
    info = {
        "App": VERSION,
        "OS": os_line,
        "Install": install_kind or ("frozen" if IS_FROZEN else "source"),
        "Python": platform.python_version(),
    }
    if plugin_version:
        info["Plugin version"] = plugin_version
    return info


def check(kind, title, text, rating=0, link=""):
    """Empty string if the report can be sent, otherwise why not."""
    if kind not in ALL_KINDS:
        return "Pick what kind of report this is."
    if kind == PLUGIN_SUBMIT and not GITHUB_RE.match(link.strip()):
        return ("Paste the GitHub link of your plugin, like "
                "https://github.com/you/your-plugin")
    if kind == PLUGIN_REVIEW and not 1 <= int(rating or 0) <= 5:
        return "Pick a rating from 1 to 5 stars."
    if len(title.strip()) < MIN_TITLE:
        return f"The title needs at least {MIN_TITLE} characters."
    if len(text.strip()) < MIN_TEXT:
        return f"The text needs at least {MIN_TEXT} characters."
    return ""


def clean_contacts(contacts):
    """[(type, value), ...] -> the list the relay expects. Empty values
    are dropped, unknown types become "Other", at most MAX_CONTACTS."""
    out = []
    for kind, value in contacts or ():
        value = str(value or "").strip()[:MAX_CONTACT]
        if not value:
            continue
        kind = kind if kind in CONTACT_TYPES else "Other"
        out.append({"type": kind, "value": value})
        if len(out) >= MAX_CONTACTS:
            break
    return out


def build_payload(kind, title, text, name="", plugin="", sysinfo=None,
                  contacts=None, logs="", rating=0, link="",
                  plugin_id=""):
    """The JSON body for the relay. ``consent`` is always True: the
    dialog does not call this before the box is ticked."""
    payload = {
        "kind": kind,
        "title": title.strip()[:MAX_TITLE],
        "text": text.strip()[:MAX_TEXT],
        "name": name.strip()[:MAX_NAME],
        "consent": True,
    }
    if plugin:
        payload["plugin"] = plugin
    if plugin_id:
        # the relay looks the author's discord_id up itself, from the
        # plugin.json in the official catalogue - the app never sends an ID
        payload["plugin_id"] = str(plugin_id)[:64]
    if kind == PLUGIN_SUBMIT and link:
        payload["link"] = link.strip()[:MAX_LINK]
    if kind == PLUGIN_REVIEW and rating:
        payload["rating"] = max(1, min(5, int(rating)))
    if sysinfo:
        payload["sysinfo"] = dict(sysinfo)
    contacts = clean_contacts(contacts)
    if contacts:
        payload["contacts"] = contacts
    if logs:
        payload["logs"] = logs[-MAX_LOGS:]
    return payload


_ERRORS = {
    400: "The report was rejected - please check title and text.",
    403: "The feedback service did not accept this app version.",
    429: "Too many reports from your connection - please try again "
         "in an hour.",
    502: "Discord did not take the report - please try again later.",
}


def send(payload, url=FEEDBACK_URL, timeout=TIMEOUT):
    """POST the report. Returns True, raises FeedbackError otherwise."""
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "User-Agent": f"OSC-DreamChatbox/{VERSION} ({OS_NAME})",
                 APP_HEADER[0]: APP_HEADER[1]})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            answer = json.loads(resp.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        raise FeedbackError(
            _ERRORS.get(e.code, f"The feedback service answered {e.code}.")
        ) from e
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise FeedbackError(
            "No connection to the feedback service - are you online?"
        ) from e
    except ValueError as e:
        raise FeedbackError("Unexpected answer from the feedback service.") from e
    if not answer.get("ok"):
        raise FeedbackError("The feedback service did not confirm the report.")
    return True
