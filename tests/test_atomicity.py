
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.category_repository import CategoryRepository
from budget_app.service import update_transaction, delete_transaction


class AtomicityTest(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repository = TransactionRepository(
            Path(self.temp_dir.name)
        )
        self.category_repository = CategoryRepository(
            Path(self.temp_dir.name)
        )
        self.category_repository.save(["식비"])

        self.original = Transaction(
            id="TX-001",
            type="expense",
            date="2027-01-01",
            amount=10000,
            category="식비",
            memo="원본",
            tags=["테스트"]
        )

        self.repository.add(self.original)
        self.original_bytes = self.repository.file_path.read_bytes()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_update_failure_preserves_original(self):
        with patch(
            "budget_app.repository.os.replace",
            side_effect=OSError("테스트 오류")
        ):
            with self.assertRaises(OSError):
                update_transaction(
                    self.repository,
                    self.category_repository,
                    "TX-001",
                    "2027-01-02",
                    "expense",
                    "식비",
                    12000,
                    "수정",
                    ["수정"]
                )

        self.assertEqual(
            self.repository.file_path.read_bytes(),
            self.original_bytes
        )
        self.assertFalse(
            (self.repository.data_dir / "transactions.tmp").exists()
        )

    def test_delete_failure_preserves_original(self):
        with patch(
            "budget_app.repository.os.replace",
            side_effect=OSError("테스트 오류")
        ):
            with self.assertRaises(OSError):
                delete_transaction(self.repository, "TX-001")

        self.assertEqual(
            self.repository.file_path.read_bytes(),
            self.original_bytes
        )
        self.assertFalse(
            (self.repository.data_dir / "transactions.tmp").exists()
        )

    def test_successful_update(self):
        update_transaction(
            self.repository,
            self.category_repository,
            "TX-001",
            "2027-01-02",
            "expense",
            "식비",
            12000,
            "수정",
            ["수정"]
        )

        transactions = list(self.repository.read_all())

        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions[0].amount, 12000)
        self.assertEqual(transactions[0].memo, "수정")

    def test_successful_delete(self):
        delete_transaction(self.repository, "TX-001")

        self.assertEqual(
            list(self.repository.read_all()),
            []
        )


if __name__ == "__main__":
    unittest.main()
