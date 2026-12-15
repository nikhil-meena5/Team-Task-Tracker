
from app import db


class Employee(db.Model):
    __tablename__ = 'employees'

    employee_id = db.Column(db.Integer, primary_key=True)
    employee_name = db.Column(db.String(100), nullable=False)

    tasks = db.relationship('Task', backref='employee', lazy=True)


class Task(db.Model):
    __tablename__ = 'tasks'

    task_id = db.Column(db.Integer, primary_key=True)
    task_title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    assigned_to = db.Column(
        db.Integer,
        db.ForeignKey('employees.employee_id'),
        nullable=False
    )
    deadline = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), nullable=False, default='Pending')

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey('employees.employee_id'),
        nullable=True
    )

    