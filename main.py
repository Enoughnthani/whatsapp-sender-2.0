import customtkinter as ctk
from theme import BG
from login_page import ActivationPage
from Dashboard import Dashboard

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


class WhatsAppSenderApp(ctk.CTk):
    WIDTH = 1200
    HEIGHT = 720

    def __init__(self):
        super().__init__()
        self.withdraw()
        self.title("WhatsApp Sender 2.0")
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}")
        self.minsize(1080, 640)
        self.configure(fg_color=BG)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.dashboard = Dashboard(self, defer_services=True)
        self.activation_page = ActivationPage(self, on_success=self.show_dashboard)
        self.activation_page.grid(row=0, column=0, sticky="nsew")
        self.after_idle(self._show_centered)
        self.protocol("WM_DELETE_WINDOW", self.close_app)

    def close_app(self):
        try:
            page = self.dashboard.page_instances["connect"]
            page.web_manager.close_browser()
            if self.dashboard.services_ready: page.manager.disconnect()
        except Exception:
            pass
        self.destroy()

    def _show_centered(self):
        self.update_idletasks()
        x = max(0, (self.winfo_screenwidth() - self._apply_window_scaling(self.WIDTH)) // 2)
        y = max(0, (self.winfo_screenheight() - self._apply_window_scaling(self.HEIGHT)) // 2)
        self.geometry(f"+{x}+{y}")
        self.deiconify()

    def show_dashboard(self):
        try:
            self.dashboard.initialize_services()
        except Exception as error:
            self.activation_page.show_error(f"Could not load dashboard: {error}")
            return
        self.dashboard.grid(row=0, column=0, sticky="nsew")
        self.dashboard.tkraise()
        self.activation_page.grid_remove()


if __name__ == "__main__":
    WhatsAppSenderApp().mainloop()
