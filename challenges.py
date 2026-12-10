"""
challenges.py - Puzzles, obstacles and cybersecurity challenges
Owner: Member 3 (Challenges & Cybersecurity)

Challenges in this file
  OBSTACLES : fight_enemy()  (turn-based combat),  run_maze()  (network tunnel)
  PUZZLES   : ask_text_puzzle() / riddle, cipher_challenge() (Caesar cipher)
  CYBER     : phishing_challenge(), password_challenge(), cipher_challenge()
"""

import random

from game_core import DIVIDER, get_choice, health_bar, show_story, use_item


# ----------------------------------------------------------------------
# OBSTACLE 1: turn-based combat
# ----------------------------------------------------------------------
def fight_enemy(player, enemy_name, enemy_health, enemy_damage_range,
                damage_reduction=0):
    """
    Fight an enemy until one side reaches 0 health.
    Returns True if the player wins, False if the player is defeated.
    damage_reduction lowers every hit the player takes (Firewall Patch).
    """
    enemy_max_health = enemy_health
    hack_used = False
    print("\n" + DIVIDER)
    print(f"  COMBAT: {player.name} vs {enemy_name}")
    print(DIVIDER)

    while enemy_health > 0 and player.is_alive():
        print(f"\n{enemy_name:<14}{health_bar(enemy_health, enemy_max_health)}")
        print(f"{player.name:<14}{health_bar(player.health, player.max_health)}")
        choice = get_choice([
            "Attack (damage depends on Strength)",
            "Defend (take half damage this turn)",
            "Drink an Energy Drink",
            "Hack its code (uses Intelligence, once per fight)",
        ], player)

        defending = False
        if choice == 1:
            damage = random.randint(player.strength, player.strength + 8)
            if random.random() < 0.15:          # 15% critical hit chance
                damage *= 2
                print("CRITICAL HIT!")
            enemy_health -= damage
            print(f"You strike {enemy_name} for {damage} damage.")
        elif choice == 2:
            defending = True
            print("You brace yourself behind a firewall of your own.")
        elif choice == 3:
            if not use_item(player, "Energy Drink"):
                continue                         # no drink: turn is not wasted
        elif choice == 4:
            if hack_used:
                print("You already used your hack this fight.")
                continue
            hack_used = True
            hack_chance = min(0.9, 0.4 + 0.05 * player.intelligence)
            if random.random() < hack_chance:
                damage = player.intelligence * 2 + random.randint(0, 5)
                enemy_health -= damage
                print(f"Your exploit works! {enemy_name} takes {damage} damage.")
            else:
                print("The exploit fails and the enemy shrugs it off.")

        # Enemy's turn (only if it is still standing)
        if enemy_health > 0:
            damage = random.randint(*enemy_damage_range) - damage_reduction
            damage = max(1, damage)
            if defending:
                damage //= 2
            player.take_damage(damage)
            print(f"{enemy_name} hits you for {damage} damage.")

    if player.is_alive():
        print(f"\n{enemy_name} is defeated!")
        return True
    return False


# ----------------------------------------------------------------------
# OBSTACLE 2: the network tunnel maze
# ----------------------------------------------------------------------
# S = start, E = exit, # = wall, T = hidden trap, . = open corridor
MAZE_LAYOUT = [
    "S.###",
    "#.#T#",
    "..T..",
    ".###.",
    "....E",
]


def print_maze(grid, player_row, player_col, reveal_traps):
    """Draw the maze. Traps are only visible to high-Intelligence players."""
    print()
    for row_index, row in enumerate(grid):
        line = ""
        for col_index, cell in enumerate(row):
            if (row_index, col_index) == (player_row, player_col):
                line += "@ "
            elif cell == "T" and not reveal_traps:
                line += ". "
            else:
                line += cell + " "
        print("   " + line)
    print("   @ = you   # = wall   E = exit" + ("   T = trap" if reveal_traps else ""))


def run_maze(player):
    """
    Let the player walk through the maze with w/a/s/d.
    Traps cost health. Returns True when the exit is reached, False if the
    player runs out of health.
    """
    grid = [list(row) for row in MAZE_LAYOUT]
    row, col = 0, 0
    moves = 0
    reveal_traps = player.intelligence >= 7
    if reveal_traps:
        print("\nYour sharp eyes spot the trap tiles ahead.")

    while grid[row][col] != "E":
        print_maze(grid, row, col, reveal_traps)
        move = input("Move (w=up, s=down, a=left, d=right): ").strip().lower()
        directions = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}
        if move not in directions:
            print("Use w, a, s or d.")
            continue

        new_row = row + directions[move][0]
        new_col = col + directions[move][1]
        inside_maze = 0 <= new_row < len(grid) and 0 <= new_col < len(grid[0])
        if not inside_maze or grid[new_row][new_col] == "#":
            print("A solid firewall blocks that way.")
            continue

        row, col = new_row, new_col
        moves += 1
        if grid[row][col] == "T":
            trap_damage = max(5, 20 - 2 * player.intelligence)
            player.take_damage(trap_damage)
            grid[row][col] = "."                # the trap only fires once
            print(f"ZAP! A security trap shocks you for {trap_damage} damage.")
            if not player.is_alive():
                return False

    print(f"\nYou reached the exit in {moves} moves!")
    return True


# ----------------------------------------------------------------------
# PUZZLE helper: free-text answers (riddles, ciphers)
# ----------------------------------------------------------------------
def ask_text_puzzle(question, accepted_answers, hint, attempts=3):
    """
    Ask a typed question. The hint appears after the first wrong answer.
    Returns True if solved, False if all attempts are used.
    """
    show_story(question)
    for attempt in range(1, attempts + 1):
        answer = input("Your answer: ").strip().lower()
        if answer in accepted_answers:
            print("Correct!")
            return True
        remaining = attempts - attempt
        print(f"Wrong. {remaining} attempt(s) left.")
        if attempt == 1 and remaining > 0:
            print(f"Hint: {hint}")
    return False


def backup_panel_challenge():
    """Combine battery output with the third character of the vault label."""
    panel_code = "H7K4"
    expected = f"{3 * 4}{panel_code[2]}"
    return ask_text_puzzle(
        f"Backup panel {panel_code}: three batteries supply four units each. "
        "Enter their total followed by the third character of the panel label.",
        [expected.lower()], "Multiply first, then count letters and digits from the left."
    )


def riddle_challenge():
    """Classic riddle guarded by the vault AI."""
    return ask_text_puzzle(
        "VAULT-AI: 'I have keys but open no locks. I have space but no room. "
        "You can enter, but you can never go outside. What am I?'",
        ["keyboard", "a keyboard", "the keyboard"],
        "You are probably touching one right now.",
    )


# ----------------------------------------------------------------------
# CYBERSECURITY PUZZLE 1: Caesar cipher
# ----------------------------------------------------------------------
def caesar_shift(text, shift):
    """Shift every letter of text by 'shift' places (negative shifts decode)."""
    result = ""
    for character in text:
        if character.isalpha():
            base = ord("A") if character.isupper() else ord("a")
            result += chr((ord(character) - base + shift) % 26 + base)
        else:
            result += character
    return result


def cipher_challenge(player):
    """The vault password is scrambled with a Caesar cipher (shift of 3)."""
    secret_word = "FIREWALL"
    scrambled = caesar_shift(secret_word, 3)
    hint = "Move every letter 3 places BACK in the alphabet (D becomes A)."
    if "Decryption Note" in player.inventory or player.intelligence >= 7:
        print(f"\n(Sam's note reminds you: {hint})")
    return ask_text_puzzle(
        f"The vault screen shows a scrambled password: {scrambled}\n"
        "Type the decoded password:",
        [secret_word.lower()],
        hint,
    )


# ----------------------------------------------------------------------
# CYBERSECURITY PUZZLE 2: spot the phishing email
# ----------------------------------------------------------------------
def phishing_challenge(player):
    """
    Show three emails; exactly one is a phishing attempt.
    Returns True if the player picks the phishing email.
    """
    emails = [
        ("it-support@nexora-corp.com", "Team meeting moved to 3 PM",
         "Hi all, the weekly meeting is now at 3 PM in Room B.", False),
        ("security@nexora-c0rp-login.net", "URGENT!!! Account deleted in 1 hour",
         "Click http://nexora-verify.biz and type your password NOW or lose access!", True),
        ("hr@nexora-corp.com", "Updated holiday calendar",
         "Please find the new holiday calendar on the intranet.", False),
    ]
    random.shuffle(emails)

    show_story("The reception computer runs a security-awareness test. "
               "One of these three emails is a PHISHING attempt. Which one?")
    labels = [f"From: {sender} | Subject: {subject}\n     \"{body}\""
              for sender, subject, body, _ in emails]
    choice = get_choice(labels, player)

    if emails[choice - 1][3]:
        print("\nCorrect! Red flags: fake look-alike domain, urgency, "
              "and a link asking for your password.")
        return True
    print("\nWrong! That one was safe. The real phishing email had a "
          "look-alike domain, panic wording and a password link.")
    return False


# ----------------------------------------------------------------------
# CYBERSECURITY PUZZLE 3: choose the strongest password
# ----------------------------------------------------------------------
def password_challenge(player):
    """Sam asks which new admin password is the strongest. Returns True if right."""
    passwords = [
        ("admin123", False),
        ("Nexora2024", False),
        ("correct-Horse-Battery-9!Staple", True),
        ("qwerty", False),
    ]
    random.shuffle(passwords)
    show_story("Sam: 'Quick, help me pick a new admin password. "
               "Which of these is the STRONGEST?'")
    choice = get_choice([password for password, _ in passwords], player)

    if passwords[choice - 1][1]:
        print("\nSam: 'Yes! Long, unique and mixed characters beat short, "
              "guessable words every time.'")
        return True
    print("\nSam winces: 'That one is easy to guess. Length and "
          "unpredictability make a strong password.'")
    return False
