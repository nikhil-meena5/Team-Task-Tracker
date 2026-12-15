from getpass import getpass
from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    print("Create Admin Account")

    username = input("Enter admin username: ").strip()
    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not username or not password:
        print("Username and password cannot be empty.")

    elif password != confirm_password:
        print("Passwords do not match.")

    elif User.query.filter_by(username=username).first():
        print("This username already exists.")

    else:
        admin = User(
            username=username,
            password_hash=generate_password_hash(password),
            role='admin'
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin account created successfully!")