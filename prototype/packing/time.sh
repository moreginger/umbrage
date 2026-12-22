#!/bin/bash
# Copies the test program somewhere of its own and times it. Called by "make time"
mkdir -p build/run && cp build/a.exe build/run/ && exec python3 measure.py
