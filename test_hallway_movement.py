#!/usr/bin/env python3
"""
Test script to diagnose hallway movement issues
"""
from board import Board
from game import Game
from cards import Character

def test_hallway_movement():
    """Test movement from hallway positions"""
    game = Game([Character.SCARLET], [Character.MUSTARD])
    player = game.get_current_player()
    board = game.board
    
    print("=== HALLWAY MOVEMENT TEST ===\n")
    
    # Move to hallway
    hallway_pos = (23, 6)
    print(f"1. Moving player to hallway position {hallway_pos}")
    if game.move_player(hallway_pos):
        print(f"   ✓ Successfully moved to hallway")
        print(f"   Position: {player.position}")
        print(f"   Current room: {player.current_room}")
        print(f"   Grid value: {board.grid[23][6]}")
        print(f"   Is hallway: {board.is_hallway(23, 6)}")
    else:
        print(f"   ✗ FAILED to move to hallway")
        return
    
    # Test each direction
    print(f"\n2. Testing movement from hallway:")
    row, col = player.position
    
    for name, dr, dc in [("Up", -1, 0), ("Down", 1, 0), ("Left", 0, -1), ("Right", 0, 1)]:
        nr, nc = row + dr, col + dc
        
        # Check board validation
        is_valid = board.is_valid_position(nr, nc)
        if is_valid:
            grid_val = board.grid[nr][nc]
            walkable = grid_val in [0, 2]
            
            # Test actual move
            old_pos = player.position
            can_move = game.move_player((nr, nc))
            player.position = old_pos  # Reset
            player.current_room = None
            
            print(f"   {name:6s}: valid={is_valid}, grid={grid_val}, walkable={walkable}, can_move={can_move}")
        else:
            print(f"   {name:6s}: OUT OF BOUNDS")
    
    # Test valid moves calculation
    print(f"\n3. Valid moves calculation:")
    valid_moves = game.get_valid_moves(6)
    print(f"   Total valid moves with 6 steps: {len(valid_moves)}")
    
    if len(valid_moves) > 0:
        print(f"   ✓ Valid moves available")
        print(f"   Sample moves: {valid_moves[:5]}")
    else:
        print(f"   ✗ NO valid moves!")

if __name__ == "__main__":
    test_hallway_movement()
