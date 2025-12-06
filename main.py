"""
Main entry point for Cluedo game.
Launches the game with player selection and UI.
"""

import sys
import argparse
import tkinter as tk
from tkinter import ttk, messagebox
from cards import Character
from game import Game
from game_ui import CluedoUI


class PlayerSelectionDialog:
    """Dialog for selecting human and AI players"""
    
    def __init__(self, parent):
        self.human_players = []
        self.ai_players = []
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Select Players")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Title
        title = ttk.Label(self.dialog, text="Select Players", font=("Arial", 14, "bold"))
        title.pack(pady=10)
        
        # Human players frame
        human_frame = ttk.LabelFrame(self.dialog, text="Human Players", padding="10")
        human_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        self.human_vars = {}
        for char in Character:
            var = tk.BooleanVar(value=(char == Character.SCARLET))  # Default: Scarlet is human
            self.human_vars[char] = var
            cb = ttk.Checkbutton(human_frame, text=char.value, variable=var)
            cb.pack(anchor=tk.W)
        
        # AI players frame
        ai_frame = ttk.LabelFrame(self.dialog, text="AI Players", padding="10")
        ai_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        self.ai_vars = {}
        for char in Character:
            var = tk.BooleanVar(value=(char != Character.SCARLET))  # Default: others are AI
            self.ai_vars[char] = var
            cb = ttk.Checkbutton(ai_frame, text=char.value, variable=var)
            cb.pack(anchor=tk.W)
        
        # Info label
        info_label = ttk.Label(self.dialog, 
                              text="At least 1 human and 1 AI player required.\n"
                                   "Each character can only be selected once.",
                              font=("Arial", 9))
        info_label.pack(pady=10)
        
        # Buttons
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Start Game", command=self.ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.cancel).pack(side=tk.LEFT, padx=5)
        
        self.dialog.protocol("WM_DELETE_WINDOW", self.cancel)
        
        # After all widgets are created, configure window size and position
        self.dialog.update_idletasks()
        
        # Set size and center
        width = 400
        height = 500
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        # Ensure dialog appears on top and is visible - critical for macOS
        self.dialog.deiconify()
        self.dialog.lift()
        self.dialog.update()
        self.dialog.focus_force()
        self.dialog.attributes('-topmost', True)
        self.dialog.update()
        
        # Keep it on top briefly, then allow normal window behavior
        def remove_topmost():
            self.dialog.attributes('-topmost', False)
        self.dialog.after(500, remove_topmost)
    
    def ok(self):
        """Validate and collect player selections"""
        human_selected = [char for char, var in self.human_vars.items() if var.get()]
        ai_selected = [char for char, var in self.ai_vars.items() if var.get()]
        
        # Check for overlaps
        overlap = set(human_selected) & set(ai_selected)
        if overlap:
            messagebox.showerror("Error", 
                               f"Character(s) {', '.join(c.value for c in overlap)} "
                               "selected as both human and AI!")
            return
        
        # Check minimum requirements
        if len(human_selected) < 1:
            messagebox.showerror("Error", "At least 1 human player is required!")
            return
        
        if len(ai_selected) < 1:
            messagebox.showerror("Error", "At least 1 AI player is required!")
            return
        
        # Check total players
        total = len(human_selected) + len(ai_selected)
        if total < 2:
            messagebox.showerror("Error", "At least 2 total players are required!")
            return
        
        if total > 6:
            messagebox.showerror("Error", "Maximum 6 players allowed!")
            return
        
        self.human_players = human_selected
        self.ai_players = ai_selected
        self.dialog.destroy()
    
    def cancel(self):
        self.dialog.destroy()


def main(gui_mode=True):
    """Main function to start the game"""
    if not gui_mode:
        print("GUI mode is required. This game only supports GUI mode.")
        print("Run with: python3 main.py --gui")
        sys.exit(1)
    
    # Initialize tkinter root for player selection
    try:
        root = tk.Tk()
        root.withdraw()  # Hide main window until players are selected
    except Exception as e:
        print(f"Error initializing GUI: {str(e)}")
        print("Please ensure tkinter is installed and your display is available.")
        sys.exit(1)
    
    # Show player selection dialog
    try:
        print("Opening player selection dialog...")
        dialog = PlayerSelectionDialog(root)
        
        # Critical: Force dialog to appear and be visible on macOS
        dialog.dialog.update_idletasks()
        dialog.dialog.deiconify()
        dialog.dialog.lift()
        dialog.dialog.focus_force()
        root.update()
        
        root.wait_window(dialog.dialog)
        print("Player selection completed.")
    except Exception as e:
        print(f"Error showing player selection dialog: {str(e)}")
        import traceback
        traceback.print_exc()
        root.destroy()
        sys.exit(1)
    
    if not dialog.human_players or not dialog.ai_players:
        root.destroy()
        return
    
    # Create game window - reuse root but reset it
    root.deiconify()
    
    # Create game
    try:
        game = Game(dialog.human_players, dialog.ai_players)
    except Exception as e:
        error_msg = f"Failed to create game: {str(e)}"
        print(error_msg)
        try:
            messagebox.showerror("Error", error_msg)
        except:
            pass
        root.destroy()
        sys.exit(1)
    
    # Show main window and UI
    try:
        root.lift()
        root.focus_force()
        ui = CluedoUI(root, game)
        
        # Start first turn
        player = game.get_current_player()
        ui.log_message(f"Welcome to Cluedo!")
        ui.log_message(f"Solution is hidden in the envelope.")
        ui.log_message(f"\n--- {player.character.value}'s Turn ---")
        
        if player.is_ai:
            root.after(500, lambda: ui.handle_ai_turn())
        
        # Run main loop
        root.mainloop()
    except Exception as e:
        error_msg = f"Error starting game UI: {str(e)}"
        print(error_msg)
        try:
            messagebox.showerror("Error", error_msg)
        except:
            pass
        root.destroy()
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Cluedo Game - A classic mystery board game',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python3 main.py --gui        Run the game in GUI mode
  python3 main.py              Run the game (GUI mode is default)
  
Note: This game only supports GUI mode. The --gui flag is optional but accepted.
        '''
    )
    parser.add_argument('--gui', action='store_true',
                       help='Run in GUI mode (default and only mode - flag is optional)')
    
    args = parser.parse_args()
    
    # Always run in GUI mode
    print("Starting Cluedo Game...")
    print("Opening player selection window...")
    
    main(gui_mode=True)

