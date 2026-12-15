import tempfile
import unittest
import zipfile
from pathlib import Path

from budget_app.backup_service import create_backup


class BackupTest(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.data_dir = self.root / "data"
        self.backup_dir = self.root / "backups"
        self.data_dir.mkdir()

        self.files = {
            "transactions.jsonl": b'{"id":"TX-001"}\n',
            "categories.jsonl": b'{"name":"food"}\n',
            "budgets.jsonl": b'{"month":"2027-01","amount":200000}\n',
            "recurring.jsonl": b'{"id":"RR-001"}\n'
        }

        for name, content in self.files.items():
            (self.data_dir / name).write_bytes(content)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_backup_contains_all_four_files(self):
        backup = create_backup(self.data_dir, self.backup_dir)

        with zipfile.ZipFile(backup) as archive:
            self.assertIsNone(archive.testzip())

            for name, content in self.files.items():
                self.assertEqual(
                    archive.read(f"data/{name}"),
                    content
                )

    def test_missing_recurring_file(self):
        (self.data_dir / "recurring.jsonl").unlink()

        backup = create_backup(self.data_dir, self.backup_dir)

        with zipfile.ZipFile(backup) as archive:
            self.assertEqual(
                archive.read("data/recurring.jsonl"),
                b""
            )

    def test_missing_required_file(self):
        (self.data_dir / "budgets.jsonl").unlink()

        with self.assertRaises(FileNotFoundError):
            create_backup(self.data_dir, self.backup_dir)

        self.assertFalse(self.backup_dir.exists())


if __name__ == "__main__":
    unittest.main()
