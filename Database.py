import mysql.connector
from datetime import datetime

from auth_utils import hash_password, is_bcrypt_hash, verify_password

class DatabaseManager:
    def __init__(self):
        try:
            self.conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="kkkvip123",
                database="course_registration"
            )
            self.setup_database()
        except mysql.connector.Error as err:
            print(f"Database connection error: {err}")

    def setup_database(self):
        cursor = self.conn.cursor()
        # USERS Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Users(
            user_id VARCHAR(20) PRIMARY KEY,
            full_name VARCHAR(100),
            password VARCHAR(255),
            role ENUM('Admin','Student','Lecturer')
        )
        """)
        try:
            cursor.execute("ALTER TABLE Users MODIFY password VARCHAR(255)")
        except Exception:
            pass
        # COURSES Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Courses(
            course_code VARCHAR(20) PRIMARY KEY,
            title VARCHAR(100),
            credits INT
        )
        """)
        # CLASSES Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Classes(
            offering_id VARCHAR(20) PRIMARY KEY,
            course_code VARCHAR(20),
            schedule VARCHAR(50),
            capacity INT,
            FOREIGN KEY (course_code) REFERENCES Courses(course_code) ON DELETE CASCADE
        )
        """)
        # REGISTRATIONS Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Registrations(
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(20),
            offering_id VARCHAR(20),
            status VARCHAR(20) DEFAULT 'Registered',
            FOREIGN KEY(student_id) REFERENCES Users(user_id) ON DELETE CASCADE,
            FOREIGN KEY(offering_id) REFERENCES Classes(offering_id) ON DELETE CASCADE
        )
        """)
        # TUITION Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Tuition(
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(20),
            total_amount DECIMAL(15, 2),
            status VARCHAR(20) DEFAULT 'UNPAID',
            paid_date DATETIME,
            payment_method VARCHAR(50),
            FOREIGN KEY(student_id) REFERENCES Users(user_id) ON DELETE CASCADE
        )
        """)

        # Migration logic for Tuition table columns
        cols = [
            ("total_amount", "DECIMAL(15, 2) AFTER student_id"),
            ("paid_date", "DATETIME AFTER status"),
            ("payment_method", "VARCHAR(50) AFTER paid_date")
        ]
        for col_name, col_def in cols:
            try:
                cursor.execute(f"ALTER TABLE Tuition ADD COLUMN {col_name} {col_def}")
            except: pass

        self.conn.commit()

    # ===== MANAGE STUDENTS =====
    def get_all_students(self):
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id, full_name FROM Users WHERE role = 'Student'")
        return cursor.fetchall()

    def add_student(self, user_id, full_name, password):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO Users (user_id, full_name, password, role) VALUES (%s, %s, %s, 'Student')",
            (user_id, full_name, hash_password(password)),
        )
        self.conn.commit()

    def update_student(self, user_id, full_name, password):
        cursor = self.conn.cursor()
        if password:
            cursor.execute(
                "UPDATE Users SET full_name=%s, password=%s WHERE user_id=%s AND role='Student'",
                (full_name, hash_password(password), user_id),
            )
        else:
            cursor.execute(
                "UPDATE Users SET full_name=%s WHERE user_id=%s AND role='Student'",
                (full_name, user_id),
            )
        self.conn.commit()

    def delete_student(self, user_id):
        # Delete student
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM Users WHERE user_id = %s AND role = 'Student'", (user_id,))
        self.conn.commit()

    # ===== TUITION =====
    def calculate_tuition(self, student_id, fee_per_credit=500000):
        cursor = self.conn.cursor()
        query = "SELECT SUM(c.credits) FROM Registrations r JOIN Classes cl ON r.offering_id = cl.offering_id JOIN Courses c ON cl.course_code = c.course_code WHERE r.student_id = %s"
        cursor.execute(query, (student_id,))
        total_credits = cursor.fetchone()[0] or 0
        return total_credits * fee_per_credit

    def pay_tuition(self, student_id, amount, method):
        cursor = self.conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        query = "REPLACE INTO Tuition (student_id, total_amount, status, paid_date, payment_method) VALUES (%s, %s, 'PAID', %s, %s)"
        cursor.execute(query, (student_id, amount, now, method))
        self.conn.commit()

    # ===== COMMON & STATS =====
    def login(self, user_id, password):
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Users WHERE user_id=%s", (user_id,))
        user = cursor.fetchone()
        if not user:
            return None
        stored = user.get("password") or ""
        if is_bcrypt_hash(stored):
            return user if verify_password(password, stored) else None
        if stored == password:
            upgraded = hash_password(password)
            cursor.execute("UPDATE Users SET password=%s WHERE user_id=%s", (upgraded, user_id))
            self.conn.commit()
            user["password"] = upgraded
            return user
        return None

    def get_stats(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM Courses"); co = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM Classes"); cl = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM Users WHERE role='Student'"); st = cursor.fetchone()[0]
        return {"courses": co, "classes": cl, "students": st}

    def get_all_courses(self):
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Courses"); return cursor.fetchall()

    def get_classes_detailed(self):
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT cl.*, c.title, (SELECT COUNT(*) FROM Registrations r WHERE r.offering_id = cl.offering_id) as enrolled FROM Classes cl JOIN Courses c ON cl.course_code = c.course_code")
        return cursor.fetchall()

    def get_students_by_class(self, offering_id):
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT u.user_id, u.full_name FROM Registrations r JOIN Users u ON r.student_id = u.user_id WHERE r.offering_id = %s", (offering_id,))
        return cursor.fetchall()

    def get_student_registrations(self, student_id):
        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT r.*, cl.schedule, c.title FROM Registrations r JOIN Classes cl ON r.offering_id = cl.offering_id JOIN Courses c ON cl.course_code = c.course_code WHERE r.student_id = %s", (student_id,))
        return cursor.fetchall()

    def create_course(self, code, title, credits):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO Courses VALUES (%s, %s, %s)", (code, title, credits))
        self.conn.commit()

    def create_class(self, oid, code, schedule, cap):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO Classes VALUES (%s, %s, %s, %s)", (oid, code, schedule, cap))
        self.conn.commit()

    def register_class(self, student_id, offering_id):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO Registrations(student_id, offering_id) VALUES (%s, %s)", (student_id, offering_id))
        self.conn.commit()