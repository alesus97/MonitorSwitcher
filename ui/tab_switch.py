import customtkinter as ctk

try:
    from targets import build_target_string
except Exception:
    from domain.targets import build_target_string  # type: ignore


class TabSwitch:
    def __init__(self, parent, controller, app_state):
        self.controller = controller
        self.app_state = app_state
        self._last_dual_mode = None

        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)

        # ===== ROOT (card principale) =====
        self.root = ctk.CTkFrame(parent, corner_radius=18)
        self.root.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=0)  # hero
        self.root.grid_rowconfigure(1, weight=1)  # content espandibile

        # ===== HERO HEADER =====
        self.hero = ctk.CTkFrame(self.root, corner_radius=16)
        self.hero.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        self.hero.grid_columnconfigure(0, weight=1)

        title_row = ctk.CTkFrame(self.hero, fg_color="transparent")
        title_row.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 0))
        title_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            title_row,
            text="Modalità di funzionamento",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        # Badge DUAL/SINGLE (pill)
        self.badge_mode = ctk.CTkLabel(
            title_row,
            text="",
            corner_radius=999,
            padx=12,
            pady=4,
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.badge_mode.grid(row=0, column=1, sticky="e")

        self.mode_hint = ctk.CTkLabel(
            self.hero,
            text="",
            text_color=("gray60", "gray70"),
            font=ctk.CTkFont(size=12),
        )
        self.mode_hint.grid(row=1, column=0, sticky="w", padx=14, pady=(4, 12))
        
        # status_row = ctk.CTkFrame(self.hero, fg_color="transparent")
        # status_row.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 12))
        # status_row.grid_columnconfigure(0, weight=1)

        # # pill stato attuale (Fisso/Lavoro)
        # self.pill_state = ctk.CTkLabel(
        #     status_row,
        #     text="",
        #     corner_radius=999,
        #     padx=12,
        #     pady=4,
        #     font=ctk.CTkFont(size=12, weight="bold"),
        #     fg_color=("gray85", "gray25"),
        #     text_color=("gray15", "gray90"),
        # )
        # self.pill_state.grid(row=0, column=0, sticky="w")

        # # Quick refresh (solo UI)
        # self.btn_refresh = ctk.CTkButton(
        #     status_row,
        #     text="↻",
        #     width=44,
        #     height=34,
        #     corner_radius=10,
        #     fg_color="#334155",
        #     hover_color="#1f2937",
        #     command=self.refresh,
        # )
        # self.btn_refresh.grid(row=0, column=1, sticky="e")

        # ===== CONTENT WRAP =====
        self.content = ctk.CTkFrame(self.root, corner_radius=16)
        self.content.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.content.grid_columnconfigure((0, 1), weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        # =========================
        # DUAL MODE CARD (hero)
        # =========================
        self.dual_card = ctk.CTkFrame(self.content, corner_radius=16, border_width=2, border_color="#7c3aed")
        self.dual_card.grid_columnconfigure(0, weight=1)

        dual_head = ctk.CTkFrame(self.dual_card, fg_color="transparent")
        dual_head.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 8))
        dual_head.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            dual_head,
            text="Dual mode",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            dual_head,
            text="Entrambi i monitor insieme",
            text_color=("gray60", "gray70"),
            font=ctk.CTkFont(size=12),
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        self.dual_segment = ctk.CTkSegmentedButton(
            self.dual_card,
            values=["Fisso", "Lavoro"],
            height=46,
            corner_radius=12,
            fg_color=("gray85", "gray25"),
            selected_color="#7c3aed",
            selected_hover_color="#6d28d9",
            command=self._on_dual_segment,
        )
        self.dual_segment.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))

        self.btn_dual_toggle = ctk.CTkButton(
            self.dual_card,
            text="🔁 Toggle rapido",
            height=40,
            corner_radius=12,
            fg_color="#334155",
            hover_color="#1f2937",
            command=self._toggle_dual,
        )
        self.btn_dual_toggle.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 12))

        self.dual_info = ctk.CTkLabel(
            self.dual_card,
            text="",
            justify="left",
            text_color=("gray50", "gray70"),
            font=ctk.CTkFont(size=12),
        )
        self.dual_info.grid(row=3, column=0, sticky="w", padx=14, pady=(0, 14))

        # =========================
        # SINGLE MODE WRAP (2 colonne)
        # =========================
        self.single_wrap = ctk.CTkFrame(self.content, corner_radius=8)
        self.single_wrap.grid_columnconfigure((0, 1), weight=1)
        self.single_wrap.grid_rowconfigure(0, weight=1)

        self.m1_card = self._build_single_card(
            self.single_wrap, "Monitor 1", "Primario", self._on_m1_segment, self._toggle_m1
        )

        self.m1_card.grid(row=0, column=0, sticky="nsew", padx=(8, 8), pady=8)

        self.m2_card = self._build_single_card(
            self.single_wrap, "Monitor 2", "Secondario", self._on_m2_segment, self._toggle_m2
        )
        self.m2_card.grid(row=0, column=1, sticky="nsew", padx=(8, 8), pady=8)
        self.refresh()

    # =========================
    # BUILDERS
    # =========================
    def _build_single_card(self, parent, title, subtitle, on_segment, on_toggle):
        card = ctk.CTkFrame(parent, corner_radius=16)
        card.grid_columnconfigure(0, weight=1)

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 8))
        head.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            head,
            text=title,
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            head,
            text=subtitle,
            text_color=("gray60", "gray70"),
            font=ctk.CTkFont(size=12),
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        segment = ctk.CTkSegmentedButton(
            card,
            values=["Fisso", "Lavoro"],
            height=46,
            corner_radius=12,
            fg_color=("gray85", "gray25"),
            selected_color="#7c3aed",
            selected_hover_color="#6d28d9",
            command=on_segment,
        )
        segment.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))
        card.segment = segment

        btn_toggle = ctk.CTkButton(
            card,
            text="🔁 Toggle rapido",
            height=40,
            corner_radius=12,
            fg_color="#334155",
            hover_color="#1f2937",
            command=on_toggle,
        )
        btn_toggle.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 12))
        card.btn_toggle = btn_toggle

        info = ctk.CTkLabel(
            card,
            text="",
            justify="left",
            text_color=("gray50", "gray70"),
            font=ctk.CTkFont(size=12),
        )
        info.grid(row=3, column=0, sticky="w", padx=14, pady=(0, 14))
        card.info = info

        return card

    # =========================
    # SAFE PARSE
    # =========================
    @staticmethod
    def _to_int(v, default=0):
        try:
            return int(str(v).strip())
        except Exception:
            return default

    # =========================
    # ACTIONS
    # =========================
    def _on_dual_segment(self, value):
        m1f = self._to_int(getattr(self.app_state, "monitor1_fisso_value", 0))
        m1l = self._to_int(getattr(self.app_state, "monitor1_lavoro_value", 0))
        self.controller.switch_to(m1f if value == "Fisso" else m1l)
        self.refresh()

    def _toggle_dual(self):
        self.controller.toggle()
        self.refresh()

    def _on_m1_segment(self, value):
        m1f = self._to_int(getattr(self.app_state, "monitor1_fisso_value", 0))
        m1l = self._to_int(getattr(self.app_state, "monitor1_lavoro_value", 0))
        self.controller.switch_to(m1f if value == "Fisso" else m1l)
        self.refresh()

    def _toggle_m1(self):
        self.controller.toggle()
        self.refresh()

    def _on_m2_segment(self, value):
        m2f = self._to_int(getattr(self.app_state, "monitor2_fisso_value", 0))
        m2l = self._to_int(getattr(self.app_state, "monitor2_lavoro_value", 0))
        self.controller.switch_monitor2_to(m2f if value == "Fisso" else m2l)
        self.refresh()

    def _toggle_m2(self):
        self.controller.toggle_monitor2()
        self.refresh()

    # =========================
    # REFRESH
    # =========================
    def refresh(self):
        dual = bool(getattr(self.app_state, "dual_mode", False))
        PAD = 8
        # Mostra/nasconde layout in modo pulito
        if dual != self._last_dual_mode:
            if dual:
                self.single_wrap.grid_remove()
                self.dual_card.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=PAD, pady=PAD)
                self.badge_mode.configure(text="DUAL", fg_color="#7c3aed", text_color="white")
                
                self.mode_hint.configure(text="DUAL • commutazione sincronizzata")

            else:
                self.dual_card.grid_remove()
                self.single_wrap.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=PAD, pady=PAD)
                self.badge_mode.configure(text="SINGLE", fg_color="#334155", text_color="white")
                self.mode_hint.configure(text="SINGLE • controllo indipendente")

            self._last_dual_mode = dual

        # Leggi valori
        m1f = self._to_int(getattr(self.app_state, "monitor1_fisso_value", 0))
        m1l = self._to_int(getattr(self.app_state, "monitor1_lavoro_value", 0))
        m2f = self._to_int(getattr(self.app_state, "monitor2_fisso_value", 0))
        m2l = self._to_int(getattr(self.app_state, "monitor2_lavoro_value", 0))

        last1 = self._to_int(getattr(self.app_state, "last_value", m1f))
        last2 = self._to_int(getattr(self.app_state, "monitor2_last_value", 0))

        # Stato "Fisso/Lavoro" stimato dal last_value
        # (se last_value == m1f => Fisso, se == m1l => Lavoro, altrimenti Sconosciuto)
        # if last1 == m1f:
        #     state_txt = "Stato: Fisso"
        #     state_color = "#334155"
        # elif last1 == m1l:
        #     state_txt = "Stato: Lavoro"
        #     state_color = "#2563eb"
        # else:
        #     state_txt = "Stato: —"
        #     state_color = "#475569"

        # self.pill_state.configure(text=state_txt, fg_color=state_color, text_color="white")

        # Targets
        targets = build_target_string(
            bool(getattr(self.app_state, "dual_mode", False)),
            str(getattr(self.app_state, "monitor1_target", "")),
            str(getattr(self.app_state, "monitor2_target", "")),
        )

        # Info dual
        self.dual_info.configure(
            text=(
                f"Target: {targets}\n"
                f"Ultimi valori → M1={last1}, M2={last2}\n"
                f"Valori configurati → M1({m1f}/{m1l})  M2({m2f}/{m2l})"
            )
        )

        # Info single
        self.m1_card.info.configure(
            text=(
                f"Target: {getattr(self.app_state, 'monitor1_target', '')}\n"
                f"Ultimo valore: {last1}\n"
                f"Configurazione: {m1f}/{m1l}"
            )
        )

        # Enable/disable M2 + messaggio chiaro
        m2_ok = (m2f != 0 and m2l != 0 and m2f != m2l)
        state = "normal" if m2_ok else "disabled"
        self.m2_card.segment.configure(state=state)
        self.m2_card.btn_toggle.configure(state=state)

        if m2_ok:
            self.m2_card.info.configure(
                text=(
                    f"Target: {getattr(self.app_state, 'monitor2_target', '')}\n"
                    f"Ultimo valore: {last2}\n"
                    f"Configurazione: {m2f}/{m2l}"
                )
            )
        else:
            self.m2_card.info.configure(
                text=(
                    "Monitor 2 non configurato.\n"
                    "Vai in Impostazioni → Valori input per monitor\n"
                    "e imposta due valori diversi (non zero)."
                )
            )