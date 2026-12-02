import sys
import tkinter.messagebox as messagebox
from pathlib import Path

import customtkinter as ctk

ROOT = Path(__file__).resolve().parents[1]
MODULE_DIR = ROOT / "build" / "python"
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import bibliotheque  # noqa: E402
import theme  # noqa: E402
from pages import BooksPage, HomePage  # noqa: E402
from widgets import Sidebar  # noqa: E402


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        theme.apply_theme()
        self.title("Bibliothèque")
        self.geometry("1180x860")
        self.minsize(1024, 720)
        self.configure(fg_color=theme.BG)

        data_dir = ROOT / "data"
        self.file_manager = bibliotheque.FileManager(
            str(data_dir / "books.txt"),
            str(data_dir / "users.txt"),
        )
        self.library = bibliotheque.Library()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, on_navigate=self.show_page)
        self.sidebar.grid(row=0, column=0, sticky="nsw", padx=(16, 8), pady=16)

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew", padx=(8, 16), pady=16)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.pages = {
            "home": HomePage(self.container, self),
            "books": BooksPage(self.container, self),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.reload_data(show_warning=False)
        self.show_page("home")

    def get_user_options(self):
        options = []
        if hasattr(bibliotheque, "user_records"):
            for user in bibliotheque.user_records(self.library):
                options.append(f"{user['id']} - {user['name']}")
        else:
            options = list(bibliotheque.user_ids(self.library))
        return options

    def reload_data(self, show_warning=True):
        self.library = bibliotheque.Library()
        loaded = self.file_manager.load_library_data(self.library)
        self.refresh_all()
        if not loaded and show_warning:
            messagebox.showwarning("Chargement", "Aucun fichier de données n'a pu être chargé.")
        return loaded

    def refresh_all(self):
        for page in self.pages.values():
            page.refresh()

    def show_page(self, name):
        page = self.pages.get(name)
        if page is None:
            return
        self.sidebar.set_active(name)
        page.tkraise()
        page.refresh()

    def show_book(self, isbn):
        self.show_page("books")
        self.pages["books"].select_book(isbn)


if __name__ == "__main__":
    App().mainloop()
