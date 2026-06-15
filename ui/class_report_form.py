# 3. CREATE UI FORM → `ui/class_report_form.py`
import os
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.filedialog import asksaveasfilename

from models.classes import get_classes_for_dropdown
from models.reports import get_class_financial_report
from pdfs.class_financial_report import class_financial_report_pdf


class ClassReportForm(ttk.Frame):
    def __init__(self, parent, school_id, year):
        super().__init__(parent)

        self.school_id = school_id
        self.year = year
        self.last_report_path = None

        ttk.Label(
            self,
            text="Class Financial Reports",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=15)

        form = ttk.Frame(self)
        form.pack(pady=10)

        # -------------------------------------------------
        # CLASS
        # -------------------------------------------------
        ttk.Label(form, text="Select Class").grid(row=0, column=0, padx=5, pady=5)

        self.classes = get_classes_for_dropdown(school_id)

        self.class_map = {
            name: cid
            for cid, name in self.classes
        }

        self.class_combo = ttk.Combobox(
            form,
            values=list(self.class_map.keys()),
            state="readonly",
            width=30
        )

        self.class_combo.grid(row=0, column=1, padx=5, pady=5)

        if self.classes:
            self.class_combo.current(0)

        # -------------------------------------------------
        # GENERATE BUTTONS
        # -------------------------------------------------
        ttk.Button(
            self,
            text="Generate Full Class Report",
            command=self.generate_report
        ).pack(pady=10)

        ttk.Button(
            self,
            text="View Report Folder",
            command=self.open_report_folder
        ).pack(pady=10)

    # =====================================================
    # GENERATE REPORT
    # =====================================================
    def generate_report(self):
        class_name = self.class_combo.get()

        if not class_name:
            messagebox.showerror("Error", "Select class")
            return

        class_id = self.class_map[class_name]

        try:
            report_data = get_class_financial_report(
                self.school_id,
                class_id,
                self.year
            )

            path = asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF Files", "*.pdf")],
                initialfile=f"{class_name}_Financial_Report_{self.year}.pdf"
            )

            if not path:
                return

            class_financial_report_pdf(
                path,
                self.school_id,
                report_data,
                self.year
            )

            self.last_report_path = path

            messagebox.showinfo(
                "Success",
                "Class report generated successfully"
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def open_report_folder(self):
        if not self.last_report_path:
            messagebox.showerror(
                "Error",
                "No report folder to open. Generate a report first."
            )
            return

        folder = os.path.dirname(self.last_report_path)
        if not os.path.isdir(folder):
            messagebox.showerror("Error", "Report folder not found.")
            return

        try:
            os.startfile(folder)
        except Exception as e:
            messagebox.showerror("Error", f"Unable to open folder: {e}")

  
