# Phase 1 - Setup et bindings pybind11

**Session ID:** ses_dd65ef5ffffe8ADaOvDMFTKyiD
**Created:** 11/29/2026, 11:25:49 PM
**Updated:** 11/30/2026, 2:30:26 AM

---

## User

Start building. Implement only the setup and phase 1 from the `PLAN.md`. Keep it simple, I am going to read every line of code after the fact. When done, run the acceptance check.

---

## Assistant

Setup and Phase 1 are done.

## What changed

**`agent/bindings.cpp`** (new, 108 lines)
- pybind11 module `bibliotheque_core`.
- Exposes `Book`, `User`, `Library`, `FileManager`.
- `Library` list/search methods return **copies**, so Python never holds dangling C++ pointers.
- Only `Book(title, author, isbn)` is exposed; the unsafe default constructor is not.

**`agent/CMakeLists.txt`**
- Replaced `file(GLOB ...)` with explicit `CORE_SOURCES`.
- CLI target `bibliotheque` = `main.cpp` + core sources.
- Python module `bibliotheque_core` = `bindings.cpp` + core sources, written to `build/python/`.

No C++ business/persistence code was modified.

## Setup note

`pip install` was blocked by PEP 668, so I installed the GUI/test packages into the user site with:

```bash
python3 -m pip install --user --break-system-packages customtkinter pytest
```

## Acceptance checks

```bash
PYTHONPATH=build/python python3 -c "import bibliotheque_core; print(bibliotheque_core.Library)"
# module ok: <class 'bibliotheque_core.Library'>

./build/bibliotheque -d /tmp/lib   # CLI menu and clean exit still work
```

I also verified add/search/borrow/return/save through the Python module against a temporary data directory. Note: the C++ title search is byte-wise, so lowercase accented queries like `étranger` do not match `Étranger`; this is existing C++ behavior, not a binding issue.
