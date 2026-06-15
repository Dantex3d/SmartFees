import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os
import shutil

from models.school import get_school, create_school, update_school

ASSETS_DIR = "assets"
LOGO_DIR = os.path.join(ASSETS_DIR, "logos")

class SchoolForm(ttk.Frame):
    def __init__(self, master, school_id=None):
        super().__init__(master)
        self.school_id = school_id
        self.logo_image = None
        self.logo_saved_path = None

        ttk.Label(self, text="School Profile", font=("Segoe UI", 16, "bold")).pack(pady=10)

        form = ttk.Frame(self)
        form.pack(pady=10)

        # Fields
        self.name = ttk.Entry(form, width=40)
        self.phone = ttk.Entry(form, width=40)
        self.address = ttk.Entry(form, width=40)
        self.email = ttk.Entry(form, width=40)
        self.logo_path = ttk.Entry(form, width=30, state="readonly")

        labels = ["Name", "Phone", "Address", "Email", "Logo Path"]
        entries = [self.name, self.phone, self.address, self.email, self.logo_path]

        for i, lbl in enumerate(labels):
            ttk.Label(form, text=lbl).grid(row=i, column=0, sticky="e", padx=5, pady=5)
            entries[i].grid(row=i, column=1, padx=5, pady=5)

        ttk.Button(form, text="Browse Logo", command=self.browse_logo)\
            .grid(row=4, column=2, padx=5)

        # Logo preview
        self.logo_preview = ttk.Label(self, text="No logo selected", anchor="center")
        self.logo_preview.pack(pady=10)

        ttk.Button(self, text="Save New School", command=self.save_school).pack(pady=5)
        ttk.Button(self, text="Update School", command=self.update_school).pack(pady=5)

        self.load_school()

    # -----------------------------
    # LOGO HANDLING
    # -----------------------------
    def browse_logo(self):
        file_path = filedialog.askopenfilename(
            title="Select Logo Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        if not file_path:
            return

        os.makedirs(LOGO_DIR, exist_ok=True)

        ext = os.path.splitext(file_path)[1].lower()
        logo_name = f"logo{ext}"
        logo_dest = os.path.join(LOGO_DIR, logo_name)

        shutil.copy(file_path, logo_dest)
        self.logo_saved_path = logo_dest

        self.logo_path.config(state="normal")
        self.logo_path.delete(0, tk.END)
        self.logo_path.insert(0, logo_dest)
        self.logo_path.config(state="readonly")

        self.show_logo_preview(logo_dest)

    def show_logo_preview(self, path):
        try:
            img = Image.open(path)
            img.thumbnail((120, 120))
            self.logo_image = ImageTk.PhotoImage(img)
            self.logo_preview.config(image=self.logo_image, text="")
        except Exception as e:
            messagebox.showerror("Error", f"Logo preview failed:\n{e}")

    # -----------------------------
    # LOAD / SAVE
    # -----------------------------
    def load_school(self):
        if not self.school_id:
            return

        school = get_school(self.school_id)
        if not school:
            return

        for field, entry in [
            ("name", self.name),
            ("phone", self.phone),
            ("address", self.address),
            ("email", self.email)
        ]:
            entry.delete(0, tk.END)
            entry.insert(0, school.get(field, ""))

        self.logo_path.config(state="normal")
        self.logo_path.delete(0, tk.END)
        if school.get("logo_path"):
            self.logo_path.insert(0, school["logo_path"])
            self.show_logo_preview(school["logo_path"])
        self.logo_path.config(state="readonly")

    def save_school(self):
        try:
            sid = create_school(
                self.name.get(),
                self.phone.get(),
                self.address.get(),
                self.email.get(),
                logo_path=self.logo_saved_path
            )
            self.school_id = sid
            messagebox.showinfo("Success", f"School created (ID {sid})")
        except Exception as e:
            messagebox.showerror("Error Saving School", f"An error occurred:\n{e}")

    def update_school(self):
        if not self.school_id:
            messagebox.showerror("Error", "No school selected.")
            return
        try:
            update_school(
                self.school_id,
                name=self.name.get(),
                phone=self.phone.get(),
                address=self.address.get(),
                email=self.email.get(),
                logo_path=self.logo_saved_path
            )
            messagebox.showinfo("Updated", "School profile updated successfully.")
        except Exception as e:
            messagebox.showerror("Error Updating School", f"An error occurred:\n{e}")
