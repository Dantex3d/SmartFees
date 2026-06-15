import tkinter as tk
from tkinter import ttk, messagebox
from models.classes import add_class, list_classes, delete_class
class ClassesView(ttk.Frame):
    def __init__(self, master, school_id):
        super().__init__(master)
        self.school_id = school_id

        ttk.Label(self, text="Manage Classes", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=3, pady=10)

        # Class name
        ttk.Label(self, text="Class Name").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.name_entry = ttk.Entry(self, width=25)
        self.name_entry.grid(row=1, column=1, padx=5, pady=5)

        # Level
        ttk.Label(self, text="Level").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.level_entry = ttk.Entry(self, width=10)
        self.level_entry.grid(row=2, column=1, padx=5, pady=5)

        # Buttons
        ttk.Button(self, text="Add Class", command=self.add_class_action).grid(row=3, column=0, columnspan=2, pady=10)

        # Treeview
        self.tree = ttk.Treeview(self, columns=("id", "name", "level"), show="headings", height=8)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Class Name")
        self.tree.heading("level", text="Level")
        self.tree.grid(row=4, column=0, columnspan=3, padx=5, pady=10)

        ttk.Button(self, text="Delete Selected", command=self.delete_class_action).grid(row=5, column=0, columnspan=3, pady=10)

        self.load_classes()

    def add_class_action(self):
        name = self.name_entry.get().strip()
        level = self.level_entry.get().strip()
        if not name or not level.isdigit():
            messagebox.showerror("Error", "Enter valid class name and numeric level.")
            return
        add_class(self.school_id, name, int(level))
        messagebox.showinfo("Success", f"Class {name} added.")
        self.load_classes()

    def load_classes(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for cls in list_classes(self.school_id):
            self.tree.insert("", tk.END, values=(cls["id"], cls["name"], cls["level"]))

    def delete_class_action(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a class to delete.")
            return
        class_id = self.tree.item(selected[0])["values"][0]
        delete_class(class_id)
        messagebox.showinfo("Deleted", "Class removed.")
        self.load_classes()
