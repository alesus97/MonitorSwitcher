from __future__ import annotations
from dataclasses import dataclass, fields
from pathlib import Path

def default_controlmymonitor_path() -> str:
    """Default path: ControlMyMonitor.exe next to this project (same folder as main.py)."""
    here = Path(__file__).resolve()
    for parent in (here.parent, *here.parents):
        if (parent / 'main.py').exists():
            return str(parent / 'ControlMyMonitor.exe')
    return str(here.parent / 'ControlMyMonitor.exe')

@dataclass
class AppState:
    # Tool path
    exe_path: str = default_controlmymonitor_path()

    # ===== Legacy (tenuti per compatibilità, ma NON usarli in UI/hotkeys) =====
    # pc_fisso_value: int = 15
    # pc_lavoro_value: int = 17
    last_value: int = 0  # usato come "monitor1_last_value"

    # ===== Dual monitor config =====
    dual_mode: bool = False
    monitor1_target: str = "Primary"
    monitor2_target: str = "Secondary"

    # ===== Per-monitor values =====
    monitor1_fisso_value: int = 0  # DP - Fisso
    monitor1_lavoro_value: int = 0  # HDMI - Lavoro
    monitor2_fisso_value: int = 0
    monitor2_lavoro_value: int = 0

    # ===== Per-monitor last value (per toggle indipendente) =====
    monitor2_last_value: int = 0

    # ===== App options =====
    enable_tray: bool = True
    start_minimized: bool = False
    start_with_windows: bool = False

    @classmethod
    def from_dict(cls, d: dict) -> 'AppState':
        """Builds state even if JSON is empty/incomplete; ignores unknown keys."""
        d = d or {}
        allowed = {f.name for f in fields(cls)}
        clean = {k: v for k, v in d.items() if k in allowed}

        if not clean.get('exe_path'):
            clean['exe_path'] = default_controlmymonitor_path()

        state = cls(**clean)  # type: ignore[arg-type]

        # Coerenza last_value (monitor1)
        m1f = int(state.monitor1_fisso_value)
        m1l = int(state.monitor1_lavoro_value)
        if int(state.last_value) not in (m1f, m1l):
            state.last_value = m1f

        # Coerenza monitor2_last_value
        m2f = int(state.monitor2_fisso_value)
        m2l = int(state.monitor2_lavoro_value)
        if int(state.monitor2_last_value) not in (m2f, m2l):
            # se M2 non è configurato (0/0), lascia 0; altrimenti metti fisso
            state.monitor2_last_value = 0 if (m2f == 0 and m2l == 0) else m2f

        return state

    def to_dict(self) -> dict:
        return {f.name: getattr(self, f.name) for f in fields(self)}