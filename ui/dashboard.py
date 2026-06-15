import tkinter as tk
from tkinter import ttk, messagebox
import traceback
from datetime import datetime

from ui.school_form import SchoolForm
from ui.student_form import StudentForm
from ui.fees_form import FeesForm
from ui.payment_form import PaymentForm
from ui.statement_view import StatementView
from ui.users_view import UsersView
from ui.my_account import MyAccount
from ui.accounts_view import AccountsView
from ui.term_view import TermForm
from ui.classes_view import ClassesView
from ui.class_report_form import ClassReportForm

from models.term import get_current_term


class ToolTip:
    """Simple tooltip for widgets."""
    def __init__(self, widget, text, delay=400):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tipwindow = None
        self.id = None
        widget.bind("<Enter>", self.schedule)
        widget.bind("<Leave>", self.hide)
        widget.bind("<ButtonPress>", self.hide)

    def schedule(self, _event=None):
        self.unschedule()
        self.id = self.widget.after(self.delay, self.show)

    def unschedule(self):
        if self.id:
            self.widget.after_cancel(self.id)
            self.id = None

    def show(self):
        if self.tipwindow:
            return
        x, y, cx, cy = self.widget.bbox("insert") if self.widget.winfo_ismapped() else (0, 0, 0, 0)
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 25
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, justify="left",
                         background="#ffffe0", relief="solid", borderwidth=1,
                         font=("Segoe UI", 9))
        label.pack(ipadx=6, ipady=3)

    def hide(self, _event=None):
        self.unschedule()
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None


class Dashboard(tk.Frame):
    def __init__(self, master, current_user, year=None, on_logout=None):
        super().__init__(master)
        self.current_user = current_user
        self.school_id = current_user["school_id"]
        # Dynamic year: defaults to current calendar year if not provided
        self.year = year or datetime.now().year
        self.on_logout = on_logout

        self.pack(expand=True, fill="both")

        # ---------------- TOP BAR ----------------
        self.topbar = tk.Frame(self, bg="#0A3D62", height=50)
        self.topbar.pack(side="top", fill="x")

        tk.Button(
            self.topbar, text="👤 My Account",
            bg="#0A3D62", fg="white", bd=0,
            font=("Segoe UI", 12),
            command=lambda: self.safe_action("My Account")
        ).pack(side="left", padx=10)

        # Header label and badge placeholders (will be set by update_header)
        self.header_label = tk.Label(
            self.topbar,
            text="",
            bg="#0A3D62", fg="white",
            font=("Segoe UI", 14, "bold"),
            cursor="hand2"  # indicate clickable
        )
        self.header_label.pack(side="left", padx=20)
        # Bind click to open Terms view in a popup
        self.header_label.bind("<Button-1>", lambda e: self.open_terms_popup())

        self.badge_label = tk.Label(
            self.topbar,
            text="",
            bg="#0A3D62",
            font=("Segoe UI", 12, "bold")
        )
        self.badge_label.pack(side="left", padx=6)

        # Tooltip on header
        ToolTip(self.header_label, "Click to open Term Management (popup)")

        # Refresh button to re-read active term and update header/badge
        ttk.Button(
            self.topbar,
            text="🔄 Refresh Term",
            command=self.update_header
        ).pack(side="left", padx=10)

        # Keyboard shortcut: Ctrl+R to refresh header
        try:
            # Bind to the top-level window so shortcut works globally
            root = self.winfo_toplevel()
            root.bind_all("<Control-r>", lambda e: self.update_header())
            root.bind_all("<Control-R>", lambda e: self.update_header())
        except Exception:
            pass

        # ---------------- SIDEBAR ----------------
        self.sidebar = tk.Frame(self, bg="#1B4F72", width=220)
        self.sidebar.pack(side="right", fill="y")

        actions_admin = {
            "Administration": [("🏫 School Profile", "School Profile"), ("👥 Users", "Users")],
            "Academics": [("🎓 Students", "Students"), ("💰 Fees Structure", "Fees Structure"),
                          ("💵 Payments", "Payments"), ("📄 Statements", "Statements"), ("📚 Classes", "Classes")],
            "Finance": [("🏦 Accounts", "Accounts"), ("📊 Reports", "Reports")],
            "System": [("📅 Terms", "Terms"), ("🔄 Yearly Update", "Yearly Update")],
            "": [("🚪 Logout", "Logout")]
        }

        actions_bursar = {
            "Academics": [("💵 Payments", "Payments"), ("📄 Statements", "Statements")],
            "Finance": [("🏦 Accounts", "Accounts"), ("📊 Reports", "Reports")],
            "": [("🚪 Logout", "Logout")]
        }

        self.actions = actions_admin if current_user["role"] == "Admin" else actions_bursar
        self.group_states = {}

        for group, items in self.actions.items():
            if group:
                self.group_states[group] = False

                header = tk.Button(
                    self.sidebar,
                    text=f"▶ {group}",
                    bg="#154360",
                    fg="lightgray",
                    font=("Segoe UI", 10, "bold"),
                    relief="flat",
                    command=lambda g=group: self.toggle_group(g)
                )
                header.pack(fill="x", padx=5, pady=(10, 2))
                setattr(self, f"header_{group}", header)

                frame = tk.Frame(self.sidebar, bg="#1B4F72")
                setattr(self, f"group_{group}", frame)

                for label, act in items:
                    btn = tk.Button(
                        frame,
                        text=label,
                        bg="#1B4F72",
                        fg="white",
                        bd=0,
                        font=("Segoe UI", 12),
                        anchor="w",
                        command=lambda a=act: self.safe_action(a)
                    )
                    btn.pack(fill="x", pady=2)

                    btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#2E86C1"))
                    btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#1B4F72"))
            else:
                for label, act in items:
                    tk.Button(
                        self.sidebar,
                        text=label,
                        bg="#1B4F72",
                        fg="white",
                        bd=0,
                        font=("Segoe UI", 12),
                        anchor="w",
                        command=lambda a=act: self.safe_action(a)
                    ).pack(fill="x", pady=2)

        # ---------------- CONTENT ----------------
        self.content = tk.Frame(self, bg="white")
        self.content.pack(expand=True, fill="both")

        # Initialize header text and badge
        self.update_header()

        self.show_statistics()

        # Default view
        self.safe_action("Payments" if current_user["role"] == "Bursar" else "Reports")

    # ---------------- HEADER UPDATE ----------------
    def update_header(self):
        """Read active term and update header label and badge."""
        try:
            term_info = get_current_term(self.school_id)
        except Exception:
            term_info = None

        if term_info:
            header_text = f"SmartFees Dashboard — {self.current_user['role']} | Year {term_info['year']} Term {term_info['term']}"
            badge_text = "ACTIVE"
            badge_color = "green"
        else:
            header_text = f"SmartFees Dashboard — {self.current_user['role']} | Year {self.year} (No Active Term)"
            badge_text = "INACTIVE"
            badge_color = "red"

        self.header_label.config(text=header_text)
        self.badge_label.config(text=f"[{badge_text}]", fg=badge_color)

    def open_terms_popup(self):
        """Open TermForm in a popup window so header click doesn't replace content."""
        try:
            popup = tk.Toplevel(self)
            popup.title("Term Management")
            popup.geometry("520x420")
            # Make popup modal-like (doesn't block but keeps focus)
            popup.transient(self.winfo_toplevel())
            TermForm(popup, school_id=self.school_id, year=self.year).pack(expand=True, fill="both")
        except Exception as e:
            messagebox.showerror("Error", f"Unable to open Term Management:\n{e}")

    # ---------------- SAFE ACTION WRAPPER ----------------
    def safe_action(self, action):
        print(f"👉 Action: {action}")
        try:
            self.show_action(action)
        except Exception as e:
            print("❌ Action crashed:", e)
            traceback.print_exc()
            messagebox.showerror("Error", f"Something went wrong:\n{e}")

    # ---------------- GROUP TOGGLE ----------------
    def toggle_group(self, group):
        frame = getattr(self, f"group_{group}")
        header = getattr(self, f"header_{group}")

        if self.group_states[group]:
            frame.pack_forget()
            header.config(text=f"▶ {group}")
            self.group_states[group] = False
        else:
            frame.pack(fill="x", padx=5)
            header.config(text=f"▼ {group}")
            self.group_states[group] = True

    # ---------------- STATISTICS ----------------
    def show_statistics(self):
        box = ttk.Frame(self.content)
        box.pack(pady=20)

        ttk.Label(box, text="School Statistics", font=("Segoe UI", 14, "bold")).pack(pady=5)

        # TODO: Replace with real DB queries
        ttk.Label(box, text="Total Students: --").pack()
        ttk.Label(box, text="Expected Fees: --").pack()
        ttk.Label(box, text="Paid Fees: --").pack()
        ttk.Label(box, text="Outstanding Balance: --").pack()

    # ---------------- ACTION HANDLER ----------------
    def show_action(self, action):
        for w in self.content.winfo_children():
            w.destroy()

        if action == "School Profile":
            SchoolForm(self.content, school_id=self.school_id).pack(expand=True, fill="both")

        elif action == "My Account":
            MyAccount(self.content, current_user=self.current_user).pack(expand=True, fill="both")

        elif action == "Users":
            UsersView(self.content, school_id=self.school_id).pack(expand=True, fill="both")

        elif action == "Students":
            StudentForm(self.content, school_id=self.school_id).pack(expand=True, fill="both")

        elif action == "Fees Structure":
            FeesForm(self.content, school_id=self.school_id).pack(expand=True, fill="both")

        elif action == "Payments":
            PaymentForm(
                self.content,
                school_id=self.school_id,
                year=self.year,
                logged_user=self.current_user
            ).pack(expand=True, fill="both")

        elif action == "Statements":
            StatementView(self.content, school_id=self.school_id).pack(expand=True, fill="both")

        elif action == "Accounts":
            AccountsView(self.content, school_id=self.school_id).pack(expand=True, fill="both")

        elif action == "Terms":
            # open Terms in content area (keeps parity with header click)
            TermForm(self.content, school_id=self.school_id, year=self.year).pack(expand=True, fill="both")

        elif action == "Classes":
            ClassesView(self.content, school_id=self.school_id).pack(expand=True, fill="both")

        elif action == "Reports":
            self.show_reports()

        elif action == "Yearly Update":
            self.show_yearly_update()

        elif action == "Logout":
            self.logout()

    # ---------------- LOGOUT ----------------
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            print("🚪 Logging out...")
            if self.on_logout:
                self.on_logout()

    # ---------------- REPORTS ----------------
    def show_reports(self):
        frame = ttk.Frame(self.content)
        frame.pack(expand=True, fill="both", padx=10, pady=10)

        ttk.Label(
            frame,
            text="Reports Center",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=10)

        ttk.Button(
            frame,
            text="📘 Class Financial Report",
            command=lambda: self.open_class_report()
        ).pack(pady=10)

        ttk.Button(
            frame,
            text="📊 Other Reports (Coming)",
            command=lambda: messagebox.showinfo("Info", "More reports will be added here.")
        ).pack(pady=6)

    # =====================================================
    # OPEN CLASS REPORT
    # =====================================================
    def open_class_report(self):
        for w in self.content.winfo_children():
            w.destroy()

        ClassReportForm(
            self.content,
            school_id=self.school_id,
            year=self.year
        ).pack(expand=True, fill="both")

    # =====================================================
    # YEARLY UPDATE
    # =====================================================
    def show_yearly_update(self):
        for w in self.content.winfo_children():
            w.destroy()

        frame = ttk.Frame(self.content)
        frame.pack(expand=True, fill="both", padx=10, pady=10)

        ttk.Label(frame, text="Yearly Update", font=("Segoe UI", 16, "bold")).pack(pady=10)

        ttk.Button(
            frame,
            text="🔄 Promote Students to Next Class",
            command=self.run_yearly_update
        ).pack(pady=8)

        ttk.Button(
            frame,
            text="⏪ Revoke Last Promotion",
            command=self.revoke_promotions
        ).pack(pady=8)

        ttk.Button(
            frame,
            text="📜 View Promotion Logs",
            command=self.view_promotion_logs
        ).pack(pady=8)

    def run_yearly_update(self):
        from models.student import yearly_update

        if not messagebox.askyesno("Confirm", "Promote students to next class?"):
            return

        try:
            yearly_update(self.school_id)
            messagebox.showinfo("Success", "✅ Students promoted successfully.")
            # refresh header in case promotions affect term status (optional)
            self.update_header()
        except Exception as e:
            messagebox.showerror("Error", f"Promotion failed:\n{e}")

    def revoke_promotions(self):
        from models.student import revoke_yearly_update

        if not messagebox.askyesno("Confirm", "Revoke last promotion?"):
            return

        try:
            revoke_yearly_update(self.school_id)
            messagebox.showinfo("Success", "✅ Promotions revoked successfully.")
            self.update_header()
        except Exception as e:
            messagebox.showerror("Error", f"Revoke failed:\n{e}")

    def view_promotion_logs(self):
        from models.student import get_promotion_logs
        logs = get_promotion_logs(self.school_id)

        log_win = tk.Toplevel(self)
        log_win.title("Promotion Logs")
        log_win.geometry("400x300")

        box = ttk.Frame(log_win)
        box.pack(expand=True, fill="both", padx=10, pady=10)

        ttk.Label(box, text="Promotion History", font=("Segoe UI", 14, "bold")).pack(pady=5)

        if not logs:
            ttk.Label(box, text="No promotions recorded yet.").pack()
        else:
            for log in logs:
                ttk.Label(box, text=f"{log['timestamp']} — {log['action']}").pack(anchor="w")
