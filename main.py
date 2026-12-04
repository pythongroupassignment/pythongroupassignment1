from services import StudentRegistry
from exceptions import RegistrationError


def main():
    registry = StudentRegistry()
    print("Student Registration System (command-line version)")

    while True:
        print("\\n1. Register student")
        print("2. Find student")
        print("3. List students")
        print("4. Remove student")
        print("5. Exit")
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                student = registry.register_student(
                    input("Student ID: "),
                    input("Name: "),
                    input("Email: "),
                    input("Program: ")
                )
                print("Registered:", student)
            elif choice == "2":
                print(registry.find_student(input("Student ID: ")))
            elif choice == "3":
                students = registry.list_students()
                print("\\n".join(map(str, students)) if students
                      else "No students found.")
            elif choice == "4":
                print("Removed:", registry.remove_student(
                    input("Student ID: ")
                ))
            elif choice == "5":
                break
            else:
                print("Invalid option.")
        except RegistrationError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
