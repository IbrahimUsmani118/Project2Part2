"""
Main game logic for Cluedo.
Handles game state, turns, suggestions, refutations, and accusations.
"""

import random
from typing import List, Optional, Tuple, Dict
from cards import Card, Character, Weapon, Room, CardType
from board import Board
from player import Player, AIPlayer


class Game:
    """Main Cluedo game class"""
    
    def __init__(self, player_characters: List[Character], ai_players: List[Character]):
        """
        Initialize the game.
        
        Args:
            player_characters: List of characters controlled by human players
            ai_players: List of characters controlled by AI players
        """
        self.board = Board()
        self.players: List[Player] = []
        self.current_player_index = 0
        self.solution: Tuple[Character, Weapon, Room] = None
        self.solution_cards: List[Card] = []
        self.all_cards: List[Card] = Card.create_all_cards()
        self.game_over = False
        self.winner: Optional[Player] = None
        self.suggestion_log: List[Dict] = []
        
        # Initialize players
        all_characters = player_characters + ai_players
        for char in all_characters:
            if char in ai_players:
                player = AIPlayer(char, self.all_cards)
            else:
                player = Player(char)
            
            # Set starting position
            start_pos = self.board.get_character_start(char)
            player.position = start_pos
            self.players.append(player)
        
        # Setup game: select solution and distribute cards
        self._setup_game()
    
    def _setup_game(self):
        """Setup game: randomly select solution and distribute remaining cards"""
        # Select random solution
        solution_char = random.choice(list(Character))
        solution_weapon = random.choice(list(Weapon))
        solution_room = random.choice(list(Room))
        
        self.solution = (solution_char, solution_weapon, solution_room)
        
        # Create solution cards (these go in the envelope)
        self.solution_cards = [
            Card(CardType.CHARACTER, solution_char),
            Card(CardType.WEAPON, solution_weapon),
            Card(CardType.ROOM, solution_room)
        ]
        
        # Get remaining cards to distribute
        remaining_cards = [card for card in self.all_cards if card not in self.solution_cards]
        random.shuffle(remaining_cards)
        
        # Distribute cards evenly among players
        num_players = len(self.players)
        cards_per_player = len(remaining_cards) // num_players
        
        for i, player in enumerate(self.players):
            start_idx = i * cards_per_player
            end_idx = start_idx + cards_per_player
            if i == num_players - 1:  # Last player gets any remaining cards
                end_idx = len(remaining_cards)
            
            player.hand = remaining_cards[start_idx:end_idx]
            
            # Initialize AI knowledge
            if isinstance(player, AIPlayer):
                other_players = [p for p in self.players if p != player]
                player.initialize_knowledge(player.hand, other_players)
    
    def roll_dice(self) -> int:
        """Roll dice (returns 1-6)"""
        return random.randint(1, 6)
    
    def get_current_player(self) -> Player:
        """Get the current player"""
        return self.players[self.current_player_index]
    
    def move_player(self, new_position: Tuple[int, int]) -> bool:
        """
        Move current player to new position.
        Returns True if move is valid, False otherwise.
        """
        player = self.get_current_player()
        
        if player.eliminated:
            return False
        
        row, col = new_position
        
        # Check if position is valid (within bounds)
        if not self.board.is_valid_position(row, col):
            return False
        
        # Check if position is walkable (not a wall)
        try:
            grid_value = self.board.grid[row][col]
            # 0 = hallway, 2 = room (both walkable)
            # 1 = wall (unwalkable)
            if grid_value not in [0, 2]:
                return False
        except (IndexError, AttributeError, TypeError):
            return False
        
        # Check if using secret passage
        old_room = player.current_room
        new_room = self.board.get_room_at_position(row, col)
        
        # Update position and room
        player.position = new_position
        player.current_room = new_room
        
        # Check if secret passage was used (moved from one room directly to another connected room)
        if old_room and new_room and old_room != new_room:
            secret_dest = self.board.get_secret_passage(old_room)
            if secret_dest == new_room:
                player.used_secret_passage = True
            else:
                player.used_secret_passage = False
        else:
            player.used_secret_passage = False
        
        return True
    
    def make_suggestion(self, character: Character, weapon: Weapon, room: Room) -> Dict:
        """
        Process a suggestion made by the current player.
        Returns dict with suggestion details and refutation info.
        """
        player = self.get_current_player()
        
        if player.eliminated:
            return None
        
        # Player must be in the suggested room
        if player.current_room != room:
            return None
        
        suggestion = {
            'suggester': player.character.value,
            'character': character,
            'weapon': weapon,
            'room': room
        }
        
        # Find refuting player (check in clockwise order)
        refuting_player_name = None
        refuting_player_obj = None
        card_shown = None
        
        # Get player order starting from next player after suggester
        suggester_idx = self.current_player_index
        num_players = len(self.players)
        
        for offset in range(1, num_players):
            check_idx = (suggester_idx + offset) % num_players
            check_player = self.players[check_idx]
            
            if check_player.eliminated:
                continue
            
            # Check if this player can refute
            refute_card = check_player.can_refute(character, weapon, room)
            if refute_card:
                refuting_player_name = check_player.character.value
                refuting_player_obj = check_player
                card_shown = refute_card
                break
        
        suggestion['refuting_player'] = refuting_player_name
        suggestion['card_shown'] = card_shown
        
        # Log the suggestion
        self.suggestion_log.append(suggestion.copy())
        
        # Update AI players' knowledge bases (including the suggester if AI)
        for p in self.players:
            if isinstance(p, AIPlayer):
                p.learn_refutation(suggestion, refuting_player_name, card_shown, self.players)
        
        # Move suggested character and weapon tokens to the room (simplified)
        # In a full implementation, you'd track token positions
        
        return suggestion
    
    def make_accusation(self, character: Character, weapon: Weapon, room: Room) -> bool:
        """
        Process an accusation made by the current player.
        Returns True if correct (player wins), False if incorrect (player eliminated).
        """
        player = self.get_current_player()
        
        if player.eliminated:
            return False
        
        solution_char, solution_weapon, solution_room = self.solution
        
        if character == solution_char and weapon == solution_weapon and room == solution_room:
            # Correct accusation - player wins!
            self.winner = player
            self.game_over = True
            return True
        else:
            # Incorrect accusation - player is eliminated
            player.eliminated = True
            return False
    
    def next_turn(self):
        """Advance to the next player's turn"""
        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        
        # Skip eliminated players
        max_iterations = len(self.players)
        iterations = 0
        
        while self.players[self.current_player_index].eliminated and iterations < max_iterations:
            self.current_player_index = (self.current_player_index + 1) % len(self.players)
            iterations += 1
        
        # Check if only one player remains
        active_players = [p for p in self.players if not p.eliminated]
        if len(active_players) <= 1:
            # Last player wins by default (shouldn't happen if accusations work correctly)
            if len(active_players) == 1:
                self.winner = active_players[0]
            self.game_over = True
    
    def get_valid_moves(self, dice_roll: int) -> List[Tuple[int, int]]:
        """Get all valid moves for current player based on dice roll"""
        player = self.get_current_player()
        if player.eliminated:
            return []
        
        valid_moves = self.board.get_valid_moves(player.position[0], player.position[1], dice_roll)
        
        # Add secret passage destination if player is in a room with one
        if player.current_room:
            secret_dest = self.board.get_secret_passage(player.current_room)
            if secret_dest:
                secret_pos = self.board.get_room_center(secret_dest)
                if secret_pos not in valid_moves:
                    valid_moves.append(secret_pos)
        
        return valid_moves
    
    def get_game_state_summary(self) -> str:
        """Get a text summary of current game state"""
        player = self.get_current_player()
        lines = [
            f"Current Player: {player.character.value}",
            f"Position: {player.position}",
            f"Current Room: {player.current_room.value if player.current_room else 'Hallway'}",
            f"Eliminated: {player.eliminated}",
            f"Game Over: {self.game_over}",
        ]
        
        if self.winner:
            lines.append(f"Winner: {self.winner.character.value}")
        
        return "\n".join(lines)

