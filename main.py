"""Command-line menu. Run python main.py."""
from services import register_student, find_student, list_students, remove_student
from models import student_to_string
from exceptions import error_message


def main():
    while True:
        print("\n1. Register student\n2. Find student\n3. List students")
        print("4. Remove student\n5. Exit")
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                student = register_student(input("Student ID: "), input("Name: "),
                                           input("Email: "), input("Program: "))
                print("Registered:", student_to_string(student))
            elif choice == "2":
                print(student_to_string(find_student(input("Student ID: "))))
            elif choice == "3":
                students = list_students()
                if not students:
                    print("No students found.")
                for student in students:
                    print(student_to_string(student))
            elif choice == "4":
                print("Removed:", student_to_string(remove_student(input("Student ID: "))))
            elif choice == "5":
                break
            else:
                print("Invalid option.")
        except (ValueError, LookupError, OSError, SyntaxError) as error:
            print("Error:", error_message(error))


if __name__ == "__main__":
    main()
