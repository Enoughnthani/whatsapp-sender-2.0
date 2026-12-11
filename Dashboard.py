import sys
from pathlib import Path
import customtkinter as ctk
from theme import FlatFrame, ScrollPage
from database import query
from SchedulingPage.SchedulingGUI import SchedulingGUI

BASE_DIR = Path(__file__).resolve().parent

PAGE_PATHS = [
    BASE_DIR / "ConnectWhatsAppPage" / "ConnectWhatsAppPage",
    BASE_DIR / "BulkMessagePage" / "BulkMessagePage",
    BASE_DIR / "Antiban Settings Page" / "Antiban Settings Page"
]

for path in PAGE_PATHS:
    sys.path.insert(0, str(path))

from connect_whatsapp_gui import ConnectWhatsAppGUI
from BulkMessageGUI import BulkMessageGUI
from AntibanSettingsGUI import AntibanSettingsGUI
from AntibanSettingsController import AntibanSettingsController


class Dashboard(FlatFrame):
    def __init__(self, parent, defer_services=False):
        super().__init__(parent, fg_color="#1A1A1D", corner_radius=0)

        self.current_page = None
        self.sidebar_buttons = {}
        self.page_instances = {}
        self.antiban_controller = None
        self.stat_labels = {}
        self.services_ready = False

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_content()
        self.create_page_frames()
        self.preload_pages()
        self.show_home()
        if not defer_services:
            self.initialize_services()

    def create_sidebar(self):
        self.sidebar = FlatFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color="#141416"
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="WhatsApp Sender",
            font=("Segoe UI", 18, "bold"),
            text_color="#4ADE80"
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="VERSION 2.0",
            font=("Segoe UI", 10),
            text_color="#777780"
        ).pack(pady=(0, 30))

        buttons = [
            ("Dashboard", self.show_home),
            ("Connect WhatsApp", self.show_connect),
            ("Bulk Messaging", self.show_bulk),
            ("Anti-ban Settings", self.show_antiban),
            ("Scheduling", self.show_schedule)
        ]

        for label, command in buttons:
            button = ctk.CTkButton(
                self.sidebar,
                text=label,
                height=42,
                corner_radius=8,
                anchor="w",
                fg_color="transparent",
                hover_color="#25252A",
                text_color="#C7C7CE",
                font=("Segoe UI", 13),
                command=command
            )
            button.pack(fill="x", padx=12, pady=3)
            self.sidebar_buttons[label] = button

        ctk.CTkLabel(
            self.sidebar,
            text="WHATSAPP SENDER 2.0",
            font=("Segoe UI", 10),
            text_color="#55555E"
        ).pack(side="bottom", pady=20)

    def create_content(self):
        self.content = FlatFrame(
            self,
            fg_color="#1A1A1D",
            corner_radius=0
        )
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

    def create_page_frames(self):
        self.page_frames = {}

        for name in ["home", "connect", "bulk", "antiban", "schedule"]:
            frame = FlatFrame(
                self.content,
                fg_color="#1A1A1D",
                corner_radius=0
            )
            self.page_frames[name] = frame

    def preload_pages(self):
        self.create_home()

        self.page_instances["connect"] = ConnectWhatsAppGUI(
            self.page_frames["connect"]
        )

        self.page_instances["bulk"] = BulkMessageGUI(
            self.page_frames["bulk"], defer_services=True
        )

        antiban_gui = AntibanSettingsGUI(
            self.page_frames["antiban"]
        )
        self.page_instances["antiban"] = antiban_gui

        self.create_schedule()
        self.page_instances["bulk"].on_campaign_saved = self.show_schedule

    def initialize_services(self):
        self.page_instances["bulk"].initialize_services()
        if self.antiban_controller is None:
            controller = AntibanSettingsController(self.page_instances["antiban"])
            controller.load_latest_settings()
            self.antiban_controller = controller
        self.services_ready = True
        self.refresh_home()

    def set_active_button(self, active):
        for label, button in self.sidebar_buttons.items():
            button.configure(
                fg_color="#25352B" if label == active else "transparent",
                text_color="#4ADE80" if label == active else "#C7C7CE"
            )

    def create_stat_card(self, parent, title, value, description, accent):
        card = FlatFrame(
            parent,
            fg_color="#222226",
            corner_radius=12,
            border_width=1,
            border_color="#303036"
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 12),
            text_color="#A1A1AA"
        ).pack(anchor="w", padx=14, pady=(14, 4))

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Segoe UI", 27, "bold"),
            text_color=accent
        )
        value_label.pack(anchor="w", padx=14)
        self.stat_labels[title] = value_label

        ctk.CTkLabel(
            card,
            text=description,
            font=("Segoe UI", 11),
            text_color="#777780"
        ).pack(anchor="w", padx=14, pady=(3, 14))

        return card

    def create_home(self):
        scroll = ScrollPage(self.page_frames["home"])
        scroll.pack(fill="both", expand=True, padx=24, pady=24)
        page = scroll.content

        ctk.CTkLabel(
            page,
            text="Dashboard",
            font=("Segoe UI", 28, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w")

        ctk.CTkLabel(
            page,
            text="Monitor your WhatsApp messaging activity",
            font=("Segoe UI", 13),
            text_color="#888891"
        ).pack(anchor="w", pady=(4, 18))

        stats = FlatFrame(page, fg_color="transparent")
        stats.pack(fill="x")

        stat_data = [
            ("Messages Sent", "0", "Manually confirmed", "#4ADE80"),
            ("Successful", "0", "Marked sent", "#60A5FA"),
            ("Failed", "0", "Marked failed", "#F87171"),
            ("Pending", "0", "Awaiting review", "#FBBF24")
        ]

        for index, data in enumerate(stat_data):
            card = self.create_stat_card(stats, *data)
            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(0, 6) if index == 0 else (6, 0) if index == 3 else 6,
                pady=0
            )
            stats.grid_columnconfigure(index, weight=1, uniform="stats")

        connection = FlatFrame(
            page,
            fg_color="#222226",
            corner_radius=12,
            border_width=1,
            border_color="#303036"
        )
        connection.pack(fill="x", pady=(14, 16))

        connection_header = FlatFrame(
            connection,
            fg_color="transparent"
        )
        connection_header.pack(fill="x", padx=14, pady=(14, 4))

        ctk.CTkLabel(
            connection_header,
            text="WhatsApp Connection",
            font=("Segoe UI", 16, "bold"),
            text_color="#FFFFFF"
        ).pack(side="left")

        self.connection_label = ctk.CTkLabel(
            connection_header,
            text="● Disconnected",
            font=("Segoe UI", 12, "bold"),
            text_color="#F87171"
        )
        self.connection_label.pack(side="right")

        ctk.CTkLabel(
            connection,
            text="Connect your WhatsApp account to start sending messages.",
            font=("Segoe UI", 12),
            text_color="#888891"
        ).pack(anchor="w", padx=14, pady=(5, 14))

        ctk.CTkLabel(
            page,
            text="Quick Actions",
            font=("Segoe UI", 18, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(5, 12))

        actions = FlatFrame(page, fg_color="transparent")
        actions.pack(fill="x")

        action_data = [
            ("Connect WhatsApp", "Connect your WhatsApp account", self.show_connect),
            ("New Campaign", "Create a bulk messaging campaign", self.show_bulk),
            ("Anti-ban Settings", "Manage messaging preferences", self.show_antiban),
            ("Scheduling", "Manage scheduled messages", self.show_schedule)
        ]

        for index, (title, description, command) in enumerate(action_data):
            action = FlatFrame(
                actions,
                fg_color="#222226",
                corner_radius=12,
                border_width=1,
                border_color="#303036"
            )
            action.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=(0, 6) if index % 2 == 0 else (6, 0),
                pady=(0, 10)
            )

            action.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                action,
                text=title,
                font=("Segoe UI", 15, "bold"),
                text_color="#4ADE80",
                anchor="w"
            ).grid(row=0, column=0, sticky="ew", padx=(14, 6), pady=(12, 0))

            ctk.CTkLabel(
                action,
                text=description,
                font=("Segoe UI", 11),
                text_color="#9999A2",
                anchor="w"
            ).grid(row=1, column=0, columnspan=2, sticky="ew", padx=14, pady=(2, 12))

            ctk.CTkButton(
                action,
                text="Open",
                width=65,
                height=28,
                corner_radius=7,
                fg_color="#25352B",
                hover_color="#31503B",
                text_color="#4ADE80",
                command=command
            ).grid(row=0, column=1, sticky="e", padx=(4, 14), pady=(12, 0))

        actions.grid_columnconfigure(0, weight=1, uniform="actions")
        actions.grid_columnconfigure(1, weight=1, uniform="actions")

        recent = FlatFrame(
            page,
            fg_color="#222226",
            corner_radius=12,
            border_width=1,
            border_color="#303036"
        )
        recent.pack(fill="x", pady=(4, 10))

        ctk.CTkLabel(
            recent,
            text="Recent Activity",
            font=("Segoe UI", 16, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", padx=14, pady=(18, 12))

        self.recent_label = ctk.CTkLabel(
            recent,
            text="No recent activity to display.",
            font=("Segoe UI", 12),
            text_color="#777780"
        )
        self.recent_label.pack(anchor="w", padx=14, pady=(0, 20))

    def create_schedule(self):
        self.page_instances["schedule"] = SchedulingGUI(self.page_frames["schedule"],self.page_instances["bulk"],self.page_instances["connect"])

    def refresh_home(self):
        if not self.services_ready: return
        try:
            rows=query("SELECT send_status, COUNT(*) AS n FROM bulk_messages GROUP BY send_status")
            counts={r['send_status']:r['n'] for r in rows}
            for title,value in {'Messages Sent':counts.get('Sent',0),'Successful':counts.get('Sent',0),'Failed':counts.get('Failed',0),'Pending':counts.get('Pending',0)}.items():
                self.stat_labels[title].configure(text=str(value))
            connected=self.page_instances['connect'].web_manager.is_logged_in()
            self.connection_label.configure(text='● Connected' if connected else '● Disconnected',text_color='#4ADE80' if connected else '#F87171')
            recent=query('SELECT contact_name,send_status,created_at FROM bulk_messages ORDER BY id DESC LIMIT 5')
            self.recent_label.configure(text='\n'.join(f"{r['contact_name']} — {r['send_status']}" for r in recent) or 'No recent activity to display.')
        except Exception as error:
            self.recent_label.configure(text=f'Database refresh failed: {error}')

    def show_page(self, name, label):
        if self.current_page == name:
            return
        if self.current_page is not None:
            self.page_frames[self.current_page].grid_remove()
        self.page_frames[name].grid(row=0, column=0, sticky="nsew")
        self.page_frames[name].tkraise()
        self.current_page = name
        self.set_active_button(label)

    def show_home(self):
        self.show_page("home", "Dashboard")
        self.refresh_home()

    def show_connect(self):
        self.show_page("connect", "Connect WhatsApp")

    def show_bulk(self):
        self.show_page("bulk", "Bulk Messaging")

    def show_antiban(self):
        self.show_page("antiban", "Anti-ban Settings")

    def show_schedule(self):
        self.show_page("schedule", "Scheduling")
        self.page_instances["schedule"].refresh()
