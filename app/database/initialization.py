from app.database.connection import DATABASE_PATH, create_connection
from app.database.migrations.v001_initial_relational_schema import upgrade

LATEST_SCHEMA_VERSION = 1


def initialize_database(database_path=DATABASE_PATH):
    connection = create_connection(database_path)

    try:
        connection.execute("BEGIN IMMEDIATE")

        current_version = connection.execute("PRAGMA user_version").fetchone()[0]

        if current_version == 0:
            upgrade(connection)

        elif current_version > LATEST_SCHEMA_VERSION:
            raise RuntimeError(
                f"Database version {current_version} is newer "
                f"than supported version {LATEST_SCHEMA_VERSION}"
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
