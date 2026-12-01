# Bibliothèque

Application de gestion d'une bibliothèque personnelle : livres, utilisateurs, emprunts et retours.
Le cœur est écrit en C++17. Il s'utilise en ligne de commande ou avec une interface graphique
(Python, customtkinter) reliée au C++ par pybind11.

Lapierre, Ian - 420-5G4-A26, Atelier 3 : LLM agentique

## Fonctionnalités

- **Livres** : liste avec statut, recherche par titre et auteur, ajout, suppression, emprunt et
  retour de plusieurs livres à la fois.
- **Utilisateurs** : liste et ajout.
- **Statistiques** : nombre d'utilisateurs, de livres disponibles et empruntés.
- **Données** : import CSV atomique (un conflit annule tout et indique la ligne fautive), export CSV,
  sauvegardes datées sans écrasement (incluent les changements non enregistrés).
- Sauvegarde automatique à la fermeture de la fenêtre.
- Détection des doublons (ISBN, titre et auteur, ID d'utilisateur) et journal d'activités (`app.log`).

## Démarrage rapide

Ouvrir le dossier dans VS Code puis **Reopen in Container** (le devcontainer fournit CMake, pybind11,
Tk et Python avec customtkinter). Depuis le dossier du projet :

```bash
./run.sh                                          # compile puis lance l'interface graphique
./build/bibliotheque -d data                       # ligne de commande
PYTHONPATH=build/python pytest -q                  # tests du service Python
```

- L'application lit et écrit `data/books.txt` et `data/users.txt` (le dossier doit exister).
  Pour essayer sans modifier les exemples : `cp -r data /tmp/lib` puis utiliser ce dossier.
- Si la fenêtre ne s'ouvre pas dans le conteneur, autoriser l'affichage sur l'hôte : `xhost +local:`.

## Architecture

```text
C++ (Book, User, Library, FileManager)  -->  bindings.cpp (pybind11)  -->  gui/service.py  -->  vues customtkinter
                  |
          main.cpp (CLI)
```

| Dossier / fichier | Rôle |
|---|---|
| `book.*`, `user.*`, `library.*`, `filemanager.*`, `logger.*` | Logique de la bibliothèque (C++) |
| `main.cpp` | Interface en ligne de commande |
| `bindings.cpp` | Module Python `bibliotheque_core` |
| `gui/` | Interface graphique : `service.py` (accès au C++), vues et dialogues |
| `gui/tests/` | Tests du service (pytest) |
| `data/` | Données d'exemple |
| `run.sh` | Compile (CLI et module Python) puis lance la GUI |

Code C++ du TP modifié : `bindings.cpp` (nouveau), `CMakeLists.txt` (cible `bibliotheque_core`) et
`filemanager.*` (import atomique, `getLastError()`, sauvegardes datées). Les autres fichiers sont inchangés.

## Documentation

Pour la correction de l'atelier :

| Document | Contenu |
|---|---|
| [docs/tkinter.md](docs/tkinter.md) | Description de l'interface (maquettes textuelles) et lien avec l'API C++ |
| [docs/cli.md](docs/cli.md) | Correspondance entre les options du menu CLI et l'API C++ |
| [docs/classes.md](docs/classes.md) | Diagramme des classes C++ |
| [PLAN.md](PLAN.md) | Plan d'implémentation de la GUI, phase par phase |
| [AGENTS.md](AGENTS.md) | Contexte du projet fourni à l'assistant IA (opencode) |
| [chatsLogs/](chatsLogs/) | Historique des échanges avec l'IA, un fichier par phase |
| [docs/tp-cpp-questions.md](docs/tp-cpp-questions.md) | Réponses aux questions du TP C++ précédent |

Historique des échanges par phase :
[AGENTS.md](chatsLogs/phase0-agents-md.md),
[planification](chatsLogs/phase0-planification-plan.md),
[phase 1 : bindings](chatsLogs/phase1-bindings.md),
[phase 2 : service et tests](chatsLogs/phase2-service-tests.md),
[phase 3 : fenêtre principale](chatsLogs/phase3-fenetre-principale.md),
[phase 4 : livres](chatsLogs/phase4-livres.md),
[phase 5 : utilisateurs et statistiques](chatsLogs/phase5-utilisateurs-statistiques.md),
[phase 6 : données](chatsLogs/phase6-donnees.md),
[phase 7 : finitions](chatsLogs/phase7-finitions.md).
