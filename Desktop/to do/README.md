# Daily Routine / To-Do List Web App

A Django-based daily routine and task management web application with user authentication, task creation, editing, deletion, completion status, and dashboard views.

## Features

- User registration, login, and logout
- Secure task ownership per user
- Create, edit, delete, and complete tasks
- View today's tasks, upcoming tasks, and completed tasks
- Filter tasks by date
- Responsive Bootstrap UI
- AJAX completion toggle and delete confirmation

## Setup

1. Create a virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Run migrations:
   ```powershell
   python manage.py migrate
   ```
4. Create a superuser (optional):
   ```powershell
   python manage.py createsuperuser
   ```
5. Start the development server:
   ```powershell
   python manage.py runserver
   ```

Then open `http://localhost:8000/` in the browser.
