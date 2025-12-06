#!/bin/bash
# Setup script for Cluedo Game

echo "Setting up Cluedo Game environment..."

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

echo "Virtual environment created and activated!"
echo ""
echo "To activate the virtual environment in the future, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run the game:"
echo "  python main.py"
echo ""
echo "Note: No additional packages need to be installed (uses Python standard library)."

