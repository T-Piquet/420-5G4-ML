# AGENTS.md

## Repository layout

- Three independent parts, no root build: `agent/` (C++17 CLI library manager + pybind11/customtkinter GUI), `apprentissage/` (Pokémon notebook), `analyse-image/` (Fashion-MNIST notebooks + saved Keras model).
- Run commands from the relevant part's directory. Notebooks use relative paths (`data/`, `modele/`, `images/`), so their working directory matters.
- No CI, test suite, linter, or formatter exists. Python GUI dependencies are in `agent/gui/requirements.txt`.

## C++ app (`agent/`)

- Build from `agent/`:
  ```
  cmake -S . -B build
  cmake --build build
  ./build/bibliotheque -d ./data
  ```
- Always pass `-d ./data`. Without it, the books/users filenames are empty and persistence silently fails.
- `CMakeLists.txt` lists core sources explicitly. Add new core `.cpp` files there and rerun configure; do not add them to the glob (there is none) or duplicate `main`.
- Build also produces the pybind11 module `build/bibliotheque_core*.so` (requires pybind11 and Python dev headers). Run the GUI from `agent/`:
  ```
  python3 gui/app.py --data-dir ./data
  ```
  `customtkinter` is preinstalled in the devcontainer; otherwise install `gui/requirements.txt`. `gui/app.py` adds `build/` to `sys.path`, so it can be launched from any directory, but keep `data/` consistent with the CLI.
- Data is pipe-delimited and auto-saved on menu 12 and on exit (menu 0); the GUI saves after each mutation:
  - `books.txt`: `title|author|isbn|available(1/0)|borrowerId`
  - `users.txt`: `name|userId|isbn1,isbn2,...`
- `loadLibraryData` appends into a `Library` without clearing it; call it once per instance. `removeBook` refuses currently-borrowed books. Menu 13 writes `*.backup` files.
- Keep UI strings and messages in French. Existing style uses `using namespace std;` and headers with include guards; build uses `-Wall -Wextra -Wpedantic` and C++17.
- The devcontainer is under `agent/.devcontainer`; open the `agent/` folder to use it. It installs pybind11, Python dev headers, Tk, and customtkinter.

## Notebooks

- `apprentissage/partie1.ipynb`: reads `data/pokedex.csv` and `data/combats.csv` (both tracked).
- `analyse-image/classification.ipynb`: reads `data/fashion-mnist_train.csv` and `data/fashion-mnist_test.csv`. These CSVs are gitignored/untracked (locally present); the `.idx*` files are tracked. It writes `modele/modele.json` and `modele/modele.weights.h5`, which `test_model.ipynb` loads.
- Classification forces CPU via `tf.config.set_visible_devices([], 'GPU')` and trains for 50 epochs; avoid rerunning full training unless requested.
- Python deps: numpy, pandas, scikit-learn, tensorflow/keras, matplotlib, Pillow. The root `.venv/` is referenced by notebook kernels but currently lacks these packages and is untracked.

## Git gotchas

- Root `.gitignore` ignores all `*.csv`; `agent/.gitignore` ignores `build/*`, `__pycache__/`, and `*.py[cod]`. Do not commit build output, the pybind11 `.so`, or the venv; preserve the already-tracked CSV exceptions.
