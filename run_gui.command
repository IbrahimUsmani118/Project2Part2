#!/bin/bash
# macOS double-clickable launcher for Cluedo GUI
# This file can be double-clicked in Finder to run the game

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Open a new terminal window (optional, can be removed if you want no window at all)
# osascript -e 'tell app "Terminal" to do script "cd \"'"$SCRIPT_DIR"'\" && source venv/bin/activate 2>/dev/null; pythonw main.py || python main.py"'

# Better: Run directly without opening a terminal window
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Use pythonw (macOS) or python with no output
if command -v pythonw &> /dev/null; then
    exec pythonw main.py
else
    exec python main.py
fi