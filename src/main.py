import sys

from auth import log_in, sign_up
from items import add_item, buy_item, delete_item, show_items
from storage import DataFileError, load_data, save_data

PROMPT = "> "

GUEST_MENU = "Commands: signup, login, exit"
MENUS = {
    "user": "Commands: list, buy, exit",
    "admin": "Commands: list, add, delete, exit",
}

# Features that need a logged-in account (R13).
FEATURES = {
    "list": show_items,
    "buy": buy_item,
    "add": add_item,
    "delete": delete_item,
}

# Features that only one role may use: command -> (role, message) (R14).
ROLE_RULES = {
    "buy": ("user", "Only users can buy items"),
    "add": ("admin", "Only admin can add items"),
    "delete": ("admin", "Only admin can delete items"),
}


def handle_command(data, session, line):
    """Check login and role, then run the matching feature.

    Return False when the app should close (`exit`), otherwise True.
    """
    # Commands are not case-sensitive and extra spaces are ignored.
    command = " ".join(line.split()).lower()
    user = session["user"]

    if command == "exit":  # UC7, R6
        return False

    if command in ("signup", "login"):
        if user is not None:
            print("You are already logged in")
        elif command == "signup":
            sign_up(data)
        else:
            session["user"] = log_in(data)
            print(f"Welcome, {session['user']['username']}")
            print(MENUS[session["user"]["role"]])
    elif command in FEATURES:
        if user is None:  # R13
            print("Please log in first")
        elif command in ROLE_RULES and user["role"] != ROLE_RULES[command][0]:  # R14
            print(ROLE_RULES[command][1])
        else:
            FEATURES[command](data)
    else:
        print("Unknown command")
    return True


def main():
    """Load data, run the command loop, then save and say goodbye (UC7)."""
    try:
        data = load_data()
    except DataFileError:
        print("Data file is damaged")
        return 1

    session = {"user": None}
    print("itssaja - a simple shopping app")
    print(GUEST_MENU)

    try:
        running = True
        while running:
            running = handle_command(data, session, input(PROMPT))
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or end of input: leave the same way as `exit`.
        print()

    save_data(data)
    print("Bye!")
    return 0


if __name__ == "__main__":
    sys.exit(main())