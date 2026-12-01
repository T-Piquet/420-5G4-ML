# AGENTS.md

## Structure
- `README.md` mappe le repo en 3 parties : `apprentissage/` (notebooks + CSV), `analyse_image/` (notebooks + Fashion-MNIST CSV/IDX + modèles Keras), `agent/` (projet C++ `bibliotheque` + devcontainer).
- Notebooks principaux : `apprentissage/partie1_2.ipynb`, `partie3_entrainement.ipynb`, `partie3_predictions.ipynb` ; `analyse_image/classification.ipynb`, `test_model.ipynb`.

## Python / notebooks
- Dépendances : `requirements.txt` à la racine, figé (TensorFlow/Keras, pandas/numpy, scikit-learn, Jupyter). Pas de `pyproject.toml`, lockfile, ni tests configurés.
- Exécuter les notebooks depuis leur dossier : les chemins sont relatifs (`apprentissage/` lit `data/...`, `analyse_image/classification.ipynb` lit `datas/fashion-mnist_train.csv`).
- `.venv/` existe à la racine ; l’utiliser si disponible. Installer si besoin avec `pip install -r requirements.txt` depuis la racine.
- `classification.ipynb` force CPU via `tf.config.set_visible_devices([], 'GPU')` ; ne pas supposer de GPU.

## C++ `agent/`
- CMake 3.21+, C++17 strict, warnings `-Wall -Wextra -Wpedantic`, cible `bibliotheque`. `file(GLOB "*.cpp")` : tout nouveau `.cpp` dans `agent/` entre dans la cible.
- Build depuis `agent/` : `mkdir -p build && cd build && cmake .. && make`.
- Run : `./bibliotheque -d <data-dir>` ou `--data-dir` ; le dossier doit exister et contenir `books.txt` / `users.txt` (exemples dans `agent/data/`).
- `agent/.devcontainer/devcontainer.json` : X11 monté, `DISPLAY`, `--net=host` pour le flux graphique documenté.

## À ne pas refaire
- Pas de runner, CI, lint/format ni script de test au root : ne pas inventer de commandes `npm`/`make` à la racine.
- `agent/build/` contient déjà des artefacts générés ; reconstruire proprement si besoin plutôt que de les éditer.
