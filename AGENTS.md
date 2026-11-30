# AGENTS.md

French-language "Atelier ML" course repo with three independent deliverables. There is no root package manifest, test suite, linter, formatter, or CI.

## Layout / entrypoints

- `apprentissage/` — pandas/sklearn Pokémon win-rate regression notebooks.
  - `partie1_2.ipynb` cleans `datas/pokedex.csv` + `datas/combats.csv` and writes `datas/dataset.csv`.
  - `partie3_entrainement.ipynb` trains and saves `modele/modele_pokemon.mod` (joblib).
  - `partie3_predictions.ipynb` loads that model to simulate fights.
- `analyse_image/` — Fashion-MNIST CNN (TensorFlow/Keras).
  - `classification.ipynb` trains and writes `modele/modele.json` + `modele/modele.weights.h5`.
  - `test_model.ipynb` reloads them and classifies `images/image.png`.
- `agent/` — Part 3: C++17 library manager plus a Python CustomTkinter GUI. The CLI `main.cpp` remains available; classes split as `Book`, `User`, `Library`, `FileManager`. The GUI entry point is `agent/interface/main_gui.py`, with `agent/interface/service.py` wrapping the pybind11 module `bibliotheque_cpp` defined in `agent/bindings.cpp`. See "Part 3 objective" below.

## Part 3 objective

The Python CustomTkinter GUI keeps `Book`, `User`, `Library`, and `FileManager` as the business layer. Python is only the presentation layer and reaches C++ through a pybind11 module. The UI has a left menu, a center list of items with their details, a right add/edit form, and delete/refresh controls. Keep the CLI building as a regression check. The checked work breakdown and validation steps are in [PLAN.md](PLAN.md); update it as tasks are completed. Do not duplicate business logic in Python.

GUI layout: `agent/interface/main_gui.py` (widgets and interactions) and `agent/interface/service.py` (C++ access, data paths, form validation). The service adds `agent/build` to `sys.path`, so the GUI can be launched without `PYTHONPATH`. Install `agent/interface/requirements.txt` in the same Python interpreter used to build the pybind11 module.

## Build / run / verify

C++ (build inside `agent/build`, which is git-ignored):

```sh
cmake -S agent -B agent/build
cmake --build agent/build
./agent/build/bibliotheque -d agent/data
python3 -m pip install -r agent/interface/requirements.txt
python3 agent/interface/main_gui.py
```

Compiling and the console tests are the automated verification. Sources are listed explicitly in `CMakeLists.txt`, so add any new `.cpp` to the right target: `bibliotheque_core` (business logic), `bibliotheque` (CLI, only `main.cpp`), or `bibliotheque_cpp` (bindings, only `bindings.cpp`).

Run notebooks with the working directory set to the notebook's folder (`apprentissage/` or `analyse_image/`); all data and model paths are relative (`datas/...`, `modele/...`). There is no requirements file; imports include numpy, pandas, matplotlib, seaborn, scikit-learn, joblib, tensorflow/keras, and pillow. The devcontainer is C++/system-Python only and does not install that ML stack.

### Python bindings (pybind11)

The compiled module is `agent/build/bibliotheque_cpp.cpython-313-x86_64-linux-gnu.so`; its import name is `bibliotheque_cpp`. Exact commands to rebuild and test:

```sh
cmake -S agent -B agent/build
cmake --build agent/build
PYTHONPATH=agent/build python3 agent/tests/test_binding.py    # short demo
PYTHONPATH=agent/build python3 agent/tests/test_bindings.py   # full assertions
python3 agent/tests/test_service.py                           # GUI service + validation
```

`test_binding.py` is a ~13-line smoke test; `test_bindings.py` loads, adds, deletes, saves and reloads data; `test_service.py` exercises `agent/interface/service.py` (validation, add/edit/delete, borrow/return) against a temporary copy of `agent/data/`. Build the module with the same interpreter that will run the GUI (currently system Python 3.13); if a venv is used, reconfigure with `-DPython_EXECUTABLE=/path/to/python`.

## Data and environment gotchas

- Root `.gitignore` ignores `*.csv` and local venvs. Tracked CSVs were force-added, so new data requires `git add -f <file>.csv`.
- On a fresh clone, `analyse_image/datas/fashion-mnist_{train,test}.csv` are absent (ignored). Copies live in `analyse_image/datas/fichiersLabAnalyse_images/`; copy them to `analyse_image/datas/` before running those notebooks. The `.idx*-ubyte` files there are not used by the notebooks.
- `apprentissage/datas/dataset.csv` is generated with a leading index column and tab separator. `partie3_entrainement.ipynb` selects features by fixed positions (`iloc[:, 5:12]`, `iloc[:, 17]`); reordering columns silently changes the model.
- `agent/data/books.txt` uses `title|author|isbn|1_or_0|borrowerId`; `agent/data/users.txt` uses `name|userId|isbn1,isbn2,...`. Fields are not escaped, so avoid `|` and `,` in values.
- Root files `keras`, `np`, `os`, and `pnd` are tracked 11–35 MB ImageMagick PostScript files, not Python modules (and `pnd` is not pandas). Do not import or read-parse them; treat them as accidental artifacts and do not delete without asking.

## Conventions

- User-facing C++ output, comments, and docs are French. Keep new UI text in French and preserve accented UTF-8.
- Functions in `agent/interface/main_gui.py` have short French docstrings; `champ_texte_est_valide()` is the simple non-empty text check used to normalise field values.
- Preserve the existing file formats rather than silently changing delimiters or adding escaping.
- `agent/.devcontainer` forwards X11 (`DISPLAY`, `/tmp/.X11-unix`) but does not provision notebook dependencies.
