# Phase 2 - Service Python et tests

**Session ID:** ses_dd65ef5ffffe8ADaOvDMFTKyiD
**Created:** 11/29/2026, 11:25:49 PM
**Updated:** 11/30/2026, 2:30:26 AM

---

## User

Good work! Now, please implement phase 2, the tests and services.

---

## Assistant

Phase 2 is implemented.

## New files

**`gui/models.py`** — frozen dataclasses:
- `BookView` (title, author, isbn, availability, borrower)
- `UserView` (name, id, borrowed ISBNs)
- `Stats` (users, available books, borrowed books)

**`gui/service.py`** — thin wrapper over `bibliotheque_core`:
- Loads `data/books.txt` and `data/users.txt` at construction.
- Books: list, search by title/author, add, remove, checkout, return.
- Users: list, add.
- Stats, CSV import/export, backup, save.
- `add_book` / `add_user` use `verifyBookConflict` / `verifyUserConflict`.
- Returns bool/int only; ignores C++ stdout.
- `backup()` treats an exception from `createBackup` as failure.

**`tests/conftest.py`** — adds the workspace root and `build/python` to `sys.path`, plus a `service` fixture using `tmp_path`.

**`tests/test_service.py`** — the five planned tests:
1. add/list + duplicate rejection
2. checkout/return success and failure
3. statistics
4. CSV import/export for books and users
5. save/load round-trip and file formats

## Acceptance

```bash
python3 -m pytest -q
# 5 passed in 0.01s
```

I also loaded the real `data/` directory read-only: 41 books, 25 users, 27 available, 14 borrowed. Tests only use `tmp_path`; `data/` is untouched.

---

## User

I moved the tests inside the `gui` folder since they were related to the Python GUI code. Make sure that the acceptance test still works.

---

## Assistant

The acceptance test still works with the new layout.

```bash
cd /workspaces/420-5G4-ML/agent
python3 -m pytest -q
# 5 passed in 0.03s
```

`gui/tests/conftest.py` correctly resolves the workspace root with `parents[2]`, so `gui.service` and `build/python/bibliotheque_core` are both importable. `PLAN.md` already points to the new `gui/tests/` paths, so no other changes were needed.

---
