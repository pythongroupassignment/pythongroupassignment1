import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from threading import Thread
from queue import Queue, Empty
from models import Student
from exceptions import RegistrationError, error_message
from file_handler import export_students

class StudentApp:
    def __init__(self, root, service):
        self.root = root
        self.service = service
        self.results = Queue()
        self.busy = False
        root.title("Student Registration")
        self.entries = []
        for label in ("Student ID", "Name", "Email", "Program"):
            ttk.Label(root, text=label).pack()
            entry = ttk.Entry(root, width=35)
            entry.pack()
            self.entries.append(entry)
        self.buttons = []
        for label, action in (("Register", self.register),
                              ("List", self.list_all),
                              ("Search", self.search),
                              ("Delete", self.delete),
                              ("Export", self.export)):
            button = ttk.Button(root, text=label, command=action)
            button.pack()
            self.buttons.append(button)
        self.output = tk.Text(root, height=12, width=65)
        self.output.pack()
        root.after(100, self.poll)
        self.list_all()

    def run(self, task):
        if self.busy:
            return
        self.busy = True
        for button in self.buttons:
            button.state(["disabled"])
        def worker():
            try:
                result = task()
                self.results.put((True, result))
            except Exception as error:
                self.results.put((False, error_message(error)))
        Thread(target=worker, daemon=True).start()

    def poll(self):
        try:
            success, result = self.results.get_nowait()
            self.busy = False
            for button in self.buttons:
                button.state(["!disabled"])
            if success:
                self.output.delete("1.0", tk.END)
                if isinstance(result, list):
                    for row in result:
                        self.output.insert(tk.END, " | ".join(row) + "\n")
                else:
                    self.output.insert(tk.END, str(result))
            else:
                messagebox.showerror("Error", result)
        except Empty:
            pass
        self.root.after(100, self.poll)

    def register(self):
        student = Student(*(entry.get() for entry in self.entries))
        def task():
            self.service.register(student)
            return self.service.list_students()
        self.run(task)

    def list_all(self):
        self.run(self.service.list_students)

    def search(self):
        student_id = self.entries[0].get().strip()
        self.run(lambda: self.service.search(student_id))

    def delete(self):
        student_id = self.entries[0].get().strip()
        if messagebox.askyesno("Confirm", "Delete this student?"):
            def task():
                self.service.delete(student_id)
                return self.service.list_students()
            self.run(task)

    def export(self):
        filename = filedialog.asksaveasfilename(defaultextension=".txt")
        if filename:
            def task():
                export_students(self.service.list_students(), filename)
                return "Export completed."
            self.run(task)
