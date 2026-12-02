import customtkinter as ctk

import theme


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_navigate):
        super().__init__(
            master,
            width=theme.SIDEBAR_WIDTH,
            corner_radius=theme.CARD_RADIUS,
            fg_color=theme.SIDEBAR,
        )
        self.on_navigate = on_navigate
        self.buttons = {}
        self.pack_propagate(False)

        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(28, 24))
        ctk.CTkLabel(
            brand,
            text="Bibliothèque",
            font=("TkDefaultFont", 22, "bold"),
            text_color="white",
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand,
            text="Gestion de livres",
            font=theme.FONT_SMALL,
            text_color="#DCE8C7",
        ).pack(anchor="w", pady=(2, 0))

        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=12)

        self._add_nav_button(nav, "home", "Accueil")
        self._add_nav_button(nav, "books", "Livres")

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=20, pady=20)
        ctk.CTkLabel(
            footer,
            text="Données locales",
            font=theme.FONT_SMALL,
            text_color="#DCE8C7",
        ).pack(anchor="w")

    def _add_nav_button(self, parent, key, text):
        button = ctk.CTkButton(
            parent,
            text=text,
            anchor="w",
            height=40,
            corner_radius=10,
            fg_color="transparent",
            hover_color=theme.SIDEBAR_HOVER,
            text_color="white",
            font=theme.FONT_BODY_BOLD,
            command=lambda k=key: self.on_navigate(k),
        )
        button.pack(fill="x", pady=4)
        self.buttons[key] = button

    def set_active(self, key):
        for name, button in self.buttons.items():
            button.configure(
                fg_color=theme.SIDEBAR_ACTIVE if name == key else "transparent"
            )


class StatCard(ctk.CTkFrame):
    def __init__(self, master, title, value="0", accent=theme.INFO):
        super().__init__(
            master,
            fg_color=theme.SURFACE,
            corner_radius=theme.CARD_RADIUS,
            border_width=1,
            border_color=theme.BORDER,
        )
        self.title_label = ctk.CTkLabel(
            self, text=title, font=theme.FONT_BODY, text_color=theme.MUTED
        )
        self.title_label.pack(anchor="w", padx=20, pady=(18, 0))

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=20, pady=(4, 18))
        self.value_label = ctk.CTkLabel(
            bottom, text=str(value), font=theme.FONT_CARD_VALUE, text_color=theme.TEXT
        )
        self.value_label.pack(side="left")
        self.accent = ctk.CTkFrame(bottom, width=12, height=12, corner_radius=6, fg_color=accent)
        self.accent.pack(side="right", pady=(10, 0))

    def set_value(self, value):
        self.value_label.configure(text=str(value))


class StatusPill(ctk.CTkLabel):
    def __init__(self, master, available=True):
        text = "Disponible" if available else "Emprunté"
        fg = theme.HIGHLIGHT if available else "#E5E7EB"
        text_color = theme.SIDEBAR if available else theme.TEXT
        super().__init__(
            master,
            text=text,
            fg_color=fg,
            text_color=text_color,
            corner_radius=10,
            font=theme.FONT_SMALL_BOLD,
            padx=10,
            pady=4,
        )

    def set_status(self, available):
        self.configure(
            text="Disponible" if available else "Emprunté",
            fg_color=theme.HIGHLIGHT if available else "#E5E7EB",
            text_color=theme.SIDEBAR if available else theme.TEXT,
        )


class BookRow(ctk.CTkFrame):
    def __init__(self, master, record, on_select, selected=False, show_borrower=True):
        super().__init__(
            master,
            fg_color=theme.HIGHLIGHT if selected else theme.SURFACE,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER,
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

        self.title = self._label(record["title"], 0, bold=True)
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

    def _label(self, text, column, bold=False):
        label = ctk.CTkLabel(
            self,
            text=text,
            anchor="w",
            font=theme.FONT_BODY_BOLD if bold else theme.FONT_BODY,
            text_color=theme.TEXT,
        )
        label.grid(row=0, column=column, sticky="ew", padx=8, pady=10)
        return label

    def _handle_click(self, _event=None):
        self.on_select(self.record["isbn"])

    def set_selected(self, selected):
        self.selected = selected
        self.configure(fg_color=theme.HIGHLIGHT if selected else theme.SURFACE)


def section_card(master, **kwargs):
    defaults = dict(
        fg_color=theme.SURFACE,
        corner_radius=theme.CARD_RADIUS,
        border_width=1,
        border_color=theme.BORDER,
    )
    defaults.update(kwargs)
    return ctk.CTkFrame(master, **defaults)
