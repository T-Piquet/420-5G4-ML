import sys
import tkinter as tk
import tkinter.messagebox as messagebox
from pathlib import Path

import customtkinter as ctk

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from controleur import BibliothequeController  # noqa: E402
from vue.pages import (  # noqa: E402
    BG,
    SIDEBAR,
    SIDEBAR_ACTIVE,
    SIDEBAR_HOVER,
    AccueilPage,
    LivrePage,
    UtilisateurPage,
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

        self.controller = BibliothequeController(ROOT / "data")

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
            "home": AccueilPage(self.container, self),
            "books": LivrePage(self.container, self),
            "users": UtilisateurPage(self.container, self),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.refresh_all()
        self.show_page("home")

    def get_user_options(self):
        return self.controller.user_options()

    def reload_data(self, show_warning=True):
        loaded = self.controller.reload()
        self.refresh_all()
        self.reset_forms()
        if not loaded and show_warning:
            messagebox.showwarning(
                "Chargement",
                "Un ou plusieurs fichiers de données n'ont pas pu être chargés.",
            )
        return loaded

    def refresh_all(self):
        for page in self.pages.values():
            page.refresh()

    def reset_forms(self):
        self.pages["books"].clear_form()
        self.pages["users"].clear_form()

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
