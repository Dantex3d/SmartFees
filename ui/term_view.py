import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime
from models.term import get_term, get_current_term, close_term, update_term

class TermForm(ttk.Frame):
    def __init__(self, master, school_id, year=None):
        super().__init__(master)
        self.school_id = school_id
        # Dynamic year: if not provided, use current year
        self.year = year or datetime.now().year

        ttk.Label(self, text="Term Management", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

        # Select term
        ttk.Label(self, text="Select Term").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.term_var = tk.IntVar(value=1)
        self.term_dropdown = ttk.Combobox(self, textvariable=self.term_var,
                                          values=[1, 2, 3], state="readonly", width=10)
        self.term_dropdown.grid(row=1, column=1, padx=5, pady=5)

        # Opening date
        ttk.Label(self, text="Opening Date").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.open_date = DateEntry(self, width=20, date_pattern='yyyy-mm-dd')
        self.open_date.grid(row=2, column=1, padx=5, pady=5)

        # Closing date
        ttk.Label(self, text="Closing Date").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.close_date = DateEntry(self, width=20, date_pattern='yyyy-mm-dd')
        self.close_date.grid(row=3, column=1, padx=5, pady=5)

        # Next opening date
        ttk.Label(self, text="Next Term Opening").grid(row=4, column=0, padx=5, pady=5, sticky="e")
        self.next_open_date = DateEntry(self, width=20, date_pattern='yyyy-mm-dd')
        self.next_open_date.grid(row=4, column=1, padx=5, pady=5)

        # Next closing date
        ttk.Label(self, text="Next Term Closing").grid(row=5, column=0, padx=5, pady=5, sticky="e")
        self.next_close_date = DateEntry(self, width=20, date_pattern='yyyy-mm-dd')
        self.next_close_date.grid(row=5, column=1, padx=5, pady=5)

        # Buttons
        ttk.Button(self, text="Load Term", command=self.load_term_action).grid(row=6, column=0, columnspan=2, pady=10)
        ttk.Button(self, text="Close Term", command=self.close_term_action).grid(row=7, column=0, columnspan=2, pady=10)
        ttk.Button(self, text="Edit Term", command=self.edit_term_action).grid(row=8, column=0, columnspan=2, pady=10)

        # Current term info
        self.status_label = ttk.Label(self, text="", font=("Segoe UI", 11))
        self.status_label.grid(row=9, column=0, columnspan=2, pady=10)
        self.refresh_status()

    def refresh_status(self):
        term = get_current_term(self.school_id)
        if term:
            self.status_label.config(
                text=f"Active Term: Year {term['year']} Term {term['term']} "
                     f"({term['open_date']} → {term['close_date']})"
            )
        else:
            self.status_label.config(text="No active term detected")

    def load_term_action(self):
        try:
            term_no = int(self.term_var.get())
            term = get_term(self.school_id, self.year, term_no)
            if term:
                open_date = datetime.strptime(term['open_date'], "%Y-%m-%d").date()
                close_date = datetime.strptime(term['close_date'], "%Y-%m-%d").date()
                self.open_date.set_date(open_date)
                self.close_date.set_date(close_date)
                self.status_label.config(
                    text=f"Loaded Term {term['term']} (Year {term['year']}): "
                         f"{term['open_date']} → {term['close_date']}"
                )
            else:
                messagebox.showinfo("Info", f"No data found for Term {term_no} in Year {self.year}.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def close_term_action(self):
        try:
            term = int(self.term_var.get())

            # Validation
            if self.close_date.get_date() <= self.open_date.get_date():
                messagebox.showerror("Error", "Closing date must be after opening date.")
                return
            if self.next_open_date.get_date() <= self.close_date.get_date():
                messagebox.showerror("Error", "Next opening date must be after current closing date.")
                return

            close_term(
                self.school_id,
                self.year,
                term,
                self.close_date.get_date().strftime("%Y-%m-%d"),
                self.next_open_date.get_date().strftime("%Y-%m-%d"),
                self.next_close_date.get_date().strftime("%Y-%m-%d")
            )
            messagebox.showinfo("Success", f"✅ Term {term} closed and next term scheduled successfully.")
            self.refresh_status()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def edit_term_action(self):
        try:
            term = int(self.term_var.get())
            update_term(
                self.school_id,
                self.year,
                term,
                new_open_date=self.open_date.get_date().strftime("%Y-%m-%d"),
                new_close_date=self.close_date.get_date().strftime("%Y-%m-%d")
            )
            messagebox.showinfo("Success", f"✅ Term {term} dates updated successfully.")
            self.refresh_status()
        except Exception as e:
            messagebox.showerror("Error", str(e))
