"""
Dynamic E-Commerce Cart
-----------------------
A beginner-friendly console-based shopping cart application written in Python 3.14
Subject: Python for Machine Learning (Semester 3 AIML Mini-Project)
Features:
1. Uses Python standard library only.
2. Uses functions, loops, lists, and dictionaries.
3. Stores money as integer paise to avoid floating-point errors.
4. Separates cart calculations from console input/output.
5. Saves checkout receipts as text files in a "receipts" folder.
"""
from datetime import datetime
from pathlib import Path
import uuid

# =============================================================================
# CONFIGURATION AND DATA
# =============================================================================

# Demonstration tax rate only; this is not a statement of legal GST.
DEMO_TAX_RATE = 5
# Prices are stored in paise (100 paise = 1 rupee).
PRODUCTS = {
    "P101": {"name": "Ruled Notebook", "price_paise": 6000},         # Rs. 60.00
    "P102": {"name": "Gel Ballpoint Pen", "price_paise": 1000},      # Rs. 10.00
    "P103": {"name": "Permanent Marker", "price_paise": 2500},       # Rs. 25.00
    "P104": {"name": "Sticky Notes Pad", "price_paise": 4500},       # Rs. 45.00
    "P105": {"name": "Stainless Steel Ruler", "price_paise": 3000},  # Rs. 30.00
    "P106": {"name": "Desk Stapler", "price_paise": 12000},          # Rs. 120.00
    "P107": {"name": "Pencil Sharpener Pack", "price_paise": 1500},  # Rs. 15.00
    "P108": {"name": "Correction Tape", "price_paise": 5500},       # Rs. 55.00
    "P109": {"name": "Highlighter Set", "price_paise": 8500},       # Rs. 85.00
    "P110": {"name": "USB Flash Drive 32GB", "price_paise": 35000},  # Rs. 350.00
}
# =============================================================================
# UTILITY AND FORMATTING FUNCTIONS
# =============================================================================

def format_money(paise: int) -> str:
    """Format integer paise as a currency string, for example 'Rs. 60.00'."""
    if isinstance(paise, bool) or not isinstance(paise, int):
        raise TypeError("Paise value must be an integer.")
    sign = "-" if paise < 0 else ""
    paise = abs(paise)
    rupees = paise // 100
    remaining_paise = paise % 100
    return f"{sign}Rs. {rupees}.{remaining_paise:02d}"

def normalize_product_id(raw_id: str) -> str:
    """Trim whitespace and convert a product ID to uppercase."""
    if not isinstance(raw_id, str):
        return ""
    return raw_id.strip().upper()

def find_cart_item(cart: list[dict], product_id: str):
    """Return the cart entry for a product, or None if it is not present."""
    target_id = normalize_product_id(product_id)
    for item in cart:
        if item.get("product_id") == target_id:
            return item
    return None
# =============================================================================
# CORE BUSINESS LOGIC
# =============================================================================

def calculate_totals(
    cart: list[dict],
    products: dict,
    tax_rate: int = DEMO_TAX_RATE
) -> dict:
    """
    Calculate line totals, subtotal, demonstration tax, and grand total.
    Tax is rounded half-up to the nearest paisa using integer arithmetic.
    """
    if isinstance(tax_rate, bool) or not isinstance(tax_rate, int) or tax_rate < 0:
        raise ValueError("Tax rate must be a non-negative whole number.")
    items = []
    subtotal_paise = 0
    for entry in cart:
        product_id = entry.get("product_id", "")
        quantity = entry.get("quantity", 0)
        product = products.get(product_id)
        if product is None:
            # Skip cart entries whose product is no longer in the catalogue.
            continue
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError(f"Invalid quantity for product {product_id}.")
        unit_price = product["price_paise"]
        line_total = unit_price * quantity
        subtotal_paise += line_total
        items.append({
            "product_id": product_id,
            "name": product["name"],
            "unit_price_paise": unit_price,
            "quantity": quantity,
            "line_total_paise": line_total,
        })
    # Example: 5% tax = (subtotal * 5) / 100, rounded half-up.
    tax_paise = (subtotal_paise * tax_rate + 50) // 100
    grand_total_paise = subtotal_paise + tax_paise
    return {
        "items": items,
        "subtotal_paise": subtotal_paise,
        "tax_rate": tax_rate,
        "tax_paise": tax_paise,
        "grand_total_paise": grand_total_paise,
    }

def add_item(cart: list[dict], products: dict, product_id: str, quantity: int) -> None:
    """Add a product to the cart or increase its existing quantity."""
    normalized_id = normalize_product_id(product_id)
    if normalized_id not in products:
        raise ValueError(f"Product ID '{product_id}' was not found in the catalogue.")
    if (
        isinstance(quantity, bool)
        or not isinstance(quantity, int)
        or quantity <= 0
    ):
        raise ValueError("Quantity must be a positive whole number.")
    existing_item = find_cart_item(cart, normalized_id)
    if existing_item is not None:
        existing_item["quantity"] += quantity
    else:
        cart.append({
            "product_id": normalized_id,
            "quantity": quantity,
        })

def update_quantity(cart: list[dict], product_id: str, new_quantity: int) -> None:
    """Set the quantity of an existing cart item to a positive integer."""
    if (
        isinstance(new_quantity, bool)
        or not isinstance(new_quantity, int)
        or new_quantity <= 0
    ):
        raise ValueError(
            "Quantity must be a positive whole number. "
            "To remove an item, choose option 5 (Remove Item)."
        )
    normalized_id = normalize_product_id(product_id)
    existing_item = find_cart_item(cart, normalized_id)
    if existing_item is None:
        raise ValueError(f"Product '{normalized_id}' is not in your cart.")
    existing_item["quantity"] = new_quantity

def remove_item(cart: list[dict], product_id: str) -> None:
    """Remove an entire product entry from the shopping cart."""
    normalized_id = normalize_product_id(product_id)
    existing_item = find_cart_item(cart, normalized_id)
    if existing_item is None:
        raise ValueError(f"Product '{normalized_id}' is not in your cart.")
    cart.remove(existing_item)
# =============================================================================
# RECEIPT GENERATION AND FILE SAVING
# =============================================================================

def build_receipt(totals: dict, receipt_id: str, timestamp_str: str) -> str:
    """Build the text content of a checkout receipt."""
    lines = [
        "=" * 65,
        "                     DYNAMIC E-COMMERCE CART",
        "                   STUDENT SIMULATION RECEIPT",
        "=" * 65,
        f"Receipt Identifier : {receipt_id}",
        f"Date and Time      : {timestamp_str}",
        "-" * 65,
        f"{'Item Name':<28}{'Unit Price':>12}{'Qty':>6}{'Line Total':>17}",
        "-" * 65,
    ]
    for item in totals["items"]:
        unit_str = format_money(item["unit_price_paise"])
        line_str = format_money(item["line_total_paise"])
        lines.append(
            f"{item['name']:<28}{unit_str:>12}"
            f"{item['quantity']:>6}{line_str:>17}"
        )
    lines.append("-" * 65)
    lines.append(
        f"{'Subtotal:':<48}"
        f"{format_money(totals['subtotal_paise']):>17}"
    )
    tax_label = f"Demo tax ({totals['tax_rate']}%) [Demonstration setting]:"
    lines.append(
        f"{tax_label:<48}{format_money(totals['tax_paise']):>17}"
    )
    lines.append("=" * 65)
    lines.append(
        f"{'Grand Total:':<48}"
        f"{format_money(totals['grand_total_paise']):>17}"
    )
    lines.extend([
        "=" * 65,
        "SIMULATION NOTICE:",
        "This is an academic simulation for university demonstration.",
        "No real financial payment was charged or processed.",
        "=" * 65,
    ])
    return "\n".join(lines) + "\n"

def save_receipt(
    receipt_text: str,
    receipt_id: str,
    receipts_dir: Path | None = None
) -> Path:
    """Save a receipt in a 'receipts' folder beside this Python file."""
    if receipts_dir is None:
        receipts_dir = Path(__file__).resolve().parent / "receipts"
    else:
        receipts_dir = Path(receipts_dir)
    receipts_dir.mkdir(parents=True, exist_ok=True)
    file_path = receipts_dir / f"{receipt_id}.txt"
    if file_path.exists():
        raise FileExistsError(f"Receipt file '{file_path.name}' already exists.")
    try:
        with file_path.open("w", encoding="utf-8") as file:
            file.write(receipt_text)
    except OSError as error:
        # Remove a partially written file, if one was created.
        if file_path.exists():
            try:
                file_path.unlink()
            except OSError:
                pass
        raise OSError(f"Could not write receipt to disk: {error}") from error
    return file_path
# =============================================================================
# INPUT VALIDATION AND CONSOLE DISPLAY
# =============================================================================

def read_positive_integer(prompt: str) -> int:
    """Keep asking until the user enters a positive whole number."""
    while True:
        raw_value = input(prompt).strip()
        if not raw_value:
            print("[ERROR] Input cannot be empty. Enter a positive whole number.")
            continue
        try:
            value = int(raw_value)
            if value <= 0:
                print("[ERROR] Value must be greater than 0.")
                continue
            return value
        except ValueError:
            print(
                "[ERROR] Invalid number. Enter a whole number "
                "without decimals (e.g. 1, 2, 5)."
            )

def read_yes_no(prompt: str) -> bool:
    """Ask the user for a yes/no response."""
    while True:
        raw_value = input(prompt).strip().lower()
        if raw_value in ("y", "yes"):
            return True
        if raw_value in ("n", "no"):
            return False
        print("[ERROR] Please answer 'y' for Yes or 'n' for No.")

def display_products(products: dict) -> None:
    """Display the product catalogue in an aligned table."""
    print("\n" + "=" * 58)
    print("                    AVAILABLE PRODUCTS")
    print("=" * 58)
    print(f"{'ID':<8}{'Product Name':<32}{'Price':>16}")
    print("-" * 58)
    for product_id, details in products.items():
        price_display = format_money(details["price_paise"])
        print(f"{product_id:<8}{details['name']:<32}{price_display:>16}")
    print("=" * 58)

def view_cart(cart: list[dict], products: dict) -> None:
    """Display cart items and the current bill."""
    if not cart:
        print("\n[INFO] Your shopping cart is empty.")
        return
    totals = calculate_totals(cart, products)
    if not totals["items"]:
        print("\n[INFO] No valid catalogue items are present in the cart.")
        return
    print("\n" + "=" * 70)
    print("                        CURRENT CART ITEMS")
    print("=" * 70)
    print(
        f"{'ID':<8}{'Product Name':<28}"
        f"{'Unit Price':>12}{'Qty':>6}{'Line Total':>14}"
    )
    print("-" * 70)
    for item in totals["items"]:
        unit_str = format_money(item["unit_price_paise"])
        line_str = format_money(item["line_total_paise"])
        print(
            f"{item['product_id']:<8}{item['name']:<28}"
            f"{unit_str:>12}{item['quantity']:>6}{line_str:>14}"
        )
    print("-" * 70)
    print(
        f"{'Subtotal:':<54}"
        f"{format_money(totals['subtotal_paise']):>14}"
    )
    tax_label = f"Demo tax ({totals['tax_rate']}%) [Demonstration setting]:"
    print(f"{tax_label:<54}{format_money(totals['tax_paise']):>14}")
    print("=" * 70)
    print(
        f"{'Grand Total:':<54}"
        f"{format_money(totals['grand_total_paise']):>14}"
    )
    print("=" * 70)

def checkout(
    cart: list[dict],
    products: dict,
    receipts_dir: Path | None = None
) -> bool:
    """
    Review the bill, ask for confirmation, save the receipt, then clear the cart.
    The cart is cleared only after the receipt has been saved successfully.
    """
    if not cart:
        print("\n[ERROR] Cannot checkout: Your cart is empty.")
        return False
    totals = calculate_totals(cart, products)
    if not totals["items"]:
        print("\n[ERROR] Cannot checkout: No valid products are in your cart.")
        return False
    print("\n" + "=" * 70)
    print("                        CHECKOUT REVIEW")
    print("=" * 70)
    view_cart(cart, products)
    print("\n[NOTE] Simulation mode: no actual payment will be processed.")

    confirmed = read_yes_no("\nProceed with checkout and save receipt? (y/n): ")

    if not confirmed:
        print("\n[NOTICE] Checkout cancelled. Cart items remain unchanged.")
        return False

    timestamp = datetime.now()
    timestamp_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
    unique_suffix = uuid.uuid4().hex[:6].upper()
    receipt_id = f"REC_{timestamp.strftime('%Y%m%d_%H%M%S')}_{unique_suffix}"
    receipt_text = build_receipt(totals, receipt_id, timestamp_str)
    try:
        saved_file = save_receipt(receipt_text, receipt_id, receipts_dir)
    except OSError as error:
        print(f"\n[ERROR] Receipt could not be saved: {error}")
        print("[NOTICE] Checkout was not completed. Your cart items are preserved.")
        return False
    cart.clear()

    print("\n" + "=" * 65)
    print("                    CHECKOUT COMPLETE!")
    print("=" * 65)
    print(f"Receipt ID : {receipt_id}")
    print(f"Saved To   : {saved_file}")
    print("Your shopping cart has been cleared. Thank you!")
    print("=" * 65)
    return True
# =============================================================================
# MAIN APPLICATION LOOP
# =============================================================================

def main() -> None:
    """Run the interactive shopping cart application."""
    cart: list[dict] = []
    products = PRODUCTS
    print("=" * 65)
    print("       Dynamic E-Commerce Cart - Student Console System")
    print("=" * 65)
    try:
        while True:
            print("\n-------------------- MAIN MENU --------------------")
            print("1. View Products")
            print("2. Add Item to Cart")
            print("3. View Cart")
            print("4. Update Quantity")
            print("5. Remove Item")
            print("6. Checkout")
            print("7. Exit")
            print("---------------------------------------------------")
            choice = input("Enter your choice (1-7): ").strip()
            if choice == "1":
                display_products(products)
            elif choice == "2":
                display_products(products)
                raw_product_id = input("\nEnter Product ID to add: ")
                normalized_id = normalize_product_id(raw_product_id)
                if normalized_id not in products:
                    print(
                        f"[ERROR] Product ID '{raw_product_id.strip()}' "
                        "does not exist in the catalogue."
                    )
                    continue
                quantity = read_positive_integer(
                    f"Enter quantity for {products[normalized_id]['name']}: "
                )
                try:
                    add_item(cart, products, normalized_id, quantity)
                    print(
                        f"[SUCCESS] Added {quantity} x "
                        f"'{products[normalized_id]['name']}' to cart."
                    )
                except ValueError as error:
                    print(f"[ERROR] {error}")
            elif choice == "3":
                view_cart(cart, products)
            elif choice == "4":
                if not cart:
                    print("\n[INFO] Your cart is empty. Nothing to update.")
                    continue
                view_cart(cart, products)
                raw_product_id = input("\nEnter Product ID to update: ")
                normalized_id = normalize_product_id(raw_product_id)
                if find_cart_item(cart, normalized_id) is None:
                    print(f"[ERROR] Product '{normalized_id}' is not in your cart.")
                    continue
                new_quantity = read_positive_integer(
                    f"Enter new quantity for '{normalized_id}': "
                )
                try:
                    update_quantity(cart, normalized_id, new_quantity)
                    print(
                        f"[SUCCESS] Quantity for '{normalized_id}' "
                        f"updated to {new_quantity}."
                    )
                except ValueError as error:
                    print(f"[ERROR] {error}")
            elif choice == "5":
                if not cart:
                    print("\n[INFO] Your cart is empty. Nothing to remove.")
                    continue
                view_cart(cart, products)
                raw_product_id = input("\nEnter Product ID to remove: ")
                try:
                    remove_item(cart, raw_product_id)
                    print(
                        f"[SUCCESS] Product "
                        f"'{normalize_product_id(raw_product_id)}' "
                        "has been removed from your cart."
                    )
                except ValueError as error:
                    print(f"[ERROR] {error}")

            elif choice == "6":
                checkout(cart, products)
            elif choice == "7":
                if cart:
                    print("\n[WARNING] You have active items in your shopping cart.")
                    print(
                        "Cart data is stored only in memory and will be "
                        "discarded when you exit."
                    )
                    confirm_exit = read_yes_no(
                        "Are you sure you want to discard your cart and exit? (y/n): "
                    )
                    if not confirm_exit:
                        print("[INFO] Returning to menu. Cart preserved.")
                        continue
                print("\nThank you for using Dynamic E-Commerce Cart. Goodbye!")
                break
            else:
                print("[ERROR] Invalid choice. Please enter a number from 1 to 7.")
    except (KeyboardInterrupt, EOFError):
        print("\n\nSession terminated by user. Goodbye!")

if __name__ == "__main__":
    main()
