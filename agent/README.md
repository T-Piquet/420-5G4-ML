# Démarrer le projet dans le devcontainer

Ouvrez le dossier `agent` dans VS Code, puis lancez la commande
**Dev Containers: Reopen in Container** depuis la palette de commandes
(`Ctrl+Shift+P`). Une fois le conteneur démarré, ouvrez un terminal et exécutez
les commandes suivantes depuis la racine du dossier `agent`:

```
cmake -S . -B build
cmake --build build
./build/bibliotheque -d ./data
```

# Répertoire data

Il contient les fichiers `books.txt` et `users.txt` utilisés pour tester
l'application. L'option `-d` permet de préciser leur répertoire.

# Interface graphique

La compilation précédente construit aussi le module Python `bibliotheque_core`
dans `build/`. Depuis le dossier `agent`, lancez l'interface :

```
python3 gui/app.py --data-dir ./data
```

Dans le devcontainer, `customtkinter` est déjà installé. Hors devcontainer,
installez-le d'abord avec `python3 -m pip install -r gui/requirements.txt`.

Le module pybind11 est chargé depuis `build/` ; le CLI et l'interface partagent
les mêmes fichiers `books.txt` et `users.txt`.
