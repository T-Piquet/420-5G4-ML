from pathlib import Path

import customtkinter as ctk

from library_view import LibraryView


class App(ctk.CTk):
    def __init__(self, data_dir=None):
        super().__init__()

        if data_dir is None:
            data_dir = Path(__file__).resolve().parent.parent / "data"
        self.view = LibraryView(data_dir)

        self.title("Gestion de bibliothèque")
        self.geometry("680x620")
        self.minsize(520, 420)
        self.resizable(True, True)

        section_font = ctk.CTkFont(size=13, weight="bold")

        self.main_frame = ctk.CTkScrollableFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=(8, 10))

        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="Gestion de bibliothèque",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        self.title_label.pack(pady=(4, 10))

        self.form_frame = ctk.CTkFrame(self.main_frame)
        self.form_frame.pack(fill="x", padx=6, pady=4)

        for column in range(4):
            self.form_frame.columnconfigure(column, weight=1, uniform="champ")

        self.books_section_label = ctk.CTkLabel(
            self.form_frame,
            text="Livres",
            font=section_font,
        )
        self.books_section_label.grid(
            row=0, column=0, columnspan=4, sticky="w", padx=6, pady=(8, 2)
        )

        self.title_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Titre", width=140)
        self.title_entry.grid(row=1, column=0, sticky="ew", padx=6, pady=4)

        self.author_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Auteur", width=140)
        self.author_entry.grid(row=1, column=1, sticky="ew", padx=6, pady=4)

        self.isbn_entry = ctk.CTkEntry(self.form_frame, placeholder_text="ISBN", width=140)
        self.isbn_entry.grid(row=1, column=2, sticky="ew", padx=6, pady=4)

        self.add_button = ctk.CTkButton(
            self.form_frame,
            text="Ajouter",
            command=self._add_book,
        )
        self.add_button.grid(row=1, column=3, padx=6, pady=4)

        self.delete_label = ctk.CTkLabel(self.form_frame, text="Supprimer :")
        self.delete_label.grid(row=2, column=0, columnspan=2, sticky="e", padx=6, pady=4)

        self.delete_isbn_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="ISBN à supprimer",
            width=140,
        )
        self.delete_isbn_entry.grid(row=2, column=2, sticky="ew", padx=6, pady=4)

        self.delete_button = ctk.CTkButton(
            self.form_frame,
            text="Supprimer",
            command=self._delete_book,
        )
        self.delete_button.grid(row=2, column=3, padx=6, pady=4)

        self.users_section_label = ctk.CTkLabel(
            self.form_frame,
            text="Utilisateurs",
            font=section_font,
        )
        self.users_section_label.grid(
            row=3, column=0, columnspan=4, sticky="w", padx=6, pady=(8, 2)
        )

        self.user_name_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Nom", width=140)
        self.user_name_entry.grid(row=4, column=0, sticky="ew", padx=6, pady=4)

        self.user_id_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Identifiant", width=140)
        self.user_id_entry.grid(row=4, column=1, sticky="ew", padx=6, pady=4)

        self.add_user_button = ctk.CTkButton(
            self.form_frame,
            text="Ajouter utilisateur",
            width=190,
            command=self._add_user,
        )
        self.add_user_button.grid(row=4, column=2, columnspan=2, padx=6, pady=4)

        self.loans_section_label = ctk.CTkLabel(
            self.form_frame,
            text="Emprunts",
            font=section_font,
        )
        self.loans_section_label.grid(
            row=5, column=0, columnspan=4, sticky="w", padx=6, pady=(8, 2)
        )

        self.checkout_isbn_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="ISBN du livre",
            width=140,
        )
        self.checkout_isbn_entry.grid(row=6, column=0, sticky="ew", padx=6, pady=4)

        self.checkout_user_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="Identifiant utilisateur",
            width=140,
        )
        self.checkout_user_entry.grid(row=6, column=1, sticky="ew", padx=6, pady=4)

        self.checkout_button = ctk.CTkButton(
            self.form_frame,
            text="Emprunter",
            width=190,
            command=self._check_out,
        )
        self.checkout_button.grid(row=6, column=2, columnspan=2, padx=6, pady=4)

        self.returns_section_label = ctk.CTkLabel(
            self.form_frame,
            text="Retours",
            font=section_font,
        )
        self.returns_section_label.grid(
            row=7, column=0, columnspan=4, sticky="w", padx=6, pady=(8, 2)
        )

        self.return_isbn_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="ISBN du livre",
            width=140,
        )
        self.return_isbn_entry.grid(row=8, column=0, sticky="ew", padx=6, pady=4)

        self.return_user_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="Identifiant utilisateur",
            width=140,
        )
        self.return_user_entry.grid(row=8, column=1, sticky="ew", padx=6, pady=4)

        self.return_button = ctk.CTkButton(
            self.form_frame,
            text="Retourner",
            width=190,
            command=self._return_book,
        )
        self.return_button.grid(row=8, column=2, columnspan=2, padx=6, pady=4)

        self.search_section_label = ctk.CTkLabel(
            self.form_frame,
            text="Recherche",
            font=section_font,
        )
        self.search_section_label.grid(
            row=9, column=0, columnspan=4, sticky="w", padx=6, pady=(8, 2)
        )

        self.search_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="Rechercher par titre ou auteur",
            width=260,
        )
        self.search_entry.grid(row=10, column=0, columnspan=2, sticky="ew", padx=6, pady=4)

        self.search_button = ctk.CTkButton(
            self.form_frame,
            text="Rechercher",
            command=self._search_books,
        )
        self.search_button.grid(row=10, column=2, padx=6, pady=4)

        self.show_all_button = ctk.CTkButton(
            self.form_frame,
            text="Afficher tous",
            command=self._show_all_books,
        )
        self.show_all_button.grid(row=10, column=3, padx=6, pady=4)

        self.available_button = ctk.CTkButton(
            self.form_frame,
            text="Afficher disponibles",
            width=190,
            command=self._show_available_books,
        )
        self.available_button.grid(row=11, column=0, columnspan=2, padx=6, pady=4)

        self.actions_section_label = ctk.CTkLabel(
            self.form_frame,
            text="Actions",
            font=section_font,
        )
        self.actions_section_label.grid(
            row=12, column=0, columnspan=4, sticky="w", padx=6, pady=(8, 2)
        )

        self.stats_button = ctk.CTkButton(
            self.form_frame,
            text="Statistiques",
            command=self._show_statistics,
        )
        self.stats_button.grid(row=13, column=0, padx=6, pady=(4, 8))

        self.save_button = ctk.CTkButton(
            self.form_frame,
            text="Sauvegarder",
            command=self._save_books,
        )
        self.save_button.grid(row=13, column=1, padx=6, pady=(4, 8))

        self.backup_button = ctk.CTkButton(
            self.form_frame,
            text="Créer une sauvegarde",
            width=150,
            command=self._create_backup,
        )
        self.backup_button.grid(row=13, column=2, padx=6, pady=(4, 8))

        self.quit_button = ctk.CTkButton(
            self.form_frame,
            text="Quitter",
            command=self.destroy,
        )
        self.quit_button.grid(row=13, column=3, padx=6, pady=(4, 8))

        self.message_label = ctk.CTkLabel(self.main_frame, text="", wraplength=620)
        self.message_label.pack(fill="x", padx=6, pady=(6, 4))

        self.lists_frame = ctk.CTkFrame(self.main_frame)
        self.lists_frame.pack(fill="both", expand=True, padx=6, pady=4)

        self.lists_frame.columnconfigure(0, weight=1)
        self.lists_frame.columnconfigure(1, weight=1)
        self.lists_frame.rowconfigure(1, weight=1)

        self.books_label = ctk.CTkLabel(
            self.lists_frame,
            text="Livres",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.books_label.grid(row=0, column=0, sticky="w", padx=6, pady=(6, 2))

        self.users_label = ctk.CTkLabel(
            self.lists_frame,
            text="Utilisateurs",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.users_label.grid(row=0, column=1, sticky="w", padx=6, pady=(6, 2))

        self.books_text = ctk.CTkTextbox(self.lists_frame, width=250, height=140)
        self.books_text.grid(row=1, column=0, sticky="nsew", padx=(6, 3), pady=(2, 6))

        self.users_text = ctk.CTkTextbox(self.lists_frame, width=250, height=140)
        self.users_text.grid(row=1, column=1, sticky="nsew", padx=(3, 6), pady=(2, 6))

        self._show_books()
        self._show_users()

    def _add_book(self):
        titre = self.title_entry.get().strip()
        auteur = self.author_entry.get().strip()
        isbn = self.isbn_entry.get().strip()

        ok, message = self.view.add_book(titre, auteur, isbn)
        self.message_label.configure(text=message)

        if ok:
            self._fill_books_text(self.view.get_books())

    def _add_user(self):
        nom = self.user_name_entry.get().strip()
        user_id = self.user_id_entry.get().strip()

        ok, message = self.view.add_user(nom, user_id)
        self.message_label.configure(text=message)

        if ok:
            self._show_users()
            self.user_name_entry.delete("0", "end")
            self.user_id_entry.delete("0", "end")

    def _check_out(self):
        isbn = self.checkout_isbn_entry.get().strip()
        user_id = self.checkout_user_entry.get().strip()

        ok, message = self.view.check_out(isbn, user_id)
        self.message_label.configure(text=message)

        if ok:
            self._fill_books_text(self.view.get_books())
            self.checkout_isbn_entry.delete("0", "end")
            self.checkout_user_entry.delete("0", "end")

    def _return_book(self):
        isbn = self.return_isbn_entry.get().strip()
        user_id = self.return_user_entry.get().strip()

        if self.view.find_user(user_id) is None:
            ok = False
            message = "Retour impossible : vérifiez l'ISBN, l'ID et la disponibilité."
        else:
            ok, message = self.view.return_book(isbn)
        self.message_label.configure(text=message)

        if ok:
            self._fill_books_text(self.view.get_books())
            self.return_isbn_entry.delete("0", "end")
            self.return_user_entry.delete("0", "end")

    def _search_books(self):
        recherche = self.search_entry.get().strip().casefold()
        books = self.view.get_books()

        if recherche:
            books = [
                book
                for book in books
                if recherche in book["titre"].casefold()
                or recherche in book["auteur"].casefold()
            ]
            self._fill_books_text(books, None if books else "Aucun livre trouvé.")
        else:
            self._fill_books_text(books)

    def _show_all_books(self):
        self._fill_books_text(self.view.get_books())

    def _show_available_books(self):
        books = self.view.get_books(available_only=True)
        self._fill_books_text(books, None if books else "Aucun livre disponible.")

    def _delete_book(self):
        isbn = self.delete_isbn_entry.get().strip()

        ok, message = self.view.remove_book(isbn)
        self.message_label.configure(text=message)

        if ok:
            self._fill_books_text(self.view.get_books())
            self.delete_isbn_entry.delete("0", "end")

    def _save_books(self):
        ok, message = self.view.save()
        self.message_label.configure(text=message)

        if ok:
            self._show_users()

    def _create_backup(self):
        ok, message = self.view.create_backup()
        self.message_label.configure(text=message)

    def _show_statistics(self):
        stats = self.view.get_statistics()
        self.message_label.configure(
            text=(
                f"Total livres : {stats['total']} | Disponibles : {stats['disponibles']} | "
                f"Empruntés : {stats['empruntes']} | Utilisateurs : {stats['utilisateurs']}"
            )
        )

    def _show_books(self):
        ok, message = self.view.load()

        if not ok:
            self._fill_books_text([], f"Erreur de chargement : {message}")
        else:
            self._fill_books_text(self.view.get_books())

    def _show_users(self):
        users = self.view.get_users()

        self.users_text.configure(state="normal")
        self.users_text.delete("1.0", "end")

        if not users:
            self.users_text.insert("1.0", "Aucun utilisateur chargé.")
        else:
            lines = [f"{user['nom']} | {user['id']}" for user in users]
            self.users_text.insert("1.0", "\n".join(lines))

        self.users_text.configure(state="disabled")

    def _fill_books_text(self, books, error_message=None):
        self.books_text.configure(state="normal")
        self.books_text.delete("1.0", "end")

        if error_message is not None:
            self.books_text.insert("1.0", error_message)
        elif not books:
            self.books_text.insert("1.0", "Aucun livre chargé.")
        else:
            lines = [
                f"{book['titre']} | {book['auteur']} | {book['isbn']} | {book['statut']}"
                for book in books
            ]
            self.books_text.insert("1.0", "\n".join(lines))

        self.books_text.configure(state="disabled")


if __name__ == "__main__":
    app = App()
    app.mainloop()
