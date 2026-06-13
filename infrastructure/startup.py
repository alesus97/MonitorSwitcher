from __future__ import annotations

import os
import sys
from pathlib import Path
import subprocess

STARTUP_BAT_NAME = "SwitchMonitorInput.bat"


def get_startup_folder() -> Path:
    appdata = os.environ.get("APPDATA", "")
    return Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"


def is_startup_enabled() -> bool:
    return (get_startup_folder() / STARTUP_BAT_NAME).exists()


def pythonw_from_executable(exe: str) -> str:
    p = Path(exe)

    if p.name.lower() == "python.exe":
        pythonw = p.with_name("pythonw.exe")
        if pythonw.exists():
            return str(pythonw)

    return str(p)


def set_startup_enabled(enable: bool, start_minimized: bool, entry_script: Path):
    startup_dir = get_startup_folder()
    bat_path = startup_dir / STARTUP_BAT_NAME

    try:
        startup_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        return False, f"Impossibile creare/accesso Startup folder:\n{startup_dir}\n{e}"

    if not enable:
        try:
            if bat_path.exists():
                bat_path.unlink()
            return True, "Avvio con Windows disabilitato."
        except Exception as e:
            return False, f"Impossibile rimuovere file di startup:\n{bat_path}\n{e}"

    exe = pythonw_from_executable(sys.executable)
    args = "--start-minimized" if start_minimized else ""

    content = (
        "@echo off\n"
        f'cmd /c ""{exe}" "{entry_script}" {args}"\n'
    )

    try:
        bat_path.write_text(content, encoding="utf-8")

        # test immediato (safe)
        subprocess.Popen(
            ["cmd", "/c", str(bat_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )

        return True, f"Avvio con Windows abilitato.\nCreato: {bat_path}"
    except Exception as e:
        return False, f"Impossibile scrivere file di startup:\n{bat_path}\n{e}"