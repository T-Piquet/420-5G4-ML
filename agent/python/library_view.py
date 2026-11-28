from pathlib import Path

import bibliotheque_py as b


class LibraryView:
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.books_file = str(self.data_dir / "books.txt")
        self.users_file = str(self.data_dir / "users.txt")
        self.library = b.Library()
        self.file_manager = b.FileManager(self.books_file, self.users_file)
        self.books = []
        self.users = []

    def _refresh(self):
        self.books = [self._book_to_dict(book) for book in self.library.getAllBooks()]
        self.users = [self._user_to_dict(user) for user in self.library.getAllUsers()]

    @staticmethod
    def _book_to_dict(book):
        borrower = book.getBorrowerId()
        return {
            "titre": book.getTitle(),
            "auteur": book.getAuthor(),
            "isbn": book.getISBN(),
            "disponible": book.getAvailability(),
            "emprunteur": borrower,
            "statut": "Disponible" if book.getAvailability() else f"Emprunté par : {borrower}",
        }

    @staticmethod
    def _user_to_dict(user):
        return {
            "nom": user.getName(),
            "id": user.getUserId(),
            "emprunts": list(user.getBorrowedBooks()),
        }

    @staticmethod
    def _copy_book(book):
        return dict(book)

    @staticmethod
    def _copy_user(user):
        return {"nom": user["nom"], "id": user["id"], "emprunts": list(user["emprunts"])}

    @staticmethod
    def _no_pipe(*values):
        return all("|" not in value for value in values)

    @staticmethod
    def _no_separators(*values):
        return all("|" not in value and "," not in value for value in values)

    def load(self):
        self.library = b.Library()
        try:
            books_ok = self.file_manager.loadBooksFromFile(self.library)
            users_ok = self.file_manager.loadUsersFromFile(self.library)
        except Exception as error:
            return False, f"Erreur pendant le chargement : {error}"
        self._refresh()
        if books_ok and users_ok:
            return True, "Données chargées."
        return False, "Un ou plusieurs fichiers de données sont introuvables."

    def save(self):
        try:
            books_ok = self.file_manager.saveBooksToFile(self.library)
            users_ok = self.file_manager.saveUsersToFile(self.library)
        except Exception as error:
            return False, f"Erreur pendant la sauvegarde : {error}"
        if books_ok and users_ok:
            return True, "Données sauvegardées."
        return False, "La sauvegarde a échoué."

    def get_books(self, available_only=False):
        if available_only:
            return [self._copy_book(book) for book in self.books if book["disponible"]]
        return [self._copy_book(book) for book in self.books]

    def get_users(self):
        return [self._copy_user(user) for user in self.users]

    def get_statistics(self):
        return {
            "total": self.library.getTotalBooks(),
            "disponibles": self.library.getAvailableBookCount(),
            "empruntes": self.library.getCheckedOutBookCount(),
            "utilisateurs": self.library.getUserCount(),
        }

    def find_book(self, isbn):
        for book in self.books:
            if book["isbn"] == isbn:
                return self._copy_book(book)
        return None

    def find_user(self, user_id):
        for user in self.users:
            if user["id"] == user_id:
                return self._copy_user(user)
        return None

    def add_book(self, title, author, isbn):
        if not self._no_pipe(title, author, isbn):
            return False, "Le caractère '|' est interdit."
        if self.find_book(isbn) is not None:
            return False, "Un livre avec cet ISBN existe déjà."
        try:
            self.library.addBook(b.Book(title, author, isbn))
        except Exception as error:
            return False, f"Erreur lors de l'ajout du livre : {error}"
        self._refresh()
        return True, "Livre ajouté."

    def remove_book(self, isbn):
        try:
            removed = self.library.removeBook(isbn)
        except Exception as error:
            return False, f"Erreur lors de la suppression : {error}"
        if not removed:
            return False, "Livre introuvable."
        self._refresh()
        return True, "Livre supprimé."

    def add_user(self, name, user_id):
        if not self._no_separators(name, user_id):
            return False, "Les caractères '|' et ',' sont interdits."
        if self.find_user(user_id) is not None:
            return False, "Un utilisateur avec cet ID existe déjà."
        try:
            self.library.addUser(b.User(name, user_id))
        except Exception as error:
            return False, f"Erreur lors de l'ajout de l'utilisateur : {error}"
        self._refresh()
        return True, "Utilisateur ajouté."

    def check_out(self, isbn, user_id):
        try:
            success = self.library.checkOutBook(isbn, user_id)
        except Exception as error:
            return False, f"Erreur lors de l'emprunt : {error}"
        if not success:
            return False, "Emprunt impossible : vérifiez l'ISBN, l'ID et la disponibilité."
        self._refresh()
        return True, "Livre emprunté."

    def return_book(self, isbn):
        try:
            success = self.library.returnBook(isbn)
        except Exception as error:
            return False, f"Erreur lors du retour : {error}"
        if not success:
            return False, "Retour impossible : vérifiez l'ISBN."
        self._refresh()
        return True, "Livre retourné."

    def create_backup(self):
        books_backup = self.books_file + ".backup"
        users_backup = self.users_file + ".backup"
        if Path(books_backup).exists() or Path(users_backup).exists():
            return False, "Une sauvegarde existe déjà."
        try:
            self.file_manager.createBackup()
        except Exception as error:
            return False, f"Erreur lors de la sauvegarde : {error}"
        return True, "Sauvegarde créée."
