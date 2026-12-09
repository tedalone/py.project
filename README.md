# Bank Management System

An educational Python Advanced Programming project demonstrating validation,
custom exception handling, SQLite database operations, Tkinter GUI, automated
testing, and multithreading.

> **Important:** This is a classroom simulation. It does not connect to a real
> bank, process real payments, or store real financial information. Use sample
> data only.

## 1. Requirements

- Python 3.10 or newer
- Tkinter (usually included with standard Python installations)
- SQLite (included with Python)
- No third-party packages are required.

## 2. Project structure

```text
Bank_Management_System/
├── main.py
├── validation.py
├── models.py
├── service.py
├── exceptions.py
├── database.py
├── gui.py
├── thread_manager.py
├── tests/
│   ├── __init__.py
│   └── test_cases.py
├── data/
├── requirements.txt
└── README.md
```

## 3. Run the application

Open a terminal in this folder:

```bash
python main.py
```

Register a customer, log in, create an account using a unique 10-digit number,
then try deposits, withdrawals, transfers, balance inquiries, and transaction
history. The SQLite database is created automatically at `data/bank.db`.

## 4. Run tests

```bash
python -m unittest discover -s tests -v
```

Tests use a temporary database, so they do not modify the application's demo
database.

## 5. Main design decisions

- `validation.py` checks names, usernames, passwords, account numbers, and
  positive monetary amounts.
- `exceptions.py` defines meaningful application-specific exceptions.
- `models.py` represents customers, accounts, and transactions.
- `database.py` creates SQLite tables and manages database connections.
- `service.py` contains business rules and parameterized SQL statements.
- `gui.py` provides the Tkinter interface.
- `thread_manager.py` manages background work with `ThreadPoolExecutor` and a
  lock. The GUI uses Tkinter's `after()` to update widgets on the main thread.
- `tests/test_cases.py` checks success and failure paths.

## 6. Course concepts demonstrated

### Exception handling (Chapter 2)
The project uses `try/except` in GUI operations, custom exceptions, and
validation functions that raise exceptions. User-facing messages are concise
and do not reveal passwords or database internals. Database connections use
context managers to ensure cleanup.

### Concurrency and parallelism (Chapter 3)
Transaction-history loading is an I/O-bound task, so it runs in a background
worker thread. The GUI remains responsive while the query runs. A lock protects
thread-manager shutdown/submission state. SQLite write operations use
`BEGIN IMMEDIATE` transactions to serialize money updates and avoid lost
updates. This project uses threading for I/O work; it does not need
multiprocessing for its small database workload.

## 7. Security and correctness notes

- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, not plain text.
- SQL values are passed using placeholders, not string concatenation.
- Each customer can access only their own accounts through the service layer.
- Deposits, withdrawals, and transfers use database transactions.
- Amounts are validated and represented using `Decimal` in application logic.
- Transfer destinations must exist; the source must belong to the logged-in
  customer.
- This is not production banking software. Production systems need professional
  security review, audit controls, backups, regulatory compliance, and stronger
  operational protections.

## 8. Suggested demonstration sequence

1. Register a customer and log in.
2. Create account `1234567890`.
3. Create a second customer and a receiving account `1111111111`.
4. Deposit 500 ETB into the first account.
5. Withdraw 100 ETB.
6. Transfer 50 ETB to the receiving account.
7. Check balances and transaction history.
8. Demonstrate invalid amount, incorrect password, duplicate account number,
   and insufficient funds handling.
9. Run the unit tests.
