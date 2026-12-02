cmake_minimum_required(VERSION 3.21)
project(bibliotheque LANGUAGES CXX)

set(CORE_SOURCES
    modele/book.cpp
    modele/user.cpp
    modele/library.cpp
    modele/filemanager.cpp
)

add_library(bibliotheque_core STATIC ${CORE_SOURCES})
target_include_directories(bibliotheque_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/modele)
target_compile_options(bibliotheque_core PRIVATE -Wall -Wextra -Wpedantic)
set_target_properties(bibliotheque_core PROPERTIES
    CXX_STANDARD 17
    CXX_STANDARD_REQUIRED YES
    CXX_EXTENSIONS NO
    POSITION_INDEPENDENT_CODE ON
)

find_package(pybind11 CONFIG REQUIRED)
pybind11_add_module(bibliotheque controleur/bindings.cpp)
target_link_libraries(bibliotheque PRIVATE bibliotheque_core)
target_compile_options(bibliotheque PRIVATE -Wall -Wextra -Wpedantic)
set_target_properties(bibliotheque PROPERTIES
    CXX_STANDARD 17
    CXX_STANDARD_REQUIRED YES
    CXX_EXTENSIONS NO
    LIBRARY_OUTPUT_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}/python
)
