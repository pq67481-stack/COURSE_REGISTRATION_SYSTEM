import tkinter as tk
from dotenv import load_dotenv

from Database import DatabaseManager
from Interface import CourseRegistrationApp

load_dotenv()


def main():
    db = DatabaseManager()
    if db.conn is None:
        print("Cannot start: database connection failed.")
        return
    root = tk.Tk()
    CourseRegistrationApp(root, db)
    root.mainloop()


if __name__ == "__main__":
    main()
