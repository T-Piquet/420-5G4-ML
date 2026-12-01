#include <pybind11/pybind11.h>

namespace py = pybind11;

PYBIND11_MODULE(bibliotheque_core, m) {
    m.doc() = "Bindings Python du gestionnaire de bibliotheque";
    m.attr("__version__") = "0.1.0";
}
