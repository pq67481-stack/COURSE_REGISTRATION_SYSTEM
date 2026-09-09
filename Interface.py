import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector

class CourseRegistrationApp:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.root.title("Course Registration System - University Management")
        self.root.geometry("1100x700")
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("Treeview", rowheight=30, font=("Segoe UI", 10))
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        
        self.user = None
        self.content_area = None
        self.sidebar = None
        
        self.show_login()

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_layout(self):
        self.clear_screen()
        header = tk.Frame(self.root, bg="#2c3e50", height=60)
        header.pack(side="top", fill="x")
        
        tk.Label(header, text="UNIVERSITY PORTAL", fg="white", 
                 bg="#2c3e50", font=("Segoe UI", 14, "bold")).pack(side="left", padx=20, pady=15)
        
        user_info = f"Welcome, {self.user['full_name']} | Role: {self.user['role']}"
        tk.Label(header, text=user_info, fg="#ecf0f1", bg="#2c3e50", 
                 font=("Segoe UI", 10)).pack(side="right", padx=20)

        self.sidebar = tk.Frame(self.root, bg="#34495e", width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content_area = tk.Frame(self.root, bg="#f5f6fa")
        self.content_area.pack(side="right", expand=True, fill="both", padx=25, pady=25)

    def add_sidebar_button(self, text, command):
        btn = tk.Button(self.sidebar, text=f"  {text}", command=command, 
                        bg="#34495e", fg="white", relief="flat", 
                        font=("Segoe UI", 10), anchor="w", padx=10, pady=12,
                        activebackground="#2980b9", activeforeground="white",
                        cursor="hand2")
        btn.pack(fill="x", pady=1)
        return btn

    def show_login(self):
        self.clear_screen()
        card = tk.Frame(self.root, bg="white", padx=50, pady=50, 
                        highlightbackground="#dcdde1", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(card, text="LOGIN SYSTEM", bg="white", font=("Segoe UI", 18, "bold"), fg="#2c3e50").pack(pady=(0, 30))
        
        uid_ent = ttk.Entry(card, width=35); uid_ent.pack(pady=5); uid_ent.insert(0, "admin")
        pwd_ent = ttk.Entry(card, show="*", width=35); pwd_ent.pack(pady=10); pwd_ent.insert(0, "admin123")

        def login():
            u = self.db.login(uid_ent.get(), pwd_ent.get())
            if u:
                self.user = u
                self.load_dashboard()
            else: messagebox.showerror("Error", "Invalid credentials")

        tk.Button(card, text="LOGIN", command=login, bg="#3498db", fg="white", width=25, pady=8).pack(pady=20)

    def load_dashboard(self):
        self.create_layout()
        if self.user["role"] == "Admin":
            self.setup_admin_menu()
            self.show_admin_overview()
        elif self.user["role"] == "Student":
            self.setup_student_menu()
            self.show_available_classes()
        elif self.user["role"] == "Lecturer":
            self.setup_lecturer_menu()
            self.show_lecturer_classes()

    def setup_admin_menu(self):
        self.add_sidebar_button("Overview", self.show_admin_overview)
        self.add_sidebar_button("Manage Students", self.show_manage_students)
        self.add_sidebar_button("Manage Courses", self.show_manage_courses)
        self.add_sidebar_button("Manage Classes", self.show_manage_classes)
        self.add_sidebar_button("Logout", self.show_login)

    def show_admin_overview(self):
        self.refresh_content("ADMIN DASHBOARD")
        stats = self.db.get_stats()
        container = tk.Frame(self.content_area, bg="#f5f6fa")
        container.pack(fill="x", pady=20)
        cards = [("Total Courses", stats['courses'], "#3498db"), ("Active Classes", stats['classes'], "#27ae60"), ("Total Students", stats['students'], "#e67e22")]
        for i, (title, val, color) in enumerate(cards):
            card = tk.Frame(container, bg="white", padx=25, pady=25, highlightthickness=1, highlightbackground="#dcdde1")
            card.grid(row=0, column=i, padx=15, sticky="nsew")
            tk.Label(card, text=val, font=("Segoe UI", 24, "bold"), fg=color, bg="white").pack()
            tk.Label(card, text=title, font=("Segoe UI", 10), fg="#7f8c8d", bg="white").pack()

    def show_manage_students(self):
        self.refresh_content("MANAGE STUDENTS")
        btn_bar = tk.Frame(self.content_area, bg="#f5f6fa")
        btn_bar.pack(fill="x", pady=(0, 10))
        
        tk.Button(btn_bar, text="+ Add Student", command=lambda: self.show_student_form(), 
                  bg="#2ecc71", fg="white", padx=15, relief="flat").pack(side="left")
        
        tree = self.create_treeview(["Student ID", "Full Name", "Password"])
        for s in self.db.get_all_students():
            tree.insert("", "end", values=(s['user_id'], s['full_name'], "••••••••"))

        def on_edit():
            sel = tree.selection()
            if not sel: return messagebox.showwarning("Notice", "Select a student")
            data = tree.item(sel[0])['values']
            self.show_student_form(student_data={'id': data[0], 'name': data[1]})

        def on_delete():
            sel = tree.selection()
            if not sel: return messagebox.showwarning("Notice", "Select a student to delete")
            uid = tree.item(sel[0])['values'][0]
            if messagebox.askyesno("Confirm", f"Are you sure you want to delete student {uid}?\nThis will also remove all their registrations."):
                try:
                    self.db.delete_student(uid)
                    messagebox.showinfo("Success", "Student deleted successfully")
                    self.show_manage_students()
                except Exception as e:
                    messagebox.showerror("Error", f"Could not delete: {e}")

        action_bar = tk.Frame(self.content_area, bg="#f5f6fa")
        action_bar.pack(fill="x", pady=10)
        tk.Button(action_bar, text="Edit Selected", command=on_edit, bg="#f1c40f", padx=15).pack(side="left")
        tk.Button(action_bar, text="Delete Selected", command=on_delete, bg="#e74c3c", fg="white", padx=15).pack(side="left", padx=10)

    def show_student_form(self, student_data=None):
        self.refresh_content("STUDENT FORM")
        card = tk.Frame(self.content_area, bg="white", padx=30, pady=30, highlightthickness=1)
        card.pack(anchor="nw")

        tk.Label(card, text="Student ID:", bg="white").grid(row=0, column=0, sticky="w", pady=5)
        ent_id = ttk.Entry(card, width=30); ent_id.grid(row=0, column=1, padx=10)
        if student_data:
            ent_id.insert(0, student_data['id'])
            ent_id.config(state='disabled')

        tk.Label(card, text="Full Name:", bg="white").grid(row=1, column=0, sticky="w", pady=5)
        ent_name = ttk.Entry(card, width=30); ent_name.grid(row=1, column=1, padx=10)
        if student_data: ent_name.insert(0, student_data['name'])

        tk.Label(card, text="Password:", bg="white").grid(row=2, column=0, sticky="w", pady=5)
        ent_pwd = ttk.Entry(card, width=30, show="*"); ent_pwd.grid(row=2, column=1, padx=10)
        if student_data:
            tk.Label(card, text="Leave blank to keep current password", bg="white", fg="#7f8c8d",
                     font=("Segoe UI", 8)).grid(row=3, column=1, sticky="w", padx=10)

        def save():
            uid, name, pwd = ent_id.get(), ent_name.get(), ent_pwd.get()
            if not uid or not name:
                return messagebox.showwarning("Notice", "Student ID and Full Name are required")
            if not student_data and not pwd:
                return messagebox.showwarning("Notice", "Password is required for new students")
            try:
                if student_data: self.db.update_student(uid, name, pwd)
                else: self.db.add_student(uid, name, pwd)
                messagebox.showinfo("Success", "Saved student info")
                self.show_manage_students()
            except Exception as e: messagebox.showerror("Error", str(e))

        btn_row = 4 if student_data else 3
        tk.Button(card, text="Save", command=save, bg="#27ae60", fg="white", padx=20).grid(row=btn_row, column=1, pady=20)
        tk.Button(card, text="Cancel", command=self.show_manage_students, bg="#95a5a6", fg="white").grid(row=btn_row, column=0)

    # (Other Admin/Student/Lecturer methods remain standard)
    def show_manage_courses(self):
        self.refresh_content("COURSE MANAGEMENT")
        tree = self.create_treeview(["Code", "Title", "Credits"])
        for c in self.db.get_all_courses(): tree.insert("", "end", values=(c['course_code'], c['title'], c['credits']))

    def show_manage_classes(self):
        self.refresh_content("CLASS MANAGEMENT")
        tree = self.create_treeview(["ID", "Course", "Schedule", "Capacity", "Enrolled"])
        for cl in self.db.get_classes_detailed(): tree.insert("", "end", values=(cl['offering_id'], cl['title'], cl['schedule'], cl['capacity'], cl['enrolled']))

    def setup_lecturer_menu(self):
        self.add_sidebar_button("Assigned Classes", self.show_lecturer_classes)
        self.add_sidebar_button("Logout", self.show_login)

    def show_lecturer_classes(self):
        self.refresh_content("MY ASSIGNED CLASSES")
        tree = self.create_treeview(["ID", "Course", "Schedule", "Cap", "Enr"])
        for cl in self.db.get_classes_detailed(): tree.insert("", "end", values=(cl['offering_id'], cl['title'], cl['schedule'], cl['capacity'], cl['enrolled']))
        def view():
            sel = tree.selection()
            if sel: self.show_class_student_list(tree.item(sel[0])['values'][0])
        tk.Button(self.content_area, text="VIEW STUDENTS", command=view, bg="#3498db", fg="white").pack(pady=10)

    def show_class_student_list(self, offering_id):
        self.refresh_content(f"STUDENTS - {offering_id}")
        students = self.db.get_students_by_class(offering_id)
        if not students: tk.Label(self.content_area, text="No students.").pack()
        else:
            tree = self.create_treeview(["ID", "Name"])
            for s in students: tree.insert("", "end", values=(s['user_id'], s['full_name']))
        tk.Button(self.content_area, text="Back", command=self.show_lecturer_classes).pack(pady=10)

    def setup_student_menu(self):
        self.add_sidebar_button("Register", self.show_available_classes)
        self.add_sidebar_button("My Courses", self.show_my_registrations)
        self.add_sidebar_button("Pay Tuition", self.show_tuition_payment)
        self.add_sidebar_button("Logout", self.show_login)

    def show_available_classes(self):
        self.refresh_content("AVAILABLE CLASSES")
        tree = self.create_treeview(["ID", "Course", "Schedule", "Rem"])
        for cl in self.db.get_classes_detailed(): tree.insert("", "end", values=(cl['offering_id'], cl['title'], cl['schedule'], cl['capacity']-cl['enrolled']))
        def reg():
            sel = tree.selection()
            if sel:
                self.db.register_class(self.user["user_id"], tree.item(sel[0])['values'][0])
                self.show_available_classes()
        tk.Button(self.content_area, text="Register", command=reg, bg="#27ae60", fg="white").pack(pady=10)

    def show_my_registrations(self):
        self.refresh_content("MY COURSES")
        tree = self.create_treeview(["ID", "Course", "Schedule", "Status"])
        for r in self.db.get_student_registrations(self.user["user_id"]): tree.insert("", "end", values=(r['offering_id'], r['title'], r['schedule'], "Registered"))

    def show_tuition_payment(self):
        self.refresh_content("TUITION PAYMENT")
        student_id = self.user["user_id"]
        amount = self.db.calculate_tuition(student_id)
        card = tk.Frame(self.content_area, bg="white", padx=20, pady=20); card.pack()
        tk.Label(card, text=f"Total: {amount:,.0f} VNĐ", font=("Segoe UI", 12, "bold")).pack()
        if amount > 0:
            def pay():
                self.db.pay_tuition(student_id, amount, "Cash")
                messagebox.showinfo("Success", "Paid.")
                self.show_available_classes()
            tk.Button(card, text="Pay Now", command=pay, bg="#27ae60", fg="white").pack(pady=10)

    def refresh_content(self, title):
        for widget in self.content_area.winfo_children(): widget.destroy()
        tk.Label(self.content_area, text=title, font=("Segoe UI", 16, "bold"), bg="#f5f6fa").pack(anchor="w", pady=(0, 20))

    def create_treeview(self, columns):
        container = tk.Frame(self.content_area, bg="white")
        container.pack(expand=True, fill="both")
        tree = ttk.Treeview(container, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=120)
        vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview); tree.configure(yscrollcommand=vsb.set)
        tree.pack(side="left", expand=True, fill="both"); vsb.pack(side="right", fill="y")
        return tree