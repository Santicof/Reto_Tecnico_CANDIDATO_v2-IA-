"""
Módulo de checkout y procesamiento de órdenes.

BUGS INTENCIONALES:
  1. calculate_total aplica el descuento dos veces (sobre el total ya descontado)
  2. process_order no verifica si el carrito está vacío antes de procesar
  3. apply_tax usa una tasa hardcodeada sin considerar la región del usuario
"""

from mini_ecommerce.cart import Cart


TAX_RATE = 0.21  # IVA hardcodeado — no considera región


def calculate_total(cart: Cart, discount_pct: float = 0) -> dict:
    subtotal = cart.get_total()

    # BUG 1: descuento aplicado dos veces — primero en cart.get_total() y aquí de nuevo
    discount_amount = subtotal * (discount_pct / 100)
    after_discount = subtotal - discount_amount

    tax = after_discount * TAX_RATE
    total = after_discount + tax

    return {
        "subtotal": subtotal,
        "discount": discount_amount,
        "tax": round(tax, 2),
        "total": round(total, 2),
    }


def process_order(cart: Cart, payment_method: str, user_id: str) -> dict:
    # BUG 2: no verifica cart.is_empty() — procesa órdenes vacías sin error
    order_id = f"ORD-{user_id}-{id(cart)}"

    totals = calculate_total(cart)

    return {
        "order_id": order_id,
        "user_id": user_id,
        "items": list(cart.items.values()),
        "payment_method": payment_method,
        "total": totals["total"],
        "status": "confirmed",
    }


def apply_tax(amount: float) -> float:
    # BUG 3: tasa de impuesto hardcodeada, no configurable por región
    return round(amount * TAX_RATE, 2)
