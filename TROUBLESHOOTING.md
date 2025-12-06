# Troubleshooting Guide - GUI Not Appearing

If the GUI window is not appearing when you run `python3 main.py --gui`, try the following:

## Quick Checks

1. **Test if tkinter works at all:**
   ```bash
   python3 test_gui.py
   ```
   If this doesn't show a window, tkinter may not be properly installed.

2. **Check if the window is behind other windows:**
   - Try clicking on your desktop or using Cmd+Tab to cycle through windows
   - The player selection dialog should appear first

3. **Check terminal output:**
   Look for error messages in the terminal when you run the program.

## Common Issues and Solutions

### Issue: "No module named '_tkinter'"
**Solution:** Install Python with tkinter support:
```bash
# On macOS with Homebrew:
brew install python-tk

# Or reinstall Python with tkinter:
brew install python3
```

### Issue: Window appears but is invisible/minimized
**Solution:** The window might be off-screen. Try:
- Press Cmd+Tab to see all open windows
- Check if it's on a different desktop/space (macOS)
- Try running with pythonw instead:
  ```bash
  pythonw main.py --gui
  ```

### Issue: "Error initializing GUI"
**Solution:** This usually means your display isn't available or tkinter isn't installed.
- Make sure you're running from a graphical session (not SSH without X11)
- Test tkinter: `python3 -c "import tkinter; tkinter._test()"`

### Issue: Program runs but no window appears
**Possible causes:**
1. The player selection dialog might be hidden behind other windows
2. Check your terminal for error messages
3. The window might have opened on a different monitor

**Solutions:**
```bash
# Try running with pythonw (hides terminal):
pythonw main.py --gui

# Or use the launcher script:
./run_gui.command

# Check for errors:
python3 main.py --gui 2>&1 | tee output.log
```

## Alternative Launch Methods

If `python3 main.py --gui` isn't working, try:

1. **Without the --gui flag (it's optional):**
   ```bash
   python3 main.py
   ```

2. **Using pythonw (macOS, no terminal window):**
   ```bash
   pythonw main.py
   ```

3. **Using the launcher script:**
   ```bash
   ./run_gui.command
   ```

4. **Check if virtual environment is activated:**
   ```bash
   source venv/bin/activate
   python3 main.py --gui
   ```

## Debug Mode

To see what's happening, the program now prints messages:
- "Starting Cluedo Game..." - Program started
- "Opening player selection window..." - About to show dialog
- "Player selection completed." - Dialog closed

If you see these messages but no window, the window might be hidden.

## Still Not Working?

1. Check Python version: `python3 --version` (should be 3.7+)
2. Test tkinter directly: `python3 -c "import tkinter; tkinter._test()"`
3. Check if you're in a virtual environment and tkinter is available there
4. Try running `python3 test_gui.py` to isolate the issue
5. Check system logs: `Console.app` on macOS might show errors

## Contact

If none of these solutions work, please include:
- Your Python version (`python3 --version`)
- Your operating system
- The exact error messages (if any)
- Output from running `python3 test_gui.py`