
#Hanitra RAKOTOARISOA

#TP127260

"""
A small local café wants to automate their order tracking system. They require a program that:
•	Accepts input of various menu items, their prices, and availability status.
•	Allows customers to search for a menu item by name.
•	Allows customers to place an order if the item is available, updating the stock or availability.
•	Allows staff to mark an order as completed, restoring item availability if required.
•	Outputs the current menu with availability and prices at any points.
"""

import os           # allows your program to interact with the Operating System.
from datetime import datetime # provides classes for manipulating dates and times

# Constants
MAX_INVALID_ATTEMPTS = 3
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MENU_FILE = os.path.join(BASE_DIR, "menu.txt")
ORDERS_FILE = os.path.join(BASE_DIR, "orders.txt")
LOG_FILE = os.path.join(BASE_DIR, "cafe_log.txt")

menu = {}
orders = []
log = []


# ===================== LOGGING AND DATA MANAGEMENT =====================

def log_event(event):
    """Log an event with timestamp to file and internal history."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log.append(f"{event} at {timestamp}")
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp}: {event}\n")


def add_menu_item(name, price, quantity):
    """Add a new item to the menu with stock quantity."""
    menu[name] = {"price": price, "quantity": quantity}
    log_event(f"Menu item added: {name} (Qty: {quantity})")


# ===================== MENU DISPLAY AND SEARCH =====================

def show_menu(available_only=False):
    """Display the menu. If available_only=True, show only items with stock > 0."""
    print("\n" + "="*80)
    print(f"{'Item':32} | {'Price':14} | {'Stock':15}")
    print("-" * 80)
    for name, details in menu.items():
        qty = details["quantity"]
        if available_only and qty <= 0:
            continue
        status = f"{qty} in stock" if qty > 0 else "Out of stock"
        print(f"{name:<33}| {details['price']:>2.2f} RM        | {status}")
    print("="*80 + "\n")


def search_menu(query):
    """Search for menu items by name (case-insensitive)."""
    results = [name for name in menu if query.lower() in name.lower()]
    if results:
        print(f"\nSearch results for '{query}':")
        for item in results:
            details = menu[item]
            status = f"{details['quantity']} in stock" if details['quantity'] > 0 else "Out of stock"
            print(f"- {item}: {details['price']:.2f} RM ({status})")
        print()
    else:
        print(f"No items found matching '{query}'.\n")
    return results


# Display current orders with total price calculation
def show_orders():
    """Display current orders with prices and total."""
    if not orders:
        print("\nNo orders have been placed yet.\n")
        return

    total = 0
    print("\n" + "="*50)
    print("Current Orders:")
    print("-" * 50)
    for idx, item in enumerate(orders, 1):
        price = menu.get(item, {}).get("price", 0)
        print(f"{idx}. {item} - {price:.2f} RM")
        total += price
    print("-" * 50)
    print(f"Total: {total:.2f} RM")
    print("="*50 + "\n")


# ===================== CUSTOMER ORDERING =====================

def place_order():
    """Handle customer order placement with validation and stock deduction."""
    invalid_count = 0
    while True:
        order_item = input("Please enter the name of the menu item you would like to order: ").strip()
        if order_item not in menu:
            invalid_count += 1
            if invalid_count >= MAX_INVALID_ATTEMPTS:
                print("Too many invalid attempts. Returning to the main menu.")
                return
            print("Menu item not found. Please enter a valid menu item name.")
            continue

        if menu[order_item]["quantity"] <= 0:
            invalid_count += 1
            if invalid_count >= MAX_INVALID_ATTEMPTS:
                print("Too many invalid attempts. Returning to the main menu.")
                return
            print(f"Sorry, {order_item} is currently out of stock. Please choose another item.")
            continue

        print(f"You have ordered {order_item}.")
        menu[order_item]["quantity"] -= 1
        orders.append(order_item)
        log_event(f"Order placed: {order_item} (Remaining: {menu[order_item]['quantity']})")
        invalid_count = 0

        while True:
            another_item = input("Would you like to order another item? (Y/N): ").strip().upper()
            if another_item in ["Y", "YES"]:
                print("Here is the menu again:")
                show_menu(available_only=True)
                break
            elif another_item in ["N", "NO"]:
                print("Thank you for your order.")
                show_orders()
                return
            else:
                invalid_count += 1
                if invalid_count >= MAX_INVALID_ATTEMPTS:
                    print("Too many invalid attempts. Returning to the main menu.")
                    return
                print("Invalid input. Please enter Y or N.")


# ===================== STAFF ORDER MANAGEMENT =====================

def complete_order():
    """Allow staff to mark an order as completed and add stock back."""
    if not orders:
        print("No orders to complete.")
        return

    show_orders()
    while True:
        try:
            idx = int(input("Enter the order number to complete (0 to cancel): ")) - 1
            if idx == -1:
                return
            if 0 <= idx < len(orders):
                item = orders.pop(idx)
                menu[item]["quantity"] += 1
                log_event(f"Order completed: {item} (Stock restored: {menu[item]['quantity']})")
                print(f"Order for {item} completed. Stock restored to {menu[item]['quantity']}.")
                break
            else:
                print("Invalid order number.")
        except ValueError:
            print("Please enter a valid number.")


# Allow staff to add new menu items with validation
def staff_member_entry():
    """Allow staff to add a new menu item with initial stock quantity."""
    while True:
        name_item = input("Enter the new menu name: ").strip()
        if not name_item:
            print("Menu name cannot be empty. Please try again.")
            continue
        try:
            price_item = float(input("Enter the price item: "))
            if price_item < 0:
                print("Price cannot be negative. Please try again.")
                continue
        except ValueError:
            print("Invalid price. Please enter a valid number.")
            continue

        try:
            quantity_item = int(input("Enter the initial stock quantity: "))
            if quantity_item < 0:
                print("Quantity cannot be negative. Please try again.")
                continue
        except ValueError:
            print("Invalid quantity. Please enter a valid number.")
            continue

        add_menu_item(name_item, price_item, quantity_item)
        print(f"Item '{name_item}' added successfully with {quantity_item} units in stock.")
        break


# Prompt staff to add additional menu items
def enter_new_menu_again():
    invalid_count = 0
    while True:
        reply = input("Would you like to add another menu item again? (Y/N): ").strip().upper()
        if reply in ["Y", "YES"]:
            staff_member_entry()
            print("List of items are now:")
            show_menu()
        elif reply in ["N", "NO"]:
            print("Finished adding menu items.")
            return
        else:
            invalid_count += 1
            if invalid_count >= MAX_INVALID_ATTEMPTS:
                print("Too many invalid inputs. Returning to main menu.")
                return
            print("Invalid input. Please type Y or N.")


# ===================== MAIN USER INTERFACE =====================

def asking_profile():
    while True:
        choice = input("Are you a Customer or a Staff member? (press C for Customer, S for Staff member, or X to exit): ").strip().upper()
        if choice in ["C", "CUSTOMER"]:
            print("Welcome, dear customer!")
            customer_menu()
            break
        elif choice in ["S", "STAFF", "STAFF MEMBER"]:
            print("Welcome, staff member!")
            staff_menu()
            break
        elif choice in ["X", "EXIT"]:
            print("Goodbye!")
            return
        else:
            print("Invalid choice. Please enter C, S, or X.")


# Display staff menu and handle staff operations
def staff_menu():
    """Handle staff interactions: add items, manage orders, view status."""
    while True:
        print("\nStaff Options:")
        print("1. Add a new menu item")
        print("2. View current menu")
        print("3. View current orders")
        print("4. Complete an order")
        print("5. Adjust item stock (restore/restock)")
        print("6. Exit to main menu")
        choice = input("Enter your choice (1-6): ").strip()
        if choice == "1":
            staff_member_entry()
            print("List of items are now:")
            show_menu()
            enter_new_menu_again()
        elif choice == "2":
            show_menu()
        elif choice == "3":
            show_orders()
        elif choice == "4":
            complete_order()
        elif choice == "5":
            adjust_item_stock()
        elif choice == "6":
            print("Thank you, staff member! Goodbye.")
            return
        else:
            print("Invalid choice. Please enter 1-6.")


# Allow staff to manually adjust stock quantities
def adjust_item_stock():
    """Allow staff to manually restore or adjust item stock levels."""
    show_menu()
    while True:
        item_name = input("Enter the item name to adjust stock (or 'cancel' to exit): ").strip()
        if item_name.lower() == "cancel":
            return
        if item_name not in menu:
            print("Item not found. Please try again.")
            continue

        print(f"Current stock for {item_name}: {menu[item_name]['quantity']} units")
        try:
            adjustment = int(input("Enter quantity to add (positive) or remove (negative): "))
            menu[item_name]["quantity"] += adjustment
            if menu[item_name]["quantity"] < 0:
                menu[item_name]["quantity"] = 0
                print("Stock cannot be negative. Set to 0.")
            else:
                print(f"Stock adjusted successfully. New stock: {menu[item_name]['quantity']} units")
                log_event(f"Stock adjusted for {item_name}: +{adjustment} (New total: {menu[item_name]['quantity']})")
            break
        except ValueError:
            print("Invalid input. Please enter a valid number.")


# Display customer menu and handle customer operations
def customer_menu():
    """Handle customer interactions: view menu, search, or order."""
    while True:
        print("\nCustomer Options:")
        print("1. View menu")
        print("2. Search for a menu item")
        print("3. Place an order")
        print("4. Exit to main menu")
        choice = input("Enter your choice (1-4): ").strip()
        if choice == "1":
            show_menu(available_only=True)
        elif choice == "2":
            query = input("Enter search term: ").strip()
            search_menu(query)
        elif choice == "3":
            place_order()
            return
        elif choice == "4":
            return
        else:
            print("Invalid choice. Please enter 1-4.")


# ===================== DATA PERSISTENCE =====================

def save_data():
    """Save menu and orders to text files in format: name:price:quantity."""
    with open(MENU_FILE, "w") as f:
        for name, details in menu.items():
            f.write(f"{name}:{details['price']}:{details['quantity']}\n")
    with open(ORDERS_FILE, "w") as f:
        for item in orders:
            f.write(f"{item}\n")


# Load menu and orders from persistent files
def load_data():
    """Load menu and orders from text files in format: name:price:quantity."""
    menu.clear()
    orders.clear()
    if os.path.exists(MENU_FILE):
        with open(MENU_FILE, "r") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line:
                    continue
                parts = line.split(":")
                if len(parts) != 3:
                    print(f"Skipping malformed menu line: {line}")
                    continue
                name, price, quantity = parts
                try:
                    menu[name] = {"price": float(price), "quantity": int(quantity)}
                except ValueError:
                    print(f"Skipping invalid menu item data: {line}")
    else:
        add_menu_item("Teh Tarik", 3.5, 10)
        add_menu_item("Kopi O", 2.8, 8)
        add_menu_item("Iced Latte", 8.5, 5)
        add_menu_item("Milo Ais", 4.5, 3)

    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r") as f:
            for line in f:
                item = line.strip()
                if item:
                    orders.append(item)


# ===================== PROGRAM ENTRY POINT =====================

def main():
    load_data()
    try:
        asking_profile()
    except KeyboardInterrupt:
        print("\nSession interrupted by user.")
    finally:
        save_data()
        print("Data saved. Goodbye.")


# Run the program
if __name__ == "__main__":
    main()

