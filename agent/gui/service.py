"""Fine couche Python autour du coeur C++ (bibliotheque_core)."""

from pathlib import Path

import bibliotheque_core as core

from gui.models import BookView, Stats, UserView


class LibraryService:
    def __init__(self, data_dir="data"):
        data_dir = Path(data_dir)
        self._data_dir = data_dir
        self._library = core.Library()
        self._file_manager = core.FileManager(
            str(data_dir / "books.txt"),
            str(data_dir / "users.txt"),
        )
        self._file_manager.load_library_data(self._library)

    # --- Livres ---

    def list_books(self):
        return [self._book_view(book) for book in self._library.get_all_books()]

    def search_books_by_title(self, query):
        return [
            self._book_view(book)
            for book in self._library.search_books_by_title(query.strip())
        ]

    def search_books_by_author(self, query):
        return [
            self._book_view(book)
            for book in self._library.search_books_by_author(query.strip())
        ]

    def add_book(self, title, author, isbn):
        book = core.Book(title.strip(), author.strip(), isbn.strip())
        if not self._file_manager.verify_book_conflict(self._library, book):
            return False
        self._library.add_book(book)
        return True

    def remove_book(self, isbn):
        return self._library.remove_book(isbn.strip())

    def checkout(self, isbn, user_id):
        return self._library.check_out_book(isbn.strip(), user_id.strip())

    def return_book(self, isbn):
        return self._library.return_book(isbn.strip())

    # --- Utilisateurs ---

    def list_users(self):
        return [self._user_view(user) for user in self._library.get_all_users()]

    def add_user(self, name, user_id):
        user = core.User(name.strip(), user_id.strip())
        if not self._file_manager.verify_user_conflict(self._library, user):
            return False
        self._library.add_user(user)
        return True

    # --- Statistiques ---

    def stats(self):
        return Stats(
            users=len(self._library.get_all_users()),
            available_books=self._library.get_available_book_count(),
            borrowed_books=self._library.get_checked_out_book_count(),
        )

    # --- Données ---

    def import_books(self, csv_path):
        return self._file_manager.import_books_csv(self._library, str(csv_path))

    def import_users(self, csv_path):
        return self._file_manager.import_users_csv(self._library, str(csv_path))

    def last_error(self):
        return self._file_manager.get_last_error()

    def export_books(self, directory):
        return self._file_manager.save_books_to_csv(self._library, str(directory))

    def export_users(self, directory):
        return self._file_manager.save_users_to_csv(self._library, str(directory))

    def backup(self):
        try:
            # Le C++ createBackup() copie sans écraser : on retire une sauvegarde
            # précédente pour rendre l'appel idempotent.
            for name in ("books.txt.backup", "users.txt.backup"):
                (self._data_dir / name).unlink(missing_ok=True)
            self._file_manager.create_backup()
            return True
        except Exception:
            return False

    def save(self):
        return self._file_manager.save_library_data(self._library)

    # --- Conversions C++ -> Python ---

    @staticmethod
    def _book_view(book):
        return BookView(
            title=book.get_title(),
            author=book.get_author(),
            isbn=book.get_isbn(),
            is_available=book.get_availability(),
            borrower_id=book.get_borrower_id(),
        )

    @staticmethod
    def _user_view(user):
        return UserView(
            name=user.get_name(),
            user_id=user.get_user_id(),
            borrowed_books=tuple(user.get_borrowed_books()),
        )
