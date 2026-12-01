# AGENTS.md

## Périmètre
- Le dépôt est découpé en 3 parties : `apprentissage/` (notebooks Python), `analyse_image/` (notebooks Python), et `agent/` (partie 3, application C++ console).
- Ces instructions portent sur la partie 3, dans `agent/`. Les notebooks ne sont pas concernés.

## Compilation et exécution (depuis `agent/`)
```sh
mkdir -p build && cd build
cmake ..
make
```
- Exécutable produit : `build/bibliotheque` (nom du projet CMake).
- Toujours fournir le répertoire de données : `./build/bibliotheque -d data` (ou `--data-dir data`). Sans `-d`, les chemins de fichiers restent vides et rien n'est chargé ni sauvegardé.
- `CMakeLists.txt` utilise `file(GLOB "*.cpp")` : après ajout/suppression d'un `.cpp`, relancer `cmake ..` avant `make`.
- C++17 strict, warnings `-Wall -Wextra -Wpedantic`. Aucun test ni linter configuré : la vérification = compiler sans warning.

## Architecture (partie 3)
- `main.cpp` : point d'entrée, menu CLI, parsing de `-d/--data-dir`.
- `book.{h,cpp}` et `user.{h,cpp}` : modèles domaine, avec sérialisation `toFileFormat` / `fromFileFormat`.
- `library.{h,cpp}` : possède les livres/utilisateurs via `unique_ptr` et expose des pointeurs bruts (`Book*`, `User*`) ; gère emprunts, retours et statistiques.
- `filemanager.{h,cpp}` : persistance ; reçoit les chemins des fichiers à la construction.
- `data/` : jeux d'essai `books.txt` et `users.txt`.

## Format des données
- `books.txt` : `titre|auteur|isbn|disponible(1/0)|idEmprunteur`
- `users.txt` : `nom|idUtilisateur|isbn1,isbn2,...` (ISBN séparés par des virgules)
- Séparateur de champs `|` : ne pas l'utiliser dans les valeurs.

## Devcontainer
- Config spécifique dans `agent/.devcontainer` : montage X11 (`/tmp/.X11-unix`), `DISPLAY`, `--net=host` pour la redirection graphique ; CMake >= 3.21.
- `.vscode/settings.json` pointe déjà `cmake.sourceDirectory` vers `agent`.
