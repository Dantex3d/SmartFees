import tkinter as tk
from tkinter import ttk, messagebox
import datetime
from pdfs.fees_structure import fees_structure_pdf
from models.fees import (
    add_fee_component,
    update_fee_component,
    delete_fee_component,
    list_fee_components,
    total_fees,
    term_breakdown,
    apply_to_other_type
)

class FeesForm(ttk.Frame):
    def __init__(self, master, school_id):
        super().__init__(master)
        self.school_id = school_id
        self.selected_fee_id = None

        # ==================================================
        # HEADER
        # ==================================================
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=5)

        ttk.Label(
            header,
            text="Fees Structure Management",
            font=("Segoe UI", 13, "bold")
        ).pack(side="left")

        # Academic Year (auto‑selected from current year)
        ttk.Label(header, text="Year").pack(side="left", padx=5)
        current_year = datetime.date.today().year
        self.year_cb = ttk.Combobox(header, values=[str(current_year)], state="readonly", width=10)
        self.year_cb.pack(side="left")
        self.year_cb.current(0)

        # Student Type (Day/Boarding)
        ttk.Label(header, text="Student Type").pack(side="left", padx=5)
        self.type_cb = ttk.Combobox(header, values=["Day", "Boarding"], state="readonly", width=12)
        self.type_cb.pack(side="left")
        self.type_cb.current(0)

        # Action buttons
        ttk.Button(header, text="Save", command=self.save_component).pack(side="right", padx=2)
        ttk.Button(header, text="Update", command=self.save_component).pack(side="right", padx=2)
        ttk.Button(header, text="Delete", command=self.delete_component).pack(side="right", padx=2)
        ttk.Button(header, text="Preview", command=self.preview_breakdown).pack(side="right", padx=2)
        ttk.Button(header, text="Generate PDF", command=self.generate_pdf).pack(side="right", padx=2)
        ttk.Button(header, text="Refresh", command=self.load_components).pack(side="right", padx=2)

        # ==================================================
        # MAIN CONTENT
        # ==================================================
        content = ttk.Frame(self)
        content.pack(fill="both", expand=True, padx=10, pady=5)

        # ---------------- LEFT: FEES LIST ----------------
        left = ttk.Frame(content)
        left.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="Fee Categories", font=("Segoe UI", 10, "bold")).pack(anchor="w")

        self.tree = ttk.Treeview(
            left, columns=("Component", "Amount"),
            show="headings", height=10
        )
        self.tree.heading("Component", text="Category")
        self.tree.heading("Amount", text="Amount")
        self.tree.pack(fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.load_selected_component)

        # ---------------- RIGHT: EDIT / PREVIEW ----------------
        right = ttk.Frame(content)
        right.pack(side="right", fill="y", padx=10)

        ttk.Label(right, text="Edit / Preview",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")

        ttk.Label(right, text="Category").pack(anchor="w")
        self.component_entry = ttk.Entry(right, width=30)
        self.component_entry.pack(pady=2)

        ttk.Label(right, text="Amount").pack(anchor="w")
        self.amount_entry = ttk.Entry(right, width=30)
        self.amount_entry.pack(pady=2)

        # Apply to Other Type button
        ttk.Button(right, text="Apply to Other Type",
                   command=self.apply_to_other).pack(anchor="w", pady=5)

        ttk.Label(right, text="Term Breakdown",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 2))

        self.breakdown = ttk.Treeview(
            right, columns=("Term", "Amount"),
            show="headings", height=4
        )
        self.breakdown.heading("Term", text="Term")
        self.breakdown.heading("Amount", text="Amount")
        self.breakdown.pack(fill="x")

    # ==================================================
    # DATA LOADING
    # ==================================================
    def load_components(self):
        year = self.year_cb.get().strip()
        stype = self.type_cb.get().strip()
        if not year or not stype:
            return

        self.tree.delete(*self.tree.get_children())
        for fee in list_fee_components(self.school_id, stype, year):
            self.tree.insert(
                "", "end",
                iid=fee["id"],
                values=(fee["component"], f"{fee['amount']:.2f}")
            )

    def load_selected_component(self, _):
        sel = self.tree.selection()
        if not sel:
            return

        self.selected_fee_id = sel[0]
        comp, amt = self.tree.item(sel, "values")

        self.component_entry.delete(0, tk.END)
        self.component_entry.insert(0, comp)

        self.amount_entry.delete(0, tk.END)
        self.amount_entry.insert(0, amt)

    # ==================================================
    # CRUD
    # ==================================================
    def save_component(self):
        year = self.year_cb.get().strip()
        stype = self.type_cb.get().strip()
        comp = self.component_entry.get().strip()
        amt = self.amount_entry.get().strip()

        if not (year and stype and comp and amt):
            messagebox.showerror("Error", "Missing fields")
            return

        try:
            amt = float(amt)
            if self.selected_fee_id:
                update_fee_component(self.selected_fee_id, comp, amt, stype)
                messagebox.showinfo("Success", f"Fee component '{comp}' updated for {stype} ({year}).")
            else:
                status = add_fee_component(self.school_id, stype, comp, amt, year)
                messagebox.showinfo("Success", f"Fee component '{comp}' {status} for {stype} ({year}).")

            self.load_components()
            self.preview_breakdown()
            self.clear_form()

        except ValueError:
            messagebox.showerror("Error", "Amount must be numeric")
        except Exception as e:
            messagebox.showerror("Error Saving Fee", f"An error occurred:\n{e}")

    def delete_component(self):
        if not self.selected_fee_id:
            return
        if messagebox.askyesno("Confirm", "Delete selected fee?"):
            try:
                delete_fee_component(self.selected_fee_id)
                messagebox.showinfo("Deleted", "Fee component deleted successfully.")
                self.load_components()
                self.preview_breakdown()
                self.clear_form()
            except Exception as e:
                messagebox.showerror("Error Deleting Fee", f"An error occurred:\n{e}")

    def clear_form(self):
        self.selected_fee_id = None
        self.component_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)

    # ==================================================
    # APPLY TO OTHER TYPE
    # ==================================================
    def apply_to_other(self):
        if not self.selected_fee_id:
            messagebox.showerror("Error", "Select a fee component first")
            return

        comp = self.component_entry.get().strip()
        year = self.year_cb.get().strip()
        stype = self.type_cb.get().strip()
        target_type = "Boarding" if stype == "Day" else "Day"

        if messagebox.askyesno(
            "Confirm",
            f"Apply '{comp}' to {target_type} students for {year}?"
        ):
            try:
                status = apply_to_other_type(self.school_id, comp, year, stype)
                messagebox.showinfo("Success", f"'{comp}' {status} for {target_type} students")
                self.load_components()
            except Exception as e:
                messagebox.showerror("Error Applying Fee", f"An error occurred:\n{e}")

    # ==================================================
    # PREVIEW & PDF
    # ==================================================
    def preview_breakdown(self):
        year = self.year_cb.get().strip()
        stype = self.type_cb.get().strip()
        self.breakdown.delete(*self.breakdown.get_children())

        try:
            total = total_fees(self.school_id, stype, year)
            if total == 0:
                return

            for term, amt in term_breakdown(total).items():
                self.breakdown.insert("", "end",
                                      values=(f"Term {term}", f"{amt:.2f}"))
        except Exception as e:
            messagebox.showerror("Error Previewing Breakdown", f"An error occurred:\n{e}")

    def generate_pdf(self):
        year = self.year_cb.get().strip()
        if not year:
            return

        try:
            path = f"fees_structure_{year}.pdf"
            fees_structure_pdf(path, self.school_id, year)   # only 3 args now
            messagebox.showinfo("Success", f"PDF generated:\n{path}")
        except Exception as e:
            messagebox.showerror("Error Generating PDF", f"An error occurred:\n{e}")
