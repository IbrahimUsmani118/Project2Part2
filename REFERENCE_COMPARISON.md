# Reference Implementation Comparison

## Key Differences Found

After examining the reference Clue implementation at `/Users/ibrahimusmani/Documents/Clue`, here are the critical differences:

### 1. Board Representation

**Reference Implementation:**
- Uses JSON-based tile map system
- Each tile is a character representing a type (room, hallway, door, wall)
- Board loaded from configuration file
- Explicit tile types: `tile` (hallway), `door`, `room`, `none` (wall), `secret door`

**Current Implementation:**
- Hardcoded 25x25 grid
- Uses numeric values: 0=hallway, 1=wall, 2=room
- Room boundaries defined as coordinate ranges
- No explicit door/exit definitions

### 2. Coordinate System

**Reference Implementation:**
- Uses `(x, y)` format where `tile_map[y][x]` accesses the board
- Y is the row index (first dimension)
- Movement validated against tile types

**Current Implementation:**
- Uses `(row, col)` format where `grid[row][col]` accesses the board
- Should be consistent, but coordinate confusion existed

### 3. Movement System

**Reference Implementation:**
```python
def move_by_direction(self, off_x, off_y):
    # Checks if destination is valid tile type
    # Handles door entry automatically
    # Moves to random position in room when entering
```

**Current Implementation:**
- Uses BFS pathfinding to find all valid moves
- Manual room entry/exit handling
- No automatic door handling

### 4. Room Entry/Exit

**Reference Implementation:**
- Doors are explicit tiles in the map
- When stepping on door tile, automatically moves to random room position
- Tracks which door was entered to allow exit
- Secret passages handled separately

**Current Implementation:**
- No explicit door tiles
- Room boundaries checked, but no door logic
- Secret passages defined but not properly implemented

### 5. Starting Positions

**Reference Implementation:**
- Starting positions defined in tile map itself
- Players start on specific tile characters in the map
- Positions validated against tile map

**Current Implementation:**
- Starting positions hardcoded as coordinates
- May start in walls or invalid positions
- No validation against board layout

## Critical Issues to Fix

1. **Board Layout**: Current board doesn't properly define hallway connections
2. **Room Exits**: No explicit door/exits between rooms and hallways  
3. **Movement Validation**: Too restrictive, blocks valid moves
4. **Starting Positions**: May be in invalid locations

## Recommended Fixes

Based on the reference implementation, we should:

1. **Define explicit hallway paths** connecting rooms
2. **Add door/exit logic** for room entry/exit
3. **Fix starting positions** to be in valid hallways
4. **Improve movement validation** to allow proper navigation
