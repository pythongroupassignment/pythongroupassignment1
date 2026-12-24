import tkinter as tk
from tkinter import messagebox
from database import Database
from services import StudentService
from gui import StudentApp

def main():
    root = tk.Tk()
    try:
        service = StudentService(Database())
        StudentApp(root, service)
    except Exception as error:
        messagebox.showerror("Startup error", str(error))
        root.destroy()
        return
    root.mainloop()

if __name__ == "__main__":
    main()
