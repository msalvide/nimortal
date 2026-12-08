# 03 — Game logic and the Nim algorithm

Language: **English** · [Español](../es/03_game_logic_and_algorithm.md) · [Index](README.md)

All line references point to `app/scripts/main.gd`.

## 1. Board representation

### 1.1 Rows, capacities and vessel ids

`vasesMaxByRow = [8, 9, 8, 9]` (line 24) and four arrays of positions (lines 12–22) define the board. `_addVases()` creates the vessels row by row and names them with a running integer id: [Code]

| Code row index `i` | Capacity | Vessel ids | Height y | Distance from the camera | Row number "seen from the player" |
|---|---|---|---|---|---|
| 0 | 8 | 1–8 | 3.66 | farthest (next to the temple) | 4th |
| 1 | 9 | 9–17 | 2.80 | | 3rd |
| 2 | 8 | 18–25 | 2.00 | | 2nd |
| 3 | 9 | 26–34 | 1.50 | nearest | 1st |

Inside a row, ids increase from +Z to −Z (from one end of the arc to the other). [Code] Which end appears on the left of the screen depends on the camera orientation; with the camera looking down −X, +Z is on the screen's left. [Inferred]

**Relation to `CLAUDE.md`:** `CLAUDE.md` gives capacities 9, 8, 9, 8 and active counts 7, 6, 3, 2 for "the first, second, third and fourth row". This matches the code if rows are counted **from the camera** (row index 3 first). The code indexes rows the other way round (from the temple). Both descriptions are consistent, but the order is reversed and is not stated anywhere. [Code]

**Extra vessel:** `main.tscn` contains one more vessel instance (node `vase`) in the centre gap of code row 2 (the row with an even number of vessels). Seen from the camera, that row therefore shows 9 vessels, but only 8 are playable. [Code] / [Inferred]

### 1.2 Data structures

| Variable | Type | Content | Label |
|---|---|---|---|
| `$symbols` children | 34 vessel nodes | Node name = id; metadata `row` (0–3) and `selected` (bool). | [Code] |
| `fatuo.emitting` (per vessel) | bool | **Active state** of the vessel: `true` = fire = still in play. Used to accept clicks and to detect the end of the game. | [Code] |
| `symbolsForRows` | `Array[int]` (4) | Number of active vessels per row: the Nim heap sizes $x_0, x_1, x_2, x_3$. Used by the solver. | [Code] |
| `symbolsInEachRow` | `Array[Array[int]]` (4) | Ids of the active vessels in each row, **in a significant order** (the solver removes from the front). | [Code] |
| `symbolsToDelete` | `Array[NodePath]` | Vessels chosen by the solver in the current turn. | [Code] |
| `symbolsOrdered` | `Array[int]` | Temporary list used by the random generator. | [Code] |

The active state is therefore stored **three times** (`emitting`, `symbolsForRows`, `symbolsInEachRow`); the code keeps them in step by hand. [Code]

### 1.3 Mathematical model

A position is the vector $\mathbf{x} = (x_0, x_1, x_2, x_3)$ with $0 \le x_i \le c_i$, $\mathbf{c} = (8, 9, 8, 9)$. There are $9 \cdot 10 \cdot 9 \cdot 10 = 8{,}100$ positions. A move chooses one row $i$ and an integer $1 \le k \le x_i$ and replaces $x_i$ by $x_i - k$. The player who makes the board $\mathbf{0}$ wins (normal play). Which particular vessels are switched off does not matter mathematically; only the counts do.

## 2. Selection rules and player actions

`_symbolSelected(symbol)` (lines 98–112): [Code]

1. If the clicked vessel is **not** active (`fatuo.emitting == false`), nothing happens. Inactive vessels cannot be selected.
2. Otherwise its `selected` flag is toggled, and the material emission is set to green (`Color(0,1,0)`, intensity 0.20) and `emission_enabled` is **inverted**.
3. Every selected vessel of **another** row is deselected (`selected = false`, emission disabled).
4. `deleteButton.disabled` becomes `true` if no vessel remains selected, `false` otherwise.

`_symbolsPlayerDelete()` (lines 114–135), called by the delete button: [Code]

1. Disables the delete button and **all input** (`root.set_disable_input(true)`).
2. For every selected vessel: deselects it, disables emission, sets particle lifetime to 1.0 and `emitting = false` (the fire dies out), removes its id from `symbolsInEachRow[row]` and decrements `symbolsForRows[row]`.
3. If no vessel is still emitting → `_end_game("playerWin")`; otherwise starts `timerPlay` (1.3 s) → `_play()`.

Invalid actions and how they are prevented: [Code]

| Invalid action | Handling |
|---|---|
| Select an inactive vessel | Ignored (step 1 above). |
| Select vessels in two rows | Selecting in a new row deselects the old row. |
| Commit an empty move | Delete button disabled while nothing is selected. |
| Act during the solver's turn | All input disabled until the solver's highlight is removed. |
| Click the extra `vase` node | **Not handled**: script error (path `symbols/vase/...` not found). |

## 3. Turn management

```text
Player selects ─► delete ─► [board empty?] ─yes─► player wins
                                 │no
                                 ▼
                     timerPlay 1.3 s ─► _play(): solver chooses, highlights red, fires off
                                 ▼
                     timerSymbolsOff 1.3 s ─► highlight off, input on ─► [board empty?] ─yes─► player loses
                                 │no
                                 ▼
                           player's turn again
```

[Code] The human player always starts; there is no option to let the solver start. [Code]

## 4. End of game

- **Player win:** detected in `_symbolsPlayerDelete` when no `fatuo` is emitting after the player's move. [Code]
- **Player loss:** in `_play()`, `endGame` is computed after the solver's move and passed (bound) to `_on_timer_symbols_off_timeout`, which calls `_end_game("playerLose")` 1.3 s later. [Code]
- `_end_game(c)` re-enables input, disables delete, sets `resultLabel.text` to `"YOU \nWIN"` or `"YOU \nLOSE"` and makes the label **visible**, and starts the Guardian sequence (document 02). [Code]
- A new game requires the reset button. Reset is accepted at any time when input is enabled, also while the end-of-game camera/Guardian sequence is running (document 05, B5). [Code]

## 5. Default board

`_reset()` with the random toggle off (lines 258–263): [Code]

| Code row | Capacity | Active ids | $x_i$ | Binary |
|---|---|---|---|---|
| 0 | 8 | 4, 5 | 2 | `0010` |
| 1 | 9 | 12, 13, 14 | 3 | `0011` |
| 2 | 8 | 19–24 | 6 | `0110` |
| 3 | 9 | 27–33 | 7 | `0111` |
| | | | nim-sum | `0000` |

$2 \oplus 3 \oplus 6 \oplus 7 = 0$, so the default board is **safe** for the player to move: with correct play by the solver the player cannot win. Verified exhaustively by a game-tree search over every possible player reply [Sim]. In each row the active vessels are the central ones. [Code]

## 6. Random board

With the random toggle pressed, `_reset()` does, for each row $i$ (lines 246–257): [Code]

1. `symbolsOrdered = [1..c_i]` (8 or 9 entries) and `shuffle()` (global RNG).
2. `nrand = rng.randi_range(1, c_i)`: the number of active vessels, **uniform on $\{1, …, c_i\}$**.
3. The first `nrand` shuffled numbers plus the row offset (`addName = [0, 8, 17, 25]`) become the active ids.

Properties:

- Each row starts with **at least one** active vessel. [Code]
- Counts are uniform per row; given the count, the set of vessels is a uniform random subset. [Code]
- The list order in `symbolsInEachRow` is random, so later solver removals hit random positions of the row. [Code]
- Out of the $8 \cdot 9 \cdot 8 \cdot 9 = 5{,}184$ equally likely count vectors, **388 are safe (7.48 %)** and 4,796 are unsafe (92.52 %). Because the player moves first, the player can force a win in **92.52 %** of random boards (if the player plays perfectly). [Sim]
- `rng` is a `RandomNumberGenerator.new()` (randomly seeded by Godot); `Array.shuffle()` uses the global RNG, which Godot also seeds randomly at start. [Code] / [Inferred]

Note: pressing the random button does not reset the board by itself; the random mode is applied at the **next reset**. [Code]

## 7. Bouton's theory

Bouton (Annals of Mathematics, 1901–1902, vol. 3, pp. 35–39) analyses Nim with three piles and generalises it to any number of piles (§5):

- **Safe combination:** write the pile sizes in binary, one under the other; the position is *safe* if every column has an even number of 1s. In modern notation, the **nim-sum** $s = x_0 \oplus x_1 \oplus \dots \oplus x_{n-1}$ (bitwise XOR) is 0.
- **Theorem I:** from a safe position, every move leads to an unsafe position ($s \ne 0$), because changing one pile changes at least one column's parity.
- **Theorem II:** from an unsafe position there is always a move to a safe one. Take the highest column (bit) where $s$ has a 1; choose a pile $x_i$ with a 1 in that column; replace $x_i$ by $x_i \oplus s$, which is smaller than $x_i$.
- **Consequence:** the player who can first leave a safe position wins; the first player wins exactly when the initial position is unsafe.
- §3 computes the chance that a random three-pile start is safe and §4 lists safe triples; §6 (a variant) is not used by this app.

## 8. Implementation of the solver (`_play`, lines 137–198)

### 8.1 Code walk-through

1. **Nim-sum** (lines 138–140): `safe = x_0 ^ x_1 ^ x_2 ^ x_3` (GDScript `^` is bitwise XOR). Despite its name, `safe > 0` means the position is **unsafe**. [Code]
2. **Unsafe position** (`safe > 0`, lines 144–163): for `ind = 0, 1, 2, 3` in order:
   - compute $t = \bigoplus_{j \ne ind} x_j$ (the XOR of the other rows; equal to $s \oplus x_{ind}$);
   - if $t < x_{ind}$: remove $k = x_{ind} - t$ vessels from row `ind` (the **first** $k$ ids in `symbolsInEachRow[ind]`), set them to red emission (intensity 0.20), stop their particles, record them in `symbolsToDelete`, slice the list and set $x_{ind} = t$; stop.
   - otherwise try the next row.
3. **Safe position** (`safe == 0`, lines 165–181): choose a random row index until a non-empty row is found; choose $k$ uniformly in $[1, x_{row}]$; remove the first $k$ ids of that row (dark-red emission `Color(0.5,0,0)`; intensity not set, so it keeps the value last written to the shared material).
4. **End detection** (lines 187–191): `endGame = true` if no `fatuo` is emitting; then the one-shot connection to `timerSymbolsOff` is made and the timer started.

### 8.2 Correspondence with the theory

| Theory | Code |
|---|---|
| Position $(x_0,\dots,x_3)$ | `symbolsForRows` |
| Nim-sum $s$ | variable `safe` after lines 138–140 |
| Safe ⇔ $s = 0$ | `else` branch of `if (safe > 0)` |
| Target value of a pile: $x_i \oplus s$ | $t = \bigoplus_{j\ne i} x_j$, which is the same number |
| Pile is eligible ⇔ $x_i \oplus s < x_i$ ⇔ $x_i$ has a 1 in the highest set bit of $s$ | `if (safe < symbolsForRows[ind])` |
| Move: $x_i \to x_i \oplus s$ | remove `symbolsForRows[ind] - safe` vessels |

### 8.3 Verification [Sim]

The solver was re-implemented line by line (same loop order and comparisons) and run on every position:

| Check | Result |
|---|---|
| Positions | 8,100 (618 safe, including the empty board; 7,482 unsafe) |
| Unsafe positions where the solver fails to reach nim-sum 0, removes 0 vessels, or finds no row | **0** |
| Unsafe positions with more than one winning row | 1,920 (25.7 %) — the solver always takes the lowest index |
| Rows chosen by the solver (index 0/1/2/3) | 2,592 / 2,109 / 1,164 / 1,617 |
| Default board $(2,3,6,7)$: can the player force a win? | **No** |
| Every non-empty safe start (617): can the player force a win? | No, in all of them |
| Every unsafe start (7,482): can the player force a win? | Yes, in all of them |

The "force a win" search assumes the solver plays exactly as coded (deterministic winning move when unsafe, any move when safe). [Sim]

### 8.4 Move selection when several moves win

- **Row:** deterministic, the first eligible row in code order (0 → 3), i.e. the row nearest to the temple. [Code]
- **Vessels in the row:** the first $k$ entries of `symbolsInEachRow[ind]`. In the default board this list is in ascending id order, so the solver always takes vessels from the same end of the row; on random boards the order is random. [Code]
- Consequently, against the same sequence of player moves on the default board, the solver always answers identically. [Code] / [Inferred]

### 8.5 Behaviour in a safe position

As stated in `CLAUDE.md`, the solver makes a random legal move. The row is chosen by rejection sampling (`while` until a non-empty row is drawn) and $k$ is uniform. A safe non-empty position has at least two non-empty rows (a single non-empty row has $s = x_i \ne 0$), so the random move never empties the board: the solver never wins by its random move. [Code] / [Sim]

### 8.6 Terminal states

- The solver is only called after a player move that did **not** empty the board, so `_play()` never sees the empty board in normal flow. [Code]
- If it were called with an empty board, the safe branch would loop forever (no non-empty row exists). The guard in `_on_timer_play_timeout` (`$symbols.get_children().size() > 0`) is always true (34 children) and does not protect against this. [Code]
- The solver's last winning move switches off the final vessels and `endGame` triggers the loss sequence after 1.3 s. [Code]

### 8.7 Worked examples

**Example 1 — unsafe board $(5, 4, 3, 1)$** (code row order) [Sim]

```text
x0 = 5 = 101
x1 = 4 = 100
x2 = 3 = 011
x3 = 1 = 001
s      = 011  (3) → unsafe
ind 0: t = 4⊕3⊕1 = 6  → 6 < 5? no
ind 1: t = 5⊕3⊕1 = 7  → 7 < 4? no
ind 2: t = 5⊕4⊕1 = 0  → 0 < 3? yes → remove 3 vessels from row 2
result (5, 4, 0, 1): 5⊕4⊕0⊕1 = 0 → safe
```

**Example 2 — default board after a player move.** The player removes 4 vessels from code row 3: $(2,3,6,7) \to (2,3,6,3)$, $s = 2 \oplus 3 \oplus 6 \oplus 3 = 4$ (`100`). Row 0: $t = 6$, not $< 2$; row 1: $t = 7$, not $< 3$; row 2: $t = 2 < 6$ → remove 4 from row 2 → $(2,3,2,3)$, $s = 0$. [Sim]

## 9. Notes on the implementation

- Operators: lines 106 and 148 use `!a == b`. In Godot 4 the `!`/`not` operator has lower precedence than `==`, so this reads as `!(a == b)` (i.e. `a != b`), which is the intended meaning. With the opposite precedence, line 148 would compare a `bool` with an `int` and fail at runtime every time the solver faces an unsafe position. The intended behaviour therefore depends on this precedence rule; it was not checked in a running app. [Code] / [Inferred]
- `int(str(item.get_name()))` converts the node name back to the id used in `symbolsInEachRow` (line 124). [Code]
- `_reset()` prints the nim-sum of the new board (`print("safe ", safe)`): a value of 0 means the player cannot win against correct play. [Code]
