"""Interface graphique (customTkinter) du système de gestion de bibliothèque.

Remplace le menu console de main.cpp. Toute la logique (livres, utilisateurs,
emprunts, fichiers) reste en C++ et est appelée via le module pybind11
`bibliotheque_cpp` compilé par CMake.

Lancement (depuis la racine du projet) :
    python gui/app.py [--data-dir data]
"""

import argparse
import io
import os
import sys
from contextlib import redirect_stdout
from pathlib import Path
from tkinter import messagebox, ttk

import customtkinter as ctk

DOSSIER_GUI = Path(__file__).resolve().parent
RACINE_PROJET = DOSSIER_GUI.parent
sys.path.insert(0, str(DOSSIER_GUI))

try:
    import bibliotheque_cpp as cpp
except ImportError as erreur:
    sys.exit(
        "Module C++ introuvable. Compilez-le d'abord :\n"
        "  cmake -B build -Dpybind11_DIR=$(python -m pybind11 --cmakedir)\n"
        "  cmake --build build\n"
        f"({erreur})"
    )


def appel_cpp(fonction, *args):
    """Appelle une fonction C++ et récupère ce qu'elle affiche avec cout."""
    tampon = io.StringIO()
    with redirect_stdout(tampon):
        resultat = fonction(*args)
    return resultat, tampon.getvalue().strip()


class Tableau(ttk.Treeview):
    """Treeview avec en-têtes et barre de défilement."""

    def __init__(self, parent, colonnes, largeurs):
        cadre = ctk.CTkFrame(parent, fg_color="transparent")
        super().__init__(cadre, columns=colonnes, show="headings", selectmode="browse")
        for colonne, largeur in zip(colonnes, largeurs):
            self.heading(colonne, text=colonne)
            self.column(colonne, width=largeur, anchor="w")
        defilement = ctk.CTkScrollbar(cadre, command=self.yview)
        self.configure(yscrollcommand=defilement.set)
        super().pack(side="left", fill="both", expand=True)
        defilement.pack(side="right", fill="y")
        self.cadre = cadre

    def remplir(self, lignes):
        self.delete(*self.get_children())
        for ligne in lignes:
            self.insert("", "end", values=ligne)

    def selection_valeurs(self):
        selection = self.selection()
        return self.item(selection[0], "values") if selection else None


class Application(ctk.CTk):
    def __init__(self, dossier_donnees):
        super().__init__()
        self.title("Système de gestion de bibliothèque personnelle")
        self.geometry("1050x640")
        self.minsize(900, 560)

        self.dossier_donnees = dossier_donnees
        fichier_livres = str(dossier_donnees / "books.txt") if dossier_donnees else ""
        fichier_users = str(dossier_donnees / "users.txt") if dossier_donnees else ""

        self.bibliotheque = cpp.Library()
        self.fichiers = cpp.FileManager(fichier_livres, fichier_users)

        self._style_tableaux()
        self._barre_haut()
        self._onglets()
        self._barre_etat()

        _, message = appel_cpp(self.fichiers.load_library_data, self.bibliotheque)
        self.statut(message.replace("\n", " — ") or "Données chargées.")
        self.rafraichir()

        self.protocol("WM_DELETE_WINDOW", self.quitter)

    # ------------------------------------------------------------------ mise en page
    def _style_tableaux(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        sombre = ctk.get_appearance_mode() == "Dark"
        fond = "#2b2b2b" if sombre else "#ffffff"
        texte = "#e8e8e8" if sombre else "#1a1a1a"
        style.configure("Treeview", background=fond, fieldbackground=fond,
                        foreground=texte, rowheight=26, borderwidth=0)
        style.configure("Treeview.Heading", font=("TkDefaultFont", 10, "bold"))
        style.map("Treeview", background=[("selected", "#1f6aa5")],
                  foreground=[("selected", "#ffffff")])

    def _barre_haut(self):
        barre = ctk.CTkFrame(self, corner_radius=0)
        barre.pack(fill="x")
        ctk.CTkLabel(barre, text="📚 Ma bibliothèque",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(side="left", padx=14, pady=10)
        texte_dossier = f"Données : {self.dossier_donnees}" if self.dossier_donnees \
            else "Aucun répertoire de données (pas de sauvegarde)"
        ctk.CTkLabel(barre, text=texte_dossier, text_color="gray").pack(side="left", padx=10)
        ctk.CTkButton(barre, text="Créer une copie de sauvegarde", width=200,
                      command=self.creer_backup).pack(side="right", padx=(6, 14))
        ctk.CTkButton(barre, text="Sauvegarder", width=120,
                      command=self.sauvegarder).pack(side="right", padx=6)

    def _onglets(self):
        self.onglets = ctk.CTkTabview(self)
        self.onglets.pack(fill="both", expand=True, padx=12, pady=(6, 0))
        self._onglet_livres(self.onglets.add("Livres"))
        self._onglet_utilisateurs(self.onglets.add("Utilisateurs"))
        self._onglet_emprunts(self.onglets.add("Emprunts"))
        self._onglet_statistiques(self.onglets.add("Statistiques"))

    def _barre_etat(self):
        self.etat = ctk.CTkLabel(self, text="", anchor="w", text_color="gray")
        self.etat.pack(fill="x", padx=16, pady=6)

    def _onglet_livres(self, onglet):
        # Recherche (options 3, 4, 5, 6 du menu console)
        recherche = ctk.CTkFrame(onglet, fg_color="transparent")
        recherche.pack(fill="x", pady=(0, 8))
        self.critere = ctk.CTkSegmentedButton(recherche, values=["Titre", "Auteur"],
                                              command=lambda _: self.rafraichir_livres())
        self.critere.set("Titre")
        self.critere.pack(side="left")
        self.texte_recherche = ctk.CTkEntry(recherche, placeholder_text="Rechercher…", width=280)
        self.texte_recherche.pack(side="left", padx=8)
        self.texte_recherche.bind("<KeyRelease>", lambda _: self.rafraichir_livres())
        self.disponibles_seulement = ctk.CTkCheckBox(recherche, text="Disponibles seulement",
                                                     command=self.rafraichir_livres)
        self.disponibles_seulement.pack(side="left", padx=8)

        contenu = ctk.CTkFrame(onglet, fg_color="transparent")
        contenu.pack(fill="both", expand=True)

        self.tableau_livres = Tableau(contenu, ("Titre", "Auteur", "ISBN", "Disponible", "Emprunteur"),
                                      (240, 180, 130, 80, 90))
        self.tableau_livres.cadre.pack(side="left", fill="both", expand=True)

        # Ajout / suppression (options 1 et 2)
        formulaire = ctk.CTkFrame(contenu, width=260)
        formulaire.pack(side="right", fill="y", padx=(10, 0))
        ctk.CTkLabel(formulaire, text="Ajouter un livre",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(pady=(12, 8), padx=14)
        self.champ_titre = ctk.CTkEntry(formulaire, placeholder_text="Titre", width=220)
        self.champ_auteur = ctk.CTkEntry(formulaire, placeholder_text="Auteur", width=220)
        self.champ_isbn = ctk.CTkEntry(formulaire, placeholder_text="ISBN", width=220)
        for champ in (self.champ_titre, self.champ_auteur, self.champ_isbn):
            champ.pack(pady=4, padx=14)
        ctk.CTkButton(formulaire, text="Ajouter", command=self.ajouter_livre).pack(pady=(8, 20))
        ctk.CTkButton(formulaire, text="Supprimer le livre sélectionné", fg_color="#a83232",
                      hover_color="#7d2525", command=self.supprimer_livre).pack(pady=4, padx=14)

    def _onglet_utilisateurs(self, onglet):
        contenu = ctk.CTkFrame(onglet, fg_color="transparent")
        contenu.pack(fill="both", expand=True)
        self.tableau_users = Tableau(contenu, ("ID", "Nom", "Livres empruntés", "ISBN"),
                                     (90, 220, 120, 300))
        self.tableau_users.cadre.pack(side="left", fill="both", expand=True)

        # Ajout d'un utilisateur (option 7)
        formulaire = ctk.CTkFrame(contenu, width=260)
        formulaire.pack(side="right", fill="y", padx=(10, 0))
        ctk.CTkLabel(formulaire, text="Ajouter un utilisateur",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(pady=(12, 8), padx=14)
        self.champ_nom = ctk.CTkEntry(formulaire, placeholder_text="Nom", width=220)
        self.champ_nom.pack(pady=4, padx=14)
        self.champ_id = ctk.CTkEntry(formulaire, placeholder_text="ID (ex. : USR011)", width=220)
        self.champ_id.pack(pady=4, padx=14)
        ctk.CTkButton(formulaire, text="Ajouter", command=self.ajouter_utilisateur).pack(pady=8)

    def _onglet_emprunts(self, onglet):
        # Emprunter (option 9)
        emprunt = ctk.CTkFrame(onglet)
        emprunt.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(emprunt, text="Emprunter un livre",
                     font=ctk.CTkFont(size=15, weight="bold")).grid(row=0, column=0, columnspan=3,
                                                                     sticky="w", padx=14, pady=(12, 6))
        ctk.CTkLabel(emprunt, text="Livre disponible").grid(row=1, column=0, sticky="w", padx=14)
        ctk.CTkLabel(emprunt, text="Utilisateur").grid(row=1, column=1, sticky="w", padx=14)
        self.choix_livre_dispo = ctk.CTkComboBox(emprunt, width=420, values=[])
        self.choix_livre_dispo.grid(row=2, column=0, padx=14, pady=(2, 14))
        self.choix_utilisateur = ctk.CTkComboBox(emprunt, width=260, values=[])
        self.choix_utilisateur.grid(row=2, column=1, padx=14, pady=(2, 14))
        ctk.CTkButton(emprunt, text="Emprunter", command=self.emprunter).grid(row=2, column=2,
                                                                             padx=14, pady=(2, 14))

        # Retourner (option 10)
        retour = ctk.CTkFrame(onglet)
        retour.pack(fill="x")
        ctk.CTkLabel(retour, text="Retourner un livre",
                     font=ctk.CTkFont(size=15, weight="bold")).grid(row=0, column=0, columnspan=2,
                                                                     sticky="w", padx=14, pady=(12, 6))
        ctk.CTkLabel(retour, text="Livre emprunté").grid(row=1, column=0, sticky="w", padx=14)
        self.choix_livre_emprunte = ctk.CTkComboBox(retour, width=420, values=[])
        self.choix_livre_emprunte.grid(row=2, column=0, padx=14, pady=(2, 14))
        ctk.CTkButton(retour, text="Retourner", command=self.retourner).grid(row=2, column=1,
                                                                            padx=14, pady=(2, 14))

    def _onglet_statistiques(self, onglet):
        # Statistiques (option 11)
        grille = ctk.CTkFrame(onglet, fg_color="transparent")
        grille.pack(pady=30)
        self.valeurs_stats = {}
        for i, libelle in enumerate(["Total des livres", "Livres disponibles",
                                     "Livres empruntés", "Utilisateurs"]):
            carte = ctk.CTkFrame(grille, width=200, height=120)
            carte.grid(row=0, column=i, padx=10)
            carte.grid_propagate(False)
            valeur = ctk.CTkLabel(carte, text="0", font=ctk.CTkFont(size=36, weight="bold"))
            valeur.place(relx=0.5, rely=0.4, anchor="center")
            ctk.CTkLabel(carte, text=libelle, text_color="gray").place(relx=0.5, rely=0.78,
                                                                        anchor="center")
            self.valeurs_stats[libelle] = valeur

    # ------------------------------------------------------------------ affichage
    def statut(self, texte):
        self.etat.configure(text=texte)

    @staticmethod
    def libelle_livre(livre):
        return f"{livre.get_isbn()} — {livre.get_title()} ({livre.get_author()})"

    def rafraichir_livres(self):
        texte = self.texte_recherche.get().strip()
        if texte and self.critere.get() == "Auteur":
            livres = self.bibliotheque.search_books_by_author(texte)
        elif texte:
            livres = self.bibliotheque.search_books_by_title(texte)
        else:
            livres = self.bibliotheque.get_all_books()
        if self.disponibles_seulement.get():
            livres = [livre for livre in livres if livre.is_available()]
        self.tableau_livres.remplir(
            (livre.get_title(), livre.get_author(), livre.get_isbn(),
             "Oui" if livre.is_available() else "Non", livre.get_borrower())
            for livre in livres)

    def rafraichir(self):
        self.rafraichir_livres()

        utilisateurs = self.bibliotheque.get_all_users()
        self.tableau_users.remplir(
            (u.get_user_id(), u.get_name(), u.get_number_of_borrowed_books(),
             ", ".join(u.get_borrowed_books()))
            for u in utilisateurs)

        tous = self.bibliotheque.get_all_books()
        disponibles = [self.libelle_livre(l) for l in tous if l.is_available()]
        empruntes = [self.libelle_livre(l) for l in tous if not l.is_available()]
        noms = [f"{u.get_user_id()} — {u.get_name()}" for u in utilisateurs]
        for combo, valeurs in ((self.choix_livre_dispo, disponibles),
                               (self.choix_livre_emprunte, empruntes),
                               (self.choix_utilisateur, noms)):
            combo.configure(values=valeurs)
            combo.set(valeurs[0] if valeurs else "")

        stats = {
            "Total des livres": self.bibliotheque.get_total_books(),
            "Livres disponibles": self.bibliotheque.get_available_book_count(),
            "Livres empruntés": self.bibliotheque.get_checked_out_book_count(),
            "Utilisateurs": len(utilisateurs),
        }
        for libelle, valeur in stats.items():
            self.valeurs_stats[libelle].configure(text=str(valeur))

    # ------------------------------------------------------------------ actions
    def ajouter_livre(self):
        titre = self.champ_titre.get().strip()
        auteur = self.champ_auteur.get().strip()
        isbn = self.champ_isbn.get().strip()
        if not (titre and auteur and isbn):
            messagebox.showwarning("Champs manquants", "Le titre, l'auteur et l'ISBN sont obligatoires.")
            return
        if "|" in titre + auteur + isbn:
            messagebox.showwarning("Caractère interdit", "Le caractère « | » n'est pas permis.")
            return
        if self.bibliotheque.find_book_by_isbn(isbn) is not None:
            messagebox.showerror("ISBN existant", f"Un livre avec l'ISBN {isbn} existe déjà.")
            return
        self.bibliotheque.add_book(cpp.Book(titre, auteur, isbn))
        for champ in (self.champ_titre, self.champ_auteur, self.champ_isbn):
            champ.delete(0, "end")
        self.statut(f"Livre ajouté : {titre}")
        self.rafraichir()

    def supprimer_livre(self):
        valeurs = self.tableau_livres.selection_valeurs()
        if not valeurs:
            messagebox.showinfo("Aucune sélection", "Sélectionnez un livre dans la liste.")
            return
        titre, isbn = valeurs[0], valeurs[2]
        if not messagebox.askyesno("Supprimer", f"Supprimer « {titre} » ?"):
            return
        if self.bibliotheque.remove_book(isbn):
            self.statut(f"Livre supprimé : {titre}")
        else:
            self.statut("Livre non trouvé.")
        self.rafraichir()

    def ajouter_utilisateur(self):
        nom = self.champ_nom.get().strip()
        identifiant = self.champ_id.get().strip()
        if not nom or not identifiant:
            messagebox.showwarning("Champs manquants", "Le nom et l'ID sont obligatoires.")
            return
        if "|" in nom + identifiant or "," in identifiant:
            messagebox.showwarning("Caractère interdit", "Les caractères « | » et « , » ne sont pas permis.")
            return
        if self.bibliotheque.find_user_by_id(identifiant) is not None:
            messagebox.showerror("ID existant", f"Un utilisateur avec l'ID {identifiant} existe déjà.")
            return
        self.bibliotheque.add_user(cpp.User(nom, identifiant))
        self.champ_nom.delete(0, "end")
        self.champ_id.delete(0, "end")
        self.statut(f"Utilisateur ajouté : {nom} — ID : {identifiant}")
        self.rafraichir()

    def emprunter(self):
        livre = self.choix_livre_dispo.get()
        utilisateur = self.choix_utilisateur.get()
        if not livre or not utilisateur:
            messagebox.showinfo("Emprunt", "Choisissez un livre disponible et un utilisateur.")
            return
        isbn = livre.split(" — ")[0]
        identifiant = utilisateur.split(" — ")[0]
        if self.bibliotheque.check_out_book(isbn, identifiant):
            self.statut(f"Livre {isbn} emprunté par {identifiant}.")
        else:
            messagebox.showerror("Emprunt impossible",
                                 "Vérifiez l'ISBN, l'ID utilisateur et la disponibilité du livre.")
        self.rafraichir()

    def retourner(self):
        livre = self.choix_livre_emprunte.get()
        if not livre:
            messagebox.showinfo("Retour", "Aucun livre emprunté.")
            return
        isbn = livre.split(" — ")[0]
        if self.bibliotheque.return_book(isbn):
            self.statut(f"Livre {isbn} retourné.")
        else:
            messagebox.showerror("Retour impossible", "Ce livre n'est pas emprunté.")
        self.rafraichir()

    def sauvegarder(self):
        reussi, message = appel_cpp(self.fichiers.save_library_data, self.bibliotheque)
        if reussi:
            self.statut("Données de la bibliothèque sauvegardées avec succès !")
        else:
            messagebox.showerror("Sauvegarde", message or "Erreur lors de la sauvegarde des données.")
        return reussi

    def creer_backup(self):
        try:
            _, message = appel_cpp(self.fichiers.create_backup)
            self.statut(message or "Fichiers de sauvegarde créés.")
        except Exception as erreur:  # filesystem::copy_file échoue si le .backup existe déjà
            messagebox.showerror("Copie de sauvegarde", f"Impossible de créer la sauvegarde :\n{erreur}")

    def quitter(self):
        # Comme l'option 0 du menu console : sauvegarde avant de fermer
        if self.dossier_donnees:
            self.sauvegarder()
        self.destroy()


def main():
    parser = argparse.ArgumentParser(description="GUI de la bibliothèque personnelle")
    parser.add_argument("-d", "--data-dir", default=str(RACINE_PROJET / "data"),
                        help="répertoire contenant books.txt et users.txt (défaut : data/)")
    parser.add_argument("--sans-donnees", action="store_true",
                        help="démarrer sans répertoire de données (aucune sauvegarde)")
    args = parser.parse_args()

    dossier = None
    if not args.sans_donnees:
        dossier = Path(args.data_dir).resolve()
        if not dossier.is_dir():
            sys.exit(f"Erreur : le répertoire {dossier} n'existe pas.")

    # Les chemins relatifs (sauvegardes) partent de la racine du projet
    os.chdir(RACINE_PROJET)

    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    Application(dossier).mainloop()


if __name__ == "__main__":
    main()
