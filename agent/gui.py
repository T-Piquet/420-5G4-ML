import sys
from pathlib import Path

import customtkinter as ctk
import bibliotheque_core as core


class LibraryApp(ctk.CTk):
    def __init__(self, library: core.Library, file_manager: core.FileManager):
        super().__init__()
        self.library = library
        self.file_manager = file_manager

        ctk.set_appearance_mode("system")
        self.title("Ma bibliothèque")
        self.geometry("920x600")

        ctk.CTkLabel(self, text="Ma bibliothèque",
                     font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(16, 8))

        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 8))

        self.search_mode = ctk.CTkSegmentedButton(
            search_frame, values=["Titre", "Auteur"],
            command=self.on_mode_change)
        self.search_mode.set("Titre")
        self.search_mode.pack(side="left", padx=(0, 8))

        self.search = ctk.CTkEntry(search_frame, placeholder_text="Rechercher un titre…")
        self.search.pack(side="left", fill="x", expand=True)
        self.search.bind("<KeyRelease>", self.on_search)

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=20, pady=(0, 4))
        ctk.CTkButton(toolbar, text="Ajouter un livre", width=140,
                      command=self.open_add_dialog).pack(side="left")

        self.rows = ctk.CTkScrollableFrame(self, label_text="Livres")
        self.rows.pack(fill="both", expand=True, padx=20, pady=10)
        for col, weight in enumerate((3, 2, 2, 2, 2)):
            self.rows.grid_columnconfigure(col, weight=weight)

        self.refresh(self.library.all_books())

    def refresh(self, books):
        for w in self.rows.winfo_children():
            w.destroy()

        for col, text in enumerate(("Titre", "Auteur", "ISBN", "Disponibilité", "Action")):
            ctk.CTkLabel(self.rows, text=text,
                         font=ctk.CTkFont(weight="bold")).grid(
                row=0, column=col, sticky="w", padx=8, pady=4)

        for r, book in enumerate(books, start=1):
            ctk.CTkLabel(self.rows, text=book.title, anchor="w").grid(
                row=r, column=0, sticky="w", padx=8)
            ctk.CTkLabel(self.rows, text=book.author, anchor="w").grid(
                row=r, column=1, sticky="w", padx=8)
            ctk.CTkLabel(self.rows, text=book.isbn, anchor="w").grid(
                row=r, column=2, sticky="w", padx=8)

            if book.available:
                label, color = "Disponible", "#2fa572"
            else:
                label, color = f"Emprunté ({book.borrower_id})", "#d9534f"
            ctk.CTkLabel(self.rows, text=label, text_color=color).grid(
                row=r, column=3, sticky="w", padx=8)

            actions = ctk.CTkFrame(self.rows, fg_color="transparent")
            actions.grid(row=r, column=4, sticky="w", padx=8, pady=2)

            if book.available:
                ctk.CTkButton(
                    actions, text="Emprunter", width=90,
                    command=lambda isbn=book.isbn: self.open_borrow_dialog(isbn)
                ).pack(side="left", padx=(0, 4))
            else:
                ctk.CTkButton(
                    actions, text="Retourner", width=90, fg_color="#8a6d3b",
                    hover_color="#6e5730",
                    command=lambda isbn=book.isbn: self.open_return_dialog(isbn)
                ).pack(side="left", padx=(0, 4))

            ctk.CTkButton(
                actions, text="Supprimer", width=80, fg_color="#a33b3b",
                hover_color="#822d2d",
                command=lambda isbn=book.isbn: self.open_remove_dialog(isbn)
            ).pack(side="left")

    def open_add_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Ajouter un livre")
        dialog.geometry("420x320")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Nouveau livre",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(16, 8))

        title_entry = ctk.CTkEntry(dialog, placeholder_text="Titre", width=320)
        title_entry.pack(pady=4)
        author_entry = ctk.CTkEntry(dialog, placeholder_text="Auteur", width=320)
        author_entry.pack(pady=4)
        isbn_entry = ctk.CTkEntry(dialog, placeholder_text="ISBN", width=320)
        isbn_entry.pack(pady=4)

        error = ctk.CTkLabel(dialog, text="", text_color="#d9534f")
        error.pack(pady=(4, 0))

        def confirm():
            title = title_entry.get().strip()
            author = author_entry.get().strip()
            isbn = isbn_entry.get().strip()

            if not title or not author or not isbn:
                error.configure(text="Titre, auteur et ISBN sont obligatoires.")
                return
            if "|" in title or "|" in author or "|" in isbn:
                error.configure(text="Le caractère '|' est interdit.")
                return
            if self.library.find_book_by_isbn(isbn) is not None:
                error.configure(text=f"Un livre avec l'ISBN {isbn} existe déjà.")
                return

            self.library.add_book(core.Book(title, author, isbn))
            self.file_manager.save_library_data(self.library)
            dialog.destroy()
            self.on_search(None)

        ctk.CTkButton(dialog, text="Ajouter", command=confirm).pack(pady=10)
        title_entry.focus_set()

    def open_remove_dialog(self, isbn):
        book = self.library.find_book_by_isbn(isbn)
        if book is None:
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title("Supprimer un livre")
        dialog.geometry("440x240")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text=book.title,
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(16, 4))
        ctk.CTkLabel(dialog, text=f"ISBN : {book.isbn}").pack(pady=(0, 8))

        if not book.available:
            ctk.CTkLabel(
                dialog, text=f"Attention : ce livre est emprunté par {book.borrower_id}.",
                text_color="#d9534f").pack(pady=(0, 8))

        error = ctk.CTkLabel(dialog, text="", text_color="#d9534f")
        error.pack(pady=(4, 0))

        def confirm():
            if self.library.remove_book(isbn):
                self.file_manager.save_library_data(self.library)
                dialog.destroy()
                self.on_search(None)
            else:
                error.configure(text="Suppression impossible (livre introuvable).")

        ctk.CTkButton(dialog, text="Confirmer la suppression",
                      fg_color="#a33b3b", hover_color="#822d2d",
                      command=confirm).pack(pady=8)

    def open_borrow_dialog(self, isbn):
        book = self.library.find_book_by_isbn(isbn)
        if book is None or not book.available:
            return

        users = self.library.all_users()
        dialog = ctk.CTkToplevel(self)
        dialog.title("Emprunter un livre")
        dialog.geometry("420x220")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text=book.title,
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(16, 4))
        ctk.CTkLabel(dialog, text=f"ISBN : {book.isbn}").pack(pady=(0, 12))

        if not users:
            ctk.CTkLabel(dialog, text="Aucun utilisateur enregistré.",
                         text_color="#d9534f").pack(pady=8)
            ctk.CTkButton(dialog, text="Fermer", command=dialog.destroy).pack(pady=8)
            return

        user_map = {f"{u.name} ({u.user_id})": u.user_id for u in users}
        selected = ctk.StringVar(value=next(iter(user_map)))
        ctk.CTkOptionMenu(dialog, values=list(user_map),
                          variable=selected, width=300).pack(pady=4)

        error = ctk.CTkLabel(dialog, text="", text_color="#d9534f")
        error.pack(pady=(4, 0))

        def confirm():
            user_id = user_map[selected.get()]
            if self.library.check_out_book(isbn, user_id):
                self.file_manager.save_library_data(self.library)
                dialog.destroy()
                self.on_search(None)
            else:
                error.configure(text="Emprunt impossible (livre ou utilisateur invalide).")

        ctk.CTkButton(dialog, text="Confirmer l'emprunt", command=confirm).pack(pady=8)

    def open_return_dialog(self, isbn):
        book = self.library.find_book_by_isbn(isbn)
        if book is None or book.available:
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title("Retourner un livre")
        dialog.geometry("420x220")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text=book.title,
                     font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(16, 4))
        ctk.CTkLabel(dialog, text=f"ISBN : {book.isbn}").pack(pady=(0, 4))
        ctk.CTkLabel(dialog, text=f"Emprunté par : {book.borrower_id}").pack(pady=(0, 12))

        error = ctk.CTkLabel(dialog, text="", text_color="#d9534f")
        error.pack(pady=(4, 0))

        def confirm():
            if self.library.return_book(isbn):
                self.file_manager.save_library_data(self.library)
                dialog.destroy()
                self.on_search(None)
            else:
                error.configure(text="Retour impossible (livre non emprunté).")

        ctk.CTkButton(dialog, text="Confirmer le retour", command=confirm).pack(pady=8)

    def on_mode_change(self, mode):
        self.search.configure(placeholder_text=f"Rechercher un {mode.lower()}…")
        self.on_search(None)

    def on_search(self, _event):
        q = self.search.get().strip()
        if not q:
            books = self.library.all_books()
        elif self.search_mode.get() == "Auteur":
            books = self.library.search_by_author(q)
        else:
            books = self.library.search_by_title(q)
        self.refresh(books)


def main():
    data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    lib = core.Library()
    fm = core.FileManager(str(data_dir / "books.txt"), str(data_dir / "users.txt"))
    fm.load_library_data(lib)

    app = LibraryApp(lib, fm)
    app.mainloop()


if __name__ == "__main__":
    main()
