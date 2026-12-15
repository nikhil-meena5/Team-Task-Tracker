
from getpass import getpass
from app import create_app, db
from app.models import User, Employee
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():

    print("Create Employee User Account")

    employees = Employee.query.all()

    if not employees:
        print("No employees found. Please add an employee first.")

    else:
        print("\nAvailable Employees:")

        for employee in employees:
            print(f"{employee.employee_id}. {employee.employee_name}")

        try:
            employee_id = int(input("\nEnter Employee ID: "))
            employee = db.session.get(Employee, employee_id)

            if not employee:
                print("Invalid Employee ID.")

            elif User.query.filter_by(employee_id=employee_id).first():
                print("This employee already has a user account.")

            else:
                username = input("Enter username: ").strip()
                password = getpass("Enter password: ")
                confirm_password = getpass("Confirm password: ")

                if not username or not password:
                    print("Username and password cannot be empty.")

                elif password != confirm_password:
                    print("Passwords do not match.")

                elif User.query.filter_by(username=username).first():
                    print("Username already exists.")

                else:
                    user = User(
                        username=username,
                        password_hash=generate_password_hash(password),
                        role='user',
                        employee_id=employee_id
                    )

                    db.session.add(user)
                    db.session.commit()

                    print("User account created successfully!")

        except ValueError:
            print("Please enter a valid Employee ID.")
