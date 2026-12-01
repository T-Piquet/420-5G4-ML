# Phase 0 - Génération de AGENTS.md

**Session ID:** ses_dd65ef5ffffe8ADaOvDMFTKyiD
**Created:** 11/29/2026, 11:25:49 PM
**Updated:** 11/30/2026, 2:30:26 AM

---

## User

Create or update `AGENTS.md` for this repository.

The goal is a compact instruction file that helps future OpenCode sessions avoid mistakes and ramp up quickly. Every line should answer: "Would an agent likely miss this without help?" If not, leave it out.

User-provided focus or constraints (honor these):


## How to investigate

Read the highest-value sources first:
- `README*`, root manifests, workspace config, lockfiles
- build, test, lint, formatter, typecheck, and codegen config
- CI workflows and pre-commit / task runner config
- existing instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/`, `.cursorrules`, `.github/copilot-instructions.md`)
- repo-local OpenCode config such as `opencode.json`

If architecture is still unclear after reading config and docs, inspect a small number of representative code files to find the real entrypoints, package boundaries, and execution flow. Prefer reading the files that explain how the system is wired together over random leaf files.

Prefer executable sources of truth over prose. If docs conflict with config or scripts, trust the executable source and only keep what you can verify.

## What to extract

Look for the highest-signal facts for an agent working in this repo:
- exact developer commands, especially non-obvious ones
- how to run a single test, a single package, or a focused verification step
- required command order when it matters, such as `lint -> typecheck -> test`
- monorepo or multi-package boundaries, ownership of major directories, and the real app/library entrypoints
- framework or toolchain quirks: generated code, migrations, codegen, build artifacts, special env loading, dev servers, infra deploy flow
- testing quirks: fixtures, integration test prerequisites, snapshot workflows, required services, flaky or expensive suites
- important constraints from existing instruction files worth preserving

Good `AGENTS.md` content is usually hard-earned context that took reading multiple files to infer.

## Questions

Only ask the user questions if the repo cannot answer something important. Use the `question` tool for one short batch at most.

Good questions:
- undocumented team conventions
- branch / PR / release expectations
- missing setup or test prerequisites that are known but not written down

Do not ask about anything the repo already makes clear.

## Writing rules

Include only high-signal, repo-specific guidance such as:
- exact commands and shortcuts the agent would otherwise guess wrong
- architecture notes that are not obvious from filenames
- conventions that differ from language or framework defaults
- setup requirements, environment quirks, and operational gotchas
- references to existing instruction sources that matter

Exclude:
- generic software advice
- long tutorials or exhaustive file trees
- obvious language conventions
- speculative claims or anything you could not verify
- content better stored in another file referenced via `opencode.json` `instructions`

When in doubt, omit.

Prefer short sections and bullets. If the repo is simple, keep the file simple. If the repo is large, summarize the few structural facts that actually change how an agent should work.

If `AGENTS.md` already exists at `/workspaces/420-5G4-ML`, improve it in place rather than rewriting blindly. Preserve verified useful guidance, delete fluff or stale claims, and reconcile it with the current codebase.


---

## Assistant

I'll investigate the repository structure and key configuration files first.



---

## Assistant

I've read the repo's config, docs, and representative code. There's no existing `AGENTS.md`. Here's what I found and what I'd write.

## What matters for future agents

- Three independent parts: `agent/` (C++17 CMake CLI), `apprentissage/` (Pokémon pandas/sklearn notebooks), `analyse_images/` (Fashion-MNIST Keras notebooks).
- Notebooks use **directory-relative paths**, and the two notebook folders use *different* conventions (`../data` vs `data`), so they must be run from their own directory.
- The C++ app's `--data-dir` is load-bearing: without it, nothing is loaded or saved. `app.log` lands in the CWD.
- Sources are globbed by CMake, so new `.cpp` files need a re-run of `cmake`.
- `test_model.ipynb` imports `PIL`, which is **not** in `requirements.txt`.
- The local `.venv/` is gitignored and broken (symlinks to a missing `/usr/bin/python`).
- Root `README.md` says `analyse_image/` but the real directory is `analyse_images/`.
- All UI text, logs, and comments are French.

## Proposed `AGENTS.md`

```markdown
# AGENTS.md

School ML workshop (420-5G4-ML) with three independent parts. User-facing strings,
log messages, comments, and docs are in French; match that when editing.

## Layout

- `agent/` — C++17 CLI library manager (the C++ TP). CMake project `bibliotheque`.
- `apprentissage/` — Pokémon notebooks (parts 1–3): pandas / scikit-learn.
- `analyse_images/` — Fashion-MNIST notebooks: Keras / TensorFlow.
- `data/` — Pokémon CSVs consumed by the `apprentissage/` notebooks.
- `modele/modele_pokemon.mod` — joblib model produced by `partie3_entrainement.ipynb`.
- `agent/data/` — sample `books.txt` / `users.txt` for the C++ app.

## C++ app (`agent/`)

Build (from `agent/`):

```bash
cmake -S . -B build
cmake --build build
```

Run with a data directory that already exists:

```bash
cd agent && ./build/bibliotheque -d data
```

- Without `-d/--data-dir`, the app loads nothing and silently skips saving (intentional).
- `app.log` is written to the current working directory and is gitignored.
- `CMakeLists.txt` uses `file(GLOB "*.cpp")`: re-run `cmake` after adding/removing source files.
- Data files are pipe-delimited: books `title|author|isbn|1_or_0|borrowerId`,
  users `name|userId|isbn1,isbn2`. CSV import/export is comma-separated, but a user's
  borrowed ISBNs are `;`-separated in CSV. Keep both parsers in sync.
- Duplicate rules: ISBN must be unique, and title+author must be unique.
- CSV import skips line 1 (header) and aborts at the first conflict; export writes
  dated `books_MM_DD_YY.csv` / `users_MM_DD_YY.csv` files.
- No tests, lint config, or CI. Warnings are `-Wall -Wextra -Wpedantic`.

## Notebooks

- Install deps with `pip install -r requirements.txt`. `.venv/` is gitignored; the copy
  in this workspace is broken (symlinks to a missing `/usr/bin/python`), so create a fresh venv.
- Run each notebook from its own directory: `apprentissage/*.ipynb` use `../data/` and
  `../modele/`, while `analyse_images/*.ipynb` use `data/` and `modele/`.
- `apprentissage` pipeline order: `partie1_2.ipynb` writes tab-separated `data/dataset.csv`
  (with a leading index column) → `partie3_entrainement.ipynb` reads it with
  `delimiter='\t'` and dumps `../modele/modele_pokemon.mod` → `partie3_predictions.ipynb`
  loads that model.
- `analyse_images` pipeline: `classification.ipynb` trains with GPU explicitly disabled and
  writes `modele/modele.json` + `modele/modele.weights.h5`; `test_model.ipynb` reloads them.
- `test_model.ipynb` needs Pillow (`PIL`), which is not listed in `requirements.txt`.
- `agent/README.md` is the TP write-up (French answers); don't rewrite it while changing code.

## Devcontainer

`agent/.devcontainer/` is only for the C++ part (X11 mount, `--net=host`, installs Ollama
and OpenCode). It does not provision the Python/notebook dependencies.

## Gotchas

- Root `README.md` mentions `analyse_image/`; the actual directory is `analyse_images/`.
- Large data/model artifacts are committed (`analyse_images/data/`, `modele/`, `agent/data/`);
  avoid regenerating them unless the task requires it.
```

I can't write files while in Plan mode. Switch to the build agent (or tell me to proceed) and I'll create `/workspaces/420-5G4-ML/AGENTS.md` with this content.

---

## User

We're going to be working exclusively inside the `/agent` folder. Rewrite your file inside that folder and only taking that folder into consideration.

---

## Assistant

Scoped to `agent/` only. Here's the rewritten file I'd place at `/workspaces/420-5G4-ML/agent/AGENTS.md`.

```markdown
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
- Without `-d`, the app starts empty and silently skips saving on exit (intentional).
- `app.log` is appended in the **current working directory**, not the data directory.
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
```

I can't create files while in Plan mode. Switch to the build agent and I'll write this to `/workspaces/420-5G4-ML/agent/AGENTS.md`.

---

## User

Write it, pretty please.

---

## Assistant

Created `/workspaces/420-5G4-ML/agent/AGENTS.md`, scoped entirely to `agent/`.

It covers:
- Verified build/run commands and the `-d/--data-dir` behavior (including the intentional no-save-without-`-d` case)
- CMake source-glob gotcha and warning flags
- Code map and the `Book`/`User`/`FileManager`/`Logger` responsibilities
- Exact `books.txt` / `users.txt` / CSV formats and separator differences
- Duplicate and borrowing consistency rules
- What to update when adding menu actions or log events
- Devcontainer scope and the fact that `README.md` is the graded TP write-up

I also verified the build succeeds and the non-interactive smoke command works, then cleaned up the generated `build/` and `app.log` so only `AGENTS.md` is new.

---

## User

Rename the file to lowercase

---

## Assistant

Renamed to `/workspaces/420-5G4-ML/agent/agents.md`.

One caveat: OpenCode and most agent tooling auto-discover the uppercase `AGENTS.md` by convention, so the lowercase file may not be picked up automatically. If you want it auto-loaded, you may need to reference it explicitly in `opencode.json` `instructions` (or similar).
