"""
ui/mainwindow.py – main window of OSC-DreamChatbox
(pages: Apps, Textbox, Options)

The per-page UI + handlers live in mixins (ui/pages/, ui/config_mixin.py)
to keep this file focused on window scaffolding, the send pipeline and
shared plumbing. MainWindow composes them via multiple inheritance, so
every method still runs as a normal MainWindow method (self is the window).
"""

import json
import os
import queue as _queue
import threading
import time
from pathlib import Path
from PyQt6.QtCore import QEvent, QTimer, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QScrollArea, QStackedWidget, QVBoxLayout, QWidget)
from core.constants import (
    APP_NAME, NOTIFY_APPEAR, NOTIFY_EVENTS, NOTIFY_NEVER, NOTIFY_OUT_APP, NOTIFY_OUT_BOTH, NOTIFY_OUT_VRCHAT, DEFAULT_NOTIFY_PARAM, CHATBOX_INPUT, CHATBOX_LIMIT, CHAT_MODE_LINE, ORIGIN_CHAT, OSC_MIN_SEND_GAP_SEC, OSC_RATE_MAX_SENDS, OSC_RATE_WINDOW_SEC, SLIM_SUFFIX, VERSION)
from core import applog
from core.afk import (
    afk_body, afk_param_name, afk_text, format_afk_time, is_afk_value)
from core.hardware import HardwareMonitor
from core.lyrics import LyricsFetcher
from core.mediafetch import MediaFetcher
from core.hotkeywatch import HotkeyListener
from core.oscin import DEFAULT_IN_PORT, OscParameterListener
from core.aioscroll import ScrollTransition
from core.procwatch import ProcessWatcher
from core.oscquery import HAS_ZEROCONF, OSCQueryService
from core.theming import build_style, resolve_tokens
from core.plugins import ANCHORS, DEFAULT_ANCHOR, PluginManager
from core.speechtotext import MicTest, SpeechWorker
from core.textstyle import STYLE_NORMAL, apply_style
from core.textutils import (
    CUSTOM_STYLE_INDEX, DEFAULT_CUSTOM_BAR, TIME_POS_LINE, chat_cut, chat_len, fmt_time, fmt_time_hm)
from core.translators import LibreTranslateServer, METHOD_DEEPL, METHOD_LINGVA
from ui.ui_main import (
    DebugConsole, EmojiPopup, STYLE, ToggleLabel, ToggleSwitch)
from ui.config_mixin import ConfigMixin
from ui.pages.advanced_page import AdvancedPageMixin
from ui.pages.apps_page import AppsPageMixin
from ui.pages.custom_box import CustomBoxMixin
from ui.pages.textbox_page import TextboxPageMixin
from ui.pages.twoway_page import TwoWayMixin
from ui.pages.options_page import OptionsPageMixin
from ui.pages.placeholder_picker import PlaceholderPickerMixin
from ui.pages.plugins_page import PluginsPageMixin
from ui.pages.profiles_panel import ProfilesMixin


class MainWindow(ConfigMixin, AppsPageMixin, AdvancedPageMixin,
                 CustomBoxMixin, TextboxPageMixin, TwoWayMixin, OptionsPageMixin,
                 PluginsPageMixin, PlaceholderPickerMixin, ProfilesMixin,
                 QMainWindow):
    # Sidebar / QStackedWidget indices. Named because two places have to
    # agree on them and a bare 1 in "go to the node editor" is the kind
    # of thing that silently points at the wrong page the next time a
    # tab is inserted.
    PAGE_APPS = 0
    PAGE_ADVANCED = 1
    PAGE_TEXTBOX = 2
    PAGE_PLUGINS = 3
    PAGE_OPTIONS = 4

    # emitted by log() – possibly from background threads (lyrics
    # fetcher, OSCQuery/mDNS listeners). Qt delivers cross-thread
    # signals as queued connection, so the debug console is only
    # ever touched from the GUI thread (direct calls SIGSEGV).
    _log_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("OSC DreamChatbox")
        self.resize(1024, 760)
        self.setMinimumSize(760, 420)  # freely resizable, pages scroll instead

        # --- state / settings ---
        # warnings raised before the debug console / log signal exist are
        # buffered here and flushed once logging is wired up below
        self._deferred_logs = []
        self.cfg = self.load_config()
        self.osc_client = None
        self.debug_console = DebugConsole(APP_NAME)
        self._log_signal.connect(self._log_gui)
        # now that logging works, replay anything buffered during load_config
        for _m in self._deferred_logs:
            self.log(_m)
        self._deferred_logs = []
        self.emoji_popup = EmojiPopup()
        self.status_index = 0
        # a text switch waiting to be sent - see advance_status()
        self.pending_status_index = None
        self.media = MediaFetcher(self.log)
        # The chosen player, straight from the config. Set before the
        # first poll can run, so the very first song line already comes
        # from the right player instead of from whichever one D-Bus
        # happened to list first.
        self.media.preferred = self.cfg.get("media_source", "")
        self.media.fallback = bool(self.cfg.get("media_source_fallback", True))
        self.media_info = None
        #: set only while the settings preview renders a stand-in track,
        #: so build_media_lines() does not send a made-up artist and
        #: title to LRCLIB. None on every other code path.
        self._demo_lyrics = None
        self.lyrics = LyricsFetcher(self.log)
        self.manual_pause_until = 0.0
        self.last_manual_text = ""
        # The parked chat message for the Line / Variables send modes.
        # Runtime only, never written to the config: a status text you
        # want back after a restart belongs in Personal Status, and
        # silently re-sending yesterday's sentence into VRChat on launch
        # would be a surprise, not a feature.
        self.chat_text_input = ""
        self.chat_text_output = ""
        # which of Chat / Speech to Text / Text to Text sent it - decides
        # whether {chat_*}, {stt_*} or {ttt_*} answers
        self.chat_text_origin = ORIGIN_CHAT
        self.chat_text_until = 0.0
        # Two-way translation's own parked slot ({2wayin} / {2wayout})
        self.twoway_msg_input = ""
        self.twoway_msg_output = ""
        self.twoway_msg_until = 0.0
        # OSC rate limiting (see _osc_send_delay): timestamps of the
        # sends inside the current window, and the payload that is
        # actually on screen in VRChat right now.
        self._send_times = []
        self._last_sent_payload = None
        self.aio_index = 0
        # AFK (core/afk.py). The last state poll_afk() acted on, so a
        # parameter that keeps arriving with the same value costs one
        # dict lookup a second and nothing else - entering and leaving
        # AFK is the only thing worth a send.
        self._afk_state = False
        # when the current away stretch began, for {afk_time}. None
        # while present; set lazily by afk_seconds() so a payload built
        # before the poller has run still gets a sane number instead of
        # a zero that jumps.
        self._afk_since = None
        self.stt = SpeechWorker()
        self.stt_recording = False
        # The microphone test (core/speechtotext.py MicTest). Its own
        # worker rather than a mode of self.stt, because it is started
        # and stopped by a panel opening and closing and must never be
        # able to disturb a recording that is running.
        self.mic_test = MicTest()
        self.oscq = OSCQueryService(APP_NAME, self.log)
        # the receiving half (core/oscin.py). Only started when the
        # option is on: binding 9001 is the kind of thing that fights
        # with other OSC tools, so it stays off until asked for.
        self.osc_in = OscParameterListener(self.log)
        # watching the keyboard globally is opt-in (see Options); the
        # process list is not, because reading it needs nothing and
        # costs one scan every two seconds only when a block asks
        self.hotkey_in = HotkeyListener(self.log)
        self.procs = ProcessWatcher(self.log)
        self.libre_server = LibreTranslateServer(self.log)
        self._oscq_applied = None   # zuletzt uebernommenes VRChat-Ziel
        self._block_updating = False
        self.hw = HardwareMonitor(self.log)
        self.hw_info = None
        # user plugins (core/plugins.py) – discovered before build_ui()
        # so the Plugins page can render the list right away. Their
        # settings live in plugins/<id>/configs/config.json, not in cfg.
        self.plugins = PluginManager(self.log, host=self)
        self.plugins.enforce_limits = bool(
            self.cfg.get("plugin_enforce_limits", True))
        self.plugins.discover()

        # --- timers ---
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(self._write_config)
        self.send_timer = QTimer(self)
        self.send_timer.timeout.connect(self.send_now)
        # fires once when a send had to be postponed for the rate limit
        self.pending_send_timer = QTimer(self)
        self.pending_send_timer.setSingleShot(True)
        self.pending_send_timer.timeout.connect(self.send_now)
        self.media_timer = QTimer(self)
        self.media_timer.timeout.connect(self.poll_media)
        self.rotate_timer = QTimer(self)
        self.rotate_timer.timeout.connect(self.advance_status)
        # Advanced mode ticks on its own clock, not on the send interval
        self.graph_timer = QTimer(self)
        self.graph_timer.timeout.connect(self.tick_graph)
        self.aio_timer = QTimer(self)
        self.aio_timer.timeout.connect(self.advance_aio)
        # v1.6.6: "Star Wars" scroll between AIO strings (core/aioscroll.py)
        self.aio_scroll = ScrollTransition()
        self.aio_scroll_timer = QTimer(self)
        self.aio_scroll_timer.timeout.connect(self.advance_aio_scroll)
        # Custom Box clock. Only ever runs while the realtime toggle is
        # on AND a side is set to Clock - see _update_box_timer().
        self.box_timer = QTimer(self)
        self.box_timer.timeout.connect(self._box_tick)
        # v1.6.6: animated frame - its own tick (core/boxanim.py)
        self.box_anim_timer = QTimer(self)
        self.box_anim_timer.timeout.connect(self._box_anim_tick)
        self._box_anim_frame = 0
        self._box_clock_last = None
        # Watches VRChat's AFK parameter. Only runs while Detect AFK is
        # on - the manual switch needs no polling, it already knows.
        self.afk_timer = QTimer(self)
        self.afk_timer.timeout.connect(self.poll_afk)
        self.stt_timer = QTimer(self)
        self.stt_timer.timeout.connect(self.poll_stt)
        # The level meter. Faster than every other poller here (a bar
        # updated five times a second reads as broken, not as calm) and
        # only running while something is actually holding the
        # microphone - see _sync_mic_meter().
        self.mic_meter_timer = QTimer(self)
        self.mic_meter_timer.timeout.connect(self.poll_mic_level)
        self.hw_timer = QTimer(self)
        self.hw_timer.timeout.connect(self.poll_hw)
        # refreshes the preview so live plugin values (clocks, world info)
        # stay current between sends
        self.plugin_timer = QTimer(self)
        self.plugin_timer.timeout.connect(self.update_preview)

        self.build_ui()
        self.apply_config_to_ui()
        # import enabled plugins once the window is fully built, so a
        # plugin's setup(api) can already touch api.host safely
        self.refresh_media_sources()
        self.update_media_preview()
        self.plugins.load_enabled()
        self._clean_stale_fps_layer()
        self._announce_fps_move()
        self.refresh_plugin_list()
        self._update_plugin_timer()
        # fresh install / nobody has a profile yet -> "Default"
        self.ensure_default_profile()
        # once per start: plugins the active profile does not know yet
        # -> one "save into profile?" popup (ui/pages/profiles_panel.py)
        self.queue_profile_plugin_check()
        # natives OSCQuery: dynamische Ports + VRChat-Discovery
        self.oscq_timer = QTimer(self)
        self.oscq_timer.timeout.connect(self.poll_oscquery)
        if self.cfg.get("oscquery_enabled") and HAS_ZEROCONF:
            if self.oscq.start():
                self.oscq_timer.start(2000)
        self.update_osc_client()
        self.update_osc_input()
        self.update_hotkey_input()
        self.update_timers()
        self._begin_warmup()

    #: longest the first message waits for hardware/media (see below)
    WARMUP_MAX_SEC = 5

    def _begin_warmup(self):
        """Asks hardware and media right away and holds the first send
        until they answered (at most WARMUP_MAX_SEC).

        Without this, the pollers only ran after their first timer
        interval - hw_poll_sec / media_poll_sec, easily 10-15 s - and the
        first messages went out with empty values: "🎮 °C" instead of
        "🎮 RX 9070 XT 14% | 36 °C". Everything else about sending is
        unchanged; a manual message is never held."""
        self._warmup = set()
        if self.cfg.get("hw_active"):
            self._warmup.add("hw")
            self.poll_hw()
        if self.cfg.get("media_active"):
            self._warmup.add("media")
            self.poll_media()
        if self._warmup:
            QTimer.singleShot(self.WARMUP_MAX_SEC * 1000, self._end_warmup)

    def _warm_done(self, what):
        """A poller delivered its first result."""
        warm = getattr(self, "_warmup", None)
        if not warm or what not in warm:
            return
        warm.discard(what)
        if not warm:
            self._end_warmup()

    def _end_warmup(self):
        if getattr(self, "_warmup", None) is None:
            return
        held = bool(self._warmup)
        self._warmup = None
        if held:
            self.log("Start-up: sending without "
                     "hardware/media values - they did not answer in "
                     f"{self.WARMUP_MAX_SEC} s")
        # the message that was held back goes out now, with real values
        self.update_preview()

    def _clean_stale_fps_layer(self):
        """Remove a Vulkan layer manifest whose library is gone.

        This is cleanup after ourselves. Development builds between
        v1.4.3 and v1.4.4 carried the FPS Vulkan layer inside the app and
        wrote a manifest pointing at it when the FPS checkbox was on.
        The layer moved into the World Stats plugin before release, so
        on a machine that ran one of those builds the manifest is still
        sitting in ~/.local/share/vulkan/implicit_layer.d naming a .so
        that no longer exists.

        Nobody outside got one of those builds, which is exactly why
        this stays: it costs one file stat at startup, and the person
        who did run them should not have to find out the hard way.

        That is not a cosmetic leftover. The Vulkan loader reads that
        folder for EVERY Vulkan application on the machine, and a
        manifest it cannot resolve makes it log an error into all of
        them. Leaving it behind would mean this app broke something it
        has no business touching, on an upgrade the user did not ask
        questions about.

        The check is deliberately narrow: only a manifest whose
        library_path does not exist is removed. The World Stats plugin
        writes a manifest to the same path once its own layer is built,
        and that one resolves - so this can never fight with the
        replacement.
        """
        try:
            base = os.environ.get("XDG_DATA_HOME") \
                or os.path.join(os.path.expanduser("~"), ".local/share")
            path = Path(base) / "vulkan/implicit_layer.d" \
                / "VkLayer_dreamfps.json"
            if not path.is_file():
                return
            lib = json.loads(path.read_text(encoding="utf-8")) \
                .get("layer", {}).get("library_path", "")
            if lib and Path(lib).is_file():
                return          # a working layer - the plugin's, leave it
            path.unlink()
            self.log("Removed a leftover FPS layer manifest - it pointed "
                     "at a library this version no longer ships. The "
                     "World Stats plugin writes its own.")
        except (OSError, ValueError) as e:
            self.log(f"Could not check the old FPS layer manifest ({e}).")

    def _announce_fps_move(self):
        """Tell anyone who had FPS on where it went.

        Said once, after the plugins are loaded so the message can be
        specific about whether the replacement is already installed. A
        placeholder that silently stops filling in is the kind of thing
        people spend an evening on before asking, and the answer is one
        sentence long.
        """
        moved = getattr(self, "_fps_moved", None)
        if not moved:
            return
        self._fps_moved = []
        have = "world_stats" in (getattr(self.plugins, "plugins", None) or {})
        where = ("open its Frame rate block" if have else
                 "install it from the Plugin Store")
        self.log("FPS moved into the World Stats plugin - "
                 + ", ".join(moved)
                 + f". To get {{fps}} back, {where}.")

    def run_async(self, work, on_done, interval=200, on_error=None):
        """Runs ``work()`` in a daemon thread and delivers its return value
        to ``on_done(result)`` back on the GUI thread. This is the single
        implementation of the worker+queue+QTimer pattern used everywhere
        (translation test, text-to-text, update check, media/hardware polls).

        The worker thread NEVER touches the GUI; the result travels through a
        Queue and a short-lived QTimer that is disposed of once it fires, so
        no timer objects accumulate on the window. Exceptions inside ``work``
        are caught and logged instead of silently hanging the poller.

        ``on_error(exception)`` is the important half of that promise. Any
        caller that flips a "busy" flag before starting MUST pass it,
        because a failing ``work()`` used to mean ``on_done`` never ran -
        so the flag stayed True and that poller (or the whole plugin
        store) was dead until the app restarted. One offline moment was
        enough to lose the Store for the rest of the session.
        """
        q = _queue.Queue()

        def worker():
            try:
                q.put((True, work()))
            except Exception as e:
                q.put((False, e))
        threading.Thread(target=worker, daemon=True).start()

        timer = QTimer(self)

        def poll():
            try:
                ok, res = q.get_nowait()
            except _queue.Empty:
                return
            timer.stop()
            timer.deleteLater()   # don't leak one QTimer per call
            if ok:
                # An exception raised inside a Qt slot does not just get
                # printed: PyQt6 hands it to sys.excepthook, whose default
                # aborts the process. A callback bug must not take the
                # whole app down with it.
                try:
                    on_done(res)
                except Exception as e:      # noqa: BLE001
                    self.log(f"run_async: result handler failed: "
                             f"{type(e).__name__}: {e}")
            else:
                self.log(f"run_async: background task failed: {res}")
                if on_error is not None:
                    try:
                        on_error(res)
                    except Exception as e:  # noqa: BLE001
                        self.log(f"run_async: error handler failed: "
                                 f"{type(e).__name__}: {e}")
        timer.timeout.connect(poll)
        timer.start(interval)
        return timer

    def build_ui(self):
        root = QWidget()
        root.setObjectName("root")   # theming paints the background here
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        self.setCentralWidget(root)

        # ===================== sidebar (left) =====================
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(190)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(12, 20, 12, 12)
        sb_layout.setSpacing(6)

        self.btn_apps = QPushButton("Apps")
        self.btn_advanced = QPushButton("Advanced")
        self.btn_textbox = QPushButton("Textbox")
        self.btn_plugins = QPushButton("Plugins")
        self.btn_options = QPushButton("Options")
        # order must match the PAGE_* constants and the order the pages
        # are added below
        self.nav_buttons = (self.btn_apps, self.btn_advanced,
                            self.btn_textbox, self.btn_plugins,
                            self.btn_options)
        for i, b in enumerate(self.nav_buttons):
            b.setObjectName("navbtn")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _, idx=i: self.switch_page(idx))
            sb_layout.addWidget(b)
        self.btn_apps.setChecked(True)
        sb_layout.addStretch()
        # profile switcher (ui/pages/profiles_panel.py) - at the bottom,
        # always in reach whatever page is open
        sb_layout.addWidget(self.build_profiles_panel())

        # ===================== middle (pages) =====================
        self.pages = QStackedWidget()
        self.pages.addWidget(self._wrap_scroll(self.build_apps_page()))
        adv_scroll = self._wrap_scroll(self.build_advanced_page())
        self.pages.addWidget(adv_scroll)
        # folds the canvas side panels in a narrow window (v1.6.9)
        self.watch_advanced_width(adv_scroll.viewport())
        self.pages.addWidget(self._wrap_scroll(self.build_textbox_page()))
        # order must match nav_buttons above - switch_page() indexes both
        self.pages.addWidget(self._wrap_scroll(self.build_plugins_page()))
        self.pages.addWidget(self._wrap_scroll(self.build_options_page()))

        # ===================== right column =====================
        right = QFrame()
        right.setObjectName("rightpanel")
        right.setFixedWidth(250)
        r_layout = QVBoxLayout(right)
        r_layout.setContentsMargins(14, 14, 14, 10)
        r_layout.setSpacing(14)

        preview_frame = QFrame()
        preview_frame.setObjectName("previewbox")
        pv_layout = QVBoxLayout(preview_frame)
        pv_layout.setContentsMargins(10, 8, 10, 10)
        pv_title = QLabel("Preview")
        pv_title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        pv_title.setObjectName("previewtitle")
        self.preview_label = QLabel("")
        self.preview_label.setWordWrap(True)
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.preview_label.setMinimumHeight(140)
        pv_layout.addWidget(pv_title)
        line = QFrame(); line.setFrameShape(QFrame.Shape.HLine); line.setObjectName("hline")
        pv_layout.addWidget(line)
        pv_layout.addWidget(self.preview_label, 1)
        self.char_count_lbl = QLabel("")
        self.char_count_lbl.setObjectName("dim")
        self.char_count_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        pv_layout.addWidget(self.char_count_lbl)

        # ---- AFK, inside the Preview box -----------------------------
        # These two decide WHAT the preview above them is showing, so
        # they belong to it rather than to the column of app switches.
        # Small toggles and short labels on purpose: this is a footer,
        # not a third section - the settings behind it live at the
        # bottom of the Personal Status card.
        afk_sep = QFrame()
        afk_sep.setFrameShape(QFrame.Shape.HLine)
        afk_sep.setObjectName("hline")
        pv_layout.addWidget(afk_sep)

        afk_row = QHBoxLayout()
        afk_row.setContentsMargins(0, 0, 0, 0)
        afk_row.setSpacing(6)
        self.toggle_afk_detect = ToggleSwitch(small=True)
        afk_detect_tip = (
            "Detect AFK\n\n"
            "Notices when VRChat says you are away - headset off, or the "
            "window left alone - and switches the chatbox over to your "
            "AFK box by itself. Switches back the moment you are active "
            "again.\n\n"
            "Reads VRChat's own AFK avatar parameter, so it needs "
            "\u201cReceive avatar parameters (OSC input)\u201d on the "
            "Options page. Turning this on offers to switch that on for "
            "you.")
        self.toggle_afk_detect.setToolTip(afk_detect_tip)
        self.toggle_afk_detect.toggled.connect(self.on_afk_detect_toggled)
        lbl_afk_detect = ToggleLabel("Detect", self.toggle_afk_detect)
        lbl_afk_detect.setObjectName("dim")
        lbl_afk_detect.setToolTip(afk_detect_tip)
        afk_row.addWidget(self.toggle_afk_detect)
        afk_row.addWidget(lbl_afk_detect)
        afk_row.addStretch()

        self.toggle_afk_manual = ToggleSwitch(small=True)
        afk_manual_tip = (
            "I'm AFK\n\n"
            "Says you are away for exactly as long as this is on - no "
            "detection involved. Use it when you are at the keyboard but "
            "not really there.\n\n"
            "Wins over Detect AFK: if you flipped this on, you meant it.")
        self.toggle_afk_manual.setToolTip(afk_manual_tip)
        self.toggle_afk_manual.toggled.connect(self.on_afk_manual_toggled)
        lbl_afk_manual = ToggleLabel("I'm AFK", self.toggle_afk_manual)
        lbl_afk_manual.setObjectName("dim")
        lbl_afk_manual.setToolTip(afk_manual_tip)
        afk_row.addWidget(self.toggle_afk_manual)
        afk_row.addWidget(lbl_afk_manual)
        pv_layout.addLayout(afk_row)
        r_layout.addWidget(preview_frame)

        # v1.6.6: empty the chatbox in VRChat by hand
        self.clear_chatbox_btn = QPushButton("\U0001F9F9  Clear chatbox")
        self.clear_chatbox_btn.setObjectName("linkbtn")
        self.clear_chatbox_btn.setFixedHeight(30)
        self.clear_chatbox_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_chatbox_btn.setToolTip(
            "Removes the text from the VRChat chatbox right now.\n"
            "With SendToVRChat on, the next update fills it again.")
        self.clear_chatbox_btn.clicked.connect(self.on_clear_chatbox_btn)
        r_layout.addWidget(self.clear_chatbox_btn)

        # v1.7.1: in the column that is on every page, because it is used
        # while working on the Advanced canvas. Its own window, the app
        # stays usable while it is open.
        self.param_log_btn = QPushButton("\U0001F4CB  Parameter log")
        self.param_log_btn.setObjectName("linkbtn")
        self.param_log_btn.setFixedHeight(30)
        self.param_log_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.param_log_btn.setToolTip(
            "Opens a separate window that lists every OSC parameter your "
            "avatar sends, live.")
        self.param_log_btn.clicked.connect(self.on_osc_param_log)
        r_layout.addWidget(self.param_log_btn)

        # SendToVRChat (below Preview, above Debug)
        row1 = QHBoxLayout()
        self.toggle_send = ToggleSwitch()
        self.toggle_send.toggled.connect(self.on_send_toggled)
        row1.addWidget(self.toggle_send)
        row1.addWidget(ToggleLabel("SendToVRChat", self.toggle_send))
        row1.addStretch()
        r_layout.addLayout(row1)

        # Debug Toggle
        row2 = QHBoxLayout()
        self.toggle_debug = ToggleSwitch()
        self.toggle_debug.toggled.connect(self.on_debug_toggled)
        row2.addWidget(self.toggle_debug)
        row2.addWidget(ToggleLabel("Debug Toggle", self.toggle_debug))
        row2.addStretch()
        r_layout.addLayout(row2)

        r_layout.addStretch()

        ver = QLabel(VERSION)
        ver.setObjectName("dim")
        ver.setAlignment(Qt.AlignmentFlag.AlignRight)
        r_layout.addWidget(ver)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.pages, 1)
        root_layout.addWidget(right)

        self.apply_theme()

    @staticmethod
    def _wrap_scroll(widget):
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QFrame.Shape.NoFrame)
        sa.setWidget(widget)
        return sa

    def make_settings_expander(self, on_toggled, label="Settings"):
        """The › / ⌄ arrow every collapsible block uses. `label` is only
        for blocks that are not settings - the Parameters list under All
        in one, for instance - so every existing caller keeps its text
        without passing anything."""
        btn = QPushButton(f"›  {label}")
        btn.setObjectName("expander")
        btn.setCheckable(True)
        btn.setChecked(False)  # collapsed by default on start
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.toggled.connect(on_toggled)
        return btn

    @staticmethod
    def set_expanded(btn, content, expanded, label="Settings"):
        content.setVisible(expanded)
        btn.setText((f"⌄  {label}") if expanded else (f"›  {label}"))

    def current_theme_tokens(self):
        """The active colour tokens (see core/theming.py). The node
        canvas paints itself instead of being styled by the sheet, so it
        needs the colours handed over."""
        theme = self.cfg.get("theme", "default")
        return resolve_tokens(
            theme, self.cfg.get("theme_colors", {}).get(theme, {}))

    def apply_theme(self):
        """(Re)builds the stylesheet from the current theme settings and
        applies it to the whole window. Cheap enough to call on every
        change, so the colour picker can update live."""
        try:
            style = build_style(
                STYLE,
                self.cfg.get("theme", "default"),
                self.cfg.get("theme_colors", {}).get(
                    self.cfg.get("theme", "default"), {}),
                self.cfg.get("theme_background", ""),
                float(self.cfg.get("theme_opacity", 0.82)))
        except Exception as e:      # noqa: BLE001 - never leave it unstyled
            self.log(f"Theme could not be built ({e}), using the default")
            style = STYLE
        self.setStyleSheet(style)
        # hand-painted items are outside the stylesheet's reach
        if hasattr(self, "refresh_popout_icons"):
            self.refresh_popout_icons()
        canvas = getattr(self, "graph_canvas", None)
        if canvas is not None:
            canvas.apply_tokens(self.current_theme_tokens())

    def switch_page(self, idx):
        self.pages.setCurrentIndex(idx)
        for i, b in enumerate(self.nav_buttons):
            b.setChecked(i == idx)
        if idx == self.PAGE_APPS:
            # the AFK line reports whether VRChat is talking to us at
            # all, and that can change while another page is open
            self.update_afk_status()
        elif idx == self.PAGE_ADVANCED:
            # the received-parameter list and the plugin variables are
            # only worth rebuilding when somebody is actually looking at
            # them, so opening the page is the trigger
            self.refresh_graph_variables()
        elif idx == self.PAGE_PLUGINS:
            # one catalogue load per session, in the background: without
            # it the Installed list would only learn about a new plugin
            # version after a visit to the Store tab. Failures are the
            # store's own business - the page works offline either way.
            self.scan_plugin_updates()

    def apply_config_to_ui(self):
        """Puts the loaded config into every widget.

        Setting a widget fires its handler, and nearly every handler ends
        in save_config() - that was 23 full config writes on every start.
        While _loading_config is set, save_config() skips, and the file is
        written ONCE at the end. Once, not never: a handler may have
        normalised a value on the way in, and that should still persist.
        """
        self._loading_config = True
        try:
            self._apply_config_to_ui()
        finally:
            self._loading_config = False
        self._write_config()

    def _apply_config_to_ui(self):
        self._ensure_status_rows(self.cfg["status_count"])
        self._block_updating = True
        for i, edit in enumerate(self.status_edits):
            edit.setText(self.cfg["status_texts"][i])
            self.set_style_combo(self.status_style_combos[i],
                                 self.cfg["status_styles"][i])
        self.status_count_spin.setValue(self.cfg["status_count"])
        self.status_cycle_spin.setValue(self.cfg["status_cycle_sec"])
        self.chk_status_random.setChecked(
            bool(self.cfg.get("status_random", True)))
        self.tpl_buttons[self.cfg["status_template_active"]].setChecked(True)
        self._update_texts_expander_label()
        for i, row in enumerate(self.status_rows):
            row.setVisible(i < self.cfg["status_count"])
        self.toggle_active.setChecked(self.cfg["status_active"])
        self.toggle_media.setChecked(self.cfg["media_active"])
        self.chk_artist.setChecked(self.cfg["media_show_artist"])
        self.chk_title.setChecked(self.cfg["media_show_title"])
        tmax = self._title_max()
        self.cfg["media_title_max"] = tmax
        self.title_max_slider.blockSignals(True)
        self.title_max_slider.setValue(tmax)
        self.title_max_slider.blockSignals(False)
        self.title_max_lbl.setText(f"{tmax} characters")
        self.chk_time.setChecked(self.cfg["media_show_time"])
        self.chk_time_seconds.setChecked(
            self.cfg.get("media_time_seconds", True))
        self.set_style_combo(self.time_style_combo,
                             self.cfg.get("media_time_style", STYLE_NORMAL))
        self.chk_lyrics.setChecked(self.cfg.get("media_show_lyrics", False))
        self.chk_lyrics_local.setChecked(
            self.cfg.get("media_lyrics_local", False))
        prefix_on = bool(self.cfg.get("media_lyrics_prefix_on", True))
        self.chk_lyrics_prefix.blockSignals(True)
        self.chk_lyrics_prefix.setChecked(prefix_on)
        self.chk_lyrics_prefix.blockSignals(False)
        self.lyrics_prefix_input.blockSignals(True)
        self.lyrics_prefix_input.setText(
            str(self.cfg.get("media_lyrics_prefix", "\u266a"))[:4])
        self.lyrics_prefix_input.blockSignals(False)
        self.lyrics_prefix_input.setEnabled(prefix_on)
        lmax = self._lyrics_max()
        self.cfg["media_lyrics_max"] = lmax
        self.lyrics_max_slider.blockSignals(True)
        self.lyrics_max_slider.setValue(lmax)
        self.lyrics_max_slider.blockSignals(False)
        self.lyrics_max_lbl.setText(self._lyrics_max_text(lmax))
        self.chk_bar.setChecked(self.cfg["media_show_bar"])
        self.chk_volume.setChecked(self.cfg["media_show_volume"])
        # local lyrics folder row + fetcher state
        self._sync_lyrics_local()
        self.bar_style_combo.blockSignals(True)
        idx = min(CUSTOM_STYLE_INDEX,
                  max(0, int(self.cfg.get("media_bar_style", 2))))
        self.bar_style_combo.setCurrentIndex(idx)
        self.bar_style_combo.blockSignals(False)
        custom = dict(DEFAULT_CUSTOM_BAR)
        custom.update(self.cfg.get("media_bar_custom", {}))
        self.cfg["media_bar_custom"] = custom
        for key, edit in self.bar_custom_inputs.items():
            edit.blockSignals(True)
            edit.setText(custom.get(key, ""))
            edit.blockSignals(False)
        size = min(100, max(30, int(self.cfg.get("media_bar_size", 100))))
        self.cfg["media_bar_size"] = size
        self.bar_size_slider.blockSignals(True)
        self.bar_size_slider.setValue(size)
        self.bar_size_slider.blockSignals(False)
        self.bar_size_lbl.setText(f"{size}%")
        tpos = self.cfg.get("media_time_pos", TIME_POS_LINE)
        tidx = next((i for i in range(self.time_pos_combo.count())
                     if self.time_pos_combo.itemData(i) == tpos), 0)
        self.time_pos_combo.blockSignals(True)
        self.time_pos_combo.setCurrentIndex(tidx)
        self.time_pos_combo.blockSignals(False)
        self._update_bar_custom_preview()
        self._update_bar_line_preview()
        self._sync_media_dependents()
        self.poll_spin.setValue(self.cfg["media_poll_sec"])
        self.chk_media_icon.setChecked(self.cfg["media_icon"])
        self.chk_media_idle.setChecked(self.cfg["media_idle"])
        self.media_idle_input.setText(self.cfg["media_idle_text"])
        self.chk_media_custom.setChecked(self.cfg["media_custom"])
        self.chk_media_fallback.setChecked(self.cfg["media_source_fallback"])
        self.chk_media_only_playing.setChecked(self.cfg["media_only_playing"])
        self.media_pause_scope_combo.blockSignals(True)
        self.media_pause_scope_combo.setCurrentIndex(max(0,
            self.media_pause_scope_combo.findData(
                self.cfg["media_pause_scope"])))
        self.media_pause_scope_combo.blockSignals(False)
        self.media_custom_input.setText(self.cfg["media_custom_template"])
        for i, edit in enumerate(self.preset_edits):
            edit.setText(self.cfg["textbox_presets"][i])
        self.preset_count_spin.setValue(self.cfg["textbox_preset_count"])
        for i, row in enumerate(self.preset_rows):
            row.setVisible(i < self.cfg["textbox_preset_count"])
        self.pause_spin.setValue(self.cfg["textbox_pause_sec"])
        # ---- chat routing ----
        cidx = self.stt_mode_combo.findData(self.cfg["stt_send_mode"])
        self.stt_mode_combo.blockSignals(True)
        self.stt_mode_combo.setCurrentIndex(cidx if cidx >= 0 else 0)
        self.stt_mode_combo.blockSignals(False)
        aidx2 = self.chat_anchor_combo.findData(self.cfg["chat_anchor"])
        self.chat_anchor_combo.blockSignals(True)
        self.chat_anchor_combo.setCurrentIndex(
            aidx2 if aidx2 >= 0 else self.chat_anchor_combo.count() - 1)
        self.chat_anchor_combo.blockSignals(False)
        self.chat_hold_spin.blockSignals(True)
        self.chat_hold_spin.setValue(int(self.cfg["chat_hold_sec"]))
        self.chat_hold_spin.blockSignals(False)
        self._update_chat_mode_ui()
        # ---- block apps ----
        self.toggle_block_plugins.blockSignals(True)
        self.toggle_block_plugins.setChecked(
            bool(self.cfg.get("stt_block_plugins", True)))
        self.toggle_block_plugins.blockSignals(False)
        self.toggle_block_box.blockSignals(True)
        self.toggle_block_box.setChecked(
            bool(self.cfg.get("stt_block_box", True)))
        self.toggle_block_box.blockSignals(False)
        self.toggle_mic_strict.blockSignals(True)
        self.toggle_mic_strict.setChecked(
            bool(self.cfg.get("stt_mic_strict", True)))
        self.toggle_mic_strict.blockSignals(False)
        self.toggle_mic_raw.blockSignals(True)
        self.toggle_mic_raw.setChecked(
            bool(self.cfg.get("stt_mic_show_raw", False)))
        self.toggle_mic_raw.blockSignals(False)
        # the sensitivity block (v1.4.2) - see ui/pages/textbox_page.py
        self._sync_sensitivity_ui()
        self.toggle_stt_block.setChecked(self.cfg["stt_block"])
        self.toggle_stt_mode.blockSignals(True)
        self.toggle_stt_mode.setChecked(
            self.cfg.get("stt_mode", "stt") == "ttt")
        self.toggle_stt_mode.blockSignals(False)
        self.toggle_stt_both.setChecked(self.cfg.get("stt_show_both", False))
        self._sync_mode_ui()
        idx = self.stt_lang_combo.findData(self.cfg["stt_language"])
        if idx >= 0:
            self.stt_lang_combo.setCurrentIndex(idx)
        oidx = self.stt_out_combo.findData(self.cfg["stt_output"])
        if oidx >= 0:
            self.stt_out_combo.setCurrentIndex(oidx)
        # Migration: alte "stt_deepl"-Checkbox-Configs uebernehmen
        if self.cfg.get("stt_deepl") and self.cfg.get(
                "stt_method", METHOD_LINGVA) == METHOD_LINGVA:
            self.cfg["stt_method"] = METHOD_DEEPL
        self.tr_method_combo.blockSignals(True)
        midx = next((i for i in range(self.tr_method_combo.count())
                     if self.tr_method_combo.itemData(i)
                     == self.cfg.get("stt_method", METHOD_LINGVA)), 0)
        self.tr_method_combo.setCurrentIndex(midx)
        self.tr_method_combo.blockSignals(False)
        from core import ai_translator
        ai_translator.use_config(self.cfg)
        self.ai_url_input.blockSignals(True)
        self.ai_url_input.setText(self.cfg.get("stt_ai_ollama_url", ""))
        self.ai_url_input.blockSignals(False)
        self.ai_custom_edit.blockSignals(True)
        self.ai_custom_edit.setPlainText(self.cfg.get("stt_ai_custom_cmd", ""))
        self.ai_custom_edit.blockSignals(False)
        self._fill_tr_active_combo()
        self.deepl_key_input.setText(self.cfg["stt_deepl_key"])
        self.google_key_input.setText(self.cfg.get("stt_google_key", ""))
        self.libre_url_input.setText(self.cfg.get("stt_libre_url", ""))
        self.libre_online_url_input.blockSignals(True)
        self.libre_online_url_input.setText(
            self.cfg.get("stt_libre_online_url", ""))
        self.libre_online_url_input.blockSignals(False)
        self.libre_online_key_input.blockSignals(True)
        self.libre_online_key_input.setText(
            self.cfg.get("stt_libre_online_key", ""))
        self.libre_online_key_input.blockSignals(False)
        self._sync_libre_online_ui()
        self.custom_snippet_edit.blockSignals(True)
        self.custom_snippet_edit.setPlainText(
            self.cfg.get("stt_custom_snippet", ""))
        self.custom_snippet_edit.blockSignals(False)
        self.custom_file_input.blockSignals(True)
        self.custom_file_input.setText(self.cfg.get("stt_custom_file", ""))
        self.custom_file_input.blockSignals(False)
        self.load_twoway_config()
        # The dropdown is filled from a worker thread (PortAudio blocks),
        # so this only repaints what we already know and lets the scan
        # that build_textbox_page() kicked off fill in the rest.
        #
        # It has to go through _apply_mic_list's OWN cache helper: the
        # list is grouped entries now, not [(name, index)] pairs, and
        # handing it the raw PortAudio list produced a silently EMPTY
        # dropdown - build painted one entry, this line then wiped it.
        self._apply_mic_list(self._cached_entries(
            bool(self.cfg.get("stt_mic_show_raw", False)),
            self.cfg.get("stt_mic", "")))
        self._update_tr_method_ui()
        self.toggle_osc_in.setChecked(self.cfg.get("osc_input_enabled", False))
        self.osc_in_port.setValue(int(self.cfg.get("osc_input_port", 9001)))
        self.toggle_translate_notice.setChecked(
            self.cfg.get("stt_translate_notice", True))
        self.translate_notice_edit.setText(
            str(self.cfg.get("stt_translate_notice_text", "")))
        self.toggle_hotkey_in.setChecked(
            self.cfg.get("hotkey_input_enabled", False))
        self.osc_ext_ip.setText(str(self.cfg.get("osc_ext_ip", "127.0.0.1")))
        self.osc_ext_port.setValue(int(self.cfg.get("osc_ext_port", 9002)))
        self.toggle_aio.setChecked(self.cfg["aio_active"])
        self._apply_aio_mode()
        self.load_graph_into_ui()
        self.aio_set_buttons[self.cfg["aio_set_active"]].setChecked(True)
        self.aio_count_spin.setValue(self.cfg["aio_count"])
        self.chk_aio_rotate.setChecked(self.cfg["aio_rotate"])
        self.aio_rotate_spin.setValue(self.cfg["aio_rotate_sec"])
        self.chk_aio_scroll.setChecked(self.cfg["aio_scroll"])
        self.aio_scroll_spin.setValue(self.cfg["aio_scroll_sec"])
        for i, edit in enumerate(self.aio_edits):
            edit.setValue(self.cfg["aio_templates"][i])
            edit.setManualHeight(self.cfg["aio_heights"][i])
        for i, chk in enumerate(self.aio_time_checks):
            chk.setChecked(self.cfg["aio_custom_time"][i])
        for i, spin in enumerate(self.aio_time_spins):
            spin.setValue(self.cfg["aio_custom_sec"][i])
        for i, row in enumerate(self.aio_rows):
            row.setVisible(i < self.cfg["aio_count"])
        self.apply_box_config_to_ui()
        self.chk_hw_flame.setChecked(self.cfg["hw_flame"])
        self.hw_temp_unit_combo.blockSignals(True)
        self.hw_temp_unit_combo.setCurrentIndex(max(
            0, self.hw_temp_unit_combo.findData(self.cfg["hw_temp_unit"])))
        self.hw_temp_unit_combo.blockSignals(False)
        self.chk_hw_custom.setChecked(self.cfg["hw_custom"])
        self.hw_custom_input.setText(self.cfg["hw_custom_template"])
        self.toggle_hw.setChecked(self.cfg["hw_active"])
        self.chk_gpu_usage.setChecked(self.cfg["hw_gpu_usage"])
        self.chk_gpu_name.setChecked(self.cfg["hw_gpu_name"])
        self.chk_gpu_custom.setChecked(self.cfg["hw_gpu_custom"])
        self.gpu_custom_input.setText(self.cfg["hw_gpu_custom_name"])
        self.set_style_combo(self.gpu_style_combo,
                             self.cfg.get("hw_gpu_name_style", STYLE_NORMAL))
        self.set_style_combo(self.cpu_style_combo,
                             self.cfg.get("hw_cpu_name_style", STYLE_NORMAL))
        self.chk_gpu_temp.setChecked(self.cfg["hw_gpu_temp"])
        self.chk_gpu_power.setChecked(self.cfg["hw_gpu_power"])
        # ---- second GPU (v1.5.1) ----
        self.chk_gpu2.setChecked(self.cfg["hw_gpu2"])
        self.chk_gpu2_usage.setChecked(self.cfg["hw_gpu2_usage"])
        self.chk_gpu2_temp.setChecked(self.cfg["hw_gpu2_temp"])
        self.chk_gpu2_power.setChecked(self.cfg["hw_gpu2_power"])
        self.chk_gpu2_name.setChecked(self.cfg["hw_gpu2_name"])
        self.chk_gpu2_vram_used.setChecked(self.cfg["hw_gpu2_vram_used"])
        self.chk_gpu2_vram_pct.setChecked(self.cfg["hw_gpu2_vram_pct"])
        self.chk_gpu2_hotspot.setChecked(self.cfg["hw_gpu2_hotspot"])
        self.chk_vram2_temp.setChecked(self.cfg["hw_vram2_temp"])
        self.chk_gpu2_fan.setChecked(self.cfg["hw_gpu2_fan"])
        self.chk_gpu2_clock.setChecked(self.cfg["hw_gpu2_clock"])
        self.chk_vram2_clock.setChecked(self.cfg["hw_vram2_clock"])
        self.chk_gpu2_plus_label.setChecked(self.cfg["hw_gpu2_plus_label"])
        self.gpu2_plus_text_input.setText(self.cfg["hw_gpu2_plus_text"])
        self.chk_gpu2_custom.setChecked(self.cfg["hw_gpu2_custom"])
        self.gpu2_custom_input.setText(self.cfg["hw_gpu2_custom_name"])
        self.set_style_combo(self.gpu2_style_combo,
                             self.cfg.get("hw_gpu2_name_style", STYLE_NORMAL))
        idx = self.gpu2_mode_combo.findData(self.cfg["hw_gpu2_mode"])
        self.gpu2_mode_combo.blockSignals(True)
        self.gpu2_mode_combo.setCurrentIndex(max(0, idx))
        self.gpu2_mode_combo.blockSignals(False)
        # the two card dropdowns, and the selection handed to the backend.
        # After the checkboxes above, because it reads hw_gpu2 to decide
        # whether a second card is polled at all.
        self._fill_gpu_combos()
        self._fill_cpu_temp_combo()
        self.chk_vram_used.setChecked(self.cfg["hw_vram_used"])
        self.chk_vram_pct.setChecked(self.cfg["hw_vram_pct"])
        self.chk_gpu_hotspot.setChecked(self.cfg["hw_gpu_hotspot"])
        self.chk_vram_temp.setChecked(self.cfg["hw_vram_temp"])
        self.chk_gpu_fan.setChecked(self.cfg["hw_gpu_fan"])
        self.chk_gpu_clock.setChecked(self.cfg["hw_gpu_clock"])
        self.chk_vram_clock.setChecked(self.cfg["hw_vram_clock"])
        self.chk_gpu_plus_label.setChecked(self.cfg["hw_gpu_plus_label"])
        self.gpu_plus_text_input.setText(self.cfg["hw_gpu_plus_text"])
        self.chk_net_down.setChecked(self.cfg["hw_net_down"])
        self.chk_net_up.setChecked(self.cfg["hw_net_up"])
        self._fill_net_combo(None)
        self._apply_net_selection()
        self.chk_ram_used.setChecked(self.cfg["hw_ram_used"])
        self.chk_ram_pct.setChecked(self.cfg["hw_ram_pct"])
        self.ram_type_input.setText(self.cfg["hw_ram_type"])
        self.ram_mode_combo.blockSignals(True)
        self.ram_mode_combo.setCurrentIndex(max(
            0, self.ram_mode_combo.findData(self.cfg["hw_ram_type_mode"])))
        self.ram_mode_combo.blockSignals(False)
        self.chk_cpu_usage.setChecked(self.cfg["hw_cpu_usage"])
        self.chk_cpu_name.setChecked(self.cfg["hw_cpu_name"])
        self.chk_cpu_custom.setChecked(self.cfg["hw_cpu_custom"])
        self.cpu_custom_input.setText(self.cfg["hw_cpu_custom_name"])
        self.chk_cpu_temp.setChecked(self.cfg["hw_cpu_temp"])
        self.chk_cpu_power.setChecked(self.cfg["hw_cpu_power"])
        self.hw_poll_spin.setValue(self.cfg["hw_poll_sec"])
        # after every checkbox above has its stored value: setChecked()
        # fires nothing when the value already matches, so the greying
        # cannot be left to the toggled handlers alone
        self._sync_hw_dependents()
        # blockSignals, not the _block_updating flag: on_afk_detect_toggled
        # can open a dialog asking to switch the OSC input on, and a
        # question box during startup is not a thing anyone asked for.
        self.toggle_afk_detect.blockSignals(True)
        self.toggle_afk_detect.setChecked(bool(self.cfg.get("afk_detect")))
        self.toggle_afk_detect.blockSignals(False)
        self.toggle_afk_manual.blockSignals(True)
        self.toggle_afk_manual.setChecked(bool(self.cfg.get("afk_manual")))
        self.toggle_afk_manual.blockSignals(False)
        self.chk_afk_solo.setChecked(bool(self.cfg.get("afk_solo", True)))
        self.chk_afk_timer.setChecked(bool(self.cfg.get("afk_timer")))
        self.afk_timer_edit.setText(str(self.cfg.get("afk_timer_text", "")))
        self.afk_text_edit.setText(afk_text(self.cfg))
        self.afk_param_edit.setText(str(self.cfg.get("afk_param", "")))
        self.set_style_combo(self.afk_style_combo,
                             self.cfg.get("afk_style", STYLE_NORMAL))
        active = set(self.cfg.get("media_lyrics_sources") or [])
        for sid, box in self.lyrics_src_checks.items():
            box.blockSignals(True)
            box.setChecked(sid in active)
            box.blockSignals(False)
        self._sync_lyrics_sources()
        self._sync_afk_dependents()
        self.update_afk_status()
        self._afk_state = self.afk_active()
        self.toggle_send.setChecked(self.cfg["send_to_vrchat"])
        self.interval_spin.setValue(self.cfg["interval_sec"])
        self.toggle_instant.blockSignals(True)
        self.toggle_instant.setChecked(
            bool(self.cfg.get("osc_instant_send", True)))
        self.toggle_instant.blockSignals(False)
        self.notify_combo.blockSignals(True)
        nidx = self.notify_combo.findData(
            self.cfg.get("chatbox_notify", NOTIFY_NEVER))
        self.notify_combo.setCurrentIndex(max(nidx, 0))
        self.notify_combo.blockSignals(False)
        self.notify_out_combo.blockSignals(True)
        oidx = self.notify_out_combo.findData(
            self.cfg.get("chatbox_notify_output", NOTIFY_OUT_VRCHAT))
        self.notify_out_combo.setCurrentIndex(max(oidx, 0))
        self.notify_out_combo.blockSignals(False)
        self.toggle_notify_param.blockSignals(True)
        self.toggle_notify_param.setChecked(
            bool(self.cfg.get("chatbox_notify_param_on", False)))
        self.toggle_notify_param.blockSignals(False)
        self.notify_param_input.blockSignals(True)
        self.notify_param_input.setText(
            self.cfg.get("chatbox_notify_param", ""))
        self.notify_param_input.blockSignals(False)
        self.notify_file_input.blockSignals(True)
        self.notify_file_input.setText(self.cfg.get("chatbox_notify_file", ""))
        self.notify_file_input.blockSignals(False)
        self._sync_notify_ui()
        self.toggle_clear_empty.blockSignals(True)
        self.toggle_clear_empty.setChecked(
            bool(self.cfg.get("clear_when_empty", False)))
        self.toggle_clear_empty.blockSignals(False)
        self.toggle_plugin_limits.blockSignals(True)
        self.toggle_plugin_limits.setChecked(
            bool(self.cfg.get("plugin_enforce_limits", True)))
        self.toggle_plugin_limits.blockSignals(False)
        self.toggle_slim.setChecked(self.cfg["slim_chatbox"])
        self.toggle_oscquery.blockSignals(True)
        self.toggle_oscquery.setChecked(
            bool(self.cfg.get("oscquery_enabled", True)) and HAS_ZEROCONF)
        self.toggle_oscquery.blockSignals(False)
        self.ip_input.setText(self.cfg["osc_ip"])
        self.port_input.setValue(self.cfg["osc_port"])
        self.toggle_debug.setChecked(self.cfg["debug"])
        self.update_preview()
        self._block_updating = False

    # ------------------------------------------------------------- AFK
    def afk_param_value(self):
        """The raw AFK parameter, or None when none has arrived.

        None is deliberately distinct from False: "VRChat has not told
        us anything" and "VRChat says you are here" look identical in
        the chatbox but need completely different help text, and this is
        the only place that can still tell them apart.
        """
        listener = getattr(self, "osc_in", None)
        if listener is None or not listener.running:
            return None
        return listener.get(afk_param_name(self.cfg))

    def afk_detected(self):
        """True when Detect AFK is on AND the parameter says away."""
        if not self.cfg.get("afk_detect"):
            return False
        return is_afk_value(self.afk_param_value())

    def afk_active(self):
        """The one answer the rest of the app asks for.

        The manual switch is checked first and short-circuits, so
        "I'm AFK" works with the OSC input off, with VRChat closed, and
        while Detect AFK disagrees.
        """
        return bool(self.cfg.get("afk_manual")) or self.afk_detected()

    def afk_seconds(self):
        """How long the current away stretch has been running.

        The start time is set here when it is missing rather than only
        by the poller, so a payload built the instant the switch is
        flipped already has a starting point. Nothing depends on the
        exact moment - the timer counts in minutes - but a number that
        silently restarts at zero every frame would.
        """
        if not self.afk_active():
            self._afk_since = None
            return 0.0
        if self._afk_since is None:
            self._afk_since = time.time()
        return max(0.0, time.time() - self._afk_since)

    def afk_line(self):
        """The AFK text, or "" when not away.

        Each line goes through _render_status() on its own, so a
        placeholder ({realtime}, a plugin value) works inside it and the
        small-letter styles apply the same way they do to a status text.

        Nothing is drawn around it. VRChat's chatbox font is
        proportional, so box characters render as loose segments rather
        than as a frame - framing is the Custom Box card's job, and
        build_payload runs the payload through it like any other.
        """
        if not self.afk_active():
            return ""
        style = self.cfg.get("afk_style", STYLE_NORMAL)
        time_text = format_afk_time(self.afk_seconds())
        lines = [self._render_status(line, style)
                 for line in afk_body(self.cfg, time_text)]
        return "\n".join(line for line in lines if line.strip())

    def afk_holds_the_chatbox(self):
        """True while the AFK line IS the whole payload.

        The two rotation timers ask before their instant send. A status
        text or an AIO string switching behind the AFK line changes
        nothing VRChat can see, so sending it would put the identical
        message on the wire again - and every one of those spends part
        of the chatbox rate limit that the "I'm back" message needs.
        The rotation itself keeps running, so coming back continues
        where it left off instead of restarting.
        """
        return self.afk_active() and bool(self.cfg.get("afk_solo", True))

    def poll_afk(self):
        """One second of Detect AFK.

        Only reacts to a *change*: sending the same AFK text again every
        second would spend VRChat's whole chatbox budget on a message
        that is already on screen.
        """
        state = self.afk_active()
        if state == self._afk_state:
            return
        self._afk_state = state
        if not state:
            self._afk_since = None
        else:
            self.notify_next_send()     # just went AFK
        self.log(f"AFK: detected as {'away' if state else 'back'}")
        self.afk_changed()

    # ------------------------------------------- notification sound
    #: VRChat drops a chatbox message after roughly this long without a
    #: new one - after that the next message "appears" again
    CHATBOX_SHOWN_SEC = 30

    def notify_next_send(self):
        """A translation arrived / AFK started: the next chatbox message
        may play the sound ("Only on translations / AFK")."""
        self._notify_next = True

    def chatbox_notify_flag(self):
        """Third argument of /chatbox/input - VRChat's notification
        sound. Called once per real send; consumes a pending event.
        With "OSC-DreamChatbox" / "Both" the app plays its own sound
        here as well."""
        mode = self.cfg.get("chatbox_notify", NOTIFY_NEVER)
        pending, self._notify_next = getattr(self, "_notify_next", False), False
        if mode == NOTIFY_APPEAR:
            last = getattr(self, "_chatbox_last_send", 0.0)
            ring = (not getattr(self, "_chatbox_on_screen", False)
                    or time.time() - last > self.CHATBOX_SHOWN_SEC)
        elif mode == NOTIFY_EVENTS:
            ring = bool(pending)
        else:
            ring = False
        if not ring:
            return False
        out = self.cfg.get("chatbox_notify_output", NOTIFY_OUT_VRCHAT)
        if out in (NOTIFY_OUT_APP, NOTIFY_OUT_BOTH):
            from core import notifysound
            notifysound.play(self.cfg.get("chatbox_notify_file", ""),
                             log=self.log)
        if out in (NOTIFY_OUT_VRCHAT, NOTIFY_OUT_BOTH):
            self.pulse_notify_param()
            return True
        return False

    def pulse_notify_param(self):
        """The custom avatar parameter: true now, false a second later,
        so the avatar's own sound fires once per notification."""
        if not self.cfg.get("chatbox_notify_param_on"):
            return
        name = (self.cfg.get("chatbox_notify_param") or "").strip() \
            or DEFAULT_NOTIFY_PARAM
        self.send_avatar_parameter(name, True)
        QTimer.singleShot(1000, lambda n=name:
                          self.send_avatar_parameter(n, False))

    def chatbox_sent(self, empty=False):
        self._chatbox_on_screen = not empty
        self._chatbox_last_send = time.time()

    def afk_changed(self):
        """Repaints the preview and gets the new text to VRChat.

        request_send() rather than send_now(): going AFK is exactly the
        kind of change instant send exists for, and it still has to
        queue behind the rate limit like everything else.
        """
        state = self.afk_active()
        if not state:
            self._afk_since = None
        elif not self._afk_state:
            self.notify_next_send()     # just went AFK
        self._afk_state = state
        self.update_afk_status()
        self.update_preview()
        self.request_send()

    def anything_to_send(self):
        status_on = self.cfg["status_active"] and bool(self.current_status_text())
        media_on = self.cfg["media_active"] and self.media_info is not None
        return status_on or media_on

    def update_timers(self):
        # media poll timer
        if self.cfg["media_active"]:
            self.media_timer.start(self.cfg["media_poll_sec"] * 1000)
        else:
            self.media_timer.stop()
        # hardware poll timer
        if self.cfg["hw_active"]:
            self.hw_timer.start(self.cfg["hw_poll_sec"] * 1000)
        else:
            self.hw_timer.stop()
        # status text rotation
        active_texts = [t for t in
                        self.cfg["status_texts"][:self.cfg["status_count"]]
                        if t.strip()]
        # also runs for {text_tX}: another template with 2+ texts rotates
        # on this clock even when the active one has a single text
        if ((self.cfg["status_active"] and self.cfg["status_count"] > 1
                and len(active_texts) > 1)
                or self.other_templates_rotate()):
            self.rotate_timer.start(self.cfg["status_cycle_sec"] * 1000)
        else:
            self.rotate_timer.stop()
            self.status_index = 0
        # a text switch waiting to be sent - see advance_status()
        self.pending_status_index = None
        # AIO string rotation (only when AIO active, rotation enabled
        # and more than one non-empty string exists). The interval comes
        # from the string on screen, not from the shared value - see
        # AppsPageMixin.aio_interval_ms().
        # Whether this timer runs is decided HERE and nowhere else. It
        # used to be switched off again in the "not Advanced mode" branch
        # below, which is every Normal mode session: the timer was
        # started one line up and stopped one line down, so Normal mode
        # never left AIO 1 while Advanced mode rotated fine.
        if (self.cfg["aio_active"] and self.cfg["aio_rotate"]
                and len(self._aio_active_templates()) > 1):
            self.aio_timer.start(self.aio_interval_ms())
        else:
            self.aio_timer.stop()
            if not self.cfg["aio_active"]:
                # Only All in one being off starts the rotation over. A
                # manual jump (the Change AIO block) has to survive an
                # unrelated setting being touched.
                self.aio_index = 0
        # Advanced mode ticks once a second regardless of the send
        # interval. A Timer block set to 2 seconds should fire after 2
        # seconds, not "at the next send" - with the default 5 second
        # interval that was a 2 second timer behaving like a 5 second
        # one, which reads as the block being broken.
        self.graph_timer.stop()
        if self.cfg["aio_active"] and self.cfg.get("aio_mode") == "advanced":
            self.graph_timer.start(1000)
        # AFK detection. One dict lookup a second, and only while the
        # switch that needs it is on - the manual one changes state by
        # being clicked and tells us itself.
        if self.cfg.get("afk_detect"):
            self.afk_timer.start(1000)
        else:
            self.afk_timer.stop()
        # Custom Box clock (started only when it can change anything)
        self._update_box_timer()
        # send timer
        if self.cfg["send_to_vrchat"]:
            self.send_timer.start(self.cfg["interval_sec"] * 1000)
        else:
            self.send_timer.stop()

    def build_payload(self, commit=False):
        """Combines all active apps in the order of the cards (drag to change).
        If All in one is active, only the AIO string is sent instead."""
        # one snapshot per frame: every plugin hook runs exactly once, no
        # matter how many templates ask for its values below
        # Block apps reaches the plugins from here rather than from the
        # toggle, because it has to hold for every frame the block is on -
        # including plugins installed while it was already active.
        self.plugins.set_blocked(self.blocked_plugin_ids())
        if commit:
            # every canvas gets to act, not just the one on rotation - a
            # graph that only presses a hotkey has no Chatbox Output and
            # would never be "current"
            self.run_graph_automation()
        # a parked chat message that outlived its hold time goes now, so
        # the expiry needs no timer of its own
        if self.chat_text_expired():
            self.clear_chat_text(quiet=True)
        if self.twoway_text_expired():
            self.clear_twoway_text()
        self.plugins.invalidate()
        # plugin lines grouped by the app they are anchored above; each
        # group is already in the order set on the Plugins page
        anchored = self.plugins.lines_by_anchor()
        # the Chat card's own line, when "Send as: Line" parked one
        chat_anchor, chat_lines = self.chat_payload_lines()
        # Two-way "Send as: Line" joins the same position, after it
        tw_anchor, tw_lines = self.twoway_payload_lines()
        if tw_lines:
            if tw_anchor == chat_anchor:
                chat_lines = list(chat_lines) + tw_lines
            else:
                anchored[tw_anchor] = (list(anchored.get(tw_anchor, []))
                                       + tw_lines)
        if chat_lines:
            anchored[chat_anchor] = (list(anchored.get(chat_anchor, []))
                                     + chat_lines)
        # AFK, decided AFTER the automation above ran: a canvas that
        # presses a hotkey or starts a program has nothing to do with
        # whether you are at the desk, so being away must not stop it.
        # Only the text is taken over.
        afk = self.afk_line()
        if afk and self.cfg.get("afk_solo", True):
            # the whole point of the switch: while you are gone the
            # chatbox says one thing, not one thing plus a song plus
            # your GPU temperature
            # through the Custom Box like any other payload: it adds a
            # top and a bottom line only when that card is switched on,
            # which is exactly where a frame around the AFK text should
            # come from
            return self.plugins.filter_text(
                "\n".join(self._apply_custom_box(afk.split("\n"))))
        if self.cfg["aio_active"]:
            # All in one is one block at the very bottom, so every plugin
            # line goes above it - anchors have nothing else to sit on here
            lines = self.plugins.render_lines()
            lines.extend(chat_lines)
            lines.extend(self.build_aio_lines(commit=commit))
            if afk:
                lines[0:0] = afk.split("\n")
            return self.plugins.filter_text(
                "\n".join(self._apply_custom_box(lines)))
        lines = []
        if afk:
            lines.extend(afk.split("\n"))
        for key in self.cfg["app_order"]:
            lines.extend(anchored.get(key, []))    # anchored ABOVE this app
            if key == "status" and self.cfg["status_active"]:
                cur = self._render_status(self.current_status_text(),
                                          self.current_status_style())
                if cur:
                    lines.append(cur)
            elif key == "media" and self.cfg["media_active"]:
                lines.extend(self.build_media_lines())
            elif key == "hardware" and self.cfg["hw_active"]:
                lines.extend(self.build_hw_lines())
        # "Above All in one" with AIO off means: after everything else
        lines.extend(anchored.get("aio", []))
        return self.plugins.filter_text(
            "\n".join(self._apply_custom_box(lines)))

    def chat_payload_lines(self):
        """(anchor, lines) for the parked chat message.

        Only the Line mode produces a line; Variables mode parks the same
        text but deliberately contributes nothing here, because the whole
        point of it is that a template decides where the text goes.
        """
        if self.cfg.get("stt_send_mode") != CHAT_MODE_LINE:
            return DEFAULT_ANCHOR, []
        text = (self.chat_text_output or "").strip()
        anchor = self.cfg.get("chat_anchor", DEFAULT_ANCHOR)
        if anchor not in ANCHORS:
            anchor = DEFAULT_ANCHOR
        if not text:
            return anchor, []
        return anchor, text.split("\n")

    def sending_live(self):
        """True when a payload would actually reach VRChat right now.

        This used to read a key called "send_active", which has not
        existed in the config since the toggle was renamed to
        "send_to_vrchat" - so it was False for everybody, always.
        Every instant send behind it (a rotated text, a switched
        template) silently did nothing and VRChat only caught up on the
        next interval tick, up to `interval_sec` later. That is exactly
        the "VRChat doesn't get the updates as fast as the app does"
        report from Discord.
        """
        return bool(self.cfg.get("send_to_vrchat")
                    and self.osc_client is not None
                    and not self.stt_recording
                    and time.time() >= self.manual_pause_until)

    def _osc_send_delay(self, now=None):
        """Seconds to wait before the next chatbox message may go out.
        0.0 means "right now".

        VRChat allows about 5 chatbox messages inside a 5 second window;
        going over that earns a ~30 second cooldown during which nothing
        is displayed at all. So a burst is not merely wasteful, it makes
        the chatbox go blank - much worse than being a second late.

        Two rules, whichever is stricter wins:
          * a minimum gap between two consecutive sends, and
          * at most OSC_RATE_MAX_SENDS inside the rolling window.
        """
        now = time.time() if now is None else now
        # drop everything that fell out of the window
        self._send_times = [t for t in self._send_times
                            if now - t < OSC_RATE_WINDOW_SEC]
        delay = 0.0
        if self._send_times:
            gap = OSC_MIN_SEND_GAP_SEC - (now - self._send_times[-1])
            delay = max(delay, gap)
        if len(self._send_times) >= OSC_RATE_MAX_SENDS:
            # wait until the oldest send leaves the window
            oldest = self._send_times[-OSC_RATE_MAX_SENDS]
            delay = max(delay, OSC_RATE_WINDOW_SEC - (now - oldest))
        return max(0.0, delay)

    def request_send(self):
        """Asks for the current payload to reach VRChat as soon as the
        rate limit allows.

        Called whenever the text may have changed. Repeat calls inside
        the waiting period COALESCE into the single pending send instead
        of queueing up, so typing in a status field costs one message,
        not one per keystroke.
        """
        if not self.cfg.get("osc_instant_send", True):
            return
        if not self.sending_live():
            return
        delay = self._osc_send_delay()
        if delay <= 0:
            self.send_after_change()
        elif not self.pending_send_timer.isActive():
            self.pending_send_timer.start(int(delay * 1000) + 20)

    def send_after_change(self):
        """Sends immediately because the text changed, and restarts the
        send timer from now.

        Restarting matters: otherwise a scheduled tick can land a fraction
        of a second later and send the very same payload twice, which
        counts against VRChat's chatbox rate limit for nothing.
        """
        if not self.sending_live():
            return
        self.send_now()
        if self.send_timer.isActive():
            self.send_timer.start(self.cfg["interval_sec"] * 1000)

    def tick_graph(self):
        """One second of Advanced mode.

        Runs the blocks that act, then sends only when the message
        actually changed. Sending on every tick would spend the whole
        VRChat rate limit on repeats of the same text; sending on none
        of them would leave a Timer waiting for the ordinary send
        interval to notice it.

        The automation keeps running with SendToVRChat off - a canvas
        that presses a hotkey or starts a program is not about the
        chatbox - but nothing goes on the wire in that state.
        """
        if not (self.cfg.get("aio_active")
                and self.cfg.get("aio_mode") == "advanced"):
            return
        if self.stt_recording or time.time() < self.manual_pause_until:
            return
        before = self.current_aio_index()
        self.run_graph_automation()
        text = self.build_payload()
        changed = (bool(text)
                   and text != getattr(self, "_last_graph_text", None)) \
            or self.current_aio_index() != before
        # v1.6.3: the canvas went empty - let send_now() clear the
        # chatbox now rather than at the next interval tick
        if not text and self.cfg.get("clear_when_empty") \
                and getattr(self, "_auto_text_on_screen", False):
            changed = True
        if changed:
            self._last_graph_text = text
        if changed and self.cfg.get("send_to_vrchat"):
            self.send_now()
        else:
            self.update_preview()

    def send_now(self):
        # The one gate every automatic chatbox message has to pass. It
        # used to live only in sending_live(), which the interval timer
        # and the instant sends consult - but Advanced mode's one second
        # tick and the Button block call send_now() directly. So with
        # SendToVRChat off, the chatbox was cleared and a canvas with
        # anything moving in it (a clock, a hardware value, a Timer) put
        # the text straight back a second later.
        # Typed messages are deliberately NOT affected: send_manual_text()
        # is a manual action and has its own path.
        if not self.cfg.get("send_to_vrchat"):
            return
        if getattr(self, "_warmup", None):
            return  # first values still on their way - see _begin_warmup
        if self.stt_recording:
            return  # speech to text is recording - sending is blocked
        if time.time() < self.manual_pause_until:
            return  # a manual textbox message is currently shown
        delay = self._osc_send_delay()
        if delay > 0:
            # too soon for VRChat - postpone instead of dropping, so the
            # text still arrives, just at the earliest legal moment
            if not self.pending_send_timer.isActive():
                self.pending_send_timer.start(int(delay * 1000) + 20)
            return
        # take over a pending text switch, so what we send is exactly what
        # the preview shows afterwards
        self.commit_status()
        # the ONE place the graph is allowed to act: a real send, not a
        # preview repaint (see AppsPageMixin.run_graph_automation)
        text = self.build_payload(commit=True)
        if not text and self.osc_client is not None \
                and self.cfg.get("clear_when_empty") \
                and getattr(self, "_auto_text_on_screen", False):
            # v1.6.3: nothing left to show - empty the chatbox once
            # instead of VRChat holding the old text ~30 s. Only ever
            # our own automatic text: a typed message sets the flag off.
            self.clear_chatbox()
            self._render_preview(text)
            return
        if not text or self.osc_client is None:
            return
        # kept for the preview below: `text` gets cut for the slim suffix
        built = text
        if self.cfg["slim_chatbox"]:
            # the slim suffix ALWAYS stays at the end - if the text is too
            # long, the text itself gets trimmed instead of dropping the
            # suffix (otherwise the big box would suddenly come back)
            text = chat_cut(text, CHATBOX_LIMIT - len(SLIM_SUFFIX))
            payload = text + SLIM_SUFFIX
        else:
            payload = chat_cut(text, CHATBOX_LIMIT)
        try:
            # /chatbox/input  [text, send immediately (no keyboard),
            # notification sound - see chatbox_notify_flag()]
            self.osc_client.send_message(
                CHATBOX_INPUT, [payload, True, self.chatbox_notify_flag()])
            self.chatbox_sent()
            # only a send that actually went out counts against the limit
            self._send_times.append(time.time())
            self._last_sent_payload = payload
            self._auto_text_on_screen = True
            slim = " [+SLIM]" if payload != text else ""
            self.log(f"-> OSC {CHATBOX_INPUT} {text.count(chr(10)) + 1} line(s), "
                     f"{chat_len(payload)} chars{slim} "
                     # where it REALLY went: with OSCQuery that is
                     # VRChat's discovered port, not the fallback in cfg
                     f"to {getattr(self.osc_client, '_address', None) or self.cfg['osc_ip']}"
                     f":{getattr(self.osc_client, '_port', None) or self.cfg['osc_port']}"
                     f"\n{text}")
        except Exception as e:
            self.log(f"ERROR while sending: {e}")
        # the committed switch has to reach the preview as well, otherwise
        # the two drift apart in the other direction. The text was just
        # built - handing it over saves a second build_payload(), and
        # with it a second round of every plugin hook (see update_preview)
        self._render_preview(built)

    def update_preview(self):
        """Rebuilds the payload and shows it. Safe to connect to any
        signal - it takes no argument, so a signal's own value (a
        textChanged string, say) can never end up as the chatbox text."""
        self._render_preview(None)

    def _render_preview(self, text):
        """``text``: the payload send_now() has just built for this very
        moment, or None to build it here.

        Building is cheap for the app itself (~0.1 ms) but runs every
        plugin's on_tick()/get_values() - which is why a send no longer
        builds the same frame twice. A plugin doing something slow there
        used to pay for it on every copy."""
        paused = (time.time() < self.manual_pause_until
                  and bool(self.last_manual_text))
        if paused:
            text = self.last_manual_text
        elif text is None:
            text = self.build_payload()
        self.preview_label.setText(text if text else "[Status Text goes here]")
        # the card's own two-line preview follows the same values, so a
        # placeholder in a frame line is never stale next to the big one
        self.update_box_preview()
        # Same reasoning for the MediaPlay card: everything that can
        # change the song line ends up in update_preview(), so hooking
        # the media preview here means it can never be one edit behind
        # whatever the big preview is showing.
        self.update_media_preview()
        # Everything that changes the output ends up here, so this is the
        # one place that can notice "the app shows something VRChat does
        # not" - which was the whole complaint. Comparing against the
        # payload we last put on the wire also stops a feedback loop:
        # send_now() calls update_preview() again, and by then the two
        # match, so nothing is requested a second time.
        if not paused and text and not self._matches_last_sent(text):
            self.request_send()
        n = chat_len(text) + (len(SLIM_SUFFIX) if self.cfg["slim_chatbox"] else 0)
        if not text:
            self.char_count_lbl.setText("")
        elif n > CHATBOX_LIMIT:
            self.char_count_lbl.setText(f"⚠ {n}/{CHATBOX_LIMIT} – too long, will be cut!")
            self._set_count_style("color: #d9884a; font-size: 12px;")
        else:
            self.char_count_lbl.setText(f"{n}/{CHATBOX_LIMIT}")
            self._set_count_style("")

    def _set_count_style(self, style):
        """setStyleSheet re-polishes the widget and repaints it whether
        or not anything changed, and this runs on every preview update -
        which is every keystroke in the status field. Only two styles
        ever apply here, so remembering the last one turns almost all of
        those calls into a comparison."""
        if getattr(self, "_count_style", None) == style:
            return
        self._count_style = style
        self.char_count_lbl.setStyleSheet(style)

    def _matches_last_sent(self, text):
        """True when `text` is what VRChat is already showing. The stored
        payload carries the slim suffix and the length cut, so the
        comparison has to go through the same treatment."""
        if self._last_sent_payload is None:
            return False
        if self.cfg["slim_chatbox"]:
            payload = chat_cut(
                text, CHATBOX_LIMIT - len(SLIM_SUFFIX)) + SLIM_SUFFIX
        else:
            payload = chat_cut(text, CHATBOX_LIMIT)
        return payload == self._last_sent_payload

    def _fmt_media_time(self, seconds):
        """Media time formatting following the "Time with seconds"
        toggle: ON -> m:ss / h:mm:ss (3:27), OFF -> h:mm (0:03,
        the old behaviour). Used by the time line AND the {time}
        {time_status} {time_end} {position} {length} placeholders."""
        text = (fmt_time(seconds) if self.cfg.get("media_time_seconds", True)
                else fmt_time_hm(seconds))
        # small-letter digits, if the user picked them: one choke point
        # for the time line, the merged songbar line and the {time}
        # {position} {length} placeholders alike. digits_only keeps the
        # ':' and '/' at normal size, which is what makes it readable.
        return apply_style(text, self.cfg.get("media_time_style",
                                              STYLE_NORMAL),
                           digits_only=True)

    def log(self, msg):
        # safe to call from ANY thread: print is thread-safe and the
        # signal emit is queued into the GUI thread when needed
        print(msg)
        applog.add(msg)
        self._log_signal.emit(str(msg))

    def _log_gui(self, msg):
        # runs in the GUI thread only (signal/slot)
        if self.debug_console is not None:
            self.debug_console.log(msg)

    def _tray_wants(self, key):
        """True if the tray icon exists (window mode only) and the
        switch `key` from ui/tray.py is on."""
        tray = getattr(self, "tray", None)
        return tray is not None and tray.enabled(key)

    def changeEvent(self, ev):
        super().changeEvent(ev)
        if (ev is not None
                and ev.type() == QEvent.Type.WindowStateChange
                and self.isMinimized()
                and self._tray_wants("minimize_to_tray")):
            QTimer.singleShot(0, self.tray.hide_to_tray)

    def quit_app(self):
        """Really quit, even with "close to tray" on: runs the whole
        closeEvent tidy-up. The caller ends the event loop."""
        self._quitting = True
        if self.isVisible():
            self.close()
        else:
            from PyQt6.QtGui import QCloseEvent
            self.closeEvent(QCloseEvent())

    def closeEvent(self, ev):
        if (ev is not None and not getattr(self, "_quitting", False)
                and self._tray_wants("close_to_tray")):
            ev.ignore()
            self.tray.hide_to_tray()
            return
        if getattr(self, "_closed_done", False):
            super().closeEvent(ev)
            return
        self._closed_done = True
        tray = getattr(self, "tray", None)
        if tray is not None:
            tray.icon.hide()
        # ORDER MATTERS. The config used to be written last, AFTER
        # libre_server.stop_sync(), which waits for a process to die and
        # can take several seconds. Anything that went wrong in there -
        # or an impatient user killing the seemingly frozen window - cost
        # the settings of the whole session. So: persist first, tidy up
        # afterwards.
        self._save_timer.stop()
        try:
            self._write_config()
        except Exception as e:      # noqa: BLE001
            print(f"closeEvent: config could not be written: {e}")
        # Options -> Profiles -> "Save the active profile when the app
        # closes" (on by default). Before plugins.shutdown() below, so
        # the plugin state is still there to read.
        self.save_profile_on_exit()

        # Each step is isolated: one failing teardown must not skip the
        # ones after it, or we leak a server / leave text in the chatbox.
        for name, step in (
                ("clear_chatbox", self.clear_chatbox),
                ("plugins.shutdown", self.plugins.shutdown),
                # shutdown(), not stop(): stop() only sets a flag and the
                # thread that acts on it dies with the process, which
                # would leave the microphone helper running for a window
                # that is already gone (core/mic_host.py)
                ("stt.shutdown", self.stt.shutdown),
                # the Two-way listener has a helper process of its own
                ("stt_twoway.shutdown", self.stt_twoway.shutdown),
                ("twoway_test.stop", self.twoway_test.stop),
                # puts every moved program back on its real output
                ("twoway_router.shutdown", self.twoway_router.shutdown),
                # same reason: a level helper that outlives the window
                # keeps the microphone busy for a process nobody can see
                ("mic_test.stop", self.mic_test.stop),
                # slowest one last - by now everything else is done and
                # the config is safely on disk
                ("libre_server.stop_sync", self.libre_server.stop_sync),
                ("oscq.stop", self.oscq.stop),
                # ends the long-running nvidia-smi (Linux backend only)
                ("hw.close", getattr(self.hw, "close", lambda: None)),
                ("debug_console.close", self.debug_console.close)):
            try:
                step()
            except Exception as e:  # noqa: BLE001
                print(f"closeEvent: {name} failed: {e}")
        super().closeEvent(ev)
