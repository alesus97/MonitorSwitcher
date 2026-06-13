from __future__ import annotations

import threading
from typing import Callable, Optional

from pynput import keyboard


class HotkeyService:
    """
    Global hotkeys:
      - Ctrl+1 -> on_fisso
      - Ctrl+2 -> on_lavoro
      - Ctrl+T -> on_toggle
    """

    def __init__(
        self,
        on_fisso: Callable[[], None],
        on_lavoro: Callable[[], None],
        on_toggle: Callable[[], None],
        enabled: bool = True,
    ):
        self._on_fisso = on_fisso
        self._on_lavoro = on_lavoro
        self._on_toggle = on_toggle
        self._enabled = enabled

        self._listener: Optional[keyboard.GlobalHotKeys] = None
        self._thread: Optional[threading.Thread] = None

    def start(self):
        if not self._enabled:
            return

        # Nota: <ctrl> funziona con ctrl sinistro e destro
        hotkeys = {
            "<ctrl>+1": self._safe(self._on_fisso),
            "<ctrl>+2": self._safe(self._on_lavoro),
            "<ctrl>+<alt>+t": self._safe(self._on_toggle),
        }

        self._listener = keyboard.GlobalHotKeys(hotkeys)
        self._thread = threading.Thread(target=self._listener.run, daemon=True)
        self._thread.start()

    def stop(self):
        if self._listener:
            try:
                self._listener.stop()
            except Exception:
                pass
        self._listener = None

    @staticmethod
    def _safe(fn: Callable[[], None]):
        def wrapper():
            try:
                fn()
            except Exception:
                # Evita crash del listener per eccezioni
                pass

        return wrapper