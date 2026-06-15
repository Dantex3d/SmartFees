import tkinter as tk
from tkinter import ttk, messagebox
from models.student import get_student
from models.school import get_school
from db.connection import get_conn
from pdfs.statement import fees_statement_pdf
import os

class StatementView(ttk.Frame):
    def __init__(self, master, school_id):
        super().__init__(master)
        self.school_id = school_id

        ttk.Label(self, text="Fees Statement Viewer", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

        # Admission number input
        ttk.Label(self, text="Admission No").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.adm_no = ttk.Entry(self, width=30)
        self.adm_no.grid(row=1, column=1, padx=5, pady=5)

        # Search button
        ttk.Button(self, text="Search", command=self.search_student).grid(row=2, column=0, columnspan=2, pady=10)

        # Results area
        self.tree = ttk.Treeview(self, columns=("Year","Term","Due","Paid","Balance"), show="headings", height=8)
        for col in ("Year","Term","Due","Paid","Balance"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.grid(row=3, column=0, columnspan=2, padx=5, pady=5)

        # Generate PDF button
        ttk.Button(self, text="Generate PDF Statement", command=self.generate_pdf).grid(row=4, column=0, columnspan=2, pady=10)

        self.student = None
        self.term_fees = []
        self.payments = []

    def search_student(self):
        adm_no = self.adm_no.get().strip()
        if not adm_no:
            messagebox.showerror("Error", "Admission number required.")
            return

        student = get_student(adm_no, self.school_id)
        if not student:
            messagebox.showerror("Error", f"No student found with Admission No {adm_no}.")
            return

        self.student = student

        # Clear old results
        for i in self.tree.get_children():
            self.tree.delete(i)

        # Fetch term fees
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM TermFees WHERE admission_no=? AND school_id=?", (adm_no, self.school_id))
        self.term_fees = [dict(row) for row in cur.fetchall()]

        for tf in self.term_fees:
            self.tree.insert("", "end", values=(tf["year"], tf["term"], tf["amount_due"], tf["amount_paid"], tf["balance"]))

        # Fetch payments
        cur.execute("SELECT * FROM Payments WHERE admission_no=? AND school_id=?", (adm_no, self.school_id))
        self.payments = [dict(row) for row in cur.fetchall()]
        conn.close()

        messagebox.showinfo("Success", f"Loaded statement for {student['name']}.")

    def generate_pdf(self):
        if not self.student or not self.term_fees:
            messagebox.showerror("Error", "Search a student first.")
            return

        school = get_school(self.school_id)
        filename = f"statement_{self.student['admission_no']}.pdf"
        path = os.path.join(os.getcwd(), filename)

        fees_statement_pdf(school, self.student, self.term_fees, self.payments)
        messagebox.showinfo("PDF Generated", f"Statement saved as {filename}.")
