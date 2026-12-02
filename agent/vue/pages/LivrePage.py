import tkinter.messagebox as messagebox

import customtkinter as ctk

from . import (
    BORDER,
    MUTED,
    SIDEBAR,
    SIDEBAR_HOVER,
    SURFACE,
    TEXT,
    BookRow,
    nav_button,
    primary_button,
    secondary_button,
    section_card,
)


class LivrePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.selected_isbn = None
        self.records = []

        self.columnconfigure(0, weight=2)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        header.columnconfigure(1, weight=1)
        ctk.CTkLabel(
            header, text="Livres", text_color=TEXT
        ).grid(row=0, column=0, sticky="w")
        self.count_label = ctk.CTkLabel(
            header, text="", text_color=MUTED
        )
        self.count_label.grid(row=0, column=1, sticky="w", padx=12)
        nav_button(header, "Retour", command=lambda: self.app.show_page("home")).grid(
            row=0, column=2, sticky="e"
        )

        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        controls.columnconfigure(1, weight=1)
        ctk.CTkLabel(controls, text="Recherche", text_color=MUTED).grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())
        ctk.CTkEntry(
            controls,
            textvariable=self.search_var,
            placeholder_text="Titre, auteur, ISBN...",
            height=38,
            corner_radius=10,
            border_color=BORDER,
        ).grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.filter_var = ctk.StringVar(value="Tous")
        ctk.CTkSegmentedButton(
            controls,
            values=["Tous", "Disponibles", "Empruntés"],
            variable=self.filter_var,
            command=lambda _: self.refresh(),
            selected_color=SIDEBAR,
            selected_hover_color=SIDEBAR_HOVER,
            unselected_color=SURFACE,
            unselected_hover_color="#F0F2ED",
            text_color=TEXT,
        ).grid(row=0, column=2, sticky="e")

        self.list_card = section_card(self)
        self.list_card.grid(row=2, column=0, sticky="nsew", padx=(0, 8))
        self.list_card.columnconfigure(0, weight=1)
        self.list_card.rowconfigure(1, weight=1)
        list_head = ctk.CTkFrame(self.list_card, fg_color="transparent")
        list_head.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        for col, weight in enumerate((3, 2, 2, 1, 1)):
            list_head.columnconfigure(col, weight=weight)
        for col, text in enumerate(["Titre", "Auteur", "ISBN", "Statut", "Emprunteur"]):
            ctk.CTkLabel(
                list_head, text=text, text_color=MUTED, anchor="w"
            ).grid(row=0, column=col, sticky="ew", padx=8)
        self.list_container = ctk.CTkScrollableFrame(
            self.list_card, fg_color="transparent", corner_radius=0
        )
        self.list_container.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.list_container.columnconfigure(0, weight=1)

        self.form_card = section_card(self)
        self.form_card.grid(row=2, column=1, sticky="nsew", padx=(8, 0))
        self.form_card.columnconfigure(1, weight=1)
        self.form_card.rowconfigure(8, weight=1)

        ctk.CTkLabel(
            self.form_card, text="Détail du livre", text_color=TEXT
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 12))

        self.title_var = ctk.StringVar()
        self.author_var = ctk.StringVar()
        self.isbn_var = ctk.StringVar()
        self.borrower_var = ctk.StringVar()
        self.available_var = ctk.BooleanVar(value=True)

        self._field("Titre", self.title_var, 1)
        self._field("Auteur", self.author_var, 2)
        self._field("ISBN", self.isbn_var, 3)

        ctk.CTkLabel(self.form_card, text="Disponible", text_color=TEXT).grid(
            row=4, column=0, sticky="w", padx=20, pady=8
        )
        self.available_check = ctk.CTkCheckBox(
            self.form_card,
            text="",
            variable=self.available_var,
            command=self.on_available_change,
            fg_color=SIDEBAR,
            hover_color=SIDEBAR_HOVER,
        )
        self.available_check.grid(row=4, column=1, sticky="w", padx=(0, 20), pady=8)

        ctk.CTkLabel(self.form_card, text="Emprunteur", text_color=TEXT).grid(
            row=5, column=0, sticky="w", padx=20, pady=8
        )
        self.borrower_menu = ctk.CTkComboBox(
            self.form_card,
            variable=self.borrower_var,
            values=[""],
            height=36,
            border_color=BORDER,
            button_color=SIDEBAR,
            button_hover_color=SIDEBAR_HOVER,
        )
        self.borrower_menu.grid(row=5, column=1, sticky="ew", padx=(0, 20), pady=8)

        actions = ctk.CTkFrame(self.form_card, fg_color="transparent")
        actions.grid(row=6, column=0, columnspan=2, sticky="ew", padx=20, pady=(16, 8))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        self.add_button = primary_button(actions, text="Ajouter", command=self.add_book)
        self.add_button.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.update_button = primary_button(actions, text="Modifier", command=self.update_book, state="disabled")
        self.update_button.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        secondary = ctk.CTkFrame(self.form_card, fg_color="transparent")
        secondary.grid(row=7, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 8))
        secondary.columnconfigure(0, weight=1)
        secondary.columnconfigure(1, weight=1)
        secondary_button(secondary, text="Réinitialiser", command=self.clear_form).grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        secondary_button(secondary, text="Enregistrer", command=self.save_data).grid(
            row=0, column=1, sticky="ew", padx=(6, 0)
        )

        self.feedback = ctk.CTkLabel(
            self.form_card, text="", text_color=MUTED,
            wraplength=320, justify="left"
        )
        self.feedback.grid(row=8, column=0, columnspan=2, sticky="sw", padx=20, pady=(8, 20))
        self.on_available_change()

    def _field(self, label, var, row):
        ctk.CTkLabel(self.form_card, text=label, text_color=TEXT).grid(
            row=row, column=0, sticky="w", padx=20, pady=8
        )
        ctk.CTkEntry(
            self.form_card, textvariable=var, height=36, corner_radius=10, border_color=BORDER
        ).grid(row=row, column=1, sticky="ew", padx=(0, 20), pady=8)

    def refresh(self):
        self.records = self.app.controller.book_records()
        users = self.app.controller.user_options()
        self.borrower_menu.configure(values=users or [""])
        self._refresh_rows()

    def _filtered_records(self):
        q = self.search_var.get().strip().lower()
        mode = self.filter_var.get()
        out = []
        for r in self.records:
            if q and q not in f"{r['title']} {r['author']} {r['isbn']} {r['borrower_id']}".lower():
                continue
            if mode == "Disponibles" and not r["available"]:
                continue
            if mode == "Empruntés" and r["available"]:
                continue
            out.append(r)
        return out

    def _refresh_rows(self):
        for child in self.list_container.winfo_children():
            child.destroy()
        rows = self._filtered_records()
        self.count_label.configure(text=f"{len(rows)} livre(s)")
        for i, record in enumerate(rows):
            BookRow(
                self.list_container,
                record,
                on_select=self.select_book,
                selected=record["isbn"] == self.selected_isbn,
            ).grid(row=i, column=0, sticky="ew", pady=4)
        if not rows:
            ctk.CTkLabel(
                self.list_container, text="Aucun livre.", text_color=MUTED
            ).grid(row=0, column=0, sticky="w", padx=8, pady=16)

    def select_book(self, isbn):
        for record in self.records:
            if record["isbn"] == isbn:
                self.selected_isbn = isbn
                self.title_var.set(record["title"])
                self.author_var.set(record["author"])
                self.isbn_var.set(record["isbn"])
                self.available_var.set(record["available"])
                self.borrower_var.set("")
                if not record["available"] and record["borrower_id"]:
                    options = self.borrower_menu.cget("values")
                    self.borrower_var.set(
                        next(
                            (
                                option
                                for option in options
                                if option.split(" - ", 1)[0] == record["borrower_id"]
                            ),
                            record["borrower_id"],
                        )
                    )
                self.on_available_change()
                self.update_button.configure(state="normal")
                self.feedback.configure(text="Livre sélectionné.")
                self._refresh_rows()
                return

    def on_available_change(self):
        if self.available_var.get():
            self.borrower_var.set("")
            self.borrower_menu.configure(state="disabled")
        else:
            self.borrower_menu.configure(state="normal")

    def clear_form(self):
        self.selected_isbn = None
        self.title_var.set("")
        self.author_var.set("")
        self.isbn_var.set("")
        self.borrower_var.set("")
        self.available_var.set(True)
        self.update_button.configure(state="disabled")
        self.feedback.configure(text="")
        self.on_available_change()
        self._refresh_rows()

    def read_form(self):
        return {
            "title": self.title_var.get().strip(),
            "author": self.author_var.get().strip(),
            "isbn": self.isbn_var.get().strip(),
            "available": self.available_var.get(),
            "borrower_id": self.borrower_var.get().strip(),
        }

    def add_book(self):
        values = self.read_form()
        result = self.app.controller.add_book(
            values["title"],
            values["author"],
            values["isbn"],
            values["available"],
            values["borrower_id"],
        )
        if not result.ok:
            messagebox.showerror("Ajout impossible", result.message)
            return
        self.app.refresh_all()
        self.app.pages["users"].sync_selected()
        self.clear_form()
        self.feedback.configure(text=result.message)

    def update_book(self):
        if not self.selected_isbn:
            messagebox.showwarning("Aucune sélection", "Sélectionnez d'abord un livre dans la liste.")
            return
        values = self.read_form()
        result = self.app.controller.update_book(
            self.selected_isbn,
            values["title"],
            values["author"],
            values["isbn"],
            values["available"],
            values["borrower_id"],
        )
        if not result.ok:
            messagebox.showerror("Modification impossible", result.message)
            return
        self.app.refresh_all()
        self.app.pages["users"].sync_selected()
        self.clear_form()
        self.feedback.configure(text=result.message)

    def save_data(self):
        if self.app.controller.save_with_backup():
            self.feedback.configure(text="Données enregistrées avec une copie .backup.")
            messagebox.showinfo("Sauvegarde", "Données enregistrées avec une copie .backup.")
        else:
            messagebox.showerror("Erreur", "La sauvegarde a échoué.")
