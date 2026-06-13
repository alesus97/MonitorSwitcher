import os
import subprocess
from pathlib import Path

import customtkinter as ctk
from tkinter import filedialog, messagebox


class TabSettings:
    def __init__(self, parent, app_state, controller, tab_switch):
        self.tab_switch = tab_switch
        self.app_state = app_state
        self.controller = controller

        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)

        # Use a scrollable frame so checkboxes are always reachable
        # Use a scrollable frame so checkboxes are always reachable
        scroll = ctk.CTkScrollableFrame(parent, corner_radius=14)
        scroll.grid(row=0, column=0, sticky='nsew', padx=12, pady=12)
        scroll.grid_columnconfigure(0, weight=1)

        # =================================================
        # DUAL MODE (SEZIONE IN EVIDENZA)
        # =================================================
        dual_card = ctk.CTkFrame(
            scroll,
            corner_radius=14,
            border_width=2,
            border_color="#7c3aed"  # viola evidenza
        )
        dual_card.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 0))
        dual_card.grid_columnconfigure(0, weight=1)

        # Vars dual + targets (spostate qui sopra, prima della UI)
        self.dual_var = ctk.BooleanVar(value=self.app_state.dual_mode)
        self.dual_var.trace_add("write", lambda *_: self._on_dual_mode_changed())

        self.m1_var = ctk.StringVar(value=self.app_state.monitor1_target)
        self.m2_var = ctk.StringVar(value=self.app_state.monitor2_target)

        # Header: titolo + switch grande
        dual_header = ctk.CTkFrame(dual_card, fg_color="transparent")
        dual_header.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 6))
        dual_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            dual_header,
            text="Dual mode",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        self.dual_switch = ctk.CTkSwitch(
            dual_header,
            text="",  # titolo già a sinistra
            variable=self.dual_var,
            progress_color="#7c3aed",
            button_color="#7c3aed",
            button_hover_color="#6d28d9"
        )
        self.dual_switch.grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(
            dual_card,
            text="Unico pulsante: commuta entrambi i monitor insieme.",
            text_color=("gray60", "gray70")
        ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 8))

        # Targets box (contenuto dual)
        dual_box = ctk.CTkFrame(dual_card, corner_radius=12)
        dual_box.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))
        dual_box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            dual_box,
            text="Target monitor",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 6))

        ctk.CTkLabel(
            dual_box,
            text="Monitor 1 target (es: Primary oppure \\\\.\\DISPLAY1\\Monitor0)",
            text_color=("gray60", "gray70")
        ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 4))

        self.m1_target_entry = ctk.CTkEntry(
            dual_box,
            textvariable=self.m1_var,
            height=38,
            corner_radius=10
        )
        self.m1_target_entry.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(
            dual_box,
            text="Monitor 2 target (es: Secondary oppure \\\\.\\DISPLAY2\\Monitor0)",
            text_color=("gray60", "gray70")
        ).grid(row=3, column=0, sticky="w", padx=12, pady=(0, 4))

        self.m2_target_entry = ctk.CTkEntry(
            dual_box,
            textvariable=self.m2_var,
            height=38,
            corner_radius=10
        )
        self.m2_target_entry.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 8))

        row_presets = ctk.CTkFrame(dual_box, corner_radius=10)
        row_presets.grid(row=5, column=0, sticky="ew", padx=12, pady=(0, 10))
        row_presets.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            row_presets,
            text="Usa Primary / Secondary",
            height=36,
            corner_radius=10,
            command=self.preset_primary_secondary
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=8)

        ctk.CTkButton(
            row_presets,
            text="Disattiva Dual mode (solo Monitor 1)",
            height=36,
            corner_radius=10,
            fg_color="#334155",
            hover_color="#1f2937",
            command=self.preset_single
        ).grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=8)

        # ===================== CARD (IMPOSTAZIONI GENERALI) =====================
        card = ctk.CTkFrame(scroll, corner_radius=14)
        card.grid(row=1, column=0, sticky='nsew', padx=14, pady=14)
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text='Impostazioni',
            font=ctk.CTkFont(size=14, weight='bold')
        ).grid(row=0, column=0, sticky='w', padx=14, pady=(12, 10))

        # =================================================
        # ControlMyMonitor.exe
        # =================================================
        ctk.CTkLabel(
            card,
            text='Percorso ControlMyMonitor.exe',
            text_color=('gray60', 'gray70')
        ).grid(row=1, column=0, sticky='w', padx=14, pady=(0, 6))

        row_exe = ctk.CTkFrame(card, corner_radius=12)
        row_exe.grid(row=2, column=0, sticky='ew', padx=14)
        row_exe.grid_columnconfigure(0, weight=1)

        self.exe_var = ctk.StringVar(value=self.app_state.exe_path)
        ctk.CTkEntry(
            row_exe,
            textvariable=self.exe_var,
            height=38,
            corner_radius=10
        ).grid(row=0, column=0, sticky='ew', padx=(10, 8), pady=10)

        ctk.CTkButton(
            row_exe,
            text='Sfoglia…',
            width=110,
            height=38,
            corner_radius=10,
            command=self.browse_exe
        ).grid(row=0, column=1, padx=(0, 10), pady=10)


        # =================================================
        # Values per monitor
        # =================================================
        values_box = ctk.CTkFrame(card, corner_radius=12)
        values_box.grid(row=3, column=0, sticky='ew', padx=14, pady=(14, 0))
        values_box.grid_columnconfigure((0, 1), weight=1)

        # ctk.CTkLabel(
        #     values_box,
        #     text='Valori input per monitor',
        #     font=ctk.CTkFont(size=13, weight='bold')
        # ).grid(row=0, column=0, columnspan=2, sticky='w', padx=12, pady=(10, 6))
        
        values_header = ctk.CTkFrame(values_box, fg_color="transparent")
        
        values_header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(10, 6))
        
        values_header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            values_header,
            text="Valori input per monitor",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        self.btn_edit_values = ctk.CTkButton(
            values_header,
            text="🔒 Modifica valori",
            width=160,
            height=32,
            corner_radius=10,
            fg_color="#334155",
            hover_color="#1f2937",
            command=self._toggle_values_edit
        )
        self.btn_edit_values.grid(row=0, column=1, sticky="e")
        
        
   


        # Vars (con fallback ai vecchi campi se mancano)
        m1_f = getattr(self.app_state, "monitor1_fisso_value", 0)
        m1_l = getattr(self.app_state, "monitor1_lavoro_value", 0)
        m2_f = getattr(self.app_state, "monitor2_fisso_value", 0)
        m2_l = getattr(self.app_state, "monitor2_lavoro_value", 0)

        self.m1_fisso_val = ctk.StringVar(value=str(m1_f))
        self.m1_lavoro_val = ctk.StringVar(value=str(m1_l))
        self.m2_fisso_val = ctk.StringVar(value=str(m2_f))
        self.m2_lavoro_val = ctk.StringVar(value=str(m2_l))
        
        


        # ---- Monitor 1 ----
        ctk.CTkLabel(values_box, text='Monitor 1 (DP/HDMI)', text_color=('gray60', 'gray70')).grid(
            row=1, column=0, sticky='w', padx=12, pady=(0, 4)
        )

        row_m1 = ctk.CTkFrame(values_box, corner_radius=10)
        row_m1.grid(row=2, column=0, sticky='ew', padx=12, pady=(0, 10))
        row_m1.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(row_m1, text='Fisso (DP)', text_color=('gray60', 'gray70')).grid(row=0, column=0, sticky='w', padx=10, pady=(10, 0))
        #ctk.CTkEntry(row_m1, textvariable=self.m1_fisso_val, height=34, corner_radius=10).grid(row=1, column=0, sticky='ew', padx=(10, 6), pady=(4, 10))
    
        self.e_m1_fisso = ctk.CTkEntry(row_m1, textvariable=self.m1_fisso_val, height=34, corner_radius=10)
        self.e_m1_fisso.grid(row=1, column=0, sticky='ew', padx=(10, 6), pady=(4, 10))


        ctk.CTkLabel(row_m1, text='Lavoro (HDMI)', text_color=('gray60', 'gray70')).grid(row=0, column=1, sticky='w', padx=10, pady=(10, 0))
        #ctk.CTkEntry(row_m1, textvariable=self.m1_lavoro_val, height=34, corner_radius=10).grid(row=1, column=1, sticky='ew', padx=(6, 10), pady=(4, 10))
        
        self.e_m1_lavoro = ctk.CTkEntry(row_m1, textvariable=self.m1_lavoro_val, height=34, corner_radius=10)
        self.e_m1_lavoro.grid(row=1, column=1, sticky='ew', padx=(6, 10), pady=(4, 10))


        # ---- Monitor 2 ----
        ctk.CTkLabel(values_box, text='Monitor 2 (DP/HDMI)', text_color=('gray60', 'gray70')).grid(
            row=1, column=1, sticky='w', padx=12, pady=(0, 4)
        )

        row_m2 = ctk.CTkFrame(values_box, corner_radius=10)
        row_m2.grid(row=2, column=1, sticky='ew', padx=12, pady=(0, 10))
        row_m2.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(row_m2, text='Fisso (DP)', text_color=('gray60', 'gray70')).grid(row=0, column=0, sticky='w', padx=10, pady=(10, 0))
        #ctk.CTkEntry(row_m2, textvariable=self.m2_fisso_val, height=34, corner_radius=10).grid(row=1, column=0, sticky='ew', padx=(10, 6), pady=(4, 10))
        self.e_m2_fisso = ctk.CTkEntry(row_m2, textvariable=self.m2_fisso_val, height=34, corner_radius=10)
        self.e_m2_fisso.grid(row=1, column=0, sticky='ew', padx=(10, 6), pady=(4, 10))


        ctk.CTkLabel(row_m2, text='Lavoro (HDMI)', text_color=('gray60', 'gray70')).grid(row=0, column=1, sticky='w', padx=10, pady=(10, 0))
        #ctk.CTkEntry(row_m2, textvariable=self.m2_lavoro_val, height=34, corner_radius=10).grid(row=1, column=1, sticky='ew', padx=(6, 10), pady=(4, 10))
        
        self.e_m2_lavoro = ctk.CTkEntry(row_m2, textvariable=self.m2_lavoro_val, height=34, corner_radius=10)
        self.e_m2_lavoro.grid(row=1, column=1, sticky='ew', padx=(6, 10), pady=(4, 10))
        
        
        
        # --- Monitor Values: read-only di default, edit solo con pulsante ---
        self._values_editing = False
        self._values_entries = [
            self.e_m1_fisso, self.e_m1_lavoro,
            self.e_m2_fisso, self.e_m2_lavoro
        ]

        self._set_values_editable(False)



        
        # =================================================
        # FocusOut apply (niente flicker, apply pulito)
        # =================================================

        for w in (
            row_m1.winfo_children()
            + row_m2.winfo_children()
            + [self.m1_target_entry, self.m2_target_entry]
        ):
            if isinstance(w, ctk.CTkEntry):
                self._bind_focus_apply(w)

        
        row_presets = ctk.CTkFrame(dual_box, corner_radius=10)
        row_presets.grid(row=5, column=0, sticky='ew', padx=12, pady=(0, 10))
        row_presets.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            row_presets,
            text='Usa Primary / Secondary',
            height=36,
            corner_radius=10,
            command=self.preset_primary_secondary
        ).grid(row=0, column=0, sticky='ew', padx=(0, 8), pady=8)

        ctk.CTkButton(
            row_presets,
            text='Disattiva dual (solo Monitor 1)',
            height=36,
            corner_radius=10,
            fg_color='#334155',
            hover_color='#1f2937',
            command=self.preset_single
        ).grid(row=0, column=1, sticky='ew', padx=(8, 0), pady=8)

        # =================================================
        # Tray / Startup
        # =================================================
        opts = ctk.CTkFrame(card, corner_radius=12)
        opts.grid(row=5, column=0, sticky='ew', padx=14, pady=(14, 0))
        opts.grid_columnconfigure(0, weight=1)

        self.tray_var = ctk.BooleanVar(value=bool(getattr(self.app_state, 'enable_tray', True)))
        self.min_var = ctk.BooleanVar(value=bool(getattr(self.app_state, 'start_minimized', False)))
        self.startup_var = ctk.BooleanVar(value=bool(getattr(self.app_state, 'start_with_windows', False)))

        ctk.CTkCheckBox(
            opts,
            text='Abilita Tray icon (chiudi → va in tray)',
            variable=self.tray_var
        ).grid(row=0, column=0, sticky='w', padx=12, pady=(10, 2))

        ctk.CTkCheckBox(
            opts,
            text='Avvia minimizzato in tray',
            variable=self.min_var
        ).grid(row=1, column=0, sticky='w', padx=12, pady=(6, 2))

        ctk.CTkCheckBox(
            opts,
            text='Avvia con Windows',
            variable=self.startup_var
        ).grid(row=2, column=0, sticky='w', padx=12, pady=(6, 10))

        # =================================================
        # Actions
        # =================================================
        actions = ctk.CTkFrame(card, corner_radius=12)
        actions.grid(row=6, column=0, sticky='ew', padx=14, pady=(14, 14))
        actions.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkButton(
            actions,
            text='Apri ControlMyMonitor',
            height=40,
            corner_radius=12,
            command=self.open_tool
        ).grid(row=0, column=0, sticky='ew', padx=(10, 8), pady=10)

        ctk.CTkButton(
            actions,
            text='Apri Startup folder',
            height=40,
            corner_radius=12,
            fg_color='#334155',
            hover_color='#1f2937',
            command=self.open_startup_folder
        ).grid(row=0, column=1, sticky='ew', padx=8, pady=10)

    
        ctk.CTkButton(
            actions,
            text='Test (fisso/lavoro)',
            height=40,
            corner_radius=12,
            fg_color='#7c3aed',
            hover_color='#6d28d9',
            command=self.test_switch
        ).grid(row=0, column=3, sticky='ew', padx=(8, 10), pady=10)

        # ===================== LIVE APPLY (3.2 + 3.3) =====================
        self._apply_job = None
        #self._startup_job = None

        # 3.2: apply live per EXE path
        self.exe_var.trace_add("write", lambda *_: self._on_exe_changed())

        # 3.2: apply live per valori monitor (debounced)
        self.m1_fisso_val.trace_add("write", lambda *_: self._schedule_apply())
        self.m1_lavoro_val.trace_add("write", lambda *_: self._schedule_apply())
        self.m2_fisso_val.trace_add("write", lambda *_: self._schedule_apply())
        self.m2_lavoro_val.trace_add("write", lambda *_: self._schedule_apply())

        # 3.2: apply live per target monitor (debounced)
        self.m1_var.trace_add("write", lambda *_: self._schedule_apply())
        self.m2_var.trace_add("write", lambda *_: self._schedule_apply())

        # 3.3: apply live per tray/min/startup
        self.tray_var.trace_add("write", lambda *_: self._on_tray_changed())
        self.min_var.trace_add("write", lambda *_: self._on_min_changed())
        self.startup_var.trace_add("write", lambda *_: self._on_startup_changed())
    
    
    
    
    # ===================== Handlers =====================
    def browse_exe(self):
        p = filedialog.askopenfilename(
            title='Seleziona ControlMyMonitor.exe',
            filetypes=[('Executable', '*.exe'), ('All files', '*.*')]
        )
        if p:
            self.exe_var.set(p)

    def preset_primary_secondary(self):
        self.m1_var.set('Primary')
        self.m2_var.set('Secondary')
        self.dual_var.set(True)

    def preset_single(self):
        self.dual_var.set(False)

    def open_tool(self):
        exe = Path(self.exe_var.get().strip('" '))
        if not exe.exists():
            messagebox.showerror(
                'Errore',
                f'ControlMyMonitor.exe non trovato:\n{exe}'
            )
            return
        subprocess.Popen([str(exe)], close_fds=True)

    def open_startup_folder(self):
        p = Path(os.environ.get('APPDATA', '')) / 'Microsoft' / 'Windows' / 'Start Menu' / 'Programs' / 'Startup'
        p.mkdir(parents=True, exist_ok=True)
        os.startfile(str(p))

    def _on_dual_mode_changed(self):
        self.app_state.dual_mode = bool(self.dual_var.get())
        self.controller.save_state()

        # refresh immediato della tab Switch
        if self.tab_switch:
            self.tab_switch.refresh()

    def test_switch(self):
        try:
            m1f = int(self.m1_fisso_val.get().strip())
            m1l = int(self.m1_lavoro_val.get().strip())
        except Exception:
            messagebox.showerror('Errore', 'Valori Monitor 1 non validi (devono essere interi).')
            return

        # test: fisso -> lavoro (usa il valore del monitor 1, il controller mapperà anche il monitor 2 se dual)
        self.controller.switch_to(m1f)
        self.controller.switch_to(m1l)

    def apply(self):
        try:
            m1f = int(self.m1_fisso_val.get().strip())
            m1l = int(self.m1_lavoro_val.get().strip())
            m2f = int(self.m2_fisso_val.get().strip())
            m2l = int(self.m2_lavoro_val.get().strip())
        except Exception:
            messagebox.showerror('Errore', 'Valori monitor non validi (devono essere interi).')
            return

        if m1f == m1l:
            messagebox.showerror('Errore', 'Monitor 1: i due valori devono essere diversi.')
            return

        # Se dual è attivo, richiedi M2 valido
        dual = bool(self.dual_var.get())
        if dual:
            if m2f == 0 or m2l == 0:
                messagebox.showerror('Errore', 'Dual attivo: imposta anche i valori del Monitor 2 (X/Y).')
                return
            if m2f == m2l:
                messagebox.showerror('Errore', 'Monitor 2: i due valori devono essere diversi.')
                return

        self.app_state.exe_path = self.exe_var.get().strip()

        # ✅ salva i nuovi valori per monitor
        self.app_state.monitor1_fisso_value = m1f
        self.app_state.monitor1_lavoro_value = m1l
        self.app_state.monitor2_fisso_value = m2f
        self.app_state.monitor2_lavoro_value = m2l

        # (opzionale) aggiorna anche i vecchi per compatibilità
        # self.app_state.pc_fisso_value = m1f
        # self.app_state.pc_lavoro_value = m1l

        self.app_state.dual_mode = dual
        self.app_state.monitor1_target = self.m1_var.get().strip()
        self.app_state.monitor2_target = self.m2_var.get().strip()

        self.app_state.enable_tray = bool(self.tray_var.get())
        self.app_state.start_minimized = bool(self.min_var.get())
        self.app_state.start_with_windows = bool(self.startup_var.get())

        # ✅ allinea toggle ai valori del monitor 1 (15/17)
        self.controller.switcher.value_a = m1f
        self.controller.switcher.value_b = m1l

        # ✅ allinea toggle ai valori del monitor 2 (se configurato)
        if hasattr(self.controller, "switcher2"):
            self.controller.switcher2.value_a = m2f
            self.controller.switcher2.value_b = m2l

        self.controller.save_state()
        
        # 🔄 refresh immediato della UI Switch
        if self.tab_switch:
            self.tab_switch.refresh()

        ok, msg = self.controller.apply_startup_settings()
        if ok:
            messagebox.showinfo('OK', f'Impostazioni salvate.\n{msg}')
        else:
            messagebox.showinfo('OK', 'Impostazioni salvate (ma startup non applicato).')
    # ===================== LIVE APPLY HELPERS =====================

    def _schedule_apply(self, delay_ms: int = 250):
        """
        Applica SUBITO se i valori sono validi,
        altrimenti usa debounce mentre l'utente digita.
        """
        try:
            m1f = int(self.m1_fisso_val.get().strip())
            m1l = int(self.m1_lavoro_val.get().strip())
            m2f = int(self.m2_fisso_val.get().strip())
            m2l = int(self.m2_lavoro_val.get().strip())
        except Exception:
            # utente sta digitando → debounce
            return self._schedule_apply_debounced(delay_ms)

        # valori completi → applica SUBITO
        self._apply_from_vars()

    def _apply_from_vars(self):
        """Applica (senza popup) tutti i campi che hanno senso applicare."""
        self._apply_job = None

        # ---- parse numeri (se non validi, non fare nulla: l'utente sta digitando) ----
        try:
            m1f = int(self.m1_fisso_val.get().strip())
            m1l = int(self.m1_lavoro_val.get().strip())
            m2f = int(self.m2_fisso_val.get().strip())
            m2l = int(self.m2_lavoro_val.get().strip())
        except Exception:
            return

        # ---- regole minime: M1 deve avere due valori diversi ----
        if m1f == m1l:
            return

        # ---- se dual attivo, M2 deve essere valido (altrimenti NON applichiamo dual+M2) ----
        dual = bool(self.dual_var.get())
        if dual:
            if m2f == 0 or m2l == 0 or (m2f == m2l):
                # non forzo popup, semplicemente non applico questi valori "invalidi"
                # (la Switch rimarrà coerente e i pulsanti M2 restano disabled)
                pass

        # ---- aggiorna stato: exe path e target ----
        self.app_state.exe_path = self.exe_var.get().strip()
        self.app_state.monitor1_target = self.m1_var.get().strip()
        self.app_state.monitor2_target = self.m2_var.get().strip()

        # ---- aggiorna valori per monitor ----
        self.app_state.monitor1_fisso_value = m1f
        self.app_state.monitor1_lavoro_value = m1l
        self.app_state.monitor2_fisso_value = m2f
        self.app_state.monitor2_lavoro_value = m2l

        # ---- (opzionale) compat legacy ----
        self.app_state.pc_fisso_value = m1f
        self.app_state.pc_lavoro_value = m1l

        # dual_mode già gestito da _on_dual_mode_changed, ma lo riallineo comunque
        self.app_state.dual_mode = dual

        # ---- riallinea switcher (toggle) ----
        try:
            self.controller.switcher.value_a = m1f
            self.controller.switcher.value_b = m1l
        except Exception:
            pass

        if hasattr(self.controller, "switcher2"):
            try:
                self.controller.switcher2.value_a = m2f
                self.controller.switcher2.value_b = m2l
            except Exception:
                pass

        # ---- salva subito ----
        self.controller.save_state()

        # ---- refresh immediato della Switch UI ----
        if self.tab_switch:
            try:
                self.tab_switch.refresh()
            except Exception:
                pass


    def _on_exe_changed(self):
        # Salva path tool subito (nessuna validazione qui)
        self.app_state.exe_path = self.exe_var.get().strip()
        self.controller.save_state()

    def _on_tray_changed(self):
        self.app_state.enable_tray = bool(self.tray_var.get())
        self.controller.save_state()
        # la tray viene gestita in main/app_window: qui basta salvare (effetto al prossimo avvio)
        # se vuoi effetto immediato anche sulla finestra, dimmelo e lo facciamo.
    
    def _bind_focus_apply(self, widget):
        def _on_focus_out(_e):
            # Se è uno dei monitor values ed è bloccato, non applicare
            if widget in getattr(self, "_values_entries", []) and not getattr(self, "_values_editing", False):
                return
            self._apply_from_vars()
        widget.bind("<FocusOut>", _on_focus_out)

        
    def _schedule_apply_debounced(self, delay_ms: int):
        try:
            if self._apply_job is not None:
                self.tab_switch.after_cancel(self._apply_job)
        except Exception:
            pass

        try:
            widget = self.tab_switch if self.tab_switch else None
            if widget is None:
                return
            self._apply_job = widget.after(delay_ms, self._apply_from_vars)
        except Exception:
            self._apply_job = None

    def _on_min_changed(self):
        self.app_state.start_minimized = bool(self.min_var.get())
        self.controller.save_state()

        # se startup attivo, aggiorna SUBITO il .bat
        if bool(self.app_state.start_with_windows):
            try:
                self.controller.apply_startup_settings()
            except Exception as e:
                messagebox.showerror("Errore Startup", str(e))
                
    def _set_values_editable(self, editable: bool):
        """Abilita/disabilita la modifica dei valori input monitor."""
        self._values_editing = bool(editable)

        state = "normal" if self._values_editing else "disabled"
        for e in getattr(self, "_values_entries", []):
            try:
                e.configure(state=state)
            except Exception:
                pass

        # Aggiorna testo/colore del bottone
        try:
            if self._values_editing:
                self.btn_edit_values.configure(
                    text="✅ Fine modifica",
                    fg_color="#16a34a",
                    hover_color="#15803d"
                )
            else:
                self.btn_edit_values.configure(
                    text="🔒 Modifica valori",
                    fg_color="#334155",
                    hover_color="#1f2937"
                )
        except Exception:
            pass


    def _toggle_values_edit(self):
        """Toggle edit mode per i valori input monitor."""
        self._set_values_editable(not getattr(self, "_values_editing", False))



    def _on_startup_changed(self):
        self.app_state.start_with_windows = bool(self.startup_var.get())
        self.controller.save_state()

        # ✅ APPLICA SUBITO (niente debounce)
        try:
            self.controller.apply_startup_settings()
        except Exception as e:
            messagebox.showerror("Errore Startup", str(e))

    # def _schedule_startup_apply(self, delay_ms: int = 250):
    #     """Debounce anche per startup: evita riscritture ripetute del .bat mentre toggli."""
    #     try:
    #         if self._startup_job is not None:
    #             self.tab_switch.after_cancel(self._startup_job)  # type: ignore[attr-defined]
    #     except Exception:
    #         pass

    #     try:
    #         widget = self.tab_switch if self.tab_switch else None
    #         if widget is None:
    #             return
    #         self._startup_job = widget.after(delay_ms, self._apply_startup_now)
    #     except Exception:
    #         self._startup_job = None

    # def _apply_startup_now(self):
    #     self._startup_job = None
    #     # Applica davvero la modifica startup
    #     try:
    #         self.controller.apply_startup_settings()
    #     except Exception:
    #         # non crashare mai la UI
    #         pass
