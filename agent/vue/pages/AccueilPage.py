import customtkinter as ctk

from . import MUTED, TEXT, BookRow, nav_button, secondary_button, section_card


class AccueilPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        header.columnconfigure(0, weight=1)
        ctk.CTkLabel(
            header, text="Accueil", text_color=TEXT
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text="Vue d'ensemble de la bibliothèque",
            text_color=MUTED,
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))
        secondary_button(header, text="Recharger", width=120, command=self.app.reload_data).grid(
            row=0, column=1, rowspan=2, sticky="e"
        )

        list_card = section_card(self)
        list_card.grid(row=1, column=0, sticky="nsew")
        list_card.columnconfigure(0, weight=1)
        list_card.rowconfigure(2, weight=1)

        list_header = ctk.CTkFrame(list_card, fg_color="transparent")
        list_header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        list_header.columnconfigure(0, weight=1)
        ctk.CTkLabel(
            list_header, text="Livres", text_color=TEXT
        ).grid(row=0, column=0, sticky="w")
        nav_button(
            list_header, "Gérer", command=lambda: self.app.show_page("books")
        ).grid(row=0, column=1, sticky="e")

        head = ctk.CTkFrame(list_card, fg_color="transparent")
        head.grid(row=1, column=0, sticky="ew", padx=20)
        for col, weight in enumerate((3, 2, 2, 1, 1)):
            head.columnconfigure(col, weight=weight)
        for col, text in enumerate(["Titre", "Auteur", "ISBN", "Statut", "Emprunteur"]):
            ctk.CTkLabel(
                head, text=text, text_color=MUTED, anchor="w"
            ).grid(row=0, column=col, sticky="ew", padx=8, pady=(0, 8))

        self.list_container = ctk.CTkScrollableFrame(
            list_card, fg_color="transparent", corner_radius=0
        )
        self.list_container.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.list_container.columnconfigure(0, weight=1)

    def refresh(self):
        for child in self.list_container.winfo_children():
            child.destroy()

        records = self.app.controller.book_records()
        if not records:
            ctk.CTkLabel(
                self.list_container,
                text="Aucun livre chargé.",
                text_color=MUTED,
            ).grid(row=0, column=0, sticky="w", padx=8, pady=16)
            return

        for row, record in enumerate(records):
            BookRow(
                self.list_container,
                record,
                on_select=lambda isbn: self.app.show_book(isbn),
                selected=False,
            ).grid(row=row, column=0, sticky="ew", pady=4)
