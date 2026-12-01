"""Vue « Statistiques » : trois cartes (utilisateurs, livres disponibles, livres empruntés)."""

import customtkinter as ctk

# Polices des cartes.
TAILLE_TITRE = 16
TAILLE_VALEUR = 48

# Hauteur fixe d'une carte (px) : compacte, titre juste au-dessus de la valeur.
HAUTEUR_CARTE = 180


class StatsView(ctk.CTkFrame):
    """Affiche les compteurs du service ; refresh() est appelée à chaque ouverture de la vue."""

    def __init__(self, master, service):
        super().__init__(master, fg_color="transparent")
        self.service = service

        for column in range(3):
            self.grid_columnconfigure(column, weight=1, uniform="cartes")
        # Lignes souples au-dessus et en dessous -> cartes compactes centrées verticalement.
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.utilisateurs_label = self._build_card(0, "Nombre d'utilisateurs")
        self.disponibles_label = self._build_card(1, "Livres disponibles")
        self.empruntes_label = self._build_card(2, "Livres empruntés")

        self.refresh()

    def _build_card(self, column, titre):
        """Crée une carte compacte (titre + grande valeur) et renvoie son label de valeur."""
        carte = ctk.CTkFrame(self, corner_radius=12, border_width=1, height=HAUTEUR_CARTE)
        carte.grid(row=1, column=column, sticky="ew", padx=16)
        carte.grid_propagate(False)  # hauteur fixe : ne s'étire pas pour remplir la fenêtre
        carte.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            carte,
            text=titre,
            font=ctk.CTkFont(size=TAILLE_TITRE, weight="bold"),
            text_color=("gray30", "gray70"),
        ).grid(row=0, column=0, pady=(24, 4))

        valeur = ctk.CTkLabel(carte, text="0", font=ctk.CTkFont(size=TAILLE_VALEUR, weight="bold"))
        valeur.grid(row=1, column=0, pady=(0, 16))
        return valeur

    def refresh(self):
        """Relit les statistiques depuis le service."""
        stats = self.service.stats()
        self.utilisateurs_label.configure(text=str(stats.users))
        self.disponibles_label.configure(text=str(stats.available_books))
        self.empruntes_label.configure(text=str(stats.borrowed_books))
