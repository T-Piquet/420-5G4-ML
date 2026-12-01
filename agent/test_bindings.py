from pathlib import Path

import bibliotheque_core as core

lib = core.Library()
fm = core.FileManager("data/books.txt", "data/users.txt")
fm.load_library_data(lib)

books = lib.all_books()
print(f"{len(books)} livres chargés")
for b in books[:3]:
    print(b.title, "|", b.author, "|", b.isbn, "|", b.available)

expected = len([l for l in Path("data/books.txt").read_text().splitlines() if l])
assert len(books) == expected
print("OK")
