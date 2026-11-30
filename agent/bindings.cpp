#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "book.h"
#include "user.h"
#include "library.h"
#include "filemanager.h"

namespace py = pybind11;
using namespace std;

// Les getters de Library renvoient des pointeurs internes : on copie les objets
// pour que Python ne garde jamais de pointeur vers le C++.
static vector<Book> copyBooks(const vector<Book*>& books) {
    vector<Book> copies;
    for (const Book* book : books) {
        copies.push_back(*book);
    }
    return copies;
}

static vector<User> copyUsers(const vector<User*>& users) {
    vector<User> copies;
    for (const User* user : users) {
        copies.push_back(*user);
    }
    return copies;
}

PYBIND11_MODULE(bibliotheque_core, m) {
    m.doc() = "Acces Python au coeur C++ de la bibliotheque";

    py::class_<Book>(m, "Book")
        .def(py::init<const string&, const string&, const string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def("get_title", &Book::getTitle)
        .def("get_author", &Book::getAuthor)
        .def("get_isbn", &Book::getISBN)
        .def("get_availability", &Book::getAvailability)
        .def("get_borrower_id", &Book::getBorrowerId)
        .def("set_title", &Book::setTitle)
        .def("set_author", &Book::setAuthor)
        .def("set_isbn", &Book::setISBN)
        .def("set_availability", &Book::setAvailability)
        .def("set_borrower_id", &Book::setBorrowerId)
        .def("check_out", &Book::checkOut)
        .def("return_book", &Book::returnBook)
        .def("to_string", &Book::toString);

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const string&, const string&>(),
             py::arg("name"), py::arg("user_id"))
        .def("get_name", &User::getName)
        .def("get_user_id", &User::getUserId)
        .def("get_borrowed_books", &User::getBorrowedBooks)
        .def("set_name", &User::setName)
        .def("set_user_id", &User::setUserId)
        .def("borrow_book", &User::borrowBook)
        .def("return_book", &User::returnBook)
        .def("has_borrowed_book", &User::hasBorrowedBook)
        .def("get_number_of_borrowed_books", &User::getNumberOfBorrowedBooks)
        .def("to_string", &User::toString);

    py::class_<Library>(m, "Library")
        .def(py::init<>())
        .def("add_book", &Library::addBook)
        .def("remove_book", &Library::removeBook)
        .def("search_books_by_title",
             [](Library& library, const string& title) {
                 return copyBooks(library.searchBooksByTitle(title));
             })
        .def("search_books_by_author",
             [](Library& library, const string& author) {
                 return copyBooks(library.searchBooksByAuthor(author));
             })
        .def("get_available_books",
             [](Library& library) {
                 return copyBooks(library.getAvailableBooks());
             })
        .def("get_all_books",
             [](Library& library) {
                 return copyBooks(library.getAllBooks());
             })
        .def("add_user", &Library::addUser)
        .def("get_all_users",
             [](Library& library) {
                 return copyUsers(library.getAllUsers());
             })
        .def("check_out_book", &Library::checkOutBook)
        .def("return_book", &Library::returnBook)
        .def("get_total_books", &Library::getTotalBooks)
        .def("get_available_book_count", &Library::getAvailableBookCount)
        .def("get_checked_out_book_count", &Library::getCheckedOutBookCount);

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const string&, const string&>(),
             py::arg("books_file"), py::arg("users_file"))
        .def("save_library_data", &FileManager::saveLibraryData)
        .def("load_library_data", &FileManager::loadLibraryData)
        .def("create_backup", &FileManager::createBackup)
        .def("get_last_error", &FileManager::getLastError)
        .def("import_books_csv", &FileManager::importBooksCSV)
        .def("import_users_csv", &FileManager::importUsersCSV)
        .def("save_books_to_csv", &FileManager::saveBooksToCSV)
        .def("save_users_to_csv", &FileManager::saveUsersToCSV)
        .def("verify_book_conflict", &FileManager::verifyBookConflict)
        .def("verify_user_conflict", &FileManager::verifyUserConflict);
}
