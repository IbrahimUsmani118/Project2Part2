"""
Setup script for creating a standalone macOS .app bundle using py2app.
This allows the game to run as a native macOS application without showing Python windows.
"""

from setuptools import setup

APP = ['main.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': True,
    'packages': ['tkinter'],
    'includes': ['tkinter', 'tkinter.ttk', 'tkinter.messagebox', 'tkinter.simpledialog'],
    'iconfile': None,  # Add icon path here if you have one
    'plist': {
        'CFBundleName': 'Cluedo Game',
        'CFBundleDisplayName': 'Cluedo Game',
        'CFBundleGetInfoString': 'Cluedo Board Game',
        'CFBundleIdentifier': 'com.cluedo.game',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHumanReadableCopyright': 'Copyright © 2024',
        'LSMinimumSystemVersion': '10.9',
    }
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)