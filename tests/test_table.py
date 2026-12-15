
import unittest
from contextlib import redirect_stdout
from io import StringIO

from budget_app.models import Transaction
from budget_app.table_formatter import (
    display_width,
    fit_text,
    print_transactions_table
)


class TableFormatterTest(unittest.TestCase):

    def test_korean_width(self):
        self.assertEqual(display_width("식비"), 4)
        self.assertEqual(display_width("food"), 4)

    def test_text_truncation(self):
        result = fit_text("문화생활카테고리", 10)
        self.assertEqual(display_width(result), 10)
        self.assertTrue(result.rstrip().endswith("…"))

    def test_table_alignment_and_streaming(self):
        transactions = (
            Transaction(
                id=f"TX-{i}",
                type="expense",
                date="2027-01-01",
                amount=10000 * i,
                category="문화생활",
                memo="테이블 테스트",
                tags=["테스트"]
            )
            for i in range(1, 4)
        )

        output = StringIO()

        with redirect_stdout(output):
            count = print_transactions_table(transactions)

        lines = output.getvalue().splitlines()

        self.assertEqual(count, 3)
        self.assertTrue(
            all(display_width(line) == display_width(lines[0])
                for line in lines)
        )
        self.assertIn("문화생활", output.getvalue())
        self.assertIn("30,000원", output.getvalue())


if __name__ == "__main__":
    unittest.main()
