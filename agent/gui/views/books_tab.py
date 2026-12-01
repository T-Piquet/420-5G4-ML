import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

import bibliotheque_core as core


class BooksTab(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self._build_title()
        self._build_form()
        self._build_actions()
        self._build_table()

    def _build_title(self):
        ctk.CTkLabel(
            self,
            text="Gestion des livres",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(pady=(12, 8))

    def _build_form(self):
        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(form, text="Titre").grid(
            row=0, column=0, padx=(8, 4), pady=8, sticky="e"
        )
        self.title_entry = ctk.CTkEntry(form, width=220)
        self.title_entry.grid(row=0, column=1, padx=(0, 12), pady=8, sticky="ew")

        ctk.CTkLabel(form, text="Auteur").grid(
            row=0, column=2, padx=(0, 4), pady=8, sticky="e"
        )
        self.author_entry = ctk.CTkEntry(form, width=180)
        self.author_entry.grid(row=0, column=3, padx=(0, 12), pady=8, sticky="ew")

        ctk.CTkLabel(form, text="ISBN").grid(
            row=0, column=4, padx=(0, 4), pady=8, sticky="e"
        )
        self.isbn_entry = ctk.CTkEntry(form, width=150)
        self.isbn_entry.grid(row=0, column=5, padx=(0, 12), pady=8, sticky="ew")

        self.add_button = ctk.CTkButton(
            form, text="Ajouter", width=100, command=self.add_book
        )
        self.add_button.grid(row=0, column=6, padx=(0, 8), pady=8)

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)
        form.columnconfigure(5, weight=1)

    def _build_actions(self):
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", padx=12, pady=(0, 8))

        self.delete_button = ctk.CTkButton(
            actions,
            text="Supprimer",
            width=120,
            fg_color="#b3261e",
            hover_color="#8c1d18",
            command=self.delete_book,
        )
        self.delete_button.pack(side="left")

    def _build_table(self):
        container = ctk.CTkFrame(self)
        container.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        columns = ("title", "author", "isbn", "status", "borrower")
        self.tree = ttk.Treeview(
            container, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("title", text="Titre")
        self.tree.heading("author", text="Auteur")
        self.tree.heading("isbn", text="ISBN")
        self.tree.heading("status", text="Statut")
        self.tree.heading("borrower", text="Emprunteur")

        self.tree.column("title", width=260, anchor="w")
        self.tree.column("author", width=180, anchor="w")
        self.tree.column("isbn", width=140, anchor="w")
        self.tree.column("status", width=110, anchor="center")
        self.tree.column("borrower", width=140, anchor="w")

        scrollbar = ttk.Scrollbar(
            container, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def add_book(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        isbn = self.isbn_entry.get().strip()

        if not title or not author or not isbn:
            messagebox.showwarning(
                "Ajout de livre", "Le titre, l'auteur et l'ISBN sont obligatoires."
            )
            return

        if self.app.library.find_book_by_isbn(isbn) is not None:
            messagebox.showwarning(
                "Ajout de livre", f"Un livre avec l'ISBN {isbn} existe déjà."
            )
            return

        self.app.library.add_book(core.Book(title, author, isbn))
        self.title_entry.delete(0, "end")
        self.author_entry.delete(0, "end")
        self.isbn_entry.delete(0, "end")
        self.app.refresh_all()

    def delete_book(self):
        isbn = self._selected_isbn()
        if not isbn:
            messagebox.showwarning(
                "Suppression de livre", "Veuillez sélectionner un livre."
            )
            return

        book = self.app.library.find_book_by_isbn(isbn)
        if book is None:
            messagebox.showerror(
                "Suppression de livre", "Ce livre n'existe plus."
            )
            self.refresh()
            return

        if not book.available:
            messagebox.showwarning(
                "Suppression de livre",
                "Impossible de supprimer un livre emprunté.",
            )
            return

        if not messagebox.askyesno(
            "Suppression de livre",
            f"Supprimer « {book.title} » ({isbn}) ?",
        ):
            return

        self.app.library.remove_book(isbn)
        self.app.refresh_all()

    def _selected_isbn(self):
        selection = self.tree.selection()
        if not selection:
            return None
        return self.tree.item(selection[0], "values")[2]

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for book in self.app.library.all_books():
            status = "Disponible" if book.available else "Emprunté"
            borrower = book.borrower_id or "—"
            self.tree.insert(
                "",
                "end",
                values=(book.title, book.author, book.isbn, status, borrower),
            )
