import queue
import threading
import customtkinter as ctk
from tkinter import messagebox, filedialog

from services import StudentRegistry


ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class StudentRegistrationApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Student Registration System")
        self.geometry("900x650")
        self.minsize(760, 560)

        self.registry = StudentRegistry()
        self.results = queue.Queue()

        self._build_ui()
        self.after(100, self._check_results)

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        header = ctk.CTkFrame(self, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(
            header,
            text="Student Registration System",
            font=ctk.CTkFont(size=26, weight="bold")
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            header,
            text="Manage student records",
            font=ctk.CTkFont(size=14)
        ).pack(pady=(0, 18))

        # Main content
        content = ctk.CTkFrame(self)
        content.grid(
            row=1, column=0,
            padx=20, pady=20,
            sticky="nsew"
        )

        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(1, weight=1)

        # Registration form
        form = ctk.CTkFrame(content)
        form.grid(
            row=0, column=0,
            rowspan=2,
            padx=(15, 10),
            pady=15,
            sticky="nsew"
        )

        ctk.CTkLabel(
            form,
            text="Register a Student",
            font=ctk.CTkFont(size=19, weight="bold")
        ).pack(padx=18, pady=(20, 15))

        self.student_id = self._entry(form, "Student ID")
        self.name = self._entry(form, "Full name")
        self.email = self._entry(form, "Email address")
        self.program = self._entry(form, "Program / Department")

        ctk.CTkButton(
            form,
            text="Register Student",
            command=self.register
        ).pack(fill="x", padx=18, pady=(15, 8))

        ctk.CTkButton(
            form,
            text="Find by ID",
            command=self.find,
            fg_color="transparent",
            border_width=1
        ).pack(fill="x", padx=18, pady=8)

        ctk.CTkButton(
            form,
            text="Remove by ID",
            command=self.remove,
            fg_color="#A83232",
            hover_color="#842626"
        ).pack(fill="x", padx=18, pady=8)

        ctk.CTkButton(
            form,
            text="List Students",
            command=self.list_students,
            fg_color="#16804A",
            hover_color="#106339"
        ).pack(fill="x", padx=18, pady=8)

        # File import/export controls. File operations are implemented
        # in file_handler.py and called through StudentRegistry.
        ctk.CTkButton(
            form,
            text="Export Students to CSV",
            command=self.export_students,
            fg_color="#245B9E",
            hover_color="#1B477C"
        ).pack(fill="x", padx=18, pady=(18, 8))

        ctk.CTkButton(
            form,
            text="Import Students from CSV",
            command=self.import_students,
            fg_color="#7A4DA0",
            hover_color="#603B7F"
        ).pack(fill="x", padx=18, pady=8)

        # Student records area
        records = ctk.CTkFrame(content)
        records.grid(
            row=0, column=1,
            padx=(10, 15),
            pady=15,
            sticky="nsew"
        )

        records.grid_columnconfigure(0, weight=1)
        records.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(records, fg_color="transparent")
        top.grid(
            row=0, column=0,
            padx=12, pady=12,
            sticky="ew"
        )

        ctk.CTkLabel(
            top,
            text="Student Records",
            font=ctk.CTkFont(size=19, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            top,
            text="Refresh",
            width=90,
            command=self.refresh
        ).pack(side="right")

        self.records_box = ctk.CTkTextbox(records, wrap="word")
        self.records_box.grid(
            row=1, column=0,
            padx=12, pady=(0, 12),
            sticky="nsew"
        )

        # Status bar
        self.status = ctk.CTkLabel(
            content,
            text="Ready",
            anchor="w"
        )
        self.status.grid(
            row=2, column=0,
            columnspan=2,
            padx=18, pady=(0, 12),
            sticky="ew"
        )

    def _entry(self, parent, placeholder):
        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            width=250
        )
        entry.pack(fill="x", padx=18, pady=7)
        return entry

    # Background task runner
    def _run_background(self, operation, *args):
        self.status.configure(text="Working...")

        def worker():
            try:
                result = operation(*args)
                self.results.put(("success", result))
            except Exception as error:
                self.results.put(("error", error))

        threading.Thread(target=worker, daemon=True).start()

    # Process background results on the GUI thread
    def _check_results(self):
        try:
            while True:
                kind, result = self.results.get_nowait()

                if kind == "error":
                    messagebox.showerror("Operation failed", str(result))
                    self.status.configure(text="Operation failed")
                    continue

                self.status.configure(text="Operation completed")

                if isinstance(result, list):
                    self._show_students(result)

                elif isinstance(result, dict) and {
                    "imported", "skipped", "errors"
                }.issubset(result):
                    summary = (
                        "Import completed.\n\n"
                        f"Successfully imported: {result['imported']}\n"
                        f"Skipped: {result['skipped']}"
                    )
                    if result["errors"]:
                        summary += "\n\nIssues:\n" + "\n".join(
                            result["errors"][:10]
                        )
                        if len(result["errors"]) > 10:
                            summary += (
                                f"\n...and {len(result['errors']) - 10} "
                                "more issue(s)."
                            )
                    messagebox.showinfo("Import results", summary)
                    self.refresh()

                elif result is not None:
                    messagebox.showinfo("Success", str(result))
                    self.refresh()

        except queue.Empty:
            pass

        self.after(100, self._check_results)

    # Register student
    def register(self):
        values = (
            self.student_id.get(),
            self.name.get(),
            self.email.get(),
            self.program.get()
        )
        self._run_background(self.registry.register_student, *values)

    # Find student
    def find(self):
        sid = self.student_id.get().strip()
        if not sid:
            messagebox.showwarning(
                "Missing ID",
                "Enter a Student ID first."
            )
            return

        self._run_background(self.registry.find_student, sid)

    # Remove student
    def remove(self):
        sid = self.student_id.get().strip()
        if not sid:
            messagebox.showwarning(
                "Missing ID",
                "Enter a Student ID first."
            )
            return

        if messagebox.askyesno(
            "Confirm removal",
            f"Remove student '{sid}'?"
        ):
            self._run_background(self.registry.remove_student, sid)

    # List all students
    def list_students(self):
        self.status.configure(text="Loading student records...")
        self._run_background(self.registry.list_students)

    # Refresh records
    def refresh(self):
        self._run_background(self.registry.list_students)

    # Ask the user where to save the CSV; actual export is in services/file_handler.
    def export_students(self):
        file_path = filedialog.asksaveasfilename(
            title="Export student records",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="students_export.csv"
        )
        if file_path:
            self._run_background(
                self.registry.export_students,
                file_path
            )

    # Ask the user which CSV to import; actual import is in services/file_handler.
    def import_students(self):
        file_path = filedialog.askopenfilename(
            title="Import student records",
            filetypes=[("CSV files", "*.csv")]
        )
        if not file_path:
            return

        if messagebox.askyesno(
            "Confirm import",
            "Import student records from this CSV file?\n\n"
            "Existing student IDs will not be overwritten."
        ):
            self._run_background(
                self.registry.import_students,
                file_path
            )

    # Display student records
    def _show_students(self, students):
        self.records_box.delete("1.0", "end")

        if not students:
            self.records_box.insert("end", "No students registered yet.")
            return

        self.records_box.insert(
            "end",
            f"TOTAL STUDENTS: {len(students)}\n"
            + "=" * 35 + "\n\n"
        )

        for number, student in enumerate(students, start=1):
            self.records_box.insert(
                "end",
                f"STUDENT #{number}\n"
                f"{student}\n"
                + "-" * 35 + "\n\n"
            )


if __name__ == "__main__":
    app = StudentRegistrationApp()
    app.mainloop()
