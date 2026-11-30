cmake_minimum_required(VERSION 3.21)
project(bibliotheque)

# Specifie qu'on veut la version C++17 du langage
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

# Logique metier partagee entre le CLI et le module Python.
# main.cpp et bindings.cpp ne sont PAS dans cette liste : chacun a son propre point d'entree.
add_library(bibliotheque_core STATIC
    book.cpp
    user.cpp
    library.cpp
    filemanager.cpp
)

# PIC obligatoire : ce code est aussi lie dans un module Python (.so).
set_target_properties(bibliotheque_core PROPERTIES POSITION_INDEPENDENT_CODE ON)

# flag pour tous les warnings possible
target_compile_options(bibliotheque_core PRIVATE -Wall -Wextra -Wpedantic)

# Executable CLI existant : inchange, il utilise juste la bibliotheque statique.
add_executable(bibliotheque main.cpp)
target_link_libraries(bibliotheque PRIVATE bibliotheque_core)
target_compile_options(bibliotheque PRIVATE -Wall -Wextra -Wpedantic)

# Module Python (.so) construit depuis bindings.cpp.
# pybind11_add_module ajoute automatiquement les chemins d'inclusion et le suffixe Python.
find_package(pybind11 CONFIG REQUIRED)
pybind11_add_module(bibliotheque_cpp bindings.cpp)
target_link_libraries(bibliotheque_cpp PRIVATE bibliotheque_core)
