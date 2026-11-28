import logging

from app.models import Task, User, Project

from app.services import (
    TaskService,
    ProjectService,
    RegistrationService,
    NotificationService,
    ProfileReportGenerator,
)

from app.repositories import (
    InMemoryUserRepository,
    SQLiteTaskRepository,
)

from app.database import create_tasks_table

logging.basicConfig(
    level=logging.INFO,
    filename="app.log",
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)


def main():

    # Initialize database
    create_tasks_table()

    # Create task repository
    task_repository = SQLiteTaskRepository()

    # Create user
    user = User("fidel", "fidel@example.com")

    # Create project
    project = Project("Task Management", "My first software engineering project")

    user.add_project(project)

    # Create tasks
    task1 = Task("Learn Python", "Study modules and packages", "high")

    task2 = Task("Learn SOLID", "Practice SOLID principles", "medium")

    # Task Service
    task_service = TaskService(task_repository)

    task_service.create_task(task1)
    task_service.create_task(task2)

    # Project Service
    project_service = ProjectService()

    project_service.create_project(project)

    project_service.add_task_to_project(project, task1)
    project_service.add_task_to_project(project, task2)

    # Update task
    task_service.update_task_status(task1, "in_progress")

    # User Registration
    user_repository = InMemoryUserRepository()

    registration_service = RegistrationService(user_repository)
    registration_service.register(user)

    # Notification
    notification_service = NotificationService()
    notification_service.send_welcome_email(user)

    # Profile Report
    report_generator = ProfileReportGenerator()
    report = report_generator.generate_profile_report(user)

    print("\n" + report)

    # Display tasks
    print("\nProject Tasks:")

    for task in project.get_tasks():
        print(task)

    # Display all persisted tasks
    print("\nAll Tasks in SQLite:")

    for task in task_service.get_all_tasks():
        print(task)


if __name__ == "__main__":
    main()
