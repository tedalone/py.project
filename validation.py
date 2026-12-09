"""Input validation helpers. These functions raise ValidationError on bad data."""
import re
from decimal import Decimal, InvalidOperation
from exceptions import ValidationError

def validate_full_name(value):
    value = str(value).strip()
    if len(value) < 2 or len(value) > 80:
        raise ValidationError("Name must contain 2 to 80 characters.")
    if not re.fullmatch(r"[A-Za-z][A-Za-z .'-]*", value):
        raise ValidationError("Use letters, spaces, apostrophes, periods or hyphens in the name.")
    return value

def validate_username(value):
    value = str(value).strip()
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,19}", value):
        raise ValidationError("Username must be 4-20 characters and use letters, numbers or underscore.")
    return value

def validate_password(value):
    value = str(value)
    if len(value) < 8 or len(value) > 128:
        raise ValidationError("Password must be at least 8 characters.")
    if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
        raise ValidationError("Password must contain at least one letter and one number.")
    return value

def validate_amount(value):
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValidationError("Enter a valid numeric amount.")
    if not amount.is_finite() or amount <= 0:
        raise ValidationError("Amount must be greater than zero.")
    if amount.as_tuple().exponent < -2:
        raise ValidationError("Amount can have no more than two decimal places.")
    if amount > Decimal("1000000000"):
        raise ValidationError("Amount exceeds the permitted demo limit.")
    return amount.quantize(Decimal("0.01"))

def validate_account_number(value):
    value = str(value).strip()
    if not re.fullmatch(r"\d{10}", value):
        raise ValidationError("Account number must contain exactly 10 digits.")
    return value
