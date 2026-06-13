from __future__ import annotations

import subprocess
from pathlib import Path

VCP_INPUT_SELECT = '60'


class ControlMyMonitorClient:
    def __init__(self, exe_path: str):
        self.exe = Path(exe_path)

    def validate(self):
        if not self.exe.exists():
            raise FileNotFoundError(self.exe)

    def set_input(self, target: str, value: int):
        """Sets VCP code 60 (Input Select) to the given value for the target."""
        self.validate()
        cmd = [str(self.exe), '/SetValue', target, VCP_INPUT_SELECT, str(int(value))]
        # check=True raises CalledProcessError with stderr/stdout captured
        subprocess.run(cmd, check=True, capture_output=True, text=True)
