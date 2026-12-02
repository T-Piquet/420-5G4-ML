import tkinter as tk
import tkinter.messagebox as messagebox

import customtkinter as ctk

import bibliotheque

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


class HomePage(ctk.CTkFrame):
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

        records = bibliotheque.book_records(self.app.library)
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


class UsersPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.selected_id = None
        self.records = []

        self.columnconfigure(0, weight=2)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        header.columnconfigure(1, weight=1)
        ctk.CTkLabel(
            header, text="Utilisateurs", text_color=TEXT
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
            placeholder_text="Nom, ID, ISBN emprunté...",
            height=38,
            corner_radius=10,
            border_color=BORDER,
        ).grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.filter_var = ctk.StringVar(value="Tous")
        ctk.CTkSegmentedButton(
            controls,
            values=["Tous", "Avec emprunts", "Sans emprunts"],
            variable=self.filter_var,
            command=lambda _: self._refresh_rows(),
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
        for col, weight in enumerate((3, 2, 2)):
            list_head.columnconfigure(col, weight=weight)
        for col, text in enumerate(["Nom", "ID", "Emprunts"]):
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
        self.form_card.rowconfigure(7, weight=1)

        ctk.CTkLabel(
            self.form_card, text="Détail de l'utilisateur", text_color=TEXT
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 12))

        self.name_var = ctk.StringVar()
        self.id_var = ctk.StringVar()

        self._field("Nom", self.name_var, 1)
        self._field("ID", self.id_var, 2)

        ctk.CTkLabel(self.form_card, text="Emprunts", text_color=TEXT).grid(
            row=3, column=0, sticky="nw", padx=20, pady=8
        )
        self.borrowed_box = ctk.CTkTextbox(
            self.form_card,
            height=80,
            corner_radius=10,
            border_color=BORDER,
            border_width=1,
            fg_color=BG,
            text_color=TEXT,
        )
        self.borrowed_box.grid(row=3, column=1, sticky="ew", padx=(0, 20), pady=8)
        self.borrowed_box.configure(state="disabled")

        actions = ctk.CTkFrame(self.form_card, fg_color="transparent")
        actions.grid(row=4, column=0, columnspan=2, sticky="ew", padx=20, pady=(16, 8))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        primary_button(actions, text="Ajouter", command=self.add_user).grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        self.update_button = primary_button(actions, text="Modifier", command=self.update_user, state="disabled")
        self.update_button.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        secondary = ctk.CTkFrame(self.form_card, fg_color="transparent")
        secondary.grid(row=5, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 8))
        secondary.columnconfigure(0, weight=1)
        secondary.columnconfigure(1, weight=1)
        secondary_button(secondary, text="Réinitialiser", command=self.clear_form).grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        secondary_button(secondary, text="Enregistrer", command=self.save_data).grid(
            row=0, column=1, sticky="ew", padx=(6, 0)
        )

        self.delete_button = ctk.CTkButton(
            self.form_card,
            text="Supprimer",
            command=self.delete_user,
            state="disabled",
            fg_color=DANGER,
            hover_color="#991B1B",
            text_color="white",
            corner_radius=BTN_RADIUS,
            height=38,
        )
        self.delete_button.grid(row=6, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 8))

        self.feedback = ctk.CTkLabel(
            self.form_card, text="", text_color=MUTED,
            wraplength=320, justify="left"
        )
        self.feedback.grid(row=7, column=0, columnspan=2, sticky="sw", padx=20, pady=(8, 20))

    def _field(self, label, var, row):
        ctk.CTkLabel(self.form_card, text=label, text_color=TEXT).grid(
            row=row, column=0, sticky="w", padx=20, pady=8
        )
        ctk.CTkEntry(
            self.form_card, textvariable=var, height=36, corner_radius=10, border_color=BORDER
        ).grid(row=row, column=1, sticky="ew", padx=(0, 20), pady=8)

    def refresh(self):
        self.records = bibliotheque.user_records(self.app.library)
        self._refresh_rows()

    def _filtered_records(self):
        q = self.search_var.get().strip().lower()
        mode = self.filter_var.get()
        out = []
        for r in self.records:
            borrowed = r.get("borrowed_books") or []
            haystack = f"{r['name']} {r['id']} {' '.join(borrowed)}".lower()
            if q and q not in haystack:
                continue
            if mode == "Avec emprunts" and not borrowed:
                continue
            if mode == "Sans emprunts" and borrowed:
                continue
            out.append(r)
        return out

    def _refresh_rows(self):
        for child in self.list_container.winfo_children():
            child.destroy()
        rows = self._filtered_records()
        self.count_label.configure(text=f"{len(rows)} utilisateur(s)")
        for i, record in enumerate(rows):
            UserRow(
                self.list_container,
                record,
                on_select=self.select_user,
                selected=record["id"] == self.selected_id,
            ).grid(row=i, column=0, sticky="ew", pady=4)
        if not rows:
            ctk.CTkLabel(
                self.list_container, text="Aucun utilisateur.", text_color=MUTED
            ).grid(row=0, column=0, sticky="w", padx=8, pady=16)

    def select_user(self, user_id):
        for record in self.records:
            if record["id"] == user_id:
                self.selected_id = user_id
                self.name_var.set(record["name"])
                self.id_var.set(record["id"])
                self._set_borrowed(record.get("borrowed_books") or [])
                self.update_button.configure(state="normal")
                self.delete_button.configure(state="normal")
                self.feedback.configure(text="Utilisateur sélectionné.")
                self._refresh_rows()
                return

    def _set_borrowed(self, borrowed):
        text = "\n".join(borrowed) if borrowed else "Aucun livre emprunté."
        self.borrowed_box.configure(state="normal")
        self.borrowed_box.delete("1.0", "end")
        self.borrowed_box.insert("1.0", text)
        self.borrowed_box.configure(state="disabled")

    def clear_form(self):
        self.selected_id = None
        self.name_var.set("")
        self.id_var.set("")
        self._set_borrowed([])
        self.update_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")
        self.feedback.configure(text="")
        self._refresh_rows()

    def read_form(self):
        return {
            "name": self.name_var.get().strip(),
            "id": self.id_var.get().strip(),
        }

    def validate(self, values):
        labels = {"name": "Nom", "id": "ID"}
        for field, label in labels.items():
            value = values[field]
            if not value:
                messagebox.showerror("Champs requis", f"Le champ {label} est obligatoire.")
                return False
            if any(sep in value for sep in ("|", "\n", "\r")):
                messagebox.showerror("Caractère interdit", f"Le champ {label} ne peut pas contenir '|' ou un retour à la ligne.")
                return False
        for record in self.records:
            if record["id"] == values["id"] and record["id"] != self.selected_id:
                messagebox.showerror("ID dupliqué", "Cet ID est déjà utilisé par un autre utilisateur.")
                return False
        if self.selected_id and values["id"] != self.selected_id:
            selected = next((r for r in self.records if r["id"] == self.selected_id), None)
            if selected and selected.get("borrowed_books"):
                messagebox.showerror("ID verrouillé", "L'ID d'un utilisateur avec des emprunts ne peut pas être modifié.")
                return False
        return True

    def add_user(self):
        values = self.read_form()
        if not self.validate(values):
            return
        if not bibliotheque.add_user(self.app.library, values["name"], values["id"]):
            messagebox.showerror("Ajout impossible", "L'utilisateur n'a pas pu être ajouté.")
            return
        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text="Utilisateur ajouté.")

    def update_user(self):
        if not self.selected_id:
            messagebox.showwarning("Aucune sélection", "Sélectionnez d'abord un utilisateur dans la liste.")
            return
        values = self.read_form()
        if not self.validate(values):
            return
        if not bibliotheque.update_user(self.app.library, self.selected_id, values["name"], values["id"]):
            messagebox.showerror("Modification impossible", "L'utilisateur n'a pas pu être modifié.")
            return
        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text="Utilisateur modifié.")

    def delete_user(self):
        if not self.selected_id:
            messagebox.showwarning("Aucune sélection", "Sélectionnez d'abord un utilisateur dans la liste.")
            return
        if not messagebox.askyesno(
            "Supprimer l'utilisateur",
            "Supprimer cet utilisateur ? Ses livres empruntés seront rendus automatiquement.",
        ):
            return
        if not bibliotheque.remove_user(self.app.library, self.selected_id):
            messagebox.showerror("Suppression impossible", "L'utilisateur n'a pas pu être supprimé.")
            return
        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text="Utilisateur supprimé.")

    def save_data(self):
        if bibliotheque.save_with_backup(self.app.file_manager, self.app.library):
            self.feedback.configure(text="Données enregistrées avec une copie .backup.")
            messagebox.showinfo("Sauvegarde", "Données enregistrées avec une copie .backup.")
        else:
            messagebox.showerror("Erreur", "La sauvegarde a échoué.")
