#!/usr/bin/env python3
"""Test dialog visibility on macOS"""
import tkinter as tk
from tkinter import ttk

print("Testing dialog visibility...")

# Test 1: With hidden root
print("\nTest 1: Root window hidden")
root1 = tk.Tk()
root1.withdraw()
root1.update_idletasks()

dialog1 = tk.Toplevel(root1)
dialog1.title("Test Dialog 1")
dialog1.geometry("300x200")
ttk.Label(dialog1, text="If you see this, dialog works with hidden root!").pack(pady=20)
ttk.Button(dialog1, text="Close", command=lambda: [dialog1.destroy(), root1.quit()]).pack()

dialog1.lift()
dialog1.focus_force()
dialog1.attributes('-topmost', True)
dialog1.update()
root1.update()

print("Dialog 1 created - is it visible? (window should appear)")
root1.wait_window(dialog1)
root1.destroy()

print("\nTest 2: Root window visible but small")
root2 = tk.Tk()
root2.geometry("1x1+0+0")

dialog2 = tk.Toplevel(root2)
dialog2.title("Test Dialog 2")
dialog2.geometry("300x200")
ttk.Label(dialog2, text="If you see this, dialog works with visible root!").pack(pady=20)
ttk.Button(dialog2, text="Close", command=lambda: [dialog2.destroy(), root2.quit()]).pack()

dialog2.lift()
dialog2.focus_force()
dialog2.attributes('-topmost', True)
dialog2.update()
root2.update()

print("Dialog 2 created - is it visible? (window should appear)")
root2.wait_window(dialog2)
root2.destroy()

print("\nTests complete!")