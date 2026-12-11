import customtkinter as ctk
from theme import FlatFrame, ScrollPage

from theme import (
    BG, SIDEBAR, SURFACE, SURFACE_ALT, BORDER, TEXT, MUTED,
    ACCENT, ERROR, ON_ACCENT, font, entry, primary_button,
)
from ActivationKeyPage.MachineManager import MachineManager
from ActivationKeyPage.LicenseManager import LicenseManager


class ActivationPage(FlatFrame):
    def __init__(self, parent, on_success):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.on_success = on_success
        self.machine_manager = MachineManager()
        self.license_manager = LicenseManager()

        self._build()
        self._check_existing_activation()


    def _build(self):
        shell = FlatFrame(self, fg_color=BG, corner_radius=0)
        shell.pack(fill="both", expand=True, padx=24, pady=24)

        card = FlatFrame(shell, fg_color=SURFACE, corner_radius=22)
        card.pack(fill="both", expand=True)
        card.grid_columnconfigure(0, weight=5, uniform="col")
        card.grid_columnconfigure(1, weight=7, uniform="col")
        card.grid_rowconfigure(0, weight=1)

        left = FlatFrame(card, fg_color=SIDEBAR, corner_radius=22)
        left.grid(row=0, column=0, sticky="nsew")
        self._build_branding(left)

        right = FlatFrame(card, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=32, pady=24)
        self._build_form(right)

    def _build_branding(self, parent):
        inner = FlatFrame(parent, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center")

        badge = FlatFrame(inner, fg_color="#1E3A2A", corner_radius=14,
                             width=72, height=72)
        badge.pack(pady=(0, 20))
        badge.pack_propagate(False)
        ctk.CTkLabel(badge, text="WS", font=font(26, True),
                     text_color=ACCENT).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(inner, text="WhatsApp Sender", font=font(22, True),
                     text_color=TEXT).pack()
        ctk.CTkLabel(inner, text="Version 2.0", font=font(12),
                     text_color=MUTED).pack(pady=(4, 0))

        FlatFrame(inner, height=1, fg_color=BORDER).pack(fill="x", pady=24)

        ctk.CTkLabel(inner, text="Secure activation\nfor your product",
                     font=font(13), text_color=MUTED, justify="center").pack()

    def _build_form(self, parent):
        inner = FlatFrame(parent, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9)

        ctk.CTkLabel(inner, text="Activate your product", font=font(22, True),
                     text_color="#FFFFFF", anchor="w").pack(fill="x")
        ctk.CTkLabel(inner, text="Enter your details below to continue",
                     font=font(12), text_color=MUTED, anchor="w").pack(fill="x", pady=(4, 20))

        form = FlatFrame(inner, fg_color="transparent")
        form.pack(fill="x")

        self._add_field(form, "USERNAME", "Enter your username",
                        key="username_entry")
        self._add_field(form, "MACHINE ID", None,
                        key="machine_id_entry",
                        value=self.machine_manager.generate_machine_id(),
                        readonly=True)
        self._add_field(form, "ACTIVATION KEY", "Enter your activation key",
                        key="activation_entry")

        self.status_label = ctk.CTkLabel(inner, text="", font=font(11),
                                         text_color=ACCENT, anchor="w",
                                         wraplength=420, justify="left")
        self.status_label.pack(anchor="w")

        primary_button(inner, "Activate", self.activate,
                       height=48, font=font(14, True),
                       fg_color=ACCENT, hover_color="#3BCE72",
                       text_color=ON_ACCENT).pack(fill="x", pady=(16, 12))

        ctk.CTkLabel(inner, text="Secure activation \u2022 WhatsApp Sender 2.0",
                     font=font(10), text_color=MUTED).pack()

    def _add_field(self, form, label, placeholder, key, value=None, readonly=False):
        ctk.CTkLabel(form, text=label, font=font(10, True),
                     text_color=MUTED, anchor="w").pack(fill="x", pady=(0, 6))
        widget = entry(form, placeholder_text=placeholder or "")
        widget.pack(fill="x", pady=(0, 16))
        if value is not None:
            widget.insert(0, value)
        if readonly:
            widget.configure(state="readonly", text_color=MUTED)
        setattr(self, key, widget)


    def show_error(self, message):
        self.status_label.configure(text=message, text_color=ERROR)

    def clear_error(self):
        current = self.status_label.cget("text")
        if current and current.startswith(("Please", "Invalid")):
            self.status_label.configure(text="", text_color=ACCENT)


    def activate(self):
        username = self.username_entry.get().strip()
        machine = self.machine_id_entry.get().strip()
        key = self.activation_entry.get().strip()

        if not username:
            self.show_error("Please enter a username.")
            return
        if not key:
            self.show_error("Please enter an activation key.")
            return

        try:
            valid = self.license_manager.validate_key(key, machine, username)
        except Exception as error:
            self.show_error(f"Database or activation error: {error}")
            return
        if valid:
            self.status_label.configure(text="Activation successful. Starting...",
                                        text_color=ACCENT)
            self.after(600, self.on_success)
        else:
            self.show_error("Invalid or expired activation key.")

    def _check_existing_activation(self):
        if not (self.license_manager.has_saved_key()
                and self.license_manager.has_saved_expiry_date()):
            return
        try:
            if self.license_manager.is_expired():
                return
        except (ValueError, OSError):
            return

        self.activation_entry.delete(0, "end")
        self.activation_entry.insert(0, self.license_manager.get_saved_key())
        self.activation_entry.configure(text_color=TEXT)

        days_left = self.license_manager.get_days_left()
        self.status_label.configure(
            text=f"Saved key \u2014 {days_left} days remaining; activate to verify",
            text_color=ACCENT,
        )
