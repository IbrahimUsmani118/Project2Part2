"""
Player classes for Cluedo game.
Includes base Player class and AI Player with knowledge representation.
"""

from typing import List, Set, Optional, Tuple, Dict
from cards import Card, Character, Weapon, Room, CardType
from board import Board


class Player:
    """Base player class"""
    
    def __init__(self, character: Character, is_ai: bool = False):
        self.character = character
        self.is_ai = is_ai
        self.hand: List[Card] = []
        self.position: Tuple[int, int] = (0, 0)
        self.current_room: Optional[Room] = None
        self.eliminated = False  # True if made incorrect accusation
        self.used_secret_passage = False  # Track if secret passage was used this turn
    
    def add_card(self, card: Card):
        """Add a card to player's hand"""
        if card not in self.hand:
            self.hand.append(card)
    
    def has_card(self, card: Card) -> bool:
        """Check if player has a specific card"""
        return card in self.hand
    
    def can_refute(self, character: Character, weapon: Weapon, room: Room) -> Optional[Card]:
        """Check if player can refute a suggestion and return a card to show"""
        matching_cards = []
        
        for card in self.hand:
            if (card.card_type == CardType.CHARACTER and card.value == character) or \
               (card.card_type == CardType.WEAPON and card.value == weapon) or \
               (card.card_type == CardType.ROOM and card.value == room):
                matching_cards.append(card)
        
        if matching_cards:
            # Return the first matching card (player can choose which to show)
            return matching_cards[0]
        return None
    
    def __str__(self):
        return f"{self.character.value} ({'AI' if self.is_ai else 'Human'})"


class AIPlayer(Player):
    """AI player with knowledge representation and logical deduction"""
    
    def __init__(self, character: Character, all_cards: List[Card]):
        super().__init__(character, is_ai=True)
        self.all_cards = all_cards
        
        # Knowledge base: tracks what the AI knows
        # Cards the AI knows it has
        self.known_cards: Set[Card] = set()
        
        # Cards the AI knows specific players have (player_name -> set of cards)
        self.players_known_cards: Dict[str, Set[Card]] = {}
        
        # Cards the AI knows specific players don't have (player_name -> set of cards)
        self.players_known_not_cards: Dict[str, Set[Card]] = {}
        
        # Possible solutions: cards that could be in the envelope
        self.possible_characters: Set[Character] = set(Character)
        self.possible_weapons: Set[Weapon] = set(Weapon)
        self.possible_rooms: Set[Room] = set(Room)
        
        # Suggestions made and their refutations (for inference)
        self.suggestion_history: List[Dict] = []
    
    def initialize_knowledge(self, hand: List[Card], other_players: List[Player]):
        """Initialize knowledge base with starting information"""
        # Mark own cards as known
        for card in hand:
            self.known_cards.add(card)
            self.eliminate_from_solution(card)
        
        # Initialize player tracking dictionaries
        for player in other_players:
            self.players_known_cards[player.character.value] = set()
            self.players_known_not_cards[player.character.value] = set()
    
    def eliminate_from_solution(self, card: Card):
        """Eliminate a card from possible solution"""
        if card.card_type == CardType.CHARACTER:
            self.possible_characters.discard(card.value)
        elif card.card_type == CardType.WEAPON:
            self.possible_weapons.discard(card.value)
        elif card.card_type == CardType.ROOM:
            self.possible_rooms.discard(card.value)
    
    def learn_card_shown(self, showing_player: str, card: Card):
        """Learn that a player showed a specific card"""
        if showing_player != self.character.value:
            self.players_known_cards[showing_player].add(card)
            self.eliminate_from_solution(card)
    
    def learn_card_not_shown(self, players: List[str], character: Character, 
                            weapon: Weapon, room: Room):
        """Learn that certain players did not show any card (none have those cards)"""
        for player_name in players:
            if player_name != self.character.value:
                # These players don't have any of the three cards
                char_card = Card(CardType.CHARACTER, character)
                weapon_card = Card(CardType.WEAPON, weapon)
                room_card = Card(CardType.ROOM, room)
                
                self.players_known_not_cards[player_name].add(char_card)
                self.players_known_not_cards[player_name].add(weapon_card)
                self.players_known_not_cards[player_name].add(room_card)
    
    def learn_refutation(self, suggestion: Dict, refuting_player: str, 
                        card_shown: Optional[Card], other_players: List[Player]):
        """
        Learn from a suggestion and its refutation.
        Updates knowledge base with deductions.
        """
        char = suggestion['character']
        weapon = suggestion['weapon']
        room = suggestion['room']
        
        # Record this suggestion
        record = {
            'suggester': suggestion['suggester'],
            'character': char,
            'weapon': weapon,
            'room': room,
            'refuting_player': refuting_player,
            'card_shown': card_shown
        }
        self.suggestion_history.append(record)
        
        if refuting_player:
            # A player refuted, so they have at least one of the three cards
            if card_shown:
                self.learn_card_shown(refuting_player, card_shown)
            
            # Infer about other cards if we know what the refuting player doesn't have
            refuter_known_not = self.players_known_not_cards.get(refuting_player, set())
            
            char_card = Card(CardType.CHARACTER, char)
            weapon_card = Card(CardType.WEAPON, weapon)
            room_card = Card(CardType.ROOM, room)
            
            # If we know the refuter doesn't have two of the cards, they must have the third
            known_not_count = sum([
                char_card in refuter_known_not,
                weapon_card in refuter_known_not,
                room_card in refuter_known_not
            ])
            
            if known_not_count == 2:
                # Refuter must have the third card
                if char_card not in refuter_known_not and card_shown != char_card:
                    self.learn_card_shown(refuting_player, char_card)
                elif weapon_card not in refuter_known_not and card_shown != weapon_card:
                    self.learn_card_shown(refuting_player, weapon_card)
                elif room_card not in refuter_known_not and card_shown != room_card:
                    self.learn_card_shown(refuting_player, room_card)
            
            # Players before the refuter couldn't refute
            suggester_idx = -1
            for i, p in enumerate(other_players):
                if p.character.value == suggestion['suggester']:
                    suggester_idx = i
                    break
            
            if suggester_idx >= 0:
                refuter_idx = -1
                for i, p in enumerate(other_players):
                    if p.character.value == refuting_player:
                        refuter_idx = i
                        break
                
                if refuter_idx >= 0:
                    # Players between suggester and refuter don't have any of these cards
                    players_before_refuter = []
                    current_idx = (suggester_idx + 1) % len(other_players)
                    while current_idx != refuter_idx:
                        players_before_refuter.append(other_players[current_idx].character.value)
                        current_idx = (current_idx + 1) % len(other_players)
                    
                    self.learn_card_not_shown(players_before_refuter, char, weapon, room)
        else:
            # No one could refute - no one (except suggester) has any of these cards
            all_other_players = [p.character.value for p in other_players 
                               if p.character.value != suggestion['suggester']]
            self.learn_card_not_shown(all_other_players, char, weapon, room)
    
    def make_suggestion(self, current_room: Room, board: Board) -> Tuple[Character, Weapon, Room]:
        """
        Make a strategic suggestion based on knowledge.
        Prefers suggesting cards to eliminate from solution or gain information.
        """
        # Room is fixed to current room
        room = current_room
        
        # Try to suggest cards we haven't eliminated yet
        unknown_chars = [c for c in self.possible_characters 
                        if Card(CardType.CHARACTER, c) not in self.known_cards]
        unknown_weapons = [w for w in self.possible_weapons 
                          if Card(CardType.WEAPON, w) not in self.known_cards]
        
        # Choose from unknowns (prefer those we're less certain about)
        if unknown_chars:
            char = unknown_chars[0]  # Simple: pick first unknown
        else:
            char = list(Character)[0]  # Fallback
        
        if unknown_weapons:
            weapon = unknown_weapons[0]
        else:
            weapon = list(Weapon)[0]  # Fallback
        
        return (char, weapon, room)
    
    def make_accusation(self) -> Optional[Tuple[Character, Weapon, Room]]:
        """
        Make an accusation only when solution is definitively narrowed down.
        Returns None if not certain enough.
        """
        # Only accuse if we've narrowed down to exactly one possibility in each category
        if len(self.possible_characters) == 1 and \
           len(self.possible_weapons) == 1 and \
           len(self.possible_rooms) == 1:
            char = list(self.possible_characters)[0]
            weapon = list(self.possible_weapons)[0]
            room = list(self.possible_rooms)[0]
            return (char, weapon, room)
        return None
    
    def choose_card_to_show(self, character: Character, weapon: Weapon, room: Room) -> Card:
        """Choose which card to show when refuting (AI chooses first matching)"""
        matching = self.can_refute(character, weapon, room)
        if matching:
            return matching
        return None
    
    def choose_move(self, valid_positions: List[Tuple[int, int]], 
                   board: Board, dice_roll: int) -> Tuple[int, int]:
        """
        Choose a move strategically.
        Prefers moving to rooms we haven't eliminated yet.
        """
        # Simple strategy: try to reach a room we're uncertain about
        target_rooms = list(self.possible_rooms)
        
        for room in target_rooms:
            for pos in valid_positions:
                if board.get_room_at_position(pos[0], pos[1]) == room:
                    return pos
        
        # If no target room reachable, pick a position in a room if available
        for pos in valid_positions:
            if board.is_room(pos[0], pos[1]):
                return pos
        
        # Otherwise, pick first valid position
        return valid_positions[0] if valid_positions else self.position

