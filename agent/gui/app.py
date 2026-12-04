#!/usr/bin/env python3
"""Interface graphique de la bibliotheque personnelle.

Le backend C++ est expose par le module pybind11 ``bibliotheque_core``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import customtkinter as ctk
except ImportError as exc:
    raise SystemExit(
        "customtkinter est introuvable. Installez les dependances avec :\n"
        "  python3 -m pip install -r gui/requirements.txt"
    ) from exc

try:
    from tkinter import messagebox
except ImportError as exc:
    raise SystemExit("Tkinter est introuvable. Installez python3-tk.") from exc

AGENT_DIR = Path(__file__).resolve().parent.parent
BUILD_DIR = AGENT_DIR / "build"

if str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

try:
    import bibliotheque_core as core
except ImportError as exc:
    raise SystemExit(
        "Le module Python du backend est introuvable.\n"
        "Compilez-le depuis le dossier agent avec :\n"
        "  cmake -S . -B build\n"
        "  cmake --build build"
    ) from exc


class BibliothequeApp(ctk.CTk):
    STATUS_DELAY_MS = 6000

    def __init__(self, data_dir: Path) -> None:
        super().__init__()

        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.library = core.Library()
        self.file_manager = core.FileManager(
            str(self.data_dir / "books.txt"),
            str(self.data_dir / "users.txt"),
        )
        self.file_manager.load_library_data(self.library)

        self.search_by = "Titre"
        self.search_query = ""
        self._status_job: str | None = None
        self.appearance_mode = ctk.get_appearance_mode().lower()

        self._header_font = ctk.CTkFont(size=12, weight="bold")
        self._body_font = ctk.CTkFont(size=13)

        self.title("Gestion de bibliotheque personnelle")
        self.geometry("1180x760")
        self.minsize(980, 650)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_tabs()
        self._build_status_bar()
        self._refresh_all()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Bibliotheque personnelle",
            font=ctk.CTkFont(size=26, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=20, pady=(14, 0))

        ctk.CTkLabel(
            header,
            text=f"Donnees : {self.data_dir}",
            font=ctk.CTkFont(size=12),
            text_color=("#555555", "#a0a0a0"),
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 12))

        self.appearance_button = ctk.CTkButton(
            header,
            text=self._appearance_button_text(),
            width=120,
            fg_color=("#6b7280", "#4b5563"),
            hover_color=("#4b5563", "#374151"),
            command=self._toggle_appearance,
        )
        self.appearance_button.grid(
            row=0, column=1, rowspan=2, padx=(0, 8), pady=12
        )

        ctk.CTkButton(
            header,
            text="Sauvegarder",
            width=120,
            command=self._manual_save,
        ).grid(row=0, column=2, rowspan=2, padx=(0, 20), pady=12)

    def _appearance_button_text(self) -> str:
        return "Mode sombre" if self.appearance_mode == "light" else "Mode clair"

    def _toggle_appearance(self) -> None:
        self.appearance_mode = "light" if self.appearance_mode == "dark" else "dark"
        ctk.set_appearance_mode(self.appearance_mode)
        self.appearance_button.configure(text=self._appearance_button_text())

    def _build_tabs(self) -> None:
        self.tabs = ctk.CTkTabview(self)
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=16, pady=(10, 0))

        self._build_books_tab(self.tabs.add("Livres"))
        self._build_users_tab(self.tabs.add("Utilisateurs"))
        self._build_loans_tab(self.tabs.add("Emprunts"))
        self._build_stats_tab(self.tabs.add("Statistiques"))

    def _build_books_tab(self, tab: ctk.CTkFrame) -> None:
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)

        search_card = ctk.CTkFrame(tab)
        search_card.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        search_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            search_card,
            text="Rechercher",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, padx=(12, 8), pady=10, sticky="w")

        self.search_entry = ctk.CTkEntry(
            search_card,
            placeholder_text="Titre ou auteur...",
        )
        self.search_entry.grid(row=0, column=1, padx=8, pady=10, sticky="ew")
        self.search_entry.bind("<Return>", lambda _event: self._apply_search())

        self.search_mode = ctk.CTkOptionMenu(
            search_card,
            values=["Titre", "Auteur"],
            width=110,
            command=self._on_search_mode_change,
        )
        self.search_mode.grid(row=0, column=2, padx=8, pady=10)

        ctk.CTkButton(
            search_card,
            text="Rechercher",
            width=110,
            command=self._apply_search,
        ).grid(row=0, column=3, padx=8, pady=10)

        ctk.CTkButton(
            search_card,
            text="Tout afficher",
            width=110,
            fg_color=("#6b7280", "#4b5563"),
            hover_color=("#4b5563", "#374151"),
            command=self._reset_search,
        ).grid(row=0, column=4, padx=(8, 12), pady=10)

        add_card = ctk.CTkFrame(tab)
        add_card.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        add_card.grid_columnconfigure(0, weight=2)
        add_card.grid_columnconfigure(1, weight=2)
        add_card.grid_columnconfigure(2, weight=2)
        add_card.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(
            add_card,
            text="Ajouter un livre",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, columnspan=5, padx=12, pady=(10, 0), sticky="w")

        self.book_title_entry = ctk.CTkEntry(add_card, placeholder_text="Titre")
        self.book_title_entry.grid(row=1, column=0, padx=(12, 6), pady=10, sticky="ew")

        self.book_author_entry = ctk.CTkEntry(add_card, placeholder_text="Auteur")
        self.book_author_entry.grid(row=1, column=1, padx=6, pady=10, sticky="ew")

        self.book_isbn_entry = ctk.CTkEntry(add_card, placeholder_text="ISBN")
        self.book_isbn_entry.grid(row=1, column=2, padx=6, pady=10, sticky="ew")
        self.book_isbn_entry.bind("<Return>", lambda _event: self._add_book())

        ctk.CTkButton(
            add_card,
            text="Ajouter",
            width=110,
            command=self._add_book,
        ).grid(row=1, column=3, padx=(6, 12), pady=10)

        list_card = ctk.CTkFrame(tab)
        list_card.grid(row=2, column=0, sticky="nsew", padx=10, pady=(5, 10))
        list_card.grid_columnconfigure(0, weight=1)
        list_card.grid_rowconfigure(0, weight=1)

        self.books_columns = [
            ("Titre", 3, 0),
            ("Auteur", 2, 0),
            ("ISBN", 2, 0),
            ("Statut", 2, 0),
            ("Action", 1, 90),
        ]

        self.books_list = ctk.CTkScrollableFrame(list_card)
        self.books_list.grid(row=0, column=0, sticky="nsew", padx=4, pady=(8, 8))
        self.books_list.grid_columnconfigure(0, weight=1)

    def _build_users_tab(self, tab: ctk.CTkFrame) -> None:
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)

        add_card = ctk.CTkFrame(tab)
        add_card.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        add_card.grid_columnconfigure(0, weight=2)
        add_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            add_card,
            text="Ajouter un utilisateur",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, columnspan=3, padx=12, pady=(10, 0), sticky="w")

        self.user_name_entry = ctk.CTkEntry(add_card, placeholder_text="Nom complet")
        self.user_name_entry.grid(row=1, column=0, padx=(12, 6), pady=10, sticky="ew")

        self.user_id_entry = ctk.CTkEntry(add_card, placeholder_text="Identifiant")
        self.user_id_entry.grid(row=1, column=1, padx=6, pady=10, sticky="ew")
        self.user_id_entry.bind("<Return>", lambda _event: self._add_user())

        ctk.CTkButton(
            add_card,
            text="Ajouter",
            width=110,
            command=self._add_user,
        ).grid(row=1, column=2, padx=(6, 12), pady=10)

        info = ctk.CTkLabel(
            tab,
            text="Les utilisateurs ne peuvent pas etre supprimes depuis cette interface.",
            text_color=("#555555", "#a0a0a0"),
            anchor="w",
        )
        info.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 5))

        list_card = ctk.CTkFrame(tab)
        list_card.grid(row=2, column=0, sticky="nsew", padx=10, pady=(5, 10))
        list_card.grid_columnconfigure(0, weight=1)
        list_card.grid_rowconfigure(0, weight=1)

        self.users_columns = [
            ("Nom", 2, 0),
            ("Identifiant", 1, 0),
            ("Emprunts", 1, 0),
            ("ISBN empruntes", 4, 0),
        ]

        self.users_list = ctk.CTkScrollableFrame(list_card)
        self.users_list.grid(row=0, column=0, sticky="nsew", padx=4, pady=(8, 8))
        self.users_list.grid_columnconfigure(0, weight=1)

    def _build_loans_tab(self, tab: ctk.CTkFrame) -> None:
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_columnconfigure(1, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        borrow_card = ctk.CTkFrame(tab)
        borrow_card.grid(row=0, column=0, sticky="ew", padx=(10, 5), pady=(10, 5))
        borrow_card.grid_columnconfigure(0, weight=1)
        borrow_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            borrow_card,
            text="Emprunter un livre",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, columnspan=3, padx=12, pady=(10, 0), sticky="w")

        self.loan_isbn_entry = ctk.CTkEntry(borrow_card, placeholder_text="ISBN")
        self.loan_isbn_entry.grid(row=1, column=0, padx=(12, 6), pady=10, sticky="ew")

        self.loan_user_entry = ctk.CTkEntry(borrow_card, placeholder_text="Identifiant utilisateur")
        self.loan_user_entry.grid(row=1, column=1, padx=6, pady=10, sticky="ew")
        self.loan_user_entry.bind("<Return>", lambda _event: self._check_out_book())

        ctk.CTkButton(
            borrow_card,
            text="Emprunter",
            width=110,
            command=self._check_out_book,
        ).grid(row=1, column=2, padx=(6, 12), pady=10)

        return_card = ctk.CTkFrame(tab)
        return_card.grid(row=0, column=1, sticky="ew", padx=(5, 10), pady=(10, 5))
        return_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            return_card,
            text="Retourner un livre",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, padx=12, pady=(10, 0), sticky="w")

        self.return_isbn_entry = ctk.CTkEntry(return_card, placeholder_text="ISBN")
        self.return_isbn_entry.grid(row=1, column=0, padx=(12, 6), pady=10, sticky="ew")
        self.return_isbn_entry.bind("<Return>", lambda _event: self._return_book_by_isbn())

        ctk.CTkButton(
            return_card,
            text="Retourner",
            width=110,
            command=self._return_book_by_isbn,
        ).grid(row=1, column=1, padx=(6, 12), pady=10)

        list_card = ctk.CTkFrame(tab)
        list_card.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=(5, 10))
        list_card.grid_columnconfigure(0, weight=1)
        list_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            list_card,
            text="Emprunts en cours",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 4))

        self.loans_columns = [
            ("Titre", 3, 0),
            ("ISBN", 2, 0),
            ("Emprunteur", 2, 0),
            ("Action", 1, 90, "center"),
        ]

        self.loans_list = ctk.CTkScrollableFrame(list_card)
        self.loans_list.grid(row=1, column=0, sticky="nsew", padx=4, pady=(0, 8))
        self.loans_list.grid_columnconfigure(0, weight=1)

    def _build_stats_tab(self, tab: ctk.CTkFrame) -> None:
        for column in range(2):
            tab.grid_columnconfigure(column, weight=1)
        tab.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            tab,
            text="Statistiques de la bibliotheque",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(16, 8))

        self.stat_labels: dict[str, ctk.CTkLabel] = {}
        definitions = [
            ("total", "Livres au total"),
            ("available", "Livres disponibles"),
            ("checked_out", "Livres empruntes"),
            ("users", "Utilisateurs"),
        ]

        for index, (key, label) in enumerate(definitions):
            card = ctk.CTkFrame(tab)
            card.grid(
                row=1 if index < 2 else 2,
                column=index % 2,
                sticky="nsew" if index >= 2 else "ew",
                padx=10,
                pady=8,
            )
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                card,
                text=label,
                font=ctk.CTkFont(size=14),
                text_color=("#555555", "#a0a0a0"),
                anchor="w",
            ).grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 0))

            value = ctk.CTkLabel(
                card,
                text="0",
                font=ctk.CTkFont(size=32, weight="bold"),
                anchor="w",
            )
            value.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 14))
            self.stat_labels[key] = value

        backup_card = ctk.CTkFrame(tab)
        backup_card.grid(row=3, column=0, columnspan=2, sticky="ew", padx=10, pady=(8, 10))
        backup_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            backup_card,
            text="Sauvegarde",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 0))

        ctk.CTkLabel(
            backup_card,
            text="Cree des fichiers books.txt.backup et users.txt.backup.",
            text_color=("#555555", "#a0a0a0"),
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 4))

        ctk.CTkButton(
            backup_card,
            text="Creer une sauvegarde",
            width=180,
            command=self._create_backup,
        ).grid(row=2, column=0, sticky="w", padx=12, pady=(0, 10))

    def _build_status_bar(self) -> None:
        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=12),
            anchor="w",
        )
        self.status_label.grid(row=2, column=0, sticky="ew", padx=20, pady=(4, 10))

    def _set_status(self, message: str, error: bool = False) -> None:
        if self._status_job is not None:
            self.after_cancel(self._status_job)
            self._status_job = None

        self.status_label.configure(
            text=message,
            text_color=("#b91c1c", "#f87171") if error else ("#15803d", "#4ade80"),
        )
        self._status_job = self.after(self.STATUS_DELAY_MS, self._clear_status)

    def _clear_status(self) -> None:
        self._status_job = None
        self.status_label.configure(text="")

    def _save(self) -> bool:
        if self.file_manager.save_library_data(self.library):
            return True
        self._set_status("Erreur : impossible d'enregistrer les donnees.", error=True)
        return False

    def _manual_save(self) -> None:
        if self._save():
            self._set_status("Donnees enregistrees.")

    def _create_backup(self) -> None:
        if self.file_manager.create_backup():
            self._set_status("Sauvegarde creee.")
        else:
            self._set_status("Erreur lors de la creation de la sauvegarde.", error=True)

    def _on_close(self) -> None:
        self._save()
        self.destroy()

    def _refresh_all(self) -> None:
        self._refresh_books()
        self._refresh_users()
        self._refresh_loans()
        self._refresh_stats()

    def _on_search_mode_change(self, value: str) -> None:
        self.search_by = value

    def _apply_search(self) -> None:
        self.search_by = self.search_mode.get()
        self.search_query = self.search_entry.get().strip()
        self._refresh_books()

    def _reset_search(self) -> None:
        self.search_query = ""
        self.search_entry.delete(0, "end")
        self.search_mode.set("Titre")
        self.search_by = "Titre"
        self._refresh_books()

    def _filtered_books(self):
        if not self.search_query:
            return self.library.get_all_books()
        if self.search_by == "Auteur":
            return self.library.search_books_by_author(self.search_query)
        return self.library.search_books_by_title(self.search_query)

    def _clear_frame(self, frame: ctk.CTkScrollableFrame) -> None:
        for child in frame.winfo_children():
            child.destroy()

    def _column_widths(self, columns, values) -> list[int]:
        widths = []
        for index, (label, _weight, min_px, *_rest) in enumerate(columns):
            candidates = [self._header_font.measure(label), min_px]
            candidates.extend(self._body_font.measure(text) for text in values[index])
            widths.append(max(candidates) + 24)
        return widths

    def _configure_columns(self, frame, columns, widths) -> None:
        for index, ((_label, weight, _min_px, *_rest), width) in enumerate(
            zip(columns, widths)
        ):
            frame.grid_columnconfigure(index, minsize=width, weight=weight)

    def _render_header(self, parent, columns, row_index: int, widths) -> None:
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.grid(row=row_index, column=0, sticky="ew", padx=2, pady=(0, 2))
        self._configure_columns(header, columns, widths)

        for column, (text, _weight, _min_px, *rest) in enumerate(columns):
            anchor = rest[0] if rest else "w"
            ctk.CTkLabel(
                header,
                text=text,
                font=self._header_font,
                anchor=anchor,
            ).grid(row=0, column=column, sticky="ew", padx=8)

    def _book_status(self, book) -> tuple[str, tuple[str, str]]:
        if book.available:
            return "Disponible", ("#15803d", "#4ade80")
        return f"Emprunte ({book.borrower_id})", ("#b45309", "#fbbf24")

    def _refresh_books(self) -> None:
        self._clear_frame(self.books_list)
        books = self._filtered_books()

        widths = self._column_widths(
            self.books_columns,
            [
                [book.title for book in books],
                [book.author for book in books],
                [book.isbn for book in books],
                [self._book_status(book)[0] for book in books],
                ["" for _book in books],
            ],
        )
        self._render_header(self.books_list, self.books_columns, 0, widths)

        if not books:
            ctk.CTkLabel(
                self.books_list,
                text="Aucun livre a afficher.",
                text_color=("#555555", "#a0a0a0"),
            ).grid(row=1, column=0, padx=12, pady=16, sticky="w")
            return

        for index, book in enumerate(books):
            self._render_book_row(index, book, widths)

    def _render_book_row(self, index: int, book, widths) -> None:
        row = ctk.CTkFrame(
            self.books_list,
            fg_color=("gray90", "gray17") if index % 2 == 0 else "transparent",
            corner_radius=4,
        )
        row.grid(row=index + 1, column=0, sticky="ew", padx=2, pady=1)
        self._configure_columns(row, self.books_columns, widths)

        ctk.CTkLabel(row, text=book.title, font=self._body_font, anchor="w").grid(
            row=0, column=0, sticky="ew", padx=8, pady=6
        )
        ctk.CTkLabel(row, text=book.author, font=self._body_font, anchor="w").grid(
            row=0, column=1, sticky="ew", padx=8, pady=6
        )
        ctk.CTkLabel(row, text=book.isbn, font=self._body_font, anchor="w").grid(
            row=0, column=2, sticky="ew", padx=8, pady=6
        )

        status, status_color = self._book_status(book)
        ctk.CTkLabel(
            row,
            text=status,
            font=self._body_font,
            text_color=status_color,
            anchor="w",
        ).grid(row=0, column=3, sticky="ew", padx=8, pady=6)

        ctk.CTkButton(
            row,
            text="Supprimer",
            width=90,
            fg_color=("#b91c1c", "#991b1b"),
            hover_color=("#991b1b", "#7f1d1d"),
            command=lambda isbn=book.isbn: self._delete_book(isbn),
        ).grid(row=0, column=4, padx=8, pady=4)

    def _refresh_users(self) -> None:
        self._clear_frame(self.users_list)
        users = self.library.get_all_users()

        widths = self._column_widths(
            self.users_columns,
            [
                [user.name for user in users],
                [user.user_id for user in users],
                [str(len(user.borrowed_books)) for user in users],
                [
                    ", ".join(user.borrowed_books) if user.borrowed_books else "-"
                    for user in users
                ],
            ],
        )
        self._render_header(self.users_list, self.users_columns, 0, widths)

        if not users:
            ctk.CTkLabel(
                self.users_list,
                text="Aucun utilisateur enregistre.",
                text_color=("#555555", "#a0a0a0"),
            ).grid(row=1, column=0, padx=12, pady=16, sticky="w")
            return

        for index, user in enumerate(users):
            row = ctk.CTkFrame(
                self.users_list,
                fg_color=("gray90", "gray17") if index % 2 == 0 else "transparent",
                corner_radius=4,
            )
            row.grid(row=index + 1, column=0, sticky="ew", padx=2, pady=1)
            self._configure_columns(row, self.users_columns, widths)

            ctk.CTkLabel(
                row, text=user.name, font=self._body_font, anchor="w"
            ).grid(row=0, column=0, sticky="ew", padx=8, pady=6)
            ctk.CTkLabel(
                row, text=user.user_id, font=self._body_font, anchor="w"
            ).grid(row=0, column=1, sticky="ew", padx=8, pady=6)
            ctk.CTkLabel(
                row,
                text=str(len(user.borrowed_books)),
                font=self._body_font,
                anchor="w",
            ).grid(row=0, column=2, sticky="ew", padx=8, pady=6)
            borrowed = ", ".join(user.borrowed_books) if user.borrowed_books else "-"
            ctk.CTkLabel(
                row, text=borrowed, font=self._body_font, anchor="w"
            ).grid(row=0, column=3, sticky="ew", padx=8, pady=6)

    def _refresh_loans(self) -> None:
        self._clear_frame(self.loans_list)
        loans = [book for book in self.library.get_all_books() if not book.available]

        widths = self._column_widths(
            self.loans_columns,
            [
                [book.title for book in loans],
                [book.isbn for book in loans],
                [book.borrower_id for book in loans],
                ["" for _book in loans],
            ],
        )
        self._render_header(self.loans_list, self.loans_columns, 0, widths)

        if not loans:
            ctk.CTkLabel(
                self.loans_list,
                text="Aucun emprunt en cours.",
                text_color=("#555555", "#a0a0a0"),
            ).grid(row=1, column=0, padx=12, pady=16, sticky="w")
            return

        for index, book in enumerate(loans):
            row = ctk.CTkFrame(
                self.loans_list,
                fg_color=("gray90", "gray17") if index % 2 == 0 else "transparent",
                corner_radius=4,
            )
            row.grid(row=index + 1, column=0, sticky="ew", padx=2, pady=1)
            self._configure_columns(row, self.loans_columns, widths)

            ctk.CTkLabel(
                row, text=book.title, font=self._body_font, anchor="w"
            ).grid(row=0, column=0, sticky="ew", padx=8, pady=6)
            ctk.CTkLabel(
                row, text=book.isbn, font=self._body_font, anchor="w"
            ).grid(row=0, column=1, sticky="ew", padx=8, pady=6)
            ctk.CTkLabel(
                row, text=book.borrower_id, font=self._body_font, anchor="w"
            ).grid(row=0, column=2, sticky="ew", padx=8, pady=6)
            ctk.CTkButton(
                row,
                text="Retourner",
                width=90,
                command=lambda isbn=book.isbn: self._return_book_by_isbn(isbn),
            ).grid(row=0, column=3, padx=8, pady=4)

    def _refresh_stats(self) -> None:
        self.stat_labels["total"].configure(text=str(self.library.get_total_books()))
        self.stat_labels["available"].configure(
            text=str(self.library.get_available_book_count())
        )
        self.stat_labels["checked_out"].configure(
            text=str(self.library.get_checked_out_book_count())
        )
        self.stat_labels["users"].configure(text=str(len(self.library.get_all_users())))

    def _add_book(self) -> None:
        title = self.book_title_entry.get().strip()
        author = self.book_author_entry.get().strip()
        isbn = self.book_isbn_entry.get().strip()

        if not title or not author or not isbn:
            self._set_status("Titre, auteur et ISBN sont obligatoires.", error=True)
            return

        if self.library.find_book_by_isbn(isbn) is not None:
            self._set_status(f"Un livre avec l'ISBN {isbn} existe deja.", error=True)
            return

        self.library.add_book(core.Book(title, author, isbn))
        if self._save():
            self._set_status(f"Livre ajoute : {title}.")
        for entry in (
            self.book_title_entry,
            self.book_author_entry,
            self.book_isbn_entry,
        ):
            entry.delete(0, "end")
        self._refresh_all()

    def _delete_book(self, isbn: str) -> None:
        book = self.library.find_book_by_isbn(isbn)
        if book is None:
            self._set_status("Livre introuvable.", error=True)
            return

        if not book.available:
            self._set_status(
                "Impossible de supprimer un livre actuellement emprunte.", error=True
            )
            return

        if not messagebox.askyesno(
            "Confirmer la suppression",
            f"Supprimer le livre \"{book.title}\" ?",
        ):
            return

        if self.library.remove_book(isbn):
            if self._save():
                self._set_status("Livre supprime.")
            self._refresh_all()
        else:
            self._set_status("Impossible de supprimer ce livre.", error=True)

    def _add_user(self) -> None:
        name = self.user_name_entry.get().strip()
        user_id = self.user_id_entry.get().strip()

        if not name or not user_id:
            self._set_status("Le nom et l'identifiant sont obligatoires.", error=True)
            return

        if self.library.find_user_by_id(user_id) is not None:
            self._set_status(
                f"Un utilisateur avec l'identifiant {user_id} existe deja.", error=True
            )
            return

        self.library.add_user(core.User(name, user_id))
        if self._save():
            self._set_status(f"Utilisateur ajoute : {name}.")
        self.user_name_entry.delete(0, "end")
        self.user_id_entry.delete(0, "end")
        self._refresh_all()

    def _check_out_book(self) -> None:
        isbn = self.loan_isbn_entry.get().strip()
        user_id = self.loan_user_entry.get().strip()

        if not isbn or not user_id:
            self._set_status("ISBN et identifiant utilisateur sont obligatoires.", error=True)
            return

        if self.library.check_out_book(isbn, user_id):
            if self._save():
                self._set_status("Livre emprunte.")
            self.loan_isbn_entry.delete(0, "end")
            self.loan_user_entry.delete(0, "end")
            self._refresh_all()
        else:
            self._set_status(
                "Emprunt impossible : verifiez l'ISBN, l'utilisateur et la disponibilite.",
                error=True,
            )

    def _return_book_by_isbn(self, isbn: str | None = None) -> None:
        if isbn is None:
            isbn = self.return_isbn_entry.get().strip()

        if not isbn:
            self._set_status("L'ISBN est obligatoire.", error=True)
            return

        if self.library.return_book(isbn):
            if self._save():
                self._set_status("Livre retourne.")
            self.return_isbn_entry.delete(0, "end")
            self._refresh_all()
        else:
            self._set_status(
                "Retour impossible : verifiez que le livre est bien emprunte.", error=True
            )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Interface graphique du gestionnaire de bibliotheque personnelle."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=AGENT_DIR / "data",
        help="Repertoire contenant books.txt et users.txt (defaut : agent/data).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = BibliothequeApp(args.data_dir)
    app.mainloop()


if __name__ == "__main__":
    main()
