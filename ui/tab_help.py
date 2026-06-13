import customtkinter as ctk


class TabHelp:
    def __init__(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)

        # ===== ROOT CARD =====
        root = ctk.CTkFrame(parent, corner_radius=18)
        root.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        root.grid_columnconfigure(0, weight=1)

        # ===== HEADER =====
        header = ctk.CTkFrame(root, corner_radius=16)
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 12))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Help & informazioni",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(14, 4))

        ctk.CTkLabel(
            header,
            text="Guida rapida all'utilizzo e crediti dell'applicazione",
            text_color=("gray60", "gray70"),
            font=ctk.CTkFont(size=12),
        ).grid(row=1, column=0, sticky="w", padx=14, pady=(0, 14))

        # ===== CONTENT =====
        content = ctk.CTkFrame(root, corner_radius=16)
        content.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        content.grid_columnconfigure(0, weight=1)

        # =========================
        # DESCRIZIONE APP
        # =========================
        ctk.CTkLabel(
            content,
            text="Cos'è Switch Monitor Input",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 6))

        ctk.CTkLabel(
            content,
            text=(
                "Switch Monitor Input è un tool desktop pensato per semplificare\n"
                "la gestione degli input video dei monitor (DP / HDMI),\n"
                "con supporto a configurazioni single e dual monitor.\n\n"
                "L'obiettivo è rendere immediato il passaggio tra PC fisso e PC di lavoro,\n"
                "evitando operazioni manuali ripetitive sui menu del monitor."
            ),
            justify="left",
            text_color=("gray60", "gray70"),
            font=ctk.CTkFont(size=12),
        ).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 14))

        # =========================
        # GUIDA RAPIDA
        # =========================
        ctk.CTkLabel(
            content,
            text="Guida rapida",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=2, column=0, sticky="w", padx=16, pady=(6, 6))

        ctk.CTkLabel(
            content,
            text=(
                "• Usa la tab Switch per cambiare rapidamente input monitor.\n"
                "• In modalità Dual, entrambi i monitor vengono commutati insieme.\n"
                "• In Impostazioni puoi configurare i valori input e i target monitor.\n"
                "• I valori input sono protetti: premi “Modifica valori” per abilitarli.\n"
                "• L'app può avviarsi automaticamente e restare in tray."
            ),
            justify="left",
            text_color=("gray60", "gray70"),
            font=ctk.CTkFont(size=12),
        ).grid(row=3, column=0, sticky="w", padx=16, pady=(0, 14))

        # =========================
        # CREDITS
        # =========================
        credits = ctk.CTkFrame(content, corner_radius=14)
        credits.grid(row=4, column=0, sticky="ew", padx=16, pady=(6, 16))
        credits.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            credits,
            text="Credits",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(14, 6))

        ctk.CTkLabel(
            credits,
            text=(
                "Autore:\n"
                "Alessio Carusio\n\n"
                "Tecnologie:\n"
                "• Python\n"
                "• CustomTkinter\n"
                "• ControlMyMonitor (NirSoft)\n\n"
                "Versione:\n"
                "1.0"
            ),
            justify="left",
            text_color=("gray60", "gray70"),
            font=ctk.CTkFont(size=12),
        ).grid(row=1, column=0, sticky="w", padx=14, pady=(0, 14))