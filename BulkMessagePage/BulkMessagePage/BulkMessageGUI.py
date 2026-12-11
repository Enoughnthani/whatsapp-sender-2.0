import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime

import customtkinter as ctk
from pathlib import Path
import sys

PROJECT_DIR = str(Path(__file__).resolve().parents[2])
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from theme import FlatFrame, ScrollPage
from openpyxl import Workbook

from ExcelManager import ExcelManager
from MessageBuilder import MessageBuilder
from MessageRandomizer import MessageRandomizer
from BulkMessageController import BulkMessageController
from DBmanager import DBManager


class BulkMessageGUI(FlatFrame):
    def __init__(self, parent, defer_services=False):
        super().__init__(parent, fg_color="#1A1A1D", corner_radius=0)

        self.excel_file_path = None
        self.attachment_path = None
        self.contacts = []

        self.controller = None
        if not defer_services:
            self.initialize_services()

        self.randomise_var = tk.BooleanVar(value=False)
        self.schedule_var = tk.StringVar()
        self.on_campaign_saved = None
        self.min_delay_var = tk.StringVar(value="5")
        self.max_delay_var = tk.StringVar(value="10")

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

        self.build_ui()

        self.pack(fill="both", expand=True)

    def initialize_services(self):
        if self.controller is not None:
            return
        self.excel_manager = ExcelManager()
        self.message_builder = MessageBuilder()
        self.message_randomizer = MessageRandomizer()
        self.db_manager = DBManager()
        self.controller = BulkMessageController(
            self.excel_manager,
            self.message_builder,
            self.message_randomizer,
            self.db_manager,
        )

    def build_ui(self):
        p = self.palette

        scroll = ScrollPage(self)
        scroll.pack(fill="both", expand=True, padx=24, pady=24)
        shell = scroll.content

        header = FlatFrame(shell, fg_color="transparent")
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="Bulk Messaging",
            font=("Segoe UI", 26, "bold"),
            text_color="#FFFFFF",
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Load contacts, compose your message, and configure delivery.",
            font=("Segoe UI", 13),
            text_color=p["muted"],
            anchor="w",
        ).pack(anchor="w", pady=(4, 0))

        body = FlatFrame(shell, fg_color="transparent")
        body.pack(fill="both", expand=True, pady=(20, 0))

        body.grid_columnconfigure(0, weight=3, uniform="col")
        body.grid_columnconfigure(1, weight=4, uniform="col")
        body.grid_columnconfigure(2, weight=3, uniform="col")
        body.grid_rowconfigure(0, weight=1)

        left = self._card(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        center = self._card(body)
        center.grid(row=0, column=1, sticky="nsew", padx=(6, 6))

        right = self._card(body)
        right.grid(row=0, column=2, sticky="nsew", padx=(6, 0))

        self._build_contacts(left.inner)
        self._build_message(center.inner)
        self._build_campaign(right.inner)

    def _card(self, parent):
        frame = FlatFrame(
            parent,
            fg_color=self.palette["surface"],
            corner_radius=0,
            border_width=1,
            border_color="#303036",
        )
        inner = FlatFrame(frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=18)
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

    def _build_contacts(self, parent):
        p = self.palette

        self._section_title(parent, "Excel / CSV contacts")

        self.upload_button = ctk.CTkButton(
            parent,
            text="Upload Excel / CSV",
            height=42,
            corner_radius=10,
            fg_color=p["accent"],
            hover_color="#3BCE72",
            text_color="#0F1A12",
            font=("Segoe UI", 13, "bold"),
            command=self.upload_excel,
        )
        self.upload_button.pack(fill="x", pady=(0, 8))

        self.sample_button = ctk.CTkButton(
            parent,
            text="Download Sample",
            height=42,
            corner_radius=10,
            fg_color="transparent",
            hover_color=p["surface_alt"],
            border_width=1,
            border_color=p["border"],
            text_color=p["text"],
            font=("Segoe UI", 13),
            command=self.download_sample,
        )
        self.sample_button.pack(fill="x", pady=(0, 12))

        self.excel_status_label = ctk.CTkLabel(
            parent,
            text="No Excel file selected",
            font=("Segoe UI", 12),
            text_color=p["muted"],
            anchor="w",
        )
        self.excel_status_label.pack(fill="x", pady=(0, 10))

        self.contact_listbox = tk.Listbox(
            parent,
            height=8,
            width=12,
            bg=p["surface_alt"],
            fg=p["text"],
            selectbackground=p["accent"],
            selectforeground="#0F1A12",
            highlightthickness=0,
            borderwidth=0,
            font=("Segoe UI", 11),
            activestyle="none",
        )
        self.contact_listbox.pack(fill="both", expand=True)

    def _build_message(self, parent):
        p = self.palette

        self._section_title(parent, "Message")

        ctk.CTkLabel(
            parent,
            text="MESSAGE",
            font=("Segoe UI", 10, "bold"),
            text_color=p["muted"],
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self.message_text = ctk.CTkTextbox(
            parent,
            height=140,
            width=100,
            corner_radius=10,
            border_width=1,
            border_color=p["border"],
            fg_color=p["surface_alt"],
            text_color=p["text"],
            font=("Segoe UI", 13),
            wrap="word",
        )
        self.message_text.pack(fill="both", expand=True, pady=(0, 8))

        ctk.CTkLabel(
            parent,
            text="Example: Hello {{Name}}",
            font=("Segoe UI", 11),
            text_color=p["muted"],
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        self.attachment_button = ctk.CTkButton(
            parent,
            text="Add Attachment",
            height=40,
            corner_radius=10,
            fg_color="transparent",
            hover_color=p["surface_alt"],
            border_width=1,
            border_color=p["border"],
            text_color=p["text"],
            font=("Segoe UI", 12),
            command=self.add_attachment,
        )
        self.attachment_button.pack(fill="x", pady=(0, 8))

        self.attachment_label = ctk.CTkLabel(
            parent,
            text="No attachment selected",
            font=("Segoe UI", 11),
            text_color=p["muted"],
            anchor="w",
        )
        self.attachment_label.pack(fill="x", pady=(0, 12))

        self.random_checkbox = ctk.CTkCheckBox(
            parent,
            text="Randomise message (disabled)",
            variable=self.randomise_var,
            font=("Segoe UI", 12),
            text_color=p["text"],
            fg_color=p["accent"],
            hover_color="#3BCE72",
            checkmark_color="#0F1A12",
            border_color=p["border"],
        )
        self.random_checkbox.pack(anchor="w")
        self.random_checkbox.configure(state="disabled")
        ctk.CTkLabel(parent, text="Review each message before sending.", text_color=p["muted"], wraplength=220).pack(anchor="w")

    def _build_campaign(self, parent):
        p = self.palette

        self._section_title(parent, "Delay & campaign")

        self._field_label(parent, "MIN DELAY (SECONDS)")
        self.min_delay_entry = ctk.CTkEntry(
            parent,
            height=42,
            corner_radius=10,
            border_width=1,
            border_color=p["border"],
            fg_color=p["surface_alt"],
            text_color=p["text"],
            font=("Segoe UI", 13),
            textvariable=self.min_delay_var,
        )
        self.min_delay_entry.pack(fill="x", pady=(0, 10))

        self._field_label(parent, "MAX DELAY (SAVED ONLY)")
        self.max_delay_entry = ctk.CTkEntry(
            parent,
            height=42,
            corner_radius=10,
            border_width=1,
            border_color=p["border"],
            fg_color=p["surface_alt"],
            text_color=p["text"],
            font=("Segoe UI", 13),
            textvariable=self.max_delay_var,
        )
        self.max_delay_entry.pack(fill="x", pady=(0, 12))

        self._field_label(parent, "SCHEDULE (OPTIONAL)")
        ctk.CTkEntry(parent, textvariable=self.schedule_var, placeholder_text="YYYY-MM-DD HH:MM", fg_color=p["surface_alt"], border_color=p["border"]).pack(fill="x", pady=(0,10))
        ctk.CTkButton(parent, text="Preview Message", fg_color="transparent", border_width=1, border_color=p["border"], command=self.preview).pack(fill="x", pady=(0,10))
        self.start_button = ctk.CTkButton(
            parent,
            text="Start Campaign",
            height=42,
            corner_radius=10,
            fg_color=p["accent"],
            hover_color="#3BCE72",
            text_color="#0F1A12",
            font=("Segoe UI", 13, "bold"),
            command=self.start_campaign,
        )
        self.start_button.pack(fill="x", pady=(0, 10))

        self.clear_button = ctk.CTkButton(
            parent,
            text="Clear",
            height=42,
            corner_radius=10,
            fg_color="transparent",
            hover_color=p["surface_alt"],
            border_width=1,
            border_color=p["border"],
            text_color=p["text"],
            font=("Segoe UI", 13),
            command=self.clear_form,
        )
        self.clear_button.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            parent,
            text="STATUS",
            font=("Segoe UI", 10, "bold"),
            text_color=p["muted"],
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self.status_box = FlatFrame(
            parent,
            fg_color=p["surface_alt"],
            corner_radius=10,
        )
        self.status_box.pack(fill="both", expand=True)

        self.status_label = ctk.CTkLabel(
            self.status_box,
            text="Ready",
            font=("Segoe UI", 12),
            text_color=p["accent"],
            wraplength=170,
            justify="left",
            anchor="nw",
        )
        self.status_label.pack(fill="both", expand=True, padx=14, pady=14)

    def set_status(self, message, kind="success"):
        colors = {
            "success": self.palette["accent"],
            "error": self.palette["error"],
            "warning": self.palette["warning"],
            "muted": self.palette["muted"],
        }
        self.status_label.configure(
            text=message,
            text_color=colors.get(kind, self.palette["accent"]),
        )

    def upload_excel(self):
        file_path = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[("Contact files", "*.xlsx *.csv"), ("Excel files", "*.xlsx"), ("CSV files", "*.csv")],
        )

        if not file_path:
            return

        try:
            self.contacts = self.excel_manager.read_contacts(file_path)
            self.excel_file_path = file_path

            self.excel_status_label.configure(
                text=f"{len(self.contacts)} contacts loaded",
                text_color=self.palette["accent"],
            )

            self.contact_listbox.delete(0, tk.END)
            for contact in self.contacts:
                self.contact_listbox.insert(
                    tk.END,
                    f"{contact['name']} - {contact['phone_number']}",
                )

            self.set_status("Excel file loaded successfully.", "success")
        except Exception as e:
            self.set_status(f"Excel upload failed: {e}", "error")

    def download_sample(self):
        file_path = filedialog.asksaveasfilename(
            title="Save Sample Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile="sample_contacts.xlsx",
        )

        if not file_path:
            return

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Contacts"

        sheet["A1"] = "Name"
        sheet["B1"] = "Phone Number"
        sheet["C1"] = "Company"
        sheet["D1"] = "City"
        sheet["E1"] = "Consent"

        sheet["A2"] = "John"
        sheet["B2"] = "+27000000001"
        sheet["C2"] = "Example Company"
        sheet["D2"] = "Pretoria"
        sheet["E2"] = "No"

        workbook.save(file_path)

        self.set_status("Sample Excel file created successfully.", "success")

    def add_attachment(self):
        file_path = filedialog.askopenfilename(title="Select Attachment")

        if not file_path:
            return

        self.attachment_path = file_path
        self.attachment_label.configure(
            text="Attachment selected",
            text_color=self.palette["accent"],
        )
        self.set_status("Attachment added successfully.", "success")

    def preview(self):
        try:
            selected = self.contact_listbox.curselection()
            contacts = [self.contacts[selected[0]]] if selected else self.contacts
            result = self.controller.create_preview(contacts, self.message_text.get("1.0", "end").strip())
            messagebox.showinfo("Message preview", result)
        except Exception as error:
            self.set_status(str(error), "error")

    def start_campaign(self):
        try:
            when = self.schedule_var.get().strip()
            scheduled = datetime.strptime(when, "%Y-%m-%d %H:%M") if when else None
            if scheduled and scheduled < datetime.now(): raise ValueError("Choose a future schedule time.")
            message = self.message_text.get("1.0", "end").strip()
            if not self.contacts or not message: raise ValueError("Import contacts and enter a message first.")
            if not all(c.get("consent") for c in self.contacts): raise ValueError("Every contact must have Consent = Yes, based on actual permission.")
            if not messagebox.askyesno("Confirm campaign", f"Queue {len(self.contacts)} messages for individual review in WhatsApp Web?"):
                return
            saved_count = self.controller.save_campaign(self.contacts, message, False, self.attachment_path, self.min_delay_entry.get(), self.max_delay_entry.get(), scheduled)
            self.set_status(f"{saved_count} messages queued. Open Scheduling to review.", "success")
            if self.on_campaign_saved: self.on_campaign_saved()
        except Exception as error:
            self.set_status(str(error), "error")

    def clear_form(self):
        self.excel_file_path = None
        self.attachment_path = None
        self.contacts = []

        self.message_text.delete("1.0", "end")

        self.min_delay_var.set("5")
        self.max_delay_var.set("10")

        self.contact_listbox.delete(0, tk.END)

        self.excel_status_label.configure(
            text="No Excel file selected",
            text_color=self.palette["muted"],
        )
        self.attachment_label.configure(
            text="No attachment selected",
            text_color=self.palette["muted"],
        )
        self.randomise_var.set(False)
        self.schedule_var.set("")
        self.set_status("Ready", "success")
