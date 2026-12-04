#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "library.h"
#include "filemanager.h"

using namespace std;
namespace py = pybind11;

PYBIND11_MODULE(bibliotheque_core, m) {
    m.doc() = "API Python de la bibliotheque";

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const string&, const string&, const string&>())
        .def_property("title", &Book::getTitle, &Book::setTitle)
        .def_property("author", &Book::getAuthor, &Book::setAuthor)
        .def_property("isbn", &Book::getISBN, &Book::setISBN)
        .def_property("isAvailable", &Book::getAvailability, &Book::setAvailability)
        .def_property("borrowerId", &Book::getBorrowerId, &Book::setBorrowerId)
        .def("check_out", &Book::checkOut, py::arg("borrowerId"))
        .def("return_book", &Book::returnBook)
        .def("to_string", &Book::toString)
        .def("to_file_format", &Book::toFileFormat)
        .def("from_file_format", &Book::fromFileFormat, py::arg("line"))
        .def("__repr__", [](const Book &b){
            return "<Book " + b.getISBN() + ">";
        });
    
    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const string&, const string&>())
        .def_property("name", &User::getName, &User::setName)
        .def_property("userId", &User::getUserId, &User::setUserId)
        .def("borrow_book", &User::borrowBook, py::arg("isbn"))
        .def("return_book", &User::returnBook, py::arg("isbn"))
        .def("has_borrowed_book", &User::hasBorrowedBook, py::arg("isbn"))
        .def("get_number_of_borrowed_books", &User::getNumberOfBorrowedBooks)
        .def("to_string", &User::toString)
        .def("to_file_format", &User::toFileFormat)
        .def("from_file_format", &User::fromFileFormat, py::arg("line"))
        .def("__repr__", [](const User &u){
            return "<User " + u.getUserId() + ">";
        });

    py::class_<Library>(m, "Library")
        .def(py::init<>())
        .def("add_book", &Library::addBook, py::arg("book"))
        .def("remove_book", &Library::removeBook, py::arg("isbn"))
        .def("get_book", [](Library &lib, const string& isbn) -> optional<Book> {
            Book* b = lib.findBookByISBN(isbn);
            if(!b) return nullopt;
            return *b;
        }, py::arg("isbn"))
        .def("search_books_by_title", [](Library& lib, const string& title) {
            vector<Book> out;
            for(Book* b : lib.searchBooksByTitle(title)) out.push_back(*b);
            return out;
        }, py::arg("title"))
        .def("search_books_by_author", [](Library& lib, const string& author) {
            vector<Book> out;
            for(Book* b : lib.searchBooksByAuthor(author)) out.push_back(*b);
            return out;
        }, py::arg("author"))
        .def("get_available_books", [](Library& lib) {
            vector<Book> out;
            for(Book* b : lib.getAvailableBooks()) out.push_back(*b);
            return out;
        })
        .def("get_all_books", [](Library& lib) {
            vector<Book> out;
            for(Book* b : lib.getAllBooks()) out.push_back(*b);
            return out;
        })
        .def("get_user", [](Library &lib, const string& id) -> optional<User> {
            User* u = lib.findUserById(id);
            if(!u) return nullopt;
            return *u;
        }, py::arg("userId"))
        .def("add_user", &Library::addUser, py::arg("user"))
        .def("get_user", [](Library& lib, const string& id) -> optional<User> {
            User* u = lib.findUserById(id);
            if(!u) return nullopt;
            return *u;
        }, py::arg("userId"))
        .def("get_all_users", [](Library& lib) {
            vector<User> out;
            for(User* u : lib.getAllUsers()) out.push_back(*u);
            return out;
        })
        .def("check_out_book", &Library::checkOutBook, py::arg("isbn"), py::arg("userId"))
        .def("return_book", &Library::returnBook, py::arg("isbn"))
        .def("display", [](Library& lib) {
            py::dict d;
            vector<Book> books;
            for(Book* b : lib.getAllBooks()) books.push_back(*b);
            d["display_all_books"] = books;
            vector<Book> available;
            for(Book* b : lib.getAvailableBooks()) available.push_back(*b);
            d["diplay_available_books"] = available;
            vector<User> users;
            for(User* u : lib.getAllUsers()) users.push_back(*u);
            d["display_all_users"] = users;
            return d;
        })
        .def("stats", [](Library& lib) {
            py::dict d;
            d["get_total_books"] = lib.getTotalBooks();
            d["get_available_book_count"] = lib.getAvailableBookCount();
            d["get_checked_out_book_count"] = lib.getCheckedOutBookCount();
            return d;
        });

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const string&, const string&>(), py::arg("booksFile"), py::arg("usersFile"))
        .def("save_library", &FileManager::saveLibraryData, py::arg("library"))
        .def("load_library", &FileManager::loadLibraryData, py::arg("library"))
        .def("save_books", &FileManager::saveBooksToFile, py::arg("library"))
        .def("save_users", &FileManager::saveUsersToFile, py::arg("library"))
        .def("load_books", &FileManager::loadBooksFromFile, py::arg("library"))
        .def("load_users", &FileManager::loadUsersFromFile, py::arg("library"))
        .def("file_exists", &FileManager::fileExists, py::arg("filename"))
        .def("create_backup", &FileManager::createBackup);
}