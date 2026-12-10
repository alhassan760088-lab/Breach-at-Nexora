# Breach at Nexora - A Cybersecurity Text Adventure (Python)

It is 2 AM. A hacker called **SHADOW** has broken into the Nexora Corp servers.
You are the security analyst on call. Work through six locations, talk to six
characters, solve cybersecurity puzzles and decide how the night ends.

## How to run

```bash
python main.py        # Python 3.8+, no extra libraries needed
```

Inside the game: type the number of your choice. Type `i` for inventory, `s` for status.

---

## Team and responsibilities

| Member | Role | Files | Specific tasks |
|---|---|---|---|
| **Alhassan Y H A Ali** | Core Engine and Interface | `game_core.py`, `main.py` | `Player` class (health, strength, intelligence); `create_character()`; `show_story()`, `get_choice()`, `show_status()`; inventory (`add_to_inventory()`, `use_item()`, `inventory_menu()`); main loop and replay; integrate everyone's code |
| **Muaed Salem Hamad Mubarak Alkarbi** | Story, Locations and Branching | `story.py` | Storyline and flowchart; 6 locations; 6 NPC dialogues (Rita, Marcus, Leo, Sam, Dr. Nova, Shadow); if/elif branching; 6 endings |
| **Abdulrahman Alseraihi** | Challenges and Cybersecurity | `challenges.py` | Combat (`fight_enemy`); maze (`run_maze`); Caesar cipher; phishing test; password-strength test; riddle |

**Shared by all three:** playtesting every path, fixing bugs, comments and README, GitHub upload.

### Timeline suggestion
1. Everyone reads the story flowchart below and agrees on function names.
2. Each member codes their own file (they already work together, see the function list).
3. Members merge on GitHub (each in their own branch, then pull request).
4. Everyone plays all 6 endings and logs bugs. Fix, then final submission.

### How the files connect
```
main.py -> story.py -> challenges.py
              |              |
              +---> game_core.py <---+
```
`story.py` calls challenge functions (for example `fight_enemy()`), and both use
`show_story()`, `get_choice()` and the inventory functions from `game_core.py`.

---

## Story flowchart

```mermaid
flowchart TD
    A([Start: create character]) --> B[Lobby]
    B -->|Help Rita / Marcus| B1{Get Keycard}
    B1 -->|Pass phishing test: Integrity +1| C[Server Room]
    B1 -->|Lie to Marcus: Integrity -1| C
    B -->|optional| BR[Break Room: Leo gives USB, Integrity +1]
    BR --> B
    C --> C1{Mystery USB?}
    C1 -->|Plug in| C2[Malware: -25 HP]
    C1 -->|Give to Sam| C3[Firewall Patch, Integrity +1]
    C2 --> D
    C3 --> D
    C --> D[Fight Rogue Bot] --> E[Network Tunnel maze]
    E --> F[Data Vault: backup panel, Caesar cipher and riddle]
    F -->|Solved| G[Evidence Drive]
    F -->|Failed| H[No evidence]
    G --> R[Rooftop]
    H --> R
    R -->|Fight Shadow with evidence, Integrity 2+| E1([Ending: Guardian])
    R -->|Fight Shadow with evidence, Integrity under 2| E2([Ending: Close Call])
    R -->|Fight Shadow without evidence| E3([Ending: Empty Victory])
    R -->|Pull kill switch| E4([Ending: Lockdown])
    R -->|Join Shadow| E5([Ending: Black Hat])
    R -->|Health reaches 0 anywhere| E6([Ending: Defeat])
```

## Branch summaries
- **Honest hero:** pass phishing test, help Leo, give USB to Sam, beat Shadow with proof -> *Guardian*
- **Cutting corners:** lie to Marcus, still beat Shadow with proof -> *Close Call*
- **Rushed:** skip or fail the vault, beat Shadow -> *Empty Victory*
- **Cautious:** pull the kill switch -> *Lockdown*
- **Dark side:** accept Shadow's offer -> *Black Hat*
- **Too weak:** health hits 0 -> *Defeat*

---

## Requirements checklist (from the assignment)

| Requirement | Where it is |
|---|---|
| Personalized greeting and age | Character creation asks for a birth year and calculates the age reached in 2026. |
| Arithmetic and string indexing | The vault backup panel combines battery output with the third character of its label. |
| Clear beginning, middle, end | Lobby -> Server Room -> Tunnel -> Vault -> Rooftop |
| 5+ locations or events | Lobby, Break Room, Server Room, Network Tunnel, Data Vault, Rooftop (6) |
| Player with 3+ attributes | Health, Strength, Intelligence (`Player` class); chosen by class at start |
| 5+ NPCs | Rita, Marcus, Leo, Sam, Dr. Nova, Shadow (+ VAULT-AI) |
| Meaningful choices, 3+ branches, different endings | `rooftop()` and many earlier choices -> 6 endings |
| Inventory (collect and use) | `add_to_inventory()`, `use_item()`; Keycard, Admin Token, Energy Drink, etc. |
| 2+ challenges (puzzle and obstacle) | Puzzles: riddle, Caesar cipher, phishing, password. Obstacles: combat, maze |
| Cybersecurity elements | Phishing, strong passwords, Caesar cipher, unknown USB malware, social engineering (lying to the guard) |
| Intuitive interface | Numbered menus, health bars, `i` / `s` shortcuts |
| Comments and clear variable names | Docstrings and comments on every function |

---

## Upload to GitHub (step by step)

1. Create a **new repository** on github.com (for example `breach-at-nexora`) and add the other two members as collaborators (Settings -> Collaborators).
2. Clone it: `git clone <repo-url>` and copy these files in.
3. Upload:
```bash
git add .
git commit -m "Add text adventure game"
git push origin main
```
4. Each member should push at least one commit of their own file so contributions are visible:
```bash
git checkout -b my-part
git add story.py
git commit -m "Add story and branches"
git push origin my-part
```
5. Submit the repo link exactly as your syllabus asks. Check file names and format requirements there, since they are worth 10% of the grade.
