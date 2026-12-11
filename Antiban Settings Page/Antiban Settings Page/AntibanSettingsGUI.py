import tkinter as tk

import customtkinter as ctk
from pathlib import Path
import sys

PROJECT_DIR = str(Path(__file__).resolve().parents[2])
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from theme import FlatFrame, ScrollPage


class AntibanSettingsGUI(FlatFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#1A1A1D", corner_radius=0)

        self.palette = {
            "bg": "#1A1A1D",
            "surface": "#212124",
            "surface_alt": "#2A2A2E",
            "border": "#3A3A40",
            "text": "#EDEDED",
            "muted": "#8A8A93",
            "accent": "#4ADE80",
            "error": "#F87171",
            "warning": "#FBBF24",
        }

        self.safety_profile_var = tk.StringVar(value="Conservative")
        self.risk_level_var = tk.StringVar(value="Low")
        self.min_delay_var = tk.StringVar(value="30")
        self.max_delay_var = tk.StringVar(value="90")
        self.max_hour_var = tk.StringVar(value="20")
        self.max_day_var = tk.StringVar(value="100")

        self.random_delay_var = tk.BooleanVar(value=False)
        self.auto_pause_var = tk.BooleanVar(value=True)
        self.typing_simulation_var = tk.BooleanVar(value=False)
        self.simulate_reading_var = tk.BooleanVar(value=False)
        self.business_hours_only_var = tk.BooleanVar(value=False)
        self.skip_recent_contacts_var = tk.BooleanVar(value=True)

        self.save_button = None
        self.reset_button = None

        self.build_ui()

        self.pack(fill="both", expand=True)

    def build_ui(self):
        p = self.palette

        scroll = ScrollPage(self)
        scroll.pack(fill="both", expand=True, padx=24, pady=24)
        shell = scroll.content

        header = FlatFrame(shell, fg_color="transparent")
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="Anti-Ban Settings",
            font=("Segoe UI", 26, "bold"),
            text_color="#FFFFFF",
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Manage messaging limits and account settings.",
            font=("Segoe UI", 13),
            text_color=p["muted"],
            anchor="w",
        ).pack(anchor="w", pady=(4, 0))

        body = FlatFrame(shell, fg_color="transparent")
        body.pack(fill="both", expand=True, pady=(20, 0))

        body.grid_columnconfigure(0, weight=1, uniform="col")
        body.grid_columnconfigure(1, weight=1, uniform="col")
        body.grid_rowconfigure(0, weight=1)

        left = self._card(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        right = self._card(body)
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        self._build_limits(left.inner)
        self._build_protections(right.inner)

        footer = FlatFrame(shell, fg_color="transparent")
        footer.pack(fill="x", pady=(20, 0))

        self.save_button = ctk.CTkButton(
            footer,
            text="Save Settings",
            height=46,
            width=150,
            corner_radius=10,
            fg_color=p["accent"],
            hover_color="#3BCE72",
            text_color="#0F1A12",
            font=("Segoe UI", 13, "bold"),
        )
        self.save_button.pack(side="left")

        self.reset_button = ctk.CTkButton(
            footer,
            text="Reset to Default",
            height=46,
            width=150,
            corner_radius=10,
            fg_color="transparent",
            hover_color=p["surface_alt"],
            border_width=1,
            border_color=p["border"],
            text_color=p["text"],
            font=("Segoe UI", 13),
        )
        self.reset_button.pack(side="left", padx=(6, 0))

        self.status_label = ctk.CTkLabel(
            footer,
            text="",
            font=("Segoe UI", 12),
            text_color=p["accent"],
            anchor="e",
        )
        self.status_label.pack(side="right")

    def _card(self, parent):
        frame = FlatFrame(
            parent,
            fg_color=self.palette["surface"],
            corner_radius=0,
            border_width=1,
            border_color="#303036",
        )
        inner = FlatFrame(frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=18)
        frame.inner = inner
        return frame

    def _section_title(self, parent, text):
        ctk.CTkLabel(
            parent,
            text=text,
            font=("Segoe UI", 16, "bold"),
            text_color=self.palette["text"],
            anchor="w",
        ).pack(fill="x", pady=(0, 16))

    def _field_label(self, parent, text):
        ctk.CTkLabel(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            text_color=self.palette["muted"],
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

    def _entry(self, parent, variable):
        entry = ctk.CTkEntry(
            parent,
            height=38,
            corner_radius=10,
            border_width=1,
            border_color=self.palette["border"],
            fg_color=self.palette["surface_alt"],
            text_color=self.palette["text"],
            font=("Segoe UI", 13),
            textvariable=variable,
        )
        entry.pack(fill="x", pady=(0, 10))
        return entry

    def _option_menu(self, parent, values, variable, command=None):
        menu = ctk.CTkOptionMenu(
            parent,
            values=values,
            variable=variable,
            height=38,
            corner_radius=10,
            fg_color=self.palette["surface_alt"],
            button_color=self.palette["surface_alt"],
            button_hover_color="#35353B",
            dropdown_fg_color=self.palette["surface_alt"],
            dropdown_hover_color="#35353B",
            dropdown_text_color=self.palette["text"],
            text_color=self.palette["text"],
            font=("Segoe UI", 13),
            command=command,
        )
        menu.pack(fill="x", pady=(0, 10))
        return menu

    def _check(self, parent, text, variable):
        return ctk.CTkCheckBox(
            parent,
            text=text,
            variable=variable,
            font=("Segoe UI", 12),
            text_color=self.palette["text"],
            fg_color=self.palette["accent"],
            hover_color="#3BCE72",
            checkmark_color="#0F1A12",
            border_color=self.palette["border"],
            corner_radius=4,
        )

    def _build_limits(self, parent):
        self._section_title(parent, "Throttling & limits")

        self._field_label(parent, "SAFETY PROFILE")
        self.safety_profile = self._option_menu(
            parent,
            ["Conservative", "Moderate", "Aggressive"],
            self.safety_profile_var,
        )

        self.min_delay_entry = self._paired_field(parent, "MIN DELAY (SEC)", self.min_delay_var, 0, 0)
        self.max_delay_entry = self._paired_field(parent, "MAX DELAY (SEC)", self.max_delay_var, 0, 1)
        self.max_hour_entry = self._paired_field(parent, "MAX PER HOUR", self.max_hour_var, 1, 0)
        self.max_day_entry = self._paired_field(parent, "MAX PER DAY", self.max_day_var, 1, 1)

        self._field_label(parent, "RISK LEVEL")
        self.risk_level = self._option_menu(
            parent,
            ["Low", "Medium", "High"],
            self.risk_level_var,
        )

    def _paired_field(self, parent, label, variable, row, column):
        if row == 0 and column == 0:
            self.limit_grid = FlatFrame(parent, fg_color="transparent")
            self.limit_grid.pack(fill="x")
            for index in range(2):
                self.limit_grid.grid_columnconfigure(index, weight=1, uniform="limit")
        field = FlatFrame(self.limit_grid, fg_color="transparent")
        field.grid(row=row, column=column, sticky="ew", padx=(0, 6) if column == 0 else (6, 0))
        self._field_label(field, label)
        widget = self._entry(field, variable)
        widget.configure(width=80)
        return widget

    def _build_protections(self, parent):
        self._section_title(parent, "Protection options")

        checkboxes = [
            ("Random Delay (not used in manual mode)", self.random_delay_var),
            ("Pause at limits (always on)", self.auto_pause_var),
            ("Typing Simulation (disabled)", self.typing_simulation_var),
            ("Reading Simulation (disabled)", self.simulate_reading_var),
            ("Business Hours Only (09:00 - 17:00)", self.business_hours_only_var),
            ("Skip Recent Contacts", self.skip_recent_contacts_var),
        ]

        for text, var in checkboxes:
            box = self._check(parent, text, var)
            if var is self.typing_simulation_var or var is self.simulate_reading_var or var is self.random_delay_var or var is self.auto_pause_var:
                box.configure(state="disabled")
            box.pack(anchor="w", pady=8)

    def set_default_values(self):
        self.safety_profile_var.set("Conservative")
        self.min_delay_var.set("30")
        self.max_delay_var.set("90")
        self.max_hour_var.set("20")
        self.max_day_var.set("100")

        self.random_delay_var.set(False)
        self.auto_pause_var.set(True)
        self.typing_simulation_var.set(False)
        self.simulate_reading_var.set(False)
        self.business_hours_only_var.set(False)
        self.skip_recent_contacts_var.set(True)

        self.risk_level_var.set("Low")

    def load_settings_to_gui(self, settings):
        if not settings:
            self.set_default_values()
            return

        self.safety_profile_var.set(settings["safety_profile"])
        self.min_delay_var.set(str(settings["min_delay"]))
        self.max_delay_var.set(str(settings["max_delay"]))
        self.max_hour_var.set(str(settings["max_messages_per_hour"]))
        self.max_day_var.set(str(settings["max_messages_per_day"]))

        self.random_delay_var.set(False)
        self.auto_pause_var.set(True)
        self.typing_simulation_var.set(False)
        self.simulate_reading_var.set(False)
        self.business_hours_only_var.set(bool(settings["business_hours_only"]))
        self.skip_recent_contacts_var.set(bool(settings["skip_recent_contacts"]))

        self.risk_level_var.set(settings["risk_level"])
