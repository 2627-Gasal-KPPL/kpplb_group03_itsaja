"""Input helpers shared by all features (R15).

Every helper asks again until the answer is valid, so a wrong answer
shows a message and never crashes the app.
"""

import re

# Only plain digits, with an optional minus sign. This rejects "3.5",
# "1_000", "+5" and non-ASCII digits.
_INT_PATTERN = re.compile(r"-?[0-9]+")

# Numbers longer than this are treated as invalid. It keeps prices,
# stocks and totals small enough to print and save safely.
_MAX_DIGITS = 15


def parse_int(text):
    """Return text as an int, or None if it is not a usable whole number."""
    text = text.strip()
    if not _INT_PATTERN.fullmatch(text):
        return None
    if len(text.lstrip("-")) > _MAX_DIGITS:
        return None
    return int(text)


def read_text(prompt, error):
    """Ask until the answer is not empty. Return the trimmed answer."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print(error)


def read_int(prompt, error, minimum=None):
    """Ask until the answer is a whole number, and at least `minimum` if given."""
    while True:
        number = parse_int(input(prompt))
        if number is not None and (minimum is None or number >= minimum):
            return number
        print(error)