cmake_minimum_required(VERSION 3.21)
project(bibliotheque)

# Sources communes au CLI et au module Python.
set(CORE_SOURCES
    book.cpp
    user.cpp
    library.cpp
    filemanager.cpp
    logger.cpp
    utils.cpp
)

# CLI : main.cpp contient le point d'entree.
add_executable(bibliotheque main.cpp ${CORE_SOURCES})

# Specifie qu'on veut la version C++17 du langage
set_target_properties(bibliotheque PROPERTIES
    CXX_STANDARD 17
    CXX_STANDARD_REQUIRED YES
    CXX_EXTENSIONS NO
)

# flag pour tous les warnings possible
target_compile_options(bibliotheque PRIVATE -Wall -Wextra -Wpedantic)

# Module Python utilise par l'interface graphique.
find_package(pybind11 CONFIG REQUIRED)
pybind11_add_module(bibliotheque_core bindings.cpp ${CORE_SOURCES})

set_target_properties(bibliotheque_core PROPERTIES
    CXX_STANDARD 17
    CXX_STANDARD_REQUIRED YES
    CXX_EXTENSIONS NO
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/python"
)

target_compile_options(bibliotheque_core PRIVATE -Wall -Wextra -Wpedantic)
