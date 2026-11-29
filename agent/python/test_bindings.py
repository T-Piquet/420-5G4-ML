import library_module 

library = library_module.Library()

book = library_module.Book(
    "Harry Potter",
    "J.K Rowling",
    "123456"
)

library.addBook(book)

print(
    library.getTotalBooks()
)