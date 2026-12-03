import sqlite3

import pytest

from app.database import create_connection, initialize_database


@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "test_database.db"


@pytest.fixture
def legacy_database_path(tmp_path):
    return tmp_path / "legacy_database.db"


def create_legacy_database(database_path, tasks=None):
    connection = sqlite3.connect(database_path)

    try:
        connection.execute("""
            CREATE TABLE tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                priority TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'todo'
            )
        """)

        if tasks:
            connection.executemany(
                """
                INSERT INTO tasks (
                    id, title, description, priority, status
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                tasks,
            )

        connection.commit()

    finally:
        connection.close()


def test_initialize_new_database_creates_tables(database_path):
    initialize_database(database_path)

    connection = create_connection(database_path)

    try:
        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
        """).fetchall()

        table_names = {row[0] for row in tables}

        assert table_names == {"users", "projects", "tasks"}

        version = connection.execute("PRAGMA user_version").fetchone()[0]

        assert version == 1

    finally:
        connection.close()


def test_initialize_database_enables_foreign_keys(database_path):
    initialize_database(database_path)

    connection = create_connection(database_path)

    try:
        foreign_keys = connection.execute("PRAGMA foreign_keys").fetchone()[0]

        assert foreign_keys == 1

    finally:
        connection.close()


def test_initialize_database_creates_correct_columns(database_path):
    initialize_database(database_path)

    connection = create_connection(database_path)

    try:
        expected_columns = {
            "users": {"id", "username", "email"},
            "projects": {"id", "name", "description", "user_id"},
            "tasks": {
                "id",
                "title",
                "description",
                "priority",
                "status",
                "project_id",
            },
        }

        for table_name, expected in expected_columns.items():
            columns = connection.execute(f"PRAGMA table_info({table_name})").fetchall()

            actual = {column[1] for column in columns}

            assert actual == expected

    finally:
        connection.close()


def test_legacy_migration_preserves_tasks(legacy_database_path):
    legacy_tasks = [
        (1, "Learn SQLite", "Integrate SQLite with Python", "high", "todo"),
        (2, "Learn Python", "Study modules and packages", "medium", "in_progress"),
        (3, "Learn SOLID", "Practice SOLID principles", "low", "done"),
    ]

    create_legacy_database(legacy_database_path, legacy_tasks)

    initialize_database(legacy_database_path)

    connection = create_connection(legacy_database_path)

    try:
        migrated_tasks = connection.execute("""
            SELECT id, title, description, priority, status
            FROM tasks
            ORDER BY id
        """).fetchall()

        assert migrated_tasks == legacy_tasks

    finally:
        connection.close()


def test_legacy_migration_creates_legacy_user_and_project(
    legacy_database_path,
):
    create_legacy_database(legacy_database_path)

    initialize_database(legacy_database_path)

    connection = create_connection(legacy_database_path)

    try:
        user = connection.execute("""
            SELECT username, email
            FROM users
        """).fetchone()

        project = connection.execute("""
            SELECT name, description
            FROM projects
        """).fetchone()

        assert user == (
            "legacy_user",
            "legacy_user@example.com",
        )

        assert project == (
            "Legacy Tasks",
            "Migrated tasks from the legacy database",
        )

    finally:
        connection.close()


def test_legacy_migration_assigns_tasks_to_legacy_project(
    legacy_database_path,
):
    create_legacy_database(
        legacy_database_path,
        [(1, "Legacy Task", "Description", "high", "todo")],
    )

    initialize_database(legacy_database_path)

    connection = create_connection(legacy_database_path)

    try:
        task_project_id = connection.execute(
            "SELECT project_id FROM tasks WHERE id = 1"
        ).fetchone()[0]

        project_user_id = connection.execute(
            "SELECT user_id FROM projects WHERE id = ?",
            (task_project_id,),
        ).fetchone()[0]

        assert task_project_id > 0
        assert project_user_id > 0

    finally:
        connection.close()


def test_migration_preserves_referential_integrity(legacy_database_path):
    create_legacy_database(
        legacy_database_path,
        [(1, "Legacy Task", "Description", "high", "todo")],
    )

    initialize_database(legacy_database_path)

    connection = create_connection(legacy_database_path)

    try:
        violations = connection.execute("PRAGMA foreign_key_check").fetchall()

        assert violations == []

    finally:
        connection.close()


def test_migration_is_idempotent(legacy_database_path):
    create_legacy_database(
        legacy_database_path,
        [(1, "Legacy Task", "Description", "high", "todo")],
    )

    initialize_database(legacy_database_path)
    initialize_database(legacy_database_path)

    connection = create_connection(legacy_database_path)

    try:
        task_count = connection.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]

        user_count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]

        project_count = connection.execute("SELECT COUNT(*) FROM projects").fetchone()[
            0
        ]

        assert task_count == 1
        assert user_count == 1
        assert project_count == 1

    finally:
        connection.close()


def test_initialize_database_rejects_future_version(database_path):
    connection = sqlite3.connect(database_path)

    try:
        connection.execute("PRAGMA user_version = 999")
        connection.commit()

    finally:
        connection.close()

    with pytest.raises(
        RuntimeError,
        match="newer than supported version",
    ):
        initialize_database(database_path)

    connection = sqlite3.connect(database_path)

    try:
        version = connection.execute("PRAGMA user_version").fetchone()[0]

        assert version == 999

    finally:
        connection.close()


def test_migration_rejects_unexpected_legacy_structure(database_path):
    connection = sqlite3.connect(database_path)

    try:
        connection.execute("""
            CREATE TABLE unexpected_table (
                id INTEGER PRIMARY KEY
            )
        """)

        connection.commit()

    finally:
        connection.close()

    with pytest.raises(
        RuntimeError,
        match="Unexpected database structure",
    ):
        initialize_database(database_path)


def test_migration_rejects_invalid_legacy_columns(database_path):
    connection = sqlite3.connect(database_path)

    try:
        connection.execute("""
            CREATE TABLE tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT
            )
        """)

        connection.commit()

    finally:
        connection.close()

    with pytest.raises(
        RuntimeError,
        match="Unexpected legacy tasks table structure",
    ):
        initialize_database(database_path)


def test_failed_migration_rolls_back_all_changes(database_path):
    create_legacy_database(
        database_path,
        [(1, "Invalid Task", "Description", "urgent", "todo")],
    )

    with pytest.raises(sqlite3.IntegrityError):
        initialize_database(database_path)

    connection = sqlite3.connect(database_path)

    try:
        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
        """).fetchall()

        table_names = {row[0] for row in tables}

        assert table_names == {"tasks"}

        task = connection.execute("SELECT id, title, priority FROM tasks").fetchone()

        assert task == (1, "Invalid Task", "urgent")

        version = connection.execute("PRAGMA user_version").fetchone()[0]

        assert version == 0

    finally:
        connection.close()


def test_new_database_rejects_invalid_priority(database_path):
    initialize_database(database_path)

    connection = create_connection(database_path)

    try:
        connection.execute("""
            INSERT INTO users (username, email)
            VALUES ('test_user', 'test@example.com')
        """)

        connection.execute("""
            INSERT INTO projects (name, description, user_id)
            VALUES ('Test Project', 'Description', 1)
        """)

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                INSERT INTO tasks (
                    title, description, priority, status, project_id
                )
                VALUES (
                    'Invalid Task', 'Description', 'urgent', 'todo', 1
                )
            """)

    finally:
        connection.close()


def test_new_database_rejects_invalid_status(database_path):
    initialize_database(database_path)

    connection = create_connection(database_path)

    try:
        connection.execute("""
            INSERT INTO users (username, email)
            VALUES ('test_user', 'test@example.com')
        """)

        connection.execute("""
            INSERT INTO projects (name, description, user_id)
            VALUES ('Test Project', 'Description', 1)
        """)

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                INSERT INTO tasks (
                    title, description, priority, status, project_id
                )
                VALUES (
                    'Invalid Task', 'Description', 'high', 'invalid', 1
                )
            """)

    finally:
        connection.close()


def test_new_database_rejects_nonexistent_project(database_path):
    initialize_database(database_path)

    connection = create_connection(database_path)

    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                INSERT INTO tasks (
                    title, description, priority, status, project_id
                )
                VALUES (
                    'Orphan Task', 'Description', 'high', 'todo', 999
                )
            """)

    finally:
        connection.close()
