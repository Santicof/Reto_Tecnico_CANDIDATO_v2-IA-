import pytest
from mini_ecommerce.cart import Cart
from mini_ecommerce.checkout import calculate_total, process_order


def test_calculate_total_no_discount():
    cart = Cart("user1")
    cart.add_item("p1", "Laptop", 100.0, 1)
    result = calculate_total(cart)
    assert result["subtotal"] == 100.0
    assert result["total"] == pytest.approx(121.0, 0.01)


def test_process_order_returns_order_id():
    cart = Cart("user1")
    cart.add_item("p1", "Laptop", 100.0, 1)
    order = process_order(cart, "credit_card", "user1")
    assert "order_id" in order
    assert order["status"] == "confirmed"


# --- Tests que exponen los bugs ---

def test_discount_not_applied_twice():
    """BUG: si el carrito ya tiene descuento aplicado y se pasa discount_pct,
    el descuento se duplica en calculate_total."""
    cart = Cart("user1")
    cart.add_item("p1", "Item", 100.0, 1)
    cart.apply_discount("SALE10", 10)  # cart.get_total() ya devuelve 90

    result = calculate_total(cart, discount_pct=10)
    # Debería descontar 10% sobre 100 (=$10), pero el bug descuenta 10% sobre 90 (=$9) también
    # Total esperado sin bug: (100 - 10) * 1.21 = 108.9
    assert result["total"] == pytest.approx(108.9, 0.01)


def test_process_order_rejects_empty_cart():
    """BUG: process_order no valida carrito vacío — debería lanzar ValueError"""
    cart = Cart("user1")
    with pytest.raises(ValueError, match="carrito vacío"):
        process_order(cart, "credit_card", "user1")
