# Testing: itssaja

## Test Method
We use **black-box testing**. We type input in the terminal and compare
the output with the expected result, without looking at the code. The
test cases come from the requirements (R1-R16) and from the alternative
flows and exceptions in the use cases. We use three techniques:

- **Equivalence partitioning:** valid input, empty input, not a number,
  and a number out of range.
- **Boundary values:** quantity equal to the stock, quantity 0 and -1,
  price 0.
- **Error guessing:** a very large number, a command with extra words,
  and a damaged data file.

## Test Environment
- Python version: 3.13.18
- Operating system: Windows
- Run with: `python src/main.py`

## Test Data
Before each test, reset `src/data.json` to the data in the **Data**
column. After each test, close the app with `exit` (it is not repeated
in the Input column). *(empty)* means pressing Enter without typing.

- **F0:** no `src/data.json` (first run, only the admin account, no items)
- **F1:** copy this JSON into `src/data.json`:

```json
{
  "users": [
    {"username": "admin", "password": "admin123", "role": "admin"},
    {"username": "budi", "password": "budi123", "role": "user"}
  ],
  "items": [
    {"name": "Indomie Goreng", "price": 3500, "stock": 40},
    {"name": "Teh Botol", "price": 5000, "stock": 0},
    {"name": "Aqua 600ml", "price": 3000, "stock": 10}
  ]
}
```

## Test Cases (Run 1)

### Log In and First Run
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T1 | R3 | F0 | `login`, `admin`, `admin123` | `src/data.json` is created. `Welcome, admin` and `Commands: list, add, delete, exit` | | |
| T2 | R4 | F1 | `login`, `budi`, `budi123` | `Welcome, budi` and `Commands: list, buy, exit` | | |
| T3 | R5 | F1 | `login`, `budi`, `salah`, `budi`, `budi123` | `Invalid username or password`, asks again; the second try logs in | | |
| T4 | R5 | F1 | `login`, `nobody`, `abc`, `budi`, `budi123` | `Invalid username or password`, asks again; the second try logs in | | |
| T5 | R15 | F1 | `login`, *(empty)*, `x`, `budi`, *(empty)*, `budi`, `budi123` | `Username cannot be empty`, then `Password cannot be empty`, then logs in | | |

### Sign Up
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T6 | R1 | F1 | `signup`, `siti`, `siti123`, `login`, `siti`, `siti123` | `Account created. Please log in.`, then `Welcome, siti` | | |
| T7 | R2 | F1 | `signup`, `budi`, `siti`, `pw` | `Username already taken`, asks the username again; `siti` is accepted | | |
| T8 | R2 | F1 | `signup`, `admin`, `siti`, `pw` | `Username already taken` (the admin username cannot be registered) | | |
| T9 | R15 | F1 | `signup`, *(empty)*, `siti`, *(empty)*, `pw` | `Username cannot be empty`, `Password cannot be empty`, then `Account created. Please log in.` | | |

### Exit
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T10 | R6 | F1 | `exit` | `Bye!` and the app closes (back to the shell) | | |

### View Items
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T11 | R7 | F1 | `login`, `budi`, `budi123`, `list` | A table of 3 items with number, name, price, stock: Indomie Goreng 3500 40, Teh Botol 5000 0, Aqua 600ml 3000 10 | | |
| T12 | R7 | F0 | `login`, `admin`, `admin123`, `list` | `No items available` | | |
| T13 | R7 | F1 | `login`, `budi`, `budi123`, then `LIST` typed with spaces before and after | The item table is shown (not case-sensitive, extra spaces ignored) | | |

### Buy Item
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T14 | R8, R9 | F1 | `login`, `budi`, `budi123`, `buy`, `1`, `2`, `list` | `Bought 2 x Indomie Goreng. Total: 7000`; `list` shows stock 38 | | |
| T15 | R10 | F1 | `login`, `budi`, `budi123`, `buy`, `3`, `11` | `Not enough stock`; the stock of Aqua 600ml stays 10 | | |
| T16 | R10 | F1 | `login`, `budi`, `budi123`, `buy`, `3`, `10` | `Bought 10 x Aqua 600ml. Total: 30000`; the stock becomes 0 | | |
| T17 | R10 | F1 | `login`, `budi`, `budi123`, `buy`, `2`, `1` | `Not enough stock` (Teh Botol has stock 0) | | |
| T18 | R15 | F1 | `login`, `budi`, `budi123`, `buy`, `abc`, `1`, `1` | `Please enter a number`, asks again; then `Bought 1 x Indomie Goreng. Total: 3500` | | |
| T19 | R15 | F1 | `login`, `budi`, `budi123`, `buy`, `0`, `99`, `1`, `1` | `Item not found` twice, asks again; then `Bought 1 x Indomie Goreng. Total: 3500` | | |
| T20 | R15 | F1 | `login`, `budi`, `budi123`, `buy`, `1`, `0`, `-1`, `abc`, `1` | `Please enter a valid quantity` three times; then `Bought 1 x Indomie Goreng. Total: 3500` | | |
| T21 | R15 | F1 | `login`, `budi`, `budi123`, `buy`, `1`, `99999999999999999999`, `1` | `Please enter a valid quantity` (very large number); then `Bought 1 x Indomie Goreng. Total: 3500` | | |
| T22 | R8 | F0 | `signup`, `budi`, `pw`, `login`, `budi`, `pw`, `buy` | `No items available` | | |

### Add Item
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T23 | R11 | F1 | `login`, `admin`, `admin123`, `add`, `Roti`, `5000`, `10`, `list` | `Item Roti added`; `list` shows item 4: Roti 5000 10 | | |
| T24 | R11 | F1 | `login`, `admin`, `admin123`, `add`, `Gratis`, `0`, `0` | `Item Gratis added` (price 0 and stock 0 are allowed) | | |
| T25 | R15 | F1 | `login`, `admin`, `admin123`, `add`, *(empty)*, `Roti`, `5000`, `10` | `Name cannot be empty`, asks again; then `Item Roti added` | | |
| T26 | R15 | F1 | `login`, `admin`, `admin123`, `add`, `Roti`, `abc`, `-1`, `3.5`, `5000`, `10` | `Please enter a valid price` three times; then `Item Roti added` | | |
| T27 | R15 | F1 | `login`, `admin`, `admin123`, `add`, `Roti`, `5000`, `abc`, `-1`, `10` | `Please enter a valid stock` twice; then `Item Roti added` | | |

### Delete Item
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T28 | R12 | F1 | `login`, `admin`, `admin123`, `delete`, `2`, `list` | `Item Teh Botol deleted`; `list` shows 2 items: 1 Indomie Goreng, 2 Aqua 600ml | | |
| T29 | R15 | F1 | `login`, `admin`, `admin123`, `delete`, `0`, `4`, `1` | `Item not found` twice, asks again; then `Item Indomie Goreng deleted` | | |
| T30 | R15 | F1 | `login`, `admin`, `admin123`, `delete`, `abc`, `1` | `Please enter a number`, asks again; then `Item Indomie Goreng deleted` | | |
| T31 | R12 | F0 | `login`, `admin`, `admin123`, `delete` | `No items available` | | |

### Access Rules
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T32 | R13 | F1 | `list`, `buy`, `add`, `delete` | `Please log in first` four times | | |
| T33 | R14 | F1 | `login`, `budi`, `budi123`, `add`, `delete` | `Only admin can add items`, then `Only admin can delete items`; no data changes | | |
| T34 | R14 | F1 | `login`, `admin`, `admin123`, `buy` | `Only users can buy items` | | |
| T35 | UC1 E1, UC2 E1 | F1 | `login`, `budi`, `budi123`, `login`, `signup` | `You are already logged in` twice | | |

### Invalid Commands
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T36 | R15 | F1 | `foo` | `Unknown command`; the app keeps running | | |
| T37 | R15 | F1 | *(empty)* | `Unknown command`; the app keeps running | | |
| T38 | R15 | F1 | `login`, `admin`, `admin123`, `delete 2` | `Unknown command` (a command with extra words is not recognized) | | |

### Saving and Loading
| ID | Req | Data | Input | Expected | Actual | Result |
|----|-----|------|-------|----------|--------|--------|
| T39 | R16 | F1 | Run 1: `login`, `admin`, `admin123`, `add`, `Roti`, `5000`, `10`, `exit`. Run 2 (do not reset the data): `login`, `admin`, `admin123`, `list` | Run 2: `list` shows Roti as item 4 | | |
| T40 | R16 | F1 | Run 1: `login`, `budi`, `budi123`, `buy`, `1`, `2`, `exit`. Run 2 (do not reset): `login`, `budi`, `budi123`, `list` | Run 2: the stock of Indomie Goreng is 38 | | |
| T41 | R16 | F1 | Run 1: `login`, `admin`, `admin123`, `add`, `Roti`, `5000`, `10`, then press `Ctrl+C`. Run 2 (do not reset): `login`, `admin`, `admin123`, `list` | Run 1: `Bye!` with no error text. Run 2: Roti is in the list | | |
| T42 | R15, R16 | custom | Put `{not json` in `src/data.json`, then run the app | `Data file is damaged`, the app closes, and the file content is unchanged | | |
| T43 | R16 | F1 | Run 1: `login`, `admin`, `admin123`, `add`, `Roti`, `5000`, `10`, then close the terminal window with the X button (do not type `exit`, do not press Ctrl+C). Run 2 (do not reset): `login`, `admin`, `admin123`, `list` | Run 2: Roti is item 4 (data is saved right after each change) | | |

## Requirement Coverage
| Req | Tests | Req | Tests |
|-----|-------|-----|-------|
| R1 | T6 | R9 | T14 |
| R2 | T7, T8 | R10 | T15, T16, T17 |
| R3 | T1 | R11 | T23, T24 |
| R4 | T2 | R12 | T28, T31 |
| R5 | T3, T4 | R13 | T32 |
| R6 | T10 | R14 | T33, T34 |
| R7 | T11, T12, T13 | R15 | T5, T9, T18-T21, T25-T27, T29, T30, T36-T38, T42 |
| R8 | T14, T22 | R16 | T39, T40, T41, T42, T43 |

## Summary
43 test cases (T1-T43) cover all requirements R1-R16.
Run 1: 43 pass, 0 fail. No bug was found, so Run 2 is not needed.
Automated tests: `python -m unittest discover -s tests` printed
"Ran 43 tests ... OK" on 13 December 2026.