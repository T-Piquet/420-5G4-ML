# AGENTS.md

## Périmètre
- `agent/` est un projet C++ autonome : cible CMake `bibliotheque`, point d’entrée `main.cpp`.
- Aucun test ni runner n’est configuré ; la vérification disponible est la compilation.

## Build et exécution
- Depuis `agent/` : `mkdir -p build && cd build && cmake .. && make`.
- Depuis `agent/build/` : `./bibliotheque -d ../data` ; `--data-dir` est équivalent.
- La CLI n’accepte que `-d/--data-dir` ; sans `-d`, l’application démarre vide et les sauvegardes échouent.
- Le dossier `-d` doit exister et contenir `books.txt` et `users.txt` ; des exemples sont dans `agent/data/`.
- `CMakeLists.txt` glob `*.cpp` sans `CONFIGURE_DEPENDS` : relancer `cmake ..` après ajout ou suppression d’un `.cpp`.
- C++17 strict et `-Wall -Wextra -Wpedantic` ; ne pas éditer `agent/build/`, qui contient des artefacts générés.

## Architecture
- `main.cpp` gère la CLI, le menu en français et l’orchestration ; `Library` possède les `Book`/`User` via `unique_ptr`, et `FileManager` gère la persistance.
- `Library` retourne des pointeurs bruts : la propriété reste dans `Library`.
- Les contrôles de doublons ISBN/id utilisateur sont uniquement dans le menu, pas dans `Library::addBook` / `addUser`.

## Données et persistance
- `books.txt` : `titre|auteur|isbn|1-ou-0|idEmprunteur` ; `users.txt` : `nom|idUtilisateur|isbn1,isbn2,...`.
- Les séparateurs ne sont pas échappés ; seules les lignes vides sont ignorées et seule la valeur `1` rend un livre disponible.
- Quitter via le menu `0` sauvegarde ; le menu `12` sauvegarde et le menu `13` crée des fichiers `.backup`.
- `saveLibraryData` utilise `&&` : si la sauvegarde des livres échoue, les utilisateurs ne sont pas sauvegardés ; le retour est ignoré à la sortie.
- Tester sur une copie de `data/` : exécuter l’application avec les exemples peut écraser `books.txt` et `users.txt`.

## Devcontainer
- `agent/.devcontainer` utilise une base C++ Debian 13 et installe CMake 3.22.2 dans `/opt/cmake`.
- X11 est monté, `DISPLAY` est transmis et `--net=host` est activé, alors que l’application reste une console.
