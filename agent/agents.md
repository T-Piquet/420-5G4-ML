# agents.md — Système de gestion de bibliothèque personnelle

Fichier de contexte pour les assistants de code IA : il résume l'état du projet pour qu'une nouvelle session puisse reprendre le travail sans relire tout le code. À mettre à jour à chaque étape importante.

## Projet

Code C++ de gestion d'une bibliothèque personnelle (livres, utilisateurs, emprunts) fourni pour l'atelier ML, partie 3.
Objectif : remplacer le menu console par une interface graphique Python (customTkinter) qui appelle la logique C++ via pybind11, **sans modifier le code C++ original**.

## Structure

| Fichier | Rôle |
|---|---|
| `book.h/.cpp` | Classe `Book` : titre, auteur, ISBN, disponibilité, ID de l'emprunteur. Format fichier `titre\|auteur\|isbn\|1/0\|emprunteur` |
| `user.h/.cpp` | Classe `User` : nom, ID, liste des ISBN empruntés. Format `nom\|ID\|isbn1,isbn2` |
| `library.h/.cpp` | Classe `Library` : possède les livres/utilisateurs (`unique_ptr`), recherche, emprunt/retour, statistiques |
| `filemanager.h/.cpp` | Chargement/sauvegarde de `books.txt` et `users.txt`, copies `.backup` |
| `main.cpp` | Menu console original (13 options), argument `-d <data>` |
| `bindings.cpp` | Module pybind11 `bibliotheque_cpp` exposant `Book`, `User`, `Library`, `FileManager` |
| `gui/app.py` | GUI customTkinter : onglets Livres, Utilisateurs, Emprunts, Statistiques |
| `data/` | Données de test (`books.txt`, `users.txt`) |
| `chatsLogs/` | Historique des échanges avec l'assistant IA |

## Compilation et exécution

```bash
# dev container : pybind11-dev et python3-tk sont déjà installés
pip install customtkinter
cmake -B build && cmake --build build
./build/bibliotheque -d data   # console
python gui/app.py              # GUI (data/ par défaut)
```

- CMake compile le code commun une fois (`bibliotheque_core`, `-fPIC`) puis le lie au programme console et au module Python.
- Le module `.so` est produit directement dans `gui/` (ignoré par git).
- Si les en-têtes Python ou pybind11 manquent, seul le programme console est compilé.

## Conventions

- C++17, `-Wall -Wextra -Wpedantic`, aucun avertissement toléré.
- Ne pas modifier les fichiers C++ originaux : tout l'interfaçage passe par `bindings.cpp`.
- Côté Python, les méthodes exposées sont en snake_case (`get_all_books`, `check_out_book`…).
- Les pointeurs retournés par `Library` utilisent `return_value_policy::reference_internal` : `Library` reste vivante tant que Python garde une référence.
- Les `cout` de `FileManager` sont redirigés vers `sys.stdout` (`scoped_ostream_redirect`) ; la GUI les affiche dans sa barre d'état.
- Le caractère `|` est interdit dans les champs (séparateur des fichiers), `,` aussi dans les ID.

## État d'avancement

- [x] Interface pybind11 (`bindings.cpp`) testée depuis Python
- [x] GUI customTkinter couvrant les 13 options du menu console
- [x] CMake : console + module Python
- [x] Documentation (README, agents.md, chatsLogs)

## Points d'attention connus

- `Library::addUser` ne vérifie pas les doublons d'ID : la GUI le fait avant l'appel (comme `main.cpp`).
- `FileManager::createBackup` lève une exception si les fichiers `.backup` existent déjà (gérée dans la GUI par un message d'erreur).
