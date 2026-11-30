# AGENTS.md

C++17 CLI library manager (TP 420-5G4-A26) with a customtkinter GUI on top, bridged by
pybind11 (workshop 3). UI strings, log messages, comments, and docs are in French; match
that style. Work is scoped to this directory — the sibling `apprentissage/`,
`analyse_images/`, `data/`, and `modele/` folders belong to other course parts and should
not be modified.

The GUI is built in phases described in `PLAN.md` (behaviour in `docs/tkinter.md`, API
mapping in `docs/cli.md`, classes in `docs/classes.md`). Done: bindings, service + tests,
app shell, **Livres** view, **Utilisateurs** view, **Statistiques** view, **Données** view.

## Build and run

```bash
cd agent
cmake -S . -B build
cmake --build build
./build/bibliotheque -d data
```

- Executable is `build/bibliotheque` (CMake project name).
- `-d` / `--data-dir <dir>` is required to load or save anything. The directory must
  already exist; `books.txt` and `users.txt` are created on first save if missing.
- Without `-d`, the app starts empty and skips saving on exit (intentional; prints a notice).
- `app.log` is appended in the **current working directory**, not the data directory.
- Non-interactive smoke check that leaves repo data untouched:

  ```bash
  mkdir -p /tmp/lib && cp data/*.txt /tmp/lib
  printf '0\n' | ./build/bibliotheque -d /tmp/lib
  ```
- `CMakeLists.txt` lists the sources explicitly: `CORE_SOURCES` is shared by the CLI
  (`main.cpp`) and the Python module (`bindings.cpp`). A new core `.cpp` must be added to
  `CORE_SOURCES`; `main.cpp` and `bindings.cpp` must never be in it.
- `cmake --build build` produces both `build/bibliotheque` and
  `build/python/bibliotheque_core*.so`. The `.so` is tied to the Python version; a `build/`
  made in the devcontainer cannot be reused on the host (CMake cache paths differ) — build
  where you run.
- C++17, no GNU extensions, `-Wall -Wextra -Wpedantic`. No C++ tests, lint config, or CI.

## GUI (Python)

Run from `agent/`, inside the devcontainer (it provides Tk, pybind11 and a venv in
`/opt/venv` with `customtkinter` and `pytest`):

```bash
PYTHONPATH=build/python python3 -m gui    # launch the app
pytest -q                                 # GUI service tests (gui/tests/)
```

- `gui/service.py` wraps `bibliotheque_core` and is the only module that touches C++;
  views call it directly. Views: `gui/app.py` (shell + sidebar), `gui/books_view.py`,
  `gui/users_view.py`, `gui/stats_view.py`, `gui/data_view.py`, `gui/dialogs.py`.
  `gui/models.py` holds the dataclasses returned by the service.
- The service reads/writes `data/` (relative to the working directory) and the app
  **saves on close**. Run the GUI/CLI against a copy (`cp -r data /tmp/lib`) for manual
  checks.
- Binding quirks: list getters return **copies**; `Book()` has no default constructor in
  Python; `add_book` returns `None` (use `verify_book_conflict` / `verify_user_conflict`
  before adding); `create_backup` returns the created backup paths (empty on failure); the
  C++ still prints to stdout, the service ignores it and relies on the `bool`/`int`
  returns and `get_last_error` for the precise validation/import message.
- customtkinter: never name a method `_apply_appearance_mode` in a widget — it is an
  internal color helper (overriding it turned a frame background light gray). Use
  `_set_appearance_mode` for theme-change hooks.

## Code map

- `main.cpp` — argument parsing, menu text, and the `switch` that dispatches every action.
- `library.*` — in-memory `Library` owning `unique_ptr<Book>` / `unique_ptr<User>`.
- `filemanager.*` — persistence, CSV import/export, backups, duplicate/consistency checks.
- `book.*`, `user.*` — models plus their `|`-delimited and CSV serialization.
- `logger.*` — append-only activity log; `LogType` enum drives the log labels.
- `utils.*` — `trim` helpers only.
- `bindings.cpp` — pybind11 module `bibliotheque_core` (snake_case names).

## Data formats

- `books.txt`: `title|author|isbn|1_or_0|borrowerId` (`1` = available, empty borrower).
- `users.txt`: `name|userId|isbn1,isbn2` (borrowed ISBNs comma-separated).
- CSV export headers are `title,author,isbn,isAvailable,borrowerId,` and
  `name,userId,borrowedBooks,`; in CSV, a user's borrowed ISBNs use `;` separators.
- `Book` and `User` each have separate `to/fromFileFormat` and `to/fromCSV` methods.
  Change them together or the round-trip breaks.
- Duplicate rules live in `FileManager::verifyBookConflict` / `verifyUserConflict`:
  ISBN unique, title+author unique, user ID unique, and borrower/availability must agree.
- `Library::checkOutBook` / `returnBook` update both the `Book` and the owning `User`;
  keep those two sides in sync when changing borrowing logic.
- CSV import skips line 1 as a header and is atomic: it validates every row (including
  duplicates inside the file) and aborts at the first conflict without adding anything.
  CSV export writes dated `books_MM_DD_YY.csv` / `users_MM_DD_YY.csv` into the chosen
  directory.
- Backups are dated `books_MM_DD_YY_HHMMSS.backup` / `users_...backup`; `service.backup()`
  saves the library before copying so in-memory changes are included.

## Extending the app

- New menu action: add the line in `displayMenu()` and a matching `case` in `main.cpp`.
- New log event: add the enum value in `logger.h` **and** the French label in
  `Logger::typeToString` (`logger.cpp`); otherwise it logs as `INCONNU`.
- Validation belongs in `FileManager`, not in `main.cpp`.

## Environment

- `.devcontainer/` is the intended environment (CMake, pybind11, Tk, X11 mount,
  `--net=host`, a Python venv for the GUI, Ollama and OpenCode). It does not provision the
  notebooks' dependencies. Rebuild the container after changing the Dockerfile. If the
  window does not open, the host may need `xhost +local:`.
- `data/` contains sample books/users for manual testing and is listed in `.gitignore`,
  but `books.txt` / `users.txt` are tracked, so running the app with `-d data` still
  shows them as modified. Never commit those changes (`git checkout data/`).
- `*.log` and `build/` are gitignored.
- `README.md` is the project's user-facing README (French) and links the documentation
  for grading. The old TP C++ write-up (questions 1 and 2) lives in
  `docs/tp-cpp-questions.md`; do not rewrite it. When a phase adds a chat log in
  `chatsLogs/`, add its link in the README's history list.
