import tkinter as tk
from tkinter import ttk, messagebox
from models.accounts import list_accounts, add_account, update_account, delete_account

class AccountsView(ttk.Frame):
    def __init__(self, master, school_id):
        super().__init__(master)
        self.school_id = school_id

        ttk.Label(self, text="School Accounts", font=("Segoe UI", 16, "bold")).pack(pady=10)

        # Table
        self.tree = ttk.Treeview(self, columns=("ID","Bank","Name","Number"), show="headings", height=8)
        for col in ("ID","Bank","Name","Number"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.pack(fill="x", padx=10, pady=10)

        # Controls
        ctrls = ttk.Frame(self)
        ctrls.pack(pady=5)
        ttk.Button(ctrls, text="Refresh", command=self.refresh).grid(row=0, column=0, padx=5)
        ttk.Button(ctrls, text="Add", command=self.add_dialog).grid(row=0, column=1, padx=5)
        ttk.Button(ctrls, text="Edit", command=self.edit_dialog).grid(row=0, column=2, padx=5)
        ttk.Button(ctrls, text="Delete", command=self.delete_selected).grid(row=0, column=3, padx=5)

        self.refresh()

    def refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for acc in list_accounts(self.school_id):
            self.tree.insert("", "end", values=(acc["id"], acc["bank"], acc["account_name"], acc["account_number"]))

    def selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select an account first.")
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def add_dialog(self):
        dlg = tk.Toplevel(self)
        dlg.title("Add Account")
        frm = ttk.Frame(dlg)
        frm.pack(padx=10, pady=10)

        bank = ttk.Entry(frm, width=30); name = ttk.Entry(frm, width=30); number = ttk.Entry(frm, width=30)
        ttk.Label(frm, text="Bank").grid(row=0, column=0); bank.grid(row=0, column=1)
        ttk.Label(frm, text="Account Name").grid(row=1, column=0); name.grid(row=1, column=1)
        ttk.Label(frm, text="Account Number").grid(row=2, column=0); number.grid(row=2, column=1)

        def save():
            add_account(self.school_id, bank.get(), name.get(), number.get())
            dlg.destroy(); self.refresh()

        ttk.Button(frm, text="Save", command=save).grid(row=3, column=0, columnspan=2, pady=10)

    def edit_dialog(self):
        aid = self.selected_id()
        if not aid: return
        dlg = tk.Toplevel(self); dlg.title("Edit Account")
        frm = ttk.Frame(dlg); frm.pack(padx=10, pady=10)

        bank = ttk.Entry(frm, width=30); name = ttk.Entry(frm, width=30); number = ttk.Entry(frm, width=30)
        ttk.Label(frm, text="Bank").grid(row=0, column=0); bank.grid(row=0, column=1)
        ttk.Label(frm, text="Account Name").grid(row=1, column=0); name.grid(row=1, column=1)
        ttk.Label(frm, text="Account Number").grid(row=2, column=0); number.grid(row=2, column=1)

        def save():
            fields = {}
            if bank.get(): fields["bank"] = bank.get()
            if name.get(): fields["account_name"] = name.get()
            if number.get(): fields["account_number"] = number.get()
            update_account(aid, **fields)
            dlg.destroy(); self.refresh()

        ttk.Button(frm, text="Save", command=save).grid(row=3, column=0, columnspan=2, pady=10)

    def delete_selected(self):
        aid = self.selected_id()
        if not aid: return
        if messagebox.askyesno("Confirm", "Delete this account?"):
            delete_account(aid)
            self.refresh()