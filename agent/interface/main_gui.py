"""Interface graphique CustomTkinter de la bibliothèque.

Lancement depuis la racine du dépôt :

    python3 agent/interface/main_gui.py

Le module C++ doit avoir été compilé avant :

    cmake -S agent -B agent/build
    cmake --build agent/build
"""

from __future__ import annotations

try:
    import customtkinter as ctk
except ImportError as erreur:  # pragma: no cover - dépend de l'environnement
    raise SystemExit(
        "CustomTkinter n'est pas installé.\n"
        "Installez-le avec : python3 -m pip install -r agent/interface/requirements.txt"
    ) from erreur

from tkinter import messagebox

try:
    from .service import BibliothequeService
except ImportError:
    from service import BibliothequeService


def champ_texte_est_valide(valeur: str) -> bool:
    """Vérifie qu'un champ texte contient autre chose que des espaces."""
    return bool(valeur.strip())


class Application(ctk.CTk):
    """Fenêtre principale : menu à gauche, liste au centre, formulaire à droite."""

    SECTIONS = ("Livres", "Utilisateurs", "Emprunts", "Retours", "Statistiques")

    def __init__(self):
        """Initialise la fenêtre, le service C++ et les panneaux."""
        super().__init__()
        self.title("Bibliothèque")
        self.geometry("1250x760")
        self.minsize(1050, 650)

        self.service = BibliothequeService()
        self.section = "Livres"
        self.selection: str | None = None
        self.champs: dict[str, ctk.CTkEntry | ctk.CTkComboBox] = {}
        self.valeurs_choix: dict[str, dict[str, str]] = {}
        self.boutons_menu: dict[str, ctk.CTkButton] = {}

        self._construire_interface()
        self._changer_section("Livres")

        statistiques = self.service.statistiques()
        self.afficher_message(
            f"{statistiques['total_livres']} livre(s) et "
            f"{statistiques['utilisateurs']} utilisateur(s) chargés."
        )

    # ------------------------------------------------------------------
    # Construction de l'interface
    # ------------------------------------------------------------------
    def _construire_interface(self):
        """Prépare la grille et construit les trois panneaux."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._construire_menu()
        self._construire_centre()
        self._construire_panneau_droit()

    def _construire_menu(self):
        """Crée le menu de gauche avec les cinq sections."""
        menu = ctk.CTkFrame(self, width=190, corner_radius=0)
        menu.grid(row=0, column=0, sticky="nsew")
        menu.grid_propagate(False)

        titre = ctk.CTkLabel(
            menu,
            text="Bibliothèque",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w",
        )
        titre.pack(fill="x", padx=20, pady=(28, 4))

        sous_titre = ctk.CTkLabel(
            menu,
            text="Gestion des livres et des emprunts",
            font=ctk.CTkFont(size=12),
            wraplength=150,
            justify="left",
            anchor="w",
        )
        sous_titre.pack(fill="x", padx=20, pady=(0, 24))

        for section in self.SECTIONS:
            bouton = ctk.CTkButton(
                menu,
                text=section,
                anchor="w",
                height=38,
                fg_color="transparent",
                command=lambda nom=section: self._changer_section(nom),
            )
            bouton.pack(fill="x", padx=12, pady=3)
            self.boutons_menu[section] = bouton

    def _construire_centre(self):
        """Crée la zone centrale avec le titre et la liste défilante."""
        centre = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        centre.grid(row=0, column=1, sticky="nsew", padx=12, pady=12)
        centre.grid_columnconfigure(0, weight=1)
        centre.grid_rowconfigure(1, weight=1)

        self.titre_liste = ctk.CTkLabel(
            centre,
            text="Livres",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        self.titre_liste.grid(row=0, column=0, sticky="ew", padx=6, pady=(4, 8))

        self.liste_frame = ctk.CTkScrollableFrame(centre)
        self.liste_frame.grid(row=1, column=0, sticky="nsew")

    def _construire_panneau_droit(self):
        """Crée le formulaire, les boutons et le label de message."""
        droite = ctk.CTkFrame(self, width=360, corner_radius=0)
        droite.grid(row=0, column=2, sticky="nsew", padx=(0, 12), pady=12)
        droite.grid_propagate(False)

        self.form_title = ctk.CTkLabel(
            droite,
            text="",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        )
        self.form_title.pack(fill="x", padx=16, pady=(18, 8))

        self.champs_frame = ctk.CTkFrame(droite, fg_color="transparent")
        self.champs_frame.pack(fill="x", padx=4, pady=4)

        boutons = ctk.CTkFrame(droite, fg_color="transparent")
        boutons.pack(fill="x", padx=12, pady=(10, 4))

        self.bouton_enregistrer = ctk.CTkButton(
            boutons, text="Ajouter", command=self._action_enregistrer
        )
        self.bouton_enregistrer.pack(fill="x", pady=4)

        self.bouton_supprimer = ctk.CTkButton(
            boutons,
            text="Supprimer",
            fg_color="#a33",
            hover_color="#822",
            command=self._action_supprimer,
        )
        self.bouton_supprimer.pack(fill="x", pady=4)

        self.bouton_actualiser = ctk.CTkButton(
            boutons,
            text="Actualiser",
            fg_color="transparent",
            border_width=1,
            command=self._action_actualiser,
        )
        self.bouton_actualiser.pack(fill="x", pady=4)

        self.message_label = ctk.CTkLabel(
            droite,
            text="",
            wraplength=320,
            justify="left",
            anchor="w",
        )
        self.message_label.pack(fill="x", padx=16, pady=(10, 16))

    # ------------------------------------------------------------------
    # Navigation et formulaire
    # ------------------------------------------------------------------
    def _changer_section(self, section: str):
        """Affiche une section et réinitialise la sélection."""
        self.section = section
        self.selection = None

        for nom, bouton in self.boutons_menu.items():
            bouton.configure(
                fg_color=("gray75", "gray25") if nom == section else "transparent"
            )

        self._construire_formulaire()
        self.rafraichir_affichage()

    def _construire_formulaire(self):
        """Crée le formulaire adapté à la section courante."""
        for widget in self.champs_frame.winfo_children():
            widget.destroy()
        self.champs.clear()
        self.valeurs_choix.clear()
        self.bouton_enregistrer.configure(state="normal", text="Ajouter")
        self.bouton_supprimer.configure(state="disabled")

        if self.section == "Livres":
            livre = self._livre_selectionne()
            self.form_title.configure(
                text="Modifier le livre" if livre else "Ajouter un livre"
            )
            self._ajouter_champ("titre", "Titre", livre["titre"] if livre else "")
            self._ajouter_champ("auteur", "Auteur", livre["auteur"] if livre else "")
            self._ajouter_champ(
                "isbn",
                "ISBN",
                livre["isbn"] if livre else "",
                lecture=livre is not None,
            )
            if livre:
                self.bouton_enregistrer.configure(text="Enregistrer")
                self.bouton_supprimer.configure(state="normal")

        elif self.section == "Utilisateurs":
            utilisateur = self._utilisateur_selectionne()
            self.form_title.configure(
                text="Modifier l'utilisateur" if utilisateur else "Ajouter un utilisateur"
            )
            self._ajouter_champ(
                "nom", "Nom", utilisateur["nom"] if utilisateur else ""
            )
            self._ajouter_champ(
                "identifiant",
                "Identifiant",
                utilisateur["identifiant"] if utilisateur else "",
                lecture=utilisateur is not None,
            )
            if utilisateur:
                self.bouton_enregistrer.configure(text="Enregistrer")
                self.bouton_supprimer.configure(state="normal")

        elif self.section == "Emprunts":
            self.form_title.configure(text="Nouvel emprunt")
            choix_utilisateurs = {
                f"{utilisateur['nom']} ({utilisateur['identifiant']})": utilisateur[
                    "identifiant"
                ]
                for utilisateur in self.service.utilisateurs()
            }
            choix_livres = {
                f"{livre['titre']} ({livre['isbn']})": livre["isbn"]
                for livre in self.service.livres_disponibles()
            }
            self._ajouter_combobox(
                "utilisateur", "Utilisateur", choix_utilisateurs, "Aucun utilisateur"
            )
            self._ajouter_combobox(
                "livre", "Livre disponible", choix_livres, "Aucun livre disponible"
            )
            self.bouton_enregistrer.configure(
                text="Emprunter",
                state="normal" if choix_utilisateurs and choix_livres else "disabled",
            )

        elif self.section == "Retours":
            self.form_title.configure(text="Retour d'un livre")
            choix_livres = {
                f"{livre['titre']} ({livre['isbn']}) - {livre['emprunteur']}": livre[
                    "isbn"
                ]
                for livre in self.service.livres_empruntes()
            }
            self._ajouter_combobox(
                "livre", "Livre emprunté", choix_livres, "Aucun livre emprunté"
            )
            self.bouton_enregistrer.configure(
                text="Retourner",
                state="normal" if choix_livres else "disabled",
            )

        elif self.section == "Statistiques":
            self.form_title.configure(text="Statistiques")
            statistiques = self.service.statistiques()
            lignes = (
                ("Livres au total", statistiques["total_livres"]),
                ("Livres disponibles", statistiques["disponibles"]),
                ("Livres empruntés", statistiques["empruntes"]),
                ("Utilisateurs", statistiques["utilisateurs"]),
            )
            for libelle, valeur in lignes:
                texte = ctk.CTkLabel(
                    self.champs_frame,
                    text=f"{libelle} : {valeur}",
                    anchor="w",
                    font=ctk.CTkFont(size=14),
                )
                texte.pack(fill="x", padx=12, pady=4)
            self.bouton_enregistrer.configure(state="disabled", text="Aucune action")
            self.bouton_supprimer.configure(state="disabled")

    def _ajouter_champ(
        self, cle: str, libelle: str, valeur: str = "", lecture: bool = False
    ):
        """Ajoute un champ de saisie étiqueté au formulaire."""
        etiquette = ctk.CTkLabel(self.champs_frame, text=libelle, anchor="w")
        etiquette.pack(fill="x", padx=12, pady=(8, 0))

        entree = ctk.CTkEntry(self.champs_frame)
        entree.pack(fill="x", padx=12, pady=(2, 4))
        if valeur:
            entree.insert(0, valeur)
        if lecture:
            entree.configure(state="disabled")

        self.champs[cle] = entree

    def _ajouter_combobox(
        self, cle: str, libelle: str, choix: dict[str, str], valeur_vide: str
    ):
        """Ajoute une liste déroulante étiquetée au formulaire."""
        etiquette = ctk.CTkLabel(self.champs_frame, text=libelle, anchor="w")
        etiquette.pack(fill="x", padx=12, pady=(8, 0))

        valeurs = list(choix.keys()) or [valeur_vide]
        combo = ctk.CTkComboBox(self.champs_frame, values=valeurs)
        combo.pack(fill="x", padx=12, pady=(2, 4))
        combo.set(valeurs[0])

        self.valeurs_choix[cle] = choix
        self.champs[cle] = combo

    # ------------------------------------------------------------------
    # Affichage de la liste
    # ------------------------------------------------------------------
    def rafraichir_affichage(self, recharger: bool = False):
        """Redessine la liste. ``recharger=True`` relit aussi les fichiers."""
        if recharger:
            ok, message = self.service.charger()
            self.afficher_message(message, erreur=not ok)

        for widget in self.liste_frame.winfo_children():
            widget.destroy()

        if self.section == "Livres":
            livres = self.service.livres()
            self.titre_liste.configure(text=f"Livres ({len(livres)})")
            if not livres:
                self._afficher_liste_vide("Aucun livre enregistré.")
                return
            for livre in livres:
                statut = (
                    "Disponible"
                    if livre["disponible"]
                    else f"Emprunté par {livre['emprunteur']}"
                )
                texte = (
                    f"{livre['titre']} - {livre['auteur']}\n"
                    f"ISBN {livre['isbn']} · {statut}"
                )
                self._ajouter_ligne(
                    texte,
                    commande=lambda isbn=livre["isbn"]: self._selectionner(isbn),
                    selectionne=self.selection == livre["isbn"],
                )

        elif self.section == "Utilisateurs":
            utilisateurs = self.service.utilisateurs()
            self.titre_liste.configure(text=f"Utilisateurs ({len(utilisateurs)})")
            if not utilisateurs:
                self._afficher_liste_vide("Aucun utilisateur enregistré.")
                return
            for utilisateur in utilisateurs:
                texte = (
                    f"{utilisateur['nom']} ({utilisateur['identifiant']})\n"
                    f"{utilisateur['emprunts']} emprunt(s) en cours"
                )
                self._ajouter_ligne(
                    texte,
                    commande=lambda identifiant=utilisateur[
                        "identifiant"
                    ]: self._selectionner(identifiant),
                    selectionne=self.selection == utilisateur["identifiant"],
                )

        elif self.section == "Emprunts":
            livres = self.service.livres_empruntes()
            self.titre_liste.configure(text=f"Emprunts en cours ({len(livres)})")
            if not livres:
                self._afficher_liste_vide("Aucun emprunt en cours.")
                return
            for livre in livres:
                texte = (
                    f"{livre['titre']} - {livre['auteur']}\n"
                    f"ISBN {livre['isbn']} · Emprunté par {livre['emprunteur']}"
                )
                self._ajouter_ligne(texte)

        elif self.section == "Retours":
            livres = self.service.livres_empruntes()
            self.titre_liste.configure(text=f"Livres à retourner ({len(livres)})")
            if not livres:
                self._afficher_liste_vide("Aucun livre à retourner.")
                return
            for livre in livres:
                texte = (
                    f"{livre['titre']} - {livre['auteur']}\n"
                    f"ISBN {livre['isbn']} · Emprunté par {livre['emprunteur']}"
                )
                self._ajouter_ligne(texte)

        elif self.section == "Statistiques":
            self.titre_liste.configure(text="Statistiques")
            statistiques = self.service.statistiques()
            self._ajouter_statistique("Livres au total", statistiques["total_livres"])
            self._ajouter_statistique(
                "Livres disponibles", statistiques["disponibles"]
            )
            self._ajouter_statistique(
                "Livres empruntés", statistiques["empruntes"]
            )
            self._ajouter_statistique("Utilisateurs", statistiques["utilisateurs"])

    def _ajouter_ligne(self, texte: str, commande=None, selectionne: bool = False):
        """Ajoute une ligne cliquable dans la liste centrale."""
        bouton = ctk.CTkButton(
            self.liste_frame,
            text=texte,
            anchor="w",
            height=58,
            fg_color=("#3a7ebf", "#1f538d") if selectionne else "transparent",
            hover_color=("gray75", "gray30"),
            command=commande,
        )
        bouton.pack(fill="x", padx=6, pady=4)

    def _afficher_liste_vide(self, message: str):
        """Affiche un message quand la liste est vide."""
        label = ctk.CTkLabel(self.liste_frame, text=message, anchor="w")
        label.pack(fill="x", padx=12, pady=12)

    def _ajouter_statistique(self, libelle: str, valeur: int):
        """Affiche une statistique sous forme de carte."""
        carte = ctk.CTkFrame(self.liste_frame, corner_radius=8)
        carte.pack(fill="x", padx=6, pady=4)
        ctk.CTkLabel(carte, text=libelle, anchor="w").pack(
            fill="x", padx=12, pady=(8, 0)
        )
        ctk.CTkLabel(
            carte,
            text=str(valeur),
            anchor="w",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(fill="x", padx=12, pady=(0, 8))

    # ------------------------------------------------------------------
    # Sélection et actions
    # ------------------------------------------------------------------
    def _livre_selectionne(self) -> dict[str, object] | None:
        """Retourne le livre sélectionné ou ``None``."""
        if not self.selection:
            return None
        for livre in self.service.livres():
            if livre["isbn"] == self.selection:
                return livre
        return None

    def _utilisateur_selectionne(self) -> dict[str, object] | None:
        """Retourne l'utilisateur sélectionné ou ``None``."""
        if not self.selection:
            return None
        for utilisateur in self.service.utilisateurs():
            if utilisateur["identifiant"] == self.selection:
                return utilisateur
        return None

    def _selectionner(self, identifiant: str):
        """Sélectionne un élément et met à jour le formulaire."""
        self.selection = identifiant
        self._construire_formulaire()
        self.rafraichir_affichage()

    def _valeur(self, cle: str) -> str:
        """Retourne le texte nettoyé d'un champ, ou une chaîne vide."""
        widget = self.champs.get(cle)
        if widget is None:
            return ""
        valeur = widget.get().strip()
        return valeur if champ_texte_est_valide(valeur) else ""

    def _choix(self, cle: str) -> str | None:
        """Retourne la clé C++ associée à un choix de liste déroulante."""
        return self.valeurs_choix.get(cle, {}).get(self._valeur(cle))

    def _action_enregistrer(self):
        """Ajoute ou modifie l'élément selon la section."""
        if self.section == "Livres":
            if self.selection:
                ok, message = self.service.modifier_livre(
                    self.selection, self._valeur("titre"), self._valeur("auteur")
                )
            else:
                ok, message = self.service.ajouter_livre(
                    self._valeur("titre"),
                    self._valeur("auteur"),
                    self._valeur("isbn"),
                )
                if ok:
                    self.selection = None

        elif self.section == "Utilisateurs":
            if self.selection:
                ok, message = self.service.modifier_utilisateur(
                    self.selection, self._valeur("nom")
                )
            else:
                ok, message = self.service.ajouter_utilisateur(
                    self._valeur("nom"), self._valeur("identifiant")
                )
                if ok:
                    self.selection = None

        elif self.section == "Emprunts":
            utilisateur = self._choix("utilisateur")
            livre = self._choix("livre")
            if not utilisateur:
                self._terminer_action(False, "Choisissez un utilisateur.")
                return
            if not livre:
                self._terminer_action(False, "Choisissez un livre disponible.")
                return
            ok, message = self.service.emprunter(livre, utilisateur)

        elif self.section == "Retours":
            livre = self._choix("livre")
            if not livre:
                self._terminer_action(False, "Choisissez un livre emprunté.")
                return
            ok, message = self.service.retourner(livre)

        else:
            return

        self._terminer_action(ok, message)

    def _action_supprimer(self):
        """Supprime l'élément sélectionné après confirmation."""
        if not self.selection:
            self._terminer_action(False, "Sélectionnez d'abord un élément à supprimer.")
            return

        if self.section == "Livres":
            livre = self._livre_selectionne()
            nom = livre["titre"] if livre else self.selection
            if not messagebox.askyesno(
                "Confirmation", f"Supprimer le livre « {nom} » ?", parent=self
            ):
                return
            ok, message = self.service.supprimer_livre(self.selection)

        elif self.section == "Utilisateurs":
            utilisateur = self._utilisateur_selectionne()
            nom = utilisateur["nom"] if utilisateur else self.selection
            if not messagebox.askyesno(
                "Confirmation", f"Supprimer l'utilisateur « {nom} » ?", parent=self
            ):
                return
            ok, message = self.service.supprimer_utilisateur(self.selection)

        else:
            return

        if ok:
            self.selection = None
        self._terminer_action(ok, message)

    def _action_actualiser(self):
        """Recharge les fichiers puis reconstruit l'affichage."""
        self.selection = None
        self.rafraichir_affichage(recharger=True)
        self._construire_formulaire()

    def _terminer_action(self, ok: bool, message: str):
        """Affiche le résultat d'une action et rafraîchit la liste."""
        if ok:
            self.afficher_message(message)
            self._construire_formulaire()
        else:
            self.afficher_erreur(message)
        self.rafraichir_affichage()

    def afficher_message(self, texte: str, erreur: bool = False):
        """Affiche un message dans le label, en vert ou en rouge."""
        couleur = ("#b00020", "#ff6b6b") if erreur else ("#1b5e20", "#7bed9f")
        self.message_label.configure(text=texte, text_color=couleur)

    def afficher_erreur(self, texte: str):
        """Affiche une erreur dans le label et dans une popup."""
        self.afficher_message(texte, erreur=True)
        messagebox.showerror("Erreur", texte, parent=self)


def main():
    """Lance l'application CustomTkinter."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    application = Application()
    application.mainloop()


if __name__ == "__main__":
    main()
