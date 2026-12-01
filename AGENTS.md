# AGENTS.md

Three independent course assignments; no shared build, tests, CI, lint, or formatter.

- `apprentissage/` — Python notebooks (Pokémon regression).
- `analyse_image/` — Python notebooks (Fashion-MNIST CNN).
- `agent/` — C++17 CLI library manager plus a devcontainer (not an AI agent).

## C++ (`agent/`)
    
Build from `agent/`:
```bash
mkdir -p build && cd build && cmake .. && make
```
Run from `agent/` so `-d` resolves and data persists:
```bash
./build/bibliotheque -d data
```
- Without `-d data`, the data paths are empty, so nothing loads or saves.
- `CMakeLists.txt` uses `file(GLOB SOURCES "*.cpp")`; after adding/removing a `.cpp`, re-run `cmake ..` (plain `make` will not pick it up).
- Executable is `build/bibliotheque`; flags are `-Wall -Wextra -Wpedantic`.
- Data format (pipe-separated): books `title|author|isbn|1or0|borrowerId`, users `name|userId|isbn1,isbn2`.
- UI strings, messages, and most identifiers are French; keep new ones consistent.
- `.vscode/settings.json` has a stale absolute Windows CMake path; configure manually instead.
- Devcontainer X11 mount is WSL-specific and installs Ollama + OpenCode.

## Notebooks

- Run each notebook from its own directory; all paths are relative (`datas/`, `modele/`, `images/`).
- No `requirements.txt`; packages are not installed by the devcontainer. Needed imports: pandas, numpy, matplotlib, scikit-learn, seaborn, joblib, tensorflow/keras, Pillow.
- `analyse_image/datas/fashion-mnist_{train,test}.csv` are gitignored (only `.idx` files are tracked), so a fresh clone lacks the CSVs `classification.ipynb` reads.
- Model flow: `analyse_image/classification.ipynb` writes `modele/modele.json` + `modele/modele.weights.h5`, loaded by `test_model.ipynb`; `apprentissage/partie1_2.ipynb` writes `datas/dataset.csv`, consumed by `partie3_entrainement.ipynb` which saves `modele/modele_pokemon.mod` for `partie3_predictions.ipynb`.
- Notebooks are exploratory: cells are out of order and some are superseded (e.g. `partie3_entrainement.ipynb` cell 4 is overwritten by cell 5).

## Git

Commit messages use bracketed tags such as `[FEAT]` and `[REMISE]`; default branch is `main`.
