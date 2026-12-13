# itssaja
 
A simple shopping app for the terminal, made for ITS students.
A **user** signs up, logs in, views items, and buys items. The **admin**
logs in and manages the items in the store.
 
## Members
- Yudith Rabbani (NRP: 5025251100)
- Dafa Dega (NRP: 5025251195)
 
## How to Run
Needs Python 3.10 or newer. No other package is needed.
 
```
python src/main.py
```
 
On the first run the app creates `src/data.json`. All accounts and items
are saved there and loaded again every time the app starts.
 
## Admin Account
The admin account is created automatically on the first run. There is no
admin sign up.
 
| Username | Password |
|----------|----------|
| `admin` | `admin123` |
 
## Commands
Commands are not case-sensitive.
 
| Command | Who | What it does |
|----------|-------------|------------------------------------------|
| `signup` | Guest | Create a user account |
| `login` | Guest | Log in |
| `list` | User, Admin | Show all items |
| `buy` | User | Buy an item (asks item number, quantity) |
| `add` | Admin | Add an item (asks name, price, stock) |
| `delete` | Admin | Delete an item (asks item number) |
| `exit` | All | Save and close the app |
 
`Ctrl+C` also saves the data and closes the app.
 
## Example
 
Admin adds items:
 
```
> login
Username: admin
Password: admin123
Welcome, admin
Commands: list, add, delete, exit
> add
Item name: Indomie Goreng
Price: 3500
Stock: 40
Item Indomie Goreng added
> list
No  Name            Price  Stock
1   Indomie Goreng   3500     40
> exit
Bye!
```
 
User buys an item:
 
```
> login
Username: budi
Password: budi123
Welcome, budi
Commands: list, buy, exit
> buy
Item number: 1
Quantity: 2
Bought 2 x Indomie Goreng. Total: 7000
> buy
Item number: abc
Please enter a number
Item number: 1
Quantity: 99
Not enough stock
```
 
## Project Documents
| Step | File |
|------|------|
| Plan | `docs/01_plan.md` |
| Requirements | `docs/02_requirements.md` |
| Use Case | `docs/03_use_case/use_cases.md` |
| Design | `docs/04_design.md` |
| Testing | `docs/05_testing.md` |
 
## Notes
- `data.json` is not committed to GitHub because it holds passwords.
  Passwords are stored as plain text in this version.
- If the app shows `Data file is damaged`, fix or delete `src/data.json`.
  The app never overwrites a damaged file by itself.