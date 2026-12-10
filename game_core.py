"""
game_core.py - Core engine for "Breach at Nexora"
Owner: Member 1 (Core Engine & User Interface)

This module holds everything the other files depend on:
  * the Player class (name, role, health, strength, intelligence, inventory)
  * display helpers  : show_story(), show_status(), show_ending()
  * input helper     : get_choice()
  * inventory system : add_to_inventory(), use_item(), inventory_menu()
  * character creation: create_character()
"""

import textwrap

LINE_WIDTH = 66
DIVIDER = "=" * LINE_WIDTH
ENERGY_DRINK_HEAL = 30

# Description of every item that exists in the game (shown in the inventory)
ITEM_DESCRIPTIONS = {
    "Energy Drink": "Restores 30 health when used.",
    "Keycard": "Opens the Server Room door.",
    "Mystery USB": "An unlabeled USB drive found in the car park. Suspicious...",
    "Decryption Note": "Sam's note: 'Vault codes use the Caesar cipher, shift of 3.'",
    "Firewall Patch": "Reduces the damage you take in the final fight.",
    "Admin Token": "Opens the Data Vault door.",
    "Evidence Drive": "Logs that prove who attacked Nexora.",
}

# Character classes the player can choose from: (health, strength, intelligence)
CHARACTER_CLASSES = {
    1: ("Defender", 120, 8, 4),   # tough, hits hard, weaker with puzzles
    2: ("Analyst", 90, 4, 9),     # fragile, but great with puzzles and hacking
    3: ("Engineer", 100, 6, 7),   # balanced
}


class Player:
    """Stores every piece of information about the player's character."""

    def __init__(self, name, role, health, strength, intelligence):
        self.name = name
        self.role = role
        self.max_health = health
        self.health = health
        self.strength = strength
        self.intelligence = intelligence
        self.inventory = []        # list of item names
        self.integrity = 0         # moral score: honest choices raise it, lies lower it
        self.location = "Unknown"  # name of the current location
        self.flags = {}            # story switches, e.g. {"met_sam": True}

    def is_alive(self):
        return self.health > 0

    def heal(self, amount):
        """Restore health but never go above the maximum."""
        self.health = min(self.max_health, self.health + amount)

    def take_damage(self, amount):
        """Lower health but never go below zero."""
        self.health = max(0, self.health - amount)


# ----------------------------------------------------------------------
# Display helpers
# ----------------------------------------------------------------------
def show_story(text):
    """Print a piece of story text, wrapped neatly to the screen width."""
    print()
    for paragraph in text.strip().split("\n"):
        print(textwrap.fill(paragraph, LINE_WIDTH) if paragraph.strip() else "")


def health_bar(current, maximum, length=20):
    """Return a text health bar such as [##########----------] 50/100."""
    filled = int(length * current / maximum) if maximum else 0
    return "[" + "#" * filled + "-" * (length - filled) + f"] {current}/{maximum}"


def show_status(player):
    """Display the player's attributes, location and inventory."""
    print("\n" + DIVIDER)
    print(f" {player.name} the {player.role}   |   Location: {player.location}")
    print(f" Health      : {health_bar(player.health, player.max_health)}")
    print(f" Strength    : {player.strength}")
    print(f" Intelligence: {player.intelligence}")
    items = ", ".join(player.inventory) if player.inventory else "(empty)"
    print(f" Inventory   : {items}")
    print(DIVIDER)


def show_ending(title, text, player):
    """Print the final ending screen."""
    print("\n" + DIVIDER)
    print(f"  ENDING: {title}")
    print(DIVIDER)
    show_story(text)
    show_status(player)


# ----------------------------------------------------------------------
# Input helper
# ----------------------------------------------------------------------
def get_choice(options, player=None, prompt="Your choice: "):
    """
    Show a numbered list of options and keep asking until the player types a
    valid number. Returns the chosen number (1-based).
    If a player is passed in, 'i' opens the inventory and 's' shows status.
    """
    print()
    for number, option_text in enumerate(options, start=1):
        print(f"  {number}. {option_text}")
    if player is not None:
        print("  (type 'i' for inventory, 's' for status)")

    while True:
        raw_answer = input(prompt).strip().lower()
        if player is not None and raw_answer == "i":
            inventory_menu(player)
        elif player is not None and raw_answer == "s":
            show_status(player)
        elif raw_answer.isdigit() and 1 <= int(raw_answer) <= len(options):
            return int(raw_answer)
        else:
            print(f"Please enter a number from 1 to {len(options)}.")


# ----------------------------------------------------------------------
# Inventory system
# ----------------------------------------------------------------------
def add_to_inventory(player, item):
    """Add an item to the player's inventory."""
    player.inventory.append(item)
    print(f"\n[+] You obtained: {item}")


def use_item(player, item):
    """
    Use an item. Returns True if it worked, False if the player doesn't own it.
    Energy Drinks heal; key items (Keycard, Admin Token) are consumed when
    they open a door.
    """
    if item not in player.inventory:
        print(f"\nYou don't have a {item}.")
        return False

    player.inventory.remove(item)
    if item == "Energy Drink":
        player.heal(ENERGY_DRINK_HEAL)
        print(f"\nYou drink the Energy Drink and recover health. "
              f"({player.health}/{player.max_health})")
    elif item == "Keycard":
        print("\nYou swipe the Keycard. The lock clicks open!")
    elif item == "Admin Token":
        print("\nThe Admin Token glows green. The vault door slides open!")
    return True


def inventory_menu(player):
    """Show every item with its description and let the player drink an Energy Drink."""
    print("\n--- INVENTORY ---")
    if not player.inventory:
        print("Your inventory is empty.")
        return
    for item in player.inventory:
        print(f" * {item}: {ITEM_DESCRIPTIONS.get(item, 'No description.')}")
    if "Energy Drink" in player.inventory and player.health < player.max_health:
        answer = input("Drink an Energy Drink now? (y/n): ").strip().lower()
        if answer == "y":
            use_item(player, "Energy Drink")


# ----------------------------------------------------------------------
# Character creation
# ----------------------------------------------------------------------
def create_character():
    """Ask the player for a name and a class, then return a Player object."""
    print(DIVIDER)
    print("   BREACH AT NEXORA  -  A Cybersecurity Text Adventure")
    print(DIVIDER)

    player_name = ""
    while not player_name:
        player_name = input("\nEnter your character's name: ").strip()
        if not player_name:
            print("A name can't be empty.")

    game_year = 2026
    while True:
        try:
            birth_year = int(input("Character birth year (1900-2026): "))
        except ValueError:
            print("Please enter a whole year.")
            continue
        if 1900 <= birth_year <= game_year:
            break
        print("Please enter a year in the displayed range.")
    show_story(f"Welcome, {player_name}! You turn {game_year - birth_year} in {game_year}.")

    show_story("Choose your specialty. It decides your starting attributes:")
    class_labels = [
        f"{label} - Health {hp}, Strength {strength}, Intelligence {intel}"
        for label, hp, strength, intel in CHARACTER_CLASSES.values()
    ]
    choice = get_choice(class_labels)
    role, health, strength, intelligence = CHARACTER_CLASSES[choice]
    return Player(player_name, role, health, strength, intelligence)
