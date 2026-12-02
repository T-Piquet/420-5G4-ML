import tkinter.messagebox as messagebox

import customtkinter as ctk

import bibliotheque
import theme
from widgets import BookRow, StatCard, section_card


class HomePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        header.columnconfigure(0, weight=1)
        ctk.CTkLabel(
            header, text="Accueil", font=theme.FONT_TITLE, text_color=theme.TEXT
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text="Vue d'ensemble de la bibliothèque",
            font=theme.FONT_BODY,
            text_color=theme.MUTED,
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))
        theme.secondary_button(header, text="Recharger", width=120, command=self.app.reload_data).grid(
            row=0, column=1, rowspan=2, sticky="e"
        )

        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        for i in range(3):
            stats.columnconfigure(i, weight=1)
        self.total_card = StatCard(stats, "Livres", 0, theme.INFO)
        self.total_card.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.available_card = StatCard(stats, "Disponibles", 0, theme.SUCCESS)
        self.available_card.grid(row=0, column=1, sticky="ew", padx=8)
        self.checked_out_card = StatCard(stats, "Empruntés", 0, "#D97706")
        self.checked_out_card.grid(row=0, column=2, sticky="ew", padx=(8, 0))

        list_card = section_card(self)
        list_card.grid(row=2, column=0, sticky="nsew")
        list_card.columnconfigure(0, weight=1)
        list_card.rowconfigure(2, weight=1)

        list_header = ctk.CTkFrame(list_card, fg_color="transparent")
        list_header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        list_header.columnconfigure(0, weight=1)
        ctk.CTkLabel(
            list_header, text="Livres", font=theme.FONT_SECTION, text_color=theme.TEXT
        ).grid(row=0, column=0, sticky="w")
        theme.secondary_button(
            list_header, text="Gérer", width=100, command=lambda: self.app.show_page("books")
        ).grid(row=0, column=1, sticky="e")

        head = ctk.CTkFrame(list_card, fg_color="transparent")
        head.grid(row=1, column=0, sticky="ew", padx=20)
        for col, weight in enumerate((3, 2, 2, 1, 1)):
            head.columnconfigure(col, weight=weight)
        for col, text in enumerate(["Titre", "Auteur", "ISBN", "Statut", "Emprunteur"]):
            ctk.CTkLabel(
                head, text=text, font=theme.FONT_SMALL_BOLD, text_color=theme.MUTED, anchor="w"
            ).grid(row=0, column=col, sticky="ew", padx=8, pady=(0, 8))

        self.list_container = ctk.CTkScrollableFrame(
            list_card, fg_color="transparent", corner_radius=0
        )
        self.list_container.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.list_container.columnconfigure(0, weight=1)

    def refresh(self):
        library = self.app.library
        self.total_card.set_value(library.get_total_books())
        self.available_card.set_value(library.get_available_book_count())
        self.checked_out_card.set_value(library.get_checked_out_book_count())

        for child in self.list_container.winfo_children():
            child.destroy()

        records = bibliotheque.book_records(library)
        if not records:
            ctk.CTkLabel(
                self.list_container,
                text="Aucun livre chargé.",
                font=theme.FONT_BODY,
                text_color=theme.MUTED,
            ).grid(row=0, column=0, sticky="w", padx=8, pady=16)
            return

        for row, record in enumerate(records):
            BookRow(
                self.list_container,
                record,
                on_select=lambda isbn: self.app.show_book(isbn),
                selected=False,
            ).grid(row=row, column=0, sticky="ew", pady=4)


class BooksPage(ctk.CTkFrame):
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
            header, text="Livres", font=theme.FONT_TITLE, text_color=theme.TEXT
        ).grid(row=0, column=0, sticky="w")
        self.count_label = ctk.CTkLabel(
            header, text="", font=theme.FONT_BODY, text_color=theme.MUTED
        )
        self.count_label.grid(row=0, column=1, sticky="w", padx=12)
        theme.secondary_button(header, text="Retour", width=100, command=lambda: self.app.show_page("home")).grid(
            row=0, column=2, sticky="e"
        )

        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        controls.columnconfigure(1, weight=1)
        ctk.CTkLabel(controls, text="Recherche", font=theme.FONT_BODY, text_color=theme.MUTED).grid(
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
            border_color=theme.BORDER,
        ).grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.filter_var = ctk.StringVar(value="Tous")
        ctk.CTkSegmentedButton(
            controls,
            values=["Tous", "Disponibles", "Empruntés"],
            variable=self.filter_var,
            command=lambda _: self.refresh(),
            selected_color=theme.SIDEBAR,
            selected_hover_color=theme.SIDEBAR_HOVER,
            unselected_color=theme.SURFACE,
            unselected_hover_color="#F0F2ED",
            text_color=theme.TEXT,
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
                list_head, text=text, font=theme.FONT_SMALL_BOLD, text_color=theme.MUTED, anchor="w"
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
            self.form_card, text="Détail du livre", font=theme.FONT_SECTION, text_color=theme.TEXT
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 12))

        self.title_var = ctk.StringVar()
        self.author_var = ctk.StringVar()
        self.isbn_var = ctk.StringVar()
        self.borrower_var = ctk.StringVar()
        self.available_var = ctk.BooleanVar(value=True)

        self._field("Titre", self.title_var, 1)
        self._field("Auteur", self.author_var, 2)
        self._field("ISBN", self.isbn_var, 3)

        ctk.CTkLabel(self.form_card, text="Disponible", font=theme.FONT_BODY, text_color=theme.TEXT).grid(
            row=4, column=0, sticky="w", padx=20, pady=8
        )
        self.available_check = ctk.CTkCheckBox(
            self.form_card,
            text="",
            variable=self.available_var,
            command=self.on_available_change,
            fg_color=theme.SIDEBAR,
            hover_color=theme.SIDEBAR_HOVER,
        )
        self.available_check.grid(row=4, column=1, sticky="w", padx=(0, 20), pady=8)

        ctk.CTkLabel(self.form_card, text="Emprunteur", font=theme.FONT_BODY, text_color=theme.TEXT).grid(
            row=5, column=0, sticky="w", padx=20, pady=8
        )
        self.borrower_menu = ctk.CTkComboBox(
            self.form_card,
            variable=self.borrower_var,
            values=[""],
            height=36,
            border_color=theme.BORDER,
            button_color=theme.SIDEBAR,
            button_hover_color=theme.SIDEBAR_HOVER,
        )
        self.borrower_menu.grid(row=5, column=1, sticky="ew", padx=(0, 20), pady=8)

        actions = ctk.CTkFrame(self.form_card, fg_color="transparent")
        actions.grid(row=6, column=0, columnspan=2, sticky="ew", padx=20, pady=(16, 8))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        self.add_button = theme.primary_button(actions, text="Ajouter", command=self.add_book)
        self.add_button.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.update_button = theme.primary_button(actions, text="Modifier", command=self.update_book, state="disabled")
        self.update_button.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        secondary = ctk.CTkFrame(self.form_card, fg_color="transparent")
        secondary.grid(row=7, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 8))
        secondary.columnconfigure(0, weight=1)
        secondary.columnconfigure(1, weight=1)
        theme.secondary_button(secondary, text="Réinitialiser", command=self.clear_form).grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        theme.secondary_button(secondary, text="Enregistrer", command=self.save_data).grid(
            row=0, column=1, sticky="ew", padx=(6, 0)
        )

        self.feedback = ctk.CTkLabel(
            self.form_card, text="", font=theme.FONT_SMALL, text_color=theme.MUTED,
            wraplength=320, justify="left"
        )
        self.feedback.grid(row=8, column=0, columnspan=2, sticky="sw", padx=20, pady=(8, 20))
        self.on_available_change()

    def _field(self, label, var, row):
        ctk.CTkLabel(self.form_card, text=label, font=theme.FONT_BODY, text_color=theme.TEXT).grid(
            row=row, column=0, sticky="w", padx=20, pady=8
        )
        ctk.CTkEntry(
            self.form_card, textvariable=var, height=36, corner_radius=10, border_color=theme.BORDER
        ).grid(row=row, column=1, sticky="ew", padx=(0, 20), pady=8)

    def refresh(self):
        self.records = bibliotheque.book_records(self.app.library)
        users = self.app.get_user_options()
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
                self.list_container, text="Aucun livre.", font=theme.FONT_BODY, text_color=theme.MUTED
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

    def validate(self, values, ignore_isbn=None):
        labels = {"title": "Titre", "author": "Auteur", "isbn": "ISBN"}
        for field, label in labels.items():
            value = values[field]
            if not value:
                messagebox.showerror("Champs requis", f"Le champ {label} est obligatoire.")
                return False
            if any(sep in value for sep in ("|", "\n", "\r")):
                messagebox.showerror("Caractère interdit", f"Le champ {label} ne peut pas contenir '|' ou un retour à la ligne.")
                return False
        if not values["available"]:
            borrower = values["borrower_id"]
            if not borrower:
                messagebox.showerror("Emprunteur requis", "Choisissez un ID emprunteur pour un livre emprunté.")
                return False
            if borrower not in bibliotheque.user_ids(self.app.library):
                # accept "ID - name"
                borrower_id = borrower.split(" - ", 1)[0].strip()
                if borrower_id in bibliotheque.user_ids(self.app.library):
                    values["borrower_id"] = borrower_id
                else:
                    messagebox.showerror("Emprunteur inconnu", "Cet ID emprunteur n'existe pas dans users.txt.")
                    return False
        for record in bibliotheque.book_records(self.app.library):
            if record["isbn"] == values["isbn"] and record["isbn"] != ignore_isbn:
                messagebox.showerror("ISBN dupliqué", "Cet ISBN est déjà utilisé par un autre livre.")
                return False
        return True

    def add_book(self):
        values = self.read_form()
        if not self.validate(values):
            return
        if not bibliotheque.add_book(
            self.app.library, values["title"], values["author"], values["isbn"], values["available"], values["borrower_id"]
        ):
            messagebox.showerror("Ajout impossible", "Le livre n'a pas pu être ajouté.")
            return
        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text="Livre ajouté.")

    def update_book(self):
        if not self.selected_isbn:
            messagebox.showwarning("Aucune sélection", "Sélectionnez d'abord un livre dans la liste.")
            return
        values = self.read_form()
        if not self.validate(values, self.selected_isbn):
            return
        selected = next((r for r in self.records if r["isbn"] == self.selected_isbn), None)
        if selected and not selected["available"] and values["isbn"] != self.selected_isbn:
            messagebox.showerror("ISBN verrouillé", "L'ISBN d'un livre emprunté ne peut pas être modifié.")
            return
        if not bibliotheque.update_book(
            self.app.library, self.selected_isbn, values["title"], values["author"], values["isbn"], values["available"], values["borrower_id"]
        ):
            messagebox.showerror("Modification impossible", "Le livre n'a pas pu être modifié.")
            return
        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text="Livre modifié.")

    def save_data(self):
        if bibliotheque.save_with_backup(self.app.file_manager, self.app.library):
            self.feedback.configure(text="Données enregistrées avec une copie .backup.")
            messagebox.showinfo("Sauvegarde", "Données enregistrées avec une copie .backup.")
        else:
            messagebox.showerror("Erreur", "La sauvegarde a échoué.")
