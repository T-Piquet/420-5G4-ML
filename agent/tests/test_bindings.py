"""Test console des bindings pybind11 (sans pytest).

Lancement depuis la racine du depot :
    PYTHONPATH=agent/build python3 agent/tests/test_bindings.py
"""

import shutil
import sys
import tempfile
from pathlib import Path

import bibliotheque_cpp

AGENT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = AGENT_DIR / "data"


def main():
    # On travaille dans un dossier temporaire pour ne pas abimer agent/data/.
    with tempfile.TemporaryDirectory() as tmp:
        books_file = Path(tmp) / "books.txt"
        users_file = Path(tmp) / "users.txt"
        shutil.copy(DATA_DIR / "books.txt", books_file)
        shutil.copy(DATA_DIR / "users.txt", users_file)

        fichier = bibliotheque_cpp.FileManager(str(books_file), str(users_file))
        bibliotheque = bibliotheque_cpp.Library()

        # 1. Chargement des donnees existantes.
        assert fichier.loadLibraryData(bibliotheque) is True
        nombre_livres = bibliotheque.getTotalBooks()
        nombre_utilisateurs = len(bibliotheque.getAllUsers())
        assert nombre_livres == 41, nombre_livres
        assert nombre_utilisateurs == 25, nombre_utilisateurs
        assert bibliotheque.getCheckedOutBookCount() == 14
        print(f"Chargement OK : {nombre_livres} livres, {nombre_utilisateurs} utilisateurs")

        # 2. Recherche par ISBN et lecture d'un livre.
        livre = bibliotheque.findBookByISBN("9782253096337")
        assert livre is not None
        assert livre.getTitle() == "Les Misérables"
        assert livre.getAvailability() is False
        assert livre.getBorrowerId() == "USR001"
        assert bibliotheque.findBookByISBN("inconnu") is None
        print("Recherche par ISBN OK")

        # 3. Ajout puis suppression d'un livre.
        nouveau = bibliotheque_cpp.Book("Titre test", "Auteur test", "0000000000000")
        bibliotheque.addBook(nouveau)
        assert bibliotheque.getTotalBooks() == nombre_livres + 1

        ajoute = bibliotheque.findBookByISBN("0000000000000")
        assert ajoute is not None
        ajoute.setTitle("Titre modifie")
        assert bibliotheque.findBookByISBN("0000000000000").getTitle() == "Titre modifie"

        assert bibliotheque.removeBook("0000000000000") is True
        assert bibliotheque.removeBook("0000000000000") is False
        assert bibliotheque.getTotalBooks() == nombre_livres
        print("Ajout / modification / suppression d'un livre OK")

        # 4. Emprunt et retour.
        assert bibliotheque.checkOutBook("9782070612758", "USR015") is True
        assert bibliotheque.findBookByISBN("9782070612758").getBorrowerId() == "USR015"
        assert bibliotheque.returnBook("9782070612758") is True
        assert bibliotheque.findBookByISBN("9782070612758").getAvailability() is True
        print("Emprunt / retour OK")

        # 5. Ajout puis suppression d'un utilisateur (removeUser).
        nouvel_utilisateur = bibliotheque_cpp.User("Utilisateur test", "USR999")
        bibliotheque.addUser(nouvel_utilisateur)
        assert bibliotheque.findUserById("USR999") is not None
        assert bibliotheque.removeUser("USR999") is True
        assert bibliotheque.removeUser("USR999") is False
        assert bibliotheque.findUserById("USR999") is None
        assert len(bibliotheque.getAllUsers()) == nombre_utilisateurs
        print("Ajout / suppression d'un utilisateur OK")

        # 6. Sauvegarde puis rechargement dans une nouvelle Library.
        assert fichier.saveLibraryData(bibliotheque) is True

        rechargee = bibliotheque_cpp.Library()
        assert fichier.loadLibraryData(rechargee) is True
        assert rechargee.getTotalBooks() == nombre_livres
        assert len(rechargee.getAllUsers()) == nombre_utilisateurs
        assert rechargee.findBookByISBN("9782253096337").getTitle() == "Les Misérables"
        print("Sauvegarde / rechargement OK")

    print("Tous les tests des bindings sont passes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
