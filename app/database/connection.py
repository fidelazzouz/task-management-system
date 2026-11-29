import sqlite3

DATABASE_PATH = "task_management.db"


def create_connection(database_path=DATABASE_PATH):

    connection = sqlite3.connect(database_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        foreign_keys_enabled = connection.execute("PRAGMA foreign_keys").fetchone()[0]

        if foreign_keys_enabled != 1:
            raise sqlite3.DatabaseError("Failed to enable foreign key constraints")

        return connection

    except sqlite3.Error:
        connection.close()
        raise
