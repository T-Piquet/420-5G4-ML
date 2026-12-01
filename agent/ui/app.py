import sys
import tkinter.messagebox as messagebox
import tkinter.ttk as ttk
from pathlib import Path

import customtkinter as ctk

ROOT = Path(__file__).resolve().parents[1]
MODULE_DIR = ROOT / "build" / "python"
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import bibliotheque


class HomePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        self.stats = ctk.CTkLabel(self, text="Chargez les données.")
        self.stats.grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=1, column=0, sticky="w", padx=16, pady=8)
        ctk.CTkButton(actions, text="Recharger", command=self.app.reload_data).pack(
            side="left", padx=(0, 8)
        )
        ctk.CTkButton(
            actions, text="Gérer", command=lambda: self.app.show_page("manage")
        ).pack(side="left")

        self.output = ctk.CTkTextbox(self, wrap="none")
        self.output.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))

    def refresh(self):
        library = self.app.library
        self.stats.configure(
            text=(
                f"Livres : {library.get_total_books()} | "
                f"Disponibles : {library.get_available_book_count()} | "
                f"Empruntés : {library.get_checked_out_book_count()}"
            )
        )

        lines = bibliotheque.book_lines(library)
        self.output.delete("1.0", "end")
        self.output.insert("1.0", "\n\n".join(lines) if lines else "Aucun livre chargé.")


class ManagePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.selected_isbn = None

        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=(16, 8))
        ctk.CTkLabel(
            header, text="Gestion des livres", font=("TkDefaultFont", 16, "bold")
        ).pack(side="left")
        self.count_label = ctk.CTkLabel(header, text="")
        self.count_label.pack(side="left", padx=(16, 0))
        ctk.CTkButton(header, text="Retour", command=lambda: self.app.show_page("home")).pack(
            side="right"
        )

        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=(16, 8), pady=(0, 16))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = ("title", "author", "isbn", "available", "borrower")
        headings = {
            "title": "Titre",
            "author": "Auteur",
            "isbn": "ISBN",
            "available": "Disponible",
            "borrower": "Emprunteur",
        }
        widths = {
            "title": 220,
            "author": 170,
            "isbn": 140,
            "available": 90,
            "borrower": 120,
        }
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor="w")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        form = ctk.CTkFrame(self)
        form.grid(row=1, column=1, sticky="nsew", padx=(8, 16), pady=(0, 16))
        form.columnconfigure(1, weight=1)

        self.title_var = ctk.StringVar()
        self.author_var = ctk.StringVar()
        self.isbn_var = ctk.StringVar()
        self.borrower_var = ctk.StringVar()
        self.available_var = ctk.BooleanVar(value=True)

        fields = (
            ("Titre", self.title_var),
            ("Auteur", self.author_var),
            ("ISBN", self.isbn_var),
            ("ID emprunteur", self.borrower_var),
        )
        for row, (label, variable) in enumerate(fields):
            ctk.CTkLabel(form, text=label).grid(
                row=row, column=0, sticky="w", padx=(12, 8), pady=(12, 4)
            )
            entry = ctk.CTkEntry(form, textvariable=variable)
            entry.grid(row=row, column=1, sticky="ew", padx=(0, 12), pady=(12, 4))
            if label == "ID emprunteur":
                self.borrower_entry = entry

        self.available_check = ctk.CTkCheckBox(
            form,
            text="Disponible",
            variable=self.available_var,
            command=self.on_available_change,
        )
        self.available_check.grid(
            row=len(fields), column=0, columnspan=2, sticky="w", padx=12, pady=8
        )

        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.grid(row=5, column=0, columnspan=2, sticky="ew", padx=12, pady=(8, 4))
        self.add_button = ctk.CTkButton(actions, text="Ajouter", command=self.add_book)
        self.add_button.pack(side="left", expand=True, fill="x", padx=(0, 4))
        self.update_button = ctk.CTkButton(
            actions, text="Modifier", command=self.update_book, state="disabled"
        )
        self.update_button.pack(side="left", expand=True, fill="x", padx=(4, 0))

        secondary_actions = ctk.CTkFrame(form, fg_color="transparent")
        secondary_actions.grid(
            row=6, column=0, columnspan=2, sticky="ew", padx=12, pady=(4, 8)
        )
        ctk.CTkButton(
            secondary_actions, text="Réinitialiser", command=self.clear_form
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ctk.CTkButton(
            secondary_actions, text="Enregistrer", command=self.save_data
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))

        self.feedback = ctk.CTkLabel(form, text="", wraplength=320, justify="left")
        self.feedback.grid(
            row=7, column=0, columnspan=2, sticky="w", padx=12, pady=(0, 12)
        )

        self.on_available_change()

    def refresh(self):
        records = bibliotheque.book_records(self.app.library)
        self.tree.delete(*self.tree.get_children())
        for record in records:
            self.tree.insert(
                "",
                "end",
                iid=record["isbn"],
                values=(
                    record["title"],
                    record["author"],
                    record["isbn"],
                    "Oui" if record["available"] else "Non",
                    record["borrower_id"],
                ),
            )
        self.count_label.configure(text=f"{len(records)} livre(s)")

    def on_select(self, event):
        selection = self.tree.selection()
        if not selection:
            return

        isbn = selection[0]
        records = {
            record["isbn"]: record
            for record in bibliotheque.book_records(self.app.library)
        }
        record = records.get(isbn)
        if record is None:
            return

        self.selected_isbn = isbn
        self.title_var.set(record["title"])
        self.author_var.set(record["author"])
        self.isbn_var.set(record["isbn"])
        self.available_var.set(record["available"])
        self.borrower_var.set(record["borrower_id"])
        self.on_available_change()
        self.update_button.configure(state="normal")
        self.feedback.configure(text="Livre sélectionné : modifiez les champs puis cliquez sur Modifier.")

    def on_available_change(self):
        if self.available_var.get():
            self.borrower_var.set("")
            self.borrower_entry.configure(state="disabled")
        else:
            self.borrower_entry.configure(state="normal")

    def clear_form(self):
        self.selected_isbn = None
        self.title_var.set("")
        self.author_var.set("")
        self.isbn_var.set("")
        self.borrower_var.set("")
        self.available_var.set(True)
        self.update_button.configure(state="disabled")
        self.tree.selection_remove(self.tree.selection())
        self.on_available_change()

    def read_form(self):
        return {
            "title": self.title_var.get().strip(),
            "author": self.author_var.get().strip(),
            "isbn": self.isbn_var.get().strip(),
            "available": self.available_var.get(),
            "borrower_id": self.borrower_var.get().strip(),
        }

    def validate(self, values, ignore_isbn=None):
        labels = {"title": "Titre", "author": "Auteur", "isbn": "ISBN"}
        separators = ("|", "\n", "\r")

        for field in ("title", "author", "isbn"):
            value = values[field]
            if not value:
                messagebox.showerror("Champs requis", f"Le champ {labels[field]} est obligatoire.")
                return False
            if any(separator in value for separator in separators):
                messagebox.showerror("Caractère interdit", f"Le champ {labels[field]} ne peut pas contenir '|' ou un retour à la ligne.")
                return False

        if not values["available"]:
            borrower_id = values["borrower_id"]
            if not borrower_id:
                messagebox.showerror("Emprunteur requis", "Choisissez un ID emprunteur pour un livre emprunté.")
                return False
            if any(separator in borrower_id for separator in separators):
                messagebox.showerror("Caractère interdit", "L'ID emprunteur ne peut pas contenir '|' ou un retour à la ligne.")
                return False
            if borrower_id not in bibliotheque.user_ids(self.app.library):
                messagebox.showerror("Emprunteur inconnu", "Cet ID emprunteur n'existe pas dans users.txt.")
                return False

        for record in bibliotheque.book_records(self.app.library):
            if record["isbn"] == values["isbn"] and record["isbn"] != ignore_isbn:
                messagebox.showerror("ISBN dupliqué", "Cet ISBN est déjà utilisé par un autre livre.")
                return False
        return True

    def add_book(self):
        values = self.read_form()
        if not self.validate(values):
            return

        if not bibliotheque.add_book(
            self.app.library,
            values["title"],
            values["author"],
            values["isbn"],
            values["available"],
            values["borrower_id"],
        ):
            messagebox.showerror("Ajout impossible", "Le livre n'a pas pu être ajouté.")
            return

        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text="Livre ajouté.")

    def update_book(self):
        if self.selected_isbn is None:
            messagebox.showwarning("Aucune sélection", "Sélectionnez d'abord un livre dans la liste.")
            return

        values = self.read_form()
        if not self.validate(values, self.selected_isbn):
            return

        selected = next(
            (
                record
                for record in bibliotheque.book_records(self.app.library)
                if record["isbn"] == self.selected_isbn
            ),
            None,
        )
        if selected is None:
            messagebox.showerror("Livre introuvable", "Le livre sélectionné n'existe plus.")
            self.clear_form()
            return
        if not selected["available"] and values["isbn"] != self.selected_isbn:
            messagebox.showerror("ISBN verrouillé", "L'ISBN d'un livre emprunté ne peut pas être modifié.")
            return

        if not bibliotheque.update_book(
            self.app.library,
            self.selected_isbn,
            values["title"],
            values["author"],
            values["isbn"],
            values["available"],
            values["borrower_id"],
        ):
            messagebox.showerror("Modification impossible", "Le livre n'a pas pu être modifié.")
            return

        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text="Livre modifié.")

    def save_data(self):
        if bibliotheque.save_with_backup(self.app.file_manager, self.app.library):
            self.feedback.configure(text="Données enregistrées avec une copie .backup.")
            messagebox.showinfo("Sauvegarde", "Données enregistrées avec une copie .backup.")
        else:
            messagebox.showerror("Erreur", "La sauvegarde a échoué.")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Bibliothèque")
        self.geometry("1000x620")
        self.minsize(900, 560)

        data_dir = ROOT / "data"
        self.file_manager = bibliotheque.FileManager(
            str(data_dir / "books.txt"),
            str(data_dir / "users.txt"),
        )
        self.library = bibliotheque.Library()

        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.pages = {
            "home": HomePage(self.container, self),
            "manage": ManagePage(self.container, self),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.reload_data(show_warning=False)
        self.show_page("home")

    def reload_data(self, show_warning=True):
        self.library = bibliotheque.Library()
        loaded = self.file_manager.load_library_data(self.library)
        self.refresh_all()
        if not loaded and show_warning:
            messagebox.showwarning(
                "Chargement", "Aucun fichier de données n'a pu être chargé."
            )
        return loaded

    def refresh_all(self):
        for page in self.pages.values():
            page.refresh()

    def show_page(self, name):
        page = self.pages.get(name)
        if page is None:
            return
        page.tkraise()
        if name == "home":
            page.refresh()


if __name__ == "__main__":
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    App().mainloop()
