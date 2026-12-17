# Dynamic E-Commerce Cart
A console-based shopping cart application written in Python 3 using only the Python standard library. Built as an academic mini-project for the university subject **Python for Machine Learning** (Semester 3, Artificial Intelligence & Machine Learning).

---

## 1. Project Overview & Assignment Alignment
- **Subject**: Python for Machine Learning (Semester 3 AIML)
- **Primary Objective**: Demonstrate mastery of foundational Python data structures—specifically **dictionaries** for fast catalogue lookups and **lists of nested dictionaries** for dynamic session-state management.
- **Scope Notice**: While this project is for an AIML degree curriculum, it intentionally does **not** use machine learning algorithms. The curriculum introduces robust programming patterns and standard data structures prior to applying statistical learning.
- **Architecture**: Lightweight, offline, console-driven, procedural Python code.

---

## 2. Key Features
1. **Product Catalogue Browsing**: Formatted table displaying product IDs, item descriptions, and unit prices.
2. **Dynamic Cart Operations**:
   - Case-insensitive, whitespace-tolerant product ID input.
   - Quantity merging: adding an already selected item increments its quantity without creating duplicate lines.
   - Safe quantity updates and item removals without indexing errors or unsafe list mutations.
3. **Accurate Paise-Based Billing**:
   - Zero floating-point rounding errors (all internal prices and totals are positive integer paise).
   - Clean money formatter (`Rs. X.YY`) using integer division and modulo.
4. **Demonstration Tax Calculation**:
   - Demonstration tax rate (default: 5%).
   - Half-up rounding to the nearest single paisa: `(subtotal * tax_rate + 50) // 100`.
5. **Secure Receipt Generation & Persistence**:
   - Collision-resistant receipt identification based on timestamp and unique hex suffix.
   - Receipts saved in a `receipts/` directory relative to the script location.
   - Safe file handling: carts are only cleared if the receipt write successfully completes; partial files are cleaned up if an error occurs.
6. **Graceful Console Interaction**:
   - Clean exit without Python traceback on `Ctrl+C` or `EOF`.
   - Confirmation prompts before discarding unpurchased items or clearing carts.

---

## 3. Data Structures
The project emphasizes clear separation between catalogue data and user session state:

### Product Catalogue (Dictionary)
Stored in an in-memory dictionary where keys are unique Product IDs (strings) and values are product detail dictionaries. Prices are strictly stored in paise (1 Rupee = 100 paise).

```python
PRODUCTS = {
    "P101": {"name": "Ruled Notebook", "price_paise": 6000},       # Rs. 60.00
    "P102": {"name": "Gel Ballpoint Pen", "price_paise": 1000},     # Rs. 10.00
    "P103": {"name": "Permanent Marker", "price_paise": 2500},      # Rs. 25.00
    "P104": {"name": "Sticky Notes Pad", "price_paise": 4500},      # Rs. 45.00
    "P105": {"name": "Stainless Steel Ruler", "price_paise": 3000}, # Rs. 30.00
    "P106": {"name": "Desk Stapler", "price_paise": 12000},        # Rs. 120.00
    "P107": {"name": "Pencil Sharpener Pack", "price_paise": 1500}, # Rs. 15.00
    "P108": {"name": "Correction Tape", "price_paise": 5500},      # Rs. 55.00
    "P109": {"name": "Highlighter Set", "price_paise": 8500},      # Rs. 85.00
    "P110": {"name": "USB Flash Drive 32GB", "price_paise": 35000} # Rs. 350.00
}
```

### Shopping Cart (List of Dictionaries)
Stored as a dynamic list of nested dictionaries containing only product references and quantities:

```python
cart = [
    {"product_id": "P101", "quantity": 2},
    {"product_id": "P102", "quantity": 3}
]
```

**Design Principle**: Product names and prices are never duplicated inside cart entries. Live details are always resolved by querying the catalogue dictionary at runtime.

---

## 4. File Structure

```text
dynamic_ecommerce_cart/
├── main.py           # Single application source file (functions, menu, logic)
├── test_cart.py      # Automated unit test suite (19 test cases using unittest)
├── README.md         # Project documentation and user guide
├── TEST_CASES.md     # Test verification matrix (automated and manual cases)
├── VIVA_GUIDE.md     # Viva preparation notes, calculations, and Q&A
└── receipts/         # Auto-generated directory storing plain-text receipts
```

---

## 5. Technical Requirements

- **Python Version**: Python 3.10 or higher (compatible with Python 3.10, 3.11, 3.12, 3.13, 3.14).
- **Dependencies**: None. Only standard library modules are used:
  - `pathlib` (robust file-system paths)
  - `datetime` (timestamps)
  - `uuid` (unique receipt identifiers)
  - `sys` (clean system exit)
  - `unittest` & `tempfile` (automated test suite)
- **Platforms**: Windows, macOS, Linux.

---

## 6. How to Run the Application & Tests

### Step 1: Open Terminal / PowerShell
Navigate to the project directory:
```bash
cd dynamic_ecommerce_cart
```

### Step 2: Run the Shopping Cart Application
```bash
python main.py
```

### Step 3: Run the Automated Unit Tests
```bash
python -m unittest -v test_cart.py
```

---

## 7. Money and Demonstration Tax Rules

### Why Integer Paise?
In standard IEEE 754 floating-point arithmetic, `0.1 + 0.2` equals `0.30000000000000004`. In financial applications, this produces subtle rounding errors. By keeping all figures as integer paise:
- Rs. 60.00 is stored as `6000`
- Rs. 10.00 is stored as `1000`

### Formatting Without Floats
```python
rupees = paise // 100
remaining_paise = paise % 100
return f"Rs. {rupees}.{remaining_paise:02d}"
```

### Demonstration Tax Formula
Tax is calculated on the subtotal once, using a configurable demonstration rate (default: `5%`):
$$\text{tax\_paise} = \lfloor \frac{\text{subtotal\_paise} \times \text{tax\_rate} + 50}{100} \rfloor$$
- Label: `Demo tax (5%) [Demonstration setting]`
- Notice: This is an academic simulation parameter, not a legal GST or statutory tax filing.

---

## 8. Sample Shopping Session

```text
================================================================
       Dynamic E-Commerce Cart - Student Console System         
================================================================

-------------------- MAIN MENU --------------------
1. View Products
2. Add Item to Cart
3. View Cart
4. Update Quantity
5. Remove Item
6. Checkout
7. Exit
---------------------------------------------------
Enter your choice (1-7): 2

==========================================================
                    AVAILABLE PRODUCTS
==========================================================
ID      Product Name                                 Price
----------------------------------------------------------
P101    Ruled Notebook                          Rs. 60.00
P102    Gel Ballpoint Pen                       Rs. 10.00
P103    Permanent Marker                        Rs. 25.00
...
==========================================================

Enter Product ID to add: p101
Enter quantity for Ruled Notebook: 2
[SUCCESS] Added 2 x 'Ruled Notebook' to cart.

Enter your choice (1-7): 2
Enter Product ID to add: P102
Enter quantity for Gel Ballpoint Pen: 3
[SUCCESS] Added 3 x 'Gel Ballpoint Pen' to cart.

Enter your choice (1-7): 3

======================================================================
                        CURRENT CART ITEMS
======================================================================
ID      Product Name                  Unit Price   Qty    Line Total
----------------------------------------------------------------------
P101    Ruled Notebook                 Rs. 60.00     2    Rs. 120.00
P102    Gel Ballpoint Pen              Rs. 10.00     3     Rs. 30.00
----------------------------------------------------------------------
Subtotal:                                                 Rs. 150.00
Demo tax (5%) [Demonstration setting]:                      Rs. 7.50
======================================================================
Grand Total:                                              Rs. 157.50
======================================================================

Enter your choice (1-7): 6

Proceed with checkout and save receipt? (y/n): y

=================================================================
                    CHECKOUT COMPLETE!
=================================================================
Receipt ID : REC_20261113_194624_DE7C05
Saved To   : .../receipts/REC_20261113_194624_DE7C05.txt
Your shopping cart has been cleared. Thank you!
=================================================================
```

---

## 9. Checkout & Receipt Behaviour

- **Receipt Location**: Saved inside `<project_directory>/receipts/`.
- **Filename Convention**: `REC_YYYYMMDD_HHMMSS_<6_HEX_CHARS>.txt` (e.g. `REC_20261113_194624_DE7C05.txt`).
- **Collision Resistance**: Timestamped down to the second plus a 6-character random hexadecimal UUID slice guarantees filenames never conflict.
- **Atomicity**: The cart is cleared **only** after the receipt file has been successfully written to disk. If an I/O exception occurs, the cart remains untouched and an error message is shown.

---

## 10. Limitations

1. **In-Memory Catalogue**: The product list is hardcoded in memory for the duration of the program. Adding, editing, or deleting items from the catalogue is not persisted to an external file or database.
2. **Volatile Shopping Session**: Active cart contents exist only in RAM. If the application exits or the system powers off, unpurchased cart items are lost.
3. **No Real Payment Gateway**: The application does not integrate with payment APIs (UPI, Stripe, Razorpay) and performs no credit/debit card validation.
4. **No Inventory Stock Tracking**: Product quantities in the catalogue are assumed to be unlimited.
5. **Single-User Console**: Designed as a standalone single-session desktop terminal tool without multi-user concurrent access.

---

## 11. Potential Future Enhancements

- **Persistence Layer**: Store the catalogue and orders in SQLite or JSON files.
- **Inventory Tracking**: Decrement available stock upon checkout and reject requests exceeding stock.
- **Discount & Coupon Engine**: Support percentage-off coupons or tiered volume discounts.
- **Multi-Currency Display**: Configurable currency formatting.

---

## 12. Academic Integrity Note
Students using this codebase for academic coursework or laboratory evaluations are encouraged to understand every function thoroughly. Please follow your institution’s guidelines regarding the acknowledgment of developmental resources and AI tools during project development.
