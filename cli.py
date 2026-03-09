"""
E-Commerce Cart System — Command Line Interface
All input()/print() lives here; business logic is in src/.
"""

from __future__ import annotations
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.models import Product, NoDiscount, PercentageDiscount, BulkDiscount, ShoppingCart
from src.services import Catalog


def print_menu() -> None:
    print("\n========== E-Commerce Cart ==========")
    print("1. Add product to catalog")
    print("2. List catalog")
    print("3. Add item to cart")
    print("4. Remove item from cart")
    print("5. Update item quantity")
    print("6. View cart subtotal & total")
    print("7. Print receipt")
    print("8. Change pricing strategy")
    print("9. Clear cart")
    print("0. Exit")
    print("=====================================")


def choose_strategy() -> object:
    print("\n  Strategies:")
    print("  1. No Discount")
    print("  2. Percentage Discount")
    print("  3. Bulk Discount")
    choice = input("  Select strategy: ").strip()
    if choice == "2":
        pct = float(input("  Discount percent (e.g. 10): "))
        return PercentageDiscount(pct)
    elif choice == "3":
        threshold = float(input("  Minimum order amount: "))
        amount = float(input("  Discount amount: "))
        return BulkDiscount(threshold, amount)
    return NoDiscount()


def run_cli() -> None:
    catalog = Catalog()
    strategy = NoDiscount()
    cart = ShoppingCart(strategy)

    while True:
        print_menu()
        choice = input("Select option: ").strip()

        try:
            if choice == "1":
                sku = input("SKU: ").strip()
                name = input("Name: ").strip()
                price = float(input("Price: "))
                product = Product(sku=sku, name=name, price=price)
                catalog.add_product(product)
                print(f"  Product '{name}' added to catalog.")

            elif choice == "2":
                products = catalog.list_products()
                if not products:
                    print("  Catalog is empty.")
                else:
                    print(f"\n  {'SKU':<10} {'Name':<22} {'Price':>8}")
                    print("  " + "-" * 42)
                    for p in products:
                        print(f"  {p.sku:<10} {p.name:<22} {p.price:>8.2f}")

            elif choice == "3":
                sku = input("SKU: ").strip()
                qty = int(input("Quantity: "))
                product = catalog.get_product(sku)
                cart.add(product, qty)
                print(f"  Added {qty}x '{product.name}' to cart.")

            elif choice == "4":
                sku = input("SKU to remove: ").strip()
                cart.remove(sku)
                print(f"  Removed '{sku}' from cart.")

            elif choice == "5":
                sku = input("SKU: ").strip()
                qty = int(input("New quantity: "))
                cart.update_qty(sku, qty)
                print(f"  Updated '{sku}' quantity to {qty}.")

            elif choice == "6":
                print(f"  Subtotal : {cart.subtotal():.2f}")
                print(f"  Strategy : {cart.strategy.describe()}")
                print(f"  Total    : {cart.total():.2f}")

            elif choice == "7":
                for line in cart.receipt_lines():
                    print(line)

            elif choice == "8":
                cart.strategy = choose_strategy()
                print(f"  Strategy set to: {cart.strategy.describe()}")

            elif choice == "9":
                cart.clear()
                print("  Cart cleared.")

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("  Invalid option, please try again.")

        except (ValueError, KeyError) as e:
            print(f"  Error: {e}")


if __name__ == "__main__":
    run_cli()