import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from budget_app.budget_repository import BudgetRepository
from budget_app.category_repository import CategoryRepository
from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.service import (
    add_transaction,
    list_transactions,
    search_transactions,
    update_transaction,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class RequirementTest(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_cli(self, *arguments):
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(PROJECT_ROOT)

        return subprocess.run(
            [sys.executable, "-m", "budget_app", *map(str, arguments)],
            cwd=PROJECT_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8"
        )

    def test_legacy_category_and_budget_files_migrate_to_jsonl(self):
        (self.data_dir / "categories.json").write_text(
            json.dumps(["food", "transport"]),
            encoding="utf-8"
        )
        (self.data_dir / "budgets.json").write_text(
            json.dumps({"2027-01": 200000}),
            encoding="utf-8"
        )

        category_repository = CategoryRepository(self.data_dir)
        budget_repository = BudgetRepository(self.data_dir)

        self.assertEqual(
            category_repository.load(),
            ["food", "transport"]
        )
        self.assertEqual(
            budget_repository.load(),
            {"2027-01": 200000}
        )

        self.assertTrue((self.data_dir / "categories.jsonl").exists())
        self.assertTrue((self.data_dir / "budgets.jsonl").exists())
        self.assertFalse((self.data_dir / "categories.json").exists())
        self.assertFalse((self.data_dir / "budgets.json").exists())

        category_lines = (
            self.data_dir / "categories.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        budget_lines = (
            self.data_dir / "budgets.jsonl"
        ).read_text(encoding="utf-8").splitlines()

        self.assertEqual(json.loads(category_lines[0]), {"name": "food"})
        self.assertEqual(
            json.loads(budget_lines[0]),
            {"month": "2027-01", "amount": 200000}
        )

        coexist_dir = self.data_dir / "coexist"
        coexist_dir.mkdir()
        (coexist_dir / "categories.jsonl").write_text(
            '{"name":"new-category"}\n',
            encoding="utf-8"
        )
        (coexist_dir / "categories.json").write_text(
            json.dumps(["legacy-category"]),
            encoding="utf-8"
        )

        coexist_repository = CategoryRepository(coexist_dir)
        self.assertEqual(coexist_repository.load(), ["new-category"])
        self.assertFalse((coexist_dir / "categories.json").exists())

    def test_custom_data_dir_and_top_option(self):
        result = self.run_cli(
            "-data-dir", self.data_dir,
            "category", "add", "-name", "food"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.data_dir / "categories.jsonl").exists())
        self.assertTrue((self.data_dir / "transactions.jsonl").exists())
        self.assertTrue((self.data_dir / "budgets.jsonl").exists())

        budget_result = self.run_cli(
            "-data-dir", self.data_dir,
            "budget", "set", "-month", "2027-01", "-amount", "50000"
        )
        self.assertEqual(budget_result.returncode, 0, budget_result.stderr)
        self.assertEqual(
            BudgetRepository(self.data_dir).load(),
            {"2027-01": 50000}
        )

        category_repository = CategoryRepository(self.data_dir)
        transaction_repository = TransactionRepository(self.data_dir)
        category_repository.save(["food", "transport"])

        transaction_repository.add(
            Transaction(
                id="TX-001",
                type="expense",
                date="2027-01-01",
                amount=10000,
                category="food",
                memo="lunch"
            )
        )
        transaction_repository.add(
            Transaction(
                id="TX-002",
                type="expense",
                date="2027-01-02",
                amount=20000,
                category="transport",
                memo="bus"
            )
        )

        result = self.run_cli(
            "-data-dir", self.data_dir,
            "summary", "-month", "2027-01", "-top", "1"
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("지출 카테고리 TOP 1", result.stdout)
        self.assertIn("1위. transport: 20,000원", result.stdout)
        self.assertNotIn("2위.", result.stdout)

    def test_empty_month_displays_no_data_message(self):
        result = self.run_cli(
            "-data-dir", self.data_dir,
            "summary", "-month", "2020-01"
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[데이터 없음]", result.stdout)
        self.assertIn("총수입: 0원", result.stdout)
        self.assertIn("총지출: 0원", result.stdout)

    def test_service_rejects_unregistered_category(self):
        category_repository = CategoryRepository(self.data_dir)
        transaction_repository = TransactionRepository(self.data_dir)
        category_repository.save(["food"])

        with self.assertRaisesRegex(ValueError, "등록되지 않은 카테고리"):
            add_transaction(
                transaction_repository,
                category_repository,
                "2027-01-01",
                "expense",
                "unregistered",
                1000
            )

        transaction = add_transaction(
            transaction_repository,
            category_repository,
            "2027-01-01",
            "expense",
            "food",
            1000
        )

        with self.assertRaisesRegex(ValueError, "등록되지 않은 카테고리"):
            update_transaction(
                transaction_repository,
                category_repository,
                transaction.id,
                "2027-01-02",
                "expense",
                "unregistered",
                2000
            )

        saved = list(transaction_repository.read_all())
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].category, "food")

    def test_list_and_search_keep_same_date_order(self):
        transaction_repository = TransactionRepository(self.data_dir)

        for transaction_id in ("first", "second", "third"):
            transaction_repository.add(
                Transaction(
                    id=transaction_id,
                    type="expense",
                    date="2027-01-01",
                    amount=1000,
                    category="food"
                )
            )

        listed = [
            item.id
            for item in list_transactions(transaction_repository, 10)
        ]
        searched = [
            item.id
            for item in search_transactions(transaction_repository)
        ]

        self.assertEqual(listed, ["third", "second", "first"])
        self.assertEqual(listed, searched)

    def test_recurring_legacy_file_migrates_to_jsonl(self):
        legacy_records = [{
            "id": "RR-001",
            "type": "expense",
            "day": 1,
            "amount": 10000,
            "category": "rent",
            "memo": "monthly",
            "tags": [],
            "generated_months": []
        }]
        (self.data_dir / "recurring.json").write_text(
            json.dumps(legacy_records),
            encoding="utf-8"
        )

        from budget_app.recurring_repository import RecurringRepository
        repository = RecurringRepository(self.data_dir)

        rules = repository.load_all()

        self.assertEqual(len(rules), 1)
        self.assertEqual(rules[0].id, "RR-001")
        self.assertTrue((self.data_dir / "recurring.jsonl").exists())
        self.assertFalse((self.data_dir / "recurring.json").exists())


if __name__ == "__main__":
    unittest.main()
