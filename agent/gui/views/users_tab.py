import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

import bibliotheque_core as core


class UsersTab(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self._build_title()
        self._build_form()
        self._build_table()

    def _build_title(self):
        ctk.CTkLabel(
            self,
            text="Gestion des usagers",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(pady=(12, 8))

    def _build_form(self):
        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(form, text="Nom").grid(
            row=0, column=0, padx=(8, 4), pady=8, sticky="e"
        )
        self.name_entry = ctk.CTkEntry(form, width=220)
        self.name_entry.grid(row=0, column=1, padx=(0, 12), pady=8, sticky="ew")

        ctk.CTkLabel(form, text="ID").grid(
            row=0, column=2, padx=(0, 4), pady=8, sticky="e"
        )
        self.id_entry = ctk.CTkEntry(form, width=160)
        self.id_entry.grid(row=0, column=3, padx=(0, 12), pady=8, sticky="ew")

        self.add_button = ctk.CTkButton(
            form, text="Ajouter", width=100, command=self.add_user
        )
        self.add_button.grid(row=0, column=4, padx=(0, 8), pady=8)

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

    def _build_table(self):
        container = ctk.CTkFrame(self)
        container.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        columns = ("name", "user_id", "count", "isbns")
        self.tree = ttk.Treeview(
            container, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("name", text="Nom")
        self.tree.heading("user_id", text="ID")
        self.tree.heading("count", text="Emprunts")
        self.tree.heading("isbns", text="ISBN empruntés")

        self.tree.column("name", width=240, anchor="w")
        self.tree.column("user_id", width=140, anchor="w")
        self.tree.column("count", width=90, anchor="center")
        self.tree.column("isbns", width=360, anchor="w")

        scrollbar = ttk.Scrollbar(
            container, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def add_user(self):
        name = self.name_entry.get().strip()
        user_id = self.id_entry.get().strip()

        if not name or not user_id:
            messagebox.showwarning(
                "Ajout d'usager", "Le nom et l'ID sont obligatoires."
            )
            return

        if self.app.library.find_user_by_id(user_id) is not None:
            messagebox.showwarning(
                "Ajout d'usager", f"Un usager avec l'ID {user_id} existe déjà."
            )
            return

        self.app.library.add_user(core.User(name, user_id))
        self.name_entry.delete(0, "end")
        self.id_entry.delete(0, "end")
        self.app.refresh_all()

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for user in self.app.library.all_users():
            books = ", ".join(user.borrowed_books) or "—"
            self.tree.insert(
                "",
                "end",
                values=(user.name, user.user_id, user.borrowed_count(), books),
            )
