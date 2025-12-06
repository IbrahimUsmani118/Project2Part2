#!/usr/bin/env python3
"""
Quick test to verify GUI is working
"""
import sys
import tkinter as tk
from tkinter import messagebox

print("Testing tkinter GUI...")

try:
    root = tk.Tk()
    root.title("GUI Test")
    root.geometry("300x150")
    
    label = tk.Label(root, text="If you see this window,\nthe GUI is working!", 
                     font=("Arial", 12))
    label.pack(pady=20)
    
    def close_test():
        print("Test window closed successfully!")
        root.destroy()
        sys.exit(0)
    
    button = tk.Button(root, text="Close", command=close_test)
    button.pack(pady=10)
    
    # Bring to front
    root.lift()
    root.attributes('-topmost', True)
    root.after_idle(root.attributes, '-topmost', False)
    root.focus_force()
    
    print("GUI window should now be visible!")
    print("If you don't see it, check if it's behind other windows.")
    
    root.mainloop()
    
except Exception as e:
    print(f"ERROR: {str(e)}")
    print("\nTkinter might not be working properly.")
    print("Please check your Python installation.")
    sys.exit(1)