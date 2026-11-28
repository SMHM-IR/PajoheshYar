import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database
import exporter
import manager


class CsvExportTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.data_dir = self.root / "data"
        self.db_path = self.data_dir / "test.db"
        self.db_patch = patch.object(database, "DB_PATH", self.db_path)
        self.data_patch = patch.object(database, "DATA_DIR", self.data_dir)
        self.db_patch.start()
        self.data_patch.start()
        database.initialize_database()
        manager.add_resource("مبانی آمار", "علی رضایی", 2025, "book", "reading")

    def tearDown(self):
        self.db_patch.stop()
        self.data_patch.stop()
        self.temp_dir.cleanup()

    def test_export_csv_writes_utf8_bom_and_persian_labels(self):
        output = self.root / "resources.csv"
        with patch.object(exporter.filedialog, "asksaveasfilename", return_value=str(output)), \
             patch.object(exporter.messagebox, "showinfo", return_value=None):
            exporter.export_resources_to_csv()

        raw = output.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        with output.open("r", encoding="utf-8-sig", newline="") as file:
            rows = list(csv.reader(file))
        self.assertEqual(rows[0][0], "شناسه")
        self.assertEqual(rows[1][1], "مبانی آمار")
        self.assertEqual(rows[1][4], "کتاب")
        self.assertEqual(rows[1][5], "در حال مطالعه")


if __name__ == "__main__":
    unittest.main()
