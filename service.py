"""Banking business logic. Every money movement is committed atomically."""
import hashlib
import hmac
import secrets
import sqlite3
from decimal import Decimal
from models import Customer, Account, Transaction
from exceptions import (
    AuthenticationError, DuplicateUserError, AccountNotFoundError,
    InsufficientFundsError, DuplicateAccountError, SameAccountTransferError
)
from validation import (
    validate_full_name, validate_username, validate_password,
    validate_amount, validate_account_number
)

class BankService:
    def __init__(self, database):
        self.db = database

    @staticmethod
    def _hash_password(password, salt=None):
        salt = salt or secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
        return salt.hex() + "$" + digest.hex()

    @staticmethod
    def _verify_password(password, stored):
        try:
            salt_hex, digest_hex = stored.split("$", 1)
            candidate = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 200_000
            ).hex()
            return hmac.compare_digest(candidate, digest_hex)
        except (ValueError, TypeError):
            return False

    def register(self, full_name, username, password):
        full_name = validate_full_name(full_name)
        username = validate_username(username)
        password = validate_password(password)
        try:
            with self.db.session() as conn:
                cur = conn.execute(
                    "INSERT INTO users(full_name, username, password_hash) VALUES (?, ?, ?)",
                    (full_name, username, self._hash_password(password))
                )
                return Customer(cur.lastrowid, full_name, username)
        except sqlite3.IntegrityError as exc:
            raise DuplicateUserError("That username is already registered.") from exc

    def login(self, username, password):
        username = str(username).strip()
        with self.db.session() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
        if not row or not self._verify_password(str(password), row["password_hash"]):
            raise AuthenticationError("Invalid username or password.")
        return Customer(row["id"], row["full_name"], row["username"])

    def create_account(self, owner_id, account_number):
        account_number = validate_account_number(account_number)
        try:
            with self.db.session() as conn:
                conn.execute(
                    "INSERT INTO accounts(account_number, owner_id, balance) VALUES (?, ?, '0.00')",
                    (account_number, owner_id)
                )
            return self.get_account(account_number, owner_id)
        except sqlite3.IntegrityError as exc:
            raise DuplicateAccountError("This account number is already in use.") from exc

    def get_account(self, account_number, owner_id=None):
        account_number = validate_account_number(account_number)
        with self.db.session() as conn:
            if owner_id is None:
                row = conn.execute("SELECT * FROM accounts WHERE account_number=?",
                                   (account_number,)).fetchone()
            else:
                row = conn.execute("SELECT * FROM accounts WHERE account_number=? AND owner_id=?",
                                   (account_number, owner_id)).fetchone()
        if not row:
            raise AccountNotFoundError("Account was not found or you do not have access.")
        return Account(row["account_number"], row["owner_id"],
                       Decimal(row["balance"]), row["created_at"])

    def list_accounts(self, owner_id):
        with self.db.session() as conn:
            rows = conn.execute(
                "SELECT * FROM accounts WHERE owner_id=? ORDER BY created_at DESC", (owner_id,)
            ).fetchall()
        return [Account(r["account_number"], r["owner_id"], Decimal(r["balance"]), r["created_at"])
                for r in rows]

    def _record(self, conn, kind, amount, source, destination, description):
        conn.execute(
            """INSERT INTO transactions
               (transaction_type, amount, source_account, destination_account, description)
               VALUES (?, ?, ?, ?, ?)""",
            (kind, str(amount), source, destination, description)
        )

    def deposit(self, account_number, owner_id, amount):
        amount = validate_amount(amount)
        account_number = validate_account_number(account_number)
        with self.db.session() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT balance FROM accounts WHERE account_number=? AND owner_id=?",
                (account_number, owner_id)
            ).fetchone()
            if not row:
                raise AccountNotFoundError("Account was not found or you do not have access.")
            new_balance = Decimal(row["balance"]) + amount
            conn.execute("UPDATE accounts SET balance=? WHERE account_number=?",
                         (str(new_balance), account_number))
            self._record(conn, "DEPOSIT", amount, None, account_number, "Cash deposit")
        return new_balance

    def withdraw(self, account_number, owner_id, amount):
        amount = validate_amount(amount)
        account_number = validate_account_number(account_number)
        with self.db.session() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT balance FROM accounts WHERE account_number=? AND owner_id=?",
                (account_number, owner_id)
            ).fetchone()
            if not row:
                raise AccountNotFoundError("Account was not found or you do not have access.")
            balance = Decimal(row["balance"])
            if amount > balance:
                raise InsufficientFundsError("Insufficient balance for this withdrawal.")
            new_balance = balance - amount
            conn.execute("UPDATE accounts SET balance=? WHERE account_number=?",
                         (str(new_balance), account_number))
            self._record(conn, "WITHDRAWAL", amount, account_number, None, "Cash withdrawal")
        return new_balance

    def transfer(self, source, destination, owner_id, amount):
        amount = validate_amount(amount)
        source = validate_account_number(source)
        destination = validate_account_number(destination)
        if source == destination:
            raise SameAccountTransferError("Source and destination accounts must be different.")
        with self.db.session() as conn:
            conn.execute("BEGIN IMMEDIATE")
            src = conn.execute(
                "SELECT balance FROM accounts WHERE account_number=? AND owner_id=?",
                (source, owner_id)
            ).fetchone()
            dst = conn.execute("SELECT account_number FROM accounts WHERE account_number=?",
                               (destination,)).fetchone()
            if not src:
                raise AccountNotFoundError("Source account was not found or you do not have access.")
            if not dst:
                raise AccountNotFoundError("Destination account was not found.")
            balance = Decimal(src["balance"])
            if amount > balance:
                raise InsufficientFundsError("Insufficient balance for this transfer.")
            conn.execute("UPDATE accounts SET balance=? WHERE account_number=?",
                         (str(balance - amount), source))
            dst_balance_row = conn.execute(
                "SELECT balance FROM accounts WHERE account_number=?", (destination,)
            ).fetchone()
            destination_balance = Decimal(dst_balance_row["balance"]) + amount
            conn.execute("UPDATE accounts SET balance=? WHERE account_number=?",
                         (str(destination_balance), destination))
            self._record(conn, "TRANSFER_OUT", amount, source, destination, "Account transfer")
            self._record(conn, "TRANSFER_IN", amount, source, destination, "Account transfer")
        return self.get_account(source, owner_id).balance

    def transaction_history(self, account_number, owner_id, limit=100):
        account = self.get_account(account_number, owner_id)
        with self.db.session() as conn:
            rows = conn.execute(
                """SELECT * FROM transactions
                   WHERE source_account=? OR destination_account=?
                   ORDER BY id DESC LIMIT ?""",
                (account.account_number, account.account_number, int(limit))
            ).fetchall()
        return [Transaction(r["id"], r["transaction_type"], Decimal(r["amount"]),
                            r["source_account"], r["destination_account"],
                            r["description"], r["created_at"]) for r in rows]

    def dashboard_summary(self, owner_id):
        accounts = self.list_accounts(owner_id)
        return {"account_count": len(accounts),
                "total_balance": sum((a.balance for a in accounts), Decimal("0.00"))}
