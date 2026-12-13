"""Black-box tests for itssaja. Test IDs (T1-T43) match docs/05_testing.md.

Each test runs the real app (`python src/main.py`), types input through
stdin, and checks the printed output and the saved data. The code is never
imported, except for T41, which simulates Ctrl+C.

Every test works on a temporary copy of `src/`, so your own
`src/data.json` is never read or changed.

Run from the repository root:

    python -m unittest discover -s tests -v
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent / "src"

# Test data F1 (same as in docs/05_testing.md). F0 means no data.json.
F1 = {
    "users": [
        {"username": "admin", "password": "admin123", "role": "admin"},
        {"username": "budi", "password": "budi123", "role": "user"},
    ],
    "items": [
        {"name": "Indomie Goreng", "price": 3500, "stock": 40},
        {"name": "Teh Botol", "price": 5000, "stock": 0},
        {"name": "Aqua 600ml", "price": 3000, "stock": 10},
    ],
}

ADMIN = ["login", "admin", "admin123"]
BUDI = ["login", "budi", "budi123"]

# Used by T41. It replaces input() so that, after the given lines, the user
# "presses Ctrl+C" (input() raises KeyboardInterrupt, as in a real terminal).
CTRL_C_RUNNER = """
import builtins, sys
sys.path.insert(0, {src!r})
lines = iter({lines!r})
def fake_input(prompt=""):
    try:
        return next(lines)
    except StopIteration:
        raise KeyboardInterrupt
builtins.input = fake_input
import main
sys.exit(main.main())
"""


class AppTestCase(unittest.TestCase):
    """Helpers: a fresh copy of the app, F0/F1 data, and output checks."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.app = Path(folder.name)
        shutil.copytree(
            SRC_DIR,
            self.app / "src",
            ignore=shutil.ignore_patterns("__pycache__", "data.json*"),
        )
        self.main_py = self.app / "src" / "main.py"
        self.data_file = self.app / "src" / "data.json"

    # ---- setup and running
    def use_f1(self):
        self.data_file.write_text(json.dumps(F1), encoding="utf-8")

    def data(self):
        return json.loads(self.data_file.read_text(encoding="utf-8"))

    def run_app(self, lines):
        """Run the app with these input lines, then `exit`. Return the output."""
        text = "\n".join(list(lines) + ["exit"]) + "\n"
        result = subprocess.run(
            [sys.executable, str(self.main_py)],
            input=text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr.strip(), "", "the app must not print errors")
        return result.stdout

    # ---- checks
    def assertInOrder(self, output, messages):
        """Every message appears in the output, in this order."""
        position = 0
        for message in messages:
            found = output.find(message, position)
            self.assertNotEqual(found, -1, f"{message!r} not found in order:\n{output}")
            position = found + len(message)

    def assertRow(self, output, number, name, price, stock):
        """The item table has a row with these values."""
        pattern = rf"^{number}\s+{re.escape(name)}\s+{price}\s+{stock}$"
        self.assertRegex(output, re.compile(pattern, re.MULTILINE))

    def stock_of(self, name):
        return next(i["stock"] for i in self.data()["items"] if i["name"] == name)

    def item_names(self):
        return [i["name"] for i in self.data()["items"]]


class AppTests(AppTestCase):
    # ================= Log In and First Run =================
    def test_T01_first_run_creates_admin(self):
        """T1 R3: first run creates data.json and the admin can log in."""
        out = self.run_app(ADMIN)
        self.assertInOrder(out, ["Welcome, admin", "Commands: list, add, delete, exit"])
        admins = [u for u in self.data()["users"] if u["username"] == "admin"]
        self.assertEqual([u["role"] for u in admins], ["admin"])
        self.assertEqual(self.data()["items"], [])

    def test_T02_user_login(self):
        """T2 R4: a registered user can log in."""
        self.use_f1()
        out = self.run_app(BUDI)
        self.assertInOrder(out, ["Welcome, budi", "Commands: list, buy, exit"])

    def test_T03_wrong_password(self):
        """T3 R5: wrong password shows an error and asks again."""
        self.use_f1()
        out = self.run_app(["login", "budi", "salah", "budi", "budi123"])
        self.assertInOrder(out, ["Invalid username or password", "Welcome, budi"])

    def test_T04_unknown_username(self):
        """T4 R5: unknown username shows an error and asks again."""
        self.use_f1()
        out = self.run_app(["login", "nobody", "abc", "budi", "budi123"])
        self.assertInOrder(out, ["Invalid username or password", "Welcome, budi"])

    def test_T05_login_empty_fields(self):
        """T5 R15: empty username and empty password show errors."""
        self.use_f1()
        out = self.run_app(["login", "", "x", "budi", "", "budi", "budi123"])
        self.assertInOrder(
            out,
            ["Username cannot be empty", "Password cannot be empty", "Welcome, budi"],
        )

    # ================= Sign Up =================
    def test_T06_sign_up(self):
        """T6 R1: sign up creates a user account that can log in."""
        self.use_f1()
        out = self.run_app(["signup", "siti", "siti123", "login", "siti", "siti123"])
        self.assertInOrder(
            out,
            ["Account created. Please log in.", "Welcome, siti", "Commands: list, buy, exit"],
        )
        siti = [u for u in self.data()["users"] if u["username"] == "siti"]
        self.assertEqual([u["role"] for u in siti], ["user"])

    def test_T07_username_taken(self):
        """T7 R2: a taken username is refused and asked again."""
        self.use_f1()
        out = self.run_app(["signup", "budi", "siti", "pw"])
        self.assertInOrder(out, ["Username already taken", "Account created. Please log in."])
        usernames = [u["username"] for u in self.data()["users"]]
        self.assertEqual(usernames.count("budi"), 1)
        self.assertIn("siti", usernames)

    def test_T08_admin_username_taken(self):
        """T8 R2: the admin username cannot be registered."""
        self.use_f1()
        out = self.run_app(["signup", "admin", "siti", "pw"])
        self.assertInOrder(out, ["Username already taken", "Account created. Please log in."])
        usernames = [u["username"] for u in self.data()["users"]]
        self.assertEqual(usernames.count("admin"), 1)

    def test_T09_signup_empty_fields(self):
        """T9 R15: empty username and empty password show errors."""
        self.use_f1()
        out = self.run_app(["signup", "", "siti", "", "pw"])
        self.assertInOrder(
            out,
            [
                "Username cannot be empty",
                "Password cannot be empty",
                "Account created. Please log in.",
            ],
        )

    # ================= Exit =================
    def test_T10_exit(self):
        """T10 R6: exit says Bye! and the app closes."""
        self.use_f1()
        out = self.run_app([])
        self.assertIn("Bye!", out)

    # ================= View Items =================
    def test_T11_list_items(self):
        """T11 R7: the table shows number, name, price, and stock."""
        self.use_f1()
        out = self.run_app(BUDI + ["list"])
        self.assertRegex(out, r"No\s+Name\s+Price\s+Stock")
        self.assertRow(out, 1, "Indomie Goreng", 3500, 40)
        self.assertRow(out, 2, "Teh Botol", 5000, 0)
        self.assertRow(out, 3, "Aqua 600ml", 3000, 10)

    def test_T12_list_no_items(self):
        """T12 R7: an empty store shows No items available."""
        out = self.run_app(ADMIN + ["list"])
        self.assertIn("No items available", out)

    def test_T13_command_case_and_spaces(self):
        """T13 R7: commands are not case-sensitive and extra spaces are ignored."""
        self.use_f1()
        out = self.run_app(BUDI + ["  LIST  "])
        self.assertRow(out, 1, "Indomie Goreng", 3500, 40)

    # ================= Buy Item =================
    def test_T14_buy_item(self):
        """T14 R8, R9: buying shows the total and reduces the stock."""
        self.use_f1()
        out = self.run_app(BUDI + ["buy", "1", "2", "list"])
        self.assertIn("Bought 2 x Indomie Goreng. Total: 7000", out)
        self.assertRow(out, 1, "Indomie Goreng", 3500, 38)
        self.assertEqual(self.stock_of("Indomie Goreng"), 38)

    def test_T15_not_enough_stock(self):
        """T15 R10: quantity above the stock is refused, stock is unchanged."""
        self.use_f1()
        out = self.run_app(BUDI + ["buy", "3", "11"])
        self.assertIn("Not enough stock", out)
        self.assertEqual(self.stock_of("Aqua 600ml"), 10)

    def test_T16_buy_all_stock(self):
        """T16 R10: quantity equal to the stock is allowed."""
        self.use_f1()
        out = self.run_app(BUDI + ["buy", "3", "10"])
        self.assertIn("Bought 10 x Aqua 600ml. Total: 30000", out)
        self.assertEqual(self.stock_of("Aqua 600ml"), 0)

    def test_T17_buy_item_with_zero_stock(self):
        """T17 R10: an item with stock 0 cannot be bought."""
        self.use_f1()
        out = self.run_app(BUDI + ["buy", "2", "1"])
        self.assertIn("Not enough stock", out)
        self.assertEqual(self.stock_of("Teh Botol"), 0)

    def test_T18_buy_item_number_not_a_number(self):
        """T18 R15: a non-number item number is refused and asked again."""
        self.use_f1()
        out = self.run_app(BUDI + ["buy", "abc", "1", "1"])
        self.assertInOrder(
            out, ["Please enter a number", "Bought 1 x Indomie Goreng. Total: 3500"]
        )

    def test_T19_buy_item_not_found(self):
        """T19 R15: an item number out of range shows Item not found."""
        self.use_f1()
        out = self.run_app(BUDI + ["buy", "0", "99", "1", "1"])
        self.assertInOrder(
            out,
            ["Item not found", "Item not found", "Bought 1 x Indomie Goreng. Total: 3500"],
        )

    def test_T20_buy_invalid_quantity(self):
        """T20 R15: quantity 0, -1, and text are refused."""
        self.use_f1()
        out = self.run_app(BUDI + ["buy", "1", "0", "-1", "abc", "1"])
        self.assertEqual(out.count("Please enter a valid quantity"), 3)
        self.assertIn("Bought 1 x Indomie Goreng. Total: 3500", out)

    def test_T21_buy_very_large_quantity(self):
        """T21 R15: a very large quantity is refused."""
        self.use_f1()
        out = self.run_app(BUDI + ["buy", "1", "99999999999999999999", "1"])
        self.assertInOrder(
            out,
            ["Please enter a valid quantity", "Bought 1 x Indomie Goreng. Total: 3500"],
        )

    def test_T22_buy_when_store_is_empty(self):
        """T22 R8: buying in an empty store shows No items available."""
        out = self.run_app(["signup", "budi", "pw", "login", "budi", "pw", "buy"])
        self.assertIn("No items available", out)

    # ================= Add Item =================
    def test_T23_add_item(self):
        """T23 R11: the admin can add an item."""
        self.use_f1()
        out = self.run_app(ADMIN + ["add", "Roti", "5000", "10", "list"])
        self.assertIn("Item Roti added", out)
        self.assertRow(out, 4, "Roti", 5000, 10)
        self.assertEqual(self.data()["items"][-1], {"name": "Roti", "price": 5000, "stock": 10})

    def test_T24_add_item_zero_price_and_stock(self):
        """T24 R11: price 0 and stock 0 are allowed."""
        self.use_f1()
        out = self.run_app(ADMIN + ["add", "Gratis", "0", "0"])
        self.assertIn("Item Gratis added", out)
        self.assertEqual(self.data()["items"][-1], {"name": "Gratis", "price": 0, "stock": 0})

    def test_T25_add_item_empty_name(self):
        """T25 R15: an empty name is refused and asked again."""
        self.use_f1()
        out = self.run_app(ADMIN + ["add", "", "Roti", "5000", "10"])
        self.assertInOrder(out, ["Name cannot be empty", "Item Roti added"])

    def test_T26_add_item_invalid_price(self):
        """T26 R15: price -1, text, and decimals are refused."""
        self.use_f1()
        out = self.run_app(ADMIN + ["add", "Roti", "abc", "-1", "3.5", "5000", "10"])
        self.assertEqual(out.count("Please enter a valid price"), 3)
        self.assertIn("Item Roti added", out)

    def test_T27_add_item_invalid_stock(self):
        """T27 R15: stock -1 and text are refused."""
        self.use_f1()
        out = self.run_app(ADMIN + ["add", "Roti", "5000", "abc", "-1", "10"])
        self.assertEqual(out.count("Please enter a valid stock"), 2)
        self.assertIn("Item Roti added", out)

    # ================= Delete Item =================
    def test_T28_delete_item(self):
        """T28 R12: the admin can delete an item and the numbers shift."""
        self.use_f1()
        out = self.run_app(ADMIN + ["delete", "2", "list"])
        self.assertIn("Item Teh Botol deleted", out)
        self.assertEqual(self.item_names(), ["Indomie Goreng", "Aqua 600ml"])
        self.assertRow(out, 1, "Indomie Goreng", 3500, 40)
        self.assertRow(out, 2, "Aqua 600ml", 3000, 10)

    def test_T29_delete_item_not_found(self):
        """T29 R15: an item number out of range shows Item not found."""
        self.use_f1()
        out = self.run_app(ADMIN + ["delete", "0", "4", "1"])
        self.assertInOrder(
            out, ["Item not found", "Item not found", "Item Indomie Goreng deleted"]
        )

    def test_T30_delete_item_not_a_number(self):
        """T30 R15: a non-number item number is refused and asked again."""
        self.use_f1()
        out = self.run_app(ADMIN + ["delete", "abc", "1"])
        self.assertInOrder(out, ["Please enter a number", "Item Indomie Goreng deleted"])

    def test_T31_delete_when_store_is_empty(self):
        """T31 R12: deleting in an empty store shows No items available."""
        out = self.run_app(ADMIN + ["delete"])
        self.assertIn("No items available", out)

    # ================= Access Rules =================
    def test_T32_guest_needs_login(self):
        """T32 R13: a guest cannot use list, buy, add, or delete."""
        self.use_f1()
        out = self.run_app(["list", "buy", "add", "delete"])
        self.assertEqual(out.count("Please log in first"), 4)

    def test_T33_user_cannot_add_or_delete(self):
        """T33 R14: a user cannot add or delete items."""
        self.use_f1()
        out = self.run_app(BUDI + ["add", "delete"])
        self.assertInOrder(out, ["Only admin can add items", "Only admin can delete items"])
        self.assertEqual(self.data()["items"], F1["items"])

    def test_T34_admin_cannot_buy(self):
        """T34 R14: an admin cannot buy items."""
        self.use_f1()
        out = self.run_app(ADMIN + ["buy"])
        self.assertIn("Only users can buy items", out)

    def test_T35_already_logged_in(self):
        """T35 UC1 E1, UC2 E1: login and signup after logging in are refused."""
        self.use_f1()
        out = self.run_app(BUDI + ["login", "signup"])
        self.assertEqual(out.count("You are already logged in"), 2)

    # ================= Invalid Commands =================
    def test_T36_unknown_command(self):
        """T36 R15: an unknown command shows Unknown command."""
        self.use_f1()
        out = self.run_app(["foo"])
        self.assertIn("Unknown command", out)

    def test_T37_empty_command(self):
        """T37 R15: an empty command shows Unknown command."""
        self.use_f1()
        out = self.run_app([""])
        self.assertIn("Unknown command", out)

    def test_T38_command_with_extra_words(self):
        """T38 R15: a command with extra words is not recognized."""
        self.use_f1()
        out = self.run_app(ADMIN + ["delete 2"])
        self.assertIn("Unknown command", out)
        self.assertEqual(len(self.data()["items"]), 3)

    # ================= Saving and Loading =================
    def test_T39_added_item_is_saved(self):
        """T39 R16: an added item is still there after restarting the app."""
        self.use_f1()
        self.run_app(ADMIN + ["add", "Roti", "5000", "10"])
        out = self.run_app(ADMIN + ["list"])
        self.assertRow(out, 4, "Roti", 5000, 10)

    def test_T40_purchase_is_saved(self):
        """T40 R16: the reduced stock is still there after restarting the app."""
        self.use_f1()
        self.run_app(BUDI + ["buy", "1", "2"])
        out = self.run_app(BUDI + ["list"])
        self.assertRow(out, 1, "Indomie Goreng", 3500, 38)

    def test_T41_ctrl_c_saves_and_closes(self):
        """T41 R16: Ctrl+C (simulated) closes with Bye! and keeps the data."""
        self.use_f1()
        lines = ADMIN + ["add", "Roti", "5000", "10"]
        code = CTRL_C_RUNNER.format(src=str(self.main_py.parent), lines=lines)
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr.strip(), "")
        self.assertIn("Bye!", result.stdout)
        out = self.run_app(ADMIN + ["list"])
        self.assertRow(out, 4, "Roti", 5000, 10)

    def test_T42_damaged_data_file(self):
        """T42 R15, R16: a damaged data file is reported and never overwritten."""
        self.data_file.write_text("{not json", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(self.main_py)],
            input="exit\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertIn("Data file is damaged", result.stdout)
        self.assertEqual(result.stderr.strip(), "")
        self.assertEqual(self.data_file.read_text(encoding="utf-8"), "{not json")

    def run_until_killed(self, lines, last_message):
        """Run the app, kill it right after `last_message`, and never send `exit`.

        This shows what was saved by the changes alone, not by the exit.
        """
        process = subprocess.Popen(
            [sys.executable, "-u", str(self.main_py)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        watchdog = threading.Timer(20, process.kill)  # never hang the test run
        watchdog.start()
        try:
            process.stdin.write("\n".join(lines) + "\n")
            process.stdin.flush()
            # Stdin stays open, so the app waits for more input and never
            # reaches `exit`. Read its output until the change is done.
            for line in process.stdout:
                if last_message in line:
                    break
            else:
                self.fail(f"the app never printed {last_message!r}")
            process.kill()
            process.wait()
        finally:
            watchdog.cancel()
            process.kill()
            for stream in (process.stdin, process.stdout, process.stderr):
                try:
                    stream.close()
                except OSError:
                    pass

    def test_T43_changes_are_saved_immediately(self):
        """T43 R16: data is saved right after each change, even if the app is killed."""
        usernames = lambda: [u["username"] for u in self.data()["users"]]
        scenarios = [
            ("sign up", ["signup", "siti", "pw"], "Account created",
             lambda: "siti" in usernames()),
            ("add", ADMIN + ["add", "Roti", "5000", "10"], "Item Roti added",
             lambda: self.item_names()[-1] == "Roti"),
            ("delete", ADMIN + ["delete", "2"], "Item Teh Botol deleted",
             lambda: self.item_names() == ["Indomie Goreng", "Aqua 600ml"]),
            ("buy", BUDI + ["buy", "1", "2"], "Bought 2 x Indomie Goreng",
             lambda: self.stock_of("Indomie Goreng") == 38),
        ]
        for name, lines, last_message, is_saved in scenarios:
            with self.subTest(name):
                self.use_f1()
                self.run_until_killed(lines, last_message)
                self.assertTrue(is_saved(), f"{name} was not saved before the app was killed")


if __name__ == "__main__":
    unittest.main()