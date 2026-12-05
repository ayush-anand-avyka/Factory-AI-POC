import pytest
from app.pricing import apply_discount, total


def test_discount_is_percentage():
    assert apply_discount(200.0, 10) == 180.0


def test_zero_discount():
    assert apply_discount(50.0, 0) == 50.0


def test_invalid_percent():
    with pytest.raises(ValueError):
        apply_discount(10.0, 101)


def test_total():
    assert total([(2.5, 2), (1.0, 3)]) == 8.0
