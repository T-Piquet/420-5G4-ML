# Construire le projet
Vous pouvez utiliser un dev container de base C++ de VScode.
Le projet utilise cmake, pensez à l'inclure dans votre dev container.

Voici les lignes de commandes pour compiler le projet:
```
$ mkdir build
$ cd build
$ cmake ..
$ make
```

# Répertoire data

Il contient 2 fichiers `books.txt`et `users.txt` que vous pouvez utilisez pour tester votre code.
Pour ca il suffit de donner chemin vers le repertoire data avec l'application `bibliotheque -d <chemin verrs data>`

# Interface graphique Python (partie 3)

L'interface graphique customTkinter remplace le menu console. Le code C++ original n'est pas modifié : il est appelé depuis Python grâce à pybind11.

* `bindings.cpp` : module pybind11 `bibliotheque_cpp` qui expose `Book`, `User`, `Library` et `FileManager`.
* `gui/app.py` : interface customTkinter avec les onglets Livres (ajout, suppression, recherche par titre/auteur, filtre des disponibles), Utilisateurs, Emprunts (emprunter/retourner) et Statistiques, plus les boutons de sauvegarde.
* `CMakeLists.txt` : le code commun est compilé une seule fois (`bibliotheque_core`), puis lié au programme console et au module Python.

## Compilation

Le dev container fourni installe déjà `pybind11-dev` et `python3-tk`.

```
$ pip install customtkinter
$ cmake -B build
$ cmake --build build
```

Hors dev container (Ubuntu) : `sudo apt install python3-dev python3-tk`, puis `pip install -r requirements.txt` dans un venv et ajouter `-DPython_EXECUTABLE=<python du venv> -Dpybind11_DIR=$(python -m pybind11 --cmakedir)` à la commande `cmake`.

Le programme console est toujours produit dans `build/bibliotheque` ; le module Python est placé dans `gui/`.

## Lancement

```
$ python gui/app.py              # utilise data/ par défaut
$ python gui/app.py -d <chemin vers data>
```

Comme l'option 0 du menu console, les données sont sauvegardées à la fermeture de la fenêtre.
