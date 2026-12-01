#include <optional>
#include <vector>

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "book.h"
#include "filemanager.h"
#include "library.h"
#include "user.h"

namespace py = pybind11;

namespace {

std::vector<Book> copyBooks(const std::vector<Book*>& books) {
    std::vector<Book> copies;
    copies.reserve(books.size());
    for (const Book* book : books) {
        copies.push_back(*book);
    }
    return copies;
}

std::vector<User> copyUsers(const std::vector<User*>& users) {
    std::vector<User> copies;
    copies.reserve(users.size());
    for (const User* user : users) {
        copies.push_back(*user);
    }
    return copies;
}

} // namespace

PYBIND11_MODULE(bibliotheque_core, m) {
    m.doc() = "Bindings Python du gestionnaire de bibliotheque";
    m.attr("__version__") = "0.3.0";

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&, const std::string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def_property("title",
             [](const Book& book) { return book.getTitle(); },
             [](Book& book, const std::string& title) { book.setTitle(title); })
        .def_property("author",
             [](const Book& book) { return book.getAuthor(); },
             [](Book& book, const std::string& author) { book.setAuthor(author); })
        .def_property("isbn",
             [](const Book& book) { return book.getISBN(); },
             [](Book& book, const std::string& isbn) { book.setISBN(isbn); })
        .def_property("available",
             [](const Book& book) { return book.getAvailability(); },
             [](Book& book, bool available) { book.setAvailability(available); })
        .def_property("borrower_id",
             [](const Book& book) { return book.getBorrowerId(); },
             [](Book& book, const std::string& id) { book.setBorrowerId(id); })
        .def("__str__", &Book::toString);

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("name"), py::arg("user_id"))
        .def_property("name",
             [](const User& user) { return user.getName(); },
             [](User& user, const std::string& name) { user.setName(name); })
        .def_property("user_id",
             [](const User& user) { return user.getUserId(); },
             [](User& user, const std::string& id) { user.setUserId(id); })
        .def_property_readonly("borrowed_books",
             [](const User& user) { return user.getBorrowedBooks(); })
        .def("borrowed_count", &User::getNumberOfBorrowedBooks)
        .def("__str__", &User::toString);

    py::class_<Library>(m, "Library")
        .def(py::init<>())
        // Livres
        .def("add_book", &Library::addBook, py::arg("book"))
        .def("remove_book", &Library::removeBook, py::arg("isbn"))
        .def("find_book_by_isbn",
             [](Library& library, const std::string& isbn) -> std::optional<Book> {
                 Book* book = library.findBookByISBN(isbn);
                 if (book == nullptr) {
                     return std::nullopt;
                 }
                 return *book;
             },
             py::arg("isbn"))
        .def("search_books_by_title",
             [](Library& library, const std::string& title) {
                 return copyBooks(library.searchBooksByTitle(title));
             },
             py::arg("title"))
        .def("search_books_by_author",
             [](Library& library, const std::string& author) {
                 return copyBooks(library.searchBooksByAuthor(author));
             },
             py::arg("author"))
        .def("available_books",
             [](Library& library) { return copyBooks(library.getAvailableBooks()); })
        .def("all_books",
             [](Library& library) { return copyBooks(library.getAllBooks()); })
        // Usagers
        .def("add_user", &Library::addUser, py::arg("user"))
        .def("find_user_by_id",
             [](Library& library, const std::string& user_id) -> std::optional<User> {
                 User* user = library.findUserById(user_id);
                 if (user == nullptr) {
                     return std::nullopt;
                 }
                 return *user;
             },
             py::arg("user_id"))
        .def("all_users",
             [](Library& library) { return copyUsers(library.getAllUsers()); })
        // Emprunts
        .def("check_out_book", &Library::checkOutBook,
             py::arg("isbn"), py::arg("user_id"))
        .def("return_book", &Library::returnBook, py::arg("isbn"))
        // Statistiques
        .def("total_books", &Library::getTotalBooks)
        .def("available_book_count", &Library::getAvailableBookCount)
        .def("checked_out_book_count", &Library::getCheckedOutBookCount)
        .def("user_count",
             [](Library& library) { return library.getAllUsers().size(); });

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("books_file"), py::arg("users_file"))
        .def("load_library_data", &FileManager::loadLibraryData, py::arg("library"))
        .def("save_library_data", &FileManager::saveLibraryData, py::arg("library"))
        .def("file_exists", &FileManager::fileExists, py::arg("filename"))
        .def("create_backup", &FileManager::createBackup);
}
