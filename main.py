"""
main.py - Entry point for "Breach at Nexora"
Run with:  python main.py

Owner: Member 1 (Core Engine) - connects game_core, story and challenges.
"""

from game_core import create_character, get_choice, show_status
from story import play_story


def main():
    """Create a character, play the story, and offer a replay."""
    while True:
        player = create_character()
        show_status(player)
        play_story(player)

        if get_choice(["Play again", "Quit"]) == 2:
            print("\nThanks for playing Breach at Nexora!")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nGame closed. Goodbye!")
