import threading
import pystray
from pystray import MenuItem

# local import fallback
try:
    from tray_icon import create_tray_icon
except Exception:
    from resources.tray_icon import create_tray_icon  # type: ignore


class TrayService:
    def __init__(self, on_open, on_toggle, on_exit):
        self.icon = pystray.Icon(
            'SwitchMonitorInput',
            create_tray_icon(),
            'Switch Monitor Input',
            pystray.Menu(
                MenuItem('Apri', lambda *_: on_open()),
                MenuItem('Toggle', lambda *_: on_toggle()),
                MenuItem('Esci', lambda *_: on_exit()),
            ),
        )

    def start(self):
        threading.Thread(target=self.icon.run, daemon=True).start()

    def stop(self):
        self.icon.stop()
