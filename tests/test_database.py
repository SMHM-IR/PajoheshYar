import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database
import manager


class DatabaseIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name)
        self.db_path = self.data_dir / "test.db"
        self.db_patch = patch.object(database, "DB_PATH", self.db_path)
        self.data_patch = patch.object(database, "DATA_DIR", self.data_dir)
        self.db_patch.start()
        self.data_patch.start()
        database.initialize_database()

    def tearDown(self):
        self.db_patch.stop()
        self.data_patch.stop()
        self.temp_dir.cleanup()

    def test_resource_and_note_crud_with_optional_metadata(self):
        resource_id = manager.add_resource(
            title="مقدمه‌ای بر آمار",
            author=None,
            year_of_publication=None,
            source_type="book",
            study_status="unread",
        )
        self.assertGreater(resource_id, 0)

        resources = manager.get_resources()
        self.assertEqual(len(resources), 1)
        self.assertIsNone(resources[0].author)
        self.assertIsNone(resources[0].year_of_publication)

        note_id = manager.add_note(resource_id, "یادداشت آزمایشی")
        notes = manager.get_notes(resource_id)
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0].note_id, note_id)

        self.assertEqual(manager.update_note(note_id, resource_id, "متن ویرایش‌شده"), 1)
        self.assertEqual(manager.get_notes(resource_id)[0].content, "متن ویرایش‌شده")
        self.assertEqual(manager.delete_note(note_id, resource_id), 1)
        self.assertEqual(manager.get_notes(resource_id), [])

    def test_statistics_and_delete_cascade(self):
        first = manager.add_resource("کتاب یک", None, None, "book", "completed")
        second = manager.add_resource("مقاله دو", "نویسنده", 2024, "article", "reading")
        manager.add_note(first, "یادداشت متصل")

        stats = manager.get_resource_statistics()
        self.assertEqual(stats["types"], {"article": 1, "book": 1})
        self.assertEqual(stats["statuses"], {"completed": 1, "reading": 1})
        self.assertEqual(manager.get_resources_count(), 2)
        self.assertEqual(manager.get_notes_count(), 1)

        self.assertEqual(manager.delete_resource(first), 1)
        self.assertEqual(manager.get_notes_count(), 0)
        self.assertEqual(manager.get_resources_count(), 1)
        self.assertEqual(manager.get_resources()[0].resource_id, second)

    def test_initialize_database_is_idempotent(self):
        database.initialize_database()
        database.initialize_database()
        with closing(database.get_connection()) as connection:
            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
        self.assertTrue({"resources", "notes"}.issubset(tables))

    def test_legacy_status_constraint_is_upgraded_even_without_legacy_rows(self):
        with closing(sqlite3.connect(self.db_path)) as connection:
            connection.executescript("""
                DROP TABLE IF EXISTS notes;
                DROP TABLE IF EXISTS resources;
                CREATE TABLE resources (
                    resource_id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT,
                    year_of_publication INTEGER,
                    source_type TEXT NOT NULL,
                    study_status TEXT NOT NULL
                        CHECK(study_status IN ('unread', 'reading', 'read'))
                );
                INSERT INTO resources VALUES (3, 'کتاب', NULL, NULL, 'book', 'reading');
            """)
            connection.commit()

        database.initialize_database()
        with closing(database.get_connection()) as connection:
            connection.execute(
                "UPDATE resources SET study_status = 'completed' WHERE resource_id = 3"
            )
            connection.commit()
            status = connection.execute(
                "SELECT study_status FROM resources WHERE resource_id = 3"
            ).fetchone()[0]
        self.assertEqual(status, "completed")

    def test_legacy_migration_preserves_related_notes(self):
        # Replace the fresh DB with the older schema that required author/year.
        with closing(sqlite3.connect(self.db_path)) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.executescript("""
                DROP TABLE IF EXISTS notes;
                DROP TABLE IF EXISTS resources;
                CREATE TABLE resources (
                    resource_id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    year_of_publication INTEGER NOT NULL,
                    source_type TEXT NOT NULL,
                    study_status TEXT NOT NULL
                );
                CREATE TABLE notes (
                    note_id INTEGER PRIMARY KEY,
                    resource_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(resource_id) REFERENCES resources(resource_id)
                        ON DELETE CASCADE
                );
                INSERT INTO resources VALUES (7, 'کتاب قدیمی', 'نویسنده', 2020, 'book', 'read');
                INSERT INTO notes (note_id, resource_id, content)
                    VALUES (11, 7, 'یادداشت قدیمی');
            """)
            connection.commit()

        database.initialize_database()
        with closing(database.get_connection()) as connection:
            resource_columns = connection.execute("PRAGMA table_info(resources)").fetchall()
            notes = connection.execute("SELECT note_id, resource_id, content FROM notes").fetchall()
            migrated_status = connection.execute(
                "SELECT study_status FROM resources WHERE resource_id = 7"
            ).fetchone()[0]
            foreign_key_issues = connection.execute("PRAGMA foreign_key_check").fetchall()

        author_column = next(row for row in resource_columns if row[1] == "author")
        year_column = next(row for row in resource_columns if row[1] == "year_of_publication")
        self.assertEqual(author_column[3], 0)
        self.assertEqual(year_column[3], 0)
        self.assertEqual(notes, [(11, 7, "یادداشت قدیمی")])
        self.assertEqual(migrated_status, "completed")
        self.assertEqual(foreign_key_issues, [])


if __name__ == "__main__":
    unittest.main()
