import tkinter as tk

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

CARD_RADIUS = 16
BTN_RADIUS = 10


def nav_button(master, text, command, **kwargs):
    defaults = dict(
        text=text,
        command=command,
        bg=SURFACE,
        fg=TEXT,
        activebackground=HIGHLIGHT,
        activeforeground=TEXT,
        relief="flat",
        bd=0,
        padx=12,
        pady=6,
        cursor="hand2",
        highlightthickness=0,
    )
    defaults.update(kwargs)
    return tk.Button(master, **defaults)


def primary_button(master, **kwargs):
    defaults = dict(
        fg_color=SIDEBAR,
        hover_color=SIDEBAR_HOVER,
        text_color="white",
        corner_radius=BTN_RADIUS,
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
        height=38,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(master, **defaults)


def section_card(master, **kwargs):
    defaults = dict(
        fg_color=SURFACE,
        corner_radius=CARD_RADIUS,
        border_width=1,
        border_color=BORDER,
    )
    defaults.update(kwargs)
    return ctk.CTkFrame(master, **defaults)


class StatusPill(ctk.CTkLabel):
    def __init__(self, master, available=True):
        text = "Disponible" if available else "Emprunté"
        fg = HIGHLIGHT if available else "#E5E7EB"
        text_color = SIDEBAR if available else TEXT
        super().__init__(
            master,
            text=text,
            fg_color=fg,
            text_color=text_color,
            corner_radius=10,
            padx=10,
            pady=4,
        )

    def set_status(self, available):
        self.configure(
            text="Disponible" if available else "Emprunté",
            fg_color=HIGHLIGHT if available else "#E5E7EB",
            text_color=SIDEBAR if available else TEXT,
        )


class BookRow(ctk.CTkFrame):
    def __init__(self, master, record, on_select, selected=False, show_borrower=True):
        super().__init__(
            master,
            fg_color=HIGHLIGHT if selected else SURFACE,
            corner_radius=10,
            border_width=1,
            border_color=BORDER,
            height=56,
        )
        self.record = record
        self.on_select = on_select
        self.selected = selected
        self.pack_propagate(False)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_columnconfigure(2, weight=2)
        self.grid_columnconfigure(3, weight=1)
        self.grid_columnconfigure(4, weight=1)

        self.title = self._label(record["title"], 0)
        self.author = self._label(record["author"], 1)
        self.isbn = self._label(record["isbn"], 2)
        pill_frame = ctk.CTkFrame(self, fg_color="transparent")
        pill_frame.grid(row=0, column=3, sticky="w", padx=8, pady=10)
        self.pill = StatusPill(pill_frame, record["available"])
        self.pill.pack(anchor="w")
        borrower = record.get("borrower_id", "") or "—"
        self.borrower = self._label(borrower if show_borrower else "", 4)

        for widget in [self, self.title, self.author, self.isbn, self.borrower, pill_frame, self.pill]:
            widget.bind("<Button-1>", self._handle_click)

    def _label(self, text, column):
        label = ctk.CTkLabel(
            self,
            text=text,
            anchor="w",
            text_color=TEXT,
        )
        label.grid(row=0, column=column, sticky="ew", padx=8, pady=10)
        return label

    def _handle_click(self, _event=None):
        self.on_select(self.record["isbn"])

    def set_selected(self, selected):
        self.selected = selected
        self.configure(fg_color=HIGHLIGHT if selected else SURFACE)


class UserRow(ctk.CTkFrame):
    def __init__(self, master, record, on_select, selected=False):
        super().__init__(
            master,
            fg_color=HIGHLIGHT if selected else SURFACE,
            corner_radius=10,
            border_width=1,
            border_color=BORDER,
            height=56,
        )
        self.record = record
        self.on_select = on_select
        self.selected = selected
        self.pack_propagate(False)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_columnconfigure(2, weight=2)

        self.name = self._label(record["name"], 0)
        self.user_id = self._label(record["id"], 1)
        count = len(record.get("borrowed_books") or [])
        self.loan_pill = ctk.CTkLabel(
            self,
            text=self._loan_text(count),
            fg_color=HIGHLIGHT if count == 0 else "#E5E7EB",
            text_color=SIDEBAR if count == 0 else TEXT,
            corner_radius=10,
            padx=10,
            pady=4,
        )
        self.loan_pill.grid(row=0, column=2, sticky="w", padx=8, pady=10)

        for widget in [self, self.name, self.user_id, self.loan_pill]:
            widget.bind("<Button-1>", self._handle_click)

    @staticmethod
    def _loan_text(count):
        return "Aucun" if count == 0 else f"{count} emprunt(s)"

    def _label(self, text, column):
        label = ctk.CTkLabel(
            self,
            text=text,
            anchor="w",
            text_color=TEXT,
        )
        label.grid(row=0, column=column, sticky="ew", padx=8, pady=10)
        return label

    def _handle_click(self, _event=None):
        self.on_select(self.record["id"])

    def set_selected(self, selected):
        self.selected = selected
        self.configure(fg_color=HIGHLIGHT if selected else SURFACE)


from .AccueilPage import AccueilPage
from .LivrePage import LivrePage
from .UtilisateurPage import UtilisateurPage
