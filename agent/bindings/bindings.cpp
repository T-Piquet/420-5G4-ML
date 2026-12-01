#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <string>
#include <vector>

#include "book.h"
#include "user.h"
#include "library.h"
#include "filemanager.h"

namespace py = pybind11;

static std::vector<Book> copyBooks(const std::vector<Book*>& src) {
    std::vector<Book> out;
    out.reserve(src.size());
    for (const Book* b : src) out.push_back(*b);
    return out;
}

static std::vector<User> copyUsers(const std::vector<User*>& src) {
    std::vector<User> out;
    out.reserve(src.size());
    for (const User* u : src) out.push_back(*u);
    return out;
}

PYBIND11_MODULE(bibliotheque_core, m) {
    m.doc() = "Bindings pybind11 pour la bibliotheque C++";

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&, const std::string&>())
        .def_property_readonly("title", &Book::getTitle)
        .def_property_readonly("author", &Book::getAuthor)
        .def_property_readonly("isbn", &Book::getISBN)
        .def_property_readonly("available", &Book::getAvailability)
        .def_property_readonly("borrower_id", &Book::getBorrowerId);

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&>())
        .def_property_readonly("name", &User::getName)
        .def_property_readonly("user_id", &User::getUserId)
        .def_property_readonly("borrowed_books", &User::getBorrowedBooks);

    py::class_<Library>(m, "Library")
        .def(py::init<>())
        .def("add_book", &Library::addBook)
        .def("remove_book", &Library::removeBook)
        .def("find_book_by_isbn", [](Library& lib, const std::string& isbn) -> py::object {
            Book* b = lib.findBookByISBN(isbn);
            return b ? py::cast(*b) : py::none();
        })
        .def("search_by_title", [](Library& lib, const std::string& t) {
            return copyBooks(lib.searchBooksByTitle(t));
        })
        .def("search_by_author", [](Library& lib, const std::string& a) {
            return copyBooks(lib.searchBooksByAuthor(a));
        })
        .def("available_books", [](Library& lib) {
            return copyBooks(lib.getAvailableBooks());
        })
        .def("all_books", [](Library& lib) {
            return copyBooks(lib.getAllBooks());
        })
        .def("add_user", &Library::addUser)
        .def("find_user_by_id", [](Library& lib, const std::string& userId) -> py::object {
            User* u = lib.findUserById(userId);
            return u ? py::cast(*u) : py::none();
        })
        .def("all_users", [](Library& lib) {
            return copyUsers(lib.getAllUsers());
        })
        .def("check_out_book", &Library::checkOutBook)
        .def("return_book", &Library::returnBook)
        .def("total_books", &Library::getTotalBooks)
        .def("available_book_count", &Library::getAvailableBookCount)
        .def("checked_out_book_count", &Library::getCheckedOutBookCount);

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const std::string&, const std::string&>())
        .def("load_library_data", &FileManager::loadLibraryData)
        .def("save_library_data", &FileManager::saveLibraryData)
        .def("create_backup", &FileManager::createBackup);
}
