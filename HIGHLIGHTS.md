# Highlights

The short version of every release — what you will actually notice.
The full details are in the changelog.

## v1.8.1 – 2026-12-28

- **New text style “Tiny”:** ʳᵉᵃˡˡʸ ˢᵐᵃˡˡ ˡᵉᵗᵗᵉʳˢ, so more fits on a line in the chatbox. Pick it in the dropdown behind your text.
- **Correct character counter with emojis:** VRChat counts most emojis as 2 characters – the app now does too, so the counter no longer says a text fits when it does not.

## v1.8.0 – 2026-12-18

- **System tray:** minimize or close the app to the tray, and start it straight in the tray – perfect with autostart (Options → General → Window).

## v1.7.9 – 2026-12-16

- **No more random letters as lyrics:** Musixmatch now sends fake lyrics to apps without an account – they are filtered out. Until that changes, Musixmatch will usually find nothing, so keep the other sources ticked.
- **Paxsenix is gone from the lyrics sources:** the service removed its search, so it could not find anything anymore.

## v1.7.8 – 2026-12-03

- **Linux start fix:** the app no longer fails with `Qt_6.x_PRIVATE_API' not found` when your system's Qt gets in the way.

## v1.7.7 – 2026-12-02

- **Plugin authors hear about your report:** bug reports and reviews now ping the plugin's author on Discord – if they added their `discord_id` to the plugin.

## v1.7.6 – 2026-12-02

- **Send feedback right from the app:** *Options → General → Community → 📝 Send feedback* – wish, feedback, bug or other, straight to the developer. No GitHub account or Discord server needed.
- **Plugin store:** *💡 Wish a plugin* and *📦 Add my plugin* at the top, *🐞 Report a bug* and *⭐ Review* (1–5 stars) on every plugin's page and in its *(i)* popup.
- **Nothing sent without your tick:** optional contact info if you want to be asked back; system info and logs only after you agree – *› What is sent* shows exactly what.
- **Logs button:** *Options → Updates → 🧾 Logs* shows this session, the last start and the one before – a crash from last time is still there after a restart.

## v1.7.5 – 2026-11-26

- **TranslateGemma for local translation:** Google's translation-only models (4B fast, 12B better, 55 languages) are now in the Local AI model list, marked with ⭐ – pick one and press *📥 Download model*.
- **Pop-out windows:** the box-with-arrow button puts *To Text* or *Two-way translation* into its own window, the app stays usable – click it again or close the window to put the card back.
- **Start recording always in sight:** the To Text settings now fold away under *› Speech settings*, the record button stays visible.

## v1.7.4 – 2026-11-12

- **Pick your AI model from a list:** click the model field – installed models on top, “✏ Custom …” at the bottom to type your own.
- **Two-way translation has its own card:** between Translation and Presets, movable with the ⠿ dots.
- **Tidier To Text card:** fold it away with *› Settings* – remembered after a restart.

## v1.7.3 – 2026-11-11

- **AppImage runs on more systems:** Ubuntu, Debian, Fedora, Arch, CachyOS and Linux Mint, no matter which Python is installed – missing Qt libraries on Debian are detected again, and every build is test-started before packing.
- **No more silent start failures:** if the app can't start, it now says so and writes `last-start.log` in the config folder – send that file and the bug can be found.
- **Your own AI: pick local models:** the model dropdown now lists your installed local models – choose one instead of typing the name, or still type your own.

## v1.7.2 – 2026-11-08

- **Safer plugins:** number settings of a plugin always stay inside their min/max, even after editing the config by hand (Options → General → Plugins).
- **New in the plugin store:** Shocker – OpenShock + PiShock control by ArcticTechy.
- **Note:** Slim Chatbox no longer works in VRChat since Unity 6.
- **Small fix:** the RAM box on the Hardware card no longer stretches.

## v1.7.1 – 2026-11-03

- **Windows: GPU values fixed, no extra software for AMD** – usage, VRAM, watts and temperature now work on AMD and Intel cards, every card with its own numbers.
- **New GPU info + box:** hot spot, VRAM temperature, fan and clocks for both cards.
- **New Network box:** download and upload speed in the chatbox.
- **Small but nice:** Parameter log is now under Clear chatbox on every page, RAM type detected or typed by hand, Fahrenheit.

## v1.7.0 – 2026-10-20

- **Windows: Speech to Text works with more microphones** – mics that only run at 48000 / 44100 Hz (e.g. Pico, Virtual Desktop or Steam streaming mic) are no longer rejected.
- **Tidied up behind the scenes:** old unused files removed, new architecture overview for developers.

## v1.6.9 – 2026-10-19

- **Advanced mode fits small windows:** Blocks, Avatar and Variables sit behind tabs, side panels fold away by themselves when space runs out.
- **No more sideways scrolling** on Options, Plugins and Textbox – buttons and tiles wrap onto the next line.

## v1.6.8 – 2026-10-18

- **Logic gates on the node canvas:** new **AND / OR / NOR / NOT** blocks combine conditions – e.g. show the song only while music plays **and** you are **not** AFK. A switch flips the result (AND → NAND).

## v1.6.7 – 2026-10-08

- **Clear and aur fix** 

## v1.6.6 – 2026-10-06

- **Smoother chatbox:** All in one can **scroll** to the next string like the Star Wars intro, the Custom Box can **blink, load or rotate**, and **↑** in the text field brings back your last message.
- **Parameter log** (Options → OSC): see live which OSC parameters your avatar sends – in its own window, the app keeps working.
- **AI translation set up in one click:** Claude Code, Gemini & Codex install right in the app; only ready services show up in To Text.
- **Windows: update straight from the app**, plus fixes: Lingva is out of the fallback chain (faster), switching off clears the chatbox reliably, new **🧹 Clear chatbox** button.

## v1.6.5 – 2026-10-01

- **Translate with an AI:** local with **Ollama** (offline, install button + model choice) or online with **Claude**, **Gemini** or **ChatGPT** using your normal login – or your own AI.
- **Favorite services:** mark them with ★ – the dropdown in To Text then only shows your favorites, grouped into Translator / AI Translation.
- **Notification sound** (Options → OSC): when the chatbox appears or on translations / AFK – played by VRChat, the app (own .wav) or both, plus an optional avatar parameter for your own avatar sound.
- **Tidier Textbox page:** Translation has its own card, To Text is shorter.

## v1.6.4 – 2026-09-29

- **AppImage starts on Ubuntu 22.04 / Mint 21 for real now** – two more missing Qt libraries are included. Nothing changes in the app itself.

## v1.6.3 – 2026-09-29

- **Clear chatbox when there is nothing to send** (Options) – no more old text hanging around for 30 seconds. Your typed messages are never cleared.
- **Hide media while paused** in All in one: remove only the song parts, or pause the whole All in one.
- **Fix:** `🎵 {title} 🎵` no longer leaves `🎵 🎵` behind when nothing plays.
- **AppImage now runs on Ubuntu 22.04 / Mint 21 too** – it brings its own Python and the Qt libraries that are often missing.

## v1.6.2 – 2026-09-29

- **Translation fixed:** Lingva is broken everywhere right now – the app notices and falls back. Google is blocked less often, and there are two keyless LibreTranslate servers. **New default: translate.adminforge.de** – no key, no Google tracking.
- **Player volume in the chatbox:** `{volume}` / `{volume_db}` or one checkbox for `🔊 65%` (Linux).

## v1.6.1 – 2026-09-28

- **New in MediaPlay:** *Hide media while paused* – switch it on and a paused song disappears from the chatbox (or shows the ⏸ idle symbol). Off by default.
- **Advanced mode:** drag the side panels wider, and the Text field grows with long text instead of scrolling.

## v1.5.10 – 2026-09-27

- **Fix:** `{text_t2}` & co. now rotate through *all* texts of their own template – not just as many as the active template has.

## v1.5.9 – 2026-09-27

- **Up to 100 Personal Status texts** per template (was 20) – perfect for random quotes.
- **Pick your CPU temp sensor** in the Hardware card when the automatic one shows the wrong value.
- **New:** `{ram_used}` / `{vram_used}` – just the numbers (`12/32GB`), without the percent.

## v1.5.8 – 2026-09-26

- **Search the plugin store:** type a name or `#tag`, pick a tag from the dropdown, or click a tag on a tile.
- **New in MediaPlay:** `{album}`, `{remaining}` (time left) and `{progress_percent}`.
- **New plugins in the store:** Life Stats (clock, countdown, weather, heart rate, text from files) and Linux Extras. The clock moved from World Stats to Life Stats – your settings come along.

## v1.5.7 – 2026-09-26

- **Plugins travel with your profile:** on/off and all plugin settings are saved per profile. A profile that needs a missing plugin offers to install it from the store.
- **Default profile, save on exit, import/export:** new installs start with *Default*, the active profile is saved when you close the app, and *Options › General › Profiles* exports a profile (plugin settings included) into one file to share or back up.
- **For plugin authors:** `"headless": false` in `plugin.json` keeps a plugin out of terminal mode.

## v1.5.6 – 2026-09-26

- **Max length for lyrics:** new slider under *Lyrics* – long lines get shortened, so your songbar, box frame and slim characters no longer get cut off. Default: no limit.
- **AppImage works on Python 3.12, 3.13 and 3.14** – Ubuntu 24.04 / Mint 22 no longer need an extra Python 3.14.

## v1.5.5 – 2026-09-24

- **Start with a profile:** `osc-dreamchatbox --profile="Gaming"` – works for the window and `--headless`. Without it, your last profile is loaded.
- **New preset example:** "ERP please ?" is now "Cuddles please? 🥺" – existing configs are updated too, unless you changed that preset yourself.

## v1.5.4 – 2026-09-22

- **Terminal mode.** Run the chatbox without the window at less than half the memory – *Options › General › Start in terminal mode*. Commands for profiles, plugins, Speech to Text and Two-way; `DCB-help` lists them.
- **Profiles:** 💾 next to the dropdown saves right away, 🗑 in the list deletes; *Save as new profile …* is the first entry.
- **Smaller AppImage updates** (only the changed parts are downloaded), the first message already carries your hardware values, and menus are no longer see-through on the AUR build under KDE.

## v1.5.3 – 2026-09-22

- **Profiles.** Save complete setups (Gaming, Music, Translation …) and switch between them in the sidebar with one click.
- **One-click conversation layout.** In Two-way translation: your translated sentence, a separator, and what the others said plus its translation – together in one chatbox message.

## v1.5.2 – 2026-09-21

- **Two-way translation.** The app listens to the other players and shows what they say in your language — only VRChat if you like (music stays out, Linux), optionally into the chatbox via `{2wayin}` / `{2wayout}`.
- **Custom translation service.** Paste the API call (curl) or command of any translator you run, or pick a file.
- **LibreTranslate:** *Custom server* can be picked again, and *Installation* opens the setup guide.
- **Correct GPU name** on PCs with an NVIDIA and an AMD card.

## v1.5.1 – 2026-09-20

- **Pick your graphics card.** Have more than one? The Hardware card now lists them, so it stops reporting on the Radeon inside your CPU when you meant the real one.
- **Two cards at once.** Switch on *Second GPU*, pick it, and it gets its own values — either on its own line or all in one line with the first.
- **New placeholders** `{gpu2_name}`, `{gpu2_usage}`, `{gpu2_temp}`, `{gpu2_power}`, `{vram2_usage}` for your own layouts, All in one and the node canvas.

## v1.5.0 – 2026-09-19

- **Emoji show up again** — the picker no longer has empty cells, and the preview stops dropping icons the box line contains.
- **No emoji font installed?** The start says so, with the command for your distro instead of a blank grid.

## v1.4.9 – 2026-09-17

- **The window opens in a third of a second** instead of four.
- **Options is sorted into three tabs:** General, OSC and Design.
- **New Highlights button** — what changed, in a few lines. The full changelog is one click further.

## v1.4.8 – 2026-09-08

- **Nicer plugin pages in the store:** longer descriptions with headings, bullets and links.
- **Unity prefab links:** plugins can link their avatar prefab, shown as a button right in the store.
- **Plugin cards you can rearrange**, where the plugin allows it.

## v1.4.7 – 2026-08-29

- **AFK status:** the chatbox can notice when you take the headset off — or you switch it on yourself. Three texts to choose from and an optional timer.
- **Five more lyrics sources** next to LRCLIB, so more songs get synced lyrics.

## v1.4.6 – 2026-08-28

- **Windows: much less lag.** The Hardware card no longer scans the registry every two seconds.
- **Performance check** you can switch on if the app ever feels slow, to see where the time goes.

## v1.4.5 – 2026-08-26

- **Personal Status can run its texts in order** instead of randomly.
- **Pride and country flags** in the icon picker, searchable in English and German.
- **Tidier Hardware settings**, laid out as a grid instead of one long column.

## v1.4.4 – 2026-08-26

- **Pick which player the song line comes from** — no more wrong player winning.
- **Live preview** in the MediaPlay card.
- **FPS moved into the World Stats plugin** — nothing lost, just in one place.

## v1.4.3 – 2026-08-22

- **FPS setup finds its folder by itself.**
- **The mouse wheel scrolls the page** instead of changing the dropdown under it.
- Punctuation you type is no longer swallowed.

## v1.4.2 – 2026-08-21

- **A microphone list you can actually read**, grouped into microphones and virtual sources.
- **Microphone test with a level meter**, so you can see the app hears you.
- **Sensitivity settings** for Speech to Text.

## v1.4.1 – 2026-08-17

- **Speech to Text no longer crashes the app.**
- **Placeholders suggest themselves while you type.**
- Search boxes in Advanced mode and the "+" menu.

## v1.4.0 – 2026-08-10

- **Advanced mode:** build your All-in-one text visually on a node canvas.
- **Talk to your avatar:** read avatar parameters, react to hotkeys, notice when VRChat starts.
- **One-click plugin updates** in the Installed list.

## v1.3.2 – 2026-08-03

- **Custom Box:** a frame around the whole chatbox, with templates and a live clock.
- **Over a thousand emojis** in the picker.
- **Small superscript and subscript letters** for chatbox text.

## v1.3.1 – 2026-08-03

- **Instant send:** VRChat shows your text right away instead of a few seconds later.
- **LibreTranslate Online** — translation with nothing to install.
- A fresh install starts with example status texts.

## v1.3.0 – 2026-08-02

- **Windows support** — natively on Windows 10/11, same features as on Linux.
- Uninstall button for plugins.

## v1.2.0 – 2026-07-29

- **Plugins:** extra features you can add when you need them — the first one is World Stats.
- **Plugin store** (v1.2.1) with one-click install and updates.
