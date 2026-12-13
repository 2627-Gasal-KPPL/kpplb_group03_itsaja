"""Load and save data.json, and create the first-run data (R3, R16)."""

import json
import os
from pathlib import Path

DATA_FILE = Path(__file__).resolve().with_name("data.json")

# Superadmin account created on the first run (R3).
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


class DataFileError(Exception):
    """Raised when data.json exists but cannot be used."""


def create_default_data():
    return {
        "users": [
            {"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD, "role": "admin"}
        ],
        "items": [],
    }


def _is_valid(data):
    if not isinstance(data, dict):
        return False
    users = data.get("users")
    items = data.get("items")
    if not isinstance(users, list) or not isinstance(items, list):
        return False
    for user in users:
        if not isinstance(user, dict):
            return False
        if not isinstance(user.get("username"), str):
            return False
        if not isinstance(user.get("password"), str):
            return False
        if user.get("role") not in ("admin", "user"):
            return False
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            return False
        for key in ("price", "stock"):
            value = item.get(key)
            if type(value) is not int or value < 0:
                return False
    return True


def save_data(data):
    """Write data.json (R16). Return True on success.

    The data is written to a temporary file first, so a failure in the
    middle of saving cannot damage the existing data.json.
    """
    temp_file = DATA_FILE.with_name(DATA_FILE.name + ".tmp")
    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
        os.replace(temp_file, DATA_FILE)
    except OSError:
        print("Could not save data file")
        return False
    return True


def load_data():
    """Read data.json (R16). On the first run, create it with the admin (R3).

    Raises DataFileError if the file exists but is damaged. The file is
    never overwritten in that case.
    """
    if not DATA_FILE.exists():
        data = create_default_data()
        save_data(data)
        return data
    try:
        with open(DATA_FILE, encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError, RecursionError) as error:
        raise DataFileError from error
    if not _is_valid(data):
        raise DataFileError
    return data