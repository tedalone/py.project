# Project Report: Bank Management System

## 1. Introduction
The Bank Management System is a Python desktop application designed as an educational simulation. It demonstrates modular programming, database operations, validation, exception handling, and concurrency.

## 2. Objectives
- Build a modular Python application with a graphical interface.
- Store customer, account, and transaction records in SQLite.
- Implement common banking operations in a controlled demo environment.
- Apply validation and custom exception handling.
- Demonstrate background I/O work using threads.
- Verify important behavior using automated tests.

## 3. Scope
The system supports customer registration, login, account creation, balance inquiry, deposits, withdrawals, transfers, and transaction history. It is not connected to a real financial institution and must use fictional data.

## 4. Tools and Technologies
Python 3.10+, Tkinter, SQLite, `decimal`, `threading`/`concurrent.futures`, and `unittest`.

## 5. System Design
The application is divided into validation, models, service, exceptions, database, GUI, and thread-management modules. The GUI calls service methods; the service applies business rules and accesses SQLite through the database module.

## 6. Exception Handling
The project uses input validation, custom exceptions, and specific error handling. Database sessions commit successful operations, roll back failures, and close connections.

## 7. Concurrency
Transaction history is loaded in a background worker because database access is I/O-bound. Tkinter updates are scheduled on the main thread. A thread manager coordinates worker submission and shutdown.

## 8. Testing
Automated tests use `unittest` and a temporary SQLite database. They cover successful operations and expected failure conditions. Run:

```bash
python -m unittest discover -s tests -v
```

## 9. Limitations
This is a learning prototype, not production banking software. It does not integrate with payment networks, external banks, identity verification, or regulatory systems.

## 10. Conclusion
The project combines core Python programming with exception handling, database management, GUI development, concurrency, and automated testing in one practical application.
