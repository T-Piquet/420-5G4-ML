# AGENTS.md

## Périmètre
- `agent/` contient le cœur C++ de la bibliothèque, un module pybind11 et une interface Python CustomTkinter.
- Il n’y a plus d’exécutable console ni de `main.cpp` : le point d’entrée utilisateur est `ui/app.py`.
- Aucun test ni runner n’est configuré ; la vérification disponible est la compilation et des scripts Python headless.

## Build et exécution
- Depuis `agent/` : `cmake -S . -B build && cmake --build build`.
- Module pybind11 généré dans `agent/build/python/` ; `ui/app.py` ajoute ce dossier à `sys.path`.
- Dépendance UI : `python3 -m pip install -r ui/requirements.txt`, puis `python3 ui/app.py`.
- Les données sont chargées au démarrage depuis `agent/data/books.txt` et `agent/data/users.txt` ; `Recharger` recrée le `Library` avant relecture pour éviter les doublons.
- C++17 strict et `-Wall -Wextra -Wpedantic` sur la bibliothèque C++ et le module ; ne pas éditer `agent/build/`, qui contient des artefacts générés.

## Architecture
- `CMakeLists.txt` liste explicitement `CORE_SOURCES` : ajouter un `.cpp` au cœur nécessite de modifier cette liste.
- `bibliotheque_core` compile `book.cpp`, `user.cpp`, `library.cpp`, `filemanager.cpp` ; `bindings.cpp` expose `Library`, `FileManager` et des fonctions utilitaires.
- `Library` possède les `Book`/`User` via `unique_ptr` et retourne des pointeurs bruts : ne pas exposer ces pointeurs au Python ; passer par `book_lines(library)`, `book_records(library)`, `user_ids(library)` ou `user_records(library)`.
- API Python : `Library()` + getters de stats, `FileManager(books_path, users_path).load_library_data(library)`, `book_lines(library)`, `book_records(library)`, `user_ids(library)`, `user_records(library)`, `add_book(...)`, `update_book(...)`, `add_user(...)`, `update_user(...)`, `remove_user(...)`, `save_with_backup(file_manager, library)`.
- L’UI utilise trois pages `CTkFrame` dans la même fenêtre : `Accueil`, `Livres` et `Utilisateurs`. La navigation se fait via une barre supérieure de `tk.Button` classiques (`app.py`). Les pages `Livres`/`Utilisateurs` contiennent des listes custom (`BookRow`/`UserRow`, pas de `ttk.Treeview`) et un panneau détail/édition.
- Modules UI : `pages.py` (palette locale, helpers boutons, `StatusPill`, `BookRow`, `UserRow`, `section_card`, `HomePage`, `BooksPage`, `UsersPage`) et `app.py` (racine, barre de navigation). Il n’y a plus de `theme.py` ni de `widgets.py`.

## Données et persistance
- `books.txt` : `titre|auteur|isbn|1-ou-0|idEmprunteur` ; `users.txt` : `nom|idUtilisateur|isbn1,isbn2,...`.
- Les séparateurs ne sont pas échappés : l’UI rejette `|` et les retours à la ligne dans les champs.
- L’ISBN est la clé de modification ; l’UI et les bindings refusent les doublons. L’ISBN d’un livre emprunté ne peut pas changer, sinon la liste d’emprunts de l’utilisateur serait désynchronisée.
- Un livre marqué emprunté doit référencer un ID utilisateur existant ; les bindings mettent à jour `User::borrowBook` / `User::returnBook` via `Library::checkOutBook` / `Library::returnBook`.
- `save_with_backup` appelle `createBackup()` puis `saveLibraryData()` ; `createBackup()` écrase les `.backup` existants et `saveLibraryData` utilise `&&`.

## Devcontainer
- `agent/.devcontainer` fournit CMake 3.22.2, pybind11 et Tk ; `customtkinter` s’installe via `ui/requirements.txt`.
- X11 est monté et `DISPLAY` est transmis, nécessaires pour lancer `ui/app.py`.
