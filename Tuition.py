class TuitionService:
    def __init__(self, db, fee_per_credit=500000):
        self.db = db
        self.fee = fee_per_credit

    def calculate(self, student_id):
        conn = self.db.connect()
        cursor = conn.cursor()
        cursor.execute("""
        SELECT SUM(c.credits)
        FROM Registrations r
        JOIN Classes cl ON r.offering_id = cl.offering_id
        JOIN Courses c ON cl.course_code = c.course_code
        WHERE r.student_id=%s AND r.status='Registered'
        """, (student_id,))
        credits = cursor.fetchone()[0] or 0
        total = credits * self.fee

        cursor.execute(
            "REPLACE INTO Tuition VALUES(%s,%s,'Unpaid')",
            (student_id, total)
        )

        conn.commit()
        conn.close()
        return total
