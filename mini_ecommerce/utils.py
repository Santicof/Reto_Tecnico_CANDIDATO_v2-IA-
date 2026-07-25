"""
Módulo de utilidades del e-commerce.

BUGS INTENCIONALES (LOW severity — no críticos pero incorrectos):
  1. format_price no maneja correctamente el símbolo de moneda para valores negativos
  2. truncate_text no respeta palabras completas — corta en el medio de una palabra
"""


def format_price(amount: float, currency: str = "USD") -> str:
    """Formatea un precio con símbolo de moneda."""
    # BUG 1: para valores negativos el símbolo queda mal ubicado → "$-10.00" en vez de "-$10.00"
    return f"${amount:.2f} {currency}"


def truncate_text(text: str, max_length: int = 50) -> str:
    """Trunca un texto largo para mostrarlo en listados."""
    # BUG 2: corta en el carácter exacto sin respetar palabras → "Laptop gam..." en vez de "Laptop..."
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def calculate_discount_amount(price: float, discount_pct: float) -> float:
    """Calcula el monto de descuento sobre un precio."""
    return round(price * discount_pct / 100, 2)


def slugify(text: str) -> str:
    """Convierte un texto en slug para URLs."""
    return text.lower().replace(" ", "-").replace("_", "-")
