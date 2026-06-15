from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import os, subprocess

from models.payment import record_payment
from models.student import get_student


class PaymentForm(ttk.Frame):
    def __init__(self, master, school_id, year, logged_user):
        super().__init__(master)

        self.school_id = school_id
        self.year = year
        self.logged_user = logged_user
        self.student_info = None
        self.last_receipt_path = None  # ✅ store last generated receipt

        ttk.Label(self, text="Record Payment", font=("Segoe UI", 16, "bold")).grid(
            row=0, column=0, columnspan=2, pady=10
        )

        ttk.Label(self, text="Admission No").grid(row=1, column=0, sticky="e")
        self.adm_no = ttk.Entry(self, width=30)
        self.adm_no.grid(row=1, column=1)
        self.adm_no.bind("<FocusOut>", self.fetch_student)

        ttk.Label(self, text="Term").grid(row=2, column=0, sticky="e")
        self.term = ttk.Combobox(self, values=[1, 2, 3], state="readonly")
        self.term.grid(row=2, column=1)
        self.term.current(0)

        ttk.Label(self, text="Method").grid(row=3, column=0, sticky="e")
        self.method = ttk.Combobox(
            self, values=["Cash", "Bank", "MPesa"], state="readonly"
        )
        self.method.grid(row=3, column=1)
        self.method.current(0)

        ttk.Label(self, text="Reference").grid(row=4, column=0, sticky="e")
        self.reference = ttk.Entry(self, width=30)
        self.reference.grid(row=4, column=1)

        ttk.Label(self, text="Amount").grid(row=5, column=0, sticky="e")
        self.amount = ttk.Entry(self, width=30)
        self.amount.grid(row=5, column=1)

        self.student_label = ttk.Label(self, text="")
        self.student_label.grid(row=6, column=0, columnspan=2)

        ttk.Button(self, text="Record Payment", command=self.save_payment).grid(
            row=7, column=0, columnspan=2, pady=10
        )

        # ✅ New "View Receipts" button
        ttk.Button(self, text="View Receipts", command=self.view_receipts).grid(
            row=8, column=0, columnspan=2, pady=5
        )

    # -----------------------------
    def fetch_student(self, event=None):
        adm = self.adm_no.get().strip()
        if not adm:
            return

        student = get_student(adm, self.school_id)
        if student:
            self.student_info = student
            self.student_label.config(
                text=f"{student['name']} | Class: {student['class_name']} | Type: {student['student_type']}"
            )
        else:
            self.student_label.config(text="Student not found")
            self.student_info = None

    # -----------------------------
    def save_payment(self):
        if not self.student_info:
            messagebox.showerror("Error", "Please enter a valid admission number.")
            return

        try:
            amount = float(self.amount.get().strip())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount.")
            return  

        try:
            result = record_payment(
                school_id=self.school_id,
                adm_no=self.student_info["admission_no"],
                year=self.year,
                term=int(self.term.get()),
                method=self.method.get(),
                amount=amount,
                reference=self.reference.get().strip() or None,
                served_by=self.logged_user["username"]
            )
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        # ✅ Receipt handling
        try:
            receipt_path = result["receipt_path"]
            self.last_receipt_path = receipt_path  # store last receipt
            abs_path = os.path.abspath(receipt_path)

            messagebox.showinfo(
                "Success",
                f"Payment recorded successfully.\nReceipt saved at:\n{abs_path}"
            )

            # Auto-open the PDF receipt
            try:
                if os.name == "nt":  # Windows
                    os.startfile(abs_path)
                elif os.name == "posix":  # Linux/Mac
                    subprocess.Popen(["xdg-open", abs_path])
            except Exception as e:
                messagebox.showinfo(
                    "Receipt Saved",
                    f"Receipt saved at:\n{abs_path}\n\nOpen manually if auto-open fails.\nError: {e}"
                )
        except Exception as e:
            messagebox.showerror("Receipt Error", f"Payment saved but receipt failed:\n{e}")

        self.clear_form()

    # -----------------------------
    def clear_form(self):
        self.adm_no.delete(0, tk.END)
        self.reference.delete(0, tk.END)
        self.amount.delete(0, tk.END)
        self.student_label.config(text="")
        self.student_info = None

    # -----------------------------
    def view_receipts(self):
        """Open the receipts folder or last receipt in default file browser."""
        receipts_dir = os.path.abspath("receipts")

        if self.last_receipt_path and os.path.exists(self.last_receipt_path):
            # Open the last generated receipt directly
            abs_path = os.path.abspath(self.last_receipt_path)
            try:
                if os.name == "nt":
                    os.startfile(abs_path)
                elif os.name == "posix":
                    subprocess.Popen(["xdg-open", abs_path])
            except Exception as e:
                messagebox.showinfo("View Receipts", f"Open manually:\n{abs_path}\nError: {e}")
        else:
            # Open the receipts folder
            if os.path.exists(receipts_dir):
                try:
                    if os.name == "nt":
                        os.startfile(receipts_dir)
                    elif os.name == "posix":
                        subprocess.Popen(["xdg-open", receipts_dir])
                except Exception as e:
                    messagebox.showinfo("View Receipts", f"Open manually:\n{receipts_dir}\nError: {e}")
            else:
                messagebox.showerror("View Receipts", "Receipts folder not found.")
