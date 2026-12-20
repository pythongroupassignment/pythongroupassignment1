"""Desktop interface using standard tkinter. Run python gui.py."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from threading import Thread
from queue import Queue, Empty
from services import (register_student, find_student, list_students,
                      remove_student, export_students, import_students)
from models import student_to_string
from exceptions import error_message

root = tk.Tk()
root.title("Student Registration System")
root.geometry("850x600")
results = Queue()
entries = {}

form = ttk.Frame(root, padding=15)
form.pack(side="left", fill="y")
records = ttk.Frame(root, padding=15)
records.pack(side="right", fill="both", expand=True)

ttk.Label(form, text="Register a Student", font=("Arial", 16)).pack(pady=10)
for field, label in (("student_id", "Student ID"), ("name", "Full name"),
                     ("email", "Email"), ("program", "Program")):
    ttk.Label(form, text=label).pack(anchor="w")
    entry = ttk.Entry(form, width=28)
    entry.pack(pady=4)
    entries[field] = entry

ttk.Label(records, text="Student Records", font=("Arial", 16)).pack()
box = tk.Text(records, wrap="word")
box.pack(fill="both", expand=True, pady=10)
status = ttk.Label(records, text="Ready")
status.pack(anchor="w")


def show_students(students):
    box.delete("1.0", "end")
    if not students:
        box.insert("end", "No students found.")
    for student in students:
        box.insert("end", student_to_string(student) + "\\n\\n")


def run_background(action, operation, *args):
    status.configure(text="Working...")

    def worker():
        try:
            results.put((action, operation(*args), None))
        except Exception as error:
            results.put((action, None, error))

    Thread(target=worker, daemon=True).start()


def check_results():
    try:
        while True:
            action, result, error = results.get_nowait()
            if error is not None:
                status.configure(text="Operation failed")
                messagebox.showerror("Error", error_message(error))
            elif action == "list":
                show_students(result)
                status.configure(text="Ready")
            elif action == "find":
                show_students([result])
                status.configure(text="Found")
            else:
                status.configure(text="Completed")
                if action == "import":
                    messagebox.showinfo("Import", f"Imported: {result['imported']}\\n"
                                        f"Skipped: {result['skipped']}\\n"
                                        + "\\n".join(result["errors"][:10]))
                elif action == "export":
                    messagebox.showinfo("Export", result)
                elif action == "register":
                    messagebox.showinfo("Success", "Student registered.")
                elif action == "remove":
                    messagebox.showinfo("Success", "Student removed.")
                refresh()
    except Empty:
        pass
    root.after(100, check_results)


def register():
    run_background("register", register_student,
                   *(entries[field].get() for field in
                     ("student_id", "name", "email", "program")))


def find():
    run_background("find", find_student, entries["student_id"].get())


def remove():
    student_id = entries["student_id"].get()
    if messagebox.askyesno("Confirm", f"Remove student {student_id}?"):
        run_background("remove", remove_student, student_id)


def refresh():
    run_background("list", list_students)


def export_csv():
    path = filedialog.asksaveasfilename(defaultextension=".csv",
                                       filetypes=[("CSV files", "*.csv")])
    if path:
        run_background("export", export_students, path)


def import_csv():
    path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    if path:
        run_background("import", import_students, path)


for label, command in (("Register", register), ("Find by ID", find),
                       ("Remove by ID", remove), ("List / Refresh", refresh),
                       ("Export CSV", export_csv), ("Import CSV", import_csv)):
    ttk.Button(form, text=label, command=command).pack(fill="x", pady=4)


if __name__ == "__main__":
    refresh()
    check_results()
    root.mainloop()
