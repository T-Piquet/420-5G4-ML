import customtkinter as ctk

BG = "#F7F7F4"
SURFACE = "#FFFFFF"
SIDEBAR = "#163E35"
SIDEBAR_HOVER = "#245340"
SIDEBAR_ACTIVE = "#245340"
TEXT = "#1E1E1E"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
HIGHLIGHT = "#DCE8C7"
INFO = "#0C8CE9"
SUCCESS = "#245340"
DANGER = "#B91C1C"

FONT_TITLE = ("TkDefaultFont", 28, "bold")
FONT_SECTION = ("TkDefaultFont", 18, "bold")
FONT_CARD_VALUE = ("TkDefaultFont", 30, "bold")
FONT_BODY = ("TkDefaultFont", 13)
FONT_BODY_BOLD = ("TkDefaultFont", 13, "bold")
FONT_SMALL = ("TkDefaultFont", 11)
FONT_SMALL_BOLD = ("TkDefaultFont", 11, "bold")

SIDEBAR_WIDTH = 200
CARD_RADIUS = 16
BTN_RADIUS = 10
PAD = 20


def apply_theme():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")


def primary_button(master, **kwargs):
    defaults = dict(
        fg_color=SIDEBAR,
        hover_color=SIDEBAR_HOVER,
        text_color="white",
        corner_radius=BTN_RADIUS,
        font=FONT_BODY_BOLD,
        height=38,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(master, **defaults)


def secondary_button(master, **kwargs):
    defaults = dict(
        fg_color=SURFACE,
        hover_color="#F0F2ED",
        text_color=TEXT,
        border_color=BORDER,
        border_width=1,
        corner_radius=BTN_RADIUS,
        font=FONT_BODY_BOLD,
        height=38,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(master, **defaults)
