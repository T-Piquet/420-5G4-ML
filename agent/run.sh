#!/bin/sh
cd "$(dirname "$0")" && cmake -S . -B build >/dev/null && cmake --build build -j && PYTHONPATH=build/python exec python3 -m gui
