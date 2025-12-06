"""
GUI for Cluedo game using tkinter.
Provides interface for gameplay, suggestions, refutations, and accusations.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Optional, Callable, List
from cards import Character, Weapon, Room, Card
from board import Board
from game import Game
from player import Player, AIPlayer


class CluedoUI:
    """Main UI class for Cluedo game"""
    
    def __init__(self, root: tk.Tk, game: Game):
        self.root = root
        self.game = game
        self.board = game.board
        self.selected_position: Optional[tuple] = None
        self.move_callback: Optional[Callable] = None
        
        self.root.title("Cluedo Game")
        self.root.geometry("1400x1000")
        self.dice_value = None  # Track current dice roll
        self.dice_rolled_this_turn = False  # Track if dice has been rolled this turn
        self.moved_this_turn = False  # Track if player has moved this turn
        self.moves_remaining = 0  # Track remaining moves after dice roll
        
        self._create_widgets()
        self.update_display()
    
    def _create_widgets(self):
        """Create all UI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Top section: Board (70% width)
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Board panel (70% of width)
        board_panel = ttk.Frame(top_frame)
        board_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Current player info above board
        self.player_label = ttk.Label(board_panel, text="", font=("Arial", 16, "bold"))
        self.player_label.pack(pady=(0, 5))
        
        # Board canvas - larger and wider
        self.board_canvas = tk.Canvas(board_panel, width=900, height=700, bg="#2C2C2C", highlightthickness=2, highlightbackground="#000")
        self.board_canvas.pack(fill=tk.BOTH, expand=True)
        self.board_canvas.bind("<Button-1>", self.on_board_click)
        
        # Right side panel (30% width) - Controls
        control_panel = ttk.Frame(top_frame)
        control_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False, padx=(10, 0))
        control_panel.config(width=400)
        
        # Control buttons
        button_frame = ttk.Frame(control_panel)
        button_frame.pack(pady=10, fill=tk.X)
        
        self.roll_dice_btn = ttk.Button(button_frame, text="Roll Dice", command=self.handle_roll_dice)
        self.roll_dice_btn.pack(fill=tk.X, pady=2)
        
        self.skip_move_btn = ttk.Button(button_frame, text="Skip Move", command=self.handle_skip_move)
        self.skip_move_btn.pack(fill=tk.X, pady=2)
        self.skip_move_btn.config(state=tk.DISABLED)
        
        # Movement direction buttons frame
        movement_frame = ttk.LabelFrame(button_frame, text="Movement", padding="5")
        movement_frame.pack(fill=tk.X, pady=5)
        
        # Create grid for directional buttons
        # Use functools.partial or direct method references to avoid lambda closure issues
        self.move_up_btn = ttk.Button(movement_frame, text="↑ Up", command=self._move_up)
        self.move_up_btn.grid(row=0, column=1, padx=2, pady=2, sticky="ew")
        
        self.move_left_btn = ttk.Button(movement_frame, text="← Left", command=self._move_left)
        self.move_left_btn.grid(row=1, column=0, padx=2, pady=2, sticky="ew")
        
        self.move_right_btn = ttk.Button(movement_frame, text="Right →", command=self._move_right)
        self.move_right_btn.grid(row=1, column=2, padx=2, pady=2, sticky="ew")
        
        self.move_down_btn = ttk.Button(movement_frame, text="↓ Down", command=self._move_down)
        self.move_down_btn.grid(row=2, column=1, padx=2, pady=2, sticky="ew")
        
        # Moves remaining label
        self.moves_remaining_label = ttk.Label(movement_frame, text="Moves: 0", font=("Arial", 9, "bold"))
        self.moves_remaining_label.grid(row=1, column=1, padx=2, pady=2)
        
        # Configure grid weights for equal button sizes
        movement_frame.columnconfigure(0, weight=1)
        movement_frame.columnconfigure(1, weight=1)
        movement_frame.columnconfigure(2, weight=1)
        
        # Initially disable all movement buttons
        self.move_up_btn.config(state=tk.DISABLED)
        self.move_down_btn.config(state=tk.DISABLED)
        self.move_left_btn.config(state=tk.DISABLED)
        self.move_right_btn.config(state=tk.DISABLED)
        
        self.suggest_btn = ttk.Button(button_frame, text="Make Suggestion", command=self.handle_suggestion)
        self.suggest_btn.pack(fill=tk.X, pady=2)
        self.suggest_btn.config(state=tk.DISABLED)
        
        self.accuse_btn = ttk.Button(button_frame, text="Make Accusation", command=self.handle_accusation)
        self.accuse_btn.pack(fill=tk.X, pady=2)
        
        self.next_turn_btn = ttk.Button(button_frame, text="Next Turn", command=self.handle_next_turn)
        self.next_turn_btn.pack(fill=tk.X, pady=2)
        self.next_turn_btn.config(state=tk.DISABLED)
        
        # View AI Knowledge button
        self.view_ai_btn = ttk.Button(button_frame, text="View AI Knowledge", command=self.view_ai_knowledge)
        self.view_ai_btn.pack(fill=tk.X, pady=2)
        
        # Bottom section: Cards, Players, Terminal (below board)
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left: Player Cards (read-only, better looking)
        cards_frame = ttk.LabelFrame(bottom_frame, text="Your Cards", padding="10")
        cards_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Scrollable frame for cards
        cards_canvas = tk.Canvas(cards_frame, height=120)
        cards_scrollbar = ttk.Scrollbar(cards_frame, orient="horizontal", command=cards_canvas.xview)
        self.cards_scrollable_frame = ttk.Frame(cards_canvas)
        
        self.cards_scrollable_frame.bind(
            "<Configure>",
            lambda e: cards_canvas.configure(scrollregion=cards_canvas.bbox("all"))
        )
        
        cards_canvas.create_window((0, 0), window=self.cards_scrollable_frame, anchor="nw")
        cards_canvas.configure(xscrollcommand=cards_scrollbar.set)
        
        cards_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cards_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.cards_container = self.cards_scrollable_frame
        
        # Middle: Player Status
        players_frame = ttk.LabelFrame(bottom_frame, text="Players", padding="10")
        players_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.players_text = tk.Text(players_frame, height=8, wrap=tk.WORD, state=tk.DISABLED, font=("Arial", 10))
        players_scrollbar = ttk.Scrollbar(players_frame, orient="vertical", command=self.players_text.yview)
        self.players_text.configure(yscrollcommand=players_scrollbar.set)
        self.players_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        players_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Right: Terminal/Status Output
        terminal_frame = ttk.LabelFrame(bottom_frame, text="Game Log", padding="10")
        terminal_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.status_text = tk.Text(terminal_frame, height=8, wrap=tk.WORD, font=("Courier", 9), state=tk.DISABLED)
        scrollbar = ttk.Scrollbar(terminal_frame, orient="vertical", command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=scrollbar.set)
        self.status_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
    
    def log_message(self, message: str):
        """Add a message to the status text"""
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)
    
    def update_display(self):
        """Update the display with current game state"""
        player = self.game.get_current_player()
        
        # Update player label
        player_text = f"Current Player: {player.character.value}"
        if player.is_ai:
            player_text += " (AI)"
        if player.eliminated:
            player_text += " [ELIMINATED]"
        self.player_label.config(text=player_text)
        
        # Update hand display (only for human players) - read-only cards
        # Clear existing card widgets
        for widget in self.cards_container.winfo_children():
            widget.destroy()
        
        if not player.is_ai:
            if player.hand:
                for card in player.hand:
                    # Create a styled card frame
                    card_frame = ttk.Frame(self.cards_container, relief=tk.RAISED, borderwidth=2)
                    card_frame.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.BOTH)
                    
                    # Card type label
                    type_label = ttk.Label(card_frame, text=card.card_type.value.upper(), 
                                          font=("Arial", 8, "bold"), foreground="#666")
                    type_label.pack(pady=(5, 0))
                    
                    # Card value label
                    value_label = ttk.Label(card_frame, text=str(card.value.value), 
                                           font=("Arial", 10, "bold"), foreground="#000")
                    value_label.pack(pady=(0, 5), padx=10)
            else:
                no_cards_label = ttk.Label(self.cards_container, text="No cards", 
                                          font=("Arial", 10), foreground="#999")
                no_cards_label.pack(pady=10)
        
        # Update players display
        self.players_text.config(state=tk.NORMAL)
        self.players_text.delete(1.0, tk.END)
        for p in self.game.players:
            status = "ELIMINATED" if p.eliminated else "ACTIVE"
            ai_status = " (AI)" if p.is_ai else " (Human)"
            room_info = f" in {p.current_room.value}" if p.current_room else " in Hallway"
            self.players_text.insert(tk.END, f"{p.character.value}{ai_status}: {status}{room_info}\n")
            self.players_text.insert(tk.END, f"  Position: {p.position}\n\n")
        self.players_text.config(state=tk.DISABLED)
        
        # Draw board
        self.draw_board()
        
        # Update button states
        if self.game.game_over:
            self.roll_dice_btn.config(state=tk.DISABLED)
            self.skip_move_btn.config(state=tk.DISABLED)
            self._update_movement_buttons()  # Disable all movement buttons
            self.suggest_btn.config(state=tk.DISABLED)
            self.accuse_btn.config(state=tk.DISABLED)
            self.next_turn_btn.config(state=tk.DISABLED)
            if self.game.winner:
                messagebox.showinfo("Game Over", 
                                  f"{self.game.winner.character.value} wins!")
        elif not player.is_ai and not player.eliminated:
            # Human player's turn - enable appropriate buttons
            # Only enable roll dice if not already rolled this turn
            if not self.dice_rolled_this_turn and self.move_callback is None:
                self.roll_dice_btn.config(state=tk.NORMAL)
            else:
                self.roll_dice_btn.config(state=tk.DISABLED)
            
            if player.current_room:
                self.suggest_btn.config(state=tk.NORMAL)
            else:
                self.suggest_btn.config(state=tk.DISABLED)
            # Accusation always available for human players
            self.accuse_btn.config(state=tk.NORMAL)
            
            # Always update movement buttons for human players
            # This ensures buttons are correctly enabled/disabled based on current position
            self._update_movement_buttons()
        else:
            # AI player's turn - disable all action buttons
            self.roll_dice_btn.config(state=tk.DISABLED)
            self.skip_move_btn.config(state=tk.DISABLED)
            self._update_movement_buttons()  # Disable movement buttons
            self.suggest_btn.config(state=tk.DISABLED)
            self.accuse_btn.config(state=tk.DISABLED)
    
    def draw_board(self):
        """Draw a clear, readable game board with structured grid layout"""
        self.board_canvas.delete("all")
        
        # Get actual canvas size
        canvas_width = self.board_canvas.winfo_width()
        canvas_height = self.board_canvas.winfo_height()
        
        # Use minimum size if canvas not yet rendered
        if canvas_width < 100:
            canvas_width = 900
        if canvas_height < 100:
            canvas_height = 700
            
        grid_size = 7  # 7x7 simplified grid
        
        cell_w = canvas_width // grid_size
        cell_h = canvas_height // grid_size
        
        # Room colors
        room_colors = {
            Room.STUDY: "#FFE4B5",
            Room.HALL: "#F0E68C", 
            Room.LOUNGE: "#DDA0DD",
            Room.LIBRARY: "#98FB98",
            Room.BILLIARD_ROOM: "#87CEEB",
            Room.DINING_ROOM: "#FFB6C1",
            Room.CONSERVATORY: "#90EE90",
            Room.BALLROOM: "#FFA07A",
            Room.KITCHEN: "#FFDAB9",
        }
        
        # Simplified room grid layout (7x7)
        # Format: (grid_row, grid_col, rowspan, colspan)
        room_layout = {
            Room.STUDY: (0, 0, 2, 2),
            Room.HALL: (0, 2, 2, 1),
            Room.LOUNGE: (0, 4, 2, 3),
            Room.LIBRARY: (2, 0, 2, 2),
            Room.BILLIARD_ROOM: (2, 2, 2, 1),
            Room.DINING_ROOM: (2, 4, 2, 3),
            Room.CONSERVATORY: (4, 0, 3, 2),
            Room.BALLROOM: (4, 2, 3, 1),
            Room.KITCHEN: (4, 4, 3, 3),
        }
        
        # Draw rooms
        for room, (r, c, rs, cs) in room_layout.items():
            x1 = c * cell_w
            y1 = r * cell_h
            x2 = (c + cs) * cell_w
            y2 = (r + rs) * cell_h
            
            color = room_colors.get(room, "#E8F4F8")
            self.board_canvas.create_rectangle(x1+2, y1+2, x2-2, y2-2,
                                              fill=color, outline="#666", width=2)
            
            # Room label - ensure text fits and is readable
            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2
            room_name = room.value.upper()
            
            # Calculate available width for text
            available_width = x2 - x1 - 10  # Leave some padding
            
            # Use smaller font for longer room names
            if len(room_name) > 10:
                font_size = 9
            elif len(room_name) > 8:
                font_size = 10
            else:
                font_size = 11
            
            # For very long names, split into two lines
            if len(room_name) > 12 or available_width < 80:
                # Split long names (like "BILLIARD ROOM" or "DINING ROOM")
                words = room_name.split()
                if len(words) > 1:
                    mid = len(words) // 2
                    line1 = " ".join(words[:mid])
                    line2 = " ".join(words[mid:])
                    self.board_canvas.create_text(center_x, center_y - 12,
                                                 text=line1,
                                                 font=("Arial", font_size, "bold"),
                                                 fill="#333",
                                                 width=available_width)
                    self.board_canvas.create_text(center_x, center_y + 5,
                                                 text=line2,
                                                 font=("Arial", font_size, "bold"),
                                                 fill="#333",
                                                 width=available_width)
                else:
                    # Single word but long - use smaller font
                    self.board_canvas.create_text(center_x, center_y,
                                                 text=room_name,
                                                 font=("Arial", font_size, "bold"),
                                                 fill="#333",
                                                 width=available_width)
            else:
                # Short name - center it
                self.board_canvas.create_text(center_x, center_y,
                                             text=room_name,
                                             font=("Arial", font_size, "bold"),
                                             fill="#333",
                                             width=available_width)
        
        # Draw hallways (connecting paths between rooms)
        hallway_cells = [
            (1, 2), (1, 3), (1, 4),  # Horizontal hallway top
            (3, 2), (3, 3), (3, 4),  # Horizontal hallway middle
            (2, 1), (3, 1),          # Vertical hallway left
            (2, 3), (3, 3),          # Vertical hallway center
            (4, 2), (5, 2),          # Vertical hallway right
        ]
        
        for r, c in hallway_cells:
            x1 = c * cell_w
            y1 = r * cell_h
            x2 = x1 + cell_w
            y2 = y1 + cell_h
            
            self.board_canvas.create_rectangle(x1+2, y1+2, x2-2, y2-2,
                                              fill="#F5F5F5", outline="#CCC", width=1)
            self.board_canvas.create_text((x1+x2)/2, (y1+y2)/2,
                                         text="HALLWAY",
                                         font=("Arial", 8),
                                         fill="#999")
        
        # Map actual player positions to simplified grid
        player_grid_positions = {}
        for player in self.game.players:
            if player.eliminated:
                continue
            
            room = player.current_room
            row, col = player.position
            
            # Map to grid position
            if room and room in room_layout:
                r, c, rs, cs = room_layout[room]
                # Place player in center of room
                grid_row = r + rs // 2
                grid_col = c + cs // 2
            else:
                # In hallway - map based on actual position
                grid_row = min(6, max(0, row // 4))
                grid_col = min(6, max(0, col // 4))
                # Adjust to hallway positions
                if (grid_row, grid_col) not in hallway_cells:
                    grid_row = max(1, min(5, grid_row))
                    grid_col = max(1, min(5, grid_col))
            
            if (grid_row, grid_col) not in player_grid_positions:
                player_grid_positions[(grid_row, grid_col)] = []
            player_grid_positions[(grid_row, grid_col)].append(player)
        
        # Character colors
        char_colors = {
            Character.SCARLET: "#FF0000",
            Character.MUSTARD: "#FFD700",
            Character.WHITE: "#FFFFFF",
            Character.GREEN: "#00FF00",
            Character.PEACOCK: "#0000FF",
            Character.PLUM: "#800080",
        }
        
        char_names = {
            Character.SCARLET: "MISS SCARLET",
            Character.MUSTARD: "COLONEL MUSTARD",
            Character.WHITE: "MRS WHITE",
            Character.GREEN: "MR GREEN",
            Character.PEACOCK: "MRS PEACOCK",
            Character.PLUM: "PROFESSOR PLUM",
        }
        
        # Draw players
        current_player = self.game.get_current_player()
        for (grid_row, grid_col), players in player_grid_positions.items():
            x_center = (grid_col + 0.5) * cell_w
            y_center = (grid_row + 0.5) * cell_h
            
            num_players = len(players)
            offset_radius = min(25, cell_w // (num_players + 1))
            
            for i, player in enumerate(players):
                # Offset multiple players in same cell
                angle = (2 * 3.14159 * i) / max(1, num_players)
                offset_x = offset_radius * 0.8 * (i % 2 - 0.5) if num_players > 1 else 0
                offset_y = offset_radius * 0.8 * (i // 2 - 0.5) if num_players > 2 else 0
                
                x = x_center + offset_x
                y = y_center + offset_y
                
                color = char_colors.get(player.character, "#000000")
                is_current = (player == current_player)
                
                # Draw player circle
                radius = 15
                self.board_canvas.create_oval(x-radius, y-radius, x+radius, y+radius,
                                             fill=color, outline="#000", width=3)
                
                # Highlight current player
                if is_current:
                    self.board_canvas.create_oval(x-radius-5, y-radius-5, x+radius+5, y+radius+5,
                                                 outline="#FFD700", width=4)
                
                # Player label
                char_name = char_names.get(player.character, player.character.value)
                label = char_name.split()[-1] if ' ' in char_name else char_name
                if player.is_ai:
                    label = f"AI {label[:4]}"
                else:
                    label = label[:6]
                
                self.board_canvas.create_text(x, y + radius + 12,
                                             text=label,
                                             font=("Arial", 8, "bold"),
                                             fill="#FFF" if color in ["#0000FF", "#800080", "#000000"] else "#000")
        
        # Draw grid lines for clarity
        for i in range(grid_size + 1):
            # Vertical lines
            x = i * cell_w
            self.board_canvas.create_line(x, 0, x, canvas_height, fill="#AAA", width=1)
            # Horizontal lines
            y = i * cell_h
            self.board_canvas.create_line(0, y, canvas_width, y, fill="#AAA", width=1)
        
        # Highlight valid moves if dice was rolled
        if self.move_callback and hasattr(self, 'dice_value') and self.dice_value:
            valid_moves = self.game.get_valid_moves(self.dice_value)
            # Highlight rooms that contain valid moves
            rooms_with_moves = set()
            hallway_moves = []
            for pos in valid_moves:
                row, col = pos
                room = self.board.get_room_at_position(row, col)
                if room:
                    rooms_with_moves.add(room)
                else:
                    # It's a hallway position
                    hallway_moves.append(pos)
            
            # Highlight rooms
            for room in rooms_with_moves:
                if room in room_layout:
                    r, c, rs, cs = room_layout[room]
                    x1 = c * cell_w + 5
                    y1 = r * cell_h + 5
                    x2 = (c + cs) * cell_w - 5
                    y2 = (r + rs) * cell_h - 5
                    self.board_canvas.create_rectangle(x1, y1, x2, y2,
                                                      outline="#00FF00", width=3, dash=(5, 5))
            
            # Highlight hallway positions (sample a few to avoid clutter)
            for pos in hallway_moves[:10]:
                row, col = pos
                # Map to grid position
                grid_row = min(6, max(0, row // 4))
                grid_col = min(6, max(0, col // 4))
                x_center = (grid_col + 0.5) * cell_w
                y_center = (grid_row + 0.5) * cell_h
                # Draw a small circle to indicate valid hallway move
                self.board_canvas.create_oval(x_center - 8, y_center - 8, 
                                             x_center + 8, y_center + 8,
                                             outline="#00FF00", width=2, fill="")
    
    def on_board_click(self, event):
        """Handle board click for movement (alternative to directional buttons)"""
        # Only allow board clicking if dice has been rolled and moves remain
        if not self.dice_rolled_this_turn or self.moves_remaining <= 0:
            return
        
        player = self.game.get_current_player()
        if player.is_ai:
            return
        
        # Get valid moves with remaining moves
        valid_moves = self.game.get_valid_moves(self.moves_remaining)
        if not valid_moves:
            return
        
        # Map click to simplified grid, then to board coordinates
        canvas_width = self.board_canvas.winfo_width()
        canvas_height = self.board_canvas.winfo_height()
        
        # Use minimum size if canvas not yet rendered
        if canvas_width < 100:
            canvas_width = 900
        if canvas_height < 100:
            canvas_height = 700
            
        grid_size = 7
        
        cell_w = canvas_width // grid_size
        cell_h = canvas_height // grid_size
        
        grid_col = event.x // cell_w
        grid_row = event.y // cell_h
        
        # Convert grid position to approximate board position
        if 0 <= grid_row < grid_size and 0 <= grid_col < grid_size:
            # Map grid to board coordinates (approximate)
            clicked_row = grid_row * 4
            clicked_col = grid_col * 4
            
            # Find the closest valid move to the clicked position
            min_distance = float('inf')
            closest_move = None
            
            for move_row, move_col in valid_moves:
                # Calculate Manhattan distance
                distance = abs(move_row - clicked_row) + abs(move_col - clicked_col)
                if distance < min_distance:
                    min_distance = distance
                    closest_move = (move_row, move_col)
            
            # Also check if clicked position is in the same room as any valid move
            clicked_room = self.board.get_room_at_position(clicked_row, clicked_col)
            if clicked_room:
                # Prefer a move in the same room
                for move_row, move_col in valid_moves:
                    move_room = self.board.get_room_at_position(move_row, move_col)
                    if move_room == clicked_room:
                        closest_move = (move_row, move_col)
                        break
            
            if closest_move:
                # Calculate actual path distance using pathfinding
                current_row, current_col = player.position
                moves_needed = self.board.get_path_distance(current_row, current_col, closest_move[0], closest_move[1])
                
                # Only proceed if path exists and is within remaining moves
                if moves_needed is not None and moves_needed <= self.moves_remaining and moves_needed > 0:
                    # Move to the position
                    if self.game.move_player(closest_move):
                        self.moves_remaining -= moves_needed
                        self.moved_this_turn = True
                        self.log_message(f"{player.character.value} moved to {closest_move} (used {moves_needed} moves). Moves remaining: {self.moves_remaining}")
                        
                        if player.current_room:
                            self.log_message(f"{player.character.value} entered {player.current_room.value}")
                            if not player.is_ai:
                                self.suggest_btn.config(state=tk.NORMAL)
                        
                        self.update_display()
                        self._update_movement_buttons()
                        
                        if self.moves_remaining <= 0:
                            self.log_message("All moves used.")
                            self.next_turn_btn.config(state=tk.NORMAL)
    
    def handle_roll_dice(self):
        """Handle dice roll"""
        player = self.game.get_current_player()
        if player.is_ai:
            self.log_message("AI players roll automatically.")
            return
        
        if player.eliminated:
            messagebox.showwarning("Cannot Move", "This player is eliminated.")
            return
        
        # Prevent multiple dice rolls in one turn
        if self.dice_rolled_this_turn:
            messagebox.showwarning("Already Rolled", "You can only roll dice once per turn.")
            return
        
        dice_roll = self.game.roll_dice()
        self.dice_value = dice_roll  # Store for board highlighting
        self.dice_rolled_this_turn = True  # Mark that dice has been rolled
        self.moves_remaining = dice_roll  # Set remaining moves to dice roll
        self.roll_dice_btn.config(state=tk.DISABLED)  # Disable roll button
        self.log_message(f"{player.character.value} rolled: {dice_roll}")
        self.log_message(f"You have {dice_roll} moves. Use the directional buttons to move.")
        
        # Get valid moves
        valid_moves = self.game.get_valid_moves(dice_roll)
        self.log_message(f"Valid moves: {len(valid_moves)} positions")
        
        if not valid_moves:
            self.log_message("No valid moves available.")
            self.moved_this_turn = True  # Mark as moved (no moves available)
            self.dice_value = None
            self.moves_remaining = 0
            self.move_callback = None  # Disable movement since no valid moves
            self.skip_move_btn.config(state=tk.DISABLED)
            self._update_movement_buttons()
            self.next_turn_btn.config(state=tk.NORMAL)
            return
        
        # Enable directional movement buttons
        self._update_movement_buttons()
        self.skip_move_btn.config(state=tk.NORMAL)  # Enable skip move button
        
        # Debug: Log button states
        player = self.game.get_current_player()
        pos = player.position
        self.log_message(f"Position: {pos}, Room: {player.current_room}")
        
        self.draw_board()  # Redraw to show valid move highlights
    
    def _move_up(self):
        """Move player up (decrease row)"""
        # Up = decrease row: (-1, 0)
        self.handle_directional_move(-1, 0)
    
    def _move_down(self):
        """Move player down (increase row)"""
        # Down = increase row: (1, 0)
        self.handle_directional_move(1, 0)
    
    def _move_left(self):
        """Move player left (decrease col)"""
        # Left = decrease col: (0, -1)
        self.handle_directional_move(0, -1)
    
    def _move_right(self):
        """Move player right (increase col)"""
        # Right = increase col: (0, 1)
        self.handle_directional_move(0, 1)
    
    def _can_move_direction(self, row_delta: int, col_delta: int) -> bool:
        """Check if player can move one step in the given direction"""
        player = self.game.get_current_player()
        
        # Position is stored as (row, col) format
        pos = player.position
        if not pos or len(pos) != 2:
            return False
            
        current_row, current_col = pos  # Standard (row, col) format
        new_row = current_row + row_delta
        new_col = current_col + col_delta
        
        # Check if position is valid (within board bounds)
        if not self.board.is_valid_position(new_row, new_col):
            return False
        
        # Check if the position is walkable (hallway or room, NOT wall)
        # Board grid is indexed as [row][col]
        try:
            # Ensure we're accessing the grid correctly
            if not hasattr(self.board, 'grid') or self.board.grid is None:
                return False
            if new_row < 0 or new_row >= len(self.board.grid):
                return False
            if new_col < 0 or new_col >= len(self.board.grid[new_row]):
                return False
                
            grid_value = self.board.grid[new_row][new_col]
            # 0 = hallway, 2 = room (both walkable)
            # 1 = wall (unwalkable)
            return grid_value in [0, 2]
        except (IndexError, AttributeError, TypeError) as e:
            # Debug: log the error but don't crash
            return False
    
    def _update_movement_buttons(self):
        """Update the state of directional movement buttons based on remaining moves and valid directions"""
        if not self.dice_rolled_this_turn or self.moves_remaining <= 0:
            self.move_up_btn.config(state=tk.DISABLED)
            self.move_down_btn.config(state=tk.DISABLED)
            self.move_left_btn.config(state=tk.DISABLED)
            self.move_right_btn.config(state=tk.DISABLED)
            self.moves_remaining_label.config(text="Moves: 0")
            return
        
        # Update moves remaining label
        self.moves_remaining_label.config(text=f"Moves: {self.moves_remaining}")
        
        # Check each direction and enable/disable buttons accordingly
        # Directions: Up=(-1,0), Down=(1,0), Left=(0,-1), Right=(0,1)
        player = self.game.get_current_player()
        pos = player.position
        
        up_can_move = self._can_move_direction(-1, 0)
        down_can_move = self._can_move_direction(1, 0)
        left_can_move = self._can_move_direction(0, -1)
        right_can_move = self._can_move_direction(0, 1)
        
        # Debug: Log button states when in hallway
        if not player.current_room:
            self.log_message(f"[DEBUG] Hallway position {pos}: Up={up_can_move}, Down={down_can_move}, Left={left_can_move}, Right={right_can_move}")
        
        self.move_up_btn.config(state=tk.NORMAL if up_can_move else tk.DISABLED)
        self.move_down_btn.config(state=tk.NORMAL if down_can_move else tk.DISABLED)
        self.move_left_btn.config(state=tk.NORMAL if left_can_move else tk.DISABLED)
        self.move_right_btn.config(state=tk.NORMAL if right_can_move else tk.DISABLED)
    
    def handle_directional_move(self, row_delta: int, col_delta: int):
        """Handle movement in a specific direction"""
        player = self.game.get_current_player()
        
        if player.is_ai:
            return
        
        if not self.dice_rolled_this_turn:
            messagebox.showwarning("No Dice Roll", "You must roll dice first.")
            return
        
        if self.moves_remaining <= 0:
            messagebox.showwarning("No Moves Left", "You have used all your moves.")
            return
        
        # Calculate new position
        # Position is stored as (row, col) format
        pos = player.position
        current_row, current_col = pos  # Standard (row, col) format
        new_row = current_row + row_delta
        new_col = current_col + col_delta
        new_position = (new_row, new_col)
        
        # Check if position is valid first (within bounds)
        if not self.board.is_valid_position(new_row, new_col):
            messagebox.showwarning("Invalid Move", f"Cannot move to position - out of bounds.")
            return
        
        # Check if the position is walkable BEFORE attempting move
        try:
            grid_value = self.board.grid[new_row][new_col]
            if grid_value not in [0, 2]:  # 0 = hallway, 2 = room
                messagebox.showwarning("Invalid Move", f"Cannot move to that position - not a walkable area.")
                return
        except (IndexError, AttributeError):
            messagebox.showwarning("Invalid Move", f"Cannot move to that position.")
            return
        
        # Only now attempt the move - moves are ONLY consumed if move succeeds
        if self.game.move_player(new_position):
            # Move succeeded - consume one move
            self.moves_remaining -= 1
            self.moved_this_turn = True
            self.log_message(f"{player.character.value} moved from ({current_row}, {current_col}) to ({new_row}, {new_col}). Moves remaining: {self.moves_remaining}")
            
            # Check if entered a room
            if player.current_room:
                self.log_message(f"{player.character.value} entered {player.current_room.value}")
                if not player.is_ai:
                    self.suggest_btn.config(state=tk.NORMAL)
            
            # Update display first to show new position
            self.update_display()
            
            # CRITICAL: Always update movement buttons after a move to reflect new position
            # This ensures buttons work correctly when entering hallways
            # Call this AFTER update_display() so it overrides any button state changes
            self._update_movement_buttons()
            
            # If no moves remaining, enable Next Turn button
            if self.moves_remaining <= 0:
                self.log_message("All moves used.")
                self.next_turn_btn.config(state=tk.NORMAL)
        else:
            # Move failed - DO NOT consume moves
            messagebox.showwarning("Invalid Move", f"Cannot move to position ({new_row}, {new_col}).")
    
    def handle_skip_move(self):
        """Handle skipping movement after rolling dice"""
        player = self.game.get_current_player()
        
        if player.is_ai:
            return
        
        if not self.dice_rolled_this_turn:
            messagebox.showwarning("No Dice Roll", "You must roll dice first.")
            return
        
        if self.moved_this_turn:
            messagebox.showwarning("Already Moved", "You have already moved this turn.")
            return
        
        # Mark as moved (skipped)
        self.moved_this_turn = True
        self.moves_remaining = 0
        self.move_callback = None
        self.dice_value = None
        self.skip_move_btn.config(state=tk.DISABLED)
        self._update_movement_buttons()
        self.log_message(f"{player.character.value} skipped movement.")
        self.update_display()
        
        # Enable Next Turn button
        if not player.is_ai:
            self.next_turn_btn.config(state=tk.NORMAL)
    
    def handle_move(self, position: tuple, dice_roll: int):
        """Handle player movement"""
        # Prevent multiple moves in one turn
        if self.moved_this_turn:
            messagebox.showwarning("Already Moved", "You can only move once per turn.")
            return
        
        valid_moves = self.game.get_valid_moves(dice_roll)
        
        if position not in valid_moves:
            messagebox.showwarning("Invalid Move", "That is not a valid move position.")
            return
        
        self.game.move_player(position)
        player = self.game.get_current_player()
        self.moved_this_turn = True  # Mark that player has moved
        
        if hasattr(player, 'used_secret_passage') and player.used_secret_passage:
            self.log_message(f"{player.character.value} used a secret passage!")
        
        self.log_message(f"{player.character.value} moved to {position}")
        
        if player.current_room:
            self.log_message(f"{player.character.value} entered {player.current_room.value}")
            if not player.is_ai:
                self.suggest_btn.config(state=tk.NORMAL)
        
        self.selected_position = None
        self.move_callback = None  # Disable further movement
        # Note: This is for board click movement - directional buttons handle their own moves_remaining
        # If using board click, consume all remaining moves
        if self.moves_remaining > 0:
            self.moves_remaining = 0
        self.dice_value = None  # Clear dice value after move
        self.skip_move_btn.config(state=tk.DISABLED)  # Disable skip move button
        self._update_movement_buttons()  # Update movement buttons
        self.update_display()
        
        # Enable Next Turn button after human player moves
        if not player.is_ai:
            self.next_turn_btn.config(state=tk.NORMAL)
    
    def handle_suggestion(self):
        """Handle making a suggestion"""
        player = self.game.get_current_player()
        
        if player.is_ai:
            return  # AI handles suggestions automatically
        
        if not player.current_room:
            messagebox.showwarning("Not in Room", "You must be in a room to make a suggestion.")
            return
        
        room = player.current_room
        
        # Show dialog to select character and weapon
        dialog = SuggestionDialog(self.root, room)
        self.root.wait_window(dialog.dialog)
        
        if dialog.result:
            char, weapon = dialog.result
            suggestion = self.game.make_suggestion(char, weapon, room)
            
            if suggestion:
                self.log_message(f"\n--- SUGGESTION ---")
                self.log_message(f"{player.character.value} suggests: "
                               f"{char.value}, {weapon.value}, {room.value}")
                
                if suggestion['refuting_player']:
                    refuter = suggestion['refuting_player']
                    card = suggestion['card_shown']
                    self.log_message(f"{refuter} showed a card (only {player.character.value} saw it)")
                    
                    if not player.is_ai:
                        messagebox.showinfo("Card Shown", 
                                          f"{refuter} showed you a card.\n"
                                          f"Update your notes accordingly!")
                else:
                    self.log_message("No one could refute this suggestion.")
                
                self.update_display()
                
                # Enable Next Turn button after making a suggestion
                if not player.is_ai:
                    self.next_turn_btn.config(state=tk.NORMAL)
    
    def handle_accusation(self):
        """Handle making an accusation"""
        player = self.game.get_current_player()
        
        if player.eliminated:
            messagebox.showwarning("Eliminated", "This player is eliminated and cannot make accusations.")
            return
        
        # Show dialog to select accusation
        dialog = AccusationDialog(self.root)
        self.root.wait_window(dialog.dialog)
        
        if dialog.result:
            char, weapon, room = dialog.result
            
            # Confirm
            if not messagebox.askyesno("Confirm Accusation", 
                                     f"Accuse: {char.value}, {weapon.value}, {room.value}?\n\n"
                                     "If incorrect, you will be eliminated!"):
                return
            
            correct = self.game.make_accusation(char, weapon, room)
            
            if correct:
                self.log_message(f"\n--- ACCUSATION CORRECT ---")
                self.log_message(f"{player.character.value} wins the game!")
                messagebox.showinfo("You Win!", 
                                  f"Correct! {player.character.value} wins!")
                self.update_display()
            else:
                self.log_message(f"\n--- ACCUSATION INCORRECT ---")
                self.log_message(f"{player.character.value} is eliminated!")
                messagebox.showwarning("Incorrect", 
                                     f"Incorrect accusation. {player.character.value} is eliminated.")
                self.update_display()
                self.handle_next_turn()
    
    def handle_next_turn(self):
        """Advance to next turn"""
        self.game.next_turn()
        self.selected_position = None
        self.move_callback = None
        self.dice_value = None  # Clear dice value
        self.dice_rolled_this_turn = False  # Reset dice roll flag
        self.moved_this_turn = False  # Reset move flag
        self.moves_remaining = 0  # Reset moves remaining
        self.skip_move_btn.config(state=tk.DISABLED)  # Disable skip move button
        self._update_movement_buttons()  # Disable movement buttons
        self.next_turn_btn.config(state=tk.DISABLED)
        
        player = self.game.get_current_player()
        self.log_message(f"\n--- {player.character.value}'s Turn ---")
        if player.is_ai:
            self.log_message(f"Now it's {player.character.value}'s turn")
        
        self.update_display()
        
        # Handle AI turn
        if player.is_ai and not self.game.game_over:
            self.root.after(500, self.handle_ai_turn)
        elif not player.is_ai and not player.eliminated:
            # Enable roll dice button for human player
            self.roll_dice_btn.config(state=tk.NORMAL)
    
    def handle_ai_turn(self):
        """Handle AI player's turn"""
        player = self.game.get_current_player()
        
        if not isinstance(player, AIPlayer) or player.eliminated:
            return
        
        self.log_message(f"\n--- {player.character.value}'s Turn (AI) ---")
        
        # Roll dice
        dice_roll = self.game.roll_dice()
        self.dice_value = dice_roll  # Store for board highlighting
        self.log_message(f"{player.character.value} rolled: {dice_roll}.")
        
        # Get valid moves and choose
        valid_moves = self.game.get_valid_moves(dice_roll)
        self.log_message(f"{player.character.value} begins their turn with {dice_roll} moves")
        
        if valid_moves:
            # Log AI reasoning for movement
            target_room = None
            for room in player.possible_rooms:
                for pos in valid_moves:
                    if self.board.get_room_at_position(pos[0], pos[1]) == room:
                        target_room = room
                        break
                if target_room:
                    break
            
            if target_room:
                self.log_message(f"{player.character.value} reasons: targeting unvisited possible room {target_room.value}.")
            else:
                self.log_message(f"{player.character.value} reasons: moving to gather information.")
            
            chosen_pos = player.choose_move(valid_moves, self.board, dice_roll)
            self.game.move_player(chosen_pos)
            
            if hasattr(player, 'used_secret_passage') and player.used_secret_passage:
                self.log_message(f"{player.character.value} used a secret passage!")
            
            room_at_pos = self.board.get_room_at_position(chosen_pos[0], chosen_pos[1])
            if room_at_pos:
                self.log_message(f"{player.character.value} entered {room_at_pos.value}")
            else:
                self.log_message(f"{player.character.value} walks through hallway.")
            
            self.log_message(f"{player.character.value} moved to {chosen_pos}")
        
        self.update_display()
        self.root.after(500, lambda: self.handle_ai_suggestion())
    
    def _map_board_to_grid(self, board_row, board_col):
        """Helper to map actual board coordinates to simplified grid"""
        # Simplified mapping - approximate conversion
        grid_size = 7
        grid_row = min(grid_size - 1, max(0, board_row // 4))
        grid_col = min(grid_size - 1, max(0, board_col // 4))
        return grid_row, grid_col
    
    def handle_ai_suggestion(self):
        """Handle AI making a suggestion"""
        player = self.game.get_current_player()
        
        if not isinstance(player, AIPlayer) or player.eliminated:
            self.handle_ai_accusation()
            return
        
        if player.current_room:
            # AI makes suggestion
            char, weapon, room = player.make_suggestion(player.current_room, self.board)
            suggestion = self.game.make_suggestion(char, weapon, room)
            
            if suggestion:
                self.log_message(f"{player.character.value} suggests: "
                               f"{char.value}, {weapon.value}, {room.value}")
                
                if suggestion['refuting_player']:
                    refuter = suggestion['refuting_player']
                    self.log_message(f"{refuter} showed a card")
                else:
                    self.log_message("No one could refute this suggestion.")
        
        self.update_display()
        self.root.after(500, lambda: self.handle_ai_accusation())
    
    def handle_ai_accusation(self):
        """Handle AI making an accusation"""
        player = self.game.get_current_player()
        
        if not isinstance(player, AIPlayer) or player.eliminated:
            self.next_turn_btn.config(state=tk.NORMAL)
            return
        
        # Check if AI wants to accuse
        accusation = player.make_accusation()
        
        if accusation:
            char, weapon, room = accusation
            self.log_message(f"{player.character.value} makes accusation: "
                           f"{char.value}, {weapon.value}, {room.value}")
            
            correct = self.game.make_accusation(char, weapon, room)
            
            if correct:
                self.log_message(f"{player.character.value} wins!")
                messagebox.showinfo("Game Over", 
                                  f"{player.character.value} (AI) wins!")
            else:
                self.log_message(f"{player.character.value} is eliminated!")
        
        self.update_display()
        
        # After AI completes turn, automatically continue to next player
        self.root.after(1000, self._continue_after_ai_turn)
    
    def _continue_after_ai_turn(self):
        """Continue to next player after AI turn completes"""
        if self.game.game_over:
            return
        
        # Advance to next turn
        self.game.next_turn()
        player = self.game.get_current_player()
        
        if player.is_ai and not player.eliminated and not self.game.game_over:
            # Next player is also AI - continue automatically
            self.log_message(f"\n--- {player.character.value}'s Turn ---")
            self.update_display()
            self.root.after(500, self.handle_ai_turn)
        else:
            # Next player is human - enable Next Turn button
            self.log_message(f"\n--- {player.character.value}'s Turn ---")
            self.update_display()
            self.next_turn_btn.config(state=tk.NORMAL)
    
    def view_ai_knowledge(self):
        """Display AI player knowledge bases"""
        ai_players = [p for p in self.game.players if isinstance(p, AIPlayer)]
        
        if not ai_players:
            messagebox.showinfo("No AI Players", "There are no AI players in the game.")
            return
        
        dialog = AIKnowledgeDialog(self.root, ai_players)
        self.root.wait_window(dialog.dialog)


class SuggestionDialog:
    """Dialog for making a suggestion"""
    
    def __init__(self, parent, room: Room):
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Make Suggestion")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        width = 350
        height = 250
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')
        self.dialog.resizable(False, False)
        
        # Make sure dialog appears on top
        self.dialog.lift()
        self.dialog.focus_force()
        self.dialog.attributes('-topmost', True)
        self.dialog.after(100, lambda: self.dialog.attributes('-topmost', False))
        
        ttk.Label(self.dialog, text=f"Room: {room.value} (fixed)", font=("Arial", 12, "bold")).pack(pady=10)
        
        # Character selection
        ttk.Label(self.dialog, text="Character:", font=("Arial", 10)).pack(pady=5)
        self.char_var = tk.StringVar(value=Character.SCARLET.value)
        char_combo = ttk.Combobox(self.dialog, textvariable=self.char_var, 
                                 values=[c.value for c in Character], state="readonly", width=25)
        char_combo.pack(pady=5)
        
        # Weapon selection
        ttk.Label(self.dialog, text="Weapon:", font=("Arial", 10)).pack(pady=5)
        self.weapon_var = tk.StringVar(value=Weapon.CANDLESTICK.value)
        weapon_combo = ttk.Combobox(self.dialog, textvariable=self.weapon_var, 
                                   values=[w.value for w in Weapon], state="readonly", width=25)
        weapon_combo.pack(pady=5)
        
        # Buttons
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(pady=15)
        
        ttk.Button(btn_frame, text="Suggest", command=self.ok, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.cancel, width=12).pack(side=tk.LEFT, padx=5)
        
        self.dialog.protocol("WM_DELETE_WINDOW", self.cancel)
    
    def ok(self):
        char_value = self.char_var.get()
        weapon_value = self.weapon_var.get()
        
        char = next(c for c in Character if c.value == char_value)
        weapon = next(w for w in Weapon if w.value == weapon_value)
        
        self.result = (char, weapon)
        self.dialog.destroy()
    
    def cancel(self):
        self.dialog.destroy()


class AccusationDialog:
    """Dialog for making an accusation"""
    
    def __init__(self, parent):
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Make Accusation")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        width = 350
        height = 320
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')
        self.dialog.resizable(False, False)
        
        # Make sure dialog appears on top
        self.dialog.lift()
        self.dialog.focus_force()
        self.dialog.attributes('-topmost', True)
        self.dialog.after(100, lambda: self.dialog.attributes('-topmost', False))
        
        ttk.Label(self.dialog, text="Make your final accusation!", 
                 font=("Arial", 12, "bold")).pack(pady=10)
        
        # Character selection
        ttk.Label(self.dialog, text="Character:", font=("Arial", 10)).pack(pady=5)
        self.char_var = tk.StringVar(value=Character.SCARLET.value)
        char_combo = ttk.Combobox(self.dialog, textvariable=self.char_var, 
                                 values=[c.value for c in Character], state="readonly", width=25)
        char_combo.pack(pady=5)
        
        # Weapon selection
        ttk.Label(self.dialog, text="Weapon:", font=("Arial", 10)).pack(pady=5)
        self.weapon_var = tk.StringVar(value=Weapon.CANDLESTICK.value)
        weapon_combo = ttk.Combobox(self.dialog, textvariable=self.weapon_var, 
                                   values=[w.value for w in Weapon], state="readonly", width=25)
        weapon_combo.pack(pady=5)
        
        # Room selection
        ttk.Label(self.dialog, text="Room:", font=("Arial", 10)).pack(pady=5)
        self.room_var = tk.StringVar(value=Room.STUDY.value)
        room_combo = ttk.Combobox(self.dialog, textvariable=self.room_var, 
                                 values=[r.value for r in Room], state="readonly", width=25)
        room_combo.pack(pady=5)
        
        # Buttons
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(pady=15)
        
        ttk.Button(btn_frame, text="Accuse", command=self.ok, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.cancel, width=12).pack(side=tk.LEFT, padx=5)
        
        self.dialog.protocol("WM_DELETE_WINDOW", self.cancel)
    
    def ok(self):
        char_value = self.char_var.get()
        weapon_value = self.weapon_var.get()
        room_value = self.room_var.get()
        
        char = next(c for c in Character if c.value == char_value)
        weapon = next(w for w in Weapon if w.value == weapon_value)
        room = next(r for r in Room if r.value == room_value)
        
        self.result = (char, weapon, room)
        self.dialog.destroy()
    
    def cancel(self):
        self.dialog.destroy()

class AIKnowledgeDialog:
    """Dialog to view AI player knowledge bases"""
    
    def __init__(self, parent, ai_players):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("AI Player Knowledge")
        self.dialog.geometry("800x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Notebook for tabs per AI player
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for ai_player in ai_players:
            frame = ttk.Frame(notebook)
            notebook.add(frame, text=ai_player.character.value)
            
            self._create_knowledge_view(frame, ai_player)
        
        # Close button
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Close", command=self.dialog.destroy).pack()
        
        self.dialog.protocol("WM_DELETE_WINDOW", self.dialog.destroy)
    
    def _create_knowledge_view(self, parent, ai_player):
        """Create knowledge display for one AI player"""
        # Scrollable text area
        text_frame = ttk.Frame(parent)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_area = tk.Text(text_frame, wrap=tk.WORD, font=("Courier", 9))
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_area.yview)
        text_area.configure(yscrollcommand=scrollbar.set)
        
        text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Format knowledge display
        content = []
        content.append(f"=== {ai_player.character.value}'s Knowledge Base ===\n")
        content.append(f"\n--- Known Cards (Own Hand) ---\n")
        if ai_player.known_cards:
            for card in sorted(ai_player.known_cards, key=lambda c: (c.card_type.value, str(c.value))):
                content.append(f"  • {card}\n")
        else:
            content.append("  (None recorded)\n")
        
        content.append(f"\n--- Possible Solution ---\n")
        content.append(f"  Characters: {len(ai_player.possible_characters)} possible\n")
        for char in sorted(ai_player.possible_characters, key=lambda c: c.value):
            content.append(f"    - {char.value}\n")
        
        content.append(f"\n  Weapons: {len(ai_player.possible_weapons)} possible\n")
        for weapon in sorted(ai_player.possible_weapons, key=lambda w: w.value):
            content.append(f"    - {weapon.value}\n")
        
        content.append(f"\n  Rooms: {len(ai_player.possible_rooms)} possible\n")
        for room in sorted(ai_player.possible_rooms, key=lambda r: r.value):
            content.append(f"    - {room.value}\n")
        
        content.append(f"\n--- Player Knowledge ---\n")
        for player_name in sorted(ai_player.players_known_cards.keys()):
            known_cards = ai_player.players_known_cards.get(player_name, set())
            known_not = ai_player.players_known_not_cards.get(player_name, set())
            
            content.append(f"\n  {player_name}:\n")
            if known_cards:
                content.append(f"    Has cards:\n")
                for card in sorted(known_cards, key=lambda c: (c.card_type.value, str(c.value))):
                    content.append(f"      • {card}\n")
            
            if known_not:
                content.append(f"    Does NOT have:\n")
                known_not_list = sorted(known_not, key=lambda c: (c.card_type.value, str(c.value)))
                for card in known_not_list[:10]:
                    content.append(f"      ✗ {card}\n")
                if len(known_not_list) > 10:
                    content.append(f"      ... and {len(known_not_list) - 10} more\n")
        
        content.append(f"\n--- Suggestion History ---\n")
        if ai_player.suggestion_history:
            for i, record in enumerate(ai_player.suggestion_history[-10:], 1):
                content.append(f"\n  Suggestion {i}:\n")
                content.append(f"    By: {record['suggester']}\n")
                content.append(f"    {record['character'].value}, {record['weapon'].value}, {record['room'].value}\n")
                if record['refuting_player']:
                    content.append(f"    Refuted by: {record['refuting_player']}\n")
                    if record.get('card_shown'):
                        content.append(f"    Card shown: {record['card_shown']}\n")
                else:
                    content.append(f"    No refutation\n")
        else:
            content.append("  (No suggestions recorded yet)\n")
        
        text_area.insert(1.0, "".join(content))
        text_area.config(state=tk.DISABLED)
