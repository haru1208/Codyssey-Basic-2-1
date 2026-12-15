
import tempfile
import unittest
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.category_repository import CategoryRepository
from budget_app.recurring_repository import RecurringRepository
from budget_app.recurring_service import (
    add_recurring_rule,
    generate_recurring_transactions
)


class RecurringTest(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name)

        self.transaction_repo = TransactionRepository(self.data_dir)
        self.category_repo = CategoryRepository(self.data_dir)
        self.recurring_repo = RecurringRepository(self.data_dir)

        self.category_repo.save(["식비", "주거비"])

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_rule(self, day=1):
        return add_recurring_rule(
            self.recurring_repo,
            self.category_repo,
            "expense",
            day,
            500000,
            "주거비",
            "월세"
        )

    def test_rule_saved(self):
        self.create_rule()

        rules = self.recurring_repo.load_all()

        self.assertEqual(len(rules), 1)
        self.assertEqual(rules[0].category, "주거비")

    def test_generate_and_prevent_duplicates(self):
        self.create_rule()

        first = generate_recurring_transactions(
            self.recurring_repo,
            self.transaction_repo,
            self.category_repo,
            "2027-01"
        )

        second = generate_recurring_transactions(
            self.recurring_repo,
            self.transaction_repo,
            self.category_repo,
            "2027-01"
        )

        transactions = list(self.transaction_repo.read_all())

        self.assertEqual(first, (1, 0))
        self.assertEqual(second, (0, 1))
        self.assertEqual(len(transactions), 1)

    def test_february_last_day(self):
        self.create_rule(day=31)

        generate_recurring_transactions(
            self.recurring_repo,
            self.transaction_repo,
            self.category_repo,
            "2027-02"
        )

        generate_recurring_transactions(
            self.recurring_repo,
            self.transaction_repo,
            self.category_repo,
            "2028-02"
        )

        dates = {
            transaction.date
            for transaction in self.transaction_repo.read_all()
        }

        self.assertIn("2027-02-28", dates)
        self.assertIn("2028-02-29", dates)

    def test_existing_transaction_not_duplicated(self):
        rule = self.create_rule()
        month = "2027-03"

        transaction_id = str(
            uuid5(
                NAMESPACE_URL,
                f"budget-app:{rule.id}:{month}"
            )
        )

        self.transaction_repo.add(
            Transaction(
                id=transaction_id,
                type="expense",
                date="2027-03-01",
                amount=500000,
                category="주거비",
                memo="월세"
            )
        )

        result = generate_recurring_transactions(
            self.recurring_repo,
            self.transaction_repo,
            self.category_repo,
            month
        )

        self.assertEqual(result, (0, 1))
        self.assertEqual(
            len(list(self.transaction_repo.read_all())),
            1
        )

    def test_invalid_category_rejected(self):
        with self.assertRaises(ValueError):
            add_recurring_rule(
                self.recurring_repo,
                self.category_repo,
                "expense",
                1,
                10000,
                "미등록카테고리"
            )

    def test_invalid_day_rejected(self):
        with self.assertRaises(ValueError):
            self.create_rule(day=32)


if __name__ == "__main__":
    unittest.main()
