import sys
import tkinter as tk
import tkinter.messagebox as messagebox
from pathlib import Path

import customtkinter as ctk

ROOT = Path(__file__).resolve().parents[1]
MODULE_DIR = ROOT / "build" / "python"
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import bibliotheque  # noqa: E402
from pages import (  # noqa: E402
    BG,
    SIDEBAR,
    SIDEBAR_ACTIVE,
    SIDEBAR_HOVER,
    BooksPage,
    HomePage,
    UsersPage,
    nav_button,
)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.title("Bibliothèque")
        self.geometry("1180x860")
        self.minsize(1024, 720)
        self.configure(fg_color=BG)

        data_dir = ROOT / "data"
        self.file_manager = bibliotheque.FileManager(
            str(data_dir / "books.txt"),
            str(data_dir / "users.txt"),
        )
        self.library = bibliotheque.Library()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        nav_bar = tk.Frame(self, bg=SIDEBAR, bd=0)
        nav_bar.grid(row=0, column=0, sticky="ew")

        tk.Label(
            nav_bar,
            text="Bibliothèque",
            bg=SIDEBAR,
            fg="white",
            padx=20,
            pady=12,
        ).pack(side="left")

        self.nav_buttons = {}
        for key, text in (("home", "Accueil"), ("books", "Livres"), ("users", "Utilisateurs")):
            button = nav_button(
                nav_bar,
                text,
                command=lambda k=key: self.show_page(k),
                bg=SIDEBAR,
                fg="white",
                activebackground=SIDEBAR_HOVER,
                activeforeground="white",
            )
            button.pack(side="left", padx=4)
            self.nav_buttons[key] = button

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=1, column=0, sticky="nsew", padx=16, pady=16)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.pages = {
            "home": HomePage(self.container, self),
            "books": BooksPage(self.container, self),
            "users": UsersPage(self.container, self),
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
        for key, button in self.nav_buttons.items():
            color = SIDEBAR_ACTIVE if key == name else SIDEBAR
            button.configure(bg=color, activebackground=color)
        page.tkraise()
        page.refresh()

    def show_book(self, isbn):
        self.show_page("books")
        self.pages["books"].select_book(isbn)

    def show_user(self, user_id):
        self.show_page("users")
        self.pages["users"].select_user(user_id)


if __name__ == "__main__":
    App().mainloop()
