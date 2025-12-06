# Cluedo Game - Project 2 Part 2

A complete implementation of the classic Cluedo (Clue) board game with AI players that use logical deduction and knowledge representation.

## Features

- **Full Game Implementation**: All core mechanics including movement, suggestions, refutations, and accusations
- **AI Players**: Intelligent AI players that track information, make logical deductions, and strategize
- **Knowledge Representation**: AI maintains internal knowledge base tracking:
  - Cards it knows it possesses
  - Cards it knows other players possess (from refutations)
  - Cards it knows other players don't possess (from unrefuted suggestions)
  - Possible solutions for the murder
- **Logical Deduction**: AI performs inference to narrow down possibilities and make informed decisions
- **Graphical User Interface**: User-friendly tkinter-based UI with board visualization
- **Player Selection**: Mix of human and AI players (minimum 1 of each, up to 6 total)

## Requirements

- Python 3.7 or higher
- tkinter (usually included with Python)

## Setup

1. **Create a virtual environment** (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **No additional packages required** - the game uses only Python standard library (tkinter).

3. **Run the game**:

   **Option A: Standard (shows Python terminal)**:
   ```bash
   python main.py
   ```

   **Option B: Without Python terminal (macOS - Recommended)**:
   ```bash
   ./run_gui.command
   ```
   Or double-click `run_gui.command` in Finder (after making it executable once with `chmod +x run_gui.command`)

   **Option C: Create standalone macOS app** (no Python required):
   ```bash
   ./create_app.sh
   ```
   Then double-click the `.app` file in the `dist` folder.

   See `RUN_GUI_INSTRUCTIONS.md` for more options and details.

## How to Play

### Game Setup
- When the game starts, you'll be prompted to select human and AI players
- At least 1 human player and 1 AI player are required
- Each character can only be selected once
- The game will randomly select the solution (3 cards) and distribute the remaining cards

### Gameplay

1. **Roll Dice**: On your turn, click "Roll Dice" to roll (1-6)
2. **Move**: After rolling, click on the board to move your character
3. **Make Suggestion**: When you enter a room, you can make a suggestion about the murder
   - The room is automatically set to your current room
   - Select a character and weapon to suggest
   - Other players will try to refute (show a card) if they can
4. **Make Accusation**: At any time during your turn, you can make a final accusation
   - If correct: You win!
   - If incorrect: You are eliminated (but can still refute suggestions)

### AI Player Behavior

The AI players:
- Track all information from suggestions and refutations
- Make logical deductions about what cards other players have/don't have
- Strategically choose moves to gather more information
- Make suggestions to eliminate possibilities
- Only make accusations when they've narrowed down to one solution

## Project Structure

```
.
├── main.py                    # Main entry point and player selection
├── game.py                    # Core game logic and state management
├── game_ui.py                 # GUI implementation using tkinter
├── player.py                  # Player classes (base Player and AIPlayer)
├── board.py                   # Board representation and movement logic
├── cards.py                   # Card definitions (Characters, Weapons, Rooms)
├── run_gui.command            # macOS launcher (double-click to run, no terminal)
├── run_gui.sh                 # Shell script launcher
├── create_app.sh              # Script to create standalone macOS .app bundle
├── setup_app.py               # Configuration for creating .app bundle
├── RUN_GUI_INSTRUCTIONS.md    # Detailed instructions for running GUI
├── requirements.txt           # Project dependencies (empty - uses stdlib)
└── README.md                  # This file
```

## Game Rules (As Implemented)

1. **Movement**: Players roll dice and move that many spaces
2. **Rooms**: Entering a room allows you to make a suggestion
3. **Suggestions**: Must include Character, Weapon, and Room (room is your current location)
4. **Refutations**: Players check in clockwise order; first player with a matching card shows it privately
5. **Accusations**: Can be made at any time; correct = win, incorrect = elimination
6. **Eliminated Players**: Cannot move or make suggestions/accusations, but can still refute

## AI Component Details

### Knowledge Representation

The AI player maintains:
- `known_cards`: Set of cards it knows it has
- `players_known_cards`: Dictionary mapping player names to cards they have
- `players_known_not_cards`: Dictionary mapping player names to cards they don't have
- `possible_characters/weapons/rooms`: Sets of cards that could be in the solution

### Logical Deduction

The AI performs inference through:
- **Elimination**: When shown a card, eliminates it from solution possibilities
- **Refutation Analysis**: When a player refutes, deduces they have at least one of the suggested cards
- **No-Refutation Inference**: When no one can refute, deduces no player (except suggester) has any of those cards
- **Complex Inference**: If a player refutes and AI knows they don't have two of the cards, deduces they must have the third

### Decision-Making

- **Movement**: Tries to reach rooms it hasn't eliminated yet
- **Suggestions**: Suggests unknown cards to gather information
- **Accusations**: Only when solution is narrowed to exactly one in each category

## Testing

The game has been tested with:
- Successful game completion (correct accusation)
- Incorrect accusation (player elimination)
- Valid and invalid moves
- Suggestion and refutation scenarios (all cards refuted, no cards refuted, specific card shown)
- Edge cases (last player remaining, single card to refute)
- AI deduction and strategic choices

## Notes

- The board is represented as a 25x25 grid for simplicity
- Secret passages are defined between Study-Kitchen and Lounge-Conservatory
- Character tokens are shown as colored circles on the board
- The current player is highlighted with a red outline

## Author

Project 2 Part 2 - Cluedo Game Implementation
AI Component with Knowledge Representation and Logical Deduction

