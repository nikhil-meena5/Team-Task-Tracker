
from io import BytesIO
from flask import send_file
from openpyxl import Workbook
from datetime import datetime, date
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.security import check_password_hash
from functools import wraps
from sqlalchemy import or_
from app import db
from app.models import Employee, Task, User


main = Blueprint('main', __name__)


# Login Protection
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('main.login'))

        return f(*args, **kwargs)

    return decorated_function


# Admin Protection
def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Access denied. Admin permission required.')
            return redirect(url_for('main.dashboard'))

        return f(*args, **kwargs)

    return decorated_function


# Login Route
@main.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            session.clear()
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role

            return redirect(url_for('main.dashboard'))

        flash('Invalid username or password.')

    return render_template('login.html')


# Logout Route
@main.route('/logout', methods=['POST'])
@login_required
def logout():
    session.clear()
    return redirect(url_for('main.login'))


# Dashboard and Search
@main.route('/')
@login_required
def dashboard():

    employees = Employee.query.all()
    search = request.args.get('search', '').strip()

    if session.get('role') == 'admin':
        task_query = Task.query

    else:
        user = db.session.get(User, session['user_id'])

        if user and user.employee_id:
            task_query = Task.query.filter_by(
                assigned_to=user.employee_id
            )
        else:
            task_query = Task.query.filter_by(task_id=-1)

    # Search by Task Title or Employee Name
    if search:
        search_text = f'%{search}%'

        task_query = task_query.join(Employee).filter(
            or_(
                Task.task_title.ilike(search_text),
                Employee.employee_name.ilike(search_text)
            )
        )

    tasks = task_query.all()

    today = date.today()

    return render_template(
        'index.html',
        tasks=tasks,
        employees=employees,
        today=today,
        search=search
    )


# Add Employee
@main.route('/add-employee', methods=['POST'])
@admin_required
def add_employee():

    employee_name = request.form.get(
        'employee_name', ''
    ).strip()

    if employee_name:
        employee = Employee(employee_name=employee_name)
        db.session.add(employee)
        db.session.commit()
        flash('Employee added successfully.')

    else:
        flash('Please fill the employee name.')

    return redirect(url_for('main.dashboard'))


# Add Task
@main.route('/add-task', methods=['POST'])
@admin_required
def add_task():

    task_title = request.form.get('task_title', '').strip()
    description = request.form.get('description', '')
    assigned_to = request.form.get('assigned_to')
    deadline = request.form.get('deadline')

    # Required Field Validation
    if not task_title or not assigned_to or not deadline:
        flash('Please fill all required task fields.')
        return redirect(url_for('main.dashboard'))

    # Task Title Length Validation
    if len(task_title) > 150:
        flash('Task title cannot exceed 150 characters.')
        return redirect(url_for('main.dashboard'))

    # Employee Validation
    employee = db.session.get(Employee, assigned_to)

    if not employee:
        flash('Please select a valid employee.')
        return redirect(url_for('main.dashboard'))

    # Deadline Validation
    try:
        task_deadline = datetime.strptime(
            deadline, '%Y-%m-%d'
        ).date()
    except ValueError:
        flash('Invalid deadline.')
        return redirect(url_for('main.dashboard'))

    # Create Task
    task = Task(
        task_title=task_title,
        description=description,
        assigned_to=employee.employee_id,
        deadline=task_deadline,
        status='Pending'
    )

    db.session.add(task)
    db.session.commit()

    flash('Task created successfully.')
    return redirect(url_for('main.dashboard'))


# Edit Task
@main.route('/edit-task/<int:task_id>', methods=['GET', 'POST'])
@admin_required
def edit_task(task_id):

    task = Task.query.get_or_404(task_id)
    employees = Employee.query.all()

    if request.method == 'POST':

        task_title = request.form.get(
            'task_title', ''
        ).strip()

        description = request.form.get('description', '')
        assigned_to = request.form.get('assigned_to')
        deadline = request.form.get('deadline')

        # Required Field Validation
        if not task_title or not assigned_to or not deadline:
            flash('Please fill all required fields.')
            return redirect(
                url_for('main.edit_task', task_id=task_id)
            )

        # Task Title Length Validation
        if len(task_title) > 150:
            flash('Task title cannot exceed 150 characters.')
            return redirect(
                url_for('main.edit_task', task_id=task_id)
            )

        # Employee Validation
        employee = db.session.get(Employee, assigned_to)

        if not employee:
            flash('Please select a valid employee.')
            return redirect(
                url_for('main.edit_task', task_id=task_id)
            )

        # Deadline Validation
        try:
            task_deadline = datetime.strptime(
                deadline, '%Y-%m-%d'
            ).date()
        except ValueError:
            flash('Invalid deadline.')
            return redirect(
                url_for('main.edit_task', task_id=task_id)
            )

        # Update Task
        task.task_title = task_title
        task.description = description
        task.assigned_to = employee.employee_id
        task.deadline = task_deadline

        db.session.commit()

        flash('Task updated successfully.')
        return redirect(url_for('main.dashboard'))

    return render_template(
        'edit_task.html',
        task=task,
        employees=employees
    )


# Delete Task
@main.route('/delete-task/<int:task_id>', methods=['POST'])
@admin_required
def delete_task(task_id):

    task = Task.query.get_or_404(task_id)

    db.session.delete(task)
    db.session.commit()

    flash('Task deleted successfully.')
    return redirect(url_for('main.dashboard'))


# Update Task Status
@main.route('/update-status/<int:task_id>', methods=['POST'])
@login_required
def update_status(task_id):

    task = Task.query.get_or_404(task_id)

    if session.get('role') != 'admin':
        user = db.session.get(User, session['user_id'])

        if not user or task.assigned_to != user.employee_id:
            flash('You cannot update another employee task.')
            return redirect(url_for('main.dashboard'))

    new_status = request.form.get('status')

    if new_status in ['Pending', 'In Progress', 'Completed']:
        task.status = new_status
        db.session.commit()
        flash('Task status updated successfully.')

    return redirect(url_for('main.dashboard'))


# Task Report
@main.route('/report')
@login_required
def report():

    total_tasks = Task.query.count()

    pending_tasks = Task.query.filter_by(
        status='Pending'
    ).count()

    in_progress_tasks = Task.query.filter_by(
        status='In Progress'
    ).count()

    completed_tasks = Task.query.filter_by(
        status='Completed'
    ).count()

    return render_template(
        'report.html',
        total_tasks=total_tasks,
        pending_tasks=pending_tasks,
        in_progress_tasks=in_progress_tasks,
        completed_tasks=completed_tasks
    )


# Export Tasks to Excel
@main.route('/export-excel')
@login_required
def export_excel():

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Task Report'

    # Excel Column Headings
    sheet.append([
        'Task ID',
        'Task Title',
        'Description',
        'Assigned Employee',
        'Deadline',
        'Status'
    ])

    # Fetch Tasks from Database
    tasks = Task.query.all()

    for task in tasks:
        sheet.append([
            task.task_id,
            task.task_title,
            task.description,
            task.employee.employee_name,
            task.deadline.strftime('%Y-%m-%d'),
            task.status
        ])

    # Save Workbook in Memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name='Team_Task_Report.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )


# Delete Employee
@main.route('/delete-employee/<int:employee_id>', methods=['POST'])
@admin_required
def delete_employee(employee_id):

    employee = db.session.get(Employee, employee_id)

    if not employee:
        flash('Employee not found.')
        return redirect(url_for('main.dashboard'))

    assigned_tasks = Task.query.filter_by(
        assigned_to=employee_id
    ).first()

    linked_user = User.query.filter_by(
        employee_id=employee_id
    ).first()

    if assigned_tasks or linked_user:
        flash(
            'Cannot delete employee. Related tasks or user account exist.'
        )
        return redirect(url_for('main.dashboard'))

    db.session.delete(employee)
    db.session.commit()

    flash('Employee deleted successfully!')
    return redirect(url_for('main.dashboard'))
