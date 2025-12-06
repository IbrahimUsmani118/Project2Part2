# Quick Start - Run GUI Without Terminal

## Easiest Method (Double-Click)

1. **Double-click `run_gui.command`** in Finder
   - If it doesn't work, right-click → Open With → Terminal
   - You'll only see the game window, no Python terminal!

## Command Line Method

```bash
./run_gui.command
```

## Create Standalone App (Best for Sharing)

Creates a native macOS app you can share with others:

```bash
./create_app.sh
```

Then use the app in the `dist` folder - works like any other Mac app!

## Alternative: Use pythonw

```bash
pythonw main.py
```

This runs the GUI without showing the terminal window.

---

**For more options, see `RUN_GUI_INSTRUCTIONS.md`**