"""
Board representation for Cluedo game.
Handles room layout, positions, secret passages, and movement.
"""

from typing import List, Dict, Tuple, Optional, Set
from cards import Room, Character


class Board:
    """Represents the Cluedo game board"""
    
    # Room positions (row, col) - center of each room
    ROOM_POSITIONS = {
        Room.STUDY: (1, 1),
        Room.HALL: (1, 8),
        Room.LOUNGE: (1, 15),
        Room.LIBRARY: (8, 1),
        Room.BILLIARD_ROOM: (8, 8),
        Room.DINING_ROOM: (8, 15),
        Room.CONSERVATORY: (15, 1),
        Room.BALLROOM: (15, 8),
        Room.KITCHEN: (15, 15),
    }
    
    # Secret passages: room pairs that are connected
    SECRET_PASSAGES = {
        Room.STUDY: Room.KITCHEN,
        Room.KITCHEN: Room.STUDY,
        Room.LOUNGE: Room.CONSERVATORY,
        Room.CONSERVATORY: Room.LOUNGE,
    }
    
    # Character starting positions (must be in hallways or valid room entrances)
    STARTING_POSITIONS = {
        Character.SCARLET: (23, 7),  # Hallway near BALLROOM
        Character.MUSTARD: (23, 9),  # Hallway near BALLROOM
        Character.WHITE: (23, 14),   # Hallway near KITCHEN
        Character.GREEN: (17, 23),   # Hallway near KITCHEN
        Character.PEACOCK: (9, 23),  # Hallway near DINING_ROOM
        Character.PLUM: (1, 6),      # Hallway near STUDY
    }
    
    # Room boundaries: (min_row, max_row, min_col, max_col) for each room
    ROOM_BOUNDARIES = {
        Room.STUDY: (0, 4, 0, 5),
        Room.HALL: (0, 4, 7, 9),
        Room.LOUNGE: (0, 4, 14, 24),
        Room.LIBRARY: (5, 9, 0, 5),
        Room.BILLIARD_ROOM: (5, 9, 7, 9),
        Room.DINING_ROOM: (5, 9, 14, 24),
        Room.CONSERVATORY: (14, 24, 0, 5),
        Room.BALLROOM: (14, 24, 7, 9),
        Room.KITCHEN: (14, 24, 14, 24),
    }
    
    def __init__(self):
        self.board_size = 25  # 25x25 grid
        self._initialize_board()
    
    def _initialize_board(self):
        """Initialize the board grid"""
        # 0 = hallway, 1 = wall (unwalkable), 2 = room
        self.grid = [[0 for _ in range(self.board_size)] for _ in range(self.board_size)]
        
        # Mark rooms on the board
        for room, (min_row, max_row, min_col, max_col) in self.ROOM_BOUNDARIES.items():
            for row in range(min_row, max_row + 1):
                for col in range(min_col, max_col + 1):
                    if 0 <= row < self.board_size and 0 <= col < self.board_size:
                        self.grid[row][col] = 2  # Room space
        
        # Mark perimeter/edge tiles as walls (unwalkable)
        # But preserve hallway connections at room exits
        
        # Helper function to check if a position is adjacent to a room
        def is_adjacent_to_room(row, col):
            """Check if position is next to a room (for preserving hallway exits)"""
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = row + dr, col + dc
                if self.is_valid_position(nr, nc) and self.grid[nr][nc] == 2:
                    return True
            return False
        
        # Top row - mark as walls except room areas and positions adjacent to rooms
        for col in range(self.board_size):
            if self.grid[0][col] == 0 and not is_adjacent_to_room(0, col):
                self.grid[0][col] = 1  # Wall
        
        # Bottom row - preserve hallway connections at room exits
        bottom_row = self.board_size - 1
        for col in range(self.board_size):
            if self.grid[bottom_row][col] == 0 and not is_adjacent_to_room(bottom_row, col):
                self.grid[bottom_row][col] = 1  # Wall
        
        # Left column - preserve hallway connections
        for row in range(self.board_size):
            if self.grid[row][0] == 0 and not is_adjacent_to_room(row, 0):
                self.grid[row][0] = 1  # Wall
        
        # Right column - preserve hallway connections
        right_col = self.board_size - 1
        for row in range(self.board_size):
            if self.grid[row][right_col] == 0 and not is_adjacent_to_room(row, right_col):
                self.grid[row][right_col] = 1  # Wall
        
        # Ensure hallway connections exist between rooms
        # The spaces between rooms (not marked as rooms or walls) are naturally hallways
        # Key connection points are preserved as hallway (value 0) by default
        
        # Ensure horizontal connecting hallways remain walkable
        # These are the gaps between rooms horizontally (col 6, cols 10-13, etc.)
        # They're already 0 (hallway) by default, walls will be added by perimeter logic if needed
        
        # Ensure vertical connecting hallways remain walkable  
        # These are the gaps between rooms vertically (row 5, rows 10-13, etc.)
        # They're already 0 (hallway) by default
        
        # Note: The perimeter wall logic above will mark edges as walls,
        # but interior gaps between rooms remain as hallways (value 0)
    
    def get_room_at_position(self, row: int, col: int) -> Optional[Room]:
        """Get the room at a given position, or None if not in a room"""
        for room, (min_row, max_row, min_col, max_col) in self.ROOM_BOUNDARIES.items():
            if min_row <= row <= max_row and min_col <= col <= max_col:
                return room
        return None
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """Check if a position is valid (within board bounds)"""
        return 0 <= row < self.board_size and 0 <= col < self.board_size
    
    def is_hallway(self, row: int, col: int) -> bool:
        """Check if position is in a hallway (not a room or wall)"""
        if not self.is_valid_position(row, col):
            return False
        return self.grid[row][col] == 0
    
    def is_room(self, row: int, col: int) -> bool:
        """Check if position is in a room"""
        return self.get_room_at_position(row, col) is not None
    
    def get_valid_moves(self, row: int, col: int, steps: int) -> List[Tuple[int, int]]:
        """
        Get all valid positions reachable from current position with given steps.
        Uses BFS to find all reachable positions within step limit.
        """
        if not self.is_valid_position(row, col):
            return []
        
        visited = set()
        reachable = []
        queue = [(row, col, 0)]
        
        # Directions: (row_delta, col_delta)
        # Up = decrease row, Down = increase row, Left = decrease col, Right = increase col
        directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # Up, Right, Down, Left
        
        while queue:
            r, c, s = queue.pop(0)
            
            if (r, c) in visited:
                continue
            
            visited.add((r, c))
            
            # Add current position if reachable within step limit
            if s <= steps:
                reachable.append((r, c))
            
            if s >= steps:
                continue
            
            # Explore neighbors
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                
                if not self.is_valid_position(nr, nc):
                    continue
                
                if (nr, nc) in visited:
                    continue
                
                # Can move to hallway or room spaces
                if self.grid[nr][nc] in [0, 2]:
                    queue.append((nr, nc, s + 1))
        
        return reachable
    
    def get_path_distance(self, start_row: int, start_col: int, end_row: int, end_col: int) -> Optional[int]:
        """
        Get the shortest path distance between two positions using BFS.
        Returns None if no path exists, otherwise returns the number of steps.
        """
        if not self.is_valid_position(start_row, start_col) or not self.is_valid_position(end_row, end_col):
            return None
        
        if (start_row, start_col) == (end_row, end_col):
            return 0
        
        visited = set()
        queue = [(start_row, start_col, 0)]
        
        directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # Up, Right, Down, Left
        
        while queue:
            r, c, distance = queue.pop(0)
            
            if (r, c) in visited:
                continue
            
            visited.add((r, c))
            
            # Check if we reached the destination
            if (r, c) == (end_row, end_col):
                return distance
            
            # Explore neighbors
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                
                if not self.is_valid_position(nr, nc):
                    continue
                
                if (nr, nc) in visited:
                    continue
                
                # Can move to hallway or room spaces
                if self.grid[nr][nc] in [0, 2]:
                    queue.append((nr, nc, distance + 1))
        
        return None  # No path found
    
    def can_reach_room(self, row: int, col: int, target_room: Room, steps: int) -> bool:
        """Check if a room is reachable from current position within given steps"""
        valid_moves = self.get_valid_moves(row, col, steps)
        
        for r, c in valid_moves:
            if self.get_room_at_position(r, c) == target_room:
                return True
        
        return False
    
    def get_room_center(self, room: Room) -> Tuple[int, int]:
        """Get the center position of a room"""
        return self.ROOM_POSITIONS[room]
    
    def get_secret_passage(self, room: Room) -> Optional[Room]:
        """Get the room connected via secret passage, or None"""
        return self.SECRET_PASSAGES.get(room)
    
    def get_character_start(self, character: Character) -> Tuple[int, int]:
        """Get the starting position for a character"""
        return self.STARTING_POSITIONS[character]

