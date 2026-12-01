import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

GUI_DIR = Path(__file__).resolve().parent
AGENT_DIR = GUI_DIR.parent
if str(GUI_DIR) not in sys.path:
    sys.path.insert(0, str(GUI_DIR))

import bibliotheque_core as core  # noqa: E402

from gui.views.books_tab import BooksTab  # noqa: E402
from gui.views.loans_tab import LoansTab  # noqa: E402
from gui.views.users_tab import UsersTab  # noqa: E402


class SearchDialog(ctk.CTkToplevel):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.title("Rechercher un livre")
        self.geometry("760x440")
        self.minsize(560, 320)
        self.transient(master)

        self._build_form()
        self.result_label = ctk.CTkLabel(self, text="", anchor="w")
        self.result_label.pack(fill="x", padx=16)
        self._build_table()

    def _build_form(self):
        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=12, pady=12)

        ctk.CTkLabel(form, text="Champ").grid(
            row=0, column=0, padx=(8, 4), pady=8, sticky="e"
        )
        self.field_box = ctk.CTkComboBox(
            form, values=["Titre", "Auteur"], width=120, state="readonly"
        )
        self.field_box.set("Titre")
        self.field_box.grid(row=0, column=1, padx=(0, 12), pady=8, sticky="w")

        ctk.CTkLabel(form, text="Recherche").grid(
            row=0, column=2, padx=(0, 4), pady=8, sticky="e"
        )
        self.query_entry = ctk.CTkEntry(form, width=260)
        self.query_entry.grid(
            row=0, column=3, padx=(0, 12), pady=8, sticky="ew"
        )
        self.query_entry.bind("<Return>", lambda event: self.search())

        ctk.CTkButton(
            form, text="Rechercher", width=110, command=self.search
        ).grid(row=0, column=4, padx=(0, 8), pady=8)

        form.columnconfigure(3, weight=1)

    def _build_table(self):
        container = ctk.CTkFrame(self)
        container.pack(fill="both", expand=True, padx=12, pady=(8, 12))

        columns = ("title", "author", "isbn", "status", "borrower")
        self.tree = ttk.Treeview(
            container, columns=columns, show="headings", selectmode="browse"
        )
        self.tree.heading("title", text="Titre")
        self.tree.heading("author", text="Auteur")
        self.tree.heading("isbn", text="ISBN")
        self.tree.heading("status", text="Statut")
        self.tree.heading("borrower", text="Emprunteur")

        self.tree.column("title", width=240, anchor="w")
        self.tree.column("author", width=170, anchor="w")
        self.tree.column("isbn", width=130, anchor="w")
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("borrower", width=130, anchor="w")

        scrollbar = ttk.Scrollbar(
            container, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def search(self):
        query = self.query_entry.get().strip()
        if not query:
            messagebox.showwarning(
                "Recherche",
                "Veuillez saisir un titre ou un auteur.",
                parent=self,
            )
            return

        if self.field_box.get() == "Auteur":
            results = self.app.library.search_books_by_author(query)
        else:
            results = self.app.library.search_books_by_title(query)

        for item in self.tree.get_children():
            self.tree.delete(item)

        for book in results:
            status = "Disponible" if book.available else "Emprunté"
            borrower = book.borrower_id or "—"
            self.tree.insert(
                "",
                "end",
                values=(book.title, book.author, book.isbn, status, borrower),
            )

        if results:
            self.result_label.configure(
                text=f"{len(results)} résultat(s)."
            )
        else:
            self.result_label.configure(text="Aucun livre trouvé.")


class LibraryApp(ctk.CTk):
    def __init__(self, data_dir=None):
        super().__init__()

        self.title("Gestion de bibliothèque")
        self.geometry("1000x680")
        self.minsize(800, 560)

        self.data_dir = Path(data_dir) if data_dir else AGENT_DIR / "data"
        self.library = core.Library()
        self.file_manager = self._create_file_manager()
        self._load_data()

        self._build_menu()
        self._build_layout()

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.refresh_all()

    def _create_file_manager(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        return core.FileManager(
            str(self.data_dir / "books.txt"),
            str(self.data_dir / "users.txt"),
        )

    def _load_data(self):
        self.file_manager.load_library_data(self.library)

    def _build_menu(self):
        menu_bar = tk.Menu(self)

        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label="Enregistrer", command=self.save_data)
        file_menu.add_command(
            label="Créer une sauvegarde", command=self.create_backup
        )
        file_menu.add_command(
            label="Choisir le dossier de données", command=self.choose_data_dir
        )
        file_menu.add_separator()
        file_menu.add_command(label="Quitter", command=self._on_close)

        menu_bar.add_cascade(label="Fichier", menu=file_menu)

        tools_menu = tk.Menu(menu_bar, tearoff=False)
        tools_menu.add_command(
            label="Rechercher un livre", command=self.search_books
        )
        tools_menu.add_command(
            label="Statistiques", command=self.show_statistics
        )
        menu_bar.add_cascade(label="Outils", menu=tools_menu)

        self.configure(menu=menu_bar)

    def _build_layout(self):
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(side="top", fill="x", padx=12, pady=(12, 0))

        self.save_button = ctk.CTkButton(
            toolbar, text="Enregistrer", width=140, command=self.save_data
        )
        self.save_button.pack(side="left")

        self.status_label = ctk.CTkLabel(
            self, text="", anchor="w", justify="left"
        )
        self.status_label.pack(side="bottom", fill="x", padx=12, pady=(0, 10))

        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=12, pady=12)

        self.tabview.add("Livre")
        self.tabview.add("Usagers")
        self.tabview.add("Emprunts")

        self.books_tab = BooksTab(self.tabview.tab("Livre"), self)
        self.books_tab.pack(fill="both", expand=True)

        self.users_tab = UsersTab(self.tabview.tab("Usagers"), self)
        self.users_tab.pack(fill="both", expand=True)

        self.loans_tab = LoansTab(self.tabview.tab("Emprunts"), self)
        self.loans_tab.pack(fill="both", expand=True)

    def refresh_status(self):
        text = (
            f"Dossier : {self.data_dir}    |    "
            f"Livres : {self.library.total_books()}    |    "
            f"Disponibles : {self.library.available_book_count()}    |    "
            f"Empruntés : {self.library.checked_out_book_count()}    |    "
            f"Usagers : {self.library.user_count()}"
        )
        self.status_label.configure(text=text)

    def refresh_all(self):
        self.books_tab.refresh()
        self.users_tab.refresh()
        self.loans_tab.refresh()
        self.refresh_status()

    def save_data(self, show_message=True):
        saved = self.file_manager.save_library_data(self.library)
        self.refresh_status()
        if show_message:
            if saved:
                messagebox.showinfo("Sauvegarde", "Données enregistrées.")
            else:
                messagebox.showerror(
                    "Sauvegarde", "Impossible d'enregistrer les données."
                )
        return saved

    def create_backup(self):
        try:
            self.file_manager.create_backup()
        except Exception as error:  # noqa: BLE001
            messagebox.showerror("Sauvegarde", f"Échec : {error}")
            return
        messagebox.showinfo("Sauvegarde", "Sauvegarde créée.")

    def search_books(self):
        SearchDialog(self, self)

    def show_statistics(self):
        text = (
            f"Livres : {self.library.total_books()}\n"
            f"Disponibles : {self.library.available_book_count()}\n"
            f"Empruntés : {self.library.checked_out_book_count()}\n"
            f"Usagers : {self.library.user_count()}\n\n"
            f"Dossier de données : {self.data_dir}"
        )
        messagebox.showinfo("Statistiques", text, parent=self)

    def choose_data_dir(self):
        directory = filedialog.askdirectory(
            title="Choisir le dossier de données",
            initialdir=str(self.data_dir),
        )
        if not directory:
            return

        self.save_data(show_message=False)
        self.data_dir = Path(directory)
        self.library = core.Library()
        self.file_manager = self._create_file_manager()
        self._load_data()
        self.refresh_all()

    def _on_close(self):
        self.save_data(show_message=False)
        self.destroy()


def main():
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    app = LibraryApp()
    app.mainloop()


if __name__ == "__main__":
    main()
