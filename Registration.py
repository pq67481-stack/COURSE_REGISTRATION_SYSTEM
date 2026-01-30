class RegistrationService:
    def __init__(self, db):
        self.db = db

    def check_capacity(self, offering_id):
        conn = self.db.connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM Registrations WHERE offering_id=%s AND status='Registered'",
            (offering_id,)
        )
        enrolled = cursor.fetchone()[0]

        cursor.execute(
            "SELECT capacity FROM Classes WHERE offering_id=%s",
            (offering_id,)
        )
        capacity = cursor.fetchone()[0]
        conn.close()
        return enrolled < capacity

    def register(self, student_id, offering_id):
        conn = self.db.connect()
        cursor = conn.cursor()

        if self.check_capacity(offering_id):
            status = "Registered"
        else:
            status = "Waitlisted"

        cursor.execute(
            "INSERT INTO Registrations(student_id,offering_id,status) VALUES(%s,%s,%s)",
            (student_id, offering_id, status)
        )

        conn.commit()
        conn.close()
        return status
