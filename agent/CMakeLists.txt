cmake_minimum_required(VERSION 3.21)
project(bibliotheque)

# Logique métier partagée entre le programme console et le module Python
set(CORE_SOURCES book.cpp user.cpp library.cpp filemanager.cpp)

add_library(bibliotheque_core STATIC ${CORE_SOURCES})
# -fPIC : nécessaire pour lier cette librairie dans le module Python (.so)
set_target_properties(bibliotheque_core PROPERTIES POSITION_INDEPENDENT_CODE ON)

# Programme console original
add_executable(${PROJECT_NAME} main.cpp)
target_link_libraries(${PROJECT_NAME} PRIVATE bibliotheque_core)

# Specifie qu'on veut la version C++17 du langage
foreach(cible bibliotheque_core ${PROJECT_NAME})
    set_target_properties(${cible} PROPERTIES
        CXX_STANDARD 17
        CXX_STANDARD_REQUIRED YES
        CXX_EXTENSIONS NO
    )
    # flag pour tous les warnings possible
    target_compile_options(${cible} PRIVATE -Wall -Wextra -Wpedantic)
endforeach()

# Module Python (pybind11) utilisé par la GUI customTkinter.
# Configurer avec : cmake -B build -Dpybind11_DIR=$(python -m pybind11 --cmakedir)
set(PYBIND11_FINDPYTHON ON)
find_package(Python COMPONENTS Interpreter Development.Module)
if(Python_FOUND)
    find_package(pybind11 CONFIG)
endif()
if(Python_FOUND AND pybind11_FOUND)
    pybind11_add_module(bibliotheque_cpp bindings.cpp)
    target_link_libraries(bibliotheque_cpp PRIVATE bibliotheque_core)
    set_target_properties(bibliotheque_cpp PROPERTIES
        CXX_STANDARD 17
        CXX_STANDARD_REQUIRED YES
        # Le .so est placé à côté de la GUI pour pouvoir l'importer directement
        LIBRARY_OUTPUT_DIRECTORY ${CMAKE_SOURCE_DIR}/gui
    )
else()
    message(STATUS "Python (en-têtes) ou pybind11 introuvable : seul le programme console sera compilé")
endif()
