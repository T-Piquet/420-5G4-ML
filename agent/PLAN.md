# PLAN — CustomTkinter GUI

All paths are relative to the devcontainer workspace (the `agent/` folder).

## Goal

Add a customtkinter GUI over the existing C++ app. Keep the CLI. Do not modify the C++;
bind the current classes with pybind11. Test only the GUI service layer.

## Docs requirements

- **Shell:** title; sidebar **Livres, Utilisateurs, Statistiques, Données, Quitter**;
  empty content pane; save on close with `FileManager.saveLibraryData`.
- **Livres:** list all books with status and checkbox; search with
  `Library.searchBooksByTitle` and `searchBooksByAuthor`; `+` add (`Library.addBook`);
  `-` delete confirmation (`Library.removeBook`); **Emprunter** / **Retourner** apply to
  selected ISBNs (`Library.checkOutBook` / `returnBook`); buttons disabled with no
  selection; failure pop-up.
- **Utilisateurs:** list (`Library.getAllUsers`); `+` add (`Library.addUser`).
- **Statistiques:** users, available books, borrowed books
  (`getAllUsers().size()`, `getAvailableBookCount`, `getCheckedOutBookCount`).
- **Données:** CSV import/export (`FileManager.import*CSV` / `save*ToCSV`), backup
  (`createBackup`), file dialogs, success/failure pop-ups.

## Architecture

- Keep the C++ project flat and unchanged. `bindings.cpp` exposes `Book`, `User`,
  `Library`, and `FileManager` as `bibliotheque_core`.
- `gui/` is a flat Python package. `service.py` wraps the C++ objects; views call the
  service directly. No presenters.
- `main.cpp` remains the CLI.

## Setup

```bash
python3 -m pip install customtkinter pytest
cmake -S . -B build
cmake --build build
```

pybind11 and Tk come from the devcontainer; no venv and no `pybind11_DIR` needed.
The module is written to `build/python/`; run Python with `PYTHONPATH=build/python`.

## Phases

### 1. Bindings

- Add `bindings.cpp`; expose the `Book`, `User`, `Library`, and `FileManager` methods
  used by the docs.
- Bind only `Book`'s parameterized constructor; return copies from list getters.
- Update `CMakeLists.txt` so the CLI uses `main.cpp` + core sources and the module uses
  `bindings.cpp` + core sources (exclude `main.cpp`); output to `build/python/`.

**Acceptance:** `PYTHONPATH=build/python python3 -c "import bibliotheque_core"` works and
the CLI still runs.

### 2. Service and tests

- `gui/models.py`: `BookView`, `UserView`, `Stats`.
- `gui/service.py`: load `data/` into `Library` + `FileManager`; methods for list, add,
  remove, checkout, return, users, stats, CSV import/export, backup, and save.
- Validate adds with `verifyBookConflict` / `verifyUserConflict`; use bool/int returns for
  success/failure; ignore C++ stdout.
- Add `gui/tests/conftest.py` (adds `build/python` and the workspace root to `sys.path`) and
  `gui/tests/test_service.py` with five tests.

**Acceptance:** `pytest -q` passes.

### 3. App shell

- `gui/app.py`: `CTk` root, title, sidebar, empty content frame, routing, and
  close/**Quitter** saving.
- `gui/__main__.py`: launch the app.

**Acceptance:** the app opens, every sidebar item swaps the pane, and closing saves.

### 4. Livres

- `gui/books_view.py`: search bar, `+` / `-`, **Emprunter** / **Retourner**, and a list
  with checkbox and status.
- `gui/dialogs.py`: add book, delete confirmation, user picker, message pop-ups.
- Search calls both C++ search methods and merges by ISBN; disable borrow/return when
  nothing is selected.

**Acceptance:** list, search, add, delete, borrow, and return work, and the buttons follow
the selection.

### 5. Utilisateurs and Statistiques

- `gui/users_view.py`: list and add dialog.
- `gui/stats_view.py`: three cards.
- Refresh the stats when the view opens.

**Acceptance:** users list/add correctly and the stats match the service counts.

### 6. Données and finish

- `gui/data_view.py`: CSV import/export with `filedialog`, backup button, and
  success/failure pop-ups.
- Add short run/test instructions to `agents.md`; run the manual QA checklist.

**Acceptance:** import, export, and backup work, and the manual QA checklist passes.

### 7. Final touches and fixes

Fix the items in `TODO.md`. C++ changes stay in `FileManager` and `bindings.cpp`; the
build/run script is user-owned and out of scope.

1. **Atomic import:** validate every CSV row (existing conflicts and duplicates within the
  file) before adding anything. A failure leaves the library unchanged and returns 0.
  Cover both books and users.
2. **Import errors:** add `FileManager::lastError` / `getLastError()`, expose it as
  `get_last_error`, set it in `verify*Conflict`, and prefix `Ligne N :` in the import.
  `service.last_error()` feeds the `Données` failure pop-up.
3. **Dated backups:** write `books_MM_DD_YY_HHMMSS.backup` / `users_...backup` (numeric
  suffix on collision), return the created paths, and handle errors with `error_code`.
  `service.backup()` saves first so in-memory changes are included; remove the
  delete-first workaround. The `Données` success pop-up lists the files.
4. **Scrolling/Wayland and X11:** verify the wheel in Livres, Utilisateurs, and Données; make Données
  scrollable if it overflows, without breaking checkbox clicks. Make sure the app works fine in Wayland and X11 environments.
5. **Cleanup:** clean rebuild, restore `data/`, remove the stray root `books_*.csv`, and
  update `AGENTS.md`, `README.md`, and `chatsLogs/phase7-finitions.md`.

**Acceptance:** a failed import adds nothing and shows the line/reason; a successful
import is all-or-nothing; backups are dated, current, and never overwrite; the wheel
scrolls every view on Wayland and X11; `pytest -q` passes; a clean build succeeds; the CLI still
runs; no `data/` change is committed.

## Tests

`gui/tests/test_service.py` only:

1. add and list a book
2. checkout and return
3. statistics
4. CSV import/export
5. save/load round-trip
6. atomic import: a conflict adds nothing and `last_error()` names the line
7. import rejects duplicate rows within the same file
8. dated backup: includes unsaved changes and never overwrites an earlier backup

Run with `pytest -q`.

## Manual QA

- App opens and the sidebar switches panes.
- Books: list, search, add, delete, borrow, return; buttons disable with no selection.
- Users: list and add.
- Stats: the three counts are correct.
- Data: import, export, and backup work.
- Mouse wheel scrolls Livres, Utilisateurs, and Données.
- An invalid import shows the precise error and adds nothing.
- A backup taken after an add contains the new item.
- Closing saves; the CLI still runs.

## Notes

- The C++ methods print to stdout; the GUI relies on their bool/int returns and
  `lastError`.
- `createBackup` returns the created backup paths; an empty list means failure.
- Keep the `Library` alive; the service copies list results.
- No C++ tests, no presenter tests, no GUI smoke tests.

## Done

- `bibliotheque_core` imports from `build/python/`.
- The GUI implements `docs/tkinter.md`.
- Imports are atomic and their errors reach the GUI.
- Backups are dated and include unsaved changes.
- The GUI scrolls with the wheel on X11.
- `pytest -q` passes.
- Manual QA passes and the CLI still runs.
