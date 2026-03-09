"""
E-Commerce Cart System — Catalog Service
Manages the product catalog independently from the shopping cart.
"""

from __future__ import annotations
from typing import Dict, List
from src.models import Product


class Catalog:
    """Central registry of available products, keyed by SKU."""

    def __init__(self) -> None:
        self._products: Dict[str, Product] = {}

    def add_product(self, product: Product) -> None:
        """Register a product; raises ValueError if SKU already exists."""
        if product.sku in self._products:
            raise ValueError(f"SKU '{product.sku}' is already in the catalog.")
        self._products[product.sku] = product

    def get_product(self, sku: str) -> Product:
        """Retrieve a product by SKU; raises KeyError if not found."""
        if sku not in self._products:
            raise KeyError(f"SKU '{sku}' not found in catalog.")
        return self._products[sku]

    def remove_product(self, sku: str) -> None:
        """Remove a product from the catalog."""
        if sku not in self._products:
            raise KeyError(f"SKU '{sku}' not found in catalog.")
        del self._products[sku]

    def list_products(self) -> List[Product]:
        """Return all products in the catalog."""
        return list(self._products.values())