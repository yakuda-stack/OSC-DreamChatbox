"""
tests/test_v181_tiny_and_length.py - the Tiny style and VRChat's way of
counting characters (UTF-16 units, most emojis cost 2).
"""

# Copyright (C) 2026 yakuda
# SPDX-License-Identifier: GPL-3.0-or-later

import string

from core.textstyle import (
    STYLE_TINY, apply_inline, apply_style, normalize, unsupported)
from core.textutils import apply_template, chat_cut, chat_len


def test_tiny_letters():
    assert apply_style("Hallo 123", STYLE_TINY) == "ʰᵃˡˡᵒ ¹²³"
    assert normalize("tiny") == STYLE_TINY
    assert unsupported(string.ascii_lowercase, STYLE_TINY) == ["q"]
    small = apply_style(string.ascii_letters, STYLE_TINY)
    assert chat_len(small) == len(string.ascii_letters)


def test_tiny_markers():
    assert apply_inline('a {tiny/"hallo"} b') == "a ʰᵃˡˡᵒ b"
    assert apply_inline("{tiny}hallo{/tiny} b") == "ʰᵃˡˡᵒ b"
    assert apply_inline("{sup}ab{/sup}{sub}ae{/sub}") == "ᴬᴮₐₑ"
    assert apply_template("{tiny}{x} ok{/tiny}", {"x": "abc"}) == "ᵃᵇᶜ ᵒᵏ"


def test_emoji_costs_two():
    assert chat_len("abc") == 3
    assert chat_len("😀") == 2
    assert chat_len("❤") == 1
    assert chat_len("") == chat_len(None) == 0


def test_cut_never_exceeds_or_splits():
    assert chat_cut("a" * 200, 144) == "a" * 144
    assert chat_cut("a" + "😀" * 100, 144) == "a" + "😀" * 71
    assert chat_cut("😀" * 72, 144) == "😀" * 72
    assert chat_cut("a🇩🇪🇩🇪", 7) == "a🇩🇪"
    assert chat_cut("👩\u200d💻", 3) == "👩"
