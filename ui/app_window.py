import customtkinter as ctk

try:
    from .tab_switch import TabSwitch
    from .tab_settings import TabSettings
    from .tab_help import TabHelp
except Exception:
    from ui.tab_switch import TabSwitch  # type: ignore
    from ui.tab_settings import TabSettings  # type: ignore
    from ui.tab_help import TabHelp  # type: ignore


class SwitchAppWindow(ctk.CTk):
    def __init__(self, controller, app_state, tray_service=None):
        super().__init__()

        self.controller = controller
        self.app_state = app_state
        self.tray_service = tray_service

        # ===================== WINDOW =====================
        self.title("Switch Monitor Input")
        self.geometry("1280x800")
        self.minsize(1280, 800)

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # ===================== ROOT GRID =====================
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ===================== HEADER =====================
        header = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=("gray95", "gray15")
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Switch Monitor Input",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(16, 2))

        ctk.CTkLabel(
            header,
            text="Gestione rapida degli input video e dual monitor",
            text_color=("gray60", "gray70"),
            font=ctk.CTkFont(size=13)
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 14))

        # ===================== CONTENT CARD =====================
        content = ctk.CTkFrame(
            self,
            corner_radius=16
        )
        content.grid(row=1, column=0, sticky="nsew", padx=16, pady=16)
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        # ===================== TABS =====================
        tabs = ctk.CTkTabview(
            content,
            corner_radius=14,
            segmented_button_fg_color=("gray85", "gray25"),
            segmented_button_selected_color="#7c3aed",
            segmented_button_selected_hover_color="#6d28d9"
        )
        tabs.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

        # ===================== TAB: SWITCH =====================
        self.tab_switch = TabSwitch(
            tabs.add("Switch"),
            controller,
            app_state
        )

        # ===================== TAB: SETTINGS =====================
        TabSettings(
            parent=tabs.add("Impostazioni"),
            app_state=app_state,
            controller=controller,
            tab_switch=self.tab_switch
        )

        # ===================== TAB: HELP =====================
        TabHelp(
            tabs.add("Help")
        )

    # ===================== WINDOW BEHAVIOUR =====================
    def on_close(self):
        if getattr(self.app_state, "enable_tray", False) and self.tray_service is not None:
            self.withdraw()
        else:
            self.destroy()

    def show_window(self):
        self.deiconify()
        self.lift()
        self.focus_force()