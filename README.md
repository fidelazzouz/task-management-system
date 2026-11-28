
# Task Management System

A Python project built to practice Software Engineering,
Object-Oriented Programming, SOLID Principles, Design Patterns,
Database Integration, and Software Testing.

## Features

- Create and manage tasks
- Manage projects and their tasks
- Manage users
- Update task status
- Persistent task storage using SQLite
- Repository Pattern and repository abstraction
- Dependency Injection
- Logging and exception handling
- Unit and integration testing with Pytest

## Project Structure

```text
task-management-system/
├── app/
│   ├── database/
│   │   ├── __init__.py
│   │   └── connection.py
│   ├── models/
│   ├── repositories/
│   └── services/
├── tests/
├── main.py
├── README.md
└── .gitignore
```

## Technologies

- Python 3
- SQLite
- Git
- Pytest
- pytest-cov
- Object-Oriented Programming
- SOLID Principles
- Repository Pattern
- Dependency Injection

## Setup

Clone the repository:

```bash
git clone https://github.com/fidelazzouz/task-management-system.git
cd task-management-system
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install the project dependencies:

```bash
python3 -m pip install pytest pytest-cov
```

## Run the Application

```bash
python3 main.py
```

The application creates the SQLite database automatically
when it starts.

## Run Tests

Run all tests:

```bash
python3 -m pytest -v
```

Run tests with coverage:

```bash
python3 -m pytest --cov=app --cov-report=term-missing
```

## Database

Tasks are stored in a local SQLite database named
`task_management.db`.

The database file is generated automatically and is not
included in version control.

## Logging

Application logs are stored in `app.log`.

## Current Limitations

- User SQL and MongoDB repositories are placeholders and do
  not currently implement real database persistence.
- Welcome email notifications are logged but not actually sent.
- Project storage is currently in memory.

## Project Status

This project is being developed as part of a practical
Software Engineering learning journey.
