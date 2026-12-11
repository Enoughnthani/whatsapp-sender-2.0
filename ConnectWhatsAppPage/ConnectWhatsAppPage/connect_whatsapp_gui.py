import tkinter as tk

import customtkinter as ctk
from pathlib import Path
import sys

PROJECT_DIR = str(Path(__file__).resolve().parents[2])
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from theme import FlatFrame, ScrollPage

from whatsapp_web_manager import WhatsAppWebManager
from connection_manager import ConnectionManager


class ConnectWhatsAppGUI(FlatFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#1A1A1D", corner_radius=0)

        self.manager = ConnectionManager()
        self.web_manager = WhatsAppWebManager()

        self.method = tk.StringVar(value="QR Code")
        self.status = tk.StringVar(value="Pending")

        self.build_ui()
        self.update_method_view()

        self.pack(fill="both", expand=True)

    def build_ui(self):
        bg = "#1A1A1D"
        surface = "#212124"
        surface_alt = "#2A2A2E"
        border = "#3A3A40"
        text = "#EDEDED"
        muted = "#8A8A93"
        accent = "#4ADE80"
        error = "#F87171"
        warning = "#FBBF24"

        self.palette = {
            "accent": accent,
            "error": error,
            "warning": warning,
            "muted": muted,
            "border": border,
        }

        scroll = ScrollPage(self)
        scroll.pack(fill="both", expand=True, padx=24, pady=24)
        shell = scroll.content

        header = FlatFrame(shell, fg_color="transparent")
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="Connect WhatsApp",
            font=("Segoe UI", 26, "bold"),
            text_color="#FFFFFF",
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Link your WhatsApp account via QR code or phone number.",
            font=("Segoe UI", 13),
            text_color=muted,
            anchor="w",
        ).pack(anchor="w", pady=(4, 0))

        body = FlatFrame(shell, fg_color="transparent")
        body.pack(fill="both", expand=True, pady=(20, 0))

        body.grid_columnconfigure(0, weight=3, uniform="col")
        body.grid_columnconfigure(1, weight=2, uniform="col")
        body.grid_rowconfigure(0, weight=1)

        left_card = FlatFrame(body, fg_color=surface, border_width=1, border_color="#303036")
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        right_card = FlatFrame(body, fg_color=surface, border_width=1, border_color="#303036")
        right_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        left_inner = FlatFrame(left_card, fg_color="transparent")
        left_inner.pack(fill="both", expand=True, padx=20, pady=20)

        right_inner = FlatFrame(right_card, fg_color="transparent")
        right_inner.pack(fill="both", expand=True, padx=20, pady=20)

        self._build_left(left_inner, surface_alt, border, text, muted, accent)
        self._build_right(right_inner, surface_alt, border, text, muted, accent)

    def _field_label(self, parent, label, muted):
        ctk.CTkLabel(
            parent,
            text=label,
            font=("Segoe UI", 10, "bold"),
            text_color=muted,
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

    def _build_left(self, parent, surface_alt, border, text, muted, accent):
        ctk.CTkLabel(
            parent,
            text="Connection details",
            font=("Segoe UI", 16, "bold"),
            text_color=text,
            anchor="w",
        ).pack(fill="x", pady=(0, 18))

        self._field_label(parent, "CONNECTION METHOD", muted)
        self.method_combo = ctk.CTkOptionMenu(
            parent,
            values=["QR Code", "Phone Number"],
            variable=self.method,
            height=44,
            corner_radius=10,
            fg_color=surface_alt,
            button_color=surface_alt,
            button_hover_color="#35353B",
            dropdown_fg_color=surface_alt,
            dropdown_hover_color="#35353B",
            dropdown_text_color=text,
            text_color=text,
            font=("Segoe UI", 13),
            command=lambda _: self.update_method_view(),
        )
        self.method_combo.pack(fill="x", pady=(0, 16))

        self.phone_group = FlatFrame(parent, fg_color="transparent")
        self.phone_label = ctk.CTkLabel(
            self.phone_group,
            text="PHONE NUMBER",
            font=("Segoe UI", 10, "bold"),
            text_color=muted,
            anchor="w",
        )
        self.phone_entry = ctk.CTkEntry(
            self.phone_group,
            height=44,
            corner_radius=10,
            placeholder_text="e.g. +27821234567",
            placeholder_text_color=muted,
            border_width=1,
            border_color=border,
            fg_color=surface_alt,
            text_color=text,
            font=("Segoe UI", 13),
        )

        self.phone_label.pack(fill="x", pady=(0, 6))
        self.phone_entry.pack(fill="x", pady=(0, 16))
        self.status_group = FlatFrame(parent, fg_color="transparent")
        self.status_group.pack(fill="x")
        self._field_label(self.status_group, "CONNECTION STATUS", muted)
        self.status_entry = ctk.CTkEntry(
            self.status_group,
            height=44,
            corner_radius=10,
            border_width=1,
            border_color=border,
            fg_color=surface_alt,
            text_color=muted,
            font=("Segoe UI", 13),
            state="readonly",
        )
        self.status_entry.pack(fill="x", pady=(0, 20))
        self._refresh_status_entry()

        self.open_button = ctk.CTkButton(
            parent,
            text="Open WhatsApp Web",
            height=46,
            corner_radius=10,
            font=("Segoe UI", 13, "bold"),
            fg_color=accent,
            hover_color="#3BCE72",
            text_color="#0F1A12",
            command=self.open_whatsapp_web,
        )
        self.open_button.pack(fill="x", pady=(0, 10))

        self.check_button = ctk.CTkButton(
            parent,
            text="Check Login Status",
            height=46,
            corner_radius=10,
            font=("Segoe UI", 13, "bold"),
            fg_color="transparent",
            hover_color="#2A2A2E",
            border_width=1,
            border_color=border,
            text_color=text,
            command=self.check_login_status,
        )
        self.check_button.pack(fill="x", pady=(0, 10))

        self.save_button = ctk.CTkButton(
            parent,
            text="Save Connection",
            height=46,
            corner_radius=10,
            font=("Segoe UI", 13, "bold"),
            fg_color="transparent",
            hover_color=surface_alt,
            border_width=1,
            border_color=border,
            text_color=text,
            command=self.save_connection,
        )
        self.save_button.pack(fill="x")
        ctk.CTkButton(parent, text="Disconnect", fg_color="transparent", border_width=1, border_color=border, command=self.disconnect).pack(fill="x", pady=(10,0))

    def _build_right(self, parent, surface_alt, border, text, muted, accent):
        ctk.CTkLabel(
            parent,
            text="Session status",
            font=("Segoe UI", 16, "bold"),
            text_color=text,
            anchor="w",
        ).pack(fill="x", pady=(0, 18))

        self.status_badge = FlatFrame(
            parent,
            fg_color="#2A2A2E",
            corner_radius=10,
            height=56,
        )
        self.status_badge.pack(fill="x", pady=(0, 18))
        self.status_badge.pack_propagate(False)

        self.status_dot = ctk.CTkLabel(
            self.status_badge,
            text="\u25CF",
            font=("Segoe UI", 18, "bold"),
            text_color=self.palette["warning"],
        )
        self.status_dot.pack(side="left", padx=(16, 8))

        self.status_text = ctk.CTkLabel(
            self.status_badge,
            text="Pending",
            font=("Segoe UI", 13, "bold"),
            text_color=text,
        )
        self.status_text.pack(side="left")

        ctk.CTkLabel(
            parent,
            text="STATUS MESSAGE",
            font=("Segoe UI", 10, "bold"),
            text_color=muted,
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self.result_box = FlatFrame(
            parent,
            fg_color=surface_alt,
            corner_radius=10,
        )
        self.result_box.pack(fill="both", expand=True)

        self.result_label = ctk.CTkLabel(
            self.result_box,
            text="No activity yet. Choose a method and open WhatsApp Web.",
            font=("Segoe UI", 12),
            text_color=muted,
            wraplength=240,
            justify="left",
            anchor="nw",
        )
        self.result_label.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            parent,
            text="Tip: For QR Code, keep WhatsApp Web open and scan with your phone.",
            font=("Segoe UI", 11),
            text_color=muted,
            wraplength=240,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(16, 0))

    def _refresh_status_entry(self):
        self.status_entry.configure(state="normal")
        self.status_entry.delete(0, "end")
        self.status_entry.insert(0, self.status.get())
        self.status_entry.configure(state="readonly")

    def set_result(self, message, kind="muted"):
        colors = {
            "muted": self.palette["muted"],
            "success": self.palette["accent"],
            "error": self.palette["error"],
            "warning": self.palette["warning"],
        }
        self.result_label.configure(
            text=message,
            text_color=colors.get(kind, self.palette["muted"]),
        )

    def set_status(self, status):
        self.status.set(status)
        self._refresh_status_entry()

        color = {
            "Pending": self.palette["warning"],
            "Connected": self.palette["accent"],
            "Disconnected": self.palette["error"],
        }.get(status, self.palette["muted"])

        self.status_dot.configure(text_color=color)
        self.status_text.configure(text=status)

    def save_connection(self):
        # A connection is only marked active after checking the browser.
        self.check_login_status()

    def open_whatsapp_web(self):
        try:
            if self.method.get() == "Phone Number":
                if not self.phone_entry.get().strip():
                    self.set_result("Enter your phone number first.", "error")
                    return
                if not self.web_manager.open_phone_number_linking(self.phone_entry.get()):
                    self.set_result("Choose phone number linking in WhatsApp Web, then complete verification.", "warning")
                else:
                    self.set_result("Complete the phone number form in WhatsApp Web.", "warning")
            else:
                self.web_manager.open_whatsapp_web()
                self.set_result("Scan the QR code if required, then check login status.", "warning")
            if self.web_manager.is_logged_in(): self.check_login_status()
        except Exception as error:
            self.set_result(f"Could not open WhatsApp: {error}", "error")

    def update_method_view(self):
        if self.method.get() == "QR Code":
            self.phone_group.pack_forget()
        elif not self.phone_group.winfo_manager():
            self.phone_group.pack(fill="x", before=self.status_group)
        self.phone_entry.configure(border_color=self.palette["border"])

    def check_login_status(self):
        try:
            if self.web_manager.is_logged_in():
                phone = self.phone_entry.get().strip() if self.method.get() == "Phone Number" else "N/A"
                self.manager.save_connection(phone, self.method.get(), "Connected")
                self.set_status("Connected")
                self.set_result("WhatsApp Web session detected and saved.", "success")
            else:
                self.manager.disconnect()
                self.set_status("Disconnected")
                self.set_result("No active session detected. Open WhatsApp Web and complete linking.", "warning")
        except Exception as error:
            self.set_result(f"Connection check failed: {error}", "error")

    def disconnect(self):
        try:
            self.web_manager.close_browser()
            self.manager.disconnect()
            self.set_status("Disconnected")
            self.set_result("Browser closed. Saved login may be reused; log out in WhatsApp to unlink.", "muted")
        except Exception as error:
            self.set_result(str(error), "error")
