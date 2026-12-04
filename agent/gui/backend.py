from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

try:
    import bibliotheque_core as core
except ImportError as exc:
    raise ImportError(
        "Le module bibliotheque_core est introuvable. Compilez avec "
        "-DBUILD_PYTHON_BINDINGS=ON puis ajoutez build/python à PYTHONPATH."
    ) from exc


__all__ = ["Backend", "LibraryError"]


class LibraryError(Exception):
    pass


_MISSING = object()


def _method(obj: Any, *names: str) -> Any:
    for name in names:
        candidate = getattr(obj, name, None)
        if callable(candidate):
            return candidate
    raise LibraryError("Méthode C++ manquante : " + " / ".join(names))


def _attr(obj: Any, *names: str, default: Any = _MISSING) -> Any:
    for name in names:
        if hasattr(obj, name):
            return getattr(obj, name)
    if default is not _MISSING:
        return default
    raise LibraryError("Attribut C++ manquant : " + " / ".join(names))


def _required(value: Any, label: str) -> str:
    if value is None:
        raise LibraryError(f"{label} est obligatoire.")
    text = str(value).strip()
    if not text:
        raise LibraryError(f"{label} est obligatoire.")
    return text


class Backend:
    def __init__(self, data_dir: str | Path) -> None:
        self.data_dir = Path(data_dir).expanduser().resolve()
        self.books_path = self.data_dir / "books.txt"
        self.users_path = self.data_dir / "users.txt"

        if not self.data_dir.is_dir():
            raise LibraryError(f"Dossier de données introuvable : {self.data_dir}")

        self._library, self._file_manager = self._create_core()

    def _create_core(self) -> tuple[Any, Any]:
        try:
            library = core.Library()
            file_manager = core.FileManager(
                str(self.books_path), str(self.users_path)
            )
        except AttributeError as exc:
            raise LibraryError(
                "Le module bibliotheque_core est incomplet. Reconstruisez-le "
                "avec -DBUILD_PYTHON_BINDINGS=ON."
            ) from exc
        except Exception as exc:
            raise LibraryError(
                f"Impossible d'initialiser la bibliothèque : {exc}"
            ) from exc
        return library, file_manager

    def load(self) -> None:
        self._library, self._file_manager = self._create_core()
        try:
            loaded = _method(
                self._file_manager, "load", "load_library"
            )(self._library)
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible de charger les données : {exc}"
            ) from exc

        if loaded is False and (
            self.books_path.exists() or self.users_path.exists()
        ):
            raise LibraryError(
                f"Impossible de charger les données depuis {self.data_dir}."
            )

    def save(self) -> None:
        try:
            saved = _method(
                self._file_manager, "save", "save_library"
            )(self._library)
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible de sauvegarder les données : {exc}"
            ) from exc

        if saved is False:
            raise LibraryError(
                f"Impossible de sauvegarder les données dans {self.data_dir}."
            )

    def backup(self) -> None:
        try:
            _method(self._file_manager, "backup", "create_backup")()
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                "Impossible de créer la sauvegarde : un fichier .backup "
                "existe peut-être déjà."
            ) from exc

    def _all_books(self) -> list[Any]:
        try:
            return list(
                _method(self._library, "all_books", "get_all_books")()
            )
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible de lire les livres : {exc}"
            ) from exc

    def _all_users(self) -> list[Any]:
        try:
            return list(
                _method(self._library, "all_users", "get_all_users")()
            )
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible de lire les utilisateurs : {exc}"
            ) from exc

    def _find_book(self, isbn: str) -> Any | None:
        getter = getattr(self._library, "get_book", None)
        if callable(getter):
            try:
                book = getter(isbn)
            except Exception as exc:
                raise LibraryError(
                    f"Impossible de rechercher le livre {isbn} : {exc}"
                ) from exc
            if book is not None:
                return book

        for book in self._all_books():
            if str(_attr(book, "isbn")) == isbn:
                return book
        return None

    def _find_user(self, user_id: str) -> Any | None:
        getter = getattr(self._library, "get_user", None)
        if callable(getter):
            try:
                user = getter(user_id)
            except Exception as exc:
                raise LibraryError(
                    f"Impossible de rechercher l'utilisateur {user_id} : {exc}"
                ) from exc
            if user is not None:
                return user

        for user in self._all_users():
            if str(_attr(user, "user_id", "userId")) == user_id:
                return user
        return None

    @staticmethod
    def _book_to_dict(book: Any) -> dict[str, Any]:
        return {
            "isbn": str(_attr(book, "isbn")),
            "title": str(_attr(book, "title")),
            "author": str(_attr(book, "author")),
            "available": bool(_attr(book, "is_available", "isAvailable")),
            "borrower_id": str(
                _attr(book, "borrower_id", "borrowerId", default="") or ""
            ),
        }

    @staticmethod
    def _user_to_dict(
        user: Any, borrowed_by_user: dict[str, list[str]]
    ) -> dict[str, Any]:
        user_id = str(_attr(user, "user_id", "userId"))
        borrowed = list(borrowed_by_user.get(user_id, []))
        return {
            "user_id": user_id,
            "name": str(_attr(user, "name")),
            "borrowed_books": borrowed,
            "borrowed_count": len(borrowed),
        }

    def books(self) -> list[dict[str, Any]]:
        return [self._book_to_dict(book) for book in self._all_books()]

    def available_books(self) -> list[dict[str, Any]]:
        return [book for book in self.books() if book["available"]]

    def checked_out_books(self) -> list[dict[str, Any]]:
        return [book for book in self.books() if not book["available"]]

    def users(self) -> list[dict[str, Any]]:
        borrowed_by_user: dict[str, list[str]] = {}
        for book in self.books():
            borrower_id = book["borrower_id"]
            if borrower_id and not book["available"]:
                borrowed_by_user.setdefault(borrower_id, []).append(book["isbn"])

        return [
            self._user_to_dict(user, borrowed_by_user)
            for user in self._all_users()
        ]

    def search(
        self, query: str, by: Literal["title", "author"] = "title"
    ) -> list[dict[str, Any]]:
        if by not in ("title", "author"):
            raise LibraryError(
                "Critère de recherche invalide : utilisez 'title' ou 'author'."
            )

        text = str(query or "").strip()
        if not text:
            return self.books()

        names = (
            ("search_by_title", "search_books_by_title")
            if by == "title"
            else ("search_by_author", "search_books_by_author")
        )

        for name in names:
            method = getattr(self._library, name, None)
            if callable(method):
                try:
                    return [
                        self._book_to_dict(book) for book in method(text)
                    ]
                except Exception as exc:
                    raise LibraryError(
                        f"Erreur lors de la recherche : {exc}"
                    ) from exc

        key = "title" if by == "title" else "author"
        lowered = text.casefold()
        return [
            book
            for book in self.books()
            if lowered in str(book[key]).casefold()
        ]

    def stats(self) -> dict[str, int]:
        books = self.books()
        available = sum(1 for book in books if book["available"])
        return {
            "total_books": len(books),
            "available_books": available,
            "checked_out_books": len(books) - available,
            "total_users": len(self._all_users()),
        }

    def add_book(self, title: str, author: str, isbn: str) -> None:
        title = _required(title, "Le titre")
        author = _required(author, "L'auteur")
        isbn = _required(isbn, "L'ISBN")

        if self._find_book(isbn) is not None:
            raise LibraryError(f"Un livre avec l'ISBN {isbn} existe déjà.")

        try:
            book = core.Book(title, author, isbn)
            _method(self._library, "add_book")(book)
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible d'ajouter le livre : {exc}"
            ) from exc

    def remove_book(self, isbn: str) -> None:
        isbn = _required(isbn, "L'ISBN")
        book = self._find_book(isbn)

        if book is None:
            raise LibraryError(f"Livre introuvable : {isbn}.")

        if not bool(_attr(book, "is_available", "isAvailable")):
            raise LibraryError(
                f"Impossible de supprimer le livre {isbn} : il est emprunté."
            )

        try:
            removed = _method(self._library, "remove_book")(isbn)
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible de supprimer le livre {isbn} : {exc}"
            ) from exc

        if removed is False:
            raise LibraryError(f"Impossible de supprimer le livre {isbn}.")

    def add_user(self, name: str, user_id: str) -> None:
        name = _required(name, "Le nom")
        user_id = _required(user_id, "L'identifiant utilisateur")

        if self._find_user(user_id) is not None:
            raise LibraryError(
                f"Un utilisateur avec l'identifiant {user_id} existe déjà."
            )

        try:
            user = core.User(name, user_id)
            _method(self._library, "add_user")(user)
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible d'ajouter l'utilisateur : {exc}"
            ) from exc

    def check_out(self, isbn: str, user_id: str) -> None:
        isbn = _required(isbn, "L'ISBN")
        user_id = _required(user_id, "L'identifiant utilisateur")
        book = self._find_book(isbn)

        if book is None:
            raise LibraryError(f"Livre introuvable : {isbn}.")

        if not bool(_attr(book, "is_available", "isAvailable")):
            raise LibraryError(f"Le livre {isbn} est déjà emprunté.")

        if self._find_user(user_id) is None:
            raise LibraryError(f"Utilisateur introuvable : {user_id}.")

        try:
            checked_out = _method(
                self._library, "check_out", "check_out_book"
            )(isbn, user_id)
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible d'emprunter le livre {isbn} : {exc}"
            ) from exc

        if checked_out is False:
            raise LibraryError(f"Impossible d'emprunter le livre {isbn}.")

    def return_book(self, isbn: str) -> None:
        isbn = _required(isbn, "L'ISBN")
        book = self._find_book(isbn)

        if book is None:
            raise LibraryError(f"Livre introuvable : {isbn}.")

        if bool(_attr(book, "is_available", "isAvailable")):
            raise LibraryError(f"Le livre {isbn} n'est pas emprunté.")

        try:
            returned = _method(self._library, "return_book")(isbn)
        except LibraryError:
            raise
        except Exception as exc:
            raise LibraryError(
                f"Impossible de retourner le livre {isbn} : {exc}"
            ) from exc

        if returned is False:
            raise LibraryError(f"Impossible de retourner le livre {isbn}.")
