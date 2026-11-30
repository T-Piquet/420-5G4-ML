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

# Interface graphique (CustomTkinter + pybind11)

L'interface Python se trouve dans `agent/interface/`. Elle appelle le cœur C++
(`Book`, `User`, `Library`, `FileManager`) à travers le module `bibliotheque_cpp`.

## 1. Compiler le cœur C++ et le module Python

Depuis la racine du dépôt :

```sh
cmake -S agent -B agent/build
cmake --build agent/build
```

## 2. Installer CustomTkinter

Utilisez le même interpréteur Python que celui qui lancera l'interface
(actuellement Python 3.13, comme le module compilé) :

```sh
python3 -m pip install -r agent/interface/requirements.txt
```

## 3. Lancer l'interface

```sh
python3 agent/interface/main_gui.py
```

`service.py` ajoute automatiquement `agent/build` au chemin d'import, donc la
variable `PYTHONPATH` n'est pas nécessaire pour lancer la GUI.

## Tests rapides

```sh
PYTHONPATH=agent/build python3 agent/tests/test_bindings.py
python3 agent/tests/test_service.py
```

Le premier test vérifie les bindings pybind11, le second vérifie le service
utilisé par l'interface (ajout, modification, suppression, emprunt et retour).
