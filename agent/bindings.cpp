// Ce fichier expose les classes C++ à Python avec pybind11.
// Il ne contient aucune logique métier : il ne fait que déclarer ce que Python
// a le droit d'appeler.

#include <pybind11/pybind11.h>
#include <pybind11/stl.h> // convertit std::string et std::vector en str et list

#include "book.h"
#include "filemanager.h"
#include "library.h"
#include "user.h"

namespace py = pybind11;

PYBIND11_MODULE(bibliotheque_cpp, m) {
    m.doc() = "Bindings pybind11 du systeme de gestion de bibliotheque";

    // ---------------------------------------------------------------
    // Book : lecture des informations + modification du titre/auteur.
    // L'ISBN n'est pas modifiable, c'est la cle du livre.
    // ---------------------------------------------------------------
    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const string&, const string&, const string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def("getTitle", &Book::getTitle)
        .def("getAuthor", &Book::getAuthor)
        .def("getISBN", &Book::getISBN)
        .def("getAvailability", &Book::getAvailability)
        .def("getBorrowerId", &Book::getBorrowerId)
        .def("setTitle", &Book::setTitle, py::arg("title"))
        .def("setAuthor", &Book::setAuthor, py::arg("author"))
        .def("toString", &Book::toString);

    // ---------------------------------------------------------------
    // User : lecture des informations + modification du nom.
    // L'identifiant n'est pas modifiable, c'est la cle de l'utilisateur.
    // ---------------------------------------------------------------
    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const string&, const string&>(),
             py::arg("name"), py::arg("userId"))
        .def("getName", &User::getName)
        .def("getUserId", &User::getUserId)
        .def("getBorrowedBooks", &User::getBorrowedBooks)
        .def("getNumberOfBorrowedBooks", &User::getNumberOfBorrowedBooks)
        .def("setName", &User::setName, py::arg("name"))
        .def("toString", &User::toString);

    // ---------------------------------------------------------------
    // Library : toutes les operations utilisees par l'interface.
    // reference_internal : le Book* renvoye pointe vers un livre possede
    // par la Library, Python ne doit donc pas le detruire lui-meme.
    // ---------------------------------------------------------------
    py::class_<Library>(m, "Library")
        .def(py::init<>())
        .def("addBook", &Library::addBook, py::arg("book"))
        .def("removeBook", &Library::removeBook, py::arg("isbn"))
        .def("findBookByISBN", &Library::findBookByISBN, py::arg("isbn"),
             py::return_value_policy::reference_internal)
        .def("getAvailableBooks", &Library::getAvailableBooks,
             py::return_value_policy::reference_internal)
        .def("getAllBooks", &Library::getAllBooks,
             py::return_value_policy::reference_internal)
        .def("addUser", &Library::addUser, py::arg("user"))
        .def("removeUser", &Library::removeUser, py::arg("userId"))
        .def("findUserById", &Library::findUserById, py::arg("userId"),
             py::return_value_policy::reference_internal)
        .def("getAllUsers", &Library::getAllUsers,
             py::return_value_policy::reference_internal)
        .def("checkOutBook", &Library::checkOutBook,
             py::arg("isbn"), py::arg("userId"))
        .def("returnBook", &Library::returnBook, py::arg("isbn"))
        .def("getTotalBooks", &Library::getTotalBooks)
        .def("getAvailableBookCount", &Library::getAvailableBookCount)
        .def("getCheckedOutBookCount", &Library::getCheckedOutBookCount);

    // ---------------------------------------------------------------
    // FileManager : lecture et ecriture des fichiers books.txt/users.txt.
    // ---------------------------------------------------------------
    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const string&, const string&>(),
             py::arg("booksFile"), py::arg("usersFile"))
        .def("loadLibraryData", &FileManager::loadLibraryData, py::arg("library"))
        .def("saveLibraryData", &FileManager::saveLibraryData, py::arg("library"))
        .def("createBackup", &FileManager::createBackup);
}
