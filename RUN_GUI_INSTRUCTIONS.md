# How to Run Cluedo GUI Without Python Terminal Window

You have several options to run the Cluedo game GUI without seeing the Python terminal window:

## Option 1: Use the Command File (Easiest - macOS)

1. **Make the file executable** (run once):
   ```bash
   chmod +x run_gui.command
   ```

2. **Double-click `run_gui.command`** in Finder, or run:
   ```bash
   ./run_gui.command
   ```

This will launch the game without showing the terminal window.

---

## Option 2: Use the Shell Script

Run from terminal:
```bash
chmod +x run_gui.sh
./run_gui.sh
```

Or double-click `run_gui.sh` if you've set it as executable.

---

## Option 3: Create a Standalone macOS App Bundle (Best - No Python Required)

This creates a native macOS application (.app file) that you can double-click like any other app:

1. **Create the app bundle**:
   ```bash
   chmod +x create_app.sh
   ./create_app.sh
   ```

2. **The app will be created** in the `dist` folder as `Cluedo Game.app`

3. **Double-click `Cluedo Game.app`** to run it - no Python needed!

4. **(Optional)** Drag the app to your Applications folder for easy access.

---

## Option 4: Run Directly with pythonw (macOS)

On macOS, you can use `pythonw` instead of `python` to run GUI apps without a terminal:

```bash
pythonw main.py
```

Or if using a virtual environment:
```bash
source venv/bin/activate
pythonw main.py
```

---

## Option 5: Use a Launcher App (Advanced)

If you want a custom icon and app-like experience without building:

1. Open **Automator** (built into macOS)
2. Create a new **Application**
3. Add "Run Shell Script" action
4. Paste this:
   ```bash
   cd "/Users/ibrahimusmani/Documents/Project2Part2IbrahimUsmani"
   source venv/bin/activate 2>/dev/null
   pythonw main.py || python main.py
   ```
5. Save as "Cluedo Game.app" to Applications folder

---

## Quick Start

**Fastest way**: 
```bash
chmod +x run_gui.command && ./run_gui.command
```

**Best long-term solution**:
```bash
chmod +x create_app.sh && ./create_app.sh
```
Then use the `.app` file in the `dist` folder!

---

## Troubleshooting

- If `pythonw` is not found, the script will fall back to `python`
- If you see permission errors, run `chmod +x` on the script files
- For the app bundle, make sure you have `py2app` installed (the script handles this)