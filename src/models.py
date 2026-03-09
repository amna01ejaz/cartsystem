"""
E-Commerce Cart System — Business Logic
OOP Concepts: Abstraction, Polymorphism, Composition, Strategy Pattern,
              Encapsulation, Open/Closed Principle
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List


# ======================================================================== #
# Pricing Strategy (Strategy Pattern)                                       #
# ======================================================================== #

class PricingStrategy(ABC):
    """Abstract contract for all discount/pricing strategies."""

    @abstractmethod
    def calculate(self, subtotal: float) -> float:
        """Return the final total after applying the strategy."""
        ...

    @abstractmethod
    def describe(self) -> str:
        """Human-readable label used in receipts."""
        ...


class NoDiscount(PricingStrategy):
    """Pass-through strategy — no discount applied."""

    def calculate(self, subtotal: float) -> float:
        return subtotal

    def describe(self) -> str:
        return "No Discount"


class PercentageDiscount(PricingStrategy):
    """Reduce the subtotal by a fixed percentage."""

    def __init__(self, percent: float) -> None:
        if not (0 < percent <= 100):
            raise ValueError(
                f"Discount percent must be between 0 (exclusive) and 100, got {percent}."
            )
        self.percent: float = percent

    def calculate(self, subtotal: float) -> float:
        discount = round(subtotal * self.percent / 100, 2)
        return round(subtotal - discount, 2)

    def describe(self) -> str:
        return f"{self.percent}% Percentage Discount"


class BulkDiscount(PricingStrategy):
    """
    Apply a fixed discount only when the subtotal exceeds a threshold.
    E.g. spend over 200 and save 30.
    """

    def __init__(self, threshold: float, discount_amount: float) -> None:
        if threshold <= 0:
            raise ValueError("threshold must be positive.")
        if discount_amount <= 0:
            raise ValueError("discount_amount must be positive.")
        self.threshold: float = threshold
        self.discount_amount: float = discount_amount

    def calculate(self, subtotal: float) -> float:
        if subtotal >= self.threshold:
            return max(0.0, round(subtotal - self.discount_amount, 2))
        return subtotal

    def describe(self) -> str:
        return (
            f"Bulk Discount: -{self.discount_amount:.2f} when order >= {self.threshold:.2f}"
        )


# ======================================================================== #
# Product & CartItem (Data Classes)                                         #
# ======================================================================== #

@dataclass(frozen=True)
class Product:
    """Immutable product record held in the catalog."""
    sku: str
    name: str
    price: float

    def __post_init__(self) -> None:
        if not self.sku or not self.sku.strip():
            raise ValueError("sku must be a non-empty string.")
        if not self.name or not self.name.strip():
            raise ValueError("name must be a non-empty string.")
        if self.price <= 0:
            raise ValueError(f"price must be > 0, got {self.price}.")


@dataclass
class CartItem:
    """Associates a product with a quantity inside a cart."""
    product: Product
    qty: int = 1

    def __post_init__(self) -> None:
        if self.qty < 1:
            raise ValueError(f"qty must be >= 1, got {self.qty}.")

    def subtotal(self) -> float:
        """Return price × qty for this line item."""
        return round(self.product.price * self.qty, 2)


# ======================================================================== #
# Shopping Cart                                                             #
# ======================================================================== #

class ShoppingCart:
    """
    Holds CartItems and computes totals using an injected PricingStrategy.
    Follows the Open/Closed Principle: new pricing rules are added as new
    strategy classes, never by editing this class.
    """

    def __init__(self, strategy: PricingStrategy) -> None:
        self._items: Dict[str, CartItem] = {}
        self.strategy: PricingStrategy = strategy

    # ------------------------------------------------------------------ #
    # Mutation                                                             #
    # ------------------------------------------------------------------ #

    def add(self, product: Product, qty: int = 1) -> None:
        """
        Add *qty* units of *product*. If the SKU already exists in the cart,
        the quantity is increased rather than reset.
        """
        if qty < 1:
            raise ValueError(f"qty must be >= 1, got {qty}.")
        if product.sku in self._items:
            self._items[product.sku].qty += qty
        else:
            self._items[product.sku] = CartItem(product=product, qty=qty)

    def remove(self, sku: str) -> None:
        """Remove an item entirely; raises KeyError if SKU not in cart."""
        if sku not in self._items:
            raise KeyError(f"SKU '{sku}' not found in cart.")
        del self._items[sku]

    def update_qty(self, sku: str, qty: int) -> None:
        """Set an explicit quantity for an existing cart item."""
        if sku not in self._items:
            raise KeyError(f"SKU '{sku}' not found in cart.")
        if qty < 1:
            raise ValueError(f"qty must be >= 1, got {qty}.")
        self._items[sku].qty = qty

    def clear(self) -> None:
        """Remove all items from the cart."""
        self._items.clear()

    # ------------------------------------------------------------------ #
    # Computation                                                          #
    # ------------------------------------------------------------------ #

    def subtotal(self) -> float:
        """Sum of all CartItem subtotals before any discount."""
        return round(sum(item.subtotal() for item in self._items.values()), 2)

    def total(self) -> float:
        """Final amount after the strategy discount is applied."""
        return self.strategy.calculate(self.subtotal())

    def discount_amount(self) -> float:
        """How much was saved by the current strategy."""
        return round(self.subtotal() - self.total(), 2)

    # ------------------------------------------------------------------ #
    # Receipt                                                              #
    # ------------------------------------------------------------------ #

    def receipt_lines(self) -> List[str]:
        """
        Return formatted receipt lines suitable for display.
        Business logic returns strings; printing is the CLI's responsibility.
        """
        lines: List[str] = []
        lines.append("=" * 46)
        lines.append(f"{'RECEIPT':^46}")
        lines.append("=" * 46)
        lines.append(f"{'Product':<22} {'Qty':>4} {'Unit':>8} {'Sub':>8}")
        lines.append("-" * 46)

        for item in self._items.values():
            lines.append(
                f"{item.product.name:<22} {item.qty:>4} "
                f"{item.product.price:>8.2f} {item.subtotal():>8.2f}"
            )

        lines.append("-" * 46)
        lines.append(f"{'Subtotal':>38} {self.subtotal():>6.2f}")
        lines.append(f"{'Strategy: ' + self.strategy.describe():>38}")
        lines.append(f"{'Discount':>38} -{self.discount_amount():>5.2f}")
        lines.append(f"{'TOTAL':>38} {self.total():>6.2f}")
        lines.append("=" * 46)
        return lines

    def items(self) -> Dict[str, CartItem]:
        """Return a shallow copy of the internal items dict."""
        return dict(self._items)