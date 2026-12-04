#!/usr/bin/env python3
"""Interface graphique simple pour le Système de Gestion de Bibliothèque Personnelle."""

import argparse
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BUILD_DIR = ROOT_DIR / "build"
if BUILD_DIR.is_dir() and str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

try:
    import bibliotheque_py as bp
except ImportError as exc:
    print(
        "Erreur : impossible d'importer 'bibliotheque_py'.\n"
        "Compilez d'abord le module C++ avec :\n"
        "  cmake -B build && cmake --build build\n"
        f"Détail : {exc}",
        file=sys.stderr,
    )
    sys.exit(1)

# Par défaut, utiliser X11 (xcb) plutôt que Wayland sauf si QT_QPA_PLATFORM est déjà défini
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)


class AddBookDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ajouter un Livre")
        self.setMinimumWidth(360)

        layout = QFormLayout(self)
        self.title_edit = QLineEdit()
        self.author_edit = QLineEdit()
        self.isbn_edit = QLineEdit()

        layout.addRow("Titre :", self.title_edit)
        layout.addRow("Auteur :", self.author_edit)
        layout.addRow("ISBN :", self.isbn_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def values(self):
        return (
            self.title_edit.text().strip(),
            self.author_edit.text().strip(),
            self.isbn_edit.text().strip(),
        )


class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ajouter un Utilisateur")
        self.setMinimumWidth(340)

        layout = QFormLayout(self)
        self.name_edit = QLineEdit()
        self.user_id_edit = QLineEdit()

        layout.addRow("Nom :", self.name_edit)
        layout.addRow("ID utilisateur :", self.user_id_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def values(self):
        return (
            self.name_edit.text().strip(),
            self.user_id_edit.text().strip(),
        )


class CheckOutDialog(QDialog):
    def __init__(self, isbn: str, users, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Emprunter un Livre")
        self.setMinimumWidth(360)

        layout = QFormLayout(self)
        self.isbn_edit = QLineEdit(isbn)
        self.user_combo = QComboBox()
        self.user_combo.setEditable(True)
        for user in users:
            self.user_combo.addItem(f"{user.user_id} - {user.name}", user.user_id)

        layout.addRow("ISBN :", self.isbn_edit)
        layout.addRow("ID utilisateur :", self.user_combo)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def values(self):
        isbn = self.isbn_edit.text().strip()
        current_text = self.user_combo.currentText().strip()
        idx = self.user_combo.findText(current_text)
        if idx >= 0 and self.user_combo.itemData(idx):
            user_id = self.user_combo.itemData(idx)
        else:
            user_id = current_text.split(" - ", 1)[0].strip()
        return isbn, user_id


class LibraryMainWindow(QMainWindow):
    def __init__(self, data_dir: Path | None = None):
        super().__init__()
        self.setWindowTitle("Système de Gestion de Bibliothèque Personnelle")
        self.resize(940, 620)

        self.library = bp.Library()
        self.file_manager: bp.FileManager | None = None
        self.data_dir: Path | None = None

        self._build_ui()

        if data_dir is not None:
            self.load_from_directory(data_dir)
        else:
            self.refresh_all()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Data directory & persistence bar
        data_box = QGroupBox("Données & Fichiers")
        data_layout = QHBoxLayout(data_box)
        self.data_dir_label = QLabel("Aucun répertoire sélectionné")
        self.data_dir_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        btn_choose_dir = QPushButton("Choisir dossier...")
        btn_choose_dir.clicked.connect(self.on_choose_directory)

        btn_save = QPushButton("Sauvegarder")
        btn_save.clicked.connect(self.on_save_data)

        btn_backup = QPushButton("Créer une sauvegarde")
        btn_backup.clicked.connect(self.on_create_backup)

        data_layout.addWidget(QLabel("Répertoire :"))
        data_layout.addWidget(self.data_dir_label, 1)
        data_layout.addWidget(btn_choose_dir)
        data_layout.addWidget(btn_save)
        data_layout.addWidget(btn_backup)
        main_layout.addWidget(data_box)

        # Statistics bar (CLI option 11)
        stats_box = QGroupBox("Statistiques de la Bibliothèque")
        stats_layout = QHBoxLayout(stats_box)
        self.stat_total_label = QLabel("Total des livres : 0")
        self.stat_avail_label = QLabel("Disponibles : 0")
        self.stat_borrowed_label = QLabel("Empruntés : 0")
        self.stat_users_label = QLabel("Utilisateurs : 0")
        for lbl in (
            self.stat_total_label,
            self.stat_avail_label,
            self.stat_borrowed_label,
            self.stat_users_label,
        ):
            stats_layout.addWidget(lbl)
        main_layout.addWidget(stats_box)

        # Main tabs
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_books_tab(), "Livres")
        self.tabs.addTab(self._build_users_tab(), "Utilisateurs")
        main_layout.addWidget(self.tabs, 1)

        self.statusBar().showMessage("Prêt")

    def _build_books_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Search & filter controls (CLI options 3, 4, 5, 6)
        filter_layout = QHBoxLayout()
        self.search_mode = QComboBox()
        self.search_mode.addItems(["Titre", "Auteur"])
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher des livres...")
        self.search_input.returnPressed.connect(self.refresh_books_table)

        btn_search = QPushButton("Rechercher")
        btn_search.clicked.connect(self.refresh_books_table)

        self.only_available_cb = QCheckBox("Disponibles seulement")
        self.only_available_cb.toggled.connect(self.refresh_books_table)

        btn_reset = QPushButton("Tout afficher")
        btn_reset.clicked.connect(self.on_reset_book_filters)

        filter_layout.addWidget(QLabel("Rechercher par :"))
        filter_layout.addWidget(self.search_mode)
        filter_layout.addWidget(self.search_input, 1)
        filter_layout.addWidget(btn_search)
        filter_layout.addWidget(self.only_available_cb)
        filter_layout.addWidget(btn_reset)
        layout.addLayout(filter_layout)

        # Books table
        self.books_table = QTableWidget(0, 4)
        self.books_table.setHorizontalHeaderLabels(
            ["Titre", "Auteur", "ISBN", "Statut"]
        )
        self.books_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.books_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.books_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.books_table.setAlternatingRowColors(True)
        header = self.books_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.books_table, 1)

        # Book actions (CLI options 1, 2, 9, 10)
        actions_layout = QHBoxLayout()
        btn_add_book = QPushButton("Ajouter un livre")
        btn_add_book.clicked.connect(self.on_add_book)

        btn_remove_book = QPushButton("Supprimer le livre")
        btn_remove_book.clicked.connect(self.on_remove_book)

        btn_checkout = QPushButton("Emprunter")
        btn_checkout.clicked.connect(self.on_checkout_book)

        btn_return = QPushButton("Retourner")
        btn_return.clicked.connect(self.on_return_book)

        actions_layout.addWidget(btn_add_book)
        actions_layout.addWidget(btn_remove_book)
        actions_layout.addStretch()
        actions_layout.addWidget(btn_checkout)
        actions_layout.addWidget(btn_return)
        layout.addLayout(actions_layout)

        return widget

    def _build_users_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Users table (CLI option 8)
        self.users_table = QTableWidget(0, 4)
        self.users_table.setHorizontalHeaderLabels(
            ["ID", "Nom", "Livres empruntés", "ISBNs"]
        )
        self.users_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.users_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.users_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.users_table.setAlternatingRowColors(True)
        header = self.users_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.users_table, 1)

        # User actions (CLI option 7)
        actions_layout = QHBoxLayout()
        btn_add_user = QPushButton("Ajouter un utilisateur")
        btn_add_user.clicked.connect(self.on_add_user)
        actions_layout.addWidget(btn_add_user)
        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        return widget

    def load_from_directory(self, directory: Path):
        if not directory.is_dir():
            QMessageBox.warning(
                self,
                "Répertoire invalide",
                f"Le répertoire '{directory}' n'existe pas.",
            )
            return

        self.data_dir = directory
        books_file = str(directory / "books.txt")
        users_file = str(directory / "users.txt")
        self.library = bp.Library()
        self.file_manager = bp.FileManager(books_file, users_file)
        loaded = self.file_manager.load_library_data(self.library)
        self.data_dir_label.setText(str(directory))
        self.refresh_all()
        if loaded:
            self.statusBar().showMessage(f"Données chargées depuis {directory}")
        else:
            self.statusBar().showMessage(
                f"Aucune donnée existante trouvée dans {directory} (bibliothèque vide)"
            )

    def refresh_all(self):
        self.refresh_stats()
        self.refresh_books_table()
        self.refresh_users_table()

    def refresh_stats(self):
        self.stat_total_label.setText(
            f"Total des livres : {self.library.get_total_books()}"
        )
        self.stat_avail_label.setText(
            f"Disponibles : {self.library.get_available_book_count()}"
        )
        self.stat_borrowed_label.setText(
            f"Empruntés : {self.library.get_checked_out_book_count()}"
        )
        self.stat_users_label.setText(
            f"Utilisateurs : {len(self.library.get_all_users())}"
        )

    def refresh_books_table(self):
        query = self.search_input.text().strip()
        only_available = self.only_available_cb.isChecked()

        if query:
            if self.search_mode.currentText() == "Titre":
                books = self.library.search_books_by_title(query)
            else:
                books = self.library.search_books_by_author(query)
            if only_available:
                books = [b for b in books if b.is_available]
        elif only_available:
            books = self.library.get_available_books()
        else:
            books = self.library.get_all_books()

        self.books_table.setRowCount(len(books))
        for row, book in enumerate(books):
            status = (
                "Disponible"
                if book.is_available
                else f"Emprunté par : {book.borrower_id}"
            )
            self.books_table.setItem(row, 0, QTableWidgetItem(book.title))
            self.books_table.setItem(row, 1, QTableWidgetItem(book.author))
            self.books_table.setItem(row, 2, QTableWidgetItem(book.isbn))
            self.books_table.setItem(row, 3, QTableWidgetItem(status))

    def refresh_users_table(self):
        users = self.library.get_all_users()
        self.users_table.setRowCount(len(users))
        for row, user in enumerate(users):
            borrowed = user.borrowed_books
            self.users_table.setItem(row, 0, QTableWidgetItem(user.user_id))
            self.users_table.setItem(row, 1, QTableWidgetItem(user.name))
            self.users_table.setItem(row, 2, QTableWidgetItem(str(len(borrowed))))
            self.users_table.setItem(row, 3, QTableWidgetItem(", ".join(borrowed)))

    def _selected_book_isbn(self) -> str:
        row = self.books_table.currentRow()
        if row < 0:
            return ""
        item = self.books_table.item(row, 2)
        return item.text() if item else ""

    def on_reset_book_filters(self):
        self.search_input.clear()
        self.only_available_cb.setChecked(False)
        self.refresh_books_table()

    def on_choose_directory(self):
        start_dir = str(self.data_dir or ROOT_DIR)
        selected = QFileDialog.getExistingDirectory(
            self, "Choisir le répertoire de données", start_dir
        )
        if selected:
            self.load_from_directory(Path(selected))

    def on_add_book(self):
        dialog = AddBookDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        title, author, isbn = dialog.values()
        if not title or not author or not isbn:
            QMessageBox.warning(
                self, "Champs requis", "Veuillez remplir le titre, l'auteur et l'ISBN."
            )
            return
        if self.library.find_book_by_isbn(isbn) is not None:
            QMessageBox.warning(
                self, "Doublon", f"Un livre avec l'ISBN {isbn} existe déjà."
            )
            return

        self.library.add_book(bp.Book(title, author, isbn))
        self.refresh_all()
        self.statusBar().showMessage("Livre ajouté avec succès !")

    def on_remove_book(self):
        isbn = self._selected_book_isbn()
        if not isbn:
            QMessageBox.information(
                self,
                "Sélection requise",
                "Sélectionnez un livre dans le tableau pour le supprimer.",
            )
            return

        reply = QMessageBox.question(
            self,
            "Confirmer la suppression",
            f"Supprimer le livre avec l'ISBN {isbn} ?",
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        if self.library.remove_book(isbn):
            self.refresh_all()
            self.statusBar().showMessage("Livre supprimé avec succès !")
        else:
            QMessageBox.warning(self, "Erreur", "Livre non trouvé.")

    def on_checkout_book(self):
        isbn = self._selected_book_isbn()
        dialog = CheckOutDialog(isbn, self.library.get_all_users(), self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        isbn_val, user_id = dialog.values()
        if not isbn_val or not user_id:
            QMessageBox.warning(
                self, "Champs requis", "Veuillez entrer l'ISBN et l'ID utilisateur."
            )
            return

        if self.library.check_out_book(isbn_val, user_id):
            self.refresh_all()
            self.statusBar().showMessage("Livre emprunté avec succès !")
        else:
            QMessageBox.warning(
                self,
                "Erreur d'emprunt",
                "Impossible d'emprunter le livre. Vérifiez l'ISBN, l'ID utilisateur et la disponibilité.",
            )

    def on_return_book(self):
        isbn = self._selected_book_isbn()
        if not isbn:
            QMessageBox.information(
                self,
                "Sélection requise",
                "Sélectionnez un livre emprunté dans le tableau pour le retourner.",
            )
            return

        if self.library.return_book(isbn):
            self.refresh_all()
            self.statusBar().showMessage("Livre retourné avec succès !")
        else:
            QMessageBox.warning(
                self,
                "Erreur de retour",
                "Impossible de retourner le livre. Vérifiez qu'il est bien emprunté.",
            )

    def on_add_user(self):
        dialog = AddUserDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        name, user_id = dialog.values()
        if not name or not user_id:
            QMessageBox.warning(
                self, "Champs requis", "Veuillez remplir le nom et l'ID utilisateur."
            )
            return
        if self.library.find_user_by_id(user_id) is not None:
            QMessageBox.warning(
                self,
                "Doublon",
                f"Un utilisateur avec l'ID {user_id} existe déjà.",
            )
            return

        self.library.add_user(bp.User(name, user_id))
        self.refresh_all()
        self.statusBar().showMessage("Utilisateur ajouté avec succès !")

    def on_save_data(self):
        if self.file_manager is None:
            QMessageBox.information(
                self,
                "Répertoire requis",
                "Choisissez d'abord un répertoire de données avant de sauvegarder.",
            )
            return
        if self.file_manager.save_library_data(self.library):
            self.statusBar().showMessage(
                "Données de la bibliothèque sauvegardées avec succès !"
            )
        else:
            QMessageBox.warning(
                self,
                "Erreur",
                "Erreur lors de la sauvegarde des données de la bibliothèque.",
            )

    def on_create_backup(self):
        if self.file_manager is None:
            QMessageBox.information(
                self,
                "Répertoire requis",
                "Choisissez d'abord un répertoire de données avant de créer une sauvegarde.",
            )
            return
        try:
            self.file_manager.create_backup()
            self.statusBar().showMessage("Fichiers de sauvegarde créés.")
        except Exception as exc:
            QMessageBox.warning(
                self,
                "Erreur de sauvegarde",
                f"Impossible de créer la sauvegarde : {exc}",
            )

    def closeEvent(self, event):
        if self.file_manager is not None:
            self.file_manager.save_library_data(self.library)
        super().closeEvent(event)


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Interface graphique de gestion de bibliothèque personnelle"
    )
    parser.add_argument(
        "-d",
        "--data-dir",
        type=Path,
        default=None,
        help="Répertoire contenant books.txt et users.txt",
    )
    return parser.parse_known_args(argv)


def main():
    args, qt_args = parse_args(sys.argv[1:])
    data_dir = args.data_dir
    if data_dir is None and (ROOT_DIR / "data").is_dir():
        data_dir = ROOT_DIR / "data"

    app = QApplication([sys.argv[0], *qt_args])
    window = LibraryMainWindow(data_dir=data_dir)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
