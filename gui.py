"""Tkinter graphical interface for the educational Bank Management System."""
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal
from service import BankService
from exceptions import BankError
from thread_manager import ThreadManager

class BankGUI:
    def __init__(self, root, service):
        self.root = root
        self.service = service
        self.threads = ThreadManager()
        self.customer = None
        self.root.title("Bank Management System")
        self.root.geometry("850x600")
        self.root.minsize(760, 520)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.show_login()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def field(self, parent, label, show=None):
        ttk.Label(parent, text=label).pack(anchor="w", pady=(8, 2))
        entry = ttk.Entry(parent, show=show, width=34)
        entry.pack(anchor="w")
        return entry

    def show_login(self):
        self.clear()
        frame = ttk.Frame(self.root, padding=30)
        frame.pack(expand=True)
        ttk.Label(frame, text="BANK MANAGEMENT SYSTEM",
                  font=("Arial", 19, "bold")).pack(pady=(0, 18))
        self.login_user = self.field(frame, "Username")
        self.login_pass = self.field(frame, "Password", show="*")
        ttk.Button(frame, text="Login", command=self.login).pack(fill="x", pady=12)
        ttk.Button(frame, text="Create new customer account",
                   command=self.show_register).pack(fill="x")

    def show_register(self):
        self.clear()
        frame = ttk.Frame(self.root, padding=30)
        frame.pack(expand=True)
        ttk.Label(frame, text="Customer Registration", font=("Arial", 17, "bold")).pack()
        self.reg_name = self.field(frame, "Full name")
        self.reg_user = self.field(frame, "Username")
        self.reg_pass = self.field(frame, "Password (minimum 8 characters)", show="*")
        ttk.Button(frame, text="Register", command=self.register).pack(fill="x", pady=12)
        ttk.Button(frame, text="Back to login", command=self.show_login).pack(fill="x")

    def register(self):
        try:
            customer = self.service.register(self.reg_name.get(), self.reg_user.get(),
                                             self.reg_pass.get())
            messagebox.showinfo("Registration", f"Registration successful for {customer.full_name}. Please log in.")
            self.show_login()
        except BankError as exc:
            messagebox.showerror("Registration error", str(exc))

    def login(self):
        try:
            self.customer = self.service.login(self.login_user.get(), self.login_pass.get())
            self.show_dashboard()
        except BankError as exc:
            messagebox.showerror("Login failed", str(exc))

    def show_dashboard(self):
        self.clear()
        top = ttk.Frame(self.root, padding=12)
        top.pack(fill="x")
        ttk.Label(top, text=f"Welcome, {self.customer.full_name}",
                  font=("Arial", 16, "bold")).pack(side="left")
        ttk.Button(top, text="Logout", command=self.logout).pack(side="right")
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=8)
        self.home_tab = ttk.Frame(self.tabs, padding=15)
        self.account_tab = ttk.Frame(self.tabs, padding=15)
        self.transaction_tab = ttk.Frame(self.tabs, padding=15)
        self.tabs.add(self.home_tab, text="Overview")
        self.tabs.add(self.account_tab, text="Accounts & Operations")
        self.tabs.add(self.transaction_tab, text="Transaction History")
        self.build_home()
        self.build_operations()
        self.build_history()

    def build_home(self):
        summary = self.service.dashboard_summary(self.customer.user_id)
        ttk.Label(self.home_tab, text="Account Overview",
                  font=("Arial", 16, "bold")).pack(anchor="w", pady=8)
        ttk.Label(self.home_tab, text=f"Number of accounts: {summary['account_count']}",
                  font=("Arial", 12)).pack(anchor="w", pady=4)
        ttk.Label(self.home_tab, text=f"Combined balance: {summary['total_balance']:.2f} ETB",
                  font=("Arial", 12)).pack(anchor="w", pady=4)
        ttk.Label(self.home_tab, text="This is a learning simulation. No real money is held.",
                  foreground="gray").pack(anchor="w", pady=20)
        ttk.Button(self.home_tab, text="Refresh overview", command=self.refresh_home).pack(anchor="w")

    def refresh_home(self):
        for widget in self.home_tab.winfo_children():
            widget.destroy()
        self.build_home()

    def build_operations(self):
        ttk.Label(self.account_tab, text="Create account (10-digit number)").pack(anchor="w")
        self.new_account = ttk.Entry(self.account_tab, width=25)
        self.new_account.pack(anchor="w", pady=4)
        ttk.Button(self.account_tab, text="Create account",
                   command=self.create_account).pack(anchor="w", pady=4)
        ttk.Separator(self.account_tab).pack(fill="x", pady=12)
        ttk.Label(self.account_tab, text="Account number").pack(anchor="w")
        self.op_account = ttk.Entry(self.account_tab, width=25)
        self.op_account.pack(anchor="w", pady=4)
        ttk.Label(self.account_tab, text="Amount (ETB)").pack(anchor="w")
        self.op_amount = ttk.Entry(self.account_tab, width=25)
        self.op_amount.pack(anchor="w", pady=4)
        buttons = ttk.Frame(self.account_tab)
        buttons.pack(anchor="w", pady=8)
        ttk.Button(buttons, text="Check balance", command=self.check_balance).pack(side="left", padx=3)
        ttk.Button(buttons, text="Deposit", command=self.deposit).pack(side="left", padx=3)
        ttk.Button(buttons, text="Withdraw", command=self.withdraw).pack(side="left", padx=3)
        ttk.Separator(self.account_tab).pack(fill="x", pady=12)
        ttk.Label(self.account_tab, text="Transfer destination account").pack(anchor="w")
        self.destination = ttk.Entry(self.account_tab, width=25)
        self.destination.pack(anchor="w", pady=4)
        ttk.Button(self.account_tab, text="Transfer", command=self.transfer).pack(anchor="w", pady=5)
        self.accounts_label = ttk.Label(self.account_tab, text="")
        self.accounts_label.pack(anchor="w", pady=8)
        self.refresh_accounts_label()

    def refresh_accounts_label(self):
        accounts = self.service.list_accounts(self.customer.user_id)
        content = "Your accounts: " + (", ".join(a.account_number for a in accounts) if accounts else "None yet")
        self.accounts_label.config(text=content)

    def create_account(self):
        try:
            self.service.create_account(self.customer.user_id, self.new_account.get())
            messagebox.showinfo("Success", "Bank account created.")
            self.new_account.delete(0, "end")
            self.refresh_accounts_label()
            self.refresh_home()
        except BankError as exc:
            messagebox.showerror("Account error", str(exc))

    def _operation_values(self):
        return self.op_account.get().strip(), self.op_amount.get().strip()

    def check_balance(self):
        try:
            account, _ = self._operation_values()
            result = self.service.get_account(account, self.customer.user_id)
            messagebox.showinfo("Balance", f"Available balance: {result.balance:.2f} ETB")
        except BankError as exc:
            messagebox.showerror("Balance error", str(exc))

    def deposit(self):
        try:
            account, amount = self._operation_values()
            balance = self.service.deposit(account, self.customer.user_id, amount)
            messagebox.showinfo("Deposit", f"Deposit successful. New balance: {balance:.2f} ETB")
            self.refresh_home()
        except BankError as exc:
            messagebox.showerror("Deposit error", str(exc))

    def withdraw(self):
        try:
            account, amount = self._operation_values()
            balance = self.service.withdraw(account, self.customer.user_id, amount)
            messagebox.showinfo("Withdrawal", f"Withdrawal successful. New balance: {balance:.2f} ETB")
            self.refresh_home()
        except BankError as exc:
            messagebox.showerror("Withdrawal error", str(exc))

    def transfer(self):
        try:
            source, amount = self._operation_values()
            balance = self.service.transfer(source, self.destination.get(),
                                            self.customer.user_id, amount)
            messagebox.showinfo("Transfer", f"Transfer completed. Source balance: {balance:.2f} ETB")
            self.refresh_home()
        except BankError as exc:
            messagebox.showerror("Transfer error", str(exc))

    def build_history(self):
        ttk.Label(self.transaction_tab, text="Select account number").pack(anchor="w")
        self.history_account = ttk.Entry(self.transaction_tab, width=25)
        self.history_account.pack(anchor="w", pady=5)
        ttk.Button(self.transaction_tab, text="Load history",
                   command=self.load_history).pack(anchor="w", pady=5)
        columns = ("id", "type", "amount", "source", "destination", "date")
        self.history_tree = ttk.Treeview(self.transaction_tab, columns=columns,
                                         show="headings", height=14)
        headings = {"id":"ID", "type":"Type", "amount":"Amount",
                    "source":"From", "destination":"To", "date":"Date"}
        for col, label in headings.items():
            self.history_tree.heading(col, text=label)
            self.history_tree.column(col, width=115)
        self.history_tree.pack(fill="both", expand=True, pady=8)

    def load_history(self):
        account = self.history_account.get().strip()
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        # Database work runs in a worker thread; Tk widgets are updated on the UI thread.
        future = self.threads.submit(self.service.transaction_history,
                                     account, self.customer.user_id)
        def poll():
            if not future.done():
                self.root.after(100, poll)
                return
            try:
                records = future.result()
                for tx in records:
                    self.history_tree.insert("", "end", values=(
                        tx.transaction_id, tx.transaction_type, f"{tx.amount:.2f}",
                        tx.source_account or "-", tx.destination_account or "-", tx.created_at
                    ))
            except BankError as exc:
                messagebox.showerror("History error", str(exc))
            except Exception:
                messagebox.showerror("History error", "Unable to load transaction history.")
        self.root.after(100, poll)

    def logout(self):
        self.customer = None
        self.show_login()

    def close(self):
        self.threads.shutdown()
        self.root.destroy()
