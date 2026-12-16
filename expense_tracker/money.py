from decimal import Decimal, InvalidOperation


def parse_amount(value: str) -> int:
    """Convert a positive amount with at most two decimal places to cents."""
    try:
        amount = Decimal(value.strip())
    except InvalidOperation as error:
        raise ValueError("Enter a valid amount, for example 12.50.") from error

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if amount != amount.quantize(Decimal("0.01")):
        raise ValueError("Amount cannot have more than two decimal places.")

    return int(amount * 100)


def format_amount(amount_cents: int) -> str:
    return f"${Decimal(amount_cents) / 100:.2f}"
