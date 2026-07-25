import pytest
from mini_ecommerce.utils import format_price, truncate_text, calculate_discount_amount, slugify


def test_calculate_discount_normal():
    assert calculate_discount_amount(100.0, 10) == 10.0


def test_slugify_basic():
    assert slugify("Laptop Gaming") == "laptop-gaming"


def test_slugify_underscores():
    assert slugify("my_product") == "my-product"


# --- Tests que exponen los bugs ---

def test_format_price_negative():
    """BUG: precio negativo muestra '$-10.00' en vez de '-$10.00'"""
    result = format_price(-10.0)
    assert result.startswith("-$"), f"Se esperaba '-$10.00', se obtuvo '{result}'"


def test_truncate_respects_words():
    """BUG: truncate_text corta en el carácter exacto sin respetar palabras"""
    result = truncate_text("Laptop gaming de alta performance", 15)
    # No debería cortar "gaming" a la mitad
    assert not result.startswith("Laptop gamin"), f"Cortó en medio de una palabra: '{result}'"
