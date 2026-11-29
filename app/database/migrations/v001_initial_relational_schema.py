from app.database.schema import create_schema


def upgrade(connection):

    current_version = connection.execute("PRAGMA user_version").fetchone()[0]

    if current_version != 0:
        raise RuntimeError(f"Migration requires version 0, got {current_version}")

    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
          AND name NOT LIKE 'sqlite_%'
    """).fetchall()

    table_names = {table[0] for table in tables}

    # Handle a completely new database.
    if not table_names:
        create_schema(connection)
        connection.execute("PRAGMA user_version = 1")
        return

    # Handle migration from the legacy tasks-only database.
    if table_names != {"tasks"}:
        raise RuntimeError("Unexpected database structure for legacy migration")

    # Validate the legacy tasks table structure.
    columns = connection.execute("PRAGMA table_info(tasks)").fetchall()

    column_names = {column[1] for column in columns}

    expected_columns = {
        "id",
        "title",
        "description",
        "priority",
        "status",
    }

    if column_names != expected_columns:
        raise RuntimeError("Unexpected legacy tasks table structure")

    # Create the users table.
    connection.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE
        )
    """)

    # Create the projects table.
    connection.execute("""
        CREATE TABLE projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)

    # Create the legacy user.
    user_cursor = connection.execute(
        """
        INSERT INTO users (username, email)
        VALUES (?, ?)
        """,
        ("legacy_user", "legacy_user@example.com"),
    )

    user_id = user_cursor.lastrowid

    # Create the legacy project.
    project_cursor = connection.execute(
        """
        INSERT INTO projects (name, description, user_id)
        VALUES (?, ?, ?)
        """,
        (
            "Legacy Tasks",
            "Migrated tasks from the legacy database",
            user_id,
        ),
    )

    project_id = project_cursor.lastrowid

    # Create the new tasks table.
    connection.execute("""
        CREATE TABLE tasks_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT NOT NULL
                CHECK (priority IN ('low', 'medium', 'high')),
            status TEXT NOT NULL DEFAULT 'todo'
                CHECK (status IN ('todo', 'in_progress', 'done')),
            project_id INTEGER NOT NULL,
            FOREIGN KEY (project_id)
                REFERENCES projects(id)
                ON DELETE CASCADE
        )
    """)

    # Copy legacy tasks while preserving their IDs and values.
    connection.execute(
        """
        INSERT INTO tasks_new (
            id,
            title,
            description,
            priority,
            status,
            project_id
        )
        SELECT
            id,
            title,
            description,
            priority,
            status,
            ?
        FROM tasks
        """,
        (project_id,),
    )

    # Replace the old tasks table.
    connection.execute("DROP TABLE tasks")

    connection.execute("ALTER TABLE tasks_new RENAME TO tasks")

    # Mark the migration as completed.
    connection.execute("PRAGMA user_version = 1")
