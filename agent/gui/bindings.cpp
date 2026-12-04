#include <optional>
#include <string>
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

vector<Book> copyBooks(const vector<Book*>& books) {
    vector<Book> copies;
    copies.reserve(books.size());
    for (const Book* book : books) {
        copies.push_back(*book);
    }
    return copies;
}

vector<User> copyUsers(const vector<User*>& users) {
    vector<User> copies;
    copies.reserve(users.size());
    for (const User* user : users) {
        copies.push_back(*user);
    }
    return copies;
}

}

PYBIND11_MODULE(bibliotheque_core, m) {
    m.doc() = "Bindings Python du gestionnaire de bibliotheque personnelle.";
    m.attr("__version__") = "1.0.0";

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const string&, const string&, const string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def_property("title", &Book::getTitle, &Book::setTitle)
        .def_property("author", &Book::getAuthor, &Book::setAuthor)
        .def_property("isbn", &Book::getISBN, &Book::setISBN)
        .def_property("available", &Book::getAvailability, &Book::setAvailability)
        .def_property("borrower_id", &Book::getBorrowerId, &Book::setBorrowerId)
        .def("check_out", &Book::checkOut, py::arg("borrower_id"))
        .def("return_book", &Book::returnBook)
        .def("to_string", &Book::toString)
        .def("__repr__", [](const Book& book) {
            return "<Book isbn='" + book.getISBN() + "' title='" + book.getTitle() + "'>";
        });

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const string&, const string&>(), py::arg("name"), py::arg("user_id"))
        .def_property("name", &User::getName, &User::setName)
        .def_property("user_id", &User::getUserId, &User::setUserId)
        .def_property_readonly("borrowed_books", &User::getBorrowedBooks)
        .def("borrow_book", &User::borrowBook, py::arg("isbn"))
        .def("return_book", &User::returnBook, py::arg("isbn"))
        .def("has_borrowed_book", &User::hasBorrowedBook, py::arg("isbn"))
        .def("borrowed_count", &User::getNumberOfBorrowedBooks)
        .def("to_string", &User::toString)
        .def("__repr__", [](const User& user) {
            return "<User id='" + user.getUserId() + "' name='" + user.getName() + "'>";
        });

    py::class_<Library>(m, "Library")
        .def(py::init<>())
        .def("add_book", [](Library& library, const Book& book) {
            library.addBook(book);
        }, py::arg("book"))
        .def("remove_book", &Library::removeBook, py::arg("isbn"))
        .def("find_book_by_isbn", [](Library& library, const string& isbn) -> optional<Book> {
            Book* book = library.findBookByISBN(isbn);
            if (!book) {
                return nullopt;
            }
            return *book;
        }, py::arg("isbn"))
        .def("search_books_by_title", [](Library& library, const string& title) {
            return copyBooks(library.searchBooksByTitle(title));
        }, py::arg("title"))
        .def("search_books_by_author", [](Library& library, const string& author) {
            return copyBooks(library.searchBooksByAuthor(author));
        }, py::arg("author"))
        .def("get_available_books", [](Library& library) {
            return copyBooks(library.getAvailableBooks());
        })
        .def("get_all_books", [](Library& library) {
            return copyBooks(library.getAllBooks());
        })
        .def("add_user", [](Library& library, const User& user) {
            library.addUser(user);
        }, py::arg("user"))
        .def("find_user_by_id", [](Library& library, const string& user_id) -> optional<User> {
            User* user = library.findUserById(user_id);
            if (!user) {
                return nullopt;
            }
            return *user;
        }, py::arg("user_id"))
        .def("get_all_users", [](Library& library) {
            return copyUsers(library.getAllUsers());
        })
        .def("check_out_book", &Library::checkOutBook, py::arg("isbn"), py::arg("user_id"))
        .def("return_book", &Library::returnBook, py::arg("isbn"))
        .def("get_total_books", &Library::getTotalBooks)
        .def("get_available_book_count", &Library::getAvailableBookCount)
        .def("get_checked_out_book_count", &Library::getCheckedOutBookCount);

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const string&, const string&>(),
             py::arg("books_file"), py::arg("users_file"))
        .def("save_library_data", &FileManager::saveLibraryData, py::arg("library"))
        .def("load_library_data", &FileManager::loadLibraryData, py::arg("library"))
        .def("create_backup", &FileManager::createBackup);
}
