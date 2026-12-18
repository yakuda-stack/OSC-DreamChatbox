"""
ui/tray.py - system tray icon: minimize/close to tray, start in tray.

Options -> General -> Window. Three app-wide switches (core/profiles.py
keeps them out of profiles):
    minimize_to_tray        the minimize button hides the window
    close_to_tray           the X button hides the window, Quit is in
                            the tray menu
    start_minimized_to_tray the window stays hidden at start (handy
                            with autostart)

Created in osc_dreamchatbox._run_window(), never in terminal mode.
Some desktops have no tray (plain GNOME without the AppIndicator
extension) - then every switch does nothing and the window behaves
as before, so the app can never end up invisible.
"""

from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

MINIMIZE_KEY = "minimize_to_tray"
CLOSE_KEY = "close_to_tray"
START_KEY = "start_minimized_to_tray"
KEYS = (MINIMIZE_KEY, CLOSE_KEY, START_KEY)


def available():
    return QSystemTrayIcon.isSystemTrayAvailable()


class TrayIcon:
    def __init__(self, win, icon):
        self.win = win
        self._hint_shown = False
        self.icon = QSystemTrayIcon(icon, win)
        self.icon.setToolTip(win.windowTitle())
        self.menu = QMenu(win)
        self.act_toggle = self.menu.addAction("Show window")
        self.act_toggle.triggered.connect(self.toggle_window)
        self.menu.addSeparator()
        self.act_quit = self.menu.addAction("Quit")
        self.act_quit.triggered.connect(self.quit_app)
        self.menu.aboutToShow.connect(self._update_menu)
        self.icon.setContextMenu(self.menu)
        self.icon.activated.connect(self._on_activated)
        self.update_visibility()

    def enabled(self, key):
        return bool(self.win.cfg.get(key, False)) and available()

    def update_visibility(self):
        self.icon.setVisible(
            available() and any(self.win.cfg.get(k, False) for k in KEYS))

    def start_hidden(self):
        if not self.enabled(START_KEY):
            return False
        self.icon.setVisible(True)
        self.win.log("Started minimized to tray")
        return True

    def hide_to_tray(self):
        self.icon.setVisible(True)
        self.win.hide()
        if not self._hint_shown:
            self._hint_shown = True
            self.icon.showMessage(
                self.win.windowTitle(),
                "Still running in the tray. Right-click the icon to quit.",
                QSystemTrayIcon.MessageIcon.Information, 3000)

    def restore(self):
        self.win.showNormal()
        self.win.raise_()
        self.win.activateWindow()

    def toggle_window(self):
        if self.win.isVisible() and not self.win.isMinimized():
            self.hide_to_tray()
        else:
            self.restore()

    def quit_app(self):
        self.win.quit_app()
        QApplication.quit()

    def _update_menu(self):
        shown = self.win.isVisible() and not self.win.isMinimized()
        self.act_toggle.setText("Hide window" if shown else "Show window")

    def _on_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger,
                      QSystemTrayIcon.ActivationReason.DoubleClick):
            self.toggle_window()
