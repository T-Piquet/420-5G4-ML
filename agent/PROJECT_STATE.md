# Project State Summary (`bibliotheque`)

> **Snapshot Date:** 2026-11-30  
> **Repository Root:** `/home/simon/school/techno/agents/420-5G4-ML/agent`

## 1. Overview

`bibliotheque` is a C++17 personal library management application (_Système de Gestion de Bibliothèque Personnelle_) featuring both an interactive console CLI (`bibliotheque`) and a desktop `PySide6` GUI (`gui.py`) powered by C++ `pybind11` bindings (`bibliotheque_py`). The C++ source code, identifiers, and comments are written in English, while the CLI menus, GUI interface, prompts, and documentation are in French.

- **Build System:** CMake (`>= 3.21`) targeting C++17 (`-Wall -Wextra -Wpedantic`), splitting the core domain into a PIC static library (`bibliotheque_core`) linked by both the CLI executable (`bibliotheque`) and the Python extension module (`bibliotheque_py`, controlled by `BUILD_PYTHON_BINDINGS`, `ON` by default). CMake detects system `pybind11` or fetches `v3.1.0` automatically via `FetchContent`.
- **Environment:** VS Code Dev Container configuration in `.devcontainer/` (`Dockerfile`, `devcontainer.json`, `reinstall-cmake.sh`) based on `mcr.microsoft.com/devcontainers/cpp:3-debian13`, configured with X11 socket forwarding (`/tmp/.X11-unix`, `DISPLAY`, `--net=host`), `python3-dev`, `python3-pybind11`, `pybind11-dev`, `python3-pyside6.qtwidgets`, and `qt6-qpa-plugins`.
- **Tests:** No automated unit or integration test suite is present in the repository (ad-hoc CLI and `PySide6` offscreen/X11 checks were run manually).

---

## 2. Current Build & Git Status

- **Git Branch:** `gui` at commit `594603e` (`[BUILD] ajout des dependences python dans le Dockerfile`), tracking `origin/gui`.
- **Recent Commits on `gui`:**
    - `207592a` — `[DOC] added initial project_state.md`
    - `ede075d` — `[FEAT] Ajout de l'interface graphique` (added `bindings/bindings.cpp`, `gui.py`, `agent.md`, updated `CMakeLists.txt`, `agent/README.md`, and root `.gitignore`)
    - `594603e` — `[BUILD] ajout des dependences python dans le Dockerfile` (added `python3-dev`, `python3-pyside6.qtwidgets`, `qt6-qpa-plugins`, and apt cache cleanup)
- **Compilation & Build Artifacts:**
    - Core C++ sources (`book.cpp`, `user.cpp`, `library.cpp`, `filemanager.cpp`, `main.cpp`) compile cleanly with `-Wall -Wextra -Wpedantic`.
    - `build/` (git-ignored) contains compiled binaries for both devcontainer Python 3.13 (`bibliotheque_py.cpython-313-x86_64-linux-gnu.so`) and host Python 3.14 (`bibliotheque_py.cpython-314-x86_64-linux-gnu.so`), along with `bibliotheque` and `libbibliotheque_core.a`.
    - Because `build/CMakeCache.txt` was most recently generated inside the devcontainer (`/workspaces/420-5G4-ML/agent` using Ninja), running `cmake --build build` directly on the host fails unless `build/` is reconfigured for the host path.

---

## 3. Project Structure & Implemented Features

| Component                | Files                                                                                             | Responsibility & Status                                                                                                                                                                                                                                                                                                                                                              |
| :----------------------- | :------------------------------------------------------------------------------------------------ | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Entry Point / CLI**    | `main.cpp`                                                                                        | Parses `--data-dir` / `-d <dir>`, loads data on startup, runs interactive menu (`0`–`13`), auto-saves on exit (`0`).                                                                                                                                                                                                                                                                 |
| **Desktop GUI**          | `gui.py`                                                                                          | `PySide6` desktop interface mirroring CLI actions (`0`–`13`): directory picker (defaults to `data/`), save/backup actions, auto-save on close, live statistics, **Livres** tab (title/author search, available-only filter, add/remove/checkout/return dialogs), and **Utilisateurs** tab (list & add user). Defaults Qt to X11 (`QT_QPA_PLATFORM=xcb`) and forwards extra Qt flags. |
| **Python Bindings**      | `bindings/bindings.cpp`                                                                           | `pybind11` module `bibliotheque_py` exposing `Book`, `User`, `Library` (with `reference_internal` for pointer lookups/lists), and `FileManager`.                                                                                                                                                                                                                                     |
| **Build Configuration**  | `CMakeLists.txt`                                                                                  | Builds `bibliotheque_core`, `bibliotheque`, and `bibliotheque_py` (`BUILD_PYTHON_BINDINGS=ON`, `FetchContent` fallback for `pybind11 v3.1.0`).                                                                                                                                                                                                                                       |
| **Library Core**         | `library.h`, `library.cpp`                                                                        | Owns `Book` and `User` collections via `std::vector<std::unique_ptr<...>>`. Supports add/remove book, ISBN lookup, case-insensitive substring search (title/author), add/find user, checkout/return, console display, and statistics.                                                                                                                                                |
| **Book Model**           | `book.h`, `book.cpp`                                                                              | Stores `title`, `author`, `isbn`, `isAvailable`, `borrowerId`. Handles checkout/return state and pipe-delimited (`\|`) serialization.                                                                                                                                                                                                                                                |
| **User Model**           | `user.h`, `user.cpp`                                                                              | Stores `name`, `userId`, and `borrowedBooks` (vector of ISBNs). Handles borrow/return tracking and pipe/comma-delimited serialization.                                                                                                                                                                                                                                               |
| **Persistence**          | `filemanager.h`, `filemanager.cpp`                                                                | Loads/saves `books.txt` and `users.txt`, checks file existence, and creates `.backup` copies via `std::filesystem::copy_file`.                                                                                                                                                                                                                                                       |
| **Sample Data**          | `data/books.txt`, `data/users.txt`                                                                | 41 French classic books (27 available, 14 borrowed) and 25 users (`USR001`–`USR025`).                                                                                                                                                                                                                                                                                                |
| **Dev Container**        | `.devcontainer/Dockerfile`, `.devcontainer/devcontainer.json`, `.devcontainer/reinstall-cmake.sh` | Debian 13 C++ container with CMake `3.22.2`, `python3-dev`, `pybind11`, `PySide6` Widgets, `qt6-qpa-plugins`, fonts, and X11 forwarding.                                                                                                                                                                                                                                             |
| **Documentation & Logs** | `README.md`, `PROJECT_STATE.md`, `agent.md`                                                       | French build/CLI/GUI usage instructions (`README.md`), project state snapshot (`PROJECT_STATE.md`), and exported agent session log (`agent.md`).                                                                                                                                                                                                                                     |

---

## 4. Known Issues, Bugs & Technical Debt

### Functional / Runtime Bugs

1. **Uncaught exception on repeated backups (`filemanager.cpp`):** `FileManager::createBackup()` calls `filesystem::copy_file` without `filesystem::copy_options::overwrite_existing`. Running backup a second time when `.backup` files already exist throws `std::filesystem::filesystem_error` (terminating the CLI; `gui.py` catches this and displays a warning dialog).
2. **Broken persistence when `-d` / `--data-dir` is omitted (`main.cpp`):** In the CLI, starting without `-d` or `--data-dir` leaves `booksFile` and `usersFile` empty (`""`), causing load and save operations to fail. (`gui.py` defaults to `agent/data` when present or prompts for a directory.)
3. **Orphaned borrowed ISBNs when removing a book (`library.cpp`):** `Library::removeBook()` erases a book without checking whether it is checked out or removing its ISBN from the borrowing user's `borrowedBooks` list.
4. **Input pause double-Enter bug (`main.cpp`):** `pauseForInput()` calls `cin.ignore()` followed by `cin.get()`. After menu actions that read via `getline()` (`getInput()`), no leftover newline exists in the stream, forcing the user to press Enter twice (and eating the first character if anything else is typed).
5. **Sample data inconsistency (`data/books.txt` & `data/users.txt`):**
    - `data/books.txt` marks _Corinne_ (`9782070360086`) as available (`1`) and _Indiana_ (`9782070360093`) as borrowed by `USR010`.
    - `data/users.txt` lists `9782070360086` (_Corinne_) under `USR010` (Thomas Blanc) instead of `9782070360093`.

### Data & Validation Gaps

- **No delimiter sanitization:** Entering `|` (or `,` in user data) in titles, authors, names, ISBNs, or IDs will corrupt the flat-file format (neither C++ core nor `gui.py` strips or rejects these characters).
- **No empty-input validation in C++ core/CLI:** Blank titles, authors, ISBNs, user names, and user IDs are accepted by `main.cpp` and `Library` (`gui.py` enforces non-empty fields in its dialogs).
- **UTF-8 / `tolower` handling (`library.cpp`):** `std::transform` uses `::tolower` directly on `char` (undefined behavior for negative/non-ASCII bytes and does not fold accented French characters like `É`/`é`, affecting both CLI and GUI searches).

### Code Quality & Cleanup

- `using namespace std;` appears in all C++ header files (`book.h`, `user.h`, `library.h`, `filemanager.h`).
- `clearScreen()` in `main.cpp` is defined (using `system("cls || clear")`) but never called.
- Minor display typo in `Book::toString()` (`book.cpp`): `"Statu: "` instead of `"Statut: "`.
- `build/` mixes host-compiled and devcontainer-compiled `.so` artifacts until cleaned/reconfigured for a single target environment.
- No automated unit or integration test suite exists.
