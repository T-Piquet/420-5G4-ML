cmake_minimum_required(VERSION 3.21)
project(bibliotheque LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

set(CORE_SOURCES
    book.cpp
    user.cpp
    library.cpp
    filemanager.cpp
)

add_library(bibliotheque_core STATIC ${CORE_SOURCES})
set_target_properties(bibliotheque_core PROPERTIES POSITION_INDEPENDENT_CODE ON)
target_include_directories(bibliotheque_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_options(bibliotheque_core PRIVATE -Wall -Wextra -Wpedantic)

add_executable(bibliotheque main.cpp)
target_link_libraries(bibliotheque PRIVATE bibliotheque_core)

find_package(pybind11 CONFIG QUIET)
if(pybind11_FOUND)
    find_package(Python3 COMPONENTS Interpreter Development.Module QUIET)
    if(Python3_FOUND)
        pybind11_add_module(bibliotheque_core_py gui/bindings.cpp)
        target_link_libraries(bibliotheque_core_py PRIVATE bibliotheque_core)
        target_compile_options(bibliotheque_core_py PRIVATE -Wall -Wextra -Wpedantic)
        set_target_properties(bibliotheque_core_py PROPERTIES
            OUTPUT_NAME bibliotheque_core
            LIBRARY_OUTPUT_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}
        )
        message(STATUS "Module Python construit dans ${CMAKE_CURRENT_BINARY_DIR}")
    else()
        message(WARNING "Python3 avec les en-têtes de développement est introuvable : module Python non construit.")
    endif()
else()
    message(WARNING "pybind11 est introuvable : module Python non construit.")
endif()
