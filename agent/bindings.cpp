#include <string>
#include <vector>

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "filemanager.h"
#include "library.h"

namespace py = pybind11;

namespace {

bool valid_field(const std::string& value) {
    return !value.empty() && value.find('|') == std::string::npos &&
           value.find('\n') == std::string::npos && value.find('\r') == std::string::npos;
}

bool valid_book_fields(const std::string& title, const std::string& author,
                       const std::string& isbn, bool available,
                       const std::string& borrower_id) {
    return valid_field(title) && valid_field(author) && valid_field(isbn) &&
           (available || valid_field(borrower_id));
}

std::vector<std::string> book_lines(Library& library) {
    std::vector<std::string> lines;
    for (Book* book : library.getAllBooks()) {
        lines.push_back(book->toString());
    }
    return lines;
}

std::vector<py::dict> book_records(Library& library) {
    std::vector<py::dict> records;
    for (Book* book : library.getAllBooks()) {
        py::dict record;
        record["title"] = book->getTitle();
        record["author"] = book->getAuthor();
        record["isbn"] = book->getISBN();
        record["available"] = book->getAvailability();
        record["borrower_id"] = book->getBorrowerId();
        records.push_back(record);
    }
    return records;
}

std::vector<std::string> user_ids(Library& library) {
    std::vector<std::string> ids;
    for (User* user : library.getAllUsers()) {
        ids.push_back(user->getUserId());
    }
    return ids;
}

std::vector<py::dict> user_records(Library& library) {
    std::vector<py::dict> records;
    for (User* user : library.getAllUsers()) {
        py::dict record;
        record["id"] = user->getUserId();
        record["name"] = user->getName();
        record["borrowed_books"] = user->getBorrowedBooks();
        records.push_back(record);
    }
    return records;
}

bool add_book(Library& library, const std::string& title, const std::string& author,
              const std::string& isbn, bool available, const std::string& borrower_id) {
    if (!valid_book_fields(title, author, isbn, available, borrower_id)) {
        return false;
    }
    if (library.findBookByISBN(isbn) != nullptr) {
        return false;
    }
    if (!available && library.findUserById(borrower_id) == nullptr) {
        return false;
    }

    Book book(title, author, isbn);
    library.addBook(book);
    if (!available) {
        library.checkOutBook(isbn, borrower_id);
    }
    return true;
}

bool update_book(Library& library, const std::string& old_isbn,
                 const std::string& title, const std::string& author,
                 const std::string& new_isbn, bool available,
                 const std::string& borrower_id) {
    Book* book = library.findBookByISBN(old_isbn);
    if (book == nullptr) {
        return false;
    }
    if (!valid_book_fields(title, author, new_isbn, available, borrower_id)) {
        return false;
    }
    if (new_isbn != old_isbn && library.findBookByISBN(new_isbn) != nullptr) {
        return false;
    }
    if (new_isbn != old_isbn && !book->getAvailability()) {
        return false;
    }
    if (!available && library.findUserById(borrower_id) == nullptr) {
        return false;
    }

    if (!book->getAvailability()) {
        library.returnBook(old_isbn);
    }

    book->setTitle(title);
    book->setAuthor(author);
    book->setISBN(new_isbn);
    book->setAvailability(true);
    book->setBorrowerId("");

    if (!available && !library.checkOutBook(new_isbn, borrower_id)) {
        return false;
    }
    return true;
}

bool add_user(Library& library, const std::string& name, const std::string& user_id) {
    if (!valid_field(name) || !valid_field(user_id)) {
        return false;
    }
    if (library.findUserById(user_id) != nullptr) {
        return false;
    }

    User user(name, user_id);
    library.addUser(user);
    return true;
}

bool update_user(Library& library, const std::string& old_id,
                 const std::string& name, const std::string& new_id) {
    User* user = library.findUserById(old_id);
    if (user == nullptr) {
        return false;
    }
    if (!valid_field(name) || !valid_field(new_id)) {
        return false;
    }
    if (new_id != old_id) {
        if (user->getNumberOfBorrowedBooks() > 0) {
            return false;
        }
        if (library.findUserById(new_id) != nullptr) {
            return false;
        }
        for (Book* book : library.getAllBooks()) {
            if (book->getBorrowerId() == old_id) {
                book->setBorrowerId(new_id);
            }
        }
    }

    user->setName(name);
    user->setUserId(new_id);
    return true;
}

bool remove_user(Library& library, const std::string& user_id) {
    User* user = library.findUserById(user_id);
    if (user == nullptr) {
        return false;
    }

    std::vector<std::string> borrowed = user->getBorrowedBooks();
    for (const std::string& isbn : borrowed) {
        library.returnBook(isbn);
    }
    return library.removeUser(user_id);
}

bool save_with_backup(FileManager& manager, Library& library) {
    return manager.createBackup() && manager.saveLibraryData(library);
}

}

PYBIND11_MODULE(bibliotheque, m) {
    py::class_<Library>(m, "Library")
        .def(py::init<>())
        .def("get_total_books", &Library::getTotalBooks)
        .def("get_available_book_count", &Library::getAvailableBookCount)
        .def("get_checked_out_book_count", &Library::getCheckedOutBookCount);

    py::class_<FileManager>(m, "FileManager")
        .def(py::init<const std::string&, const std::string&>())
        .def("load_library_data", &FileManager::loadLibraryData);

    m.def("book_lines", &book_lines);
    m.def("book_records", &book_records);
    m.def("user_ids", &user_ids);
    m.def("user_records", &user_records);
    m.def("add_book", &add_book);
    m.def("update_book", &update_book);
    m.def("add_user", &add_user);
    m.def("update_user", &update_user);
    m.def("remove_user", &remove_user);
    m.def("save_with_backup", &save_with_backup);
}
