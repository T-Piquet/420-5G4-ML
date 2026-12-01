"""Boîtes de dialogue modales réutilisables (customTkinter + messagebox).

Toutes les chaînes affichées sont en français, comme le reste de l'interface.
"""

import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from gui.models import BookView


# --- Messages pop-ups ---

def show_success(title, message, parent=None):
    """Affiche un pop-up d'information (succès)."""
    messagebox.showinfo(title, message, parent=parent)


def show_failure(title, message, parent=None):
    """Affiche un pop-up d'erreur (échec)."""
    messagebox.showerror(title, message, parent=parent)


def _rendre_modale(dialog, master):
    """Rend une CTkToplevel modale par rapport à sa fenêtre parente."""
    try:
        dialog.transient(master)
        dialog.grab_set()
    except tk.TclError:
        pass
    dialog.focus_set()


class AddBookDialog(ctk.CTkToplevel):
    """Formulaire pop-up d'ajout d'un livre (Library.addBook + verifyBookConflict)."""

    def __init__(self, master, service, on_added=None):
        super().__init__(master)
        self.title("Ajouter un livre")
        self.service = service
        self.on_added = on_added
        self.resizable(False, False)

        self.titre_var = tk.StringVar()
        self.auteur_var = tk.StringVar()
        self.isbn_var = tk.StringVar()

        self.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self, text="Titre").grid(row=0, column=0, sticky="w", padx=16, pady=(20, 4))
        self.titre_entry = ctk.CTkEntry(self, textvariable=self.titre_var, width=260)
        self.titre_entry.grid(row=0, column=1, sticky="ew", padx=16, pady=(20, 4))

        ctk.CTkLabel(self, text="Auteur").grid(row=1, column=0, sticky="w", padx=16, pady=4)
        self.auteur_entry = ctk.CTkEntry(self, textvariable=self.auteur_var, width=260)
        self.auteur_entry.grid(row=1, column=1, sticky="ew", padx=16, pady=4)

        ctk.CTkLabel(self, text="ISBN").grid(row=2, column=0, sticky="w", padx=16, pady=4)
        self.isbn_entry = ctk.CTkEntry(self, textvariable=self.isbn_var, width=260)
        self.isbn_entry.grid(row=2, column=1, sticky="ew", padx=16, pady=4)

        boutons = ctk.CTkFrame(self, fg_color="transparent")
        boutons.grid(row=3, column=0, columnspan=2, sticky="e", padx=16, pady=(12, 16))
        ctk.CTkButton(boutons, text="Annuler", width=110, fg_color="transparent",
                      border_width=1, command=self._annuler).pack(side="left", padx=(0, 8))
        ctk.CTkButton(boutons, text="Ajouter", width=110, command=self._soumettre).pack(side="left")

        _rendre_modale(self, master)
        self.titre_entry.focus_set()
        self.bind("<Return>", lambda _event: self._soumettre())
        self.bind("<Escape>", lambda _event: self._annuler())

    def _soumettre(self):
        titre = self.titre_var.get().strip()
        auteur = self.auteur_var.get().strip()
        isbn = self.isbn_var.get().strip()

        if not titre or not auteur or not isbn:
            show_failure(
                "Champs incomplets",
                "Le titre, l'auteur et l'ISBN sont obligatoires.",
                parent=self,
            )
            return

        if not self.service.add_book(titre, auteur, isbn):
            show_failure(
                "Ajout impossible",
                "Le livre n'a pas pu être ajouté : ISBN déjà utilisé ou livre en doublon.",
                parent=self,
            )
            return

        self.destroy()
        if self.on_added is not None:
            self.on_added()

    def _annuler(self):
        self.destroy()


class AddUserDialog(ctk.CTkToplevel):
    """Formulaire pop-up d'ajout d'un utilisateur (Library.addUser + verifyUserConflict)."""

    def __init__(self, master, service, on_added=None):
        super().__init__(master)
        self.title("Ajouter un utilisateur")
        self.service = service
        self.on_added = on_added
        self.resizable(False, False)

        self.nom_var = tk.StringVar()
        self.id_var = tk.StringVar()

        self.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self, text="Nom").grid(row=0, column=0, sticky="w", padx=16, pady=(20, 4))
        self.nom_entry = ctk.CTkEntry(self, textvariable=self.nom_var, width=260)
        self.nom_entry.grid(row=0, column=1, sticky="ew", padx=16, pady=(20, 4))

        ctk.CTkLabel(self, text="ID").grid(row=1, column=0, sticky="w", padx=16, pady=4)
        self.id_entry = ctk.CTkEntry(self, textvariable=self.id_var, width=260)
        self.id_entry.grid(row=1, column=1, sticky="ew", padx=16, pady=4)

        boutons = ctk.CTkFrame(self, fg_color="transparent")
        boutons.grid(row=2, column=0, columnspan=2, sticky="e", padx=16, pady=(12, 16))
        ctk.CTkButton(boutons, text="Annuler", width=110, fg_color="transparent",
                      border_width=1, command=self._annuler).pack(side="left", padx=(0, 8))
        ctk.CTkButton(boutons, text="Ajouter", width=110, command=self._soumettre).pack(side="left")

        _rendre_modale(self, master)
        self.nom_entry.focus_set()
        self.bind("<Return>", lambda _event: self._soumettre())
        self.bind("<Escape>", lambda _event: self._annuler())

    def _soumettre(self):
        nom = self.nom_var.get().strip()
        user_id = self.id_var.get().strip()

        if not nom or not user_id:
            show_failure(
                "Champs incomplets",
                "Le nom et l'ID sont obligatoires.",
                parent=self,
            )
            return

        if not self.service.add_user(nom, user_id):
            show_failure(
                "Ajout impossible",
                "L'utilisateur n'a pas pu être ajouté : ID déjà utilisé.",
                parent=self,
            )
            return

        self.destroy()
        if self.on_added is not None:
            self.on_added()

    def _annuler(self):
        self.destroy()


class ConfirmDeleteDialog(ctk.CTkToplevel):
    """Pop-up de confirmation de suppression (Library.removeBook)."""

    def __init__(self, master, isbns, books=None, on_confirm=None):
        super().__init__(master)
        self.title("Confirmer la suppression")
        self.isbns = list(isbns)
        self.on_confirm = on_confirm
        self.resizable(False, False)

        nombre = len(self.isbns)
        if nombre == 1:
            question = "Supprimer définitivement le livre sélectionné ?"
        else:
            question = f"Supprimer définitivement les {nombre} livres sélectionnés ?"

        ctk.CTkLabel(self, text=question, wraplength=340, justify="left").pack(
            anchor="w", padx=16, pady=(20, 8)
        )

        details = self._formater_details(books)
        if details:
            ctk.CTkLabel(
                self, text=details, wraplength=340, justify="left",
                text_color=("gray30", "gray70"),
            ).pack(anchor="w", padx=16, pady=(0, 8))

        boutons = ctk.CTkFrame(self, fg_color="transparent")
        boutons.pack(anchor="e", padx=16, pady=(8, 16))
        ctk.CTkButton(boutons, text="Annuler", width=110, fg_color="transparent",
                      border_width=1, command=self._annuler).pack(side="left", padx=(0, 8))
        ctk.CTkButton(boutons, text="Supprimer", width=110, command=self._confirmer).pack(side="left")

        _rendre_modale(self, master)
        self.bind("<Escape>", lambda _event: self._annuler())

    @staticmethod
    def _formater_details(books):
        if not books:
            return ""
        lignes = []
        for book in books:
            if isinstance(book, BookView):
                lignes.append(f"• {book.title} — {book.isbn}")
            else:
                lignes.append(f"• {book}")
        return "\n".join(lignes)

    def _confirmer(self):
        isbns = list(self.isbns)
        self.destroy()
        if self.on_confirm is not None:
            self.on_confirm(isbns)

    def _annuler(self):
        self.destroy()


class UserPickerDialog(ctk.CTkToplevel):
    """Pop-up pour choisir l'utilisateur (ID) emprunteur d'un livre."""

    def __init__(self, master, service, on_select=None):
        super().__init__(master)
        self.title("Choisir un utilisateur")
        self.on_select = on_select
        self.resizable(False, False)

        users = service.list_users()

        ctk.CTkLabel(self, text="Utilisateur emprunteur (ID) :").pack(
            anchor="w", padx=16, pady=(20, 4)
        )

        self.user_var = tk.StringVar()
        self.combo = ctk.CTkComboBox(
            self,
            values=[user.user_id for user in users],
            variable=self.user_var,
            width=280,
            state="normal",
        )
        self.combo.pack(padx=16, pady=4, fill="x")
        self.combo.set("")

        if users:
            listing = "\n".join(f"• {user.name} — {user.user_id}" for user in users)
        else:
            listing = "Aucun utilisateur enregistré."
        ctk.CTkLabel(
            self, text=listing, wraplength=280, justify="left",
            text_color=("gray30", "gray70"),
        ).pack(anchor="w", padx=16, pady=(8, 4))

        boutons = ctk.CTkFrame(self, fg_color="transparent")
        boutons.pack(anchor="e", padx=16, pady=(8, 16))
        ctk.CTkButton(boutons, text="Annuler", width=110, fg_color="transparent",
                      border_width=1, command=self._annuler).pack(side="left", padx=(0, 8))
        self.confirm_button = ctk.CTkButton(
            boutons, text="Emprunter", width=110,
            command=self._confirmer, state="normal" if users else "disabled",
        )
        self.confirm_button.pack(side="left")

        _rendre_modale(self, master)
        self.bind("<Escape>", lambda _event: self._annuler())

    def _confirmer(self):
        user_id = self.combo.get().strip()
        if not user_id:
            show_failure(
                "Utilisateur manquant",
                "Veuillez choisir un utilisateur (ID).",
                parent=self,
            )
            return
        self.destroy()
        if self.on_select is not None:
            self.on_select(user_id)

    def _annuler(self):
        self.destroy()
