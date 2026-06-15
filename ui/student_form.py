import tkinter as tk
from tkinter import ttk, messagebox

from db.connection import get_conn
from models.student import (
    register_student,
    list_students,
    delete_student,
    update_student,
    deactivate_student,
    get_next_admission_no
)
from models.classes import list_classes


class StudentForm(ttk.Frame):
    def __init__(self, parent, school_id):
        super().__init__(parent)
        self.school_id = school_id

        self.classes_map = {}      # name → id
        self.selected_student = None

        self.create_widgets()
        self.load_classes()
        self.load_students()

    # --------------------------------------------------
    # UI
    # --------------------------------------------------
    def create_widgets(self):
        ttk.Label(
            self,
            text="Student Registration",
            font=("Segoe UI", 16, "bold")
        ).grid(row=0, column=0, columnspan=6, pady=10)

        # Name
        ttk.Label(self, text="Student Name").grid(row=1, column=0, sticky="w")
        self.student_name = ttk.Entry(self, width=30)
        self.student_name.grid(row=1, column=1, padx=5, pady=3)

        # Gender
        ttk.Label(self, text="Gender").grid(row=2, column=0, sticky="w")
        self.gender = ttk.Combobox(
            self, values=["M", "F"], state="readonly", width=10
        )
        self.gender.grid(row=2, column=1, sticky="w", padx=5)
        self.gender.current(0)

        # Class (FROM DB)
        ttk.Label(self, text="Class").grid(row=2, column=2, sticky="w")
        self.class_cb = ttk.Combobox(self, state="readonly", width=20)
        self.class_cb.grid(row=2, column=3, padx=5)

        # Student Type (MATCH DB CHECK)
        ttk.Label(self, text="Student Type").grid(row=3, column=0, sticky="w")
        self.student_type = ttk.Combobox(
            self,
            values=["Day", "Boarding"],
            state="readonly",
            width=15
        )
        self.student_type.grid(row=3, column=1, padx=5)
        self.student_type.current(0)

        # Buttons
        ttk.Button(self, text="Save", command=self.save_student).grid(row=4, column=1, pady=10)
        ttk.Button(self, text="Clear", command=self.clear_form).grid(row=4, column=2)
        ttk.Button(self, text="Delete", command=self.remove_student).grid(row=4, column=3)
        ttk.Button(self, text="Edit", command=self.edit_student).grid(row=4, column=4)
        ttk.Button(self, text="Deactivate", command=self.deactivate_student_action).grid(row=4, column=5)

        # Table
        columns = ("adm", "name", "gender", "class", "type", "status")

        self.tree = ttk.Treeview(
            self, columns=columns, show="headings", height=10
        )

        for col in columns:
            self.tree.heading(col, text=col.title())
            self.tree.column(col, width=120)

        self.tree.grid(row=5, column=0, columnspan=6, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    # --------------------------------------------------
    # LOAD CLASSES
    # --------------------------------------------------
    def load_classes(self):
        self.classes_map.clear()
        class_names = []

        for c in list_classes(self.school_id):
            self.classes_map[c["name"]] = c["id"]
            class_names.append(c["name"])

        self.class_cb["values"] = class_names
        if class_names:
            self.class_cb.current(0)

    # --------------------------------------------------
    # LOAD STUDENTS
    # --------------------------------------------------
    def load_students(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        students = list_students(self.school_id)

        for s in students:
            self.tree.insert("", tk.END, values=(
                s["admission_no"],
                s["name"],
                s["gender"],
                s["class_name"],
                s["student_type"],
                s["status"]
            ))

    # --------------------------------------------------
    # SAVE
    # --------------------------------------------------
    def save_student(self):
        name = self.student_name.get().strip()
        gender = self.gender.get()
        class_name = self.class_cb.get()
        student_type = self.student_type.get()

        if not name or not class_name:
            messagebox.showerror("Error", "All fields are required")
            return

        class_id = self.classes_map.get(class_name)
        adm_no = get_next_admission_no(self.school_id)

        try:
            register_student(
                school_id=self.school_id,
                admission_no=adm_no,
                name=name,
                gender=gender,
                class_id=class_id,
                student_type=student_type
            )
            messagebox.showinfo("Success", f"✅ Student {name} registered successfully.")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            return

        self.clear_form()
        self.load_students()

    # --------------------------------------------------
    # SELECT
    # --------------------------------------------------
    def on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return

        values = self.tree.item(sel[0], "values")

        self.student_name.delete(0, tk.END)
        self.student_name.insert(0, values[1])

        self.gender.set(values[2])
        self.class_cb.set(values[3])
        self.student_type.set(values[4])

        self.selected_student = values[0]

    # --------------------------------------------------
    # EDIT
    # --------------------------------------------------
    def edit_student(self):
        if not self.selected_student:
            messagebox.showwarning("Warning", "Select a student first")
            return

        name = self.student_name.get().strip()
        gender = self.gender.get()
        class_name = self.class_cb.get()
        student_type = self.student_type.get()

        if not name or not class_name:
            messagebox.showerror("Error", "All fields are required")
            return

        class_id = self.classes_map.get(class_name)

        try:
            update_student(
                self.school_id,
                self.selected_student,
                name=name,
                gender=gender,
                class_id=class_id,
                student_type=student_type
            )
            messagebox.showinfo("Success", f"✅ Student {self.selected_student} updated successfully.")
            self.load_students()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --------------------------------------------------
    # DEACTIVATE
    # --------------------------------------------------
    def deactivate_student_action(self):
        if not self.selected_student:
            messagebox.showwarning("Warning", "Select a student first")
            return

        if not messagebox.askyesno("Confirm", "Deactivate this student? They will be excluded from fees and class lists."):
            return

        try:
            deactivate_student(self.school_id, self.selected_student)
            messagebox.showinfo("Success", f"✅ Student {self.selected_student} deactivated successfully.")
            self.load_students()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --------------------------------------------------
    # DELETE
    # --------------------------------------------------
    def remove_student(self):
        if not self.selected_student:
            messagebox.showwarning("Warning", "Select a student first")
            return

        if not messagebox.askyesno("Confirm", "Delete this student?"):
            return

        delete_student(self.selected_student, self.school_id)
        messagebox.showinfo("Success", f"✅ Student {self.selected_student} deleted successfully.")
        self.clear_form()
        self.load_students()

    # --------------------------------------------------
    # CLEAR
    # --------------------------------------------------
    def clear_form(self):
        self.selected_student = None
        self.student_name.delete(0, tk.END)
        self.gender.current(0)
        self.student_type.current(0)
        if self.class_cb["values"]:
            self.class_cb.current(0)
