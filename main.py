"""Application entry point."""
import tkinter as tk
from database import Database
from service import BankService
from gui import BankGUI

def main():
    database = Database()
    service = BankService(database)
    root = tk.Tk()
    BankGUI(root, service)
    root.mainloop()

if __name__ == "__main__":
    main()
