"""Simple data models used by the application."""
from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class Customer:
    user_id: int
    full_name: str
    username: str

@dataclass(frozen=True)
class Account:
    account_number: str
    owner_id: int
    balance: Decimal
    created_at: str

@dataclass(frozen=True)
class Transaction:
    transaction_id: int
    transaction_type: str
    amount: Decimal
    source_account: str | None
    destination_account: str | None
    description: str
    created_at: str
