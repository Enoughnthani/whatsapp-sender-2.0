import tkinter as tk
import customtkinter as ctk

FONT_FAMILY = "Segoe UI"


BG           = "#1A1A1D"
SIDEBAR      = "#141416"
CARD         = "#222226"
CARD_BORDER  = "#303036"
SURFACE      = "#212124"
SURFACE_ALT  = "#2A2A2E"
BORDER       = "#3A3A40"
TEXT         = "#EDEDED"
MUTED        = "#8A8A93"
MUTED_DARK   = "#777780"
FAINT        = "#55555E"
ACCENT       = "#4ADE80"
ACCENT_SOFT  = "#25352B"
ACCENT_HOVER = "#31503B"
ERROR        = "#F87171"
WARNING      = "#FBBF24"
INFO         = "#60A5FA"
ON_ACCENT    = "#0F1A12"

STATUS_COLORS = {
    "success": ACCENT,
    "error":   ERROR,
    "warning": WARNING,
    "muted":   MUTED,
    "info":    INFO,
}


def font(size, bold=False):
    return (FONT_FAMILY, size, "bold") if bold else (FONT_FAMILY, size)


def status_color(kind):
    return STATUS_COLORS.get(kind, ACCENT)




def card(parent, **kwargs):
    kwargs.setdefault("fg_color", CARD)
    kwargs.setdefault("corner_radius", 12)
    kwargs.setdefault("border_width", 1)
    kwargs.setdefault("border_color", CARD_BORDER)
    return FlatFrame(parent, **kwargs)


def panel(parent, **kwargs):
    kwargs.setdefault("fg_color", SURFACE)
    kwargs.setdefault("corner_radius", 16)
    return FlatFrame(parent, **kwargs)


def page_title(parent, title, subtitle=None):
    ctk.CTkLabel(parent, text=title, font=font(26, True),
                 text_color="#FFFFFF", anchor="w").pack(anchor="w")
    if subtitle:
        ctk.CTkLabel(parent, text=subtitle, font=font(13),
                     text_color=MUTED, anchor="w").pack(anchor="w", pady=(4, 0))


def section_title(parent, text):
    return ctk.CTkLabel(parent, text=text, font=font(16, True),
                        text_color=TEXT, anchor="w")


def field_label(parent, text):
    return ctk.CTkLabel(parent, text=text, font=font(10, True),
                        text_color=MUTED, anchor="w")


def entry(parent, **kwargs):
    options = dict(height=44, corner_radius=10, border_width=1,
                   border_color=BORDER, fg_color=SURFACE_ALT,
                   text_color=TEXT, font=font(13),
                   placeholder_text_color=MUTED)
    options.update(kwargs)
    return ctk.CTkEntry(parent, **options)


def primary_button(parent, text, command, **kwargs):
    options = dict(height=46, corner_radius=10, font=font(13, True),
                   fg_color=ACCENT, hover_color="#3BCE72",
                   text_color=ON_ACCENT)
    options.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **options)


def ghost_button(parent, text, command, **kwargs):
    options = dict(height=46, corner_radius=10, font=font(13, True),
                   fg_color="transparent", hover_color=SURFACE_ALT,
                   border_width=1, border_color=BORDER, text_color=TEXT)
    options.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **options)

class FlatFrame(tk.Frame):
    def __init__(self, parent, fg_color="transparent", corner_radius=0,
                 border_width=0, border_color=CARD_BORDER, **kwargs):
        if fg_color == "transparent":
            try:
                fg_color = parent.cget("bg")
            except (ValueError, tk.TclError):
                fg_color = parent.cget("fg_color")
        if isinstance(fg_color, (tuple, list)):
            fg_color = fg_color[1]
        super().__init__(parent, background=fg_color, bd=0,
                         highlightthickness=border_width,
                         highlightbackground=border_color,
                         highlightcolor=border_color, **kwargs)


class ScrollPage(FlatFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0,
                                yscrollincrement=24)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar = ctk.CTkScrollbar(self, orientation="vertical",
                                          command=self.canvas.yview,
                                          fg_color=BG, button_color=BORDER,
                                          button_hover_color=MUTED, width=12)
        self.scrollbar.pack(side="right", fill="y", padx=(4, 0))
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.content = FlatFrame(self.canvas, fg_color=BG)
        self.window = self.canvas.create_window(0, 0, window=self.content, anchor="nw")
        self._width = None
        self._height = None
        self._region = None
        self._pending = None
        self.canvas.bind("<Configure>", self._resize)
        self.content.bind("<Configure>", self._schedule_region)
        self.bind_all("<MouseWheel>", self._wheel, add="+")
        self.bind_all("<Button-4>", self._wheel, add="+")
        self.bind_all("<Button-5>", self._wheel, add="+")

    def _resize(self, event):
        if event.width != self._width:
            self._width = event.width
            self.canvas.itemconfigure(self.window, width=event.width)
        self._height = event.height
        self._schedule_region()

    def _schedule_region(self, event=None):
        if self._pending is None:
            self._pending = self.after_idle(self._sync_region)

    def _sync_region(self):
        self._pending = None
        region = self.canvas.bbox(self.window)
        if region and region != self._region:
            self._region = region
            self.canvas.configure(scrollregion=region)

    def _wheel(self, event):
        if not self.winfo_ismapped():
            return
        widget = event.widget
        while widget is not None and widget != self:
            if isinstance(widget, (tk.Text, tk.Listbox)):
                return
            widget = getattr(widget, "master", None)
        if widget != self:
            return
        if not self._region or self._region[3] <= (self._height or 0):
            return
        if getattr(event, "num", None) == 4:
            units = -3
        elif getattr(event, "num", None) == 5:
            units = 3
        else:
            units = -3 if event.delta > 0 else 3
        self.canvas.yview_scroll(units, "units")
        return "break"
