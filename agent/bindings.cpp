// Interface pybind11 : expose la logique C++ de la bibliothèque au code Python (GUI customTkinter).
//
// Les objets Book et User sont possédés par Library (unique_ptr). Les fonctions qui
// retournent des pointeurs utilisent donc reference_internal : Python reçoit une
// référence, et Library reste vivante tant qu'une de ces références existe.

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <pybind11/iostream.h>

#include "book.h"
#include "user.h"
#include "library.h"
#include "filemanager.h"

namespace py = pybind11;

PYBIND11_MODULE(bibliotheque_cpp, m) {
    m.doc() = "Gestion de bibliothèque personnelle (logique C++ du TP)";

    // Les messages affichés avec cout côté C++ sont redirigés vers sys.stdout de Python,
    // ce qui permet à la GUI de les récupérer.
    using redirect = py::call_guard<py::scoped_ostream_redirect>;

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&, const std::string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def("get_title", &Book::getTitle)
        .def("get_author", &Book::getAuthor)
        .def("get_isbn", &Book::getISBN)
        .def("is_available", &Book::getAvailability)
        .def("get_borrower", &Book::getBorrowerId)
        .def("to_string", &Book::toString)
        .def("__repr__", [](const Book& b) { return "<Book " + b.toString() + ">"; });

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("name"), py::arg("user_id"))
        .def("get_name", &User::getName)
        .def("get_user_id", &User::getUserId)
        .def("get_borrowed_books", &User::getBorrowedBooks)
        .def("get_number_of_borrowed_books", &User::getNumberOfBorrowedBooks)
        .def("has_borrowed_book", &User::hasBorrowedBook)
        .def("to_string", &User::toString)
        .def("__repr__", [](const User& u) { return "<User " + u.getUserId() + " " + u.getName() + ">"; });

    const auto ref = py::return_value_policy::reference_internal;

    py::class_<Library>(m, "Library")
        .def(py::init<>())
        // Livres
        .def("add_book", &Library::addBook, py::arg("book"))
        .def("remove_book", &Library::removeBook, py::arg("isbn"))
        .def("find_book_by_isbn", &Library::findBookByISBN, py::arg("isbn"), ref)
        .def("search_books_by_title", &Library::searchBooksByTitle, py::arg("title"), ref)
        .def("search_books_by_author", &Library::searchBooksByAuthor, py::arg("author"), ref)
        .def("get_available_books", &Library::getAvailableBooks, ref)
        .def("get_all_books", &Library::getAllBooks, ref)
        // Utilisateurs
        .def("add_user", &Library::addUser, py::arg("user"))
        .def("find_user_by_id", &Library::findUserById, py::arg("user_id"), ref)
        .def("get_all_users", &Library::getAllUsers, ref)
        // Emprunts
        .def("check_out_book", &Library::checkOutBook, py::arg("isbn"), py::arg("user_id"))
        .def("return_book", &Library::returnBook, py::arg("isbn"))
        // Statistiques
        .def("get_total_books", &Library::getTotalBooks)
        .def("get_available_book_count", &Library::getAvailableBookCount)
        .def("get_checked_out_book_count", &Library::getCheckedOutBookCount);

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("books_file"), py::arg("users_file"))
        .def("load_library_data", &FileManager::loadLibraryData, py::arg("library"), redirect())
        .def("save_library_data", &FileManager::saveLibraryData, py::arg("library"), redirect())
        .def("create_backup", &FileManager::createBackup, redirect());
}
