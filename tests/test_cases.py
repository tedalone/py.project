"""Automated unit tests using temporary SQLite databases."""
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from database import Database
from service import BankService
from exceptions import (
    ValidationError, AuthenticationError, InsufficientFundsError,
    AccountNotFoundError, DuplicateUserError, SameAccountTransferError
)

class BankSystemTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.temp_dir.name) / "test_bank.db")
        self.service = BankService(self.db)
        self.customer = self.service.register("Test Customer", "test_user", "Pass12345")
        self.service.create_account(self.customer.user_id, "1234567890")
        self.service.create_account(self.customer.user_id, "0987654321")
        # A second customer owns the receiving account in transfer test.
        self.other = self.service.register("Other Customer", "other_user", "Other12345")
        self.service.create_account(self.other.user_id, "1111111111")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_register_and_login(self):
        logged_in = self.service.login("test_user", "Pass12345")
        self.assertEqual(logged_in.user_id, self.customer.user_id)

    def test_wrong_password_rejected(self):
        with self.assertRaises(AuthenticationError):
            self.service.login("test_user", "wrongpass1")

    def test_duplicate_username_rejected(self):
        with self.assertRaises(DuplicateUserError):
            self.service.register("Another Person", "test_user", "Another123")

    def test_invalid_amount_rejected(self):
        with self.assertRaises(ValidationError):
            self.service.deposit("1234567890", self.customer.user_id, "-5")

    def test_deposit(self):
        balance = self.service.deposit("1234567890", self.customer.user_id, "250.50")
        self.assertEqual(balance, Decimal("250.50"))

    def test_withdrawal_and_insufficient_funds(self):
        self.service.deposit("1234567890", self.customer.user_id, "100")
        balance = self.service.withdraw("1234567890", self.customer.user_id, "40")
        self.assertEqual(balance, Decimal("60.00"))
        with self.assertRaises(InsufficientFundsError):
            self.service.withdraw("1234567890", self.customer.user_id, "100")

    def test_transfer(self):
        self.service.deposit("1234567890", self.customer.user_id, "100")
        source_balance = self.service.transfer(
            "1234567890", "1111111111", self.customer.user_id, "30"
        )
        self.assertEqual(source_balance, Decimal("70.00"))
        self.assertEqual(self.service.get_account("1111111111").balance, Decimal("30.00"))

    def test_transfer_to_same_account_rejected(self):
        with self.assertRaises(SameAccountTransferError):
            self.service.transfer("1234567890", "1234567890", self.customer.user_id, "1")

    def test_account_access_control(self):
        with self.assertRaises(AccountNotFoundError):
            self.service.get_account("1111111111", self.customer.user_id)

    def test_transaction_history(self):
        self.service.deposit("1234567890", self.customer.user_id, "15")
        history = self.service.transaction_history("1234567890", self.customer.user_id)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].transaction_type, "DEPOSIT")

if __name__ == "__main__":
    unittest.main(verbosity=2)
