import customtkinter as ctk
from tkinter import messagebox

from gui.books_view import BooksView
from gui.stats_view import StatsView
from gui.users_view import UsersView

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

NAV_ITEMS = ("Livres", "Utilisateurs", "Statistiques", "Données")

DESCRIPTIONS = {
    "Données": "Import et export CSV, et création d'une sauvegarde.",
}


class PlaceholderView(ctk.CTkFrame):
    """Contenu temporaire en attendant les vues des phases suivantes."""

    def __init__(self, master, title, description):
        super().__init__(master, fg_color="transparent")

        ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=30, weight="bold"),
        ).pack(anchor="w", padx=40, pady=(40, 8))

        ctk.CTkLabel(
            self,
            text=description,
            font=ctk.CTkFont(size=15),
            text_color=("gray30", "gray70"),
        ).pack(anchor="w", padx=40)


class LibraryApp(ctk.CTk):
    def __init__(self, service):
        super().__init__()
        self.service = service
        self.current_view = None

        self.title("Gestion de bibliothèque")
        self.geometry("1280x800")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_sidebar()
        self._build_content()

        self.protocol("WM_DELETE_WINDOW", self.close)

    def _build_header(self):
        ctk.CTkLabel(
            self,
            text="Système de Gestion de Bibliothèque Personnelle",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, pady=24)

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0)
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.nav_buttons = {}
        for name in NAV_ITEMS:
            button = ctk.CTkButton(
                self.sidebar,
                text=name,
                anchor="w",
                height=46,
                font=ctk.CTkFont(size=15),
                fg_color="transparent",
                command=lambda name=name: self.show_view(name),
            )
            button.pack(fill="x", padx=16, pady=8)
            self.nav_buttons[name] = button

        ctk.CTkButton(
            self.sidebar,
            text="Quitter",
            anchor="w",
            height=46,
            font=ctk.CTkFont(size=15),
            fg_color="transparent",
            hover_color=("gray70", "gray30"),
            command=self.close,
        ).pack(side="bottom", fill="x", padx=16, pady=24)

    def _build_content(self):
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content.grid(row=1, column=1, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.views = {}
        for name in NAV_ITEMS:
            if name == "Livres":
                self.views[name] = BooksView(self.content, self.service)
            elif name == "Utilisateurs":
                self.views[name] = UsersView(self.content, self.service)
            elif name == "Statistiques":
                self.views[name] = StatsView(self.content, self.service)
            else:
                self.views[name] = PlaceholderView(
                    self.content, name, DESCRIPTIONS[name]
                )

    def show_view(self, name):
        self.current_view = name
        view = self.views[name]
        view.grid(row=0, column=0, sticky="nsew")
        view.tkraise()

        # Rafraîchit les vues qui exposent une méthode refresh().
        refresh = getattr(view, "refresh", None)
        if callable(refresh):
            refresh()

        for view_name, button in self.nav_buttons.items():
            selected = view_name == name
            button.configure(
                fg_color=("gray75", "gray25") if selected else "transparent"
            )

    def close(self):
        if self.service.save():
            self.destroy()
        else:
            messagebox.showerror(
                "Erreur",
                "Impossible de sauvegarder les données. La fenêtre reste ouverte.",
                parent=self,
            )
