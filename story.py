"""
story.py - Story, locations, NPCs, branching paths and endings
Owner: Member 2 (Story, Locations & Branching Paths)

Locations (6)  : Lobby, Break Room, Server Room, Network Tunnel, Data Vault, Rooftop
NPCs (6)       : Rita, Marcus, Leo, Sam, Dr. Nova, Shadow  (+ VAULT-AI voice)
Endings (6)    : Guardian, Close Call, Empty Victory, Lockdown, Black Hat, Defeat
"""

from challenges import (backup_panel_challenge, cipher_challenge, fight_enemy, password_challenge,
                        phishing_challenge, riddle_challenge, run_maze)
from game_core import (add_to_inventory, get_choice, show_ending, show_story,
                       use_item)


def choose_from_menu(menu, player):
    """Show a list of (label, key) pairs and return the key the player picked."""
    choice = get_choice([label for label, _ in menu], player)
    return menu[choice - 1][1]


# ======================================================================
# LOCATION 1: Lobby
# ======================================================================
def talk_to_rita(player):
    show_story(
        "Rita, the night receptionist, looks up from her coffee.\n"
        "Rita: 'Thank goodness you're here. Shadow hit our servers an hour ago. "
        "The Server Room is locked and you need a Keycard. Try the reception "
        "computer, it can issue temporary cards if you pass the security test. "
        "Here, take this, you'll need your strength.'")
    add_to_inventory(player, "Energy Drink")


def talk_to_marcus(player):
    if "Keycard" in player.inventory:
        show_story("Marcus nods at the Keycard in your hand. 'Go get that hacker.'")
        return
    show_story("Marcus, the guard, folds his arms. He has a spare Keycard on his belt.")
    choice = get_choice([
        "Ask honestly: 'I'm the analyst on call. May I borrow the card?'",
        "Lie: 'Dr. Nova personally ordered you to give me that card.'",
        "Walk away",
    ], player)

    if choice == 1:
        show_story("Marcus: 'Rules are rules. Pass the security test on the "
                   "reception computer and the system will issue you a card.'")
    elif choice == 2:
        show_story("Marcus hesitates, then hands over the card. 'Fine. But if "
                   "Dr. Nova says otherwise, this is on you.'")
        add_to_inventory(player, "Keycard")
        player.integrity -= 1
        print("(Integrity -1: you lied to get what you wanted.)")


def use_reception_computer(player):
    """Phishing test. Returns True when the player has passed it."""
    if phishing_challenge(player):
        show_story("The system prints a temporary Keycard.")
        add_to_inventory(player, "Keycard")
        player.integrity += 1
        print("(Integrity +1: you earned it the right way.)")
        return True
    player.take_damage(15)
    show_story("A fake pop-up infects the PC and you take a 15 damage jolt "
               f"of static. Health: {player.health}/{player.max_health}. "
               "The test resets in a moment, so you may try again.")
    return False


def break_room(player):
    """LOCATION 2 (optional): Leo the intern and the vending machine."""
    player.location = "Break Room"
    show_story(
        "The break room hums with vending machines. Leo, a nervous intern, "
        "is hunched over a laptop that won't boot.")
    helped_leo = False
    took_drink = False
    while True:
        menu = [("Help Leo fix his laptop", "leo")] if not helped_leo else []
        if not took_drink:
            menu.append(("Grab a free drink from the vending machine", "drink"))
        menu.append(("Return to the lobby", "leave"))
        action = choose_from_menu(menu, player)

        if action == "leo":
            helped_leo = True
            player.integrity += 1
            show_story(
                "You reboot his laptop in safe mode. Leo is thrilled.\n"
                "Leo: 'You saved me! I found this USB stick in the car park, "
                "maybe it's important? Take it. Oh, and the vault uses a Caesar "
                "cipher, I overheard Sam say so.'")
            add_to_inventory(player, "Mystery USB")
            print("(Integrity +1: you helped a coworker.)")
        elif action == "drink":
            took_drink = True
            add_to_inventory(player, "Energy Drink")
        else:
            return


def lobby(player):
    """LOCATION 1: the hub where the player finds the Keycard."""
    player.location = "Nexora Lobby"
    show_story(
        "The glass doors of the Nexora tower close behind you. It is 2 AM. "
        "Warning lights flicker across the marble lobby. A hacker known only "
        "as SHADOW has broken into the company servers and you have until "
        "dawn to stop them.")
    talked_to_rita = False
    passed_test = False
    visited_break_room = False

    while True:
        menu = []
        if not talked_to_rita:
            menu.append(("Talk to Rita, the receptionist", "rita"))
        menu.append(("Talk to Marcus, the security guard", "marcus"))
        if not passed_test and "Keycard" not in player.inventory:
            menu.append(("Use the reception computer", "computer"))
        if not visited_break_room:
            menu.append(("Visit the break room", "break"))
        menu.append(("Take the stairs down to the Server Room", "stairs"))
        action = choose_from_menu(menu, player)

        if action == "rita":
            talked_to_rita = True
            talk_to_rita(player)
        elif action == "marcus":
            talk_to_marcus(player)
        elif action == "computer":
            passed_test = use_reception_computer(player)
            if not player.is_alive():
                return
        elif action == "break":
            visited_break_room = True
            break_room(player)
            player.location = "Nexora Lobby"
        elif action == "stairs":
            if use_item(player, "Keycard"):
                return
            show_story("The Server Room door is locked. You need a Keycard.")


# ======================================================================
# LOCATION 3: Server Room
# ======================================================================
def handle_mystery_usb(player):
    """Branch: what do you do with the unknown USB drive?"""
    choice = get_choice([
        "Plug it into the terminal to see what's on it",
        "Hand it to Sam to scan safely",
        "Keep it in your pocket",
    ], player)

    if choice == 1:
        player.inventory.remove("Mystery USB")
        player.take_damage(25)
        show_story("The USB was loaded with malware! The terminal screams and "
                   f"shocks you for 25 damage. Health: {player.health}/{player.max_health}.\n"
                   "Sam: 'Never plug in a USB you found on the ground!'")
    elif choice == 2:
        player.inventory.remove("Mystery USB")
        player.integrity += 1
        show_story("Sam scans it in a sandbox. 'Malware, a trap set by Shadow. "
                   "Smart move bringing it to me. Take this Firewall Patch I "
                   "made from its code.'")
        add_to_inventory(player, "Firewall Patch")
        print("(Integrity +1: you made the safe, honest choice.)")


def server_room(player):
    """Sam the sysadmin, a terminal, and the Rogue Bot guarding the tunnel."""
    player.location = "Server Room"
    show_story(
        "Rows of blinking servers fill the cold room. Sam, the sysadmin, "
        "is sweating at a terminal.\n"
        "Sam: 'Shadow locked me out and woke the security bot. It's guarding "
        "the tunnel to the Data Vault.'")
    talked_to_sam = False
    read_logs = False

    while True:
        menu = []
        if not talked_to_sam:
            menu.append(("Talk to Sam", "sam"))
        if not read_logs:
            menu.append(("Read the terminal logs", "logs"))
        if "Mystery USB" in player.inventory:
            menu.append(("Deal with the Mystery USB", "usb"))
        menu.append(("Open the tunnel door (face the Rogue Bot)", "tunnel"))
        action = choose_from_menu(menu, player)

        if action == "sam":
            talked_to_sam = True
            if password_challenge(player):
                add_to_inventory(player, "Energy Drink")
            show_story("Sam scribbles on a sticky note: 'Vault codes use the "
                       "Caesar cipher, shift of 3.' He hands it to you.")
            add_to_inventory(player, "Decryption Note")
        elif action == "logs":
            read_logs = True
            show_story("The logs show Shadow stole an Admin Token and "
                       "uploaded it to the Data Vault. Their last message "
                       "came from the rooftop control room.")
        elif action == "usb":
            handle_mystery_usb(player)
            if not player.is_alive():
                return
        elif action == "tunnel":
            if "Decryption Note" not in player.inventory:
                show_story("Sam stops you. 'Wait, take this, you'll need it.'")
                add_to_inventory(player, "Decryption Note")
            reduction = 3 if "Firewall Patch" in player.inventory else 0
            if fight_enemy(player, "Rogue Bot", 45, (5, 10), reduction):
                show_story("The Rogue Bot collapses in a shower of sparks. "
                           "The tunnel door is open.")
            return


# ======================================================================
# LOCATION 4: Network Tunnel
# ======================================================================
def network_tunnel(player):
    player.location = "Network Tunnel"
    show_story(
        "You enter a narrow tunnel of glowing cables. The floor is a maze of "
        "firewalls. Somewhere inside lies an Admin Token. Careful: the "
        "tunnel is rigged with security traps.")
    if run_maze(player):
        show_story("At the end of the tunnel an Admin Token rests on a pedestal.")
        add_to_inventory(player, "Admin Token")


# ======================================================================
# LOCATION 5: Data Vault
# ======================================================================
def data_vault(player):
    player.location = "Data Vault"
    show_story("A heavy door blocks the Data Vault.")
    use_item(player, "Admin Token")
    show_story("Inside, a calm digital voice greets you. It is VAULT-AI, "
               "the guardian of Nexora's data.")

    if not backup_panel_challenge():
        show_story("The backup panel stays dark. You leave without the evidence.")
        return

    if not cipher_challenge(player):
        player.take_damage(20)
        show_story("VAULT-AI: 'Access denied.' An alarm blasts you for 20 "
                   f"damage. Health: {player.health}/{player.max_health}. "
                   "You leave empty-handed.")
        return

    show_story("VAULT-AI: 'Password accepted. One last test.'")
    if riddle_challenge():
        show_story("VAULT-AI: 'You may take the proof.'")
        add_to_inventory(player, "Evidence Drive")
    else:
        player.take_damage(15)
        show_story("VAULT-AI: 'Incorrect.' The vault seals and zaps you for "
                   f"15 damage. Health: {player.health}/{player.max_health}.")


# ======================================================================
# LOCATION 6: Rooftop and the three main branches
# ======================================================================
def rooftop(player):
    """
    Final location. Returns the name of the ending that was reached.
    Branches: confront Shadow / join Shadow / pull the kill switch.
    """
    player.location = "Rooftop Control Room"
    show_story(
        "Wind howls across the rooftop. Dr. Nova, the Chief Security Officer, "
        "waits beside a red emergency kill switch. Across the room a hooded "
        "figure types calmly: SHADOW.")
    nova_helped = False
    shadow_health = 60

    while True:
        menu = []
        if not nova_helped:
            menu.append(("Talk to Dr. Nova", "nova"))
        menu.extend([
            ("Confront Shadow and fight", "fight"),
            ("Accept Shadow's offer to join them", "join"),
            ("Pull the emergency kill switch", "switch"),
        ])
        action = choose_from_menu(menu, player)

        if action == "nova":
            nova_helped = True
            if player.integrity >= 1:
                shadow_health -= 15
                show_story("Dr. Nova: 'I've watched you work. You've earned my "
                           "trust. I'll distract Shadow while you strike.'\n"
                           "(Shadow starts the fight 15 health weaker.)")
            else:
                show_story("Dr. Nova eyes you coldly. 'I don't know if I can "
                           "trust you. Prove yourself.'")
            add_to_inventory(player, "Energy Drink")

        elif action == "fight":
            if "Evidence Drive" in player.inventory:
                show_story("You hold up the Evidence Drive. Shadow freezes. "
                           "'Where did you get that?' Their hands shake.")
                shadow_health -= 10
            reduction = 3 if "Firewall Patch" in player.inventory else 0
            if not fight_enemy(player, "Shadow", shadow_health, (7, 13), reduction):
                return "Defeat"
            if "Evidence Drive" not in player.inventory:
                return "Empty Victory"
            return "Guardian" if player.integrity >= 2 else "Close Call"

        elif action == "join":
            return "Black Hat"

        elif action == "switch":
            return "Lockdown"


# ======================================================================
# Endings
# ======================================================================
ENDINGS = {
    "Guardian": (
        "You beat Shadow and expose the whole scheme with solid proof. "
        "Dr. Nova promotes you on the spot. Because you stayed honest, the "
        "whole team trusts you. You are the Guardian of Nexora. THE BEST ENDING!"),
    "Close Call": (
        "Shadow is caught and the proof is safe, but a few lies along the way "
        "make your coworkers wary. Nexora survives, and so does your career, "
        "barely. Next time, try the honest route."),
    "Empty Victory": (
        "You defeat Shadow, but without the Evidence Drive nobody believes "
        "the story. Shadow's lawyers walk them free and you are blamed for "
        "the damage. Maybe the vault held the answer..."),
    "Lockdown": (
        "You slam the kill switch. Every server goes dark and Shadow is "
        "locked out, but so is the whole company for a week. No one is "
        "caught. A safe, if unsatisfying, ending."),
    "Black Hat": (
        "You take Shadow's offer. Together you drain Nexora's accounts and "
        "vanish into the dark web. You're rich, but forever hunted. "
        "THE VILLAIN ENDING."),
    "Defeat": (
        "Your vision fades as your health hits zero. Shadow finishes the "
        "job and the breach spreads across the world. GAME OVER."),
}


def play_story(player):
    """Run all locations in order and show the ending that was reached."""
    stages = [lobby, server_room, network_tunnel, data_vault]
    for stage in stages:
        stage(player)
        if not player.is_alive():
            return finish(player, "Defeat")
    return finish(player, rooftop(player))


def finish(player, ending_name):
    show_ending(ending_name.upper(), ENDINGS[ending_name], player)
    return ending_name
