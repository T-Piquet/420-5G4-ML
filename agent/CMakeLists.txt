cmake_minimum_required(VERSION 3.21)
project(bibliotheque LANGUAGES CXX)

# Specifie qu'on veut la version C++17 du langage
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

if(MSVC)
    set(WARNING_FLAGS /W4)
else()
    set(WARNING_FLAGS -Wall -Wextra -Wpedantic)
endif()

# ---------------------------------------------------------------------------
# Application CLI (inchangée)
# ---------------------------------------------------------------------------
file(GLOB SOURCES "*.cpp")
list(FILTER SOURCES EXCLUDE REGEX ".*/bindings\\.cpp$")

add_executable(${PROJECT_NAME} ${SOURCES})
target_compile_options(${PROJECT_NAME} PRIVATE ${WARNING_FLAGS})

# ---------------------------------------------------------------------------
# Module Python `bibliotheque_py` (interface pybind11 pour la GUI)
# ---------------------------------------------------------------------------
# FindPython doit connaître les composants Development.Module avant que
# pybind11 n'appelle python_add_library().
find_package(Python COMPONENTS Interpreter Development.Module REQUIRED)

find_package(pybind11 CONFIG QUIET)

if(NOT pybind11_FOUND)
    execute_process(
        COMMAND ${Python_EXECUTABLE} -m pybind11 --cmakedir
        OUTPUT_VARIABLE PYBIND11_CMAKE_DIR
        OUTPUT_STRIP_TRAILING_WHITESPACE
        RESULT_VARIABLE PYBIND11_LOOKUP_RESULT)

    if(NOT PYBIND11_LOOKUP_RESULT EQUAL 0)
        message(FATAL_ERROR
            "pybind11 introuvable. Installez-le avec `pip install pybind11` "
            "ou `apt install pybind11-dev`.")
    endif()

    list(APPEND CMAKE_PREFIX_PATH "${PYBIND11_CMAKE_DIR}")
    find_package(pybind11 CONFIG REQUIRED)
endif()

pybind11_add_module(bibliotheque_py
    bindings.cpp
    book.cpp
    library.cpp
    user.cpp
    filemanager.cpp
)
target_compile_options(bibliotheque_py PRIVATE ${WARNING_FLAGS})

# Copier le module compilé à la racine du projet pour que
# `python bibliotheque_gui.py` fonctionne sans PYTHONPATH.
# $<0:> empêche CMake d'ajouter un sous-répertoire par configuration
# (agent/Release sur Visual Studio).
set_target_properties(bibliotheque_py PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}/$<0:>"
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}/$<0:>"
)
