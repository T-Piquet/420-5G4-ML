"""Vue « Utilisateurs » : liste des utilisateurs et ajout d'un utilisateur."""

import tkinter as tk

import customtkinter as ctk

from gui import dialogs

# Couleurs de fond des lignes (mode clair, mode sombre) : lignes alternées.
ROW_BG_EVEN = ("white", "#232323")
ROW_BG_ODD = ("#ececec", "#2d2d2d")

# Couleur du texte (mode clair, mode sombre).
TEXT_COLOR = ("black", "white")

TAILLE_POLICE = 15

# Largeurs minimales des colonnes (px) : identiques sur chaque ligne -> colonnes alignées.
COL_NOM_MIN = 220
COL_ID_MIN = 160
COL_EMPRUNTES_MIN = 200
LIGNE_PAD_Y = 7


class UsersView(ctk.CTkFrame):
    """Liste de tous les utilisateurs ; petit bouton + au top pour en ajouter un."""

    def __init__(self, master, service):
        super().__init__(master, fg_color="transparent")
        self.service = service

        self._row_font = ctk.CTkFont(size=TAILLE_POLICE)
        self._header_font = ctk.CTkFont(size=TAILLE_POLICE, weight="bold")

        self._build_top_bar()
        self._build_list()

        self.refresh()

    # --- Construction de l'interface ---

    def _build_top_bar(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        top.grid_columnconfigure(0, weight=1)

        self.add_button = ctk.CTkButton(
            top,
            text="+",
            width=44,
            height=40,
            font=ctk.CTkFont(size=20, weight="bold"),
            command=self._on_add_user,
        )
        self.add_button.grid(row=0, column=1)

    def _build_list(self):
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.list_frame.grid_columnconfigure(0, weight=1)

    # --- Données ---

    def refresh(self):
        """Recharge la liste des utilisateurs depuis le service."""
        self._render_users(self.service.list_users())

    # --- Rendu ---

    def _render_users(self, users):
        for child in self.list_frame.winfo_children():
            child.destroy()

        self._build_header()

        if not users:
            tk.Label(
                self.list_frame, text="Aucun utilisateur enregistré.",
                bg=self._mode_color(ROW_BG_EVEN),
                fg=self._mode_color(("gray30", "gray70")), font=self._row_font,
            ).grid(row=1, column=0, sticky="w", padx=8, pady=12)
        else:
            for index, user in enumerate(users):
                self._render_row(index, user)

    def _build_header(self):
        """En-tête gras, même grille de colonnes que les lignes."""
        hbg = self._mode_color(("gray85", "gray25"))
        hfg = self._mode_color(TEXT_COLOR)
        header = tk.Frame(self.list_frame, bg=hbg)
        header.grid(row=0, column=0, sticky="ew", padx=2, pady=(2, 6))
        self._apply_column_grid(header)

        tk.Label(header, text="Nom", anchor="w", font=self._header_font, bg=hbg, fg=hfg).grid(
            row=0, column=0, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)
        tk.Label(header, text="ID", anchor="w", font=self._header_font, bg=hbg, fg=hfg).grid(
            row=0, column=1, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)
        tk.Label(header, text="Livres empruntés", anchor="w", font=self._header_font, bg=hbg, fg=hfg).grid(
            row=0, column=2, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)

    def _render_row(self, index, user):
        bg = self._mode_color(ROW_BG_ODD if index % 2 else ROW_BG_EVEN)
        row = tk.Frame(self.list_frame, bg=bg)
        row.grid(row=index + 1, column=0, sticky="ew", padx=2, pady=1)
        self._apply_column_grid(row)

        fg = self._mode_color(TEXT_COLOR)
        tk.Label(row, text=user.name, width=1, anchor="w",
                 bg=bg, fg=fg, font=self._row_font).grid(row=0, column=0, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)
        tk.Label(row, text=user.user_id, width=1, anchor="w",
                 bg=bg, fg=fg, font=self._row_font).grid(row=0, column=1, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)
        tk.Label(row, text=str(len(user.borrowed_books)), width=1, anchor="w",
                 bg=bg, fg=fg, font=self._row_font).grid(row=0, column=2, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)

    def _apply_column_grid(self, frame):
        """Grille de colonnes IDENTIQUE pour l'en-tête et chaque ligne -> colonnes alignées."""
        frame.grid_columnconfigure(0, weight=3, minsize=COL_NOM_MIN)
        frame.grid_columnconfigure(1, weight=2, minsize=COL_ID_MIN)
        frame.grid_columnconfigure(2, weight=0, minsize=COL_EMPRUNTES_MIN)

    # --- Couleurs ---

    def _mode_color(self, light_dark):
        """Choisit la couleur claire ou sombre selon le mode customtkinter actif."""
        dark = ctk.get_appearance_mode().lower() == "dark"
        return light_dark[1] if dark else light_dark[0]

    def _set_appearance_mode(self, mode_string):
        """Re-render la liste quand le mode clair/sombre change."""
        super()._set_appearance_mode(mode_string)
        if hasattr(self, "list_frame"):
            self.refresh()

    # --- Actions ---

    def _on_add_user(self):
        dialogs.AddUserDialog(self.winfo_toplevel(), self.service, on_added=self.refresh)
