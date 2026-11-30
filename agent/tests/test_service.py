"""Test console du service Python utilise par l'interface graphique.

Lancement depuis la racine du dépôt, après compilation du module C++ :

    python3 agent/tests/test_service.py
"""

import shutil
import sys
import tempfile
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AGENT_DIR / "interface"))

from service import BibliothequeService  # noqa: E402


def main():
    # On travaille dans un dossier temporaire pour ne pas abîmer agent/data/.
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp)
        shutil.copy(AGENT_DIR / "data" / "books.txt", data_dir / "books.txt")
        shutil.copy(AGENT_DIR / "data" / "users.txt", data_dir / "users.txt")

        service = BibliothequeService(data_dir)

        # 1. Chargement et rechargement sans doublons.
        stats = service.statistiques()
        assert stats == {
            "total_livres": 41,
            "disponibles": 27,
            "empruntes": 14,
            "utilisateurs": 25,
        }, stats
        ok, message = service.charger()
        assert ok, message
        assert service.statistiques()["total_livres"] == 41
        print("Chargement / rechargement OK")

        # 2. Validation des livres.
        assert service.ajouter_livre("", "Auteur", "1234567890123")[0] is False
        assert service.ajouter_livre("Titre", "", "1234567890123")[0] is False
        assert service.ajouter_livre("Titre", "Auteur", "")[0] is False
        assert service.ajouter_livre("Titre", "Auteur", "abc")[0] is False
        assert service.ajouter_livre("Titre", "Auteur", "9782070612758")[0] is False
        print("Validation des livres OK")

        # 3. Ajout, modification, suppression d'un livre.
        ok, message = service.ajouter_livre(
            "Titre de test", "Auteure de test", "0000000000000"
        )
        assert ok, message
        assert service.statistiques()["total_livres"] == 42

        ok, message = service.modifier_livre(
            "0000000000000", "Titre modifié", "Auteure modifiée"
        )
        assert ok, message
        livre = service.library.findBookByISBN("0000000000000")
        assert livre.getTitle() == "Titre modifié"
        assert livre.getAuthor() == "Auteure modifiée"

        # La modification est bien enregistrée sur le disque.
        rechargement = BibliothequeService(data_dir)
        assert rechargement.library.findBookByISBN("0000000000000") is not None

        ok, message = service.supprimer_livre("0000000000000")
        assert ok, message
        assert service.statistiques()["total_livres"] == 41
        print("Ajout / modification / suppression d'un livre OK")

        # 4. Un livre emprunté ne peut pas être supprimé.
        ok, message = service.supprimer_livre("9782253096337")
        assert ok is False
        assert "emprunté" in message
        print("Blocage de suppression d'un livre emprunté OK")

        # 5. Validation et gestion des utilisateurs.
        assert service.ajouter_utilisateur("", "USR999")[0] is False
        assert service.ajouter_utilisateur("Test", "")[0] is False
        assert service.ajouter_utilisateur("Test", "USR001")[0] is False

        ok, message = service.ajouter_utilisateur("Utilisateur test", "USR999")
        assert ok, message
        assert service.library.findUserById("USR999") is not None

        ok, message = service.modifier_utilisateur("USR999", "Utilisateur modifié")
        assert ok, message
        assert service.library.findUserById("USR999").getName() == "Utilisateur modifié"

        # Un utilisateur qui a encore des emprunts ne peut pas être supprimé.
        ok, message = service.supprimer_utilisateur("USR001")
        assert ok is False
        assert "emprunts" in message

        ok, message = service.supprimer_utilisateur("USR999")
        assert ok, message
        assert service.library.findUserById("USR999") is None
        print("Ajout / modification / suppression d'un utilisateur OK")

        # 6. Emprunt et retour.
        ok, message = service.emprunter("9782070612758", "USR015")
        assert ok, message
        livre = service.library.findBookByISBN("9782070612758")
        assert livre.getAvailability() is False
        assert livre.getBorrowerId() == "USR015"
        assert service.library.findUserById("USR015").getNumberOfBorrowedBooks() == 1

        # Un livre déjà emprunté ne peut pas être emprunté une deuxième fois.
        ok, message = service.emprunter("9782070612758", "USR016")
        assert ok is False
        assert "disponible" in message

        ok, message = service.retourner("9782070612758")
        assert ok, message
        assert service.library.findBookByISBN("9782070612758").getAvailability() is True
        assert service.library.findUserById("USR015").getNumberOfBorrowedBooks() == 0

        # Un livre disponible ne peut pas être retourné.
        ok, message = service.retourner("9782070612758")
        assert ok is False
        print("Emprunt / retour OK")

    print("Tous les tests du service sont passés.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
