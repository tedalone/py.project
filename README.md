
# Bank Management System

An educational Python Advanced Programming project demonstrating input validation, custom exception handling, SQLite database operations, Tkinter GUI development, automated testing, and multithreading.

> **Important:** This is a classroom simulation. It does not connect to a real bank, process real payments, or store real financial information. Use sample data only.

## 1. Requirements

- Python 3.10 or newer
- Tkinter (usually included with Python)
- SQLite (included with Python)
- No third-party packages are required unless listed in requirements.txt.

## 2. Project Structure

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

## 3. Run the Application

Open PowerShell in the project directory.

Install dependencies:

```powershell
py -m pip install -r requirements.txt
```

Run the application:

```powershell
py main.py
```

Register a customer, log in, create an account using a unique 10-digit account number, and test deposits, withdrawals, transfers, balance inquiries, and transaction history.

The SQLite database is created automatically in the `data/` directory.

## 4. Run Automated Tests

Execute:

```powershell
py -m unittest discover -s tests -v
```

The tests should use a temporary database to avoid modifying the application's demonstration database.

## 5. Main Components and Responsibilities

- **validation.py:** Validates customer names, usernames, passwords, account numbers, and monetary amounts.
- **exceptions.py:** Defines custom application-specific exceptions.
- **models.py:** Represents customers, bank accounts, and transactions.
- **database.py:** Creates SQLite tables and manages database connections.
- **service.py:** Implements business logic and database operations.
- **gui.py:** Provides the graphical user interface using Tkinter.
- **main.py:** Serves as the application's entry point.
- **thread_manager.py:** Manages background tasks using ThreadPoolExecutor and thread synchronization.
- **tests/test_cases.py:** Contains automated unit tests.
- **requirements.txt:** Lists the project's external dependencies.

## 6. Course Concepts Demonstrated

### 6.1 Exception Handling (Chapter 2)

The project demonstrates exception handling through:

- try and except blocks.
- Custom exception classes.
- Input validation.
- Database error handling.
- Safe resource management using context managers.

These techniques improve reliability and help prevent unexpected application crashes.

### 6.2 Concurrency and Parallelism (Chapter 3)

The project demonstrates concurrency through:

- ThreadPoolExecutor for background tasks.
- Thread synchronization using locks.
- Background transaction-history loading.
- Tkinter's after() method for safely updating GUI components from the main thread.
- SQLite transactions to maintain data consistency.

Multithreading allows the graphical interface to remain responsive while background operations are running.

## 7. Security and Data Integrity

The application demonstrates basic security practices:

- Passwords are stored using salted PBKDF2-HMAC-SHA256 hashing.
- SQL queries use parameterized statements to reduce SQL injection risks.
- Customers can access only their own accounts through the service layer.
- Deposits, withdrawals, and transfers use database transactions.
- Monetary values are validated and represented using Decimal.
- Account numbers must be unique.
- Transfers validate account ownership and destination availability.
- Insufficient funds are handled through appropriate exceptions.

> This project is an educational simulation, not production banking software. Real financial systems require professional security reviews, regulatory compliance, audit controls, and robust operational protections.

## 8. Suggested Demonstration

1. Register a new customer.
2. Log in using the registered credentials.
3. Create a bank account.
4. Deposit 500 ETB.
5. Withdraw 100 ETB.
6. Transfer 50 ETB to another customer's account.
7. Check account balances.
8. View transaction history.
9. Demonstrate invalid amounts and incorrect passwords.
10. Demonstrate duplicate account numbers and insufficient funds.
11. Run the automated unit tests.

## 9. Conclusion

The Bank Management System demonstrates practical applications of advanced Python programming concepts, including object-oriented programming, exception handling, database management, GUI development, automated testing, concurrency, and basic security practices.

The project provides an educational foundation for understanding how different Python programming concepts work together in a structured software application.

---

**Project:** Bank Management System  
**Language:** Python  
**Database:** SQLite  
**GUI Framework:** Tkinter  
**Testing Framework:** unittest
