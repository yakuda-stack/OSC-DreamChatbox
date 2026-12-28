<div align="center">

<img src="assets/icon.png" width="110" alt="OSC-DreamChatbox"/>

# 🌙 OSC-DreamChatbox

**A clean, native VRChat OSC chatbox companion for Linux and Windows.**

*Born as the native Linux alternative to [MagicChatbox](https://github.com/BoiHanny/vrcosc-magicchatbox) (VRCOSC) — now at home on both.*

[![License: GPL--3.0--or--later](https://img.shields.io/badge/License-GPL--3.0--or--later-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows-green.svg)]()
[![Python](https://img.shields.io/badge/Python-3.12%2B-yellow.svg)]()
[![AUR](https://img.shields.io/badge/AUR-osc--dreamchatbox-1793D1.svg)](https://aur.archlinux.org/packages/osc-dreamchatbox)
[![YouTube](https://img.shields.io/badge/YouTube-Watch-FF0000.svg)](https://www.youtube.com/watch?v=XJFplUvuGVs)
[![Discord](https://img.shields.io/badge/Discord-Join-5865F2.svg)](https://discord.gg/ShNKvvZu74)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Support-FF5E5B.svg)](https://ko-fi.com/yakuda_)

![OSC-DreamChatbox main window](assets/p8.png)

</div>

---

## 🎬 Video

A full walkthrough of the app — every page, every card, in one go:

<div align="center">

<a href="https://www.youtube.com/watch?v=XJFplUvuGVs">
  <img src="https://img.youtube.com/vi/XJFplUvuGVs/maxresdefault.jpg" width="720" alt="OSC-DreamChatbox video walkthrough"/>
</a>

**▶ [Watch on YouTube](https://www.youtube.com/watch?v=XJFplUvuGVs)**

</div>

---

## ✨ In short

Status rotation, now-playing, hardware stats, speech-to-text, live translation, a node canvas, plugins and the slim-chatbox trick — one PyQt6 app that talks to the system services each platform actually has.

| | |
|---|---|
| 📝 **Personal Status** | 10 templates × 100 texts, rotating, with icon picker |
| 🎵 **MediaPlay** | Spotify / YT Music / VLC / browser — title, time, songbar, synced lyrics |
| 🖥️ **Hardware** | GPU / CPU / RAM / VRAM, temps, watts, fan, clocks, network, FPS |
| 🧩 **All in one** | Merge everything into one master string, 10 layouts |
| 🕸️ **Advanced mode** | A node canvas that builds the line visually — 38 blocks |
| 🖼️ **Custom Box** | A frame around the chatbox, 12 templates + custom |
| 💬 **Textbox & STT** | Type or speak, live translation into 13 languages |
| 🧩 **Plugins** | Own page with store, install from GitHub in one click |
| 🎨 **Themes** | 8 themes, full recolouring, background images |
| 📡 **OSCQuery** | Native, dynamic port, VRChat auto-discovery |
| ⌨️ **Terminal mode** | Run without a window — less than half the RAM |

---


## 📑 Contents

- [Installation](#-installation)
- [Apps — Personal Status](#-personal-status)
- [AFK](#-afk)
- [MediaPlay](#-mediaplay)
- [Hardware](#️-hardware)
- [All in one (AIO)](#-all-in-one-aio)
- [Advanced mode — the node canvas](#️-advanced-mode--the-node-canvas)
- [Custom Box](#️-custom-box)
- [Textbox, Speech to Text & translation](#-textbox-speech-to-text--translation)
- [Plugins](#-plugins)
- [Options — OSCQuery, slim chatbox, OSC target](#-options--oscquery-slim-chatbox-osc-target)
- [Terminal mode](#️-terminal-mode)
- [Themes & customization](#-themes--customization)
- [Platform support](#-platform-support)
- [Optional features](#optional-features)
- [Project structure](#-project-structure)
- [Important](#️-important)
- [Privacy & Security](#-privacy--security)
- [Legal & credits](#legal--credits)

---

## 🚀 Installation

<details open>
<summary><b>🐧 Linux</b></summary>

**Arch Linux / CachyOS (AUR) — recommended**

```bash
yay -S osc-dreamchatbox      # or: paru -S osc-dreamchatbox
```

**One-line install (any distro)**

```bash
curl -sL https://raw.githubusercontent.com/yakuda-stack/OSC-DreamChatbox/main/install.sh | bash
```

Then launch **OSC DreamChatbox** from your app menu or run `osc-dreamchatbox`.

**AppImage (any distro)**

Grab `OSC-DreamChatbox-<version>-x86_64.AppImage` from the **[releases page](https://github.com/yakuda-stack/OSC-DreamChatbox/releases)**, `chmod +x` it, run it. It carries **update information (zsync)**: AppImageUpdate, AppImageLauncher, Gear Lever, AM or AppManager update it by downloading **only the changed parts** — often just a few MB instead of the full ~150 MB. **Brings its own Python** (since v1.6.3) and the Qt libraries that are often missing (`libxcb-cursor0`), so it runs on Ubuntu 22.04 / Mint 21 and newer without installing anything.

<details>
<summary>Without an AUR helper (plain <code>makepkg</code>)</summary>

```bash
git clone https://aur.archlinux.org/osc-dreamchatbox.git
cd osc-dreamchatbox
makepkg -si
```
</details>

<details>
<summary>Manual (any distro)</summary>

```bash
git clone https://github.com/yakuda-stack/OSC-DreamChatbox.git
cd OSC-DreamChatbox
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/python osc_dreamchatbox.py
```
</details>

</details>

<details open>
<summary><b>🪟 Windows 10 / 11</b></summary>

**Installer (recommended)**

Grab `OSC-DreamChatbox-<version>-setup.exe` from the **[releases page](https://github.com/yakuda-stack/OSC-DreamChatbox/releases)** and run it. It installs per user, so there is no UAC prompt.

Your config lives in `%APPDATA%\OSC-DreamChatbox` and **survives an uninstall** — settings, plugins and themes are still there after a reinstall.

🛠️ Want to build the `.exe` yourself? → **[INSTALL.md](INSTALL.md)**

<details>
<summary>From source</summary>

```powershell
git clone https://github.com/yakuda-stack/OSC-DreamChatbox.git
cd OSC-DreamChatbox
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements-windows.txt
python osc_dreamchatbox.py
```

If PowerShell blocks the activation:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
</details>

<details>
<summary>Build the .exe yourself</summary>

Step-by-step guide (English / Deutsch): **[INSTALL.md](INSTALL.md)**

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\packaging\windows\make-release.ps1
```

Full details, including the `MSVCP140.dll` trap, in **[packaging/windows/README-BUILD.md](packaging/windows/README-BUILD.md)**.
</details>

</details>

> **Don't forget:** OSC has to be on in VRChat — Action Menu (radial) → **Options → OSC → Enabled**.

---

## 📝 Personal Status

Rotating one-liners about you — the card everyone starts with.

![Personal Status](assets/p6.png)

<details>
<summary><b>Details</b></summary>

- **10 switchable text templates**, each with its own set of up to **100 texts** (20 before v1.5.9) — exclusive toggles, enabling one switches the others off
- Adjustable change interval (10 s minimum); texts are pushed to VRChat the moment they change
- **Random order** (default) picks any text but the one currently up; turn it off and the texts run top to bottom and start over. Empty fields are skipped either way
- Per text a **size style**: Normal · Superscript ᴴᴬᴸᴸᴼ · Subscript ₕₐₗₗₒ · Tiny ʰᵃˡˡᵒ — same character count, less height, and more fits on a line
- Text fields fold in/out so the card stays compact
- Built-in **icon picker** (🔥 🎵 🎮 🏳️‍🌈 🇩🇪 …) for every text field — searchable in German and English
- At the bottom: **Customize AFK text** — the three texts and the timer of the [AFK](#-afk) feature live here, folded away so the sidebar stays short

</details>

---

## 💤 AFK

Two small switches at the **bottom of the Preview box** — they decide what the preview above them is showing, so they sit with it rather than in the column of app switches.

| Switch | What it does |
|---|---|
| **Detect** | Watches VRChat's own `AFK` avatar parameter — set when you take the headset off or leave the window alone — and swaps the chatbox over by itself. Swaps back the moment you are active again. |
| **I'm AFK** | No detection. The chatbox says you are away for exactly as long as the switch is on. Wins over Detect. |

Three switchable texts, the way the Personal Status templates are — each keeps its own, so trying one out never overwrites another. With the timer on:

```
💤 AFK / Away 💤          💤 AFK
for 12 min                BRB – briefly away
                          for 12 min
```

**No frame is drawn around it.** VRChat's chatbox font is proportional, so box-drawing characters (`╔═╗ ║`) do not line up there — they come out as loose segments floating around the words. If you want a frame, switch on the **Custom Box** card: it puts its top line above and its bottom line below, and it is built for exactly that.

<details>
<summary><b>Details</b></summary>

- **Detect needs the OSC input.** The `AFK` parameter only arrives while *Receive avatar parameters (OSC input)* is on (Options page) — that binds udp/9001, which is why it is opt-in. Turning Detect on **asks once** whether to switch it on; a *No* puts the switch back rather than leaving one that does nothing.
- Nothing is guessed from idle timers. VRChat has already decided, and it decides correctly in desktop mode too.
- Everything about the text lives under **Customize AFK text** at the bottom of the Personal Status card:
  - **Text 1 · 2 · 3** with icon picker and size style. **Placeholders work**, so `{realtime}` or a plugin value can sit in the line, and `\n` starts a new one. An empty slot falls back to its built-in text.
  - **Show how long** adds `{afk_time}` on its own line — `for 12 min`, `for 1 h 05 min`. It counts in **whole minutes** on purpose: the chatbox re-sends whenever the text changes, and a seconds counter would put a message on the wire every few seconds for as long as you are gone, which VRChat answers with a blackout. The wording around it is editable, because *"for"* is English. Put `{afk_time}` in the text yourself and the extra line is skipped — you have already said where you want it.
  - **Show the AFK text on its own** (default **on**) — while you are away the chatbox says exactly one thing; Personal Status, the song, the hardware line and every plugin line are held back until you are back. Off puts the AFK text on top of your normal chatbox instead.
  - **Parameter** — for an avatar carrying its own away toggle under a different name. Empty falls back to `AFK`.
  - A live preview, a character count against VRChat's 144, and a status line reporting what detection can actually see: waiting for the OSC input · listening but nothing has arrived yet · VRChat says you are here · VRChat says you are away.
- **It does not spend the chatbox rate limit while you are gone.** With the AFK text owning the chatbox, a status text or AIO string rotating behind it is invisible, so those instant sends are skipped. The rotation keeps running, so coming back continues where it left off.
- Both switches are **off by default** — nothing about an existing setup changes on update.

</details>

---

## 🎵 MediaPlay

Shows what you are listening to — **Spotify, Apple Music, YT Music, browsers, VLC, any player**. Linux: MPRIS over D-Bus · Windows: the system media session. No extra setup either way.

![MediaPlay and songbar](assets/p4.png)

<details>
<summary><b>Details</b></summary>

- Toggle artist / title (adjustable max length) / time / progress songbar individually
- Time with or without seconds, and the digits can be rendered as **superscript** to save height
- **Synced lyrics** from five sources — the current line, only fetched while the checkbox is on
  - **Max length** slider: shortens long lines so the songbar, box frame and slim characters still fit (default: no limit)
  - **LRCLIB** · **LyricsPlus** · **Better Lyrics** on by default; **KuGou** · **Musixmatch** one tick away
  - Tried in that order, first synced hit wins — a source further down is only ever contacted when everything above it came back empty, so a song LRCLIB knows costs exactly one request
  - Your own `.lrc` files still beat all of them
- **Songbar size slider** and **time position** — put the time before, after or around the bar so everything fits on **one line**:
  `0:27/1:06 ▓▓▓▓░░░░` · `▓▓▓▓░░░░ 0:27/1:06` · `0:27▓▓▓▓░░░░1:06`
- **7 songbar styles (6 presets + custom)**:

  | # | Style |
  |---|---|
  | 1 | `[───●────────────────]` |
  | 2 | `──■──` |
  | 3 | `[████████░░░░░░░░░░░░]` |
  | 4 | `▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱▱▱▱▱` |
  | 5 | `🎵🎵🎵🎵🎵🎵🎵─────────────` |
  | 6 | `▓▓▓▓▓▓▓▓░░░░░░░░░░░░` (classic) |
  | 7 | **Custom** — brackets, filled/empty chars, optional travelling knob, live preview |

- Custom string with placeholders: `{artist} {title} {album} {time} {time_status} {time_end} {remaining} {progress_percent} {volume} {volume_db} {position} {length} {bar} {lyrics} {player} {icon_sound}`
- **Idle symbol**: shows `⏸` (editable) when nothing is playing instead of the line silently disappearing — or switch it off. Works in **All in one** too; `{media_idle}` places it by hand
- **Player volume**: `{volume}` (65%) and `{volume_db}` (-3.7 dB), or tick *Player volume* to add `🔊 65%` to the song line. Linux only (MPRIS) – the player has to report it
- **Hide media while paused** (off by default): a paused or stopped song counts as "nothing playing" — the line disappears or shows the idle symbol. In **All in one** pick: remove only the MediaPlay parts (default) or pause the whole All in one

</details>

---

## 🖥️ Hardware

Live GPU / VRAM / CPU / RAM stats in the chatbox.

![Hardware stats](assets/p2.png)

<details>
<summary><b>Details</b></summary>

- Settings laid out as a **2×2 grid** of component boxes (GPU · VRAM · CPU · RAM) since v1.4.5, each with its own checkboxes and, for GPU and CPU, a custom name and its size style on one row
- Auto-detected or custom GPU/CPU names, temps as `°C` or 🔥
- **CPU temp sensor** (v1.5.9) — dropdown in the CPU box with every temperature sensor the machine has (hwmon on Linux, LibreHardwareMonitor on Windows) and its current value. *Automatic* keeps the old pick; choose another one when the CPU temperature looks wrong
- **Select GPU** (v1.5.1) — a dropdown in the GPU box lists every card the machine has, so a desktop Ryzen no longer reports on the Radeon inside the CPU when you meant the discrete card. Automatic still takes the one with the most VRAM
- **Second GPU** (v1.5.1) — a *GPU 2* box in the same style as the others, hidden until you tick "I have a second GPU". Pick the second card and it comes with its own checkboxes, custom name and placeholders: `{gpu2_name} {gpu2_usage} {gpu2_temp} {gpu2_power} {vram2_usage} {vram2_pct}`. In the generated layout it takes its own line or joins the first one (`GPU: 42% 61°C | GPU2: 7% 44°C`); in a custom string, an All-in-one string or on the node canvas (*GPU 2* block) you place it yourself. Per-card readings come from sysfs on Linux and from `nvidia-smi` on Windows, where the counters Windows offers are machine-wide rather than per card
- **Power draw in watts** — one tick per section puts it next to the temperature (`GPU: 68% 61°C 213W`) and fills `{gpu_power}` / `{cpu_power}`. Off by default, so no existing line gets longer without being asked. NVIDIA always reports it; AMD needs amdgpu's hwmon node on Linux and nothing extra on Windows, where the driver reports it. CPU watts need zenpower or readable RAPL counters, on Windows LibreHardwareMonitor
- **FPS** — lives in the **World Stats plugin** since v1.4.4, not on this card. A frame rate only exists inside the process drawing it, so reading one means loading something into the game: a Vulkan layer on Linux, RTSS on Windows. The plugin owns both, along with the build step and the settings
- Custom string with placeholders: `{gpu_name} {gpu_usage} {gpu_temp} {gpu_power} {temp_icon} {vram_usage} {cpu_name} {cpu_usage} {cpu_temp} {cpu_power} {ram_usage} {ram_type} {fps}` — `{ram_usage}` / `{vram_usage}` follow the Numbers + Percent ticks together, `{ram_used}` / `{vram_used}` are the numbers only (v1.5.9), `{ram_pct}` / `{vram_pct}` the percent only — plus the `{gpu2_*}` / `{vram2_*}` set for the second card

- **GPU info +** (v1.7.1) — hot spot, VRAM temperature, fan, GPU clock and VRAM clock, each with its own tick for both cards. They go on a `GPU+` line of their own, whose title can be switched off or replaced with your own text (`{gpu_plus}`), and fill `{gpu_hotspot}` `{vram_temp}` `{gpu_fan}` `{gpu_clock}` `{vram_clock}` (`{gpu2_…}` / `{vram2_…}` for the second card). Not every card reports every value
- **Network** (v1.7.1) — download and upload speed as `{net_down}` / `{net_up}`. Automatic picks your real connection and skips VPNs and other virtual ones; the Connection dropdown picks one by hand
- **RAM type** (v1.7.1) — *Automatic* reads it from the machine (on Linux that needs root), *Manual* uses what you type
- **Temperature unit** (v1.7.1) — Celsius or Fahrenheit

**About CPU temperatures on Windows:** they live in registers only kernel-mode code can read, so *no* normal program can get them — administrator rights do not change that. Every tool that shows them ships a signed kernel driver. This app does **not** ship one (the usual candidate, WinRing0, has published privilege-escalation CVEs). Instead the Hardware card has a button that starts a small elevated helper reading everything reachable without a driver — ACPI thermal zones, which work on most laptops — and drives [LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor) if you have it installed, which does have the driver. On desktop boards you will most likely need LHM; the button links it.

</details>

---

## 🧩 All in one (AIO)

Combine **everything into one master string** instead of one line per card.

<details>
<summary><b>Details</b></summary>

- Up to **10 rotating layouts**, and **10 switchable AIO templates**, each with its own set of strings — flip between a gaming, a music and a minimal layout with one click
- **Multi-line fields**: each string field is 3 rows tall and shows the message the way it comes out. **Shift+Enter** starts a new chatbox line (stored as `\n`, so existing strings keep working). The field grows with the text; drag the bottom edge to pin a height, double-click it to grow again
- **Custom time per string**: tick it on a field and that one string stays on screen for its own number of seconds instead of the shared *Rotate strings every N sec*
- **Scroll to the next string** (Star Wars style): instead of a hard swap the old text moves up line by line and the next one comes in from below — 2–30 s per line, also on the node canvas
- All placeholders from every app work here, incl. `{text_1}…{text_20}`, `{time_status}`, `{time_end}`, plus every active plugin as `{plugin_id}`
- **Parameters** — an expander at the bottom of the card listing the complete vocabulary: **Software parameters** (everything the app produces, grouped by app) and **External parameters** (every installed plugin with its `{<id>}` and `{<id>_<key>}` values). Rebuilt whenever the plugin list changes
- **Text styles inline**: `{super/"word"}`, `{sub/"word"}` and `{tiny/"word"}` make one part of any custom string small — `GPU {gpu_usage} {super/"vram"} {vram_usage}` → `GPU 68% ⱽᴿᴬᴹ 9/16GB`. Works in Hardware, All in one, MediaPlay, the status texts, a Custom Box middle and plugin strings, and the content may be a placeholder: `{super/{cpu_temp}}`

</details>

---

## 🕸️ Advanced mode — the node canvas

A **Mode switch** on the All in one card: *Normal* is the text fields, *Advanced* points at a canvas where the line is wired together from blocks. Nothing is converted when you switch, so it is reversible at any time.

![Advanced mode node canvas](assets/p10.png)

<details>
<summary><b>Details</b></summary>

- Blocks palette on the left, canvas in the middle, the selected block's values on the right — both side panels fold away and can be **dragged wider** (the width is remembered). Long Text fields grow with their content. Drag a block out of the palette, drag from an output dot to an input dot to wire it; middle mouse pans, the wheel zooms, Delete removes the selection
- **Fits small windows** (v1.6.9): the palette shows Blocks, Avatar parameters or Variables one at a time behind tabs, and in a narrow window the side panels fold away by themselves (and come back when it gets wider) — no sideways scrolling. Button rows on every page wrap onto the next line instead
- **One canvas per AIO string**, picked with tabs above the canvas, and each of the ten AIO templates keeps its own set of canvases
- **38 blocks**: Sources (Text, Placeholder, Personal Status, GPU, CPU, RAM & System, MediaPlay, Chat/STT, Clock, Custom Box), Text (Join with 2–10 inputs, Format, Info, Style, Truncate, Line break), Logic (If/Else, Compare, Has value, gates AND / OR / NOR / NOT), Flow (Timer, Step, Button, Change AIO), OSC, Output, System and Hotkeys
- **Logic gates** (v1.6.8): AND, OR and NOR combine conditions (2–10 inputs, only wired inputs count, *Output: inverted* turns AND into NAND), NOT flips one – e.g. *song only while music plays AND NOT AFK*. Feed the result into an If / Else
- Every placeholder a typed string can use is **draggable out of a grouped Variables list**, plugins included
- **OSC input**: a listener that keeps the last value of every avatar parameter, with a picker so names are chosen rather than typed, plus blocks to read them and to write bool/int/float back
- **Parameter log** (right column, under Clear chatbox): a separate window that lists live which OSC parameters your avatar sends, plus a change log — the app keeps working while it is open
- **Scroll** between the AIO strings (Star Wars style) — the same option as on the All in one card
- **External OSC in/out** for any address, so other tools on the machine can drive the chatbox and be driven by it
- **Send Hotkey / Get Hotkey**: press a key combination at the operating system, or react to one pressed anywhere. SendInput on Windows; xdotool, wtype or ydotool on Linux, python-evdev for watching
- **Program running / Start program**: notice that VRChat came up and launch things with it
- Blocks with side effects run **only on a real send, never on the preview**

</details>

---

## 🖼️ Custom Box

A frame around the whole chatbox: one line above everything, one line below it.

```
┌──────┐            ┌─── 18:01 ───┐
now playing …  ->   now playing …
└──────┘            └─── 68 % ───┘
```

![Custom Box templates](assets/p1.png)

<details>
<summary><b>Details</b></summary>

- Ships **switched off but pre-configured** — turn it on and you get a clock on top, app name underneath
- **12 templates** (Light, Heavy, Double, Rounded, Dashed, Blocks, Rule, Corners, Stars, Hearts, Arrows, Sparkles) plus a **custom slot** where you set the six characters a frame is made of — in a dropdown that shows each frame next to its name
- **Own width per line** — a short clock on top and a long hardware line underneath can each get the fill they need
- Each line switchable on its own, plus **Align top & bottom** which pads the shorter line when you *do* want them even
- Every line can carry a **middle text**: nothing, a **clock** (four formats), or your **own string with all the All-in-one placeholders** — `{cpu_usage}`, `{title}`, plugins, everything
- **Animation** — *Blink*, *Loading* (`▓▓▓░░░`) or *Rotate* (a dot runs round the box) to catch the eye; only the frame moves, 2–30 s per step
- **Realtime clock is a toggle and off by default** — it is the only part that costs anything, and it only ticks while a line is actually set to Clock
- Prefer to place the frame yourself? `{box_start}`, `{box_stop}` and `{box_text}` work in any **All in one** string and are not added twice

</details>

---

## 💬 Textbox, Speech to Text & translation

Type it or speak it — either way it goes to VRChat, optionally translated on the way.

![Speech to Text and translation](assets/p5.png)

<details>
<summary><b>Details</b></summary>

- Free chat field → sends straight to VRChat, apps pause briefly so nothing overwrites your message
- **Message history**: **↑ / ↓** in the chat and Text-to-Text field bring back your last messages (kept until the app closes)
- **Editable presets** (default 5, expandable to 20) with one-click send
- **Speech to Text** 🎤 — speak, it transcribes in realtime and sends to VRChat
- **Microphone selection** dropdown (system default or any input device)
- 15 input languages, **live translation** to 13 output languages
- **Translation services**: LibreTranslate Online (default since v1.6.2 — `translate.adminforge.de`, no key, no Google tracking, open source), Lingva Translate (anonymous proxy, currently broken upstream), Google Translate direct (fastest, key optional), LibreTranslate (local instance, 100 % offline — install once, then a **Start/Stop server button** appears right in the UI and the server is shut down when the app closes) or the official **DeepL API** (own key, typed error handling). A hosted LibreTranslate is there too if you don't want to install one
- **AI translation** — **Local AI with Ollama** (offline; install / start / download-model buttons, pick any model; **TranslateGemma 4B / 12B** – Google's translation-only models – are in the list with their own prompt format), **Claude Code**, **Gemini CLI** and **ChatGPT (Codex CLI)** with your normal account login (**install right in the app** like in LinuxVR-ViewShot — no terminal, npm into `~/.local`, a missing npm is installed via a password window; the login is noticed by itself; model dropdown), or a **Custom AI** command / curl call (`{prompt}`, `{model}`) — the **model dropdown** shows your installed local models on top and **✏ Custom …** at the bottom to type any other name
- **Favorite services** — mark services as ★ Favorite in the Translation card; the service dropdown in To Text then shows only your favorites
- **Only what is set up**: AI services appear in the To Text dropdown once they are installed; in *Settings for* they are marked ✔ (ready) or 📦 install
- **Translation card** — service settings, API key and chatbox display (original + translation, "Translate …" notice) in their own collapsible card between To Text and Presets; the header shows the active service while collapsed
- **Tidy To Text card** — *Start recording* (or the text field) and the status always stay visible, the settings (service, languages, microphone …) fold away under *› Speech settings*; remembered after a restart
- **Pop-out windows** — the box-with-arrow button puts *To Text* or *Two-way translation* into its own window while you keep using the app; click it again or close the window to put the card back
- Automatic fallback chain if the chosen service fails: **LibreTranslate on translate.adminforge.de, then direct Google** (e.g. DeepL monthly limit reached or local instance down). Lingva is no longer part of it since v1.6.6 — it is broken upstream and only cost time

- **"Say when a translation is running"** — the gap between speaking and the translation arriving says `Translate …` instead of leaving the previous message up
- **Send as**: Standard (message takes over, apps pause), or routed into your own placeholders — `{stt_input}` / `{stt_output}` carry a spoken message, `{ttt_input}` / `{ttt_output}` a typed one, `{text_input}` / `{text_output}` whichever sent last
- **"Block apps"** toggle that pauses every automatic sender while you talk, with per-app exceptions
- **Two-way translation** 👂 — listens to what VRChat plays and translates the other players for you; `{2wayin}` / `{2wayout}` put it in the chatbox. Its own card (between Translation and Presets by default, drag the ⠿ dots to move it)
- **"Set up chatbox: my speech + their speech"** — one click for a single message with your translated sentence, a separator, and what the other person said plus its translation
- All cards freely **drag & drop reorderable** — card order = line order in VRChat

</details>

---

## 🧩 Plugins

Own **Plugins** page with two tabs: **Installed** and **Store**.

<table>
<tr>
<td width="50%"><b>Installed</b><br><img src="assets/p8.png" alt="Installed plugins"/></td>
<td width="50%"><b>Store</b><br><img src="assets/p9.png" alt="Plugin store"/></td>
</tr>
</table>

<details>
<summary><b>Details</b></summary>

- A plugin is one folder with a `plugin.json` and a python file in `~/.config/OSC-DreamChatbox/plugins/` — install from a `.zip` or straight from the store
- **Store**: a grid of tiles with preview image, version and author; click one for the full description and a single Install button. Updates are detected and applied with one click, and your settings survive them. **Search** by name or description, or filter by **tag** (dropdown, `#tag` in the search, or click a tag on a tile) — tags come from each plugin's `plugin.json`
- **One-click update in the Installed list** — a plugin with a newer version on GitHub gets an **Update to vX** button right in its row, plus **"Update all (n)"** above the list when more than one is waiting
- The catalogue is a list of GitHub links in `config/plugins.json`; **Refresh pulls the current list from GitHub**, so new plugins appear without updating the app
- Every plugin is usable as `{plugin_id}` in status texts, in the Apps custom strings and in All in one — with its own custom string, if you set one
- **Per-plugin settings** declared in `plugin.json` (text, switch, number, slider, dropdown, path, secret, action button, collapsible groups) are rendered automatically — a plugin author gets a settings UI without writing any Qt
- `is_linux` / `is_windows` flags mark what a plugin can run on; anything incompatible is greyed out rather than hidden. `"headless": false` marks a plugin that does not work in terminal mode — it is simply not loaded there (default: true). Each row has a 🗑 button to uninstall it
- **💡 Wish a plugin** and **📦 Add my plugin** (send your plugin's GitHub link) at the top of the store, **🐞 Report a bug** and **⭐ Review** (1–5 stars) on every plugin's page and in the *(i)* popup on Installed (v1.7.6) — the plugin's author gets pinged if their `plugin.json` has a `discord_id` (v1.7.7) — posted to the plugins channel on Discord, plugin name and version included; no GitHub account needed
- Crash-safe by design: a broken plugin logs a traceback to the debug console and is skipped, it can never take the chatbox down
- In the store: **World Stats** (players, world, region, capacity, headset/controller battery, FPS), **Life Stats** (clock, countdown, weather, heart rate, text from files), **Stream Stats**, **Social Media**, **OSC Parameter Profiles**, **OSCLeash** (runs ZenithVal's OSCLeash, which ships inside the plugin — nothing to install), **VR Autostart** and **Linux Extras** (from Bluscream's VRCOSC modules, Linux only)
- [**example_template**](https://github.com/yakuda-stack/Dream-Chatbox-Plugins/tree/main/template/example_template) to start your own: a plugin that actually runs, with every setting type next to every hook. Copy the folder, rename it, delete what you don't need

</details>

---

## 📡 Options — OSCQuery, slim chatbox, OSC target

![Options and OSCQuery](assets/p7.png)

<details>
<summary><b>Details</b></summary>

**Native OSCQuery** — no hard-coded ports anymore: the app picks a **free dynamic port**, registers itself via **mDNS/Zeroconf** (`_oscjson._tcp` + `_osc._udp`) and serves OSCQuery `HOST_INFO` over HTTP. The running **VRChat instance is auto-discovered** and its real OSC input port is used automatically — the manual target is only a fallback.

**OSCQuery Fix** — one button enables OSCQuery directly in the config of every supported program, other settings stay untouched. Currently **OSCLeash** and **OscGoesBrrr**; only files that already exist are touched, never created. Easily extensible in `core/queryfix.py`.

**Slim Chatbox (default ON)** — appends the invisible characters `\u0003\u001f` so VRChat renders a **slim bar instead of the huge box** (the hidden "BlankEgg" trick from MagicChatbox — here it's just a normal setting). The suffix is guaranteed to survive even at the 144-char limit.
> ⚠️ No longer works in VRChat since the Unity 6 update.

**Send changes instantly** — a changed text goes to VRChat right away instead of waiting for the interval, while staying inside VRChat's rate limit (5 messages per 5 s, min 1.5 s apart). Extra sends are delayed, never dropped.

**Notification** (Options → OSC) — when the chatbox plays VRChat's notification sound: *Never* (default), *When the chatbox appears* (nothing → message) or *Only on translations and AFK* (every service, AI included) — played by **VRChat** (everyone nearby hears it), by **OSC-DreamChatbox** (only you; built-in chime or your own .wav) or **both**, with a ▶ Test button. Optional **custom avatar parameter** (Bool, default `DreamNotify`, true for 1 s) for an avatar with its own sound — set it up in Unity: add the Bool to the expression parameters, an animator layer that enables an Audio Source while it is true.

**Turning SendToVRChat off clears the chatbox twice** (now and again after 3 s), because VRChat does not always take the first empty message. A **🧹 Clear chatbox** button sits right under the preview.

**Clear chatbox when there is nothing to send** — once nothing is left to show, one empty message removes the old text right away instead of VRChat keeping it ~30 s. A message you typed yourself is never cleared by this.

**Enforce plugin setting limits** (Options → General → Plugins, on by default) — keeps every number setting of a plugin inside the min/max from its `plugin.json`, even when the config file was edited by hand.

**System tray** (Options → General → Window) — *Minimize to tray*, *Close button minimizes to tray* (quit from the tray menu) and *Start minimized to tray* (handy with autostart). Click the tray icon to show/hide the window. Without a system tray on your desktop the switches stay off.

**Update directly in the app (Windows):** *Check for updates* finds a new version → **Download & install** fetches the setup, starts it and closes the app. Settings, profiles and plugins stay.

**Send feedback** (Options → General → Community, v1.7.6) — wish, feedback, bug or other, with an optional name, a title, the text and up to 5 optional contacts (Discord, E-Mail, Fluxer, VRChat, Other). It lands as a thread in a forum channel on the Discord server — no GitHub account, no server join. Before sending you agree; for bug reports also that system info and recent logs (home folder and user name hidden) go along — *› What is sent* shows everything first.

**Logs** (Options → General → Updates, v1.7.6) — this session, the last start and the previous start (⚠ when it crashed), with Copy and Open log folder. Nothing runs in the background: the session log is a small buffer in memory, the files are only read when you open the window.

**Also here:** update checker, Discord / Ko-fi / VRChat group links, app tray fix, VRC picture folder fix, avatar parameter input, external OSC target, keyboard watching for the Get Hotkey block, debug console.

</details>

---

## ⌨️ Terminal mode

Set everything up in the window, then click **Options → General → Start in terminal mode** — or start it yourself:

```bash
osc-dreamchatbox --headless              # or: --terminal
./OSC-DreamChatbox-*.AppImage --headless
osc-dreamchatbox --headless --profile="Gaming"   # start with a profile
```

It sends exactly what the window would send — same apps, plugins, profiles, Custom Box, Advanced mode and rate limit — with **less than half the RAM** (about 50–70 MB instead of 120+ MB) and noticeably less CPU. It waits until hardware, media and VRChat are detected before the first message goes out.

| Command | |
|---|---|
| `DCB-help` | list all commands |
| `DCB-sendvrc` | Send to VRChat on/off |
| `DCB-profil` | list profiles, pick one by number |
| `DCB-plugin-status` | which plugins are on or off |
| `DCB-plugin-off` / `DCB-plugin-on` | list plugins, switch one by number |
| `DCB-show` | what is being sent right now |
| `DCB-log` | open the log in a second window |
| `DCB-UI` | back to the normal window |
| `DCB-quit` | exit (Ctrl+C works too) |
| *any other text* | sent as a chat message |
| **Speech to Text** | |
| `DCB-stt` | start/stop recording |
| `DCB-mic` / `DCB-lang` / `DCB-translate` | microphone, your language, translate into … |
| `DCB-ttt` | translate typed text too |
| **Two-way** | |
| `DCB-2way` | start/stop listening to the others |
| `DCB-2way-source` / `DCB-2way-lang` / `DCB-2way-translate` | audio source, their language, translate into … |
| `DCB-2way-inline` / `DCB-2way-window` | show what they say here or in a second window |
| `DCB-2way-chatbox` | also send it into the chatbox |

<details>
<summary><b>Details</b></summary>

**Quiet terminal:** the log goes to `terminal.log` next to your config instead of the terminal, so typing commands isn't interrupted. `DCB-log` follows it live; `--verbose` prints it in the terminal as well.

**Settings:** the window is the place to change settings. Terminal mode only saves what a command changes on purpose (Send to VRChat, profile, plugins, microphone/source, languages).

**One copy at a time:** window and terminal mode never run side by side (both would write into the same chatbox) — the window asks, the terminal refuses. `--force` skips that check.

**Plugins** that only send to the chatbox work as usual; their settings panels are in the window.

**Windows:** opens its own console window. **AppImage / AUR / venv:** `DCB-UI` and the Options button start the same install again.

</details>

---

## 🎨 Themes & customization

Pick a theme, then recolour anything you like — or drop an image behind the window.

![Themes and customization](assets/p11.png)

<details>
<summary><b>Details</b></summary>

- **8 UI themes** shown as colour swatches — Default, Carbon, Nebula, Embers, Grass, Ocean, Rose, Mono
- Recolour **any** part of the active theme with a colour picker (accent, window, cards, inner boxes, borders, text …); overrides are kept per theme
- **Background images** — import your own, switch between them, and adjust how solid the cards sit on top
- **Profiles** — save complete setups (Gaming, Music, Translation …) via *Save as new profile …* in the sidebar dropdown and switch with one click; changes are kept in the active profile, **💾 next to the dropdown saves right away**. OSC target and theme stay shared. Rename, delete and the profiles folder: *Options › General › Profiles*. **Start with a profile:** `osc-dreamchatbox --profile="Gaming"` (window and `--headless`, AppImage/AUR/Windows too) — without it, the profile you used last is loaded
  - **Plugins travel with the profile** — `plugin_<id>: true/false` at the end of the profile file switches them on/off, their settings are kept per profile in `profiles/plugins/<name>.json`. A profile that needs a plugin you don't have offers to install it from the store (profiles made before v1.5.7 leave plugins as they are). At start, plugins the active profile doesn't know yet are listed in **one** popup: save them into the profile? With no profile active, it asks **which** profile. Each plugin is asked only once. A plugin installed later (store, .zip or rescan) that the profile already lists asks whether to load its saved data
  - **Default profile** — a fresh install (or anyone without a profile) starts with a profile called *Default*
  - **Save on exit** — *Options › General › Profiles*: the active profile is saved when the app closes, plugin settings included (on by default)
  - **Import / Export** — *Options › General › Profiles*: one `.dcbprofile.json` file with all settings and plugin settings; plain profile `.json` files import too. An import never changes your OSC target or theme

</details>

---

## 🖧 Platform support

### 🟢 Linux: complete & stable (since v1.2.6)

All core features (chatbox sync, caching, STT, live translation, AUR packaging) are fully optimized for Linux systems.

### 🟢 Windows: complete & stable (since v1.3.0)

The app runs natively on Windows 10/11 — not through Wine, not as a port, but on the same codebase. Every platform-dependent piece sits behind a switch in `core/osinfo.py` and has a real backend on both sides.

| Feature | 🐧 Linux | 🪟 Windows |
|---|---|---|
| Now playing | MPRIS over D-Bus | GSMTC — the media session Windows uses for its own media keys |
| CPU / RAM | `/proc`, `/sys` | `GetSystemTimes()`, `GlobalMemoryStatusEx()` |
| GPU / VRAM | sysfs (AMD), `nvidia-smi` | `nvidia-smi`, otherwise the same per-card GPU performance counters the Task Manager reads; cards found through DXGI |
| Network | `/proc/net/dev` | Windows performance counters |
| GPU temperature / watts | hwmon | `nvidia-smi`, AMD driver (`atiadlxx.dll`) — nothing to install; Intel via the helper below |
| CPU temperature / watts | hwmon, RAPL | a helper you start from the Hardware card |
| FPS | World Stats plugin: Vulkan layer or MangoHud | World Stats plugin: RTSS |
| Microphone | PyAudio | sounddevice (PyAudio has no wheels past Python 3.13) |
| Config | `~/.config/OSC-DreamChatbox` | `%APPDATA%\OSC-DreamChatbox` |

Where a platform genuinely cannot do something, the value stays empty and the card says why — nothing is faked.

### Optional features

| Feature | 🐧 Linux | 🪟 Windows |
|---|---|---|
| Speech to Text | `pyaudio` (Arch: `python-pyaudio`) — or simply `pip install sounddevice` | `pip install sounddevice` (**not** `pyaudio`: no wheels past Python 3.13) |
| | `SpeechRecognition` installs itself with one button in the Speech to Text card | same button |
| Now playing | nothing — MPRIS is already there | `pip install "winrt-Windows.Media.Control[all]"` (**not** `winsdk`: no wheels past Python 3.12) |
| DeepL translation | `deepl` (official library) | same |
| Offline translation | `pip install libretranslate`, then Start/Stop right in the UI | same |
| Exact GPU name | `mesa-utils` (glxinfo) | not needed — read from the driver/registry |
| NVIDIA stats | `nvidia-smi` (driver package) | `nvidia-smi` (ships with the driver) |
| CPU temperature / watts, Intel GPU temperature | hwmon, already there | [LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor) — the Hardware card starts it for you |
| FPS readout | `mangohud`, started with logging | [RTSS](https://www.guru3d.com/download/rtss-rivatuner-statistics-server-download/) / MSI Afterburner, just running |

---

## ⚠️ Important

**OSC must be enabled in VRChat**: Action Menu (radial) → **Options → OSC → Enabled**

Default target is `127.0.0.1:9000`. VRChat's chatbox limit is 144 characters (the slim trick uses 2 of them, most emojis count as 2).

**🪟 Windows, first start:** the firewall will ask whether the app may use the network. That is mDNS (UDP 5353) for OSCQuery, which is how VRChat's real OSC port is discovered. Say yes — if you decline, everything still works, but the app falls back to the fixed port 9000.

> ℹ️ The former **OSC Routing** and **Addons/OSC Apps** features were removed — external tools (OSCLeash, face tracking, …) handle port discovery via **OSCQuery** nowadays, so the built-in relay and installer were unnecessary ballast.

---

## 📁 Project structure

<details>
<summary><b>Show the tree</b></summary>

```
OSC-DreamChatbox/
├── osc_dreamchatbox.py   # entry point (GUI starter, --headless)
├── core/                 # backend logic
│   ├── osinfo.py         #   THE platform switch - the only place that
│   │                     #   asks which OS this is, plus config paths
│   ├── constants.py      #   app name, version, paths
│   ├── textutils.py      #   time format, songbar styles, templates
│   ├── textstyle.py      #   superscript / subscript / tiny rendering
│   ├── boxstyle.py       #   Custom Box frame templates + line building
│   ├── boxanim.py        #   Custom Box animation (blink / loading / rotate)
│   ├── aioscroll.py      #   Star Wars scroll between AIO strings
│   ├── inputhistory.py   #   ↑ / ↓ message history of the text fields
│   ├── selfupdate.py     #   in-app update (Windows setup download)
│   ├── emojis.py         #   emoji picker palette (12 categories, incl. flags)
│   ├── queryfix.py       #   OSCQuery fixer (supported programs list)
│   ├── oscquery.py       #   native OSCQuery (mDNS + dynamic ports)
│   ├── nodegraph_eval.py #   Advanced mode: node graph evaluation
│   ├── hotkeys.py        #   send / watch key combinations
│   ├── afk.py            #   AFK rules (parameter reading, text, timer)
│   ├── lyrics_sources.py #   the five extra lyrics services + TTML/LRC
│   ├── translators.py    #   translation backends (Lingva/Google/Libre/DeepL)
│   ├── profiles.py       #   named setups (config/profiles/*.json)
│   ├── mediafetch.py     #   picks the media backend for this OS
│   ├── hardware.py       #   picks the hardware backend for this OS
│   ├── speechtotext.py   #   speech recognition + translation
│   ├── plugins.py        #   plugin discovery, loading, settings
│   ├── plugin_store.py   #   store: GitHub catalogue, install, updates
│   ├── theming.py        #   UI themes, colours, background images
│   ├── headless.py       #   terminal mode (--headless, DCB- commands)
│   ├── selflaunch.py     #   restart this app (AppImage/exe/source), terminals
│   ├── instancelock.py   #   one running copy at a time (lock file)
│   ├── qtstub.py         #   no-op QtWidgets/QtGui for terminal mode
│   └── backends/         #   one implementation per platform
│       ├── hardware_linux.py     /proc, /sys, nvidia-smi
│       ├── hardware_windows.py   Win32 API, PDH counters, nvidia-smi, RTSS
│       ├── hardware_null.py      every value None (unsupported platform)
│       ├── media_linux.py        MPRIS over D-Bus
│       ├── media_windows.py      GSMTC (system media session)
│       ├── media_null.py         nothing playing, ever
│       ├── mic_sounddevice.py    microphone without PyAudio
│       ├── adl_windows.py        AMD GPU sensors from the driver (Windows)
│       ├── dxgi_windows.py       the real graphics cards and their ids (Windows)
│       ├── netstats.py           download and upload speed
│       ├── nvsmi.py              long-running nvidia-smi, both platforms
│       ├── ramtype.py            memory generation from SMBIOS
│       └── wintemp.py            elevated temperature helper (Windows)
├── config/
│   └── plugins.json      #   store catalogue (GitHub links)
├── ui/                   # UI widgets & stylesheet
│   ├── mainwindow.py     #   main window shell + page switching
│   ├── config_mixin.py   #   config load/save/validation
│   ├── nodegraph.py      #   Advanced mode canvas
│   ├── aio_edit.py       #   multi-line AIO string editor
│   ├── history_edit.py   #   ↑ / ↓ history for a text field
│   ├── osc_param_log.py  #   live OSC avatar parameter log window
│   ├── tray.py           #   system tray icon (minimize/close/start to tray)
│   ├── pages/            #   one file per page
│   │   ├── apps_page.py
│   │   ├── custom_box.py
│   │   ├── textbox_page.py
│   │   ├── plugins_page.py
│   │   ├── profiles_panel.py #   profile switcher (sidebar)
│   │   └── options_page.py
│   └── ui_main.py
├── assets/               # icons & screenshots
├── packaging/
│   ├── aur/              #   AUR PKGBUILD + .desktop file
│   └── windows/          #   Windows build
│       ├── osc-dreamchatbox.spec   PyInstaller recipe
│       ├── build-exe.ps1           one-command build
│       ├── build-exe.bat           double-click wrapper
│       ├── installer.iss           Inno Setup installer
│       ├── dreamtemp-helper.ps1    elevated temperature helper
│       └── README-BUILD.md         full build guide
├── INSTALL.md            # build the Windows .exe yourself (EN/DE)
├── install.sh            # one-line installer (Linux)
├── scripts/              # build scripts (AppImage)
├── tests/                # pytest tests + smoke.py (starts the real app once)
├── start.sh              # run from a local venv (Linux)
├── requirements.txt          # Linux
├── requirements-windows.txt  # Windows
├── LICENSE               # GPL-3.0
└── THIRD_PARTY_NOTICES.md   # dependency & service attribution
```

**Tests:** `python3 -m pytest` for the unit tests, `python3 tests/smoke.py` starts the real app once per mode (terminal, window, `--profile`) with a throw-away config – your settings are never touched, nothing is sent to VRChat.

</details>

---

## ❤️ Support

- 💬 [Discord](https://discord.gg/ShNKvvZu74)
- 👥 [VRChat group](https://vrchat.com/home/group/grp_829b7777-430d-48b2-8bf3-4e348d0dac9b)
- ☕ [Support me on Ko-fi](https://ko-fi.com/yakuda_)
- 📋 [Changelog](CHANGELOG.md) · 🧩 [Plugin API](docs/PLUGIN_API.md) · 🗺️ [Architektur](ARCHITEKTUR.md)

---

## 🔒 Privacy & Security

**Telemetry:** none · **Analytics:** none · **User tracking:** none ·
**Cloud/account:** not required · **Runs offline:** yes (every network
feature below is optional)

Nothing is sent anywhere unless a feature that needs it is switched on.
There is no phone-home, no crash reporter and no usage counter. The only
server of its own is the feedback relay, and it is only contacted when you
press **Send** in a feedback window.

### Network

| Connection | Purpose | When |
|---|---|---|
| **UDP 9000 → 127.0.0.1** | the chatbox message to VRChat | always (this is the app's job) |
| **UDP 9001 (listening)** | avatar parameters back from VRChat | only with OSCQuery off |
| **UDP 5353, mDNS (LAN)** | finding VRChat's real OSC port via OSCQuery | with OSCQuery on (default) |
| **HTTP on 127.0.0.1, random port** | the OSCQuery endpoint VRChat reads | with OSCQuery on (default) |
| `translate.adminforge.de` | translation, default backend (and first fallback) | only when translation is on |
| `lingva.ml` *(or your own instance)* | translation, if you pick Lingva (no longer a fallback since v1.6.6) | only when selected |
| `lt.pyrine.net` | translation, if you pick it under LibreTranslate Online | only when selected |
| `translate.googleapis.com` / `translation.googleapis.com` | translation, if you pick Google | only when selected |
| `libretranslate.com` *(or your own URL / `localhost:5000`)* | translation, if you pick LibreTranslate | only when selected |
| `api-free.deepl.com` / `api.deepl.com` | translation, if you pick DeepL | only when selected, needs your key |
| Google Speech API | Speech to Text recognition | only while STT is recording |
| `lrclib.net` | song lyrics for the current track | only with lyrics on |
| `lyricsplus.binimum.org` *(+2 mirrors)* | lyrics, when LRCLIB has nothing | only with lyrics on and LyricsPlus ticked (default) |
| `lyrics-api.boidu.dev` | lyrics, when the two above have nothing | only with lyrics on and Better Lyrics ticked (default) |
| `lyrics.kugou.com`, `mobileservice.kugou.com` | lyrics, large CJK catalogue | only when you tick KuGou |
| `apic-desktop.musixmatch.com` | lyrics via a guest token | only when you tick Musixmatch |
| `raw.githubusercontent.com` / `codeload.github.com` | plugin catalogue and plugin downloads | opening the Plugins page, and on install/update |
| `api.github.com` | version check | only when you press **Check for updates** |
| `dcb-feedback.sroller108.workers.dev` | feedback, plugin wishes and plugin bug reports → Discord (Cloudflare relay, your IP is not passed on; logs and system info included, shown before sending) | only when you press **Send** in a feedback window and ticked the consent box |
| `github.com` / `objects.githubusercontent.com` | the new setup *(Windows)* | only when you press **Download & install** |
| `pypi.org` | installing SpeechRecognition into the app's own folder | only when you press that button |
| `localhost:8085` | LibreHardwareMonitor sensors *(Windows)* | only with the temperature helper on |

Anything a **plugin** talks to is that plugin's business — the ones in
the official catalogue name their endpoints in their own description.
The OSC target is configurable: leave it on `127.0.0.1` and nothing OSC
ever leaves the machine.

### System permissions

| Permission | Purpose | Required? |
|---|---|---|
| Microphone | Speech to Text | only for STT |
| Firewall rule *(Windows)* | mDNS for OSCQuery — Windows asks on first start | no, it falls back to fixed port 9000 |
| Admin / UAC *(Windows)* | starting LibreHardwareMonitor, which loads its sensor driver | only for CPU temperatures |
| `~/.config/OSC-DreamChatbox` | settings, plugins, logs | yes |
| Steam prefix read access | finding VRChat's folders | only for the VRC picture fix |
| `ydotool` / `wtype` *(Wayland)* | the **Send Hotkey** block on the Advanced canvas | only for that block |

**No `sudo` on Linux, ever** — nothing here needs root. There is no
kernel driver, no system service and no file outside your home directory.

> ⚠️ **Plugins run as code inside the app**, with the same rights the app
> has. Install plugins the way you would install any other program:
> from a source you trust.

---

## Legal & Credits

* **Independence:** OSC-DreamChatbox is an independent open-source implementation and is not affiliated with, endorsed by, or using code from MagicChatbox.
* **Trademarks:** VRChat is a registered trademark of VRChat Inc. This project is an independent third-party tool and is not affiliated with or endorsed by VRChat Inc.
* **Lyrics:** Song lyrics displayed by the app are fetched from LRCLIB, LyricsPlus, Better Lyrics, KuGou or Musixmatch and remain the intellectual property of their respective copyright holders. The endpoint list is derived from [Meld](https://github.com/FrancescoGrazioso/Meld) (GPL-3.0).
* **Translation endpoints:** LibreTranslate on `translate.adminforge.de` is the default and needs no key (operated by adminForge, Germany – "no tracking, no logging"). If you pick *Google Translate* you can enter your **own API key**, which routes the request through the official Google Cloud Translation API (your project, your quota). Without a key the app falls back to the unofficial, undocumented Google endpoint — shared by everyone and throttled or blocked by Google at any time, so **use at your own risk**. For heavy or reliable use, enter an API key or run LibreTranslate locally.
* **Third-party licenses:** A full list of every dependency, external service and system tool — with licenses, attribution and the GPL/LGPL source offer for the AppImage — is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## 📄 License

GPL-3.0-or-later — see [LICENSE](LICENSE).
Copyright (C) 2026 yakuda.

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

---

<p align="center"><sub>🤖 <b>Transparency note:</b> This project and its documentation are developed with the support of AI coding assistants (<b>Claude by Anthropic</b>). <b>Idea, architecture &amp; UX/UI design:</b> by me. The controls code comes from Yakuda Connect.</sub></p>
<p align="center"><sub>Licensed under GPL-3.0</sub></p>