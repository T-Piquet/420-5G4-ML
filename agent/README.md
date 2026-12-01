# Système de gestion de bibliothèque personnelle

Projet du cours 420-5G4 : la logique métier est en C++ (TP existant) et
l'interface graphique en Python avec **customTkinter**, reliée au C++ par
**pybind11**. Le menu CLI original reste disponible.

## Environnement

Un devcontainer est fourni dans `.devcontainer/` (Debian, CMake, g++, Python 3,
`pybind11`, Tk, polices). Il installe aussi **opencode**, l'assistant de code
utilisé pendant l'atelier, ainsi que `curl`.

## Compiler le projet

### Application CLI

```bash
mkdir -p build
cd build
cmake ..
make
./bibliotheque -d ../data
```

### Module Python (`bibliotheque_py`)

```bash
pip install -r requirements.txt

# Configuration
cmake -S . -B build

# Linux / Makefiles
cmake --build build

# Windows / Visual Studio
cmake --build build --config Release
```

Le module compilé (`bibliotheque_py*.pyd` ou `.so`) est copié à côté de ce
README, donc `bibliotheque_gui.py` le trouve directement. Les binaires et le
répertoire `build/` sont ignorés par Git.

## Lancer l'interface graphique

```bash
python bibliotheque_gui.py --data-dir data
```

Sans `--data-dir`, le répertoire `data/` situé à côté du script est utilisé.

Fonctionnalités :

- **Livres** : ajout, suppression, recherche par titre ou auteur ;
- **Utilisateurs** : ajout et liste des emprunts en cours ;
- **Emprunts** : emprunt, retour, liste des livres empruntés ;
- **Statistiques** : compteurs, actualisation, sauvegarde et copie de
  sauvegarde.

Les données sont chargées au démarrage, sauvegardées à la fermeture et via le
bouton `Sauvegarder`.

## Répertoire data

Il contient deux fichiers `books.txt` et `users.txt` utilisés comme données de
test.

Formats :

```
titre|auteur|isbn|disponible(0/1)|emprunteur
nom|identifiant|isbn1,isbn2,...
```

## Documentation de la collaboration IA

- `agents.md` : état du projet, décisions, commandes et plan de travail.
- `chatsLogs/` : sessions opencode exportées au format Markdown.
