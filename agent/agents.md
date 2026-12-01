# agents.md — Système de gestion de bibliothèque personnelle

> Fichier généré avec `/init` (opencode) puis maintenu à jour à chaque étape.
> **Dernière mise à jour : 2026-11-30 (remise)**

## Contexte

Atelier 3 du cours 420-5G4 (LLM agentique). Le dépôt contient déjà le TP C++ :
un gestionnaire de bibliothèque personnelle en ligne de commande. L'objectif de
cet atelier est de remplacer l'interface CLI par une **interface graphique Python
avec customTkinter**, en réutilisant la logique C++ existante via **pybind11**.

## Objectifs

1. Exposer les classes C++ (`Book`, `User`, `Library`, `FileManager`) à Python
   avec pybind11.
2. Développer une GUI customTkinter qui couvre les fonctionnalités du menu CLI :
   ajout/suppression/recherche de livres, gestion des utilisateurs, emprunts et
   retours, statistiques, sauvegarde et copie de sauvegarde.
3. Documenter la collaboration avec l'assistant IA : `agents.md` versionné et
   sessions de chat exportées dans `chatsLogs/`.

## Structure du projet

```
agent/
├── .devcontainer/          # devcontainer Debian + pybind11 + tkinter + opencode
├── data/                   # books.txt et users.txt (données de test)
├── book.h/.cpp             # modèle Livre
├── user.h/.cpp             # modèle Utilisateur
├── library.h/.cpp          # logique métier (collection de livres et d'utilisateurs)
├── filemanager.h/.cpp      # persistance (lecture/écriture des fichiers texte)
├── main.cpp                # interface CLI existante
├── CMakeLists.txt          # build CLI (+ module Python à venir)
└── agents.md               # ce fichier
```

## API C++ existante (à exposer en Python)

| Classe | Méthodes principales |
|---|---|
| `Book` | `getTitle`, `getAuthor`, `getISBN`, `getAvailability`, `getBorrowerId`, `toString` |
| `User` | `getName`, `getUserId`, `getBorrowedBooks`, `hasBorrowedBook`, `toString` |
| `Library` | `addBook`, `removeBook`, `findBookByISBN`, `searchBooksByTitle`, `searchBooksByAuthor`, `getAvailableBooks`, `getAllBooks`, `addUser`, `findUserById`, `getAllUsers`, `checkOutBook`, `returnBook`, `getTotalBooks`, `getAvailableBookCount`, `getCheckedOutBookCount` |
| `FileManager` | `saveLibraryData`, `loadLibraryData`, `createBackup`, `fileExists` |

Format de stockage (pipe) : `titre|auteur|isbn|disponible|emprunteur` et
`nom|id|isbn1,isbn2,...`.

## Environnement

- Devcontainer fourni (`agent/.devcontainer`) : Debian 13, CMake, g++, Python 3,
  `pybind11-dev`, `python3-tk`, polices.
- **opencode** est installé dans l'image (binaire dans `/usr/local/bin/opencode`).
- Modèle de l'assistant : `deepseek v4.1-flash` (Ollama Cloud). Alternatives :
  `gemma4 36B` (qualité) et `gemma4 26B` (rapidité).

## Conventions de collaboration avec l'IA

- **Planifier avant de coder** : utiliser le mode `plan` d'opencode pour toute
  fonctionnalité non triviale.
- **Petites étapes testables** : une fonctionnalité → un test → un commit.
- **Traçabilité** : exporter les sessions (`/export`) dans `chatsLogs/` et les
  committer avec le code.
- **Contexte** : `/compact` ou nouvelle session dès que l'on change de composant.
- **agents.md** : mis à jour et committé à chaque étape (état d'avancement,
  décisions, commandes).
- Versionner régulièrement en Git, avec des messages explicites.

## Décisions d'architecture (Phase 1)

- Nom du module Python : `bibliotheque_py` (l'exécutable CLI garde le nom
  `bibliotheque`).
- Les bindings renvoient des **copies** de `Book`/`User` (via `std::vector`
  converti en listes Python) pour éviter les pointeurs invalides si la
  bibliothèque est modifiée pendant l'affichage.
- Les noms Python suivent `snake_case` (`add_book`, `search_books_by_title`).
- La GUI charge les données une fois au démarrage, sauvegarde à la fermeture et
  via un bouton dédié.
- Format des dates/dossiers de chat : `chatsLogs/AAAA-MM-JJ-sujet.md`.

## Plan de travail

### Phase 1 — Planification (terminée)

- [x] Analyse du code C++ et de l'API existante
- [x] Choix de l'architecture pybind11 + customTkinter
- [x] `agents.md` créé et versionné
- [x] opencode ajouté au Dockerfile du devcontainer

### Phase 2 — Développement de la GUI

- [x] Bindings pybind11 (`bindings.cpp`) et compilation CMake
- [x] GUI customTkinter : livres (ajout, suppression, recherche)
- [x] GUI customTkinter : utilisateurs
- [x] GUI customTkinter : emprunts et retours
- [x] GUI customTkinter : statistiques, sauvegarde, copie de sauvegarde
- [x] Validation de l'interfaçage Python ↔ C++ (scripts de test en REPL)

## Commandes utiles

```bash
# Compiler le CLI
mkdir -p build && cd build && cmake .. && make

# Compiler le module Python
pip install pybind11 customtkinter
cmake -S . -B build
cmake --build build

# Lancer la GUI
python bibliotheque_gui.py --data-dir data
```

## État d'avancement

| Date | Étape | État |
|---|---|---|
| 2026-11-10 | Phase 1 : planification, agents.md, opencode dans le devcontainer | Terminé |
| 2026-11-17 | Phase 2 : bindings pybind11 + GUI livres/utilisateurs | Terminé |
| 2026-11-30 | Finalisation : emprunts, statistiques, sauvegardes et remise | Terminé |

## Notes d'implémentation (Phase 2)

- Le module `bibliotheque_py` est copié à la racine de `agent/` après compilation
  (`LIBRARY_OUTPUT_DIRECTORY` avec `$<0:>` pour éviter `Release/` sous Visual
  Studio). Les binaires (`*.pyd`, `*.so`, `build/`) sont ignorés par Git.
- `FindPython` doit être appelé avec `Development.Module` **avant**
  `pybind11_add_module`, sinon `python_add_library` est inconnu (pybind11 3.x).
- Vérification en REPL : `Library()`, `add_book`, `search_books_by_title`,
  `find_book_by_isbn` renvoient les données attendues ; la GUI a été testée
  avec `agent/data` (41 livres, 25 utilisateurs).

## Notes d'implémentation (finalisation)

- Quatre onglets : `Livres` (ajout, suppression, recherche titre/auteur),
  `Utilisateurs`, `Emprunts` (emprunt, retour, liste des livres empruntés avec
  bouton de retour), `Statistiques` (compteurs, actualisation, sauvegarde,
  copie de sauvegarde).
- Chaque mutation (livre, utilisateur, emprunt, retour) rafraîchit toutes les
  vues et les compteurs.
- `createBackup()` du C++ refuse d'écraser une sauvegarde existante
  (`std::filesystem::copy_file` sans `overwrite`) : l'exception est interceptée
  et affichée dans la barre d'état, la GUI ne plante pas.
- Tests effectués sur une copie temporaire de `data` (données réelles intactes) :
  ajout, doublon d'ISBN, recherche, ajout d'utilisateur, emprunt, double emprunt
  refusé, retour (formulaire et liste), double sauvegarde de secours, sauvegarde
  et rechargement des fichiers.

## Livrables

- [x] Code C++ original + `bindings.cpp` (interface pybind11)
- [x] `bibliotheque_gui.py` (customTkinter)
- [x] `agents.md` versionné
- [x] Sessions dans `chatsLogs/` (`.md`)
- [x] Historique Git régulier (Phase 1, Phase 2, remise)
