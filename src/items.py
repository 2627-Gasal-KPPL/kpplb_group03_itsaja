"""View, buy, add and delete items (UC3, UC4, UC5, UC6)."""

from storage import save_data
from utils import read_int, read_text


def _ask_item_index(items):
    """Ask for an item number until it exists. Return its index in `items`."""
    while True:
        number = read_int("Item number: ", "Please enter a number")
        if 1 <= number <= len(items):
            return number - 1
        print("Item not found")


def show_items(data):
    """UC3 View Items (R7). Print a table of all items."""
    items = data["items"]
    if not items:
        print("No items available")
        return

    no_width = max(len("No"), len(str(len(items))))
    name_width = max([len("Name")] + [len(item["name"]) for item in items])
    price_width = max([len("Price")] + [len(str(item["price"])) for item in items])
    stock_width = max([len("Stock")] + [len(str(item["stock"])) for item in items])

    print(
        f"{'No':<{no_width}}  {'Name':<{name_width}}  "
        f"{'Price':>{price_width}}  {'Stock':>{stock_width}}"
    )
    for number, item in enumerate(items, start=1):
        print(
            f"{number:<{no_width}}  {item['name']:<{name_width}}  "
            f"{item['price']:>{price_width}}  {item['stock']:>{stock_width}}"
        )


def buy_item(data):
    """UC4 Buy Item (R8, R9, R10). Ask item and quantity, then reduce the stock."""
    items = data["items"]
    if not items:
        print("No items available")
        return

    item = items[_ask_item_index(items)]
    quantity = read_int("Quantity: ", "Please enter a valid quantity", minimum=1)
    if quantity > item["stock"]:
        print("Not enough stock")
        return

    item["stock"] -= quantity
    save_data(data)
    print(f"Bought {quantity} x {item['name']}. Total: {item['price'] * quantity}")


def add_item(data):
    """UC5 Add Item (R11). Ask name, price and stock, then save the item."""
    name = read_text("Item name: ", "Name cannot be empty")
    price = read_int("Price: ", "Please enter a valid price", minimum=0)
    stock = read_int("Stock: ", "Please enter a valid stock", minimum=0)

    data["items"].append({"name": name, "price": price, "stock": stock})
    save_data(data)
    print(f"Item {name} added")


def delete_item(data):
    """UC6 Delete Item (R12). Ask the item number, then remove the item."""
    items = data["items"]
    if not items:
        print("No items available")
        return

    item = items.pop(_ask_item_index(items))
    save_data(data)
    print(f"Item {item['name']} deleted")