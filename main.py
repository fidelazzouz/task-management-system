import logging
import sqlite3

from app.models import Task, User, Project

from app.services import (
    TaskService,
    ProjectService,
    RegistrationService,
    NotificationService,
    ProfileReportGenerator,
)

from app.repositories import (
    SQLiteUserRepository,
    SQLiteProjectRepository,
    SQLiteTaskRepository,
)

from app.database import initialize_database

logging.basicConfig(
    level=logging.INFO,
    filename="app.log",
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)


def main():

    # Initialize database and apply pending migrations.
    initialize_database()

    # Create SQLite repositories.
    user_repository = SQLiteUserRepository()
    project_repository = SQLiteProjectRepository()
    task_repository = SQLiteTaskRepository()

    # Register user.
    user = User("fidel", "fidel@example.com")

    registration_service = RegistrationService(user_repository)

    try:
        registered = registration_service.register(user)
    except sqlite3.IntegrityError:
        logging.warning("Demo user already exists in the database.")
        print("Demo user already exists. No new data was created.")
        return

    if not registered:
        logging.error("User registration failed.")
        return

    # Create project associated with the registered user.
    project = Project(
        "Task Management",
        "My first software engineering project",
        user_id=user.id,
    )

    project_service = ProjectService(project_repository)

    if not project_service.create_project(project):
        logging.error("Project creation failed.")
        return

    # Create tasks associated with the project.
    task1 = Task(
        "Learn Python",
        "Study modules and packages",
        "high",
    )

    task2 = Task(
        "Learn SOLID",
        "Practice SOLID principles",
        "medium",
    )

    task_service = TaskService(task_repository)

    if not task_service.create_task(task1, project.id):
        logging.error("Failed to create task: %s", task1.title)
        return

    if not task_service.create_task(task2, project.id):
        logging.error("Failed to create task: %s", task2.title)
        return

    # Update task status.
    if not task_service.update_task_status(task1, "in_progress"):
        logging.error("Failed to update task: %s", task1.title)
        return

    # Send welcome notification.
    notification_service = NotificationService()
    notification_service.send_welcome_email(user)

    # Generate user profile report.
    report_generator = ProfileReportGenerator(project_repository)
    report = report_generator.generate_profile_report(user)

    print("\n" + report)

    # Display tasks belonging to this project.
    print("\nProject Tasks:")

    for task in task_service.get_all_tasks(project.id):
        print(task)

    # Display all persisted tasks.
    print("\nAll Tasks in SQLite:")

    for task in task_service.get_all_tasks():
        print(task)


if __name__ == "__main__":
    main()
