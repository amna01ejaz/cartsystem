"""
Unit Tests — E-Commerce Cart System
Covers: strategies, add/remove, subtotal, total, validation, receipt.
Run: python -m unittest discover tests/ -v
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.models import (
    Product, CartItem, ShoppingCart,
    NoDiscount, PercentageDiscount, BulkDiscount,
)
from src.services import Catalog


# ------------------------------------------------------------------ #
# Fixtures                                                            #
# ------------------------------------------------------------------ #

def make_product(sku: str = "P001", name: str = "Widget", price: float = 50.0) -> Product:
    return Product(sku=sku, name=name, price=price)


# ================================================================== #
# Strategy Tests                                                      #
# ================================================================== #

class TestNoDiscount(unittest.TestCase):

    def test_no_discount_returns_subtotal_unchanged(self) -> None:
        strategy = NoDiscount()
        self.assertEqual(strategy.calculate(200.0), 200.0)

    def test_no_discount_zero_subtotal(self) -> None:
        self.assertEqual(NoDiscount().calculate(0.0), 0.0)


class TestPercentageDiscount(unittest.TestCase):

    def test_percentage_discount_applied_correctly(self) -> None:
        strategy = PercentageDiscount(10)  # 10% off 200 = 180
        self.assertAlmostEqual(strategy.calculate(200.0), 180.0)

    def test_percentage_discount_100_percent(self) -> None:
        strategy = PercentageDiscount(100)
        self.assertAlmostEqual(strategy.calculate(150.0), 0.0)

    def test_invalid_percent_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            PercentageDiscount(0)

    def test_invalid_percent_over_100_raises(self) -> None:
        with self.assertRaises(ValueError):
            PercentageDiscount(101)


class TestBulkDiscount(unittest.TestCase):

    def setUp(self) -> None:
        self.strategy = BulkDiscount(threshold=100.0, discount_amount=20.0)

    def test_bulk_discount_applied_above_threshold(self) -> None:
        self.assertAlmostEqual(self.strategy.calculate(200.0), 180.0)

    def test_bulk_discount_not_applied_below_threshold(self) -> None:
        self.assertAlmostEqual(self.strategy.calculate(50.0), 50.0)

    def test_bulk_discount_applied_at_exact_threshold(self) -> None:
        self.assertAlmostEqual(self.strategy.calculate(100.0), 80.0)


# ================================================================== #
# CartItem Tests                                                      #
# ================================================================== #

class TestCartItem(unittest.TestCase):

    def test_subtotal_price_times_qty(self) -> None:
        product = make_product(price=25.0)
        item = CartItem(product=product, qty=3)
        self.assertAlmostEqual(item.subtotal(), 75.0)

    def test_invalid_qty_raises(self) -> None:
        product = make_product()
        with self.assertRaises(ValueError):
            CartItem(product=product, qty=0)


# ================================================================== #
# ShoppingCart Tests                                                  #
# ================================================================== #

class TestShoppingCart(unittest.TestCase):

    def setUp(self) -> None:
        self.cart = ShoppingCart(strategy=NoDiscount())
        self.p1 = make_product("P001", "Widget", 50.0)
        self.p2 = make_product("P002", "Gadget", 30.0)

    def test_add_item_increases_subtotal(self) -> None:
        self.cart.add(self.p1, 2)
        self.assertAlmostEqual(self.cart.subtotal(), 100.0)

    def test_add_existing_sku_increases_qty(self) -> None:
        self.cart.add(self.p1, 1)
        self.cart.add(self.p1, 2)  # should accumulate to 3
        self.assertAlmostEqual(self.cart.subtotal(), 150.0)

    def test_remove_item_reduces_subtotal(self) -> None:
        self.cart.add(self.p1, 2)
        self.cart.add(self.p2, 1)
        self.cart.remove("P001")
        self.assertAlmostEqual(self.cart.subtotal(), 30.0)

    def test_remove_nonexistent_raises(self) -> None:
        with self.assertRaises(KeyError):
            self.cart.remove("NONEXISTENT")

    def test_total_with_percentage_discount(self) -> None:
        self.cart.add(self.p1, 4)   # subtotal = 200
        self.cart.strategy = PercentageDiscount(25)
        self.assertAlmostEqual(self.cart.total(), 150.0)

    def test_add_invalid_qty_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.cart.add(self.p1, 0)

    def test_receipt_contains_strategy_description(self) -> None:
        self.cart.add(self.p1, 1)
        self.cart.strategy = PercentageDiscount(10)
        receipt = "\n".join(self.cart.receipt_lines())
        self.assertIn("10%", receipt)

    def test_clear_empties_cart(self) -> None:
        self.cart.add(self.p1, 2)
        self.cart.clear()
        self.assertAlmostEqual(self.cart.subtotal(), 0.0)


# ================================================================== #
# Product Validation Tests                                            #
# ================================================================== #

class TestProductValidation(unittest.TestCase):

    def test_invalid_price_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            Product(sku="X", name="Bad", price=0)

    def test_invalid_price_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            Product(sku="X", name="Bad", price=-10)


# ================================================================== #
# Catalog Tests                                                       #
# ================================================================== #

class TestCatalog(unittest.TestCase):

    def setUp(self) -> None:
        self.catalog = Catalog()
        self.catalog.add_product(make_product())

    def test_duplicate_sku_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.catalog.add_product(make_product())

    def test_get_nonexistent_sku_raises(self) -> None:
        with self.assertRaises(KeyError):
            self.catalog.get_product("MISSING")


if __name__ == "__main__":
    unittest.main()