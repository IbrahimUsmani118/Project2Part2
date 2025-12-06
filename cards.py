"""
Card definitions for Cluedo game.
Represents Characters, Weapons, and Rooms.
"""

from enum import Enum
from typing import List


class CardType(Enum):
    CHARACTER = "character"
    WEAPON = "weapon"
    ROOM = "room"


class Character(Enum):
    """The 6 characters in Cluedo"""
    SCARLET = "Miss Scarlet"
    MUSTARD = "Colonel Mustard"
    WHITE = "Mrs. White"
    GREEN = "Mr. Green"
    PEACOCK = "Mrs. Peacock"
    PLUM = "Professor Plum"


class Weapon(Enum):
    """The 6 weapons in Cluedo"""
    CANDLESTICK = "Candlestick"
    DAGGER = "Dagger"
    LEAD_PIPE = "Lead Pipe"
    REVOLVER = "Revolver"
    ROPE = "Rope"
    WRENCH = "Wrench"


class Room(Enum):
    """The 9 rooms in Cluedo"""
    STUDY = "Study"
    HALL = "Hall"
    LOUNGE = "Lounge"
    LIBRARY = "Library"
    BILLIARD_ROOM = "Billiard Room"
    DINING_ROOM = "Dining Room"
    CONSERVATORY = "Conservatory"
    BALLROOM = "Ballroom"
    KITCHEN = "Kitchen"


class Card:
    """Represents a single card in the game"""
    
    def __init__(self, card_type: CardType, value):
        self.card_type = card_type
        self.value = value
    
    def __str__(self):
        return str(self.value)
    
    def __repr__(self):
        return f"Card({self.card_type.value}, {self.value})"
    
    def __eq__(self, other):
        if not isinstance(other, Card):
            return False
        return self.card_type == other.card_type and self.value == other.value
    
    def __hash__(self):
        return hash((self.card_type, self.value))
    
    @staticmethod
    def create_all_cards() -> List['Card']:
        """Create a list of all cards in the game"""
        cards = []
        
        # Add all character cards
        for char in Character:
            cards.append(Card(CardType.CHARACTER, char))
        
        # Add all weapon cards
        for weapon in Weapon:
            cards.append(Card(CardType.WEAPON, weapon))
        
        # Add all room cards
        for room in Room:
            cards.append(Card(CardType.ROOM, room))
        
        return cards

