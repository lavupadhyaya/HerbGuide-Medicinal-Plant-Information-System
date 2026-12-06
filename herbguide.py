"""
HerbGuide – Medicinal Plant Information System
BCA Mini Project | Python Tkinter + SQLite

Run:
    python herbguide.py

Default administrator:
    Username: Student
    Password: student123

This project is for educational purposes only. Plant information is general
traditional-use information and is not medical advice. Do not use plants to
diagnose, treat, or prevent illness without advice from a qualified professional.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "herbguide.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def initialize_database():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS plants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                scientific_name TEXT,
                category TEXT,
                description TEXT,
                traditional_uses TEXT,
                parts_used TEXT,
                precautions TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                plant_id INTEGER NOT NULL,
                UNIQUE(user_id, plant_id),
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(plant_id) REFERENCES plants(id)
            )
        """)

        cur.execute("SELECT id FROM users WHERE username = ?", ("student",))
        if cur.fetchone() is None:
            cur.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                ("student", hash_password("student123"), "student")
            )

        cur.execute("SELECT COUNT(*) FROM plants")
        if cur.fetchone()[0] == 0:
            sample_plants = [
                (
                    "Tulsi", "Ocimum tenuiflorum", "Herb",
                    "Tulsi is an aromatic plant commonly grown in Indian homes.",
                    "Traditionally used in household herbal preparations and as a warm herbal drink.",
                    "Leaves",
                    "May not be suitable for everyone. Ask a healthcare professional before use, "
                    "especially during pregnancy or when taking regular medicines."
                ),
                (
                    "Neem", "Azadirachta indica", "Tree",
                    "Neem is a tropical evergreen tree widely known in traditional Indian practices.",
                    "Different parts have been used traditionally in skin and personal-care preparations.",
                    "Leaves, bark and seeds",
                    "Neem oil and concentrated products can be harmful if swallowed. Avoid self-medication."
                ),
                (
                    "Aloe Vera", "Aloe barbadensis miller", "Succulent",
                    "Aloe vera is a succulent plant with thick leaves containing a clear inner gel.",
                    "The inner gel is traditionally used in some skin-care preparations.",
                    "Inner leaf gel",
                    "Do not assume all aloe products are safe to eat. Latex and whole-leaf products can cause "
                    "side effects. Check product labels and seek professional advice."
                ),
                (
                    "Turmeric", "Curcuma longa", "Spice",
                    "Turmeric is a rhizome used as a culinary spice and in traditional practices.",
                    "Traditionally included in food and in some topical household preparations.",
                    "Rhizome",
                    "Large amounts or concentrated supplements may interact with medicines and may not suit "
                    "people with certain health conditions."
                ),
                (
                    "Ginger", "Zingiber officinale", "Spice",
                    "Ginger is a flowering plant whose rhizome is commonly used as a spice.",
                    "Traditionally used in food and warm drinks for general digestive comfort.",
                    "Rhizome",
                    "May cause heartburn or stomach discomfort in some people. Ask a professional if you take "
                    "blood-thinning medicines."
                ),
                (
                    "Amla", "Phyllanthus emblica", "Tree",
                    "Amla, also called Indian gooseberry, is a fruit-bearing tree.",
                    "The fruit is traditionally eaten fresh, dried, or included in food preparations.",
                    "Fruit",
                    "Food use is different from concentrated supplements. Seek advice if you take medicines "
                    "or have a medical condition."
                ),
                (
                    "Ashwagandha", "Withania somnifera", "Shrub",
                    "Ashwagandha is a plant used in some traditional systems of medicine.",
                    "Its root has a history of traditional use; modern evidence and product quality vary.",
                    "Root",
                    "Can interact with medicines and is not appropriate for everyone. Avoid during pregnancy "
                    "and consult a qualified professional before use."
                ),
                (
                    "Mint", "Mentha spicata", "Herb",
                    "Mint is an aromatic herb used in cooking and beverages.",
                    "Leaves are traditionally used in food and herbal drinks.",
                    "Leaves",
                    "Mint may worsen reflux symptoms in some people. Essential oils are concentrated and should "
                    "not be swallowed casually."
                ),
                (
                    "Brahmi", "Bacopa monnieri", "Herb",
                    "Brahmi is a small creeping herb associated with traditional Ayurvedic use.",
                    "Traditionally discussed in relation to memory and learning; evidence for benefits is still limited.",
                    "Whole plant",
                    "May cause digestive side effects and interact with medicines. Consult a healthcare professional."
                ),
                (
                    "Lemongrass", "Cymbopogon citratus", "Grass",
                    "Lemongrass is a fragrant grass used in cooking and herbal teas.",
                    "Traditionally used as a flavouring and in warm herbal beverages.",
                    "Leaves",
                    "Concentrated oils are not the same as culinary use. Ask a professional before medicinal use, "
                    "particularly during pregnancy."
                ),
            ]
            cur.executemany("""
                INSERT INTO plants
                (name, scientific_name, category, description, traditional_uses, parts_used, precautions)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, sample_plants)
        conn.commit()


class HerbGuideApp:
    def __init__(self, root):
        self.root = root
        self.root.title("HerbGuide – Medicinal Plant Information System")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg="#eef5ef")
        self.current_user = None
        self.current_role = None
        self.selected_plant_id = None
        self.setup_style()
        self.show_login()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("TLabel", font=("Segoe UI", 10))

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def heading(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, font=("Segoe UI", 23, "bold"),
                 bg="#eef5ef", fg="#205c3b").pack(pady=(18, 4))
        if subtitle:
            tk.Label(parent, text=subtitle, font=("Segoe UI", 10),
                     bg="#eef5ef", fg="#52665a").pack(pady=(0, 12))

    def show_login(self):
        self.clear_window()
        self.heading(self.root, "🌿 HerbGuide", "Medicinal Plant Information System")
        card = tk.Frame(self.root, bg="white", padx=35, pady=28,
                        highlightbackground="#cbdccf", highlightthickness=1)
        card.pack(pady=25)
        tk.Label(card, text="Login", font=("Segoe UI", 17, "bold"),
                 bg="white", fg="#205c3b").grid(row=0, column=0, columnspan=2, pady=(0, 18))
        tk.Label(card, text="Username", bg="white").grid(row=1, column=0, sticky="w", pady=7)
        self.login_username = ttk.Entry(card, width=30)
        self.login_username.grid(row=1, column=1, pady=7)
        tk.Label(card, text="Password", bg="white").grid(row=2, column=0, sticky="w", pady=7)
        self.login_password = ttk.Entry(card, width=30, show="*")
        self.login_password.grid(row=2, column=1, pady=7)
        ttk.Button(card, text="Login", command=self.login).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(18, 8))
        ttk.Button(card, text="Create New User Account", command=self.show_signup).grid(
            row=4, column=0, columnspan=2, sticky="ew")
        tk.Label(self.root, text="Admin demo login: admin  |  Password: admin123",
                 bg="#eef5ef", fg="#52665a").pack(pady=5)
        tk.Label(self.root, text="Educational information only — not a substitute for medical advice.",
                 bg="#eef5ef", fg="#8a4b35", font=("Segoe UI", 9, "italic")).pack(pady=4)
        self.login_username.focus_set()

    def login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get()
        if not username or not password:
            messagebox.showwarning("Missing Details", "Please enter username and password.")
            return
        with get_connection() as conn:
            row = conn.execute(
                "SELECT id, username, role FROM users WHERE username=? AND password_hash=?",
                (username, hash_password(password))
            ).fetchone()
        if not row:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            return
        self.current_user = {"id": row[0], "username": row[1]}
        self.current_role = row[2]
        self.show_dashboard()

    def show_signup(self):
        self.clear_window()
        self.heading(self.root, "Create Account", "Register as a HerbGuide user")
        card = tk.Frame(self.root, bg="white", padx=35, pady=28)
        card.pack(pady=25)
        tk.Label(card, text="Username", bg="white").grid(row=0, column=0, sticky="w", pady=8)
        username = ttk.Entry(card, width=30)
        username.grid(row=0, column=1, pady=8)
        tk.Label(card, text="Password", bg="white").grid(row=1, column=0, sticky="w", pady=8)
        password = ttk.Entry(card, width=30, show="*")
        password.grid(row=1, column=1, pady=8)
        tk.Label(card, text="Confirm Password", bg="white").grid(row=2, column=0, sticky="w", pady=8)
        confirm = ttk.Entry(card, width=30, show="*")
        confirm.grid(row=2, column=1, pady=8)

        def register():
            u, p, cp = username.get().strip(), password.get(), confirm.get()
            if not u or not p:
                messagebox.showwarning("Missing Details", "All fields are required.")
                return
            if len(p) < 6:
                messagebox.showwarning("Weak Password", "Password must contain at least 6 characters.")
                return
            if p != cp:
                messagebox.showerror("Password Error", "Passwords do not match.")
                return
            try:
                with get_connection() as conn:
                    conn.execute(
                        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'user')",
                        (u, hash_password(p))
                    )
                messagebox.showinfo("Success", "Account created. You can now log in.")
                self.show_login()
            except sqlite3.IntegrityError:
                messagebox.showerror("Username Exists", "This username is already taken.")

        ttk.Button(card, text="Register", command=register).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(18, 8))
        ttk.Button(card, text="Back to Login", command=self.show_login).grid(
            row=4, column=0, columnspan=2, sticky="ew")

    def show_dashboard(self):
        self.clear_window()
        top = tk.Frame(self.root, bg="#205c3b", padx=15, pady=12)
        top.pack(fill="x")
        tk.Label(top, text="🌿 HerbGuide", bg="#205c3b", fg="white",
                 font=("Segoe UI", 19, "bold")).pack(side="left")
        tk.Label(top, text=f"Welcome, {self.current_user['username']} ({self.current_role})",
                 bg="#205c3b", fg="white", font=("Segoe UI", 10)).pack(side="left", padx=25)
        ttk.Button(top, text="Logout", command=self.logout).pack(side="right")

        body = tk.Frame(self.root, bg="#eef5ef", padx=18, pady=12)
        body.pack(fill="both", expand=True)
        toolbar = tk.Frame(body, bg="#eef5ef")
        toolbar.pack(fill="x", pady=(0, 10))
        ttk.Button(toolbar, text="All Plants", command=self.load_plants).pack(side="left", padx=3)
        ttk.Button(toolbar, text="My Favorites", command=self.load_favorites).pack(side="left", padx=3)
        if self.current_role == "admin":
            ttk.Button(toolbar, text="Add Plant", command=self.clear_form).pack(side="left", padx=3)
            ttk.Button(toolbar, text="Save Plant", command=self.save_plant).pack(side="left", padx=3)
            ttk.Button(toolbar, text="Update Plant", command=self.update_plant).pack(side="left", padx=3)
            ttk.Button(toolbar, text="Delete Plant", command=self.delete_plant).pack(side="left", padx=3)

        search_frame = tk.Frame(body, bg="#eef5ef")
        search_frame.pack(fill="x", pady=(0, 10))
        tk.Label(search_frame, text="Search plant:", bg="#eef5ef").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=35)
        search_entry.pack(side="left", padx=8)
        ttk.Button(search_frame, text="Search", command=self.search_plants).pack(side="left")
        ttk.Button(search_frame, text="Show All", command=self.load_plants).pack(side="left", padx=5)

        content = tk.Frame(body, bg="#eef5ef")
        content.pack(fill="both", expand=True)
        left = tk.Frame(content, bg="#eef5ef")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = tk.Frame(content, bg="white", padx=14, pady=12,
                         highlightbackground="#cbdccf", highlightthickness=1)
        right.pack(side="right", fill="both", expand=True)

        tk.Label(left, text="Plant Catalogue", bg="#eef5ef", fg="#205c3b",
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 6))
        columns = ("id", "name", "scientific", "category")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", height=18)
        for col, label, width in [
            ("id", "ID", 45), ("name", "Common Name", 130),
            ("scientific", "Scientific Name", 175), ("category", "Category", 90)
        ]:
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_plant_select)

        tk.Label(right, text="Plant Information", bg="white", fg="#205c3b",
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 8))
        self.details = tk.Text(right, wrap="word", height=19, width=48,
                               font=("Segoe UI", 10), relief="flat", bg="#fbfdfb")
        self.details.pack(fill="both", expand=True)
        self.details.insert("1.0", "Select a plant from the catalogue to view its information.")
        self.details.config(state="disabled")
        self.favorite_button = ttk.Button(right, text="Add to Favorites", command=self.toggle_favorite)
        self.favorite_button.pack(anchor="e", pady=(8, 0))
        self.load_plants()

    def logout(self):
        self.current_user = None
        self.current_role = None
        self.show_login()

    def load_plants(self):
        self.populate_tree("SELECT id, name, scientific_name, category FROM plants ORDER BY name")

    def search_plants(self):
        term = self.search_var.get().strip()
        self.populate_tree(
            "SELECT id, name, scientific_name, category FROM plants "
            "WHERE name LIKE ? OR scientific_name LIKE ? OR category LIKE ? ORDER BY name",
            (f"%{term}%", f"%{term}%", f"%{term}%")
        )

    def load_favorites(self):
        self.populate_tree(
            """SELECT p.id, p.name, p.scientific_name, p.category
               FROM plants p JOIN favorites f ON p.id=f.plant_id
               WHERE f.user_id=? ORDER BY p.name""",
            (self.current_user["id"],)
        )

    def populate_tree(self, query, params=()):
        for item in self.tree.get_children():
            self.tree.delete(item)
        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        for row in rows:
            self.tree.insert("", "end", values=row)
        self.selected_plant_id = None
        self.show_details(None)

    def on_plant_select(self, _event=None):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_plant_id = int(values[0])
        with get_connection() as conn:
            plant = conn.execute("SELECT * FROM plants WHERE id=?",
                                 (self.selected_plant_id,)).fetchone()
            fav = conn.execute(
                "SELECT id FROM favorites WHERE user_id=? AND plant_id=?",
                (self.current_user["id"], self.selected_plant_id)
            ).fetchone()
        self.show_details(plant)
        self.favorite_button.config(text="Remove from Favorites" if fav else "Add to Favorites")
        if self.current_role == "admin" and plant:
            self.fill_admin_form(plant)

    def show_details(self, plant):
        self.details.config(state="normal")
        self.details.delete("1.0", "end")
        if plant:
            content = (
                f"COMMON NAME\n{plant[1]}\n\n"
                f"SCIENTIFIC NAME\n{plant[2] or 'Not specified'}\n\n"
                f"CATEGORY\n{plant[3] or 'Not specified'}\n\n"
                f"DESCRIPTION\n{plant[4] or 'Not available'}\n\n"
                f"TRADITIONAL USES\n{plant[5] or 'Not available'}\n\n"
                f"PARTS USED TRADITIONALLY\n{plant[6] or 'Not specified'}\n\n"
                f"PRECAUTIONS\n{plant[7] or 'Consult a qualified professional.'}\n\n"
                "IMPORTANT: This information is for educational purposes only. "
                "It is not a diagnosis, prescription, or treatment recommendation."
            )
            self.details.insert("1.0", content)
        else:
            self.details.insert("1.0", "Select a plant from the catalogue to view its information.")
        self.details.config(state="disabled")

    def toggle_favorite(self):
        if not self.selected_plant_id:
            messagebox.showwarning("Select Plant", "Please select a plant first.")
            return
        uid, pid = self.current_user["id"], self.selected_plant_id
        with get_connection() as conn:
            row = conn.execute(
                "SELECT id FROM favorites WHERE user_id=? AND plant_id=?", (uid, pid)
            ).fetchone()
            if row:
                conn.execute("DELETE FROM favorites WHERE user_id=? AND plant_id=?", (uid, pid))
                message = "Plant removed from favorites."
                button_text = "Add to Favorites"
            else:
                conn.execute("INSERT INTO favorites (user_id, plant_id) VALUES (?, ?)", (uid, pid))
                message = "Plant added to favorites."
                button_text = "Remove from Favorites"
        self.favorite_button.config(text=button_text)
        messagebox.showinfo("Favorites", message)

    def clear_form(self):
        if self.current_role != "admin":
            return
        self.selected_plant_id = None
        self.tree.selection_remove(self.tree.selection())
        self.show_details(None)
        self.fill_admin_form(None)

    def fill_admin_form(self, plant):
        # Admin data entry is provided in a separate editor window.
        pass

    def open_plant_editor(self, plant=None):
        win = tk.Toplevel(self.root)
        win.title("Add Plant" if plant is None else "Edit Plant")
        win.geometry("600x650")
        win.transient(self.root)
        win.grab_set()
        fields = [
            ("Common Name", plant[1] if plant else ""),
            ("Scientific Name", plant[2] if plant else ""),
            ("Category", plant[3] if plant else ""),
            ("Description", plant[4] if plant else ""),
            ("Traditional Uses", plant[5] if plant else ""),
            ("Parts Used", plant[6] if plant else ""),
            ("Precautions", plant[7] if plant else ""),
        ]
        entries = {}
        for i, (label, value) in enumerate(fields):
            tk.Label(win, text=label, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(10, 2))
            if label in ("Description", "Traditional Uses", "Precautions"):
                widget = tk.Text(win, height=3, width=65, wrap="word")
                widget.pack(padx=18, fill="x")
                widget.insert("1.0", value or "")
            else:
                widget = ttk.Entry(win, width=68)
                widget.pack(padx=18, fill="x")
                widget.insert(0, value or "")
            entries[label] = widget

        def get_value(label):
            widget = entries[label]
            if isinstance(widget, tk.Text):
                return widget.get("1.0", "end").strip()
            return widget.get().strip()

        def save():
            name = get_value("Common Name")
            if not name:
                messagebox.showwarning("Required", "Common Name is required.", parent=win)
                return
            values = tuple(get_value(label) for label, _ in fields)
            with get_connection() as conn:
                if plant:
                    conn.execute("""
                        UPDATE plants SET name=?, scientific_name=?, category=?, description=?,
                        traditional_uses=?, parts_used=?, precautions=? WHERE id=?
                    """, values + (plant[0],))
                else:
                    conn.execute("""
                        INSERT INTO plants
                        (name, scientific_name, category, description, traditional_uses, parts_used, precautions)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, values)
            messagebox.showinfo("Saved", "Plant information saved successfully.", parent=win)
            win.destroy()
            self.load_plants()

        ttk.Button(win, text="Save", command=save).pack(pady=18)

    def save_plant(self):
        self.open_plant_editor()

    def update_plant(self):
        if not self.selected_plant_id:
            messagebox.showwarning("Select Plant", "Select a plant from the list before updating.")
            return
        with get_connection() as conn:
            plant = conn.execute("SELECT * FROM plants WHERE id=?",
                                 (self.selected_plant_id,)).fetchone()
        if plant:
            self.open_plant_editor(plant)

    def delete_plant(self):
        if not self.selected_plant_id:
            messagebox.showwarning("Select Plant", "Select a plant before deleting.")
            return
        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this plant?"):
            return
        with get_connection() as conn:
            conn.execute("DELETE FROM favorites WHERE plant_id=?", (self.selected_plant_id,))
            conn.execute("DELETE FROM plants WHERE id=?", (self.selected_plant_id,))
        self.selected_plant_id = None
        self.load_plants()
        messagebox.showinfo("Deleted", "Plant record deleted.")


if __name__ == "__main__":
    initialize_database()
    root = tk.Tk()
    app = HerbGuideApp(root)
    root.mainloop()
