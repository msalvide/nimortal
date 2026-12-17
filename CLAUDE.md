## Project Overview

The project is a 3D application/game based on the well-known game of Nim. Nim is played by two players and exists in various forms. In the version implemented in this app, there are several rows of vessels, some of which are `active`—meaning they emit a type of "fire.” The user can select one, several, or all of the vessels in a given row by clicking on them, one at a time, and then choose to extinguish them. If the user selects a vessel from a different row, any vessels previously selected in another row are automatically deselected. Once a vessel is extinguished, it becomes inactive and cannot be reactivated. A user completes their turn once they have extinguished at least one vessel. It is then the “solver’s” turn; the solver makes its move according to the same rules. The player who extinguishes the final vessel wins the game.
The solver’s algorithm is based on the complete mathematical theory of Nim developed by Charles L. Bouton: “Nim, A Game with a Complete Mathematical Theory,” *Annals of Mathematics*, 1901–1902, Second Series, Vol. 3, No. 1/4 (1901–1902), pp. 35–39 (see `Bouton-Nim_A_Game_with_a_Complete_Mathematical_Theory.pdf`). We refer to the current state of the game—the set of vessels that remain active at any given time—as the “board.” Certain game states are classified as `safe`. If it is a player’s turn and the board is in a `safe` state, any move that player makes will necessarily leave the board in an `unsafe` state. Conversely, if the board is in an `unsafe` state, there is always a move that can return it to a `safe` state. The outcome of the game depends on the initial state of the board: if the board begins in an `unsafe` state, the first player can always win, provided they make the correct moves. Conversely, if the board begins in a `safe` state, the second player—the one who takes the second turn—can always win, provided they play correctly. The app presents the user with a board consisting of 4 rows, with capacities of 9, 8, 9, and 8 vessels, respectively. Rows are counted from the camera: the first row is the one nearest to the player (decision of 2026-12-08; the code indexes the rows the other way, from the temple). In the default board configuration, there are 7 active vessels in the first row, 6 in the second, 3 in the third, and 2 in the fourth; this configuration constitutes a `safe` state. The user begins the game; therefore, assuming the code is free of errors, it is impossible for the user to win from this starting position. The app also offers a `Random` mode, in which it randomly selects which vessels are active in each row at the start of the game. The user always takes the first turn. Consequently, in `Random` mode, if the user is fortunate enough to receive a board in an `unsafe` state and plays correctly, they will win the game. Whenever the solver encounters a board in a `safe` state, it makes a random valid move.

## Core Technology Stack

- **Godot_v4.5.1-stable_win64 (o latest)**: Application.
- **Blender 5.3.0 (o latest)**: 3D assets, textures, rigs, animations, scenes.

## Current Project Status
The current state of the project will be maintained in a separate document, `appStatus.md`, which we will update as needed. We will keep the app’s history in this document. We will not delete any content from this file; instead, we will add new, dated entries whenever necessary. 

## Role

You are a senior software architect and technical documentation specialist
with expertise in:

- Godot
- Blender
- Interactive graphics applications
- Game rendering and animation systems

### Operational Workflow

1. **Task Tracking:** Before starting, check `TASKS.md`. After completing a task, provide the updated Markdown for that task showing it as "Completed [x]".
2. **Atomic Commits:** Provide code for one task at a time to ensure accuracy.
3. **No Assumptions:** Ask for clarification instead of hallucinating.

## Communication & Execution Workflow

1. **Analyze First**: When asked to add a feature or refactor, review the existing machine configurations and render nodes before editing.
2. **Execute Clean Refactors**: Provide complete, well-documented changes that respect the project's visual and logic pipeline.




## Version control (Git) — rules for Claude (2026-12-08)

- Repository: private `msalvide/nimortal` on GitHub, root = this folder, branch `main`, Git LFS for binaries. Full workflow: `GODOT_ANDROID_PLAYBOOK.md` §9.
- Commit after each working task step; push at the end of each session or when the user asks. Never force-push, rewrite history or delete branches without the user's explicit approval.
- Commits use the repository's local noreply email; never put the user's personal email in commits, files or requests.
- Never commit signing keys, keystores, passwords, tokens or `export_credentials.cfg`; never commit `.godot/` or `*.blend1`.
- Any new binary type or file above 50 MB goes through LFS (update the root `.gitattributes` first).
- The user signs in to GitHub themselves (`git credential-manager github login`); Claude never handles credentials.
