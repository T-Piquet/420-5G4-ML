from tkinter import messagebox, ttk

import customtkinter as ctk

import bibliotheque_core as core


class LoansTab(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self._build_title()
        self._build_checkout_section()
        self._build_return_section()
        self._build_table()

    def _build_title(self):
        ctk.CTkLabel(
            self,
            text="Gestion des emprunts",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(pady=(12, 8))

    def _build_checkout_section(self):
        section = ctk.CTkFrame(self)
        section.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(section, text="Emprunter").grid(
            row=0, column=0, columnspan=5, padx=8, pady=(8, 4), sticky="w"
        )

        ctk.CTkLabel(section, text="Livre").grid(
            row=1, column=0, padx=(8, 4), pady=(0, 8), sticky="e"
        )
        self.checkout_book_box = ttk.Combobox(
            section, state="readonly", width=40
        )
        self.checkout_book_box.grid(
            row=1, column=1, padx=(0, 12), pady=(0, 8), sticky="ew"
        )

        ctk.CTkLabel(section, text="Usager").grid(
            row=1, column=2, padx=(0, 4), pady=(0, 8), sticky="e"
        )
        self.checkout_user_box = ttk.Combobox(
            section, state="readonly", width=30
        )
        self.checkout_user_box.grid(
            row=1, column=3, padx=(0, 12), pady=(0, 8), sticky="ew"
        )

        self.checkout_button = ctk.CTkButton(
            section, text="Emprunter", width=110, command=self.check_out
        )
        self.checkout_button.grid(
            row=1, column=4, padx=(0, 8), pady=(0, 8)
        )

        section.columnconfigure(1, weight=1)
        section.columnconfigure(3, weight=1)

    def _build_return_section(self):
        section = ctk.CTkFrame(self)
        section.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(section, text="Retourner").grid(
            row=0, column=0, columnspan=3, padx=8, pady=(8, 4), sticky="w"
        )

        ctk.CTkLabel(section, text="Livre emprunté").grid(
            row=1, column=0, padx=(8, 4), pady=(0, 8), sticky="e"
        )
        self.return_book_box = ttk.Combobox(
            section, state="readonly", width=40
        )
        self.return_book_box.grid(
            row=1, column=1, padx=(0, 12), pady=(0, 8), sticky="ew"
        )

        self.return_button = ctk.CTkButton(
            section, text="Retourner", width=110, command=self.return_book
        )
        self.return_button.grid(
            row=1, column=2, padx=(0, 8), pady=(0, 8)
        )

        section.columnconfigure(1, weight=1)

    def _build_table(self):
        container = ctk.CTkFrame(self)
        container.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        columns = ("title", "isbn", "borrower", "user_id")
        self.tree = ttk.Treeview(
            container, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("title", text="Titre")
        self.tree.heading("isbn", text="ISBN")
        self.tree.heading("borrower", text="Emprunteur")
        self.tree.heading("user_id", text="ID usager")

        self.tree.column("title", width=300, anchor="w")
        self.tree.column("isbn", width=150, anchor="w")
        self.tree.column("borrower", width=240, anchor="w")
        self.tree.column("user_id", width=140, anchor="w")

        scrollbar = ttk.Scrollbar(
            container, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    @staticmethod
    def _book_label(book):
        return f"{book.title} ({book.isbn})"

    @staticmethod
    def _user_label(user):
        return f"{user.name} ({user.user_id})"

    def check_out(self):
        book_label = self.checkout_book_box.get()
        user_label = self.checkout_user_box.get()

        if not book_label or not user_label:
            messagebox.showwarning(
                "Emprunt",
                "Veuillez sélectionner un livre et un usager.",
            )
            return

        isbn = book_label.rsplit("(", 1)[1].rstrip(")")
        user_id = user_label.rsplit("(", 1)[1].rstrip(")")

        if not self.app.library.check_out_book(isbn, user_id):
            messagebox.showwarning(
                "Emprunt",
                "Emprunt refusé : le livre n'est plus disponible ou l'usager "
                "n'existe pas.",
            )
            self.app.refresh_all()
            return

        self.app.refresh_all()

    def return_book(self):
        book_label = self.return_book_box.get()
        if not book_label:
            messagebox.showwarning(
                "Retour", "Veuillez sélectionner un livre emprunté."
            )
            return

        isbn = book_label.rsplit("(", 1)[1].rstrip(")")

        if not self.app.library.return_book(isbn):
            messagebox.showwarning(
                "Retour",
                "Retour refusé : ce livre n'est pas emprunté.",
            )
            self.app.refresh_all()
            return

        self.app.refresh_all()

    def refresh(self):
        self._refresh_checkout_boxes()
        self._refresh_return_box()
        self._refresh_table()

    def _refresh_checkout_boxes(self):
        available = self.app.library.available_books()
        users = self.app.library.all_users()

        self.checkout_book_box.configure(
            values=[self._book_label(book) for book in available]
        )
        self.checkout_user_box.configure(
            values=[self._user_label(user) for user in users]
        )

        if self.checkout_book_box.get() not in self.checkout_book_box["values"]:
            self.checkout_book_box.set("")
        if self.checkout_user_box.get() not in self.checkout_user_box["values"]:
            self.checkout_user_box.set("")

    def _refresh_return_box(self):
        borrowed = [
            book for book in self.app.library.all_books() if not book.available
        ]
        self.return_book_box.configure(
            values=[self._book_label(book) for book in borrowed]
        )
        if self.return_book_box.get() not in self.return_book_box["values"]:
            self.return_book_box.set("")

    def _refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for book in self.app.library.all_books():
            if book.available:
                continue
            borrower = self.app.library.find_user_by_id(book.borrower_id)
            name = borrower.name if borrower is not None else "—"
            self.tree.insert(
                "",
                "end",
                values=(book.title, book.isbn, name, book.borrower_id or "—"),
            )
