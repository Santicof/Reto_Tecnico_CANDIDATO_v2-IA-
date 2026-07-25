import pytest
from mini_ecommerce.cart import Cart


def test_add_item_normal():
    cart = Cart("user1")
    cart.add_item("p1", "Laptop", 999.99, 1)
    assert cart.get_item_count() == 1
    assert cart.get_total() == 999.99


def test_add_multiple_items():
    cart = Cart("user1")
    cart.add_item("p1", "Laptop", 999.99, 1)
    cart.add_item("p2", "Mouse", 29.99, 2)
    assert cart.get_item_count() == 3


def test_cart_is_empty_initially():
    cart = Cart("user1")
    assert cart.is_empty() is True


def test_add_item_increases_quantity_if_exists():
    cart = Cart("user1")
    cart.add_item("p1", "Laptop", 999.99, 1)
    cart.add_item("p1", "Laptop", 999.99, 2)
    assert cart.items["p1"]["quantity"] == 3


# --- Tests que exponen los bugs ---

def test_add_item_rejects_negative_quantity():
    """BUG: add_item acepta cantidades negativas — debería lanzar ValueError"""
    cart = Cart("user1")
    with pytest.raises(ValueError):
        cart.add_item("p1", "Laptop", 999.99, -1)


def test_discount_applied_only_once():
    """BUG: apply_discount puede acumularse si se llama varias veces con el mismo código"""
    cart = Cart("user1")
    cart.add_item("p1", "Laptop", 100.0, 1)
    cart.apply_discount("SALE10", 10)
    cart.apply_discount("SALE10", 10)
    # Debería ser 90, pero el bug hace que sea 80
    assert cart.get_total() == 90.0


def test_remove_nonexistent_item_raises():
    """BUG: remove_item lanza KeyError en vez de un error descriptivo"""
    cart = Cart("user1")
    with pytest.raises(KeyError):
        cart.remove_item("producto_inexistente")
