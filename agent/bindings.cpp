#include <string>
#include <vector>

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "filemanager.h"
#include "library.h"

namespace py = pybind11;

namespace {

std::vector<std::string> book_lines(Library& library) {
    std::vector<std::string> lines;
    for (Book* book : library.getAllBooks()) {
        lines.push_back(book->toString());
    }
    return lines;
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
}
