"""Application-specific exceptions for the Bank Management System."""

class BankError(Exception):
    """Base class for expected banking errors."""

class ValidationError(BankError):
    pass

class AuthenticationError(BankError):
    pass

class AccountNotFoundError(BankError):
    pass

class InsufficientFundsError(BankError):
    pass

class DuplicateUserError(BankError):
    pass

class DuplicateAccountError(BankError):
    pass

class SameAccountTransferError(BankError):
    pass
