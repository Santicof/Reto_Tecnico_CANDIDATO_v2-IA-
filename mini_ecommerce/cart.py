"""
Módulo de carrito de compras.

BUGS INTENCIONALES:
  1. add_item no valida que quantity sea positiva — acepta cantidades negativas
  2. apply_discount no verifica si el cupón ya fue aplicado — puede aplicarse múltiples veces
  3. remove_item no verifica si el item existe antes de intentar eliminarlo
"""


class Cart:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.items: dict[str, dict] = {}
        self.discount_applied = 0

    def add_item(self, product_id: str, name: str, price: float, quantity: int):
        # BUG 1: no se valida que quantity > 0 ni que price > 0
        if product_id in self.items:
            self.items[product_id]["quantity"] += quantity
        else:
            self.items[product_id] = {
                "name": name,
                "price": price,
                "quantity": quantity,
            }

    def remove_item(self, product_id: str):
        # BUG 2: KeyError si product_id no existe en el carrito
        del self.items[product_id]

    def apply_discount(self, code: str, percentage: float):
        # BUG 3: no verifica si ya se aplicó un descuento — se puede llamar N veces
        VALID_CODES = {"SALE10": 10, "PROMO20": 20}
        if code in VALID_CODES:
            self.discount_applied += VALID_CODES[code]

    def get_total(self) -> float:
        subtotal = sum(
            item["price"] * item["quantity"] for item in self.items.values()
        )
        discount = subtotal * (self.discount_applied / 100)
        return subtotal - discount

    def get_item_count(self) -> int:
        return sum(item["quantity"] for item in self.items.values())

    def is_empty(self) -> bool:
        return len(self.items) == 0
