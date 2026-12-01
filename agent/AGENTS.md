# AGENTS.md

## Périmètre
- `agent/` contient le cœur C++ de la bibliothèque, un module pybind11 et une interface Python CustomTkinter.
- Il n’y a plus d’exécutable console ni de `main.cpp` : le point d’entrée utilisateur est `ui/app.py`.
- Aucun test ni runner n’est configuré ; la vérification disponible est la compilation et un import Python du module.

## Build et exécution
- Depuis `agent/` : `cmake -S . -B build && cmake --build build`.
- Module pybind11 généré dans `agent/build/python/` ; `ui/app.py` ajoute ce dossier à `sys.path`.
- Dépendance UI : `python3 -m pip install -r ui/requirements.txt`, puis `python3 ui/app.py`.
- Le bouton `Charger` lit toujours `agent/data/books.txt` et `agent/data/users.txt` ; il n’y a pas de sauvegarde, pour ne pas écraser les exemples.
- C++17 strict et `-Wall -Wextra -Wpedantic` sur la bibliothèque C++ et le module ; ne pas éditer `agent/build/`, qui contient des artefacts générés.

## Architecture
- `CMakeLists.txt` liste explicitement `CORE_SOURCES` : ajouter un `.cpp` au cœur nécessite de modifier cette liste.
- `bibliotheque_core` compile `book.cpp`, `user.cpp`, `library.cpp`, `filemanager.cpp` ; `bindings.cpp` expose `Library`, `FileManager` et `book_lines`.
- `Library` possède les `Book`/`User` via `unique_ptr` et retourne des pointeurs bruts : ne pas exposer ces pointeurs au Python, utiliser `book_lines(library)`.
- API Python : `Library()` + getters de stats, `FileManager(books_path, users_path).load_library_data(library)`, `book_lines(library)`.

## Données et persistance
- `books.txt` : `titre|auteur|isbn|1-ou-0|idEmprunteur` ; `users.txt` : `nom|idUtilisateur|isbn1,isbn2,...`.
- Les séparateurs ne sont pas échappés ; seules les lignes vides sont ignorées et seule la valeur `1` rend un livre disponible.
- `saveLibraryData` utilise `&&` : si la sauvegarde des livres échoue, les utilisateurs ne sont pas sauvegardés.

## Devcontainer
- `agent/.devcontainer` fournit CMake 3.22.2, pybind11 et Tk ; `customtkinter` s’installe via `ui/requirements.txt`.
- X11 est monté et `DISPLAY` est transmis, nécessaires pour lancer `ui/app.py`.
