# Plan — GUI Python (pybind11 + CustomTkinter)

Interface Python pour le gestionnaire de bibliothèque C++ de `agent/`.
Pas de couche service ni de tests `unittest` : le GUI appelle directement le module C++.

## Architecture

```text
agent/
  bindings/bindings.cpp      # module pybind11, hors du GLOB CMake
  gui/
    main.py                  # fenêtre + onglets
    views/books_tab.py
    views/users_tab.py
    views/loans_tab.py
    requirements.txt
  CMakeLists.txt             # cible bibliotheque_core
  .gitignore
```

## Lot 0 — Environnement

- [x] Vérifier que le CLI C++ compile toujours (`cmake -S . -B build` puis `cmake --build build`)
- [x] Créer le venv `agent/.venv` avec `python3 -m venv .venv --system-site-packages`
- [x] Installer `customtkinter` dans le venv (`customtkinter 6.0.0`)
- [x] Vérifier les imports `customtkinter`, `tkinter` et `pybind11`
- [x] Ajouter `.venv/`, `gui/*.so` et `gui/__pycache__/` à `agent/.gitignore`

## Lot 1 — Squelette pybind11

- [x] Ajouter `pybind11_add_module(bibliotheque_core ...)` dans `CMakeLists.txt`
- [x] Compiler `book.cpp`, `user.cpp`, `library.cpp`, `filemanager.cpp` dans le module
- [x] Exclure `main.cpp` du module
- [x] Générer le module dans `agent/gui/`
- [x] Ajouter un `PYBIND11_MODULE(bibliotheque_core, m)` minimal
- [x] Vérifier que `import bibliotheque_core` fonctionne
- [x] Vérifier que le CLI C++ compile encore

## Lot 2 — Bindings `Book` / `User`

- [x] Exposer les propriétés de `Book` : titre, auteur, ISBN, disponibilité, emprunteur
- [x] Exposer les propriétés de `User` : nom, ID, livres empruntés
- [x] Renvoyer des copies, jamais les pointeurs C++
- [x] Vérifier les accents et l’encodage UTF-8

## Lot 3 — Bindings `Library` + `FileManager`

- [x] Livres : ajouter, supprimer, chercher par ISBN/titre/auteur, lister tous/disponibles
- [x] Usagers : ajouter, chercher par ID, lister
- [x] Emprunts : emprunter, retourner
- [x] Statistiques : total, disponibles, empruntés, nombre d’usagers
- [x] `FileManager` : charger, enregistrer, créer un backup
- [x] Vérifier un scénario complet ajout → emprunt → retour → suppression

## Lot 6 — Fenêtre et onglets

- [x] Créer la fenêtre `CTk` avec `CTkTabview` : **Livre**, **Usagers**, **Emprunts**
- [x] Ajouter une barre de statut : dossier de données et compteurs
- [x] Ajouter le menu `Fichier` : Enregistrer, Créer une sauvegarde, Choisir le dossier de données, Quitter
- [x] Ajouter un bouton Enregistrer
- [x] Sauvegarder automatiquement à la fermeture
- [x] Charger les données au démarrage

## Lot 7 — Onglet Livre

- [x] Afficher un tableau : titre, auteur, ISBN, statut, emprunteur
- [x] Ajouter le bouton **Ajouter** : titre, auteur, ISBN
- [x] Refuser les ISBN en double et les champs vides
- [x] Ajouter le bouton **Supprimer** avec confirmation
- [x] Refuser la suppression d’un livre emprunté
- [x] Rafraîchir après chaque action

## Lot 8 — Onglet Usagers

- [x] Afficher un tableau : nom, ID, nombre d’emprunts, ISBN empruntés
- [x] Ajouter le bouton **Ajouter** : nom + ID
- [x] Refuser les ID en double et les champs vides
- [x] Ne pas proposer de suppression d’usager (non supportée par le C++)
- [x] Rafraîchir après ajout

## Lot 9 — Onglet Emprunts

- [ ] Section Emprunter : livre disponible + usager, bouton Emprunter
- [ ] Section Retourner : livre emprunté, bouton Retourner
- [ ] Afficher un tableau des emprunts en cours
- [ ] Rafraîchir les trois onglets après chaque action
- [ ] Vérifier les cas refusés : livre déjà pris, retour d’un livre non emprunté

## Optionnel en fin de plan

- [ ] Menu `Outils > Rechercher un livre` (titre/auteur)
- [ ] Menu `Outils > Statistiques`

## Commandes

```bash
cd agent
python3 -m venv .venv --system-site-packages
.venv/bin/pip install customtkinter
cmake -S . -B build -Dpybind11_DIR=/usr/lib/cmake/pybind11
cmake --build build
.venv/bin/python -m gui.main
```

## Points de vigilance

- Le module doit être compilé avec le même Python 3.13 que le venv.
- `bindings.cpp` doit rester dans un sous-dossier pour ne pas être ajouté au CLI par le `GLOB`.
- Le GUI nécessite un affichage X11.
- Les fichiers d’exemple `agent/data` ne doivent pas être modifiés pendant les essais ; utiliser une copie.
