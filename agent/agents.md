# AGENTS.md

C++17 CLI library manager (TP 420-5G4-A26). UI strings, log messages, comments, and
docs are in French; match that style. Work is scoped to this directory — the sibling
`apprentissage/`, `analyse_images/`, `data/`, and `modele/` folders belong to other
course parts and should not be modified.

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
- `CMakeLists.txt` uses `file(GLOB "*.cpp")`: re-run `cmake` after adding or removing
  source files, otherwise the new file is not compiled.
- C++17, no GNU extensions, `-Wall -Wextra -Wpedantic`. There are no tests, lint config,
  or CI.

## Code map

- `main.cpp` — argument parsing, menu text, and the `switch` that dispatches every action.
- `library.*` — in-memory `Library` owning `unique_ptr<Book>` / `unique_ptr<User>`.
- `filemanager.*` — persistence, CSV import/export, backups, duplicate/consistency checks.
- `book.*`, `user.*` — models plus their `|`-delimited and CSV serialization.
- `logger.*` — append-only activity log; `LogType` enum drives the log labels.
- `utils.*` — `trim` helpers only.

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
- CSV import skips line 1 as a header and aborts at the first conflict. CSV export writes
  dated `books_MM_DD_YY.csv` / `users_MM_DD_YY.csv` into the chosen directory.

## Extending the app

- New menu action: add the line in `displayMenu()` and a matching `case` in `main.cpp`.
- New log event: add the enum value in `logger.h` **and** the French label in
  `Logger::typeToString` (`logger.cpp`); otherwise it logs as `INCONNU`.
- Validation belongs in `FileManager`, not in `main.cpp`.

## Environment

- `.devcontainer/` is the intended C++ environment (CMake, X11 mount, `--net=host`,
  installs Ollama and OpenCode). It does not provision Python or the notebooks.
- `data/` contains sample books/users for manual testing; `*.log` and `build/` are
  gitignored.
- `README.md` is the graded TP write-up (French answers to questions 1 and 2). Do not
  rewrite it as part of code changes.
