# Team Task Tracker

A web-based application built with Flask to help teams manage employees and track their assigned tasks efficiently.

## Features

- Admin and User login system.
- Role-based access control.
- Add and manage employees.
- Create tasks and assign them to employees.
- Set task deadlines.
- Update task status.
- Search tasks by title or employee name.
- Edit and delete tasks.
- Identify overdue tasks.
- View task reports with totals.
- Export task reports to Excel.

## Screenshots

### 1. Login Page

![Login Page](screenshots/login.png)

### 2. Dashboard

![Dashboard](screenshots/dashboard.png)

### 3. Create Task

![Create Task](screenshots/create-task.png)

### 4. Edit Task

![Edit Task](screenshots/edit-task.png)

### 5. Reports

![Reports](screenshots/reports.png)

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML
- CSS
- OpenPyXL
- python-dotenv

## Project Structure

```text
Team-Task-Tracker/
│
├── app/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── routes.py
│   └── __init__.py
│
├── screenshots/
│   ├── login.png
│   ├── dashboard.png
│   ├── create-task.png
│   ├── edit-task.png
│   └── reports.png
│
├── create_admin.py
├── create_user.py
├── requirements.txt
├── run.py
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/nikhil-meena5/Team-Task-Tracker.git
```

### 2. Open the project folder

```bash
cd Team-Task-Tracker
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the root project folder.

Generate a secure secret key using:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated key and add it to your `.env` file:

```env
SECRET_KEY=your-generated-secret-key
```

**Note:** Keep your `.env` file private. It is excluded from Git using `.gitignore` and should never be uploaded to GitHub.

### 7. Run the application

```bash
python run.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## User Roles

### Admin

- Manage employees.
- Create, edit and delete tasks.
- View all tasks.
- Access reports and Excel export.

### User

- View assigned tasks.
- Update the status of assigned tasks.

## Task Status

Tasks can have the following statuses:

- Pending
- In Progress
- Completed

Overdue tasks are identified based on their deadlines and completion status.

## Database

The application uses SQLite to store employee, user and task information.

## Testing

The application was manually tested for:

- Login with valid and invalid credentials.
- Role-based access.
- Empty form submissions.
- Task creation and updates.
- Search, edit and delete operations.
- Long task descriptions and title validation.
- Report generation and Excel export.

## Author

Developed as part of the Python Internship Final Project.