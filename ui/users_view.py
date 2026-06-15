import tkinter as tk
from tkinter import ttk, messagebox
from models.user import list_users, create_user, update_user, delete_user, set_password

class UsersView(ttk.Frame):
    def __init__(self, master, school_id):
        super().__init__(master)
        self.school_id = school_id

        ttk.Label(self, text="User Management", font=("Segoe UI", 16, "bold")).pack(pady=10)

        # Table
        self.tree = ttk.Treeview(self, columns=("ID","Username","Role","Status"), show="headings", height=10)
        for col in ("ID","Username","Role","Status"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        self.tree.pack(fill="x", padx=10, pady=5)

        # Controls
        controls = ttk.Frame(self)
        controls.pack(fill="x", padx=10, pady=10)

        ttk.Button(controls, text="Refresh", command=self.refresh).grid(row=0, column=0, padx=5)
        ttk.Button(controls, text="Add User", command=self.add_user_dialog).grid(row=0, column=1, padx=5)
        ttk.Button(controls, text="Edit Role", command=self.edit_role_dialog).grid(row=0, column=2, padx=5)
        ttk.Button(controls, text="Set Password", command=self.set_password_dialog).grid(row=0, column=3, padx=5)
        ttk.Button(controls, text="Activate", command=lambda: self.set_status("Active")).grid(row=0, column=4, padx=5)
        ttk.Button(controls, text="Deactivate", command=lambda: self.set_status("Inactive")).grid(row=0, column=5, padx=5)
        ttk.Button(controls, text="Delete", command=self.delete_selected).grid(row=0, column=6, padx=5)

        self.refresh()

    def refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for u in list_users(self.school_id):
            self.tree.insert("", "end", values=(u["id"], u["username"], u["role"], u["status"]))

    def selected_user_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a user first.")
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def add_user_dialog(self):
        dlg = tk.Toplevel(self)
        dlg.title("Add User")
        frm = ttk.Frame(dlg)
        frm.pack(padx=10, pady=10)

        ttk.Label(frm, text="Username").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        username = ttk.Entry(frm, width=30)
        username.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frm, text="Password").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        password = ttk.Entry(frm, width=30, show="*")
        password.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frm, text="Role").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        role = ttk.Combobox(frm, values=["Admin","Bursar"], state="readonly")
        role.current(0)
        role.grid(row=2, column=1, padx=5, pady=5)

        def save():
            u = username.get().strip()
            p = password.get().strip()
            r = role.get().strip()
            if not u or not p:
                messagebox.showerror("Error", "Username and password required.")
                return
            create_user(self.school_id, u, p, r, status="Active")
            messagebox.showinfo("Saved", "User added.")
            dlg.destroy()
            self.refresh()

        ttk.Button(frm, text="Save", command=save).grid(row=3, column=0, columnspan=2, pady=10)

    def edit_role_dialog(self):
        uid = self.selected_user_id()
        if not uid: return
        dlg = tk.Toplevel(self)
        dlg.title("Edit Role")
        frm = ttk.Frame(dlg)
        frm.pack(padx=10, pady=10)

        ttk.Label(frm, text="Role").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        role = ttk.Combobox(frm, values=["Admin","Bursar"], state="readonly")
        role.current(0)
        role.grid(row=0, column=1, padx=5, pady=5)

        def save():
            r = role.get().strip()
            update_user(uid, role=r)
            messagebox.showinfo("Saved", "Role updated.")
            dlg.destroy()
            self.refresh()

        ttk.Button(frm, text="Save", command=save).grid(row=1, column=0, columnspan=2, pady=10)

    def set_password_dialog(self):
        uid = self.selected_user_id()
        if not uid: return
        dlg = tk.Toplevel(self)
        dlg.title("Set Password")
        frm = ttk.Frame(dlg)
        frm.pack(padx=10, pady=10)

        ttk.Label(frm, text="New Password").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        pw = ttk.Entry(frm, width=30, show="*")
        pw.grid(row=0, column=1, padx=5, pady=5)

        def save():
            p = pw.get().strip()
            if not p:
                messagebox.showerror("Error", "Password required.")
                return
            set_password(uid, p)
            messagebox.showinfo("Saved", "Password updated.")
            dlg.destroy()

        ttk.Button(frm, text="Save", command=save).grid(row=1, column=0, columnspan=2, pady=10)

    def set_status(self, status):
        uid = self.selected_user_id()
        if not uid: return
        update_user(uid, status=status)
        self.refresh()

    def delete_selected(self):
        uid = self.selected_user_id()
        if not uid: return
        if messagebox.askyesno("Confirm", "Delete this user?"):
            delete_user(uid)
            self.refresh()
