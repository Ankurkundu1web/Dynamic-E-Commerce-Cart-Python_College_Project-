"""
Automated test suite for dynamic_ecommerce_cart.py
--------------------------------------------------
Run from the folder that contains both files:

    python -m unittest test_cart -v

Uses only the Python standard library (unittest, tempfile, unittest.mock).
"""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import dynamic_ecommerce_cart as cart_app
from dynamic_ecommerce_cart import (
    PRODUCTS,
    add_item,
    build_receipt,
    calculate_totals,
    checkout,
    find_cart_item,
    format_money,
    normalize_product_id,
    read_positive_integer,
    read_yes_no,
    remove_item,
    save_receipt,
    update_quantity,
)


def run_quietly(func, *args, **kwargs):
    """Call func while capturing everything it prints."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        result = func(*args, **kwargs)
    return result, buffer.getvalue()


# -----------------------------------------------------------------------------
# Utility functions
# -----------------------------------------------------------------------------
class TestFormatMoney(unittest.TestCase):
    def test_whole_rupees(self):
        self.assertEqual(format_money(6000), "Rs. 60.00")

    def test_zero(self):
        self.assertEqual(format_money(0), "Rs. 0.00")

    def test_single_paisa_is_zero_padded(self):
        self.assertEqual(format_money(5), "Rs. 0.05")

    def test_large_value(self):
        self.assertEqual(format_money(123456), "Rs. 1234.56")

    def test_negative_value(self):
        self.assertEqual(format_money(-250), "-Rs. 2.50")

    def test_float_rejected(self):
        with self.assertRaises(TypeError):
            format_money(10.5)

    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            format_money(True)

    def test_string_rejected(self):
        with self.assertRaises(TypeError):
            format_money("100")


class TestNormalizeAndFind(unittest.TestCase):
    def test_normalize_strips_and_uppercases(self):
        self.assertEqual(normalize_product_id("  p101 "), "P101")

    def test_normalize_non_string_returns_empty(self):
        self.assertEqual(normalize_product_id(None), "")

    def test_find_existing_item(self):
        cart = [{"product_id": "P101", "quantity": 2}]
        self.assertIs(find_cart_item(cart, "p101"), cart[0])

    def test_find_missing_item_returns_none(self):
        self.assertIsNone(find_cart_item([], "P101"))


# -----------------------------------------------------------------------------
# Cart operations
# -----------------------------------------------------------------------------
class TestAddItem(unittest.TestCase):
    def setUp(self):
        self.cart = []

    def test_add_new_item(self):
        add_item(self.cart, PRODUCTS, "P101", 2)
        self.assertEqual(self.cart, [{"product_id": "P101", "quantity": 2}])

    def test_add_lowercase_id_is_normalised(self):
        add_item(self.cart, PRODUCTS, " p102 ", 1)
        self.assertEqual(self.cart[0]["product_id"], "P102")

    def test_adding_same_product_merges_quantity(self):
        add_item(self.cart, PRODUCTS, "P101", 2)
        add_item(self.cart, PRODUCTS, "P101", 3)
        self.assertEqual(len(self.cart), 1)
        self.assertEqual(self.cart[0]["quantity"], 5)

    def test_unknown_product_rejected(self):
        with self.assertRaises(ValueError):
            add_item(self.cart, PRODUCTS, "P999", 1)
        self.assertEqual(self.cart, [])

    def test_zero_quantity_rejected(self):
        with self.assertRaises(ValueError):
            add_item(self.cart, PRODUCTS, "P101", 0)

    def test_negative_quantity_rejected(self):
        with self.assertRaises(ValueError):
            add_item(self.cart, PRODUCTS, "P101", -4)

    def test_float_quantity_rejected(self):
        with self.assertRaises(ValueError):
            add_item(self.cart, PRODUCTS, "P101", 2.5)

    def test_bool_quantity_rejected(self):
        with self.assertRaises(ValueError):
            add_item(self.cart, PRODUCTS, "P101", True)


class TestUpdateAndRemove(unittest.TestCase):
    def setUp(self):
        self.cart = [{"product_id": "P101", "quantity": 2}]

    def test_update_quantity(self):
        update_quantity(self.cart, "P101", 7)
        self.assertEqual(self.cart[0]["quantity"], 7)

    def test_update_missing_item_rejected(self):
        with self.assertRaises(ValueError):
            update_quantity(self.cart, "P102", 3)

    def test_update_to_zero_rejected(self):
        with self.assertRaises(ValueError):
            update_quantity(self.cart, "P101", 0)
        self.assertEqual(self.cart[0]["quantity"], 2)

    def test_remove_item(self):
        remove_item(self.cart, "p101")
        self.assertEqual(self.cart, [])

    def test_remove_missing_item_rejected(self):
        with self.assertRaises(ValueError):
            remove_item(self.cart, "P105")


# -----------------------------------------------------------------------------
# Billing logic
# -----------------------------------------------------------------------------
class TestCalculateTotals(unittest.TestCase):
    def test_empty_cart(self):
        totals = calculate_totals([], PRODUCTS)
        self.assertEqual(totals["subtotal_paise"], 0)
        self.assertEqual(totals["tax_paise"], 0)
        self.assertEqual(totals["grand_total_paise"], 0)

    def test_two_line_cart_matches_manual_calculation(self):
        cart = [
            {"product_id": "P101", "quantity": 2},   # 2 x 6000 = 12000
            {"product_id": "P103", "quantity": 3},   # 3 x 2500 =  7500
        ]
        totals = calculate_totals(cart, PRODUCTS)
        self.assertEqual(totals["subtotal_paise"], 19500)
        self.assertEqual(totals["tax_paise"], 975)
        self.assertEqual(totals["grand_total_paise"], 20475)

    def test_tax_rounds_half_up(self):
        catalogue = {"X": {"name": "Test", "price_paise": 10}}
        totals = calculate_totals([{"product_id": "X", "quantity": 1}], catalogue)
        # 10 paise x 5% = 0.5 paise -> rounds up to 1 paisa
        self.assertEqual(totals["tax_paise"], 1)

    def test_tax_rounds_down_below_half(self):
        catalogue = {"X": {"name": "Test", "price_paise": 9}}
        totals = calculate_totals([{"product_id": "X", "quantity": 1}], catalogue)
        # 9 paise x 5% = 0.45 paise -> rounds down to 0
        self.assertEqual(totals["tax_paise"], 0)

    def test_no_floating_point_drift(self):
        catalogue = {"X": {"name": "Ten paise", "price_paise": 10}}
        cart = [{"product_id": "X", "quantity": 3}]
        totals = calculate_totals(cart, catalogue, tax_rate=0)
        self.assertEqual(totals["subtotal_paise"], 30)
        self.assertEqual(format_money(totals["grand_total_paise"]), "Rs. 0.30")

    def test_zero_tax_rate(self):
        cart = [{"product_id": "P110", "quantity": 1}]
        totals = calculate_totals(cart, PRODUCTS, tax_rate=0)
        self.assertEqual(totals["grand_total_paise"], 35000)

    def test_unknown_product_is_skipped(self):
        cart = [{"product_id": "P999", "quantity": 1},
                {"product_id": "P102", "quantity": 1}]
        totals = calculate_totals(cart, PRODUCTS)
        self.assertEqual(len(totals["items"]), 1)
        self.assertEqual(totals["subtotal_paise"], 1000)

    def test_invalid_quantity_raises(self):
        with self.assertRaises(ValueError):
            calculate_totals([{"product_id": "P101", "quantity": 0}], PRODUCTS)

    def test_negative_tax_rate_raises(self):
        with self.assertRaises(ValueError):
            calculate_totals([], PRODUCTS, tax_rate=-1)

    def test_float_tax_rate_raises(self):
        with self.assertRaises(ValueError):
            calculate_totals([], PRODUCTS, tax_rate=5.5)

    def test_grand_total_equals_subtotal_plus_tax(self):
        cart = [{"product_id": pid, "quantity": 3} for pid in PRODUCTS]
        totals = calculate_totals(cart, PRODUCTS)
        self.assertEqual(
            totals["grand_total_paise"],
            totals["subtotal_paise"] + totals["tax_paise"],
        )

    def test_calculation_does_not_modify_cart(self):
        cart = [{"product_id": "P101", "quantity": 2}]
        snapshot = [dict(entry) for entry in cart]
        calculate_totals(cart, PRODUCTS)
        self.assertEqual(cart, snapshot)


# -----------------------------------------------------------------------------
# Receipts and file handling
# -----------------------------------------------------------------------------
class TestReceipts(unittest.TestCase):
    def setUp(self):
        self.cart = [{"product_id": "P101", "quantity": 5}]
        self.totals = calculate_totals(self.cart, PRODUCTS)

    def test_receipt_contains_key_fields(self):
        text = build_receipt(self.totals, "REC_TEST_1", "2026-01-01 10:00:00")
        for expected in ("REC_TEST_1", "2026-01-01 10:00:00",
                         "Ruled Notebook", "Rs. 300.00", "Rs. 315.00"):
            self.assertIn(expected, text)

    def test_receipt_ends_with_newline(self):
        text = build_receipt(self.totals, "R", "T")
        self.assertTrue(text.endswith("\n"))

    def test_save_receipt_writes_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = save_receipt("hello\n", "REC_A", Path(tmp) / "receipts")
            self.assertTrue(path.exists())
            self.assertEqual(path.read_text(encoding="utf-8"), "hello\n")

    def test_save_receipt_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            save_receipt("one", "REC_A", tmp)
            with self.assertRaises(FileExistsError):
                save_receipt("two", "REC_A", tmp)


class TestCheckout(unittest.TestCase):
    def test_empty_cart_cannot_checkout(self):
        result, output = run_quietly(checkout, [], PRODUCTS)
        self.assertFalse(result)
        self.assertIn("empty", output)

    def test_confirmed_checkout_saves_receipt_and_clears_cart(self):
        cart = [{"product_id": "P101", "quantity": 2}]
        with tempfile.TemporaryDirectory() as tmp, \
                patch("builtins.input", return_value="y"):
            result, _ = run_quietly(checkout, cart, PRODUCTS, Path(tmp))
            saved = list(Path(tmp).glob("REC_*.txt"))
        self.assertTrue(result)
        self.assertEqual(cart, [])
        self.assertEqual(len(saved), 1)

    def test_declined_checkout_keeps_cart_and_saves_nothing(self):
        cart = [{"product_id": "P101", "quantity": 2}]
        with tempfile.TemporaryDirectory() as tmp, \
                patch("builtins.input", return_value="n"):
            result, _ = run_quietly(checkout, cart, PRODUCTS, Path(tmp))
            saved = list(Path(tmp).glob("*.txt"))
        self.assertFalse(result)
        self.assertEqual(len(cart), 1)
        self.assertEqual(saved, [])

    def test_save_failure_preserves_cart(self):
        cart = [{"product_id": "P101", "quantity": 2}]
        with tempfile.TemporaryDirectory() as tmp:
            blocker = Path(tmp) / "not_a_folder"
            blocker.write_text("I am a file, not a directory")
            with patch("builtins.input", return_value="y"):
                result, output = run_quietly(checkout, cart, PRODUCTS, blocker)
        self.assertFalse(result)
        self.assertEqual(len(cart), 1)
        self.assertIn("could not be saved", output)


# -----------------------------------------------------------------------------
# Input helpers
# -----------------------------------------------------------------------------
class TestInputHelpers(unittest.TestCase):
    def test_positive_integer_accepts_valid_value(self):
        with patch("builtins.input", return_value=" 4 "):
            value, _ = run_quietly(read_positive_integer, "qty: ")
        self.assertEqual(value, 4)

    def test_positive_integer_retries_on_bad_input(self):
        bad_then_good = ["", "abc", "2.5", "0", "-3", "6"]
        with patch("builtins.input", side_effect=bad_then_good):
            value, output = run_quietly(read_positive_integer, "qty: ")
        self.assertEqual(value, 6)
        self.assertEqual(output.count("[ERROR]"), 5)

    def test_yes_no_variants(self):
        for text, expected in [("y", True), ("YES", True),
                               ("n", False), (" No ", False)]:
            with patch("builtins.input", return_value=text):
                value, _ = run_quietly(read_yes_no, "? ")
            self.assertEqual(value, expected)

    def test_yes_no_retries_on_bad_input(self):
        with patch("builtins.input", side_effect=["maybe", "y"]):
            value, output = run_quietly(read_yes_no, "? ")
        self.assertTrue(value)
        self.assertIn("[ERROR]", output)


# -----------------------------------------------------------------------------
# End-to-end (menu loop)
# -----------------------------------------------------------------------------
class TestMainMenu(unittest.TestCase):
    def run_session(self, inputs):
        with patch("builtins.input", side_effect=inputs):
            _, output = run_quietly(cart_app.main)
        return output

    def test_invalid_menu_choice_is_reported(self):
        output = self.run_session(["9", "7"])
        self.assertIn("Invalid choice", output)
        self.assertIn("Goodbye", output)

    def test_full_shopping_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = cart_app.save_receipt

            def save_to_tmp(text, receipt_id, receipts_dir=None):
                return original(text, receipt_id, Path(tmp))

            with patch.object(cart_app, "save_receipt", save_to_tmp):
                output = self.run_session([
                    "2", "p101", "2",      # add 2 notebooks
                    "2", "P103", "3",      # add 3 markers
                    "4", "P101", "5",      # update notebooks to 5
                    "5", "P103",           # remove markers
                    "6", "y",              # checkout
                    "7",                   # exit
                ])
            receipts = list(Path(tmp).glob("REC_*.txt"))
        self.assertIn("Rs. 315.00", output)
        self.assertIn("CHECKOUT COMPLETE", output)
        self.assertEqual(len(receipts), 1)

    def test_exit_with_items_asks_for_confirmation(self):
        output = self.run_session(["2", "P101", "1", "7", "n", "7", "y"])
        self.assertIn("Cart preserved", output)
        self.assertIn("Goodbye", output)

    def test_ctrl_d_ends_session_gracefully(self):
        with patch("builtins.input", side_effect=EOFError):
            _, output = run_quietly(cart_app.main)
        self.assertIn("Session terminated", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
