import bibliotheque_core as core

lib = core.Library()
fm = core.FileManager("data/books.txt", "data/users.txt")
fm.load_library_data(lib)

books = lib.all_books()
print(f"{len(books)} livres chargés")
for b in books[:3]:
    print(b.title, "|", b.author, "|", b.isbn, "|", b.available)

assert len(books) == 41
print("OK")
