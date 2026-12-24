# Build the Windows .exe yourself

🇬🇧 [English](#-english) · 🇩🇪 [Deutsch](#-deutsch)

> **Just want to use the app?** Download the finished setup from the [releases page](https://github.com/yakuda-stack/OSC-DreamChatbox/releases).
>
> **Linux?** No build needed, one command is enough:
> ```bash
> curl -sL https://raw.githubusercontent.com/yakuda-stack/OSC-DreamChatbox/main/install.sh | bash
> ```

---

## 🇬🇧 English

### 1. Install the tools (once)

Open **PowerShell** and run:

```powershell
winget install -e --id Git.Git
winget install -e --id Python.Python.3.13
winget install -e --id Microsoft.VCRedist.2015+.x64
winget install -e --id JRSoftware.InnoSetup
```

Then **close PowerShell and open a new one**, otherwise `git` and `py` are not found.

**Or download them by hand:**

| Download | Note |
|---|---|
| [Git](https://git-scm.com/download/win) | downloads the source code |
| [Python](https://www.python.org/downloads/windows/) | 3.11 – 3.14, tick *Add python.exe to PATH* during setup |
| [Visual C++ Redistributable (x64)](https://aka.ms/vs/17/release/vc_redist.x64.exe) | direct download from Microsoft |
| [Inno Setup](https://jrsoftware.org/isdl.php) | builds the `setup.exe` |

⚠️ Do **not** use Python from the Microsoft Store, builds made with it tend to fail.

### 2. Download the source code

```powershell
cd $HOME
git clone https://github.com/yakuda-stack/OSC-DreamChatbox.git
cd OSC-DreamChatbox
```

### 3. Build

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\packaging\windows\make-release.ps1
```

- The first line allows the build script to run. It only applies to **this** PowerShell window, so run it again whenever you open a new one.
- The script installs everything else by itself (in its own `.build-venv` folder, not system-wide). The first build takes a few minutes.

### 4. Start

The finished files are in the `dist` folder:

| File | What it is |
|---|---|
| `OSC-DreamChatbox-<version>-setup.exe` | Installer (recommended) |
| `OSC-DreamChatbox-<version>-portable.exe` | Single file, runs without installing, starts slower |

### Update to a newer version

No new `git clone` needed, open PowerShell and run:

```powershell
cd $HOME\OSC-DreamChatbox
git pull
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\packaging\windows\make-release.ps1 -SkipDeps
```

`-SkipDeps` skips installing the packages again, so the build is faster. **Do not use it for the very first build**, the packages are still missing then.

Your settings are in `%APPDATA%\OSC-DreamChatbox` and stay untouched.

### Problems?

| Problem | Solution |
|---|---|
| `running scripts is disabled on this system` | Run the `Set-ExecutionPolicy` line from step 3 in the same window |
| `git` or `py` not found | Open a new PowerShell window |
| `No module named PyInstaller` or another module is missing | Build once **without** `-SkipDeps` |
| `ISCC.exe nicht gefunden`, no `setup.exe` | Install Inno Setup from step 1, open a new PowerShell window, build again |
| `MSVCP140.dll was not found` | Install the VC++ package from step 1, then build again |
| The app closes right away | Run `.\packaging\windows\build-exe.ps1` and start `dist\OSC-DreamChatbox\OSC-DreamChatbox.exe`, the error then shows in the console window |
| Antivirus blocks the file | Self-built files are not signed. Use the `setup.exe` instead of the `portable.exe` |

More details: [packaging/windows/README-BUILD.md](packaging/windows/README-BUILD.md) · Help: [Discord](https://discord.gg/ShNKvvZu74)

---

## 🇩🇪 Deutsch

### 1. Programme installieren (einmalig)

**PowerShell** öffnen und eingeben:

```powershell
winget install -e --id Git.Git
winget install -e --id Python.Python.3.13
winget install -e --id Microsoft.VCRedist.2015+.x64
winget install -e --id JRSoftware.InnoSetup
```

Danach **PowerShell schließen und neu öffnen**, sonst werden `git` und `py` nicht gefunden.

**Oder von Hand herunterladen:**

| Download | Hinweis |
|---|---|
| [Git](https://git-scm.com/download/win) | lädt den Quellcode herunter |
| [Python](https://www.python.org/downloads/windows/) | 3.11 – 3.14, bei der Installation Haken bei *Add python.exe to PATH* |
| [Visual C++ Redistributable (x64)](https://aka.ms/vs/17/release/vc_redist.x64.exe) | direkter Download von Microsoft |
| [Inno Setup](https://jrsoftware.org/isdl.php) | baut die `setup.exe` |

⚠️ **Nicht** das Python aus dem Microsoft Store nehmen, damit schlägt der Build oft fehl.

### 2. Quellcode herunterladen

```powershell
cd $HOME
git clone https://github.com/yakuda-stack/OSC-DreamChatbox.git
cd OSC-DreamChatbox
```

### 3. Bauen

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\packaging\windows\make-release.ps1
```

- Die erste Zeile erlaubt das Ausführen des Build-Skripts. Sie gilt nur für **dieses** PowerShell-Fenster, also in jedem neuen Fenster wieder eingeben.
- Das Skript installiert den Rest selbst (in einen eigenen Ordner `.build-venv`, nicht systemweit). Der erste Build dauert ein paar Minuten.

### 4. Starten

Die fertigen Dateien liegen im Ordner `dist`:

| Datei | Was ist das |
|---|---|
| `OSC-DreamChatbox-<version>-setup.exe` | Installer (empfohlen) |
| `OSC-DreamChatbox-<version>-portable.exe` | Einzelne Datei, läuft ohne Installation, startet langsamer |

### Auf eine neue Version aktualisieren

Kein neues `git clone` nötig, einfach PowerShell öffnen und eingeben:

```powershell
cd $HOME\OSC-DreamChatbox
git pull
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\packaging\windows\make-release.ps1 -SkipDeps
```

`-SkipDeps` installiert die Pakete nicht noch einmal, dadurch geht der Build schneller. **Nicht beim allerersten Build benutzen**, da fehlen die Pakete noch.

Deine Einstellungen liegen in `%APPDATA%\OSC-DreamChatbox` und bleiben erhalten.

### Probleme?

| Problem | Lösung |
|---|---|
| `Die Ausführung von Skripts ist auf diesem System deaktiviert` | Die Zeile `Set-ExecutionPolicy` aus Schritt 3 im selben Fenster eingeben |
| `git` oder `py` nicht gefunden | Neues PowerShell-Fenster öffnen |
| `No module named PyInstaller` oder ein anderes Modul fehlt | Einmal **ohne** `-SkipDeps` bauen |
| `ISCC.exe nicht gefunden`, keine `setup.exe` | Inno Setup aus Schritt 1 installieren, neues PowerShell-Fenster öffnen, neu bauen |
| `MSVCP140.dll was not found` | VC++-Paket aus Schritt 1 installieren, dann neu bauen |
| App schließt sich sofort | `.\packaging\windows\build-exe.ps1` ausführen und `dist\OSC-DreamChatbox\OSC-DreamChatbox.exe` starten, dann steht der Fehler im Konsolenfenster |
| Virenscanner blockiert die Datei | Selbst gebaute Dateien sind nicht signiert. Die `setup.exe` statt der `portable.exe` nehmen |

Mehr Details (Englisch): [packaging/windows/README-BUILD.md](packaging/windows/README-BUILD.md) · Hilfe: [Discord](https://discord.gg/ShNKvvZu74)
