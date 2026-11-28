
import os
import sqlite3
import sys
from pathlib import Path

from models import Note, Resource


# مسیر اصلی پروژه
if getattr(sys, "frozen", False):
    # Store user data in a writable per-user directory, not beside the EXE.
    APP_DATA = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    BASE_DIR = APP_DATA / "PajoheshYar"
else:
    BASE_DIR = Path(__file__).resolve().parent

# مسیر پایگاه داده
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "research.db"


def get_connection():
    """
    ایجاد و برگرداندن اتصال به پایگاه داده
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create the schema and upgrade legacy metadata/status constraints."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resources (
                resource_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                author TEXT,
                year_of_publication INTEGER
                    CHECK(
                        year_of_publication IS NULL
                        OR year_of_publication BETWEEN 1000 AND 2100
                    ),
                source_type TEXT NOT NULL CHECK(source_type IN (
                    'book', 'article', 'thesis', 'report'
                )),
                study_status TEXT NOT NULL CHECK(study_status IN (
                    'unread', 'reading', 'completed', 'paused'
                ))
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                note_id INTEGER PRIMARY KEY,
                resource_id INTEGER NOT NULL,
                content TEXT NOT NULL CHECK(length(trim(content)) > 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (resource_id)
                    REFERENCES resources(resource_id)
                    ON DELETE CASCADE
            )
        """)
        connection.commit()

        # Earlier versions made author and publication year mandatory.
        # Rebuild only when those legacy constraints are actually present.
        columns = {
            row[1]: row
            for row in connection.execute("PRAGMA table_info(resources)").fetchall()
        }
        legacy_read_count = connection.execute(
            "SELECT COUNT(*) FROM resources WHERE study_status = 'read'"
        ).fetchone()[0]
        schema_row = connection.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='resources'"
        ).fetchone()
        schema_sql = (schema_row[0] or "") if schema_row else ""
        legacy_status_constraint = "'read'" in schema_sql and "'completed'" not in schema_sql
        if (
            columns.get("author", (None, None, None, 0))[3]
            or columns.get("year_of_publication", (None, None, None, 0))[3]
            or legacy_read_count
            or legacy_status_constraint
        ):
            _rebuild_resources_table(connection)

        violations = connection.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            raise sqlite3.IntegrityError(
                f"Foreign-key integrity check failed: {violations}"
            )

    finally:
        connection.close()


def _rebuild_resources_table(connection):
    """Safely make author/year optional while preserving notes and resource IDs."""
    invalid = connection.execute("""
        SELECT resource_id, source_type, study_status
        FROM resources
        WHERE source_type NOT IN ('book', 'article', 'thesis', 'report')
           OR study_status NOT IN ('unread', 'reading', 'completed', 'paused', 'read')
    """).fetchall()
    if invalid:
        raise ValueError(
            "The legacy database contains unsupported source types or study statuses. "
            f"No data was changed. Affected rows: {invalid}"
        )

    connection.commit()
    connection.execute("PRAGMA foreign_keys = OFF")
    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("DROP TABLE IF EXISTS resources_new")
        connection.execute("""
            CREATE TABLE resources_new (
                resource_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                author TEXT,
                year_of_publication INTEGER
                    CHECK(
                        year_of_publication IS NULL
                        OR year_of_publication BETWEEN 1000 AND 2100
                    ),
                source_type TEXT NOT NULL CHECK(source_type IN (
                    'book', 'article', 'thesis', 'report'
                )),
                study_status TEXT NOT NULL CHECK(study_status IN (
                    'unread', 'reading', 'completed', 'paused'
                ))
            )
        """)
        connection.execute("""
            INSERT INTO resources_new (
                resource_id, title, author, year_of_publication,
                source_type, study_status
            )
            SELECT
                resource_id, title, author, year_of_publication,
                source_type,
                CASE WHEN study_status = 'read' THEN 'completed' ELSE study_status END
            FROM resources
        """)
        connection.execute("DROP TABLE resources")
        connection.execute("ALTER TABLE resources_new RENAME TO resources")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.execute("PRAGMA foreign_keys = ON")


def migrate_resources_table():
    """Compatibility helper for older databases; safe to call more than once."""
    connection = get_connection()
    try:
        columns = {
            row[1]: row
            for row in connection.execute("PRAGMA table_info(resources)").fetchall()
        }
        if not columns:
            initialize_database()
            return
        legacy_read_count = connection.execute(
            "SELECT COUNT(*) FROM resources WHERE study_status = 'read'"
        ).fetchone()[0]
        schema_row = connection.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='resources'"
        ).fetchone()
        schema_sql = (schema_row[0] or "") if schema_row else ""
        legacy_status_constraint = "'read'" in schema_sql and "'completed'" not in schema_sql
        if (
            columns.get("author", (None, None, None, 0))[3]
            or columns.get("year_of_publication", (None, None, None, 0))[3]
            or legacy_read_count
            or legacy_status_constraint
        ):
            _rebuild_resources_table(connection)
    finally:
        connection.close()


def get_all_resources():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM resources")

        rows = cursor.fetchall()

        resources = []

        for row in rows:
            resource = Resource(
                resource_id=row[0],
                title=row[1],
                author=row[2],
                year_of_publication=row[3],
                source_type=row[4],
                study_status=row[5]
            )

            resources.append(resource)

        return resources

    finally:
        connection.close()


def insert_resource(resource):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO resources (
                title,
                author,
                year_of_publication,
                source_type,
                study_status
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            resource.title,
            resource.author,
            resource.year_of_publication,
            resource.source_type,
            resource.study_status
        ))

        connection.commit()

        resource.resource_id = cursor.lastrowid

        return resource.resource_id

    finally:
        connection.close()


def update_resource(resource):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE resources
            SET
                title = ?,
                author = ?,
                year_of_publication = ?,
                source_type = ?,
                study_status = ?
            WHERE resource_id = ?
        """, (
            resource.title,
            resource.author,
            resource.year_of_publication,
            resource.source_type,
            resource.study_status,
            resource.resource_id
        ))

        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()


def delete_resource(resource_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM resources
            WHERE resource_id = ?
        """, (resource_id,))

        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()


def insert_note(resource_id, content):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO notes (resource_id, content)
            VALUES (?, ?)
        """, (resource_id, content))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_notes_by_resource(resource_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM notes
            WHERE resource_id = ?
            ORDER BY created_at DESC, note_id DESC
        """, (resource_id,))

        rows = cursor.fetchall()

        notes = []

        for row in rows:
            note = Note(
                note_id=row[0],
                resource_id=row[1],
                content=row[2],
                created_at=row[3],
                updated_at=row[4]
            )

            notes.append(note)

        return notes

    finally:
        connection.close()


def update_note(note_id, resource_id, content):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE notes
            SET content = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE note_id = ? AND resource_id = ?
        """, (content, note_id, resource_id))

        connection.commit()
        return cursor.rowcount

    finally:
        connection.close()


def delete_note(note_id, resource_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM notes
            WHERE note_id = ? AND resource_id = ?
        """, (note_id, resource_id))

        connection.commit()
        return cursor.rowcount

    finally:
        connection.close()



def get_resources_count():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM resources")

        return cursor.fetchone()[0]

    finally:
        connection.close()


def get_notes_count():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM notes")

        return cursor.fetchone()[0]

    finally:
        connection.close()


def get_completed_resources_count():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM resources
            WHERE study_status = ?
        """, ("completed",))

        return cursor.fetchone()[0]

    finally:
        connection.close()

def get_resource_statistics():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT source_type, COUNT(*)
            FROM resources
            GROUP BY source_type
        """)
        type_counts = dict(cursor.fetchall())

        cursor.execute("""
            SELECT study_status, COUNT(*)
            FROM resources
            GROUP BY study_status
        """)
        status_counts = dict(cursor.fetchall())

        return {
            "types": type_counts,
            "statuses": status_counts
        }

    finally:
        connection.close()

        
if __name__ == "__main__":
    initialize_database()
    print("پایگاه داده پژوهش‌یار آماده است.")
