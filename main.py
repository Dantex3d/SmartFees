# main.py

import tkinter as tk
from tkinter import ttk, messagebox
import traceback
import sys

print("🔄 Starting SmartFees System...")

try:
    from db.init_db import init_db
    from db.connection import get_conn
    from ui.login import LoginFrame
    from ui.dashboard import Dashboard
    from models.user import create_user
    print("✅ Imports successful.")
except Exception:
    print("❌ Import failed:")
    print(traceback.format_exc())
    sys.exit(1)


# =====================================================
# GLOBAL ERROR LOGGER
# =====================================================
def global_exception_handler(exc_type, exc_value, exc_traceback):
    error_text = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    print("\n🔥 APPLICATION ERROR 🔥\n")
    print(error_text)

    with open("error.log", "a", encoding="utf-8") as f:
        f.write("\n\n=========================\n")
        f.write(error_text)

    try:
        messagebox.showerror("Application Error", f"{exc_type.__name__}\n\n{exc_value}")
    except:
        pass

sys.excepthook = global_exception_handler


# =====================================================
# MAIN APPLICATION
# =====================================================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        print("✅ Tkinter root created.")

        self.report_callback_exception = self.tk_callback_error

        self.title("SmartFees System")
        self.geometry("1200x700")
        self.minsize(1000, 650)
        self.configure(bg="white")

        self.current_user = None
        self.container = ttk.Frame(self)
        self.container.pack(expand=True, fill="both")

        try:
            print("🔄 Initializing database...")
            init_db()
            print("✅ Database initialized.")
            self.ensure_admin_exists()
            self.show_login()
        except Exception:
            error_text = traceback.format_exc()
            print("❌ Startup failed:\n", error_text)
            with open("error.log", "a", encoding="utf-8") as f:
                f.write(error_text)
            messagebox.showerror("Startup Error", error_text)

    def tk_callback_error(self, exc, val, tb):
        error_text = "".join(traceback.format_exception(exc, val, tb))
        print("\n🔥 TKINTER CALLBACK ERROR 🔥\n")
        print(error_text)
        with open("error.log", "a", encoding="utf-8") as f:
            f.write("\n\n=========================\n")
            f.write(error_text)
        try:
            messagebox.showerror("Tkinter Error", error_text)
        except:
            pass

    def ensure_admin_exists(self):
        conn = get_conn()
        conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS total FROM Users WHERE role='Admin'")
        result = cur.fetchone()
        conn.close()

        if result["total"] == 0:
            create_user(school_id=1, username="Dan", password="123", role="Admin")
            print("✅ Default Admin Created (Dan / 123)")

    def clear_container(self):
        for widget in self.container.winfo_children():
            try:
                widget.destroy()
            except:
                pass

    def show_login(self):
        try:
            self.clear_container()
            print("🔄 Loading LoginFrame...")
            login = LoginFrame(self.container, on_login=self.on_login)
            login.pack(expand=True, fill="both", padx=20, pady=20)
            print("✅ LoginFrame loaded.")
        except Exception:
            error_text = traceback.format_exc()
            print("❌ LoginFrame failed:\n", error_text)
            with open("error.log", "a", encoding="utf-8") as f:
                f.write(error_text)
            messagebox.showerror("Login Error", error_text)

    def on_login(self, user):
        try:
            if not user or "username" not in user:
                raise ValueError("Invalid user object returned from login")

            self.current_user = user
            print(f"✅ Logged in as {user['username']}")

            self.clear_container()
            print("🔄 Loading Dashboard...")

            dashboard = Dashboard(
                self.container,
                current_user=user,
                year=2026,
                on_logout=self.show_login
            )
            dashboard.pack(expand=True, fill="both")
            print("✅ Dashboard loaded successfully.")

        except Exception:
            error_text = traceback.format_exc()
            print("❌ Dashboard failed:\n", error_text)
            with open("error.log", "a", encoding="utf-8") as f:
                f.write(error_text)
            messagebox.showerror("Dashboard Error", error_text)


# =====================================================
# RUN APPLICATION
# =====================================================
if __name__ == "__main__":
    try:
        app = App()
        print("🔄 Entering main loop...")
        app.mainloop()
        print("✅ Main loop exited normally.")
    except Exception:
        error_text = traceback.format_exc()
        print("❌ Fatal Error:\n", error_text)
        with open("error.log", "a", encoding="utf-8") as f:
            f.write(error_text)
        try:
            messagebox.showerror("Fatal Error", error_text)
        except:
            pass