"""Sign up and log in (UC1, UC2)."""


from storage import save_data
from utils import read_text


def find_user(data, username):
    """Return the account with this username, or None. Case-sensitive."""
    for user in data["users"]:
        if user["username"] == username:
            return user
    return None


def sign_up(data):
    """UC1 Sign Up (R1, R2). Create a new account with the role user."""
    while True:
        username = read_text("Username: ", "Username cannot be empty")
        if find_user(data, username) is None:
            break
        print("Username already taken")
    password = read_text("Password: ", "Password cannot be empty")

    data["users"].append({"username": username, "password": password, "role": "user"})
    save_data(data)
    print("Account created. Please log in.")


def log_in(data):
    """UC2 Log In (R4, R5). Ask until the credentials match, return the account."""
    while True:
        username = input("Username: ").strip()
        password = input("Password: ").strip()
        if not username:
            print("Username cannot be empty")
            continue
        if not password:
            print("Password cannot be empty")
            continue
        user = find_user(data, username)
        if user is None or user["password"] != password:
            print("Invalid username or password")
            continue
        return user