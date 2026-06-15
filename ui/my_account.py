import tkinter as tk
from tkinter import ttk, messagebox
from models.user import get_user, update_user, set_password, authenticate

class MyAccount(ttk.Frame):
    def __init__(self, master, current_user):
        super().__init__(master)
        self.current_user = current_user
        ttk.Label(self, text="My Account", font=("Segoe UI", 16, "bold")).pack(pady=10)

        user = get_user(current_user["id"])
        if not user:
            messagebox.showerror("Error", "User not found.")
            return

        form = ttk.Frame(self)
        form.pack(pady=10)

        # Username (editable)
        ttk.Label(form, text="Username").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.username = ttk.Entry(form, width=30)
        self.username.insert(0, user["username"])
        self.username.grid(row=0, column=1, padx=5, pady=5)

        # Save profile button
        ttk.Button(self, text="Save Username", command=self.save_profile).pack(pady=10)

        ttk.Separator(self, orient="horizontal").pack(fill="x", pady=10)

        # Password change section
        ttk.Label(self, text="Change Password", font=("Segoe UI", 12, "bold")).pack(pady=5)
        pw = ttk.Frame(self)
        pw.pack(pady=5)

        ttk.Label(pw, text="Current Password").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.current_pw = ttk.Entry(pw, width=30, show="*")
        self.current_pw.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(pw, text="New Password").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.new_pw = ttk.Entry(pw, width=30, show="*")
        self.new_pw.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(pw, text="Confirm New Password").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.confirm_pw = ttk.Entry(pw, width=30, show="*")
        self.confirm_pw.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(self, text="Update Password", command=self.update_password).pack(pady=10)

    def save_profile(self):
        username = self.username.get().strip()
        if not username:
            messagebox.showerror("Error", "Username is required.")
            return
        update_user(self.current_user["id"], username=username)
        messagebox.showinfo("Saved", "Username updated.")

    def update_password(self):
        cpw = self.current_pw.get().strip()
        npw = self.new_pw.get().strip()
        conf = self.confirm_pw.get().strip()

        if not cpw or not npw or not conf:
            messagebox.showerror("Error", "All password fields are required.")
            return
        if npw != conf:
            messagebox.showerror("Error", "New passwords do not match.")
            return

        # Verify current password using bcrypt
        user = authenticate(self.current_user["username"], cpw)
        if not user:
            messagebox.showerror("Error", "Current password is incorrect.")
            return

        set_password(self.current_user["id"], npw)
        messagebox.showinfo("Saved", "Password updated successfully.")
        self.current_pw.delete(0, tk.END)
        self.new_pw.delete(0, tk.END)
        self.confirm_pw.delete(0, tk.END)
