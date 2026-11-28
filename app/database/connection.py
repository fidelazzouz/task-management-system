import sqlite3

DATABASE_PATH = "task_management.db"


def create_connection(database_path=DATABASE_PATH):
    return sqlite3.connect(database_path)


def create_tasks_table(database_path=DATABASE_PATH):
    connection = create_connection(database_path)

    try:
        query = """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT NOT NULL,
            status TEXT NOT NULL
        )
        """

        connection.execute(query)
        connection.commit()

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()
