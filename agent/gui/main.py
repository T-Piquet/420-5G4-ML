import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

GUI_DIR = Path(__file__).resolve().parent
AGENT_DIR = GUI_DIR.parent
if str(GUI_DIR) not in sys.path:
    sys.path.insert(0, str(GUI_DIR))

import bibliotheque_core as core  # noqa: E402

from gui.views.books_tab import BooksTab  # noqa: E402
from gui.views.loans_tab import LoansTab  # noqa: E402
from gui.views.users_tab import UsersTab  # noqa: E402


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
        self.refresh_status()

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
