cmake_minimum_required(VERSION 3.21)
project(bibliotheque_py LANGUAGES CXX)

find_package(Python3 COMPONENTS Interpreter Development REQUIRED)
find_package(pybind11 CONFIG REQUIRED)

pybind11_add_module(bibliotheque_py
    bindings.cpp
    ../book.cpp
    ../user.cpp
    ../library.cpp
    ../filemanager.cpp
)

target_compile_features(bibliotheque_py PRIVATE cxx_std_17)
target_include_directories(bibliotheque_py PRIVATE ..)
