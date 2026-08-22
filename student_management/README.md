# Student Management System

A practical Flask + SQLite CRUD application built as the Module 4 final project.

## Features

- Add students
- View students
- Update students
- Delete students
- SQLite database
- Parameterized SQL queries
- Database error handling
- Flash messages
- Organized database functions
- Responsive HTML/CSS interface

## Project Structure

```text
student_management/
├── app.py
├── database.py
├── database.db        # created automatically
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── add_student.html
│   └── edit_student.html
└── static/
    └── style.css
```

## Run

Install Flask if needed:

```bash
pip install flask
```

Then:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000/
```

The SQLite database and `students` table are created automatically on startup.
