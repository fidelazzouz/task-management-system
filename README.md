# Task Management System

A Python-based Task Management System developed to practice Software Engineering, Object-Oriented Programming, SOLID Principles, Design Patterns, Database Engineering, and Software Testing.

## Features

- Create and manage users
- Create and manage projects
- Create, update, retrieve, and delete tasks
- Associate projects with users
- Associate tasks with projects
- Validate task priorities and statuses
- Persistent SQLite database storage
- Database schema initialization and versioning
- Database migration support
- Foreign key constraints and referential integrity
- Repository Pattern and repository abstraction
- In-memory and SQLite repository implementations
- Service Layer and Dependency Injection
- Logging and exception handling
- Unit and integration testing with Pytest

## Project Structure

```text
task-managment-system/
├── app/
│   ├── database/
│   │   ├── migrations/
│   │   │   └── v001_initial_relational_schema.py
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   ├── initialization.py
│   │   └── schema.py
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
- SQL
- Git and GitHub
- Pytest
- pytest-cov
- Object-Oriented Programming
- SOLID Principles
- Repository Pattern
- Dependency Injection
- Database Transactions and Migrations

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

Install the development dependencies:

```bash
python3 -m pip install pytest pytest-cov
```

SQLite is included in Python's standard library, so no separate SQLite package is required.

## Run the Application

```bash
python3 main.py
```

The application initializes the SQLite database when it starts.

Database initialization includes schema creation and migration version management.

**Important:** If you already have an older database, make a backup before running the application because initialization may migrate its existing data.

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

The application uses SQLite for persistent storage.

The relational database consists of three main tables:

- `users`: Stores user information.
- `projects`: Stores projects associated with users.
- `tasks`: Stores tasks associated with projects.

### Relationships

- One User can have multiple Projects.
- One Project can have multiple Tasks.

Foreign key constraints enforce referential integrity.

Deleting a user cascades to their projects and associated tasks. Deleting a project cascades to its tasks.

### Database Migrations

The database uses SQLite's `PRAGMA user_version` to track its schema version.

The initialization process checks the current version and applies the required migration when necessary.

The initial migration also supports migrating an existing legacy tasks-only database into the relational schema.

Database files and backups are excluded from version control.

## Logging

Application logs are stored in `app.log`.

## Current Limitations

- Welcome email notifications are logged but are not actually sent.
- The application currently provides a basic command-line demonstration through `main.py`.
- Authentication and authorization have not yet been implemented.
- No REST API or web interface is currently available.

## Project Status

This project is being developed as a practical Software Engineering learning project, with a focus on clean architecture, database engineering, maintainability, and testing.