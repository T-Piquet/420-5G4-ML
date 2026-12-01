# Phase 0 - Planification (PLAN.md)

**Session ID:** ses_dd65ef5ffffe8ADaOvDMFTKyiD
**Created:** 11/29/2026, 11:25:49 PM
**Updated:** 11/30/2026, 2:30:26 AM

---

## User

As of right now, this project only contains a simple CLI tool as an interface to interact with the library. The goal of this session is to build a more modern GUI using customtkinter. Inside the `docs/` directory, I left my plan for how I want the interface to behave. I want you to analyze it and create a plan for our goal. The GUI consists of several parts that are able to be thoroughly tested. Lay down the order of the steps to get there and write it down inside a markdown file called `PLAN.md` inside the working directory.

---

## Assistant

I've read all three docs (`classes.md`, `cli.md`, `tkinter.md`) and checked the toolchain. Before writing, the key architectural call: the docs map every GUI action to the existing C++ API, and the devcontainer already installs `pybind11`, so the plan will expose the C++ core to Python and build the customtkinter app on top of it rather than duplicating library logic in Python.

One constraint: in Plan mode I can only write plan files under `/home/vscode/.opencode/plan`. I'll put `PLAN.md` there now; once you switch agents I can copy it to `agent/PLAN.md`.



---

## Assistant

I analyzed `docs/classes.md`, `docs/cli.md`, and `docs/tkinter.md` and wrote the plan to:

`/home/vscode/.opencode/plan/PLAN.md`

Plan mode only allows plan files under `/home/vscode/.opencode/plan`, so I couldn't place it at `agent/PLAN.md` yet. Switch agents and I'll copy it into the working directory.

## Core decisions in the plan

- **Bridge:** expose the existing C++ core to Python with **pybind11** (`bibliotheque_core`) instead of reimplementing the rules in Python or parsing CLI output. This matches the API mappings in the docs and the `pybind11` already installed in the devcontainer.
- **Testable layers:** C++ core → `LibraryService` → presenters → thin customtkinter views. Presenters and services have no Tk imports, so most behaviour is testable headlessly.
- **Search:** done in Python with `casefold()` because the C++ `std::tolower` search mishandles French accents.
- **Persistence:** auto-save on close as specified; cancel the close and show an error if saving fails.

## Ordered steps

0. Toolchain, venv, `requirements-gui.txt`, pytest config
1. pybind11 bindings + CMake static core library + binding tests
2. `LibraryService` + dataclasses + service tests
3. Presenters for books/users/stats/data + headless tests
4. App shell, sidebar, navigation, close/save handling
5. **Livres** view: list/status/search/add/delete/multi-borrow/multi-return
6. **Utilisateurs** view: list/add
7. **Statistiques** view: three counts
8. **Données** view: CSV import/export + backup
9. Polish, `docs/gui.md`, update `agents.md`, full verification

## Issues found while planning

- `Book::Book()` leaves `isAvailable` uninitialized — should be fixed before exposing it to Python.
- `FileManager::createBackup` throws if a `.backup` file already exists; the service must handle overwrite or report failure.
- Deleting a borrowed book leaves a dangling ISBN in the user's `borrowedBooks`; the plan recommends blocking that deletion.
- CSV import can partially mutate state before aborting at the first conflict; the GUI should warn and refresh.
- The local `.venv` is broken; the plan recreates it.

The plan includes exact build/test/run commands, a test matrix, a manual QA checklist, risks, and a definition of done. If you want a different bridge (pure-Python core) or a different delete policy, tell me before implementation.

---

## User

Write it down.

---

## Assistant

Written to `/workspaces/420-5G4-ML/agent/PLAN.md` (448 lines), identical to the reviewed plan.

It contains:
- Requirement analysis from `docs/classes.md`, `docs/cli.md`, and `docs/tkinter.md`
- The pybind11 bridge architecture and testability layers
- Target file layout
- 10 ordered phases with acceptance criteria
- Test matrix, exact commands, and test-design rules
- Manual QA checklist, risks/mitigations, assumptions, and definition of done

Ready to start with Phase 0 whenever you want.

---

## User

We also need to modify the original C++ code to better seperate the business logic from the CLI interface. The original code has to be able to be used like a library, so we need to isolate the inputs and outputs. Plan the modification of the `PLAN.md`. Then let me know when to let you write.

---

## Assistant

I audited the current C++ code for console I/O and business-logic coupling. Here's what needs to change in `PLAN.md`, and the refactor it should describe.

## What's coupled today

| File | Console I/O / presentation | Should move to |
| --- | --- | --- |
| `main.cpp` | All prompts, menu, `cin`/`cout`/`cerr`, pause, clear | `cli/` adapter |
| `library.cpp` | `displayAllBooks`, `displayAvailableBooks`, `displayAllUsers` print | `cli/format` |
| `filemanager.cpp` | Errors, counts, filenames, import progress, conflict messages via `cout` | `Result`/`ErrorCode` + `cli/messages` |
| `filemanager.cpp` | `verifyBookConflict` / `verifyUserConflict` (business rules mixed with persistence) | `core/validation` + `LibraryManager` |
| `logger.cpp` | `cerr` on open failure | `Logger::isOpen()`; CLI prints |
| `book.cpp` / `user.cpp` | `toString` is pure but presentation-only | `cli/format` (recommended) |

`Book`/`User` serialization (`toFileFormat`, `toCSV`, `from*`) is pure and stays in the core.

## Proposed C++ boundary

```text
core/   book, user, library, filemanager, librarymanager, validation,
        result, logger, utils        # no std::cin/std::cout/std::cerr
cli/    main, app, console, format, messages, options
bindings/                            # pybind11, links core only
tests/cpp/                           # core + CLI tests
```

Key new types:

```cpp
enum class ErrorCode {
    None, EmptyField, DuplicateIsbn, DuplicateTitleAuthor, DuplicateUserId,
    BookNotFound, UserNotFound, BookUnavailable, BookAlreadyAvailable,
    BorrowedBookDeletion, DataDirectoryMissing, FileOpenFailed,
    ImportConflict, ExportFailed, BackupFailed
};

struct Result {
    bool ok;
    ErrorCode code;
    std::vector<std::string> args;   // values for message formatting
};
```

`LibraryManager` becomes the public library API:

```cpp
class LibraryManager {
public:
    LibraryManager(Library& library, FileManager& fileManager);

    LoadResult load();
    Result save();

    Result addBook(const Book&);
    Result removeBook(const std::string& isbn);
    Result addUser(const User&);
    Result checkOutBook(const std::string& isbn, const std::string& userId);
    Result returnBook(const std::string& isbn);
    BatchResult checkOutBooks(const std::vector<std::string>&, const std::string&);
    BatchResult returnBooks(const std::vector<std::string>&);

    CountResult importBooks(const std::string& csvPath);
    CountResult importUsers(const std::string& csvPath);
    FileResult exportBooks(const std::string& dir);
    FileResult exportUsers(const std::string& dir);
    FileResult backup();

    std::vector<Book> books() const;
    std::vector<User> users() const;
    Stats stats() const;
};
```

- `Library` stays the low-level in-memory collection.
- `FileManager` becomes pure persistence/parsing and returns results, no printing.
- Validation moves out of `FileManager` into `core/validation` and is enforced by `LibraryManager`.
- `Logger` is optional infrastructure; `LibraryManager` does not log. CLI/GUI adapters log.
- Delete a borrowed book: block it in `LibraryManager` (currently it leaves a dangling ISBN in the user's list).

The CLI should also inject its streams so it can be tested without a subprocess:

```cpp
int runCli(const CliOptions&, std::istream& in, std::ostream& out, std::ostream& err);
```

`main.cpp` only wires `std::cin/std::cout/std::cerr`. `cli/console` owns prompts/pause, `cli/format` owns rendering, `cli/messages` maps `ErrorCode` to the existing French strings. `cli_tests` can then drive `runCli` with `std::istringstream`/`std::ostringstream`.

## Proposed `PLAN.md` edits

1. **§1 Goal** — add: the C++ core must be usable as a library, with no console I/O; the CLI becomes a thin adapter.
2. **§2 Requirements** — add a row: "Library use | core works without CLI | `LibraryManager`".
3. **§3 Architecture** — add a "C++ library boundary" subsection; update testability layers to include CTest for core and injected streams for CLI.
4. **§4 Target layout** — replace the flat C++ file list with `core/`, `cli/`, `bindings/`, `tests/cpp/`; keep `gui/`.
5. **Insert new Phase 1 — C++ core/CLI separation**:
   - Move files with `git mv`.
   - Add `result.h`, `validation.*`, `librarymanager.*`.
   - Remove all console I/O from core; move `display*`/`toString` to `cli/format`.
   - Refactor `FileManager` to return results; move validation out.
   - Refactor CLI into `runCli` with injected streams; port existing French messages verbatim.
   - Fix `Book::Book()` to initialize `isAvailable(true)` / `borrowerId("")`.
   - Make backup overwrite-safe and return a result.
   - Update CMake: `bibliotheque_lib`, `bibliotheque_cli`, `bibliotheque`, `bibliotheque_core`, `core_tests`, `cli_tests`.
   - Acceptance: `rg "std::cout|std::cerr|std::cin|#include <iostream>" core/` returns nothing; `ctest` green; CLI behavior preserved.
6. **Renumber old phases**: bindings becomes Phase 2, Python service Phase 3, presenters Phase 4, app shell Phase 5, Livres Phase 6, Utilisateurs Phase 7, Statistiques Phase 8, Données Phase 9, Polish Phase 10.
7. **Phase 2 (bindings)** — bind `LibraryManager`, `Result`, `ErrorCode`, `Stats`, `BatchResult`, `CountResult`, `FileResult`; drop `verify_*` and `to_string` bindings.
8. **Phase 3 (Python service)** — simplify: wrap `LibraryManager`, no duplicate validation; map `ErrorCode` to French in `gui/messages.py`.
9. **§6 Test strategy** — add C++ core and CLI test layers; add `ctest --test-dir build --output-on-failure` to the commands.
10. **§7 Manual QA** — add CLI regression checks; note that deleting a borrowed book now fails by design.
11. **§8 Risks** — replace "C++ prints to stdout" with "CLI regression during message extraction"; add API/ABI churn, error-code mapping drift, and direct `Library` use bypassing validation.
12. **§9 Assumptions** — state `LibraryManager` is the public API; `Library`/`FileManager` are internal layers; core uses error codes, not French messages; deleting borrowed books is blocked.
13. **§10 Definition of done** — add `ctest` green, the grep check, CLI smoke, and "core builds and links without CLI sources".
14. **Phase 10** — update `agents.md` and `docs/gui.md` with the new `core/`/`cli/` layout and `ctest`/`pytest` commands.

## Decision to confirm

I recommend the `core/` + `cli/` directory split and error-code result model. The lower-churn alternative is to keep files flat and only add `LibraryManager` + result types, but that leaves the CLI/core boundary less obvious and makes `cli_tests` harder.

I have not modified `PLAN.md` yet. Switch agents and say go, and I'll apply these edits in place to `/workspaces/420-5G4-ML/agent/PLAN.md`.

---

## User

Write the plan down with my following answers: Do not split the project into multiple directories. The original C++ code doesn't need to be modified beyond separating the business logic and the interface. It also doesn't need to be tested, only the tkinter interface needs to be. Also, if it's not already written in the plan, we'll need to expose the C++ bindings for the tkinter app, so Python can use the C++ code.

---

## Assistant

Updated `/workspaces/420-5G4-ML/agent/PLAN.md` to match your answers. No C++ or Python code was changed.

Key changes to the plan:

- **Flat C++ layout preserved** — no `core/` or `cli/` directories.
- **Minimal C++ refactor**:
  - Remove `cout`/`cerr`/`cin` from `Library`, `FileManager`, and `Logger`.
  - `main.cpp` remains the only console I/O file.
  - Add a small `result.h` (`Result`, `LoadResult`, `ImportResult`, `FileResult`) so methods return outcomes instead of printing.
  - Remove `Library::display*`; formatting moves into `main.cpp`.
  - Small backup fix: overwrite an existing `.backup` instead of throwing.
  - No `LibraryManager`, no error-code enum, no C++ test suite.
- **pybind11 bindings are now an explicit phase** — `bindings.cpp` at the project root, module `bibliotheque_core`, exposing `Book`, `User`, `Library`, `FileManager`, `Logger`, `LogType`, and the result structs.
- **Only the GUI is tested** — pytest coverage for the Python service, presenters, app shell, and optional widget smoke tests. No CTest, no binding tests, no C++ tests.
- Updated phases, test commands, risks, assumptions, and definition of done accordingly.

The plan is also synced to `/home/vscode/.opencode/plan/PLAN.md`. Ready to start implementing whenever you want.

---

## User

Revise PLAN.md: it's too big and goes beyond docs/tkinter.md. Make it much more concise and simplify:

- Drop the presenters layer and app_state.py: views call a thin service directly.
- Drop the C++ refactor (result.h, removing display*(), Logger/createBackup changes). Bind the existing C++ as-is; bool/int return values are enough for success/failure pop-ups.
- Drop anything not in docs/: refusing to delete borrowed books, CSV header hints, partial-import warnings, --data-dir/--log-file options, min window size.
- Use Library.searchBooksByTitle/ByAuthor (as in docs/cli.md), not Python search.
- Tests: a few service tests only. No presenter/app tests, no xvfb/gui smoke tests.
- pybind11: the Dockerfile already installs python3-pybind11 via apt, so don't pip-install it (no -Dpybind11_DIR needed). Don't assume a venv is required: python3-tk is already in the container.
- Fix paths (the devcontainer workspace is agent/, not /workspaces/420-5G4-ML/agent).
- Keep the manual QA checklist, but shorten it.
- Merge Phase 10 into the others; keep ~6 short phases, each with a one-line acceptance check. 

---

## Assistant

Revised `agent/PLAN.md` — now 137 lines with 6 short phases.

Key simplifications:

- **No C++ changes** — bind the existing classes as-is; `bool`/`int` returns drive success/failure pop-ups.
- **No presenters/app_state** — views call `gui/service.py` directly.
- **No C++ refactor** — no `result.h`, no `display*()` removal, no `Logger`/`createBackup` changes.
- **Docs-only behavior** — dropped borrowed-book deletion guards, CSV header hints, partial-import warnings, `--data-dir`/`--log-file`, and min window size.
- **C++ search** — books view uses `Library.searchBooksByTitle` and `searchBooksByAuthor`.
- **Tests** — five service tests only; no presenter/app/GUI/xvfb tests.
- **pybind11 setup** — uses the devcontainer's apt `python3-pybind11`; no pip install, no `-Dpybind11_DIR`, no venv assumption.
- **Paths** — relative to the `agent/` workspace, no `/workspaces/...` paths.
- **Phases** — bindings, service/tests, app shell, Livres, Utilisateurs + Statistiques, Données + finish. Each has a one-line acceptance check.
- Shortened manual QA checklist retained.

No code was changed.
