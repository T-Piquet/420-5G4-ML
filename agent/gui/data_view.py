"""Vue « Données » : import/export CSV (filedialog) et création d'une sauvegarde."""

from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from gui import dialogs

# Polices.
TAILLE_TITRE = 16
TAILLE_POLICE = 15

# Espacement (px).
PAD = 16
BTN_HEIGHT = 44
BTN_WIDTH = 230

# Filtres pour les boîtes de dialogue de fichiers.
FILTRES_CSV = (("Fichiers CSV", "*.csv"), ("Tous les fichiers", "*.*"))


class DataView(ctk.CTkFrame):
    """Import CSV (FileManager.import*CSV), export CSV (FileManager.save*ToCSV), sauvegarde (FileManager.createBackup)."""

    def __init__(self, master, service):
        super().__init__(master, fg_color="transparent")
        self.service = service

        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self, text="Données", anchor="w",
            font=ctk.CTkFont(size=TAILLE_TITRE * 2, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=PAD, pady=(PAD, 0))
        ctk.CTkLabel(
            self, text="Importer, exporter et sauvegarder les données de la bibliothèque.",
            anchor="w", font=ctk.CTkFont(size=TAILLE_POLICE),
            text_color=("gray30", "gray70"),
        ).grid(row=1, column=0, sticky="w", padx=PAD, pady=(2, PAD))

        carte = self._build_card(
            2, "Importer un CSV",
            "Ajoute les livres ou les utilisateurs d'un fichier CSV à la bibliothèque. "
            "L'import est annulé au premier conflit (aucune ligne n'est ajoutée).")
        self._add_button(carte, "Importer livres", self._on_import_books)
        self._add_button(carte, "Importer utilisateurs", self._on_import_users)

        carte = self._build_card(
            3, "Exporter en CSV",
            "Écrit un fichier CSV daté dans le dossier choisi.")
        self._add_button(carte, "Exporter livres", self._on_export_books)
        self._add_button(carte, "Exporter utilisateurs", self._on_export_users)

        carte = self._build_card(
            4, "Sauvegarde",
            "Crée une copie datée de books.txt et users.txt (fichiers .backup) dans le "
            "dossier de données. Les sauvegardes précédentes sont conservées.")
        self._add_button(carte, "Créer une sauvegarde", self._on_backup)

    # --- Construction de l'interface ---

    def _build_card(self, row, titre, description):
        """Carte titrée avec une description ; les boutons vont sur la ligne 2 de la carte."""
        carte = ctk.CTkFrame(self, corner_radius=12, border_width=1)
        carte.grid(row=row, column=0, sticky="ew", padx=PAD, pady=(0, PAD))

        ctk.CTkLabel(
            carte, text=titre, anchor="w",
            font=ctk.CTkFont(size=TAILLE_TITRE + 2, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=PAD + 4, pady=(PAD, 2))
        ctk.CTkLabel(
            carte, text=description, anchor="w", justify="left", wraplength=720,
            font=ctk.CTkFont(size=TAILLE_POLICE - 1),
            text_color=("gray30", "gray70"),
        ).grid(row=1, column=0, sticky="w", padx=PAD + 4, pady=(0, 12))
        carte.boutons = ctk.CTkFrame(carte, fg_color="transparent")
        carte.boutons.grid(row=2, column=0, sticky="w", padx=PAD + 4, pady=(0, PAD + 2))
        return carte

    def _add_button(self, carte, texte, commande):
        """Bouton de largeur fixe, placé à la suite des autres dans la carte."""
        ctk.CTkButton(
            carte.boutons, text=texte, width=BTN_WIDTH, height=BTN_HEIGHT,
            font=ctk.CTkFont(size=TAILLE_POLICE, weight="bold"), command=commande,
        ).pack(side="left", padx=(0, 12))

    # --- Actions : import CSV ---

    def _on_import_books(self):
        """Choisit un CSV de livres (filedialog) et appelle FileManager.importBooksCSV."""
        chemin = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Importer des livres (CSV)",
            filetypes=FILTRES_CSV,
        )
        if not chemin:
            return

        nombre = self.service.import_books(chemin)
        if nombre > 0:
            dialogs.show_success(
                "Import réussi",
                f"{nombre} livre(s) importé(s).",
                parent=self.winfo_toplevel(),
            )
        else:
            message = self.service.last_error() or (
                "Aucun livre importé : fichier illisible ou conflit détecté."
            )
            dialogs.show_failure("Import échoué", message, parent=self.winfo_toplevel())

    def _on_import_users(self):
        """Choisit un CSV d'utilisateurs (filedialog) et appelle FileManager.importUsersCSV."""
        chemin = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Importer des utilisateurs (CSV)",
            filetypes=FILTRES_CSV,
        )
        if not chemin:
            return

        nombre = self.service.import_users(chemin)
        if nombre > 0:
            dialogs.show_success(
                "Import réussi",
                f"{nombre} utilisateur(s) importé(s).",
                parent=self.winfo_toplevel(),
            )
        else:
            message = self.service.last_error() or (
                "Aucun utilisateur importé : fichier illisible ou conflit détecté."
            )
            dialogs.show_failure("Import échoué", message, parent=self.winfo_toplevel())

    # --- Actions : export CSV ---

    def _on_export_books(self):
        """Choisit un dossier (filedialog) et appelle FileManager.saveBooksToCSV."""
        dossier = filedialog.askdirectory(
            parent=self.winfo_toplevel(),
            title="Choisir le dossier d'export des livres",
        )
        if not dossier:
            return

        if self.service.export_books(dossier):
            dialogs.show_success(
                "Export réussi",
                "Les livres ont été exportés en CSV.",
                parent=self.winfo_toplevel(),
            )
        else:
            dialogs.show_failure(
                "Export échoué",
                "Les livres n'ont pas pu être exportés en CSV.",
                parent=self.winfo_toplevel(),
            )

    def _on_export_users(self):
        """Choisit un dossier (filedialog) et appelle FileManager.saveUsersToCSV."""
        dossier = filedialog.askdirectory(
            parent=self.winfo_toplevel(),
            title="Choisir le dossier d'export des utilisateurs",
        )
        if not dossier:
            return

        if self.service.export_users(dossier):
            dialogs.show_success(
                "Export réussi",
                "Les utilisateurs ont été exportés en CSV.",
                parent=self.winfo_toplevel(),
            )
        else:
            dialogs.show_failure(
                "Export échoué",
                "Les utilisateurs n'ont pas pu être exportés en CSV.",
                parent=self.winfo_toplevel(),
            )

    # --- Actions : sauvegarde ---

    def _on_backup(self):
        """Crée une copie datée des données (FileManager.createBackup)."""
        backups = self.service.backup()
        if backups:
            noms = ", ".join(Path(chemin).name for chemin in backups)
            dialogs.show_success(
                "Sauvegarde",
                f"Copie de sauvegarde créée : {noms}.",
                parent=self.winfo_toplevel(),
            )
        else:
            dialogs.show_failure(
                "Sauvegarde échouée",
                "La copie de sauvegarde n'a pas pu être créée.",
                parent=self.winfo_toplevel(),
            )
