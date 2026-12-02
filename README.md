# Connect Four — Divide and Conquer Strategy

**Course:** Computer Sciences I (Semester 2026-III)  
**Institution:** Universidad Distrital Francisco José de Caldas — School of Engineering  
**Professor:** Eng. Carlos Andrés Sierra, M.Sc.  
**Team:** Team 3  

## Team Members & Roles

| Member | Component | Assigned Files |
| :--- | :--- | :--- |
| **Julian David Campos Alvarado** | Game Logic & State | `tablero.py`, `juego.py` |
| **Juan Camilo Mora Barrera** | AI Opponent & Data Structures | `ia_dyv.py`, `config.py` |
| **Ivan Andres Peñaloza Quintero** | Graphical Interface & Main Loop | `ui_pygame.py`, `main.py` |

---

## Overview

A two-player **Connect Four** desktop game built in Python and Pygame where a human player (Red) competes against a computer-controlled opponent (Yellow). The AI is powered by a **Divide and Conquer** strategy that recursively partitions the board into column regions to evaluate threats and opportunities across all 69 possible four-in-a-row alignments without duplicating or missing cross-boundary lines.

---

## Gameplay Rules

* **Board:** Vertical 7-column × 6-row grid (42 cells).
* **Turns:** Players alternate dropping one piece per turn into any non-full column (using the mouse or number keys `1`–`7`). Gravity pulls each piece to the lowest available row in that column.
* **Victory:** The first player to connect **four or more** consecutive pieces horizontally, vertically, or diagonally wins immediately.
* **Draw:** If all 42 cells are filled with no four-in-a-row alignment, the game ends in a draw (if the 42nd piece completes a line of four, victory takes priority).
* **Controls & Session:** Invalid moves (full columns) are rejected without losing the turn. The session scoreboard persists across matches when clicking **New Game**.

---

## Architecture & Project Structure

The codebase is decoupled into three independent layers (Game Logic, AI Opponent, and UI) using only Python's standard library and Pygame:

```text
connect_four_dyv/
├── config.py        # Global constants and precomputation of the 69 windows & partitions
├── tablero.py       # Board class: 6x7 grid, O(1) gravity (heights), O(1) undo stack (history)
├── juego.py         # Game class, GameState enum, turn management, scoreboard, and edge cases
├── ia_dyv.py        # OpponentAI: Divide & Conquer region evaluation, move selection & difficulties
├── ui_pygame.py     # Pygame 900x700 UI: main menu, board rendering, drop animation, HUD & overlays
├── main.py          # Entry point and main event loop
└── tests.py         # Unit tests for board rules, O(1) operations, and AI evaluation consistency
```

### AI Strategy & Difficulty Levels

* **Data Structures:** A $6 \times 7$ matrix (`grid`), a 7-element `alturas` array for $O(1)$ gravity, a `historial` stack for $O(1)$ move simulation/undo, and precomputed indices (`VENTANAS`, `VENTANAS_VERTICALES`, `VENTANAS_CRUCE`) covering all 69 four-cell windows.
* **Divide and Conquer:**
  1. **Board Evaluation (`evaluar_region`):** Recursively splits columns (`[0-6]` → `[0-3]`, `[4-6]` → `[0-1]`, `[2-3]`). Base cases ($\le 3$ columns) score vertical windows and center-column bonuses; the combine step adds crossing horizontal and diagonal windows (`VENTANAS_CRUCE`).
  2. **Move Selection (`mejor_movimiento`):** Checks immediate win/block urgency rules first, then recursively divides candidate columns, simulates each move, penalizes moves that gift an immediate win to the opponent, and selects the highest-scoring column (breaking ties toward the center).
* **Difficulty Levels:**
  * **Easy:** Urgency rules + 40% random valid moves / 60% Divide & Conquer.
  * **Medium:** Urgency rules + pure Divide & Conquer evaluation.
  * **Hard:** Uses `evaluar_region` as the heuristic in a depth-limited Negamax search with alpha-beta pruning.

---

## Setup & Installation

### Requirements
* Python **3.9+**
* `pygame` (or `pygame-ce` for Python 3.14+)
* No other external libraries are required.

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd connect_four_dyv
   ```

2. Install Pygame:
   ```bash
   pip install pygame
   ```
   *(If you are using Python 3.14, install `pygame-ce` instead: `pip install pygame-ce`)*

---

## How to Run

### Play the Game
Run the following command from the project root:
```bash
python main.py
```

### Run Unit Tests
Verify board mechanics, edge cases, and Divide & Conquer evaluation accuracy:
```bash
python -m unittest tests.py -v
```
````[cite: 1, 2, 4, 8, 9, 15, 16, 17, 19, 20, 21, 23, 37]
