#!/usr/bin/env python3
"""Interface graphique (customTkinter) du système de gestion de bibliothèque.

La logique métier reste en C++ : ce script utilise le module `bibliotheque_py`
généré par pybind11 (voir `bindings.cpp`).

Usage :
    python bibliotheque_gui.py [--data-dir <répertoire>]

Le répertoire de données doit contenir (ou recevra) `books.txt` et `users.txt`.
"""

from __future__ import annotations

import argparse
import tkinter.messagebox as messagebox
from pathlib import Path

import customtkinter as ctk

try:
    import bibliotheque_py
except ImportError as exc:  # module non compilé
    raise SystemExit(
        "Le module C++ `bibliotheque_py` est introuvable.\n"
        "Compilez-le d'abord :\n"
        "    pip install -r requirements.txt\n"
        "    cmake -S . -B build && cmake --build build\n"
        f"Détail de l'erreur : {exc}"
    ) from exc


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

OK_COLOR = ("#15803d", "#4ade80")
ERROR_COLOR = ("#b91c1c", "#f87171")
MUTED_COLOR = ("gray35", "gray65")
CARD_COLOR = ("gray92", "gray17")


class LibraryApp(ctk.CTk):
    """Fenêtre principale de l'application."""

    def __init__(self, data_dir: Path) -> None:
        super().__init__()

        self.title("Bibliothèque personnelle")
        self.geometry("1080x700")
        self.minsize(900, 560)

        self.data_dir = Path(data_dir)
        self.books_file = self.data_dir / "books.txt"
        self.users_file = self.data_dir / "users.txt"

        # Logique métier C++
        self.library = bibliotheque_py.Library()
        self.file_manager = bibliotheque_py.FileManager(
            str(self.books_file), str(self.users_file)
        )
        self.file_manager.load_library_data(self.library)

        # Filtre courant de la liste des livres : ("all" | "title" | "author" | "available", requête)
        self.books_filter: tuple[str, str] = ("all", "")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_tabs()
        self._build_status_bar()

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.refresh_all()
        self.set_status(
            f"Données chargées depuis {self.data_dir} "
            f"({self.library.total_books} livre(s), {len(self.library.get_all_users())} utilisateur(s))."
        )

    # ------------------------------------------------------------------
    # Construction de l'interface
    # ------------------------------------------------------------------
    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Gestion de bibliothèque",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=18, pady=(14, 2), sticky="w")

        ctk.CTkLabel(
            header,
            text="Interface Python · logique C++ via pybind11",
            text_color=MUTED_COLOR,
            anchor="w",
        ).grid(row=1, column=0, padx=18, pady=(0, 12), sticky="w")

        ctk.CTkButton(
            header,
            text="Sauvegarder",
            width=130,
            command=self.save,
        ).grid(row=0, column=1, rowspan=2, padx=(0, 8), pady=14)

        ctk.CTkButton(
            header,
            text="Quitter",
            width=100,
            fg_color=("gray75", "gray30"),
            hover_color=("gray65", "gray25"),
            command=self.on_close,
        ).grid(row=0, column=2, rowspan=2, padx=(0, 18), pady=14)

    def _build_tabs(self) -> None:
        self.tabs = ctk.CTkTabview(self)
        self.tabs.grid(row=1, column=0, padx=16, pady=(6, 0), sticky="nsew")

        self.tabs.add("Livres")
        self.tabs.add("Utilisateurs")
        self.tabs.add("Emprunts")
        self.tabs.add("Statistiques")

        self._build_books_tab(self.tabs.tab("Livres"))
        self._build_users_tab(self.tabs.tab("Utilisateurs"))
        self._build_loans_tab(self.tabs.tab("Emprunts"))
        self._build_stats_tab(self.tabs.tab("Statistiques"))

    def _build_status_bar(self) -> None:
        self.status_label = ctk.CTkLabel(self, text="", anchor="w")
        self.status_label.grid(row=2, column=0, padx=20, pady=(4, 10), sticky="ew")

    def _build_books_tab(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        # --- Formulaire d'ajout ---
        add_card = ctk.CTkFrame(parent, corner_radius=10, fg_color=CARD_COLOR)
        add_card.grid(row=0, column=0, padx=8, pady=(8, 4), sticky="ew")
        for column in range(6):
            add_card.grid_columnconfigure(column, weight=1)

        ctk.CTkLabel(add_card, text="Ajouter un livre", font=ctk.CTkFont(weight="bold")) \
            .grid(row=0, column=0, columnspan=6, padx=12, pady=(10, 4), sticky="w")

        self.book_title_entry = ctk.CTkEntry(add_card, placeholder_text="Titre")
        self.book_author_entry = ctk.CTkEntry(add_card, placeholder_text="Auteur")
        self.book_isbn_entry = ctk.CTkEntry(add_card, placeholder_text="ISBN")

        self.book_title_entry.grid(row=1, column=0, columnspan=2, padx=(12, 6), pady=(0, 12), sticky="ew")
        self.book_author_entry.grid(row=1, column=2, columnspan=2, padx=6, pady=(0, 12), sticky="ew")
        self.book_isbn_entry.grid(row=1, column=4, columnspan=1, padx=6, pady=(0, 12), sticky="ew")

        ctk.CTkButton(add_card, text="Ajouter", width=110, command=self.add_book) \
            .grid(row=1, column=5, padx=(6, 12), pady=(0, 12), sticky="e")

        # --- Recherche ---
        search_card = ctk.CTkFrame(parent, corner_radius=10, fg_color=CARD_COLOR)
        search_card.grid(row=1, column=0, padx=8, pady=4, sticky="ew")
        search_card.grid_columnconfigure(1, weight=1)

        self.search_mode = ctk.CTkOptionMenu(search_card, values=["Titre", "Auteur"], width=110)
        self.search_mode.grid(row=0, column=0, padx=(12, 6), pady=10)

        self.search_entry = ctk.CTkEntry(search_card, placeholder_text="Terme de recherche")
        self.search_entry.grid(row=0, column=1, padx=6, pady=10, sticky="ew")
        self.search_entry.bind("<Return>", lambda _event: self.search_books())

        ctk.CTkButton(search_card, text="Rechercher", width=110, command=self.search_books) \
            .grid(row=0, column=2, padx=6, pady=10)
        ctk.CTkButton(search_card, text="Réinitialiser", width=110,
                      fg_color=("gray75", "gray30"), hover_color=("gray65", "gray25"),
                      command=self.reset_search) \
            .grid(row=0, column=3, padx=(6, 12), pady=10)

        # --- Liste ---
        self.books_list = ctk.CTkScrollableFrame(parent, corner_radius=10)
        self.books_list.grid(row=2, column=0, padx=8, pady=(4, 8), sticky="nsew")

    def _build_users_tab(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)

        add_card = ctk.CTkFrame(parent, corner_radius=10, fg_color=CARD_COLOR)
        add_card.grid(row=0, column=0, padx=8, pady=(8, 4), sticky="ew")
        add_card.grid_columnconfigure(0, weight=2)
        add_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(add_card, text="Ajouter un utilisateur", font=ctk.CTkFont(weight="bold")) \
            .grid(row=0, column=0, columnspan=3, padx=12, pady=(10, 4), sticky="w")

        self.user_name_entry = ctk.CTkEntry(add_card, placeholder_text="Nom")
        self.user_id_entry = ctk.CTkEntry(add_card, placeholder_text="Identifiant")

        self.user_name_entry.grid(row=1, column=0, padx=(12, 6), pady=(0, 12), sticky="ew")
        self.user_id_entry.grid(row=1, column=1, padx=6, pady=(0, 12), sticky="ew")
        ctk.CTkButton(add_card, text="Ajouter", width=110, command=self.add_user) \
            .grid(row=1, column=2, padx=(6, 12), pady=(0, 12), sticky="e")

        self.users_list = ctk.CTkScrollableFrame(parent, corner_radius=10)
        self.users_list.grid(row=1, column=0, padx=8, pady=(4, 8), sticky="nsew")

    def _build_loans_tab(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)
        parent.grid_rowconfigure(1, weight=1)

        # --- Emprunter ---
        loan_card = ctk.CTkFrame(parent, corner_radius=10, fg_color=CARD_COLOR)
        loan_card.grid(row=0, column=0, padx=(8, 4), pady=(8, 4), sticky="nsew")
        loan_card.grid_columnconfigure(0, weight=1)
        loan_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(loan_card, text="Emprunter un livre", font=ctk.CTkFont(weight="bold")) \
            .grid(row=0, column=0, columnspan=2, padx=12, pady=(10, 4), sticky="w")

        self.loan_isbn_entry = ctk.CTkEntry(loan_card, placeholder_text="ISBN du livre")
        self.loan_user_entry = ctk.CTkEntry(loan_card, placeholder_text="Identifiant de l'utilisateur")
        self.loan_isbn_entry.grid(row=1, column=0, padx=(12, 6), pady=(0, 12), sticky="ew")
        self.loan_user_entry.grid(row=1, column=1, padx=(6, 12), pady=(0, 12), sticky="ew")
        ctk.CTkButton(loan_card, text="Emprunter", command=self.check_out_book) \
            .grid(row=2, column=0, columnspan=2, padx=12, pady=(0, 12), sticky="ew")

        # --- Retourner ---
        return_card = ctk.CTkFrame(parent, corner_radius=10, fg_color=CARD_COLOR)
        return_card.grid(row=0, column=1, padx=(4, 8), pady=(8, 4), sticky="nsew")
        return_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(return_card, text="Retourner un livre", font=ctk.CTkFont(weight="bold")) \
            .grid(row=0, column=0, padx=12, pady=(10, 4), sticky="w")

        self.return_isbn_entry = ctk.CTkEntry(return_card, placeholder_text="ISBN du livre")
        self.return_isbn_entry.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="ew")
        ctk.CTkButton(return_card, text="Retourner", command=self.return_book) \
            .grid(row=2, column=0, padx=12, pady=(0, 12), sticky="ew")

        # --- Livres empruntés ---
        self.loans_list = ctk.CTkScrollableFrame(parent, corner_radius=10)
        self.loans_list.grid(row=1, column=0, columnspan=2, padx=8, pady=(4, 8), sticky="nsew")

    def _build_stats_tab(self, parent: ctk.CTkFrame) -> None:
        for column in range(4):
            parent.grid_columnconfigure(column, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        self.stat_total = self._stat_card(parent, 0, "Livres")
        self.stat_available = self._stat_card(parent, 1, "Disponibles")
        self.stat_out = self._stat_card(parent, 2, "Empruntés")
        self.stat_users = self._stat_card(parent, 3, "Utilisateurs")

        info_card = ctk.CTkFrame(parent, corner_radius=10, fg_color=CARD_COLOR)
        info_card.grid(row=1, column=0, columnspan=4, padx=8, pady=8, sticky="ew")

        ctk.CTkLabel(info_card, text="Emplacement des données", font=ctk.CTkFont(weight="bold")) \
            .grid(row=0, column=0, padx=12, pady=(10, 2), sticky="w")
        ctk.CTkLabel(info_card, text=str(self.data_dir), text_color=MUTED_COLOR) \
            .grid(row=1, column=0, padx=12, pady=(0, 4), sticky="w")
        ctk.CTkLabel(
            info_card,
            text=f"{self.books_file.name} et {self.users_file.name} · sauvegarde automatique à la fermeture",
            text_color=MUTED_COLOR,
        ).grid(row=2, column=0, padx=12, pady=(0, 10), sticky="w")

        actions = ctk.CTkFrame(parent, corner_radius=10, fg_color=CARD_COLOR)
        actions.grid(row=2, column=0, columnspan=4, padx=8, pady=(0, 8), sticky="new")
        ctk.CTkLabel(actions, text="Actions", font=ctk.CTkFont(weight="bold")) \
            .grid(row=0, column=0, padx=12, pady=(10, 4), sticky="w")

        ctk.CTkButton(actions, text="Actualiser", width=130, command=self.refresh_all) \
            .grid(row=1, column=0, padx=(12, 6), pady=(0, 12))
        ctk.CTkButton(actions, text="Sauvegarder", width=130, command=self.save) \
            .grid(row=1, column=1, padx=6, pady=(0, 12))
        ctk.CTkButton(actions, text="Créer une sauvegarde", width=180,
                      fg_color=("gray75", "gray30"), hover_color=("gray65", "gray25"),
                      command=self.create_backup) \
            .grid(row=1, column=2, padx=(6, 12), pady=(0, 12))

    def _stat_card(self, parent: ctk.CTkFrame, column: int, title: str) -> ctk.CTkLabel:
        card = ctk.CTkFrame(parent, corner_radius=10, fg_color=CARD_COLOR)
        card.grid(row=0, column=column, padx=8, pady=(8, 4), sticky="nsew")
        ctk.CTkLabel(card, text=title, text_color=MUTED_COLOR) \
            .pack(padx=16, pady=(14, 0))
        value = ctk.CTkLabel(card, text="0", font=ctk.CTkFont(size=30, weight="bold"))
        value.pack(padx=16, pady=(0, 14))
        return value

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def set_status(self, message: str, error: bool = False) -> None:
        self.status_label.configure(text=message, text_color=ERROR_COLOR if error else OK_COLOR)

    def add_book(self) -> None:
        title = self.book_title_entry.get().strip()
        author = self.book_author_entry.get().strip()
        isbn = self.book_isbn_entry.get().strip()

        if not title or not author or not isbn:
            self.set_status("Titre, auteur et ISBN sont obligatoires.", error=True)
            return

        if self.library.find_book_by_isbn(isbn) is not None:
            self.set_status(f"Un livre avec l'ISBN {isbn} existe déjà.", error=True)
            return

        self.library.add_book(bibliotheque_py.Book(title, author, isbn))
        for entry in (self.book_title_entry, self.book_author_entry, self.book_isbn_entry):
            entry.delete(0, "end")

        self.books_filter = ("all", "")
        self.refresh_all()
        self.set_status(f"Livre « {title} » ajouté.")

    def delete_book(self, isbn: str, title: str) -> None:
        if not messagebox.askyesno("Supprimer un livre",
                                   f"Supprimer « {title} » (ISBN {isbn}) ?"):
            return

        if self.library.remove_book(isbn):
            self.refresh_all()
            self.set_status(f"Livre « {title} » supprimé.")
        else:
            self.set_status("Livre introuvable.", error=True)

    def search_books(self) -> None:
        query = self.search_entry.get().strip()
        if not query:
            self.set_status("Entrez un terme de recherche.", error=True)
            return

        mode = "title" if self.search_mode.get() == "Titre" else "author"
        self.books_filter = (mode, query)
        count = self.refresh_books()
        self.set_status(f"{count} résultat(s) pour « {query} ».")

    def reset_search(self) -> None:
        self.search_entry.delete(0, "end")
        self.books_filter = ("all", "")
        self.refresh_books()
        self.set_status("Filtre réinitialisé.")

    def add_user(self) -> None:
        name = self.user_name_entry.get().strip()
        user_id = self.user_id_entry.get().strip()

        if not name or not user_id:
            self.set_status("Nom et identifiant sont obligatoires.", error=True)
            return

        if self.library.find_user_by_id(user_id) is not None:
            self.set_status(f"Un utilisateur avec l'identifiant {user_id} existe déjà.", error=True)
            return

        self.library.add_user(bibliotheque_py.User(name, user_id))
        self.user_name_entry.delete(0, "end")
        self.user_id_entry.delete(0, "end")
        self.refresh_all()
        self.set_status(f"Utilisateur « {name} » ajouté.")

    def check_out_book(self) -> None:
        isbn = self.loan_isbn_entry.get().strip()
        user_id = self.loan_user_entry.get().strip()

        if not isbn or not user_id:
            self.set_status("ISBN et identifiant de l'utilisateur sont obligatoires.", error=True)
            return

        book = self.library.find_book_by_isbn(isbn)
        user = self.library.find_user_by_id(user_id)

        if book is None:
            self.set_status(f"Aucun livre avec l'ISBN {isbn}.", error=True)
            return
        if user is None:
            self.set_status(f"Aucun utilisateur avec l'identifiant {user_id}.", error=True)
            return
        if not book.is_available:
            self.set_status(f"« {book.title} » est déjà emprunté.", error=True)
            return

        if self.library.check_out_book(isbn, user_id):
            self.loan_isbn_entry.delete(0, "end")
            self.loan_user_entry.delete(0, "end")
            self.refresh_all()
            self.set_status(f"« {book.title} » emprunté par {user.name}.")
        else:
            self.set_status("Emprunt impossible.", error=True)

    def return_book(self) -> None:
        isbn = self.return_isbn_entry.get().strip()
        if not isbn:
            self.set_status("L'ISBN est obligatoire.", error=True)
            return

        book = self.library.find_book_by_isbn(isbn)
        if book is None:
            self.set_status(f"Aucun livre avec l'ISBN {isbn}.", error=True)
            return
        if book.is_available:
            self.set_status(f"« {book.title} » est déjà disponible.", error=True)
            return

        if self.library.return_book(isbn):
            self.return_isbn_entry.delete(0, "end")
            self.refresh_all()
            self.set_status(f"« {book.title} » retourné.")
        else:
            self.set_status("Retour impossible.", error=True)

    def create_backup(self) -> None:
        try:
            self.file_manager.create_backup()
        except Exception as exc:  # copy_file refuse d'écraser une sauvegarde existante
            self.set_status(f"Copie de sauvegarde impossible : {exc}", error=True)
            return

        self.set_status(f"Copie de sauvegarde créée dans {self.data_dir}.")

    def save(self) -> None:
        try:
            saved = self.file_manager.save_library_data(self.library)
        except Exception as exc:  # erreur C++ remontée par pybind11
            self.set_status(f"Échec de la sauvegarde : {exc}", error=True)
            return

        if saved:
            self.set_status(f"Données sauvegardées dans {self.data_dir}.")
        else:
            self.set_status("Échec de la sauvegarde des données.", error=True)

    def on_close(self) -> None:
        try:
            self.file_manager.save_library_data(self.library)
        finally:
            self.destroy()

    # ------------------------------------------------------------------
    # Rafraîchissement des listes
    # ------------------------------------------------------------------
    def refresh_all(self) -> None:
        self.refresh_books()
        self.refresh_users()
        self.refresh_loans()
        self.refresh_stats()

    def refresh_stats(self) -> None:
        self.stat_total.configure(text=str(self.library.total_books))
        self.stat_available.configure(text=str(self.library.available_book_count))
        self.stat_out.configure(text=str(self.library.checked_out_book_count))
        self.stat_users.configure(text=str(len(self.library.get_all_users())))

    def refresh_loans(self) -> int:
        for child in self.loans_list.winfo_children():
            child.destroy()

        loans = [book for book in self.library.get_all_books() if not book.is_available]
        if not loans:
            ctk.CTkLabel(self.loans_list, text="Aucun livre emprunté.",
                         text_color=MUTED_COLOR).pack(pady=24)
            return 0

        for book in loans:
            user = self.library.find_user_by_id(book.borrower_id)
            borrower = f"{user.name} ({book.borrower_id})" if user is not None else book.borrower_id

            row = ctk.CTkFrame(self.loans_list, corner_radius=8, fg_color=("gray85", "gray20"))
            row.pack(fill="x", padx=4, pady=3)
            row.grid_columnconfigure(0, weight=3)
            row.grid_columnconfigure(1, weight=2)
            row.grid_columnconfigure(2, weight=2)

            ctk.CTkLabel(row, text=book.title,
                         font=ctk.CTkFont(weight="bold"), anchor="w") \
                .grid(row=0, column=0, padx=(12, 6), pady=8, sticky="ew")
            ctk.CTkLabel(row, text=book.isbn, anchor="w", text_color=MUTED_COLOR) \
                .grid(row=0, column=1, padx=6, pady=8, sticky="ew")
            ctk.CTkLabel(row, text=f"Emprunté par {borrower}", anchor="w") \
                .grid(row=0, column=2, padx=6, pady=8, sticky="ew")
            ctk.CTkButton(row, text="Retourner", width=100,
                          fg_color=("gray75", "gray30"), hover_color=("gray65", "gray25"),
                          command=lambda b=book: self.return_loan(b.isbn)) \
                .grid(row=0, column=3, padx=(6, 12), pady=8)

        return len(loans)

    def return_loan(self, isbn: str) -> None:
        if self.library.return_book(isbn):
            self.refresh_all()
            self.set_status(f"Livre {isbn} retourné.")
        else:
            self.set_status("Retour impossible.", error=True)

    def refresh_books(self) -> int:
        for child in self.books_list.winfo_children():
            child.destroy()

        mode, query = self.books_filter
        if mode == "title":
            books = self.library.search_books_by_title(query)
        elif mode == "author":
            books = self.library.search_books_by_author(query)
        elif mode == "available":
            books = self.library.get_available_books()
        else:
            books = self.library.get_all_books()

        if not books:
            ctk.CTkLabel(self.books_list, text="Aucun livre à afficher.",
                         text_color=MUTED_COLOR).pack(pady=24)
            return 0

        for book in books:
            row = ctk.CTkFrame(self.books_list, corner_radius=8, fg_color=("gray85", "gray20"))
            row.pack(fill="x", padx=4, pady=3)
            row.grid_columnconfigure(0, weight=3)
            row.grid_columnconfigure(1, weight=2)
            row.grid_columnconfigure(2, weight=1)
            row.grid_columnconfigure(3, weight=1)

            ctk.CTkLabel(row, text=book.title,
                         font=ctk.CTkFont(weight="bold"), anchor="w") \
                .grid(row=0, column=0, padx=(12, 6), pady=8, sticky="ew")
            ctk.CTkLabel(row, text=book.author, anchor="w") \
                .grid(row=0, column=1, padx=6, pady=8, sticky="ew")
            ctk.CTkLabel(row, text=book.isbn, anchor="w", text_color=MUTED_COLOR) \
                .grid(row=0, column=2, padx=6, pady=8, sticky="ew")

            if book.is_available:
                status_text, status_color = "Disponible", OK_COLOR
            else:
                status_text, status_color = f"Emprunté ({book.borrower_id})", ("#b45309", "#fbbf24")

            ctk.CTkLabel(row, text=status_text, text_color=status_color, anchor="w") \
                .grid(row=0, column=3, padx=6, pady=8, sticky="ew")
            ctk.CTkButton(row, text="Supprimer", width=90,
                          fg_color=("gray75", "gray30"), hover_color=("#b91c1c", "#991b1b"),
                          command=lambda b=book: self.delete_book(b.isbn, b.title)) \
                .grid(row=0, column=4, padx=(6, 12), pady=8)

        return len(books)

    def refresh_users(self) -> int:
        for child in self.users_list.winfo_children():
            child.destroy()

        users = self.library.get_all_users()
        if not users:
            ctk.CTkLabel(self.users_list, text="Aucun utilisateur enregistré.",
                         text_color=MUTED_COLOR).pack(pady=24)
            return 0

        for user in users:
            row = ctk.CTkFrame(self.users_list, corner_radius=8, fg_color=("gray85", "gray20"))
            row.pack(fill="x", padx=4, pady=3)
            row.grid_columnconfigure(0, weight=2)
            row.grid_columnconfigure(1, weight=1)
            row.grid_columnconfigure(2, weight=3)

            ctk.CTkLabel(row, text=user.name,
                         font=ctk.CTkFont(weight="bold"), anchor="w") \
                .grid(row=0, column=0, padx=(12, 6), pady=8, sticky="ew")
            ctk.CTkLabel(row, text=user.user_id, anchor="w", text_color=MUTED_COLOR) \
                .grid(row=0, column=1, padx=6, pady=8, sticky="ew")

            borrowed = ", ".join(user.borrowed_books) if user.borrowed_books else "—"
            ctk.CTkLabel(row, text=f"{user.number_of_borrowed_books} emprunt(s) : {borrowed}",
                         anchor="w") \
                .grid(row=0, column=2, padx=6, pady=8, sticky="ew")

        return len(users)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Interface graphique de la bibliothèque personnelle."
    )
    parser.add_argument(
        "--data-dir", "-d",
        type=Path,
        default=Path(__file__).resolve().parent / "data",
        help="Répertoire contenant books.txt et users.txt (défaut : ./data).",
    )
    args = parser.parse_args()

    if not args.data_dir.is_dir():
        parser.error(f"Le répertoire {args.data_dir} n'existe pas.")

    app = LibraryApp(args.data_dir)
    app.mainloop()


if __name__ == "__main__":
    main()
