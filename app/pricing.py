"""Tiny pricing module with a seeded bug (INC-001)."""


def apply_discount(price: float, percent: float) -> float:
    """Return price after a percentage discount. percent is 0-100."""
    if percent < 0 or percent > 100:
        raise ValueError("percent must be between 0 and 100")
    # BUG: subtracts the percent as an absolute amount, not a percentage.
    return round(price - percent, 2)


def total(items: list[tuple[float, int]]) -> float:
    """items = [(unit_price, qty)]"""
    return round(sum(p * q for p, q in items), 2)
