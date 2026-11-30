"""Accès Python au cœur C++ de la bibliothèque (pybind11).

La logique métier reste dans les classes C++ ``Book``, ``User``, ``Library`` et
``FileManager``. Ce service se contente de :

- localiser les fichiers de ``agent/data`` ;
- charger et enregistrer les données ;
- exposer des listes simples à l'interface ;
- valider la saisie et retourner des messages lisibles.
"""

from __future__ import annotations

import sys
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parents[1]
BUILD_DIR = AGENT_DIR / "build"

# Le module compilé n'est pas dans le même dossier que ce fichier.
if str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

try:
    import bibliotheque_cpp
except ImportError as erreur:  # pragma: no cover - dépend de l'environnement
    raise ImportError(
        "Le module bibliotheque_cpp est introuvable.\n"
        "Compilez-le avec :\n"
        "  cmake -S agent -B agent/build\n"
        "  cmake --build agent/build"
    ) from erreur


class BibliothequeService:
    """Petit adaptateur entre l'interface CustomTkinter et le C++."""

    def __init__(self, data_dir: str | Path | None = None):
        self.data_dir = Path(data_dir) if data_dir is not None else AGENT_DIR / "data"
        self.books_file = self.data_dir / "books.txt"
        self.users_file = self.data_dir / "users.txt"
        self.file_manager = bibliotheque_cpp.FileManager(
            str(self.books_file), str(self.users_file)
        )
        self.library = bibliotheque_cpp.Library()
        self.charger()

    # ------------------------------------------------------------------
    # Chargement / sauvegarde
    # ------------------------------------------------------------------
    def charger(self) -> tuple[bool, str]:
        """Recharge les fichiers dans une nouvelle Library.

        ``FileManager::loadLibraryData`` ajoute les éléments à la bibliothèque
        existante. On recrée donc une Library pour éviter les doublons lors
        d'un clic sur « Actualiser ».
        """
        self.library = bibliotheque_cpp.Library()
        try:
            charge = self.file_manager.loadLibraryData(self.library)
        except Exception as erreur:  # garde-fou pybind11
            return False, f"Impossible de charger les données : {erreur}"

        if not charge:
            return False, f"Aucun fichier de données trouvé dans {self.data_dir}."

        return True, (
            f"{self.library.getTotalBooks()} livre(s) et "
            f"{len(self.library.getAllUsers())} utilisateur(s) chargés."
        )

    def _sauvegarder(self, message: str) -> tuple[bool, str]:
        try:
            ok = self.file_manager.saveLibraryData(self.library)
        except Exception as erreur:  # garde-fou pybind11
            return False, f"Erreur lors de l'enregistrement : {erreur}"

        if not ok:
            return False, "Erreur : impossible d'enregistrer les données."
        return True, message

    # ------------------------------------------------------------------
    # Lecture des données pour l'affichage
    # ------------------------------------------------------------------
    def livres(self) -> list[dict[str, object]]:
        resultat = []
        for livre in self.library.getAllBooks():
            resultat.append(
                {
                    "titre": livre.getTitle(),
                    "auteur": livre.getAuthor(),
                    "isbn": livre.getISBN(),
                    "disponible": bool(livre.getAvailability()),
                    "emprunteur": livre.getBorrowerId(),
                }
            )
        return resultat

    def utilisateurs(self) -> list[dict[str, object]]:
        resultat = []
        for utilisateur in self.library.getAllUsers():
            resultat.append(
                {
                    "nom": utilisateur.getName(),
                    "identifiant": utilisateur.getUserId(),
                    "emprunts": int(utilisateur.getNumberOfBorrowedBooks()),
                }
            )
        return resultat

    def livres_disponibles(self) -> list[dict[str, object]]:
        return [livre for livre in self.livres() if livre["disponible"]]

    def livres_empruntes(self) -> list[dict[str, object]]:
        return [livre for livre in self.livres() if not livre["disponible"]]

    def statistiques(self) -> dict[str, int]:
        return {
            "total_livres": int(self.library.getTotalBooks()),
            "disponibles": int(self.library.getAvailableBookCount()),
            "empruntes": int(self.library.getCheckedOutBookCount()),
            "utilisateurs": len(self.library.getAllUsers()),
        }

    # ------------------------------------------------------------------
    # Validation simple des champs
    # ------------------------------------------------------------------
    @staticmethod
    def _nettoyer(valeur: str | None) -> str:
        return (valeur or "").strip()

    @classmethod
    def _valider_texte(cls, valeur: str | None, libelle: str) -> tuple[str | None, str | None]:
        texte = cls._nettoyer(valeur)
        if not texte:
            return None, f"Le champ « {libelle} » est obligatoire."
        if "|" in texte:
            return None, f"Le champ « {libelle} » ne peut pas contenir le caractère « | »."
        return texte, None

    @classmethod
    def _valider_isbn(cls, isbn: str | None) -> tuple[str | None, str | None]:
        texte, erreur = cls._valider_texte(isbn, "ISBN")
        if erreur:
            return None, erreur
        if "," in texte:
            return None, "L'ISBN ne peut pas contenir de virgule."
        if len(texte) not in (10, 13) or not texte.isdigit():
            return None, "L'ISBN doit contenir 10 ou 13 chiffres, sans espace ni tiret."
        return texte, None

    @classmethod
    def _valider_identifiant(cls, identifiant: str | None) -> tuple[str | None, str | None]:
        texte, erreur = cls._valider_texte(identifiant, "identifiant")
        if erreur:
            return None, erreur
        if "," in texte:
            return None, "L'identifiant ne peut pas contenir de virgule."
        return texte, None

    # ------------------------------------------------------------------
    # Livres
    # ------------------------------------------------------------------
    def ajouter_livre(self, titre: str, auteur: str, isbn: str) -> tuple[bool, str]:
        titre, erreur = self._valider_texte(titre, "titre")
        if erreur:
            return False, erreur
        auteur, erreur = self._valider_texte(auteur, "auteur")
        if erreur:
            return False, erreur
        isbn, erreur = self._valider_isbn(isbn)
        if erreur:
            return False, erreur

        if self.library.findBookByISBN(isbn) is not None:
            return False, f"Un livre avec l'ISBN {isbn} existe déjà."

        self.library.addBook(bibliotheque_cpp.Book(titre, auteur, isbn))
        return self._sauvegarder(f"Livre « {titre} » ajouté.")

    def modifier_livre(self, isbn: str, titre: str, auteur: str) -> tuple[bool, str]:
        livre = self.library.findBookByISBN(isbn)
        if livre is None:
            return False, "Livre introuvable. Actualisez l'affichage."

        titre, erreur = self._valider_texte(titre, "titre")
        if erreur:
            return False, erreur
        auteur, erreur = self._valider_texte(auteur, "auteur")
        if erreur:
            return False, erreur

        livre.setTitle(titre)
        livre.setAuthor(auteur)
        return self._sauvegarder("Livre modifié.")

    def supprimer_livre(self, isbn: str) -> tuple[bool, str]:
        livre = self.library.findBookByISBN(isbn)
        if livre is None:
            return False, "Livre introuvable. Actualisez l'affichage."

        if not livre.getAvailability():
            emprunteur = livre.getBorrowerId() or "un utilisateur"
            return False, (
                f"Impossible de supprimer ce livre : il est emprunté par {emprunteur}."
            )

        if not self.library.removeBook(isbn):
            return False, "Impossible de supprimer ce livre."
        return self._sauvegarder("Livre supprimé.")

    # ------------------------------------------------------------------
    # Utilisateurs
    # ------------------------------------------------------------------
    def ajouter_utilisateur(self, nom: str, identifiant: str) -> tuple[bool, str]:
        nom, erreur = self._valider_texte(nom, "nom")
        if erreur:
            return False, erreur
        identifiant, erreur = self._valider_identifiant(identifiant)
        if erreur:
            return False, erreur

        if self.library.findUserById(identifiant) is not None:
            return False, f"Un utilisateur avec l'identifiant {identifiant} existe déjà."

        self.library.addUser(bibliotheque_cpp.User(nom, identifiant))
        return self._sauvegarder(f"Utilisateur « {nom} » ajouté.")

    def modifier_utilisateur(self, identifiant: str, nom: str) -> tuple[bool, str]:
        utilisateur = self.library.findUserById(identifiant)
        if utilisateur is None:
            return False, "Utilisateur introuvable. Actualisez l'affichage."

        nom, erreur = self._valider_texte(nom, "nom")
        if erreur:
            return False, erreur

        utilisateur.setName(nom)
        return self._sauvegarder("Utilisateur modifié.")

    def supprimer_utilisateur(self, identifiant: str) -> tuple[bool, str]:
        utilisateur = self.library.findUserById(identifiant)
        if utilisateur is None:
            return False, "Utilisateur introuvable. Actualisez l'affichage."

        if utilisateur.getNumberOfBorrowedBooks() > 0:
            return False, (
                "Impossible de supprimer cet utilisateur : "
                "il a encore des emprunts en cours."
            )

        if not self.library.removeUser(identifiant):
            return False, "Impossible de supprimer cet utilisateur."
        return self._sauvegarder("Utilisateur supprimé.")

    # ------------------------------------------------------------------
    # Emprunts et retours
    # ------------------------------------------------------------------
    def emprunter(self, isbn: str, identifiant: str) -> tuple[bool, str]:
        isbn, erreur = self._valider_isbn(isbn)
        if erreur:
            return False, erreur
        identifiant, erreur = self._valider_identifiant(identifiant)
        if erreur:
            return False, erreur

        livre = self.library.findBookByISBN(isbn)
        if livre is None:
            return False, "Livre introuvable. Actualisez l'affichage."
        utilisateur = self.library.findUserById(identifiant)
        if utilisateur is None:
            return False, "Utilisateur introuvable. Actualisez l'affichage."

        if not livre.getAvailability():
            return False, f"Le livre « {livre.getTitle()} » n'est pas disponible."

        if not self.library.checkOutBook(isbn, identifiant):
            return False, "L'emprunt a échoué. Vérifiez le livre et l'utilisateur."

        return self._sauvegarder(
            f"Livre « {livre.getTitle()} » emprunté par {utilisateur.getName()}."
        )

    def retourner(self, isbn: str) -> tuple[bool, str]:
        isbn, erreur = self._valider_isbn(isbn)
        if erreur:
            return False, erreur

        livre = self.library.findBookByISBN(isbn)
        if livre is None:
            return False, "Livre introuvable. Actualisez l'affichage."
        if livre.getAvailability():
            return False, "Ce livre n'est pas emprunté."

        if not self.library.returnBook(isbn):
            return False, "Le retour a échoué."

        return self._sauvegarder(f"Livre « {livre.getTitle()} » retourné.")
