#include <vector>

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "book.h"
#include "filemanager.h"
#include "library.h"
#include "user.h"

namespace py = pybind11;

using namespace std;

namespace {

// Les collections de la bibliothèque contiennent des unique_ptr. On renvoie
// des copies aux scripts Python : une liste Python ne peut donc jamais
// contenir de pointeurs invalides si la bibliothèque est modifiée ensuite.
vector<Book> copiesOf(const vector<Book*>& books) {
    vector<Book> copies;
    copies.reserve(books.size());
    for (const Book* book : books) {
        copies.push_back(*book);
    }
    return copies;
}

vector<User> copiesOf(const vector<User*>& users) {
    vector<User> copies;
    copies.reserve(users.size());
    for (const User* user : users) {
        copies.push_back(*user);
    }
    return copies;
}

}  // namespace

PYBIND11_MODULE(bibliotheque_py, m) {
    m.doc() = "Interface Python du systeme de gestion de bibliotheque (C++ / pybind11)";

    // ------------------------------------------------------------------
    // Book
    // ------------------------------------------------------------------
    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const string&, const string&, const string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def_property("title", &Book::getTitle, &Book::setTitle)
        .def_property("author", &Book::getAuthor, &Book::setAuthor)
        .def_property("isbn", &Book::getISBN, &Book::setISBN)
        .def_property("is_available", &Book::getAvailability, &Book::setAvailability)
        .def_property("borrower_id", &Book::getBorrowerId, &Book::setBorrowerId)
        .def("check_out", &Book::checkOut, py::arg("borrower_id"))
        .def("return_book", &Book::returnBook)
        .def("to_string", &Book::toString)
        .def("to_file_format", &Book::toFileFormat)
        .def("__repr__", [](const Book& book) {
            return "<Book '" + book.getTitle() + "' isbn=" + book.getISBN() + ">";
        });

    // ------------------------------------------------------------------
    // User
    // ------------------------------------------------------------------
    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const string&, const string&>(),
             py::arg("name"), py::arg("user_id"))
        .def_property("name", &User::getName, &User::setName)
        .def_property("user_id", &User::getUserId, &User::setUserId)
        .def_property_readonly("borrowed_books", &User::getBorrowedBooks)
        .def_property_readonly("number_of_borrowed_books", &User::getNumberOfBorrowedBooks)
        .def("borrow_book", &User::borrowBook, py::arg("isbn"))
        .def("return_book", &User::returnBook, py::arg("isbn"))
        .def("has_borrowed_book", &User::hasBorrowedBook, py::arg("isbn"))
        .def("to_string", &User::toString)
        .def("to_file_format", &User::toFileFormat)
        .def("__repr__", [](const User& user) {
            return "<User '" + user.getName() + "' id=" + user.getUserId() + ">";
        });

    // ------------------------------------------------------------------
    // Library
    // ------------------------------------------------------------------
    py::class_<Library>(m, "Library")
        .def(py::init<>())
        // Livres
        .def("add_book", &Library::addBook, py::arg("book"))
        .def("remove_book", &Library::removeBook, py::arg("isbn"))
        .def("find_book_by_isbn",
             [](Library& library, const string& isbn) -> py::object {
                 Book* book = library.findBookByISBN(isbn);
                 return book ? py::cast(*book) : py::none();
             },
             py::arg("isbn"))
        .def("search_books_by_title",
             [](Library& library, const string& title) {
                 return copiesOf(library.searchBooksByTitle(title));
             },
             py::arg("title"))
        .def("search_books_by_author",
             [](Library& library, const string& author) {
                 return copiesOf(library.searchBooksByAuthor(author));
             },
             py::arg("author"))
        .def("get_available_books",
             [](Library& library) { return copiesOf(library.getAvailableBooks()); })
        .def("get_all_books",
             [](Library& library) { return copiesOf(library.getAllBooks()); })
        // Utilisateurs
        .def("add_user", &Library::addUser, py::arg("user"))
        .def("find_user_by_id",
             [](Library& library, const string& user_id) -> py::object {
                 User* user = library.findUserById(user_id);
                 return user ? py::cast(*user) : py::none();
             },
             py::arg("user_id"))
        .def("get_all_users",
             [](Library& library) { return copiesOf(library.getAllUsers()); })
        // Emprunts
        .def("check_out_book", &Library::checkOutBook,
             py::arg("isbn"), py::arg("user_id"))
        .def("return_book", &Library::returnBook, py::arg("isbn"))
        // Statistiques
        .def_property_readonly("total_books", &Library::getTotalBooks)
        .def_property_readonly("available_book_count", &Library::getAvailableBookCount)
        .def_property_readonly("checked_out_book_count", &Library::getCheckedOutBookCount);

    // ------------------------------------------------------------------
    // FileManager
    // ------------------------------------------------------------------
    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const string&, const string&>(),
             py::arg("books_file"), py::arg("users_file"))
        .def("save_library_data", &FileManager::saveLibraryData, py::arg("library"))
        .def("load_library_data", &FileManager::loadLibraryData, py::arg("library"))
        .def("save_books_to_file", &FileManager::saveBooksToFile, py::arg("library"))
        .def("save_users_to_file", &FileManager::saveUsersToFile, py::arg("library"))
        .def("load_books_from_file", &FileManager::loadBooksFromFile, py::arg("library"))
        .def("load_users_from_file", &FileManager::loadUsersFromFile, py::arg("library"))
        .def("file_exists", &FileManager::fileExists, py::arg("filename"))
        .def("create_backup", &FileManager::createBackup);
}
