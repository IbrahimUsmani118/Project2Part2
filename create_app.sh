#!/bin/bash
# Script to create a standalone macOS .app bundle for Cluedo Game

echo "Creating standalone macOS application..."

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install py2app if not already installed
echo "Installing py2app..."
pip install py2app > /dev/null 2>&1

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist *.app

# Build the app
echo "Building macOS application..."
python setup_app.py py2app

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Application created successfully!"
    echo ""
    echo "The app bundle is located at: dist/Cluedo Game.app"
    echo ""
    echo "You can now:"
    echo "  1. Double-click 'Cluedo Game.app' in the dist folder to run it"
    echo "  2. Drag it to your Applications folder"
    echo "  3. No Python windows will appear - it runs like a native app!"
else
    echo ""
    echo "✗ Error building application. Please check the errors above."
    exit 1
fi