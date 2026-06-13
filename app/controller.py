from __future__ import annotations
from pathlib import Path
from tkinter import messagebox

# local import fallbacks (support both flat and package layout)
try:
    from switcher import Switcher
    from targets import build_target_string
    from controlmymonitor import ControlMyMonitorClient
    from startup import set_startup_enabled
except Exception:  # pragma: no cover
    from domain.switcher import Switcher  # type: ignore
    from domain.targets import build_target_string  # type: ignore
    from infrastructure.controlmymonitor import ControlMyMonitorClient  # type: ignore
    from infrastructure.startup import set_startup_enabled  # type: ignore


class AppController:
    def __init__(self, app_state, store):
        self.app_state = app_state
        self.store = store

        # Toggle per Monitor 1 (usiamo i campi nuovi)
        self.switcher = Switcher(
            int(self.app_state.monitor1_fisso_value),
            int(self.app_state.monitor1_lavoro_value),
            int(self.app_state.last_value),
        )

        # Toggle per Monitor 2 (indipendente)
        self.switcher2 = Switcher(
            int(getattr(self.app_state, "monitor2_fisso_value", 0)),
            int(getattr(self.app_state, "monitor2_lavoro_value", 0)),
            int(getattr(self.app_state, "monitor2_last_value", 0)),
        )

    def save_state(self):
        self.store.apply(self.app_state.to_dict())

    def iter_targets(self):
        targets = build_target_string(
            self.app_state.dual_mode,
            self.app_state.monitor1_target,
            self.app_state.monitor2_target,
        )
        return [t.strip() for t in targets.split(';') if t.strip()]

    # ---------- Helpers ----------
    def _sync_switchers_from_state(self):
        # M1
        m1f = int(self.app_state.monitor1_fisso_value)
        m1l = int(self.app_state.monitor1_lavoro_value)
        self.switcher.value_a = m1f
        self.switcher.value_b = m1l
        if int(self.app_state.last_value) not in (m1f, m1l):
            self.app_state.last_value = m1f
            self.switcher.last_value = m1f

        # M2
        m2f = int(getattr(self.app_state, "monitor2_fisso_value", 0))
        m2l = int(getattr(self.app_state, "monitor2_lavoro_value", 0))
        self.switcher2.value_a = m2f
        self.switcher2.value_b = m2l
        m2last = int(getattr(self.app_state, "monitor2_last_value", 0))
        if m2last not in (m2f, m2l):
            new_last = 0 if (m2f == 0 and m2l == 0) else m2f
            self.app_state.monitor2_last_value = new_last
            self.switcher2.last_value = new_last

    def _set_input_single(self, target: str, value: int):
        client = ControlMyMonitorClient(self.app_state.exe_path)
        client.set_input(target, int(value))

    # ---------- Public API ----------
    def switch_to(self, value: int):
        """
        value è il valore del MONITOR 1 (monitor1_fisso_value/monitor1_lavoro_value).
        Se dual_mode attivo e il value corrisponde a M1 fisso/lavoro => invia anche M2.
        """
        try:
            self._sync_switchers_from_state()

            m1f = int(self.app_state.monitor1_fisso_value)
            m1l = int(self.app_state.monitor1_lavoro_value)

            # profilo determinato da valore M1
            if int(value) == m1f:
                profile = "fisso"
            elif int(value) == m1l:
                profile = "lavoro"
            else:
                profile = None

            if bool(self.app_state.dual_mode) and profile is not None:
                # dual: invio per M1 e M2 con valori rispettivi
                v1 = m1f if profile == "fisso" else m1l
                v2 = int(self.app_state.monitor2_fisso_value) if profile == "fisso" else int(self.app_state.monitor2_lavoro_value)

                # se M2 non è configurato, blocca con messaggio chiaro
                if v2 == 0:
                    messagebox.showerror("Errore", "Dual attivo ma Monitor 2 non è configurato (valori 0).")
                    return

                pairs = [
                    (self.app_state.monitor1_target, v1),
                    (self.app_state.monitor2_target, v2),
                ]
                for target, v in pairs:
                    self._set_input_single(target, v)

                # Aggiorna stato/toggle
                self.switcher.update(v1)
                self.app_state.last_value = v1

                self.switcher2.update(v2)
                self.app_state.monitor2_last_value = v2
            else:
                # single: invio SOLO su Monitor 1
                self._set_input_single(self.app_state.monitor1_target, int(value))

                self.switcher.update(int(value))
                self.app_state.last_value = int(value)

            self.save_state()

        except FileNotFoundError as e:
            messagebox.showerror(
                "ControlMyMonitor non trovato",
                "Non trovo ControlMyMonitor.exe.\n\n"
                f"Percorso attuale:\n{e}\n\n"
                "Vai in Impostazioni e seleziona il percorso corretto\n"
                "oppure copia ControlMyMonitor.exe nella cartella del progetto."
            )
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante lo switch:\n{e}")

    def toggle(self):
        self._sync_switchers_from_state()
        self.switch_to(self.switcher.next())

    # ----- Nuovi: comandi dedicati al Monitor 2 (quando dual_mode è OFF) -----
    def switch_monitor2_to(self, value: int):
        """Switch SOLO Monitor 2 (usa monitor2_target + value)."""
        try:
            self._sync_switchers_from_state()

            m2f = int(getattr(self.app_state, "monitor2_fisso_value", 0))
            m2l = int(getattr(self.app_state, "monitor2_lavoro_value", 0))

            if m2f == 0 or m2l == 0:
                messagebox.showerror("Errore", "Monitor 2 non è configurato (valori 0).")
                return

            if int(value) not in (m2f, m2l):
                messagebox.showerror("Errore", f"Valore non valido per Monitor 2: {value}")
                return

            self._set_input_single(self.app_state.monitor2_target, int(value))

            self.switcher2.update(int(value))
            self.app_state.monitor2_last_value = int(value)
            self.save_state()

        except FileNotFoundError as e:
            messagebox.showerror(
                "ControlMyMonitor non trovato",
                "Non trovo ControlMyMonitor.exe.\n\n"
                f"Percorso attuale:\n{e}\n\n"
                "Vai in Impostazioni e seleziona il percorso corretto\n"
                "oppure copia ControlMyMonitor.exe nella cartella del progetto."
            )
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante lo switch (Monitor 2):\n{e}")

    def toggle_monitor2(self):
        self._sync_switchers_from_state()
        self.switch_monitor2_to(self.switcher2.next())

    def apply_startup_settings(self):
        """Create/remove the Startup .bat based on state."""
        here = Path(__file__).resolve()
        entry_script = None
        for parent in (here.parent, *here.parents):
            p = parent / 'main.py'
            if p.exists():
                entry_script = p
                break
        if entry_script is None:
            entry_script = Path('main.py').resolve()

        ok, msg = set_startup_enabled(
            enable=bool(self.app_state.start_with_windows),
            start_minimized=bool(self.app_state.start_minimized),
            entry_script=entry_script,
        )
        if not ok:
            messagebox.showerror('Startup', msg)
        return ok, msg
