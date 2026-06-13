from __future__ import annotations
from app.hotkeys import HotkeyService

import argparse
from pathlib import Path

# local import fallbacks
try:
    from models import AppState
    from controller import AppController
    from state_store import StateStore
    from app_window import SwitchAppWindow
    from tray import TrayService
except Exception:  # pragma: no cover
    from app.models import AppState  # type: ignore
    from app.controller import AppController  # type: ignore
    from persistence.state_store import StateStore  # type: ignore
    from ui.app_window import SwitchAppWindow  # type: ignore
    from infrastructure.tray import TrayService  # type: ignore

import sys
import os


def parse_args():
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument('--start-minimized', action='store_true')
    return p.parse_args()


def main():
    args = parse_args()

    # --- Stato & Controller ---
    store = StateStore(Path('switch_input_state.json'))
    state = AppState.from_dict(store.load())
    controller = AppController(state, store)

    # --- Hotkeys globali ---
    hotkeys = HotkeyService(
        on_fisso=lambda: controller.switch_to(state.monitor1_fisso_value),
        on_lavoro=lambda: controller.switch_to(state.monitor1_lavoro_value),
        on_toggle=controller.toggle,
        enabled=True,
    )
    hotkeys.start()

    tray_service = None
    app = None  # referenza per on_open/on_exit

    def on_open():
        if app:
            app.show_window()

    def on_toggle():
        controller.toggle()

    def on_exit():
        # Chiusura ordinata di servizi e UI
        try:
            if tray_service:
                tray_service.stop()
        except Exception:
            pass
        try:
            hotkeys.stop()
        except Exception:
            pass
        try:
            if app:
                app.destroy()
        except Exception:
            pass
        # Uscita esplicita
        sys.exit(0)

    # --- Tray (opzionale) ---
    if getattr(state, 'enable_tray', True):
        tray_service = TrayService(on_open=on_open, on_toggle=on_toggle, on_exit=on_exit)
        tray_service.start()

    # --- UI ---
    app = SwitchAppWindow(controller, state, tray_service=tray_service)

    # Assicura che la X della finestra richiami la chiusura ordinata
    try:
        app.protocol("WM_DELETE_WINDOW", on_exit)
    except Exception:
        pass

    if args.start_minimized or getattr(state, 'start_minimized', False):
        app.withdraw()

    app.mainloop()


if __name__ == '__main__':
    main()