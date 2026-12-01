#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "book.h"
#include "user.h"

namespace py = pybind11;

PYBIND11_MODULE(bibliotheque_core, m) {
    m.doc() = "Bindings Python du gestionnaire de bibliotheque";
    m.attr("__version__") = "0.2.0";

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
}
