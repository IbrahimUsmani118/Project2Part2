#!/bin/bash
# Launcher script to run Cluedo GUI without showing terminal window

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists and activate it
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Try to use pythonw (macOS GUI Python) first, fallback to python with output redirection
if command -v pythonw &> /dev/null; then
    # Use pythonw which runs GUI apps without showing terminal
    pythonw main.py
else
    # Fallback: use python but redirect output to /dev/null to hide terminal
    python main.py > /dev/null 2>&1 &
fi