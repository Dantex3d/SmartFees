import tkinter as tk
from tkinter import ttk, messagebox
from models.user import authenticate

class LoginFrame(tk.Frame):
    def __init__(self, master, on_login, on_forgot_password=None):
        super().__init__(master, bg="#2C3E50")
        self.on_login = on_login
        self.on_forgot_password = on_forgot_password

        # Make frame fill window
        self.pack(fill="both", expand=True)

        # ===== CARD =====
        card = tk.Frame(self, bg="#ECF0F1", bd=2, relief="ridge")
        card.place(relx=0.5, rely=0.5, anchor="center")

        # Title
        tk.Label(
            card,
            text="SmartFees System",
            font=("Segoe UI", 22, "bold"),
            bg="#ECF0F1",
            fg="#2C3E50"
        ).pack(pady=(25, 5))

        tk.Label(
            card,
            text="Secure Login",
            font=("Segoe UI", 11),
            bg="#ECF0F1",
            fg="#7F8C8D"
        ).pack(pady=(0, 20))

        # ===== FORM =====
        form = tk.Frame(card, bg="#ECF0F1")
        form.pack(padx=40, pady=10)

        style = ttk.Style()
        style.configure("Login.TEntry", font=("Segoe UI", 12), padding=8)
        style.configure("Login.TButton", font=("Segoe UI", 12), padding=8)

        # Username
        tk.Label(
            form, text="Username",
            bg="#ECF0F1", fg="#2C3E50",
            font=("Segoe UI", 11)
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.username = ttk.Entry(form, width=30, style="Login.TEntry")
        self.username.grid(row=1, column=0, pady=(0, 15))

        # Password
        tk.Label(
            form, text="Password",
            bg="#ECF0F1", fg="#2C3E50",
            font=("Segoe UI", 11)
        ).grid(row=2, column=0, sticky="w", pady=(0, 5))

        self.password = ttk.Entry(form, width=30, show="*", style="Login.TEntry")
        self.password.grid(row=3, column=0, pady=(0, 20))

        # Login Button
        ttk.Button(
            card,
            text="Login",
            style="Login.TButton",
            command=self.try_login
        ).pack(fill="x", padx=40, pady=(5, 10))

        # Forgot password
        forgot = tk.Label(
            card,
            text="Forgot password?",
            fg="#2980B9",
            bg="#ECF0F1",
            cursor="hand2",
            font=("Segoe UI", 10, "underline")
        )
        forgot.pack(pady=(0, 10))
        forgot.bind("<Button-1>", lambda e: self.forgot_password())

        # ===== FOOTER =====
        tk.Label(
            card,
            text="Designed by Dantex Team : SmartFees System; 0736645038",
            font=("Segoe UI", 9, "italic"),
            bg="#ECF0F1",
            fg="#7F8C8D"
        ).pack(pady=(5, 15))

        # ===== KEYBOARD BINDINGS =====
        self.username.focus_set()
        self.username.bind("<Down>", lambda e: self.password.focus_set())
        self.password.bind("<Up>", lambda e: self.username.focus_set())
        self.username.bind("<Return>", lambda e: self.try_login())
        self.password.bind("<Return>", lambda e: self.try_login())

    # ===== LOGIN LOGIC =====
    def try_login(self):
        try:
            u = self.username.get().strip()
            p = self.password.get().strip()

            if not u or not p:
                messagebox.showerror("Login Error", "Please enter username and password.")
                return

            user = authenticate(u, p)
            if not user:
                messagebox.showerror("Login Failed", "Invalid credentials or inactive account.")
                return

            self.on_login(user)
            messagebox.showinfo("Welcome", f"Welcome, {user['username']}!")

        except Exception as e:
            # Catch unexpected errors instead of crashing
            messagebox.showerror("Unexpected Error", f"An error occurred:\n{e}")

    def forgot_password(self):
        if self.on_forgot_password:
            self.on_forgot_password()
        else:
            messagebox.showinfo(
                "Forgot Password",
                "Please contact the system administrator."
            )
