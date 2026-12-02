from dataclasses import dataclass
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
MODULE_DIR = ROOT / "build" / "python"
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import bibliotheque  # noqa: E402


@dataclass(frozen=True)
class OperationResult:
    ok: bool
    message: str = ""


class BibliothequeController:
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self._file_manager = bibliotheque.FileManager(
            str(self.data_dir / "books.txt"),
            str(self.data_dir / "users.txt"),
        )
        self._library = bibliotheque.Library()
        self.reload()

    def reload(self):
        self._library = bibliotheque.Library()
        return self._file_manager.load_library_data(self._library)

    def book_records(self):
        return bibliotheque.book_records(self._library)

    def user_records(self):
        return bibliotheque.user_records(self._library)

    def user_ids(self):
        return bibliotheque.user_ids(self._library)

    def user_options(self):
        if hasattr(bibliotheque, "user_records"):
            return [
                f"{user['id']} - {user['name']}"
                for user in self.user_records()
            ]
        return list(self.user_ids())

    def stats(self):
        return {
            "total_books": self._library.get_total_books(),
            "available_books": self._library.get_available_book_count(),
            "checked_out_books": self._library.get_checked_out_book_count(),
        }

    @staticmethod
    def _valid_field(value):
        return bool(value) and not any(
            separator in value for separator in ("|", "\n", "\r")
        )

    def _validation_book(self, values, ignore_isbn=None):
        labels = {"title": "Titre", "author": "Auteur", "isbn": "ISBN"}
        for field, label in labels.items():
            if not values[field]:
                return f"Le champ {label} est obligatoire."
            if not self._valid_field(values[field]):
                return (
                    f"Le champ {label} ne peut pas contenir "
                    "'|' ou un retour à la ligne."
                )

        if "," in values["isbn"]:
            return "Le champ ISBN ne peut pas contenir ','."

        if not values["available"]:
            borrower = values["borrower_id"]
            if not borrower:
                return "Choisissez un ID emprunteur pour un livre emprunté."
            borrower_id = borrower.split(" - ", 1)[0].strip()
            if borrower_id not in self.user_ids():
                return "Cet ID emprunteur n'existe pas dans users.txt."
            values["borrower_id"] = borrower_id

        for record in self.book_records():
            if record["isbn"] == values["isbn"] and record["isbn"] != ignore_isbn:
                return "Cet ISBN est déjà utilisé par un autre livre."

        if ignore_isbn is not None:
            selected = next(
                (
                    record
                    for record in self.book_records()
                    if record["isbn"] == ignore_isbn
                ),
                None,
            )
            if (
                selected
                and not selected["available"]
                and values["isbn"] != ignore_isbn
            ):
                return "L'ISBN d'un livre emprunté ne peut pas être modifié."

        return ""

    def _validation_user(self, values, ignore_id=None):
        labels = {"name": "Nom", "id": "ID"}
        for field, label in labels.items():
            if not values[field]:
                return f"Le champ {label} est obligatoire."
            if not self._valid_field(values[field]):
                return (
                    f"Le champ {label} ne peut pas contenir "
                    "'|' ou un retour à la ligne."
                )

        for record in self.user_records():
            if record["id"] == values["id"] and record["id"] != ignore_id:
                return "Cet ID est déjà utilisé par un autre utilisateur."

        if ignore_id is not None and values["id"] != ignore_id:
            selected = next(
                (
                    record
                    for record in self.user_records()
                    if record["id"] == ignore_id
                ),
                None,
            )
            if selected and selected.get("borrowed_books"):
                return (
                    "L'ID d'un utilisateur avec des emprunts "
                    "ne peut pas être modifié."
                )

        return ""

    def add_book(self, title, author, isbn, available, borrower_id):
        values = {
            "title": title.strip(),
            "author": author.strip(),
            "isbn": isbn.strip(),
            "available": bool(available),
            "borrower_id": "" if available else borrower_id.strip(),
        }
        error = self._validation_book(values)
        if error:
            return OperationResult(False, error)
        if not bibliotheque.add_book(
            self._library,
            values["title"],
            values["author"],
            values["isbn"],
            values["available"],
            values["borrower_id"],
        ):
            return OperationResult(False, "Le livre n'a pas pu être ajouté.")
        return OperationResult(True, "Livre ajouté.")

    def update_book(
        self, old_isbn, title, author, new_isbn, available, borrower_id
    ):
        values = {
            "title": title.strip(),
            "author": author.strip(),
            "isbn": new_isbn.strip(),
            "available": bool(available),
            "borrower_id": "" if available else borrower_id.strip(),
        }
        error = self._validation_book(values, ignore_isbn=old_isbn)
        if error:
            return OperationResult(False, error)
        if not bibliotheque.update_book(
            self._library,
            old_isbn,
            values["title"],
            values["author"],
            values["isbn"],
            values["available"],
            values["borrower_id"],
        ):
            return OperationResult(False, "Le livre n'a pas pu être modifié.")
        return OperationResult(True, "Livre modifié.")

    def add_user(self, name, user_id):
        values = {"name": name.strip(), "id": user_id.strip()}
        error = self._validation_user(values)
        if error:
            return OperationResult(False, error)
        if not bibliotheque.add_user(
            self._library, values["name"], values["id"]
        ):
            return OperationResult(
                False, "L'utilisateur n'a pas pu être ajouté."
            )
        return OperationResult(True, "Utilisateur ajouté.")

    def update_user(self, old_id, name, new_id):
        values = {"name": name.strip(), "id": new_id.strip()}
        error = self._validation_user(values, ignore_id=old_id)
        if error:
            return OperationResult(False, error)
        if not bibliotheque.update_user(
            self._library, old_id, values["name"], values["id"]
        ):
            return OperationResult(
                False, "L'utilisateur n'a pas pu être modifié."
            )
        return OperationResult(True, "Utilisateur modifié.")

    def remove_user(self, user_id):
        if not bibliotheque.remove_user(self._library, user_id):
            return OperationResult(
                False, "L'utilisateur n'a pas pu être supprimé."
            )
        return OperationResult(True, "Utilisateur supprimé.")

    def save_with_backup(self):
        return bibliotheque.save_with_backup(
            self._file_manager, self._library
        )
