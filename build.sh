#!/bin/sh
# Build the lexc files and run the tests in ./build (needs Python 3; no third-party packages).
set -e
cd "$(dirname "$0")"
mkdir -p build
cp lexicon/* src/* tests/* build/
cd build
python3 generate_all.py
python3 generate_lexc.py
for t in lexc kip nesne ortac; do python3 test_$t.py; done
